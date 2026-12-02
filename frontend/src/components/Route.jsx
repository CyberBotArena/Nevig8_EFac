import { useEffect, useMemo, useState } from "react";
import { api } from "../api";
import { formatDistance, formatDuration, titleCase } from "../format";
import RouteMap from "./RouteMap";
import CodeEntry from "./CodeEntry";

export default function Route({ route, destination, status, error, options, setOptions, recalc, goFind, goLocate, hasLocation }) {
  const floors = useMemo(() => {
    if (!route) return [];
    const seen = new Map();
    route.path.forEach((n) => !seen.has(n.floor_id) && seen.set(n.floor_id, n.floor_name));
    return [...seen].map(([id, name]) => ({ id, name }));
  }, [route]);
  const [floorId, setFloorId] = useState(null);
  const [step, setStep] = useState(0);

  useEffect(() => {
    setFloorId(floors[0]?.id ?? null);
    setStep(0);
  }, [route]); // eslint-disable-line react-hooks/exhaustive-deps

  if (!destination) {
    return (
      <section className="screen">
        <h1>Route</h1>
        <p className="lede">Choose a destination first and your route will show up here.</p>
        <button className="btn primary" onClick={goFind}>Find a place</button>
      </section>
    );
  }
  if (!hasLocation) {
    return (
      <section className="screen">
        <h1>To {destination.name}</h1>
        <p className="lede">Tell us where you're standing and we'll plan the route.</p>
        <button className="btn primary" onClick={goLocate}>Set where you are</button>
      </section>
    );
  }

  const active = route?.instructions[step];

  function selectStep(i) {
    setStep(i);
    const ins = route.instructions[i];
    if (ins) setFloorId(ins.floor_id);
  }

  return (
    <section className="screen">
      <h1>To {destination.name}</h1>

      <div className="options">
        <div className="seg" role="group" aria-label="Optimise route for">
          <button aria-pressed={options.metric === "distance"} onClick={() => setOptions({ ...options, metric: "distance" })}>Shortest</button>
          <button aria-pressed={options.metric === "time"} onClick={() => setOptions({ ...options, metric: "time" })}>Fastest</button>
        </div>
        <label className="check">
          <input type="checkbox" checked={options.stair_free} onChange={(e) => setOptions({ ...options, stair_free: e.target.checked })} />
          Avoid stairs
        </label>
      </div>

      {status === "loading" && <p className="note" aria-live="polite">Planning your route…</p>}
      {status === "error" && (
        <p className="note error" role="alert">
          {error} <button className="link" onClick={recalc}>Try again</button>
        </p>
      )}

      {route && status !== "error" && (
        <>
          <div className="summary">
            <div><strong>{formatDuration(route.total_time_s)}</strong><span>walking</span></div>
            <div><strong>{formatDistance(route.total_distance_m)}</strong><span>distance</span></div>
            <div><strong>{route.instructions.length}</strong><span>steps</span></div>
          </div>

          {floors.length > 1 && (
            <div className="seg floors" role="tablist" aria-label="Floor">
              {floors.map((f) => (
                <button key={f.id} role="tab" aria-selected={floorId === f.id} onClick={() => setFloorId(f.id)}>{f.name}</button>
              ))}
            </div>
          )}
          <RouteMap route={route} floorId={floorId} />
          {route.stair_free && <p className="note">This route uses lifts and step-free connections only.</p>}

          {active && (
            <div className="now" aria-live="polite">
              <p>{active.instruction}</p>
              <div className="now-nav">
                <button className="btn" disabled={step === 0} onClick={() => selectStep(step - 1)}>Back</button>
                <span>Step {step + 1} of {route.instructions.length}</span>
                <button className="btn primary" disabled={step === route.instructions.length - 1} onClick={() => selectStep(step + 1)}>Next</button>
              </div>
            </div>
          )}

          <ol className="steps">
            {route.instructions.map((ins, i) => (
              <li key={ins.step} className={i === step ? "current" : ""}>
                <button onClick={() => selectStep(i)}>
                  <span>{ins.instruction}</span>
                  <small>{formatDistance(ins.distance_m)} · {formatDuration(ins.estimated_time_s)}</small>
                </button>
              </li>
            ))}
          </ol>

          <Arrival destination={destination} route={route} />
        </>
      )}
    </section>
  );
}

function Arrival({ destination, route }) {
  const [open, setOpen] = useState(false);
  const [busy, setBusy] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  async function verify(code) {
    setBusy(true);
    setError("");
    setResult(null);
    try {
      setResult(
        await api.verifyArrival({
          destination_type: destination.type,
          destination_id: destination.id,
          scanned_checkpoint_code: code,
        })
      );
    } catch (e) {
      setError(e.status === 410 ? "That checkpoint is switched off. Scan another one nearby." : e.status === 404 ? "We don't recognise that code." : e.message);
    } finally {
      setBusy(false);
    }
  }

  if (!route.destination.arrival_confirmation_available) {
    return <p className="note">Arrival check isn't set up for this destination.</p>;
  }

  return (
    <div className="arrival">
      {!open ? (
        <button className="btn primary block" onClick={() => setOpen(true)}>I think I'm here</button>
      ) : (
        <>
          <h2>Confirm you've arrived</h2>
          <p className="lede">Scan the QR sign at the entrance of {route.destination.facility_name}.</p>
          <CodeEntry onCode={verify} busy={busy} submitLabel="Check" />
        </>
      )}
      {error && <p className="note error" role="alert">{error}</p>}
      {result && (
        <div className={"note " + (result.arrived ? "ok" : "warn")} role="status">
          <strong>{result.arrived ? "You've arrived." : "Not there yet."}</strong> {result.message}
          {!result.arrived && (
            <p className="meta">
              You scanned {result.scanned_location_name} ({result.scanned_floor_name}, {result.scanned_building_name}). {result.expected_facility_name} is nearby.
            </p>
          )}
        </div>
      )}
    </div>
  );
}
