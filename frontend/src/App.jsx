import { useEffect } from "react";
import { useDispatch } from "react-redux";

import ChatPanel from "./components/ChatPanel";
import InteractionForm from "./components/InteractionForm";
import InteractionList from "./components/InteractionList";
import { loadInteractions } from "./store/interactionSlice";

export default function App() {
  const dispatch = useDispatch();

  useEffect(() => {
    dispatch(loadInteractions());
  }, [dispatch]);

  return (
    <main className="app-shell">
      <header className="hero">
        <p className="eyebrow">AI-First CRM</p>
        <h1>HCP Interaction Module</h1>
        <p className="hero-copy">
          Capture structured HCP engagement data manually or let the LangGraph-powered assistant translate natural
          language into production-ready CRM records.
        </p>
      </header>

      <section className="workspace-grid">
        <InteractionForm />
        <ChatPanel />
      </section>

      <InteractionList />
    </main>
  );
}
