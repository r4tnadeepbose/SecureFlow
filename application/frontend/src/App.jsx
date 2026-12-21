import React, { useState, useEffect } from "react";

function App() {
  const [health, setHealth] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetch("http://localhost:8000/health")
      .then((res) => res.json())
      .then((data) => setHealth(data))
      .catch((err) => setError(err.message));
  }, []);

  return (
    <div style={{ fontFamily: "system-ui, sans-serif", padding: 24 }}>
      <h1>SecureFlow &mdash; AppSec Demo</h1>
      <p>3-tier app: React frontend &rarr; FastAPI backend &rarr; PostgreSQL</p>
      {health ? (
        <div style={{ color: "green" }}>
          <strong>Backend status:</strong> {JSON.stringify(health)}
        </div>
      ) : error ? (
        <div style={{ color: "red" }}>
          <strong>Backend unreachable:</strong> {error}
        </div>
      ) : (
        <p>Checking backend...</p>
      )}
    </div>
  );
}

export default App;
