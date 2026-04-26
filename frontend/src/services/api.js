const API_BASE_URL = "http://localhost:8000";

async function handleResponse(response) {
  if (!response.ok) {
    const errorBody = await response.json().catch(() => ({}));
    throw new Error(errorBody.detail || "API request failed");
  }
  return response.json();
}

export async function fetchInteractions() {
  const response = await fetch(`${API_BASE_URL}/interactions`);
  return handleResponse(response);
}

export async function createInteraction(payload) {
  const response = await fetch(`${API_BASE_URL}/interactions`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  return handleResponse(response);
}

export async function updateInteraction(id, payload) {
  const response = await fetch(`${API_BASE_URL}/interactions/${id}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  return handleResponse(response);
}

export async function sendAIChat(payload) {
  const response = await fetch(`${API_BASE_URL}/ai/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  return handleResponse(response);
}
