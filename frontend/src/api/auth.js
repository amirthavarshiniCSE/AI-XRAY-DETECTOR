import { json } from './http';

export const authApi = {
  register: (body) => json('/auth/register', { method: 'POST', body }),
  login: (body) => json('/auth/login', { method: 'POST', body }),
  me: () => json('/auth/me'),
  logout: () => json('/auth/logout', { method: 'POST' }),
  deleteAccount: (password) => json('/auth/me', { method: 'DELETE', body: { password } }),
};
