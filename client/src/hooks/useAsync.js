import { useCallback, useRef, useState } from "react";

export function useAsync() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const pendingRequests = useRef(0);
  const latestRequest = useRef(0);

  const execute = useCallback(async (operation) => {
    const requestId = ++latestRequest.current;

    pendingRequests.current += 1;

    setLoading(true);
    setError(null);

    try {
      return await operation();
    } catch (err) {
      if (requestId === latestRequest.current) {
        setError(err.message || "Something went wrong.");
      }

      throw err;
    } finally {
      pendingRequests.current -= 1;

      if (pendingRequests.current === 0) {
        setLoading(false);
      }
    }
  }, []);

  const clearError = useCallback(() => {
    setError(null);
  }, []);

  return {
    execute,
    loading,
    error,
    clearError,
  };
}
