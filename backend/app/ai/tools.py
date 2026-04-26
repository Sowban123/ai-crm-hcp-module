import json
from datetime import datetime, timezone
import re

from langchain_core.tools import tool
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.schemas.interaction import InteractionCreate, InteractionUpdate
from app.services import crud
from app.services.llm_service import get_llm


class LogInteractionInput(BaseModel):
    raw_text: str = Field(..., description="Sales rep conversation or note to extract and log.")


class EditInteractionInput(BaseModel):
    interaction_id: int = Field(..., description="Interaction id to update.")
    instruction: str = Field(..., description="Natural language instruction describing the edit.")


class SentimentInput(BaseModel):
    text: str = Field(..., description="Interaction text to classify.")


class FollowUpInput(BaseModel):
    text: str = Field(..., description="Interaction text to derive follow-up actions from.")


class HCPInsightsInput(BaseModel):
    hcp_name: str = Field(..., description="Name of the HCP.")


def _parse_json_response(raw_content: str) -> dict:
    try:
        return json.loads(raw_content)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", raw_content, re.DOTALL)
        if not match:
            raise
        return json.loads(match.group(0))


def build_tools(db: Session):
    llm = get_llm()

    def _extract_structured(raw_text: str) -> dict:
        extraction_prompt = f"""
        Extract structured CRM interaction data from the following text.
        Return valid JSON with keys:
        hcp_name, interaction_type, interaction_datetime, attendees, topics_discussed,
        materials_shared, samples_distributed, sentiment, outcomes, follow_up_actions, summary.

        Rules:
        - Use null if a value is missing.
        - sentiment must be Positive, Neutral, or Negative.
        - interaction_datetime must be ISO format if present.
        - attendees should be a comma-separated string if more than one person is mentioned.
        - topics_discussed should capture the key medical/commercial discussion points.
        - outcomes should capture agreements, objections, commitments, or decisions.
        - summary must be 1-2 sentences.

        Text:
        {raw_text}
        """
        response = llm.invoke(extraction_prompt)
        return _parse_json_response(response.content)

    @tool("LogInteractionTool", args_schema=LogInteractionInput)
    def log_interaction_tool(raw_text: str) -> str:
        """Extract, summarize, analyze, and store an interaction from raw conversation text."""
        extracted = _extract_structured(raw_text)
        sentiment_result = _parse_json_response(sentiment_analysis_tool.invoke({"text": raw_text}))
        follow_up_result = _parse_json_response(follow_up_suggestion_tool.invoke({"text": raw_text}))
        payload = InteractionCreate(
            hcp_name=extracted.get("hcp_name") or "Unknown HCP",
            interaction_type=extracted.get("interaction_type") or "General Discussion",
            interaction_datetime=(
                datetime.fromisoformat(extracted["interaction_datetime"])
                if extracted.get("interaction_datetime")
                else datetime.now(timezone.utc)
            ),
            attendees=extracted.get("attendees"),
            topics_discussed=extracted.get("topics_discussed"),
            materials_shared=extracted.get("materials_shared"),
            samples_distributed=extracted.get("samples_distributed"),
            sentiment=sentiment_result.get("sentiment") or extracted.get("sentiment") or "Neutral",
            outcomes=extracted.get("outcomes"),
            follow_up_actions=follow_up_result.get("follow_up_actions") or extracted.get("follow_up_actions"),
            summary=extracted.get("summary"),
            source="ai",
        )
        interaction = crud.create_interaction(db, payload)
        result = {
            "interaction_id": interaction.id,
            "hcp_name": interaction.hcp_name,
            "interaction_type": interaction.interaction_type,
            "interaction_datetime": interaction.interaction_datetime.isoformat(),
            "attendees": interaction.attendees,
            "topics_discussed": interaction.topics_discussed,
            "materials_shared": interaction.materials_shared,
            "samples_distributed": interaction.samples_distributed,
            "sentiment": interaction.sentiment,
            "outcomes": interaction.outcomes,
            "follow_up_actions": interaction.follow_up_actions,
            "summary": interaction.summary,
        }
        return json.dumps(result)

    @tool("EditInteractionTool", args_schema=EditInteractionInput)
    def edit_interaction_tool(interaction_id: int, instruction: str) -> str:
        """Modify an existing interaction using natural language instructions."""
        interaction = crud.get_interaction(db, interaction_id)
        if not interaction:
            return json.dumps({"error": f"Interaction {interaction_id} not found"})

        prompt = f"""
        You will update an existing CRM interaction.
        Existing values:
        hcp_name={interaction.hcp_name}
        interaction_type={interaction.interaction_type}
        interaction_datetime={interaction.interaction_datetime.isoformat()}
        attendees={interaction.attendees}
        topics_discussed={interaction.topics_discussed}
        materials_shared={interaction.materials_shared}
        samples_distributed={interaction.samples_distributed}
        sentiment={interaction.sentiment}
        outcomes={interaction.outcomes}
        follow_up_actions={interaction.follow_up_actions}
        summary={interaction.summary}

        Apply this instruction:
        {instruction}

        Return valid JSON with only fields that should change.
        Allowed keys: hcp_name, interaction_type, interaction_datetime, attendees,
        topics_discussed, materials_shared, samples_distributed, sentiment, outcomes,
        follow_up_actions, summary.
        """
        response = llm.invoke(prompt)
        updates = _parse_json_response(response.content)
        if "interaction_datetime" in updates and updates["interaction_datetime"]:
            updates["interaction_datetime"] = datetime.fromisoformat(updates["interaction_datetime"])

        updated = crud.update_interaction(db, interaction, InteractionUpdate(**updates))
        return json.dumps(
            {
                "interaction_id": updated.id,
                "hcp_name": updated.hcp_name,
                "interaction_type": updated.interaction_type,
                "interaction_datetime": updated.interaction_datetime.isoformat(),
                "attendees": updated.attendees,
                "topics_discussed": updated.topics_discussed,
                "materials_shared": updated.materials_shared,
                "samples_distributed": updated.samples_distributed,
                "sentiment": updated.sentiment,
                "outcomes": updated.outcomes,
                "follow_up_actions": updated.follow_up_actions,
                "summary": updated.summary,
            }
        )

    @tool("SentimentAnalysisTool", args_schema=SentimentInput)
    def sentiment_analysis_tool(text: str) -> str:
        """Classify interaction sentiment with the LLM."""
        prompt = f"""
        Classify the sentiment of this HCP interaction text as Positive, Neutral, or Negative.
        Return valid JSON with a single key named sentiment.

        Text:
        {text}
        """
        response = llm.invoke(prompt)
        return json.dumps(_parse_json_response(response.content))

    @tool("FollowUpSuggestionTool", args_schema=FollowUpInput)
    def follow_up_suggestion_tool(text: str) -> str:
        """Suggest concrete next steps based on the interaction."""
        prompt = f"""
        Suggest next steps for a pharma sales representative after this HCP interaction.
        Return valid JSON with one key named follow_up_actions.

        Text:
        {text}
        """
        response = llm.invoke(prompt)
        return json.dumps(_parse_json_response(response.content))

    @tool("HCPInsightsTool", args_schema=HCPInsightsInput)
    def hcp_insights_tool(hcp_name: str) -> str:
        """Fetch recent interactions for the given HCP."""
        interactions = crud.get_hcp_interactions(db, hcp_name, limit=5)
        history = [
            {
                "interaction_id": item.id,
                "interaction_type": item.interaction_type,
                "interaction_datetime": item.interaction_datetime.isoformat(),
                "sentiment": item.sentiment,
                "summary": item.summary,
                "follow_up_actions": item.follow_up_actions,
            }
            for item in interactions
        ]
        return json.dumps({"hcp_name": hcp_name, "history": history})

    return [
        log_interaction_tool,
        edit_interaction_tool,
        sentiment_analysis_tool,
        follow_up_suggestion_tool,
        hcp_insights_tool,
    ]
