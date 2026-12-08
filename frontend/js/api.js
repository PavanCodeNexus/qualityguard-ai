/**
 * QualityGuard AI — API Client
 * All communication with the Flask backend goes through here.
 */

const API_BASE = 'http://localhost:5000';

async function apiFetch(endpoint, options = {}) {
  try {
    const res = await fetch(`${API_BASE}${endpoint}`, {
      headers: { 'Content-Type': 'application/json', ...options.headers },
      ...options,
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({ error: res.statusText }));
      throw new Error(err.error || `HTTP ${res.status}`);
    }
    return await res.json();
  } catch (e) {
    if (e.message.includes('Failed to fetch') || e.message.includes('NetworkError')) {
      throw new Error('Cannot connect to backend. Run: python run.py');
    }
    throw e;
  }
}

const API = {
  health:          () => apiFetch('/api/health'),
  summary:         () => apiFetch('/api/dashboard/summary'),
  machines:        () => apiFetch('/api/machines'),
  production:      () => apiFetch('/api/production'),
  sensorsLatest:   () => apiFetch('/api/sensors/latest'),
  timeseries:      (id) => apiFetch(`/api/sensors/timeseries/${id}`),
  analytics:       () => apiFetch('/api/quality/analytics'),
  alerts:          () => apiFetch('/api/alerts'),
  documents:       () => apiFetch('/api/documents'),
  reports:         () => apiFetch('/api/reports'),

  predict: (machineId, params) => apiFetch('/api/predictions', {
    method: 'POST',
    body: JSON.stringify({ machine_id: machineId, sensor_params: params }),
  }),

  detectAnomalies: (readings) => apiFetch('/api/anomalies/detect', {
    method: 'POST',
    body: JSON.stringify({ readings }),
  }),

  runAgents: (payload) => apiFetch('/api/agents/run', {
    method: 'POST',
    body: JSON.stringify(payload),
  }),

  chat: (message, history) => apiFetch('/api/assistant/chat', {
    method: 'POST',
    body: JSON.stringify({ message, history, include_live_data: true }),
  }),

  generateCSV: () => fetch(`${API_BASE}/api/reports/generate/csv`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{}' }),
  generatePDF: () => fetch(`${API_BASE}/api/reports/generate/pdf`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{}' }),

  uploadDocument: (formData) => fetch(`${API_BASE}/api/documents/upload`, { method: 'POST', body: formData }),
};
