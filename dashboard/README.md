# Dashboard

React 18 + Vite 5 + TypeScript operator console for the drone. It talks to the
FastAPI backend over REST and four WebSocket channels, and is served from
`dashboard/dist` by the same backend process in production.

## Requirements

- Node.js 18 or newer (CI uses Node 20)
- The backend running on `http://localhost:8000`

## Development

```bash
npm ci
npm run dev
```

Vite proxies `/api` and `/ws` (including the WebSocket upgrade) to
`http://localhost:8000`, so start the backend first:

```bash
python -m drone.main --config config/development.yaml
```

## Build and check

```bash
npm run typecheck   # tsc --noEmit
npm run build       # writes dashboard/dist
npm run preview     # serve the production build locally
```

The production build is deployed with `scripts/install_pi.sh`, and nginx serves
the API and the built dashboard together on port 80.

## Pages

| Page | Purpose |
|---|---|
| `LiveView` | Live video, telemetry and command bar |
| `DroneView` | 3-D vehicle view and flight modes |
| `MissionPlanner` | Boundary import, survey generation and mission control |
| `PlantHealth` | Crop-disease analysis results |
| `DiseaseGallery` | Stored disease captures |
| `FlightHealth` | Preflight, telemetry health and safety banner |
| `Logs` | Event and runtime logs |

Shared components live in `src/components/`, API/WebSocket clients in
`src/services/`, and map helpers in `src/map/`.
