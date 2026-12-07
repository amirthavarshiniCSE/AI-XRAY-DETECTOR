import { useEffect, useState } from 'react';

/** Fetches a private file with the auth header and exposes it as a temporary in-memory URL. */
export function useBlobUrl(loader, deps) {
  const [state, setState] = useState({ url: null, failed: false });
  useEffect(() => {
    let current = true;
    let url;
    setState({ url: null, failed: false });
    loader()
      .then((blob) => {
        if (!current) return;
        url = URL.createObjectURL(blob);
        setState({ url, failed: false });
      })
      .catch(() => current && setState({ url: null, failed: true }));
    return () => {
      current = false;
      if (url) URL.revokeObjectURL(url);
    };
  }, deps);
  return state;
}
