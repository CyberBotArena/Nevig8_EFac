# Navig8 EFac – frontend (React + Vite)

Mobile-first web app for the Navig8 EFac backend: scan a QR sign to say where you are,
search rooms/equipment, get a floor-by-floor route, and confirm arrival.

## Run it

```bash
# 1. backend (from ../backend): seed the demo data, then start the API on :8000
python -m scripts.seed
uvicorn app.main:app --reload

# 2. frontend (from this folder)
npm install
npm run dev          # http://localhost:5173
```

The dev server proxies `/api` to `http://localhost:8000` (the backend has no CORS
setup, so don't call it directly from the browser). Different backend address:
`VITE_API_TARGET=http://host:port npm run dev`.

## Try it without a printed QR

Open the **Here** tab and type a code, or use "Pick a spot". Demo codes:
`INDOOR01-GF-ENT`, `INDOOR01-GF-G01`, `INDOOR01-GF-G02`, `INDOOR01-F1-F01`, `INDOOR01-F1-F02`.
`python -m scripts.generate_qr` (in backend) makes PNG QR codes for them.
A QR that contains a link like `https://yoursite/?cp=INDOOR01-GF-ENT` also works.

Camera scanning uses the browser's BarcodeDetector (Chrome/Edge/Android, Safari recent) and
needs HTTPS or localhost; otherwise typing the code is the fallback.

## Structure

- `src/api.js` – every backend call in one place
- `src/App.jsx` – tabs, current location, destination, route state
- `src/components/` – `Locate`, `Find`, `Route` (+ arrival check), `RouteMap`, `CodeEntry` (scanner), `Account`

## For production

`npm run build` creates `dist/`. Serve it from any web server and route `/api` to the backend
(or add `CORSMiddleware` in `backend/app/main.py`).
