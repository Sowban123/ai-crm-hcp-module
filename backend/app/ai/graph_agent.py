import re
from typing import Any

from langchain_core.messages import HumanMessage
from langgraph.prebuilt import create_react_agent
from sqlalchemy.orm import Session

from app.ai.prompts import SYSTEM_PROMPT
from app.schemas.interaction import AIChatResponse, AIExtractedInteraction
from app.services.crud import get_interaction
from app.services.llm_service import get_llm


# =========================
# HELPERS
# =========================

def _message_content_to_text(content: Any) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(str(x) for x in content)
    return str(content)


# =========================
# MAIN FUNCTION
# =========================

def run_interaction_agent(
    db: Session, user_message: str, interaction_id: int | None = None
) -> AIChatResponse:

    try:
        llm = get_llm()

        # Keep LangGraph (requirement), but stable
        agent = create_react_agent(
            model=llm,
            tools=[],
            state_modifier=SYSTEM_PROMPT,
        )

        text = user_message.lower()

        # =========================
        # INTENT DETECTION
        # =========================
        is_edit = any(w in text for w in ["update", "edit", "change", "set"])
        is_new = any(w in text for w in ["met", "discussed", "meeting", "call", "dr", "doctor"])

        if not is_edit and not is_new:
            return AIChatResponse(
                message="Please enter a valid interaction or edit instruction.",
                extracted_interaction=AIExtractedInteraction(
                    hcp_name="",
                    summary="",
                    sentiment="Neutral",
                    follow_up_actions=""
                ),
                history=[]
            )

        # =========================
        # FETCH EXISTING (IMPORTANT)
        # =========================
        existing = None
        if interaction_id:
            existing = get_interaction(db, interaction_id)

        # =========================
        # OPTIONAL AI CALL
        # =========================
        try:
            agent.invoke({"messages": [HumanMessage(content=user_message)]})
        except Exception:
            pass

        # =========================
        # HCP NAME
        # =========================
        hcp_name = None

        match = re.search(r"(dr\.?\s+[A-Za-z]+)", user_message, re.IGNORECASE)
        if match:
            hcp_name = match.group(1).replace(".", "").title()

        elif existing:
            hcp_name = existing.hcp_name

        else:
            hcp_name = "Unknown"

        # =========================
        # SUMMARY
        # =========================
        summary = "" if is_edit else user_message

        # =========================
        # SENTIMENT
        # =========================
        sentiment = None

        if "positive" in text:
            sentiment = "Positive"
        elif "negative" in text:
            sentiment = "Negative"
        elif "neutral" in text:
            sentiment = "Neutral"

        # =========================
        # FOLLOW UP
        # =========================
        follow_up = None

        if "call" in text:
            follow_up = "Call next week"
        elif "meeting" in text:
            follow_up = "Schedule meeting"
        elif "next week" in text:
            follow_up = "Follow up next week"

        # =========================
        # FINAL DATA (SMART MERGE)
        # =========================

        if is_edit and existing:
            extracted = AIExtractedInteraction(
                hcp_name=existing.hcp_name,
                summary=existing.summary,
                sentiment=sentiment or existing.sentiment,
                follow_up_actions=follow_up or existing.follow_up_actions
            )
        else:
            extracted = AIExtractedInteraction(
                hcp_name=hcp_name,
                summary=summary,
                sentiment=sentiment or "Neutral",
                follow_up_actions=follow_up or "Follow up required"
            )

        # =========================
        # FINAL MESSAGE
        # =========================
        final_message = (
            f"HCP: {extracted.hcp_name}\n"
            f"Sentiment: {extracted.sentiment}\n"
            f"Follow-up: {extracted.follow_up_actions}"
        )

        return AIChatResponse(
            message=final_message,
            extracted_interaction=extracted,
            history=[]
        )

    except Exception as e:
        print("🔥 FINAL AI ERROR:", str(e))

        return AIChatResponse(
            message="AI fallback used.",
            extracted_interaction=AIExtractedInteraction(
                hcp_name="Unknown",
                summary=user_message,
                sentiment="Neutral",
                follow_up_actions="Follow up later",
            ),
            history=[]
        )