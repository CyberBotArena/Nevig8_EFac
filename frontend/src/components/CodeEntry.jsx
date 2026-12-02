import { useEffect, useRef, useState } from "react";

// Reads a QR code with the camera (where the browser supports BarcodeDetector)
// and always offers typing the code as a fallback.
// A scanned QR may contain either the bare code or a URL with ?cp=CODE.
export function extractCode(raw) {
  const text = (raw || "").trim();
  try {
    const u = new URL(text);
    return u.searchParams.get("cp") || text;
  } catch {
    return text;
  }
}

const canScan = typeof window !== "undefined" && "BarcodeDetector" in window && !!navigator.mediaDevices?.getUserMedia;

export default function CodeEntry({ onCode, busy, submitLabel = "Use this code", placeholder = "e.g. INDOOR01-GF-ENT" }) {
  const [value, setValue] = useState("");
  const [scanning, setScanning] = useState(false);
  const [camError, setCamError] = useState("");
  const videoRef = useRef(null);

  useEffect(() => {
    if (!scanning) return;
    let stream;
    let raf;
    let stopped = false;
    (async () => {
      try {
        stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "environment" } });
        if (stopped) return stream.getTracks().forEach((t) => t.stop());
        const video = videoRef.current;
        video.srcObject = stream;
        await video.play();
        const detector = new window.BarcodeDetector({ formats: ["qr_code"] });
        const tick = async () => {
          if (stopped) return;
          try {
            const found = await detector.detect(video);
            if (found.length) {
              stopped = true;
              setScanning(false);
              onCode(extractCode(found[0].rawValue));
              return;
            }
          } catch {
            /* frame not ready yet */
          }
          raf = requestAnimationFrame(tick);
        };
        tick();
      } catch {
        setCamError("Camera isn't available. Type the code printed under the QR instead.");
        setScanning(false);
      }
    })();
    return () => {
      stopped = true;
      cancelAnimationFrame(raf);
      stream?.getTracks().forEach((t) => t.stop());
    };
  }, [scanning]); // eslint-disable-line react-hooks/exhaustive-deps

  return (
    <div className="code-entry">
      {scanning && (
        <div className="scanner">
          <video ref={videoRef} playsInline muted />
          <div className="scanner-frame" aria-hidden="true" />
          <button type="button" className="btn ghost on-dark" onClick={() => setScanning(false)}>
            Cancel scan
          </button>
        </div>
      )}
      {!scanning && canScan && (
        <button type="button" className="btn primary block" onClick={() => { setCamError(""); setScanning(true); }}>
          Scan QR code
        </button>
      )}
      {camError && <p className="note warn" role="alert">{camError}</p>}
      <form
        className="row"
        onSubmit={(e) => {
          e.preventDefault();
          if (value.trim()) onCode(extractCode(value));
        }}
      >
        <label className="sr-only" htmlFor="code-input">Checkpoint code</label>
        <input id="code-input" value={value} onChange={(e) => setValue(e.target.value)} placeholder={placeholder} autoCapitalize="characters" autoComplete="off" spellCheck="false" />
        <button className="btn" disabled={busy || !value.trim()}>{busy ? "Checking…" : submitLabel}</button>
      </form>
    </div>
  );
}
