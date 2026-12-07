import { json, query } from './http';

export const accountApi = {
  updateProfile: (body) => json('/account/profile', { method: 'PUT', body }),
  changePassword: (body) => json('/account/password', { method: 'PUT', body }),
  activity: (page) => json(`/account/activity${query({ page })}`),
};
