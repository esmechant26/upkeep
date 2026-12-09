import { useCallback, useEffect, useState } from "react";

export function useResource(fetchResource) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [revision, setRevision] = useState(0);

  useEffect(() => {
    let active = true;

    async function load() {
      setLoading(true);
      setError(null);

      try {
        const result = await fetchResource();

        if (active) {
          setData(result);
        }
      } catch (err) {
        if (active) {
          setError(err.message || "Unable to load data.");
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    }

    load();

    return () => {
      active = false;
    };
  }, [fetchResource, revision]);

  const refresh = useCallback(() => {
    setRevision((previous) => previous + 1);
  }, []);

  return {
    data,
    setData,
    loading,
    error,
    refresh,
  };
}
