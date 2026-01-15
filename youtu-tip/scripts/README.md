# Scripts

Cross-platform helper scripts:
- `dev.sh`: starts Electron (`pnpm --filter electron dev`) and the Python sidecar (`poetry run uvicorn`) in parallel.
- `package.sh`: unified packaging flow (placeholder for phase 8).

`pnpm run dev` calls `dev.sh`. Packaging still uses `build-placeholder.cjs` until a real script is added.
