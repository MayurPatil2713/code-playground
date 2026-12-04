const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';
async function get(path) {
  const response = await fetch(`${API_BASE}${path}`);
  if (!response.ok) throw new Error(`API request failed (${response.status})`);
  return response.json();
}
export const api = {
  health: () => get('/api/health'), summary: () => get('/api/analytics/summary'),
  colors: () => get('/api/analytics/colors'), types: () => get('/api/analytics/types'),
  directions: () => get('/api/analytics/directions'), events: () => get('/api/events?limit=25')
};
