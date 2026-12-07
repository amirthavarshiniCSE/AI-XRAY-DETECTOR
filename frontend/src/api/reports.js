import { blob, enc, json, query } from './http';

export const reportsApi = {
  modelStatus: () => json('/model/status'),
  predict: (patientId, file) => {
    const form = new FormData();
    form.append('patient_id', patientId);
    form.append('file', file);
    return json('/predict', { method: 'POST', form });
  },
  get: (id) => json(`/reports/${enc(id)}`),
  image: (id, kind) => blob(`/reports/${enc(id)}/images/${kind}`),
  pdf: (id) => blob(`/reports/${enc(id)}/download`),
  remove: (id) => json(`/reports/${enc(id)}`, { method: 'DELETE' }),
  review: (id, body) => json(`/reports/${enc(id)}/review`, { method: 'PUT', body }),
  makeHeatmap: (id, label) => json(`/reports/${enc(id)}/heatmaps`, { method: 'POST', body: { label } }),
  heatmapImage: (id, index, kind) => blob(`/reports/${enc(id)}/heatmaps/${index}/${kind}`),
  history: (params = {}) => json(`/history${query(params)}`),
  analytics: () => json('/analytics/summary'),
};
