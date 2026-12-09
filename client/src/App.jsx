import { useState } from "react";

import { healthApi } from "./services/api";
import { useAsync } from "./hooks/useAsync";

import "./App.css";

function App() {
  const [status, setStatus] = useState(null);
  const { execute, loading, error } = useAsync();

  async function checkConnection() {
    setStatus(null);

    try {
      const data = await execute(healthApi.check);
      setStatus(data.status);
    } catch {
      // Error is managed by useAsync.
    }
  }

  return (
    <main>
      <h1>Upkeep</h1>

      <button onClick={checkConnection} disabled={loading}>
        {loading ? "Checking..." : "Check backend connection"}
      </button>

      {status && <p>Backend status: {status}</p>}

      {error && <p role="alert">{error}</p>}
    </main>
  );
}

export default App;
