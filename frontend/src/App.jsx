import { useCallback, useEffect, useState } from "react";
import { api } from "./api";
import Locate from "./components/Locate";
import Find from "./components/Find";
import Route from "./components/Route";
import Account from "./components/Account";

const TABS = [
  ["here", "Here"],
  ["find", "Find"],
  ["route", "Route"],
  ["account", "Account"],
];

function load(key) {
  try { return JSON.parse(sessionStorage.getItem(key)); } catch { return null; }
}
function save(key, val) {
  try { sessionStorage.setItem(key, JSON.stringify(val)); } catch { /* storage unavailable */ }
}

export default function App() {
  const [tab, setTab] = useState("here");
  const [location, setLocation] = useState(() => load("location"));
  const [destination, setDestination] = useState(null); // {type, id, name}
  const [options, setOptions] = useState({ metric: "distance", stair_free: false });
  const [route, setRoute] = useState(null);
  const [status, setStatus] = useState("idle");
  const [error, setError] = useState("");
  const [user, setUser] = useState(null);

  // Opening the app from a QR link like /?cp=INDOOR01-GF-ENT sets the location.
  useEffect(() => {
    const cp = new URLSearchParams(window.location.search).get("cp");
    if (cp) api.identifyCheckpoint(cp).then((c) => { setLocation(c); save("location", c); setTab("find"); }).catch(() => {});
  }, []);

  const located = (c) => { setLocation(c); save("location", c); setTab("find"); };

  const calc = useCallback(async () => {
    if (!location || !destination) return;
    setStatus("loading");
    setError("");
    try {
      setRoute(await api.calculateRoute({
        start_checkpoint_code: location.code,
        destination_type: destination.type,
        destination_id: destination.id,
        metric: options.metric,
        stair_free: options.stair_free,
      }));
      setStatus("ok");
    } catch (e) {
      setRoute(null);
      setStatus("error");
      setError(
        e.status === 409 ? `No route is available. ${e.message}` : e.message
      );
    }
  }, [location, destination, options]);

  useEffect(() => { if (tab === "route") calc(); }, [calc, tab]);

  function directions(type, id, name) {
    setDestination({ type, id, name });
    setRoute(null);
    setTab(location ? "route" : "here");
  }

  return (
    <div className="app">
      <header className="top">
        <span className="brand">Navig8</span>
        <button className="you-are-here" onClick={() => setTab("here")}>
          {location ? <><i aria-hidden="true" />{location.label}, {location.floor_name}</> : "Location not set"}
        </button>
      </header>

      <main>
        {tab === "here" && <Locate location={location} onLocated={located} onNext={() => setTab("find")} />}
        {tab === "find" && <Find onDirections={directions} hasLocation={!!location} goLocate={() => setTab("here")} />}
        {tab === "route" && (
          <Route
            route={route} destination={destination} status={status} error={error}
            options={options} setOptions={setOptions} recalc={calc}
            goFind={() => setTab("find")} goLocate={() => setTab("here")} hasLocation={!!location}
          />
        )}
        {tab === "account" && <Account user={user} setUser={setUser} />}
      </main>

      <nav className="tabs" aria-label="Main">
        {TABS.map(([id, label]) => (
          <button key={id} aria-current={tab === id ? "page" : undefined} onClick={() => setTab(id)}>{label}</button>
        ))}
      </nav>
    </div>
  );
}
