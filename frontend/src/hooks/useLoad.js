import { useEffect, useState } from 'react';

/** Loads data on mount and whenever `deps` change; ignores out-of-date responses. */
export function useLoad(loader, deps = []) {
  const [state, setState] = useState({ data: null, error: null, loading: true });
  const [version, setVersion] = useState(0);
  useEffect(() => {
    let current = true;
    setState((s) => ({ ...s, error: null, loading: true }));
    loader()
      .then((data) => current && setState({ data, error: null, loading: false }))
      .catch((error) => current && setState({ data: null, error, loading: false }));
    return () => {
      current = false;
    };
  }, [...deps, version]);
  return {
    ...state,
    reload: () => setVersion((v) => v + 1),
    setData: (data) => setState({ data, error: null, loading: false }),
  };
}
