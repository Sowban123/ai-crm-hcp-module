import { useDispatch, useSelector } from "react-redux";
import { editExistingInteraction } from "../store/interactionSlice";

export default function InteractionList() {
  const dispatch = useDispatch();
  const { items, loading, form } = useSelector((state) => state.interaction);

  const currentId = form?.id;

  return (
    <section className="panel list-panel">
      <div className="panel-header">
        <div>
          <p className="eyebrow">Recent Activity</p>
          <h2>Saved Interactions</h2>
        </div>
      </div>

      {loading && items.length === 0 && <p>Loading interactions...</p>}

      <div className="interaction-list">
        {items.map((item) => (
          <button
            key={item.id}
            type="button"
            className={`interaction-card ${
              currentId === item.id ? "active" : ""
            }`}
            onClick={() => dispatch(editExistingInteraction(item))}
          >
            <div className="interaction-card-top">
              <strong>{item.hcp_name}</strong>
              <span className={`sentiment-pill ${item.sentiment?.toLowerCase()}`}>
                {item.sentiment}
              </span>
            </div>

            <p>{item.summary || item.topics_discussed || "No summary available"}</p>

            <small>
              {item.interaction_type} •{" "}
              {new Date(item.interaction_datetime).toLocaleString()}
            </small>
          </button>
        ))}
      </div>
    </section>
  );
}