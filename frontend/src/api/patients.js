import { enc, json, query } from './http';

export const patientsApi = {
  search: (params = {}) => json(`/patients${query(params)}`),
  all: async () => (await json('/patients?page_size=200')).items, // for drop-down lists
  create: (body) => json('/patients', { method: 'POST', body }),
  update: (id, body) => json(`/patients/${enc(id)}`, { method: 'PUT', body }),
  remove: (id) => json(`/patients/${enc(id)}`, { method: 'DELETE' }),
};
