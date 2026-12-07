// Session token, cleared when the tab closes.
const KEY = 'cxr_token';

export const tokenStore = {
  get: () => sessionStorage.getItem(KEY),
  set: (token) => sessionStorage.setItem(KEY, token),
  clear: () => sessionStorage.removeItem(KEY),
};
