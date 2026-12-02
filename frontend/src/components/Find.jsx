import { useEffect, useMemo, useState } from "react";
import { api } from "../api";
import { titleCase } from "../format";

function useDebounced(value, ms = 250) {
  const [v, setV] = useState(value);
  useEffect(() => {
    const t = setTimeout(() => setV(value), ms);
    return () => clearTimeout(t);
  }, [value, ms]);
  return v;
}

export default function Find({ onDirections, hasLocation, goLocate }) {
  const [mode, setMode] = useState("rooms"); // rooms | items
  const [search, setSearch] = useState("");
  const [buildingId, setBuildingId] = useState("");
  const [type, setType] = useState(""); // facility_type or asset_type
  const [buildings, setBuildings] = useState([]);
  const [results, setResults] = useState([]);
  const [status, setStatus] = useState("loading");
  const [error, setError] = useState("");
  const q = useDebounced(search);

  useEffect(() => {
    api.listBuildings().then(setBuildings).catch(() => {});
  }, []);

  useEffect(() => {
    let live = true;
    setStatus("loading");
    const req =
      mode === "rooms"
        ? api.listFacilities({ search: q, building_id: buildingId, facility_type: type })
        : api.listAssets({ search: q, asset_type: type });
    req
      .then((r) => live && (setResults(r), setStatus("ok"), setError("")))
      .catch((e) => live && (setError(e.message), setStatus("error")));
    return () => { live = false; };
  }, [mode, q, buildingId, type]);

  const typeChips = useMemo(
    () => (mode === "rooms" ? [...new Set(results.map((r) => r.facility_type))] : ["physical", "digital"]),
    [mode, results]
  );

  function switchMode(m) {
    setMode(m);
    setType("");
  }

  return (
    <section className="screen">
      <h1>Find a place or item</h1>

      <div className="seg" role="tablist" aria-label="What are you looking for">
        <button role="tab" aria-selected={mode === "rooms"} onClick={() => switchMode("rooms")}>Rooms</button>
        <button role="tab" aria-selected={mode === "items"} onClick={() => switchMode("items")}>Equipment & resources</button>
      </div>

      <label className="sr-only" htmlFor="search">Search</label>
      <input id="search" type="search" value={search} onChange={(e) => setSearch(e.target.value)} placeholder={mode === "rooms" ? "Room name or code" : "e.g. 3D printer, MATLAB"} />

      <div className="filters">
        {mode === "rooms" && buildings.length > 1 && (
          <select value={buildingId} onChange={(e) => setBuildingId(e.target.value)} aria-label="Building">
            <option value="">All buildings</option>
            {buildings.map((b) => <option key={b.id} value={b.id}>{b.name}</option>)}
          </select>
        )}
        <div className="chips">
          <button className={"chip" + (type === "" ? " on" : "")} onClick={() => setType("")}>All</button>
          {typeChips.map((t) => (
            <button key={t} className={"chip" + (type === t ? " on" : "")} onClick={() => setType(t === type ? "" : t)}>{titleCase(t)}</button>
          ))}
        </div>
      </div>

      {!hasLocation && (
        <p className="note">
          Directions need a starting point. <button className="link" onClick={goLocate}>Set where you are</button>
        </p>
      )}

      {status === "error" && <p className="note error" role="alert">{error}</p>}
      {status === "ok" && results.length === 0 && <p className="note">Nothing matches. Try a shorter search or clear the filters.</p>}

      <ul className="cards" aria-busy={status === "loading"}>
        {results.map((r) => (mode === "rooms" ? (
          <Card key={"f" + r.id} title={r.name} badge={r.room_code} meta={`${titleCase(r.facility_type)} · ${r.floor_name}, ${r.building_name}`} body={r.description} can={r.navigation_available} onGo={() => onDirections("facility", r.id, r.name)} />
        ) : (
          <Card
            key={"a" + r.id}
            title={r.name}
            meta={[titleCase(r.asset_type), r.category, r.facility && `in ${r.facility.name} (${r.facility.floor_name})`].filter(Boolean).join(" · ")}
            body={r.description}
            link={r.resource_url}
            can={r.navigation_available}
            digitalOnly={!r.facility}
            onGo={() => onDirections("asset", r.id, r.name)}
          />
        )))}
      </ul>
    </section>
  );
}

function Card({ title, badge, meta, body, can, onGo, link, digitalOnly }) {
  return (
    <li className="card">
      <div className="card-head">
        <h2>{title}</h2>
        {badge && <span className="badge">{badge}</span>}
      </div>
      <p className="meta">{meta}</p>
      {body && <p>{body}</p>}
      <div className="card-actions">
        {can ? (
          <button className="btn primary" onClick={onGo}>Directions</button>
        ) : (
          <span className="muted">{digitalOnly ? "Online resource, no room to walk to" : "Directions aren't available yet"}</span>
        )}
        {link && <a className="btn" href={link} target="_blank" rel="noreferrer">Open</a>}
      </div>
    </li>
  );
}
