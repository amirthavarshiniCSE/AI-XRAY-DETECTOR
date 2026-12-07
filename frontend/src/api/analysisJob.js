import { reportsApi } from './reports';

// The running analysis, held in memory only: the X-ray is never put in browser storage or history.
let job = null;

export function startAnalysis(patientId, file) {
  const promise = reportsApi.predict(patientId, file);
  promise.catch(() => {}); // the loading page reports the error
  job = { patientId, promise };
}

export const currentAnalysis = () => job;
export const clearAnalysis = () => {
  job = null;
};
