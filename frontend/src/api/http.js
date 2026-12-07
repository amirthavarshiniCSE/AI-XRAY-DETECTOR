// Low-level fetch wrapper. The base URL comes from the environment, never from code.
import { tokenStore } from './tokenStore';

const BASE = (import.meta.env.VITE_API_URL || '').replace(/\/$/, '');

export class ApiError extends Error {
  constructor(message, status, details = []) {
    super(message);
    this.status = status;
    this.details = details;
  }
}

async function send(path, { method = 'GET', body, form } = {}) {
  const headers = {};
  const token = tokenStore.get();
  if (token) headers.Authorization = `Bearer ${token}`;
  if (body) headers['Content-Type'] = 'application/json';
  let response;
  try {
    response = await fetch(`${BASE}/api${path}`, { method, headers, body: form || (body && JSON.stringify(body)) });
  } catch {
    throw new ApiError('Cannot reach the server. Check that the backend is running.', 0);
  }
  if (!response.ok) {
    const error = (await response.json().catch(() => null))?.error;
    // An expired or revoked session signs the user out everywhere in the UI.
    if (response.status === 401 && token) window.dispatchEvent(new Event('cxr:signed-out'));
    throw new ApiError(error?.message || `Request failed (${response.status}).`, response.status, error?.details);
  }
  return response;
}

export const json = async (path, options) => (await (await send(path, options)).json()).data;
export const blob = async (path) => (await send(path)).blob();
export const enc = encodeURIComponent;

export function query(params) {
  const entries = Object.entries(params).filter(([, v]) => v !== undefined && v !== null && v !== '');
  return entries.length ? `?${new URLSearchParams(entries)}` : '';
}
