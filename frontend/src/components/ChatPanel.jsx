  import { useState } from "react";
  import { useDispatch, useSelector } from "react-redux";

  import { addUserMessage, submitChatMessage } from "../store/chatSlice";
  import { hydrateFormFromAI, loadInteractions } from "../store/interactionSlice";

  export default function ChatPanel() {
    const dispatch = useDispatch();
    const [message, setMessage] = useState("");
    const { messages, loading } = useSelector((state) => state.chat);
    const currentInteractionId = useSelector((state) => state.interaction.form.id);

    const onSubmit = async (event) => {
      event.preventDefault();
      if (!message.trim()) {
        return;
      }

      const text = message.trim();
      dispatch(addUserMessage(text));
      setMessage("");

      const resultAction = await dispatch(
        submitChatMessage({ message: text, interaction_id: currentInteractionId || undefined })
      );

      if (submitChatMessage.fulfilled.match(resultAction)) {
        dispatch(hydrateFormFromAI(resultAction.payload.extracted_interaction));
        dispatch(loadInteractions());
      }
    };

    return (
      <section className="panel">
        <div className="panel-header">
          <div>
            <p className="eyebrow">AI Assistant</p>
            <h2>Log interaction details here via chat</h2>
          </div>
        </div>

        <div className="chat-messages">
          {messages.map((item, index) => (
            <div key={`${item.role}-${index}`} className={`chat-bubble ${item.role}`}>
              <span>{item.content}</span>
            </div>
          ))}
        </div>

        <form className="chat-form" onSubmit={onSubmit}>
          <textarea
            placeholder="Describe Interaction..."
            value={message}
            onChange={(event) => setMessage(event.target.value)}
            rows="2"
          />
          <button type="submit" className="primary-button" disabled={loading}>
            {loading ? "Logging..." : "AI Log"}
          </button>
        </form>
      </section>
    );
  }
