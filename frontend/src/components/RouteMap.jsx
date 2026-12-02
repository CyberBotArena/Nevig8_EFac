import { titleCase } from "../format";

// Schematic map of one floor of a route. The API only returns the nodes on the
// route (not the whole building graph), so the map is drawn from those.
const PAD = 5; // metres of padding around the path
const MIN_W = 36;
const MIN_H = 22;

const ICON = { stairs: "S", elevator: "E", entrance: "★" };

export default function RouteMap({ route, floorId }) {
  const nodes = route.path;
  const floorNodes = nodes.filter((n) => n.floor_id === floorId);
  if (!floorNodes.length) return null;

  const xs = floorNodes.map((n) => n.x);
  const ys = floorNodes.map((n) => -n.y); // flip: +y is "up" on a floor plan
  let minX = Math.min(...xs) - PAD, maxX = Math.max(...xs) + PAD;
  let minY = Math.min(...ys) - PAD, maxY = Math.max(...ys) + PAD;
  if (maxX - minX < MIN_W) { const c = (maxX + minX) / 2; minX = c - MIN_W / 2; maxX = c + MIN_W / 2; }
  if (maxY - minY < MIN_H) { const c = (maxY + minY) / 2; minY = c - MIN_H / 2; maxY = c + MIN_H / 2; }
  const w = maxX - minX, h = maxY - minY;

  // Segments on this floor, and transitions leaving/entering it.
  const segments = [];
  const transitions = [];
  for (let i = 0; i < nodes.length - 1; i++) {
    const a = nodes[i], b = nodes[i + 1];
    const edge = route.edges[i];
    if (a.floor_id === floorId && b.floor_id === floorId) segments.push([a, b]);
    else if (a.floor_id === floorId || b.floor_id === floorId) {
      const here = a.floor_id === floorId ? a : b;
      const there = a.floor_id === floorId ? b : a;
      transitions.push({ here, there, type: edge?.connection_type, leaving: a.floor_id === floorId });
    }
  }

  const gridX = [];
  for (let x = Math.ceil(minX / 5) * 5; x <= maxX; x += 5) gridX.push(x);
  const gridY = [];
  for (let y = Math.ceil(minY / 5) * 5; y <= maxY; y += 5) gridY.push(y);

  const isStart = (n) => n.node_id === route.start.node_id;
  const dest = nodes[nodes.length - 1];
  const fs = Math.max(1.5, w / 26); // label size scales with the viewBox

  return (
    <svg className="map" viewBox={`${minX} ${minY} ${w} ${h}`} role="img" aria-label={`Route map for ${floorNodes[0].floor_name}`}>
      {gridX.map((x) => <line key={"gx" + x} x1={x} x2={x} y1={minY} y2={maxY} className="grid" />)}
      {gridY.map((y) => <line key={"gy" + y} y1={y} y2={y} x1={minX} x2={maxX} className="grid" />)}

      {segments.map(([a, b], i) => (
        <line key={i} x1={a.x} y1={-a.y} x2={b.x} y2={-b.y} className="path" />
      ))}

      {floorNodes.map((n) => {
        const special = ICON[n.node_type];
        const start = isStart(n), end = n.node_id === dest.node_id;
        const t = transitions.find((tr) => tr.here.node_id === n.node_id);
        return (
          <g key={n.node_id} transform={`translate(${n.x} ${-n.y})`}>
            {end ? (
              <circle r={fs * 1.1} className="dest" />
            ) : start ? (
              <circle r={fs * 0.9} className="start" />
            ) : special || t ? (
              <rect x={-fs * 0.9} y={-fs * 0.9} width={fs * 1.8} height={fs * 1.8} rx={fs * 0.3} className="portal" />
            ) : (
              <circle r={fs * 0.38} className="node" />
            )}
            {(special || t) && !start && !end && (
              <text className="glyph" fontSize={fs * 1.1} textAnchor="middle" dy={fs * 0.38}>
                {n.node_type === "elevator" ? "E" : "S"}
              </text>
            )}
            {(start || end || t) && (
              <text className="label" fontSize={fs * 0.95} x={0} y={-fs * 1.6} textAnchor="middle">
                {start ? "You are here" : end ? n.name.replace(/ Entrance$/, "") : t.leaving ? `${titleCase(t.type)} to ${t.there.floor_name}` : `${titleCase(t.type)} from ${t.there.floor_name}`}
              </text>
            )}
          </g>
        );
      })}
    </svg>
  );
}
