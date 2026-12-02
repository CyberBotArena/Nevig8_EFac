import { useEffect, useState } from "react";
import { api } from "../api";
import CodeEntry from "./CodeEntry";

export default function Locate({ location, onLocated, onNext }) {
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [spots, setSpots] = useState([]);

  useEffect(() => {
    api.listCheckpoints().then(setSpots).catch(() => {});
  }, []);

  async function identify(code) {
    setBusy(true);
    setError("");
    try {
      onLocated(await api.identifyCheckpoint(code));
    } catch (e) {
      setError(
        e.status === 404 ? "We don't recognise that code. Check it matches the one on the wall."
        : e.status === 410 ? "That checkpoint has been switched off. Try the next one along the corridor."
        : e.message
      );
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="screen">
      <h1>Where are you?</h1>
      <p className="lede">Scan the QR sign on the nearest wall. Directions start from it.</p>

      {location && (
        <div className="here-card">
          <div>
            <strong>{location.label}</strong>
            <span>{location.floor_name}, {location.building_name}</span>
          </div>
          <button className="btn primary" onClick={onNext}>Find a place</button>
        </div>
      )}

      <CodeEntry onCode={identify} busy={busy} submitLabel="Find me" />
      {error && <p className="note error" role="alert">{error}</p>}

      {spots.length > 0 && (
        <details className="spots">
          <summary>No QR sign nearby? Pick a spot</summary>
          <ul className="list">
            {spots.map((s) => (
              <li key={s.code}>
                <button className="list-btn" onClick={() => onLocated(s)}>
                  <strong>{s.label}</strong>
                  <span>{s.floor_name} · {s.building_name}</span>
                </button>
              </li>
            ))}
          </ul>
        </details>
      )}
    </section>
  );
}
