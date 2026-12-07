export const formatDateTime = (value) => new Date(value).toLocaleString();
export const percent = (value) => `${(value * 100).toFixed(1)}%`;
export const today = () =>
  new Date(Date.now() - new Date().getTimezoneOffset() * 60000).toISOString().slice(0, 10);
