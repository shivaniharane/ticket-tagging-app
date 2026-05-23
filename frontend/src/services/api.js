const BASE_URL = window.location.port === '5173' 
  ? 'http://localhost:8000'
  : '/api';

export async function classifyTicket(ticketData) {
  const response = await fetch(`${BASE_URL}/classify`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(ticketData),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || "Classification failed");
  }

  return response.json();
}

export async function fetchStats() {
  const response = await fetch(`${BASE_URL}/stats`);
  if (!response.ok) throw new Error("Failed to fetch stats");
  return response.json();
}

export async function fetchTickets() {
  const response = await fetch(`${BASE_URL}/tickets`);
  if (!response.ok) throw new Error("Failed to fetch tickets");
  return response.json();
}

export async function checkHealth() {
  const response = await fetch(`${BASE_URL}/health`);
  return response.json();
}