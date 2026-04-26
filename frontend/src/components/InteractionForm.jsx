import { useDispatch, useSelector } from "react-redux";
import {
  setField,
  saveInteraction,
  startNewInteraction
} from "../store/interactionSlice";

export default function InteractionForm() {
  const dispatch = useDispatch();
  const form = useSelector((state) => state.interaction.form);

  const handleSubmit = (e) => {
    e.preventDefault();
    dispatch(saveInteraction(form));
  };

  return (
    <section className="panel">
      <div className="panel-header">
        <h2>Log HCP Interaction</h2>
        <button
          type="button"
          className="secondary-btn"
          onClick={() => dispatch(startNewInteraction())}
        >
          New Entry
        </button>
      </div>

      <form onSubmit={handleSubmit} className="form-layout">

        {/* HCP Name */}
        <input
          placeholder="HCP Name"
          value={form.hcp_name}
          onChange={(e) =>
            dispatch(setField({ field: "hcp_name", value: e.target.value }))
          }
        />

        {/* Interaction Type */}
        <select
          value={form.interaction_type}
          onChange={(e) =>
            dispatch(setField({ field: "interaction_type", value: e.target.value }))
          }
        >
          <option>Meeting</option>
          <option>Call</option>
        </select>

        {/* Date */}
        <input
          type="date"
          value={form.interaction_date}
          onChange={(e) =>
            dispatch(setField({ field: "interaction_date", value: e.target.value }))
          }
        />

        {/* Time */}
        <input
          type="time"
          value={form.interaction_time}
          onChange={(e) =>
            dispatch(setField({ field: "interaction_time", value: e.target.value }))
          }
        />

        {/* Topics */}
        <textarea
          placeholder="Topics Discussed"
          value={form.topics_discussed}
          onChange={(e) =>
            dispatch(setField({
              field: "topics_discussed",
              value: e.target.value
            }))
          }
        />

        {/* ================= SENTIMENT ================= */}
        <div className="form-group">
          <label>Sentiment</label>

          <div className="sentiment-options">
            {["Positive", "Neutral", "Negative"].map((value) => (
              <button
                key={value}
                type="button"
                className={`sentiment-btn ${value.toLowerCase()} ${
                  form.sentiment === value ? "active" : ""
                }`}
                onClick={() =>
                  dispatch(setField({ field: "sentiment", value }))
                }
              >
                {value}
              </button>
            ))}
          </div>
        </div>

        {/* Follow-up */}
        <textarea
          placeholder="Follow-up actions"
          value={form.follow_up_actions}
          onChange={(e) =>
            dispatch(setField({
              field: "follow_up_actions",
              value: e.target.value
            }))
          }
        />

        {/* Summary */}
        <textarea
          placeholder="Summary"
          value={form.summary}
          onChange={(e) =>
            dispatch(setField({
              field: "summary",
              value: e.target.value
            }))
          }
        />

        {/* Submit */}
        <button type="submit" className="primary-btn">
          Save Interaction
        </button>
      </form>
    </section>
  );
}