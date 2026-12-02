export function formatDuration(seconds) {
  const s = Math.round(seconds);
  if (s < 60) return `${s} s`;
  const m = Math.floor(s / 60);
  const r = s % 60;
  return r ? `${m} min ${r} s` : `${m} min`;
}
export function formatDistance(m) {
  return `${Math.round(m * 10) / 10} m`;
}
export function titleCase(s) {
  return (s || "").replace(/_/g, " ").replace(/^\w/, (c) => c.toUpperCase());
}
