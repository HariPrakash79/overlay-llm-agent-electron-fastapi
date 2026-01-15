# Tip Electron Shell

Electron + Vite + React project that implements the full-screen overlay, global hotkeys, and IPC bridge.

## Dev Scripts

```bash
pnpm --filter electron dev      # Start Vite + Electron
pnpm --filter electron build    # Build dist and dist-electron
pnpm --filter electron test     # Run Vitest (placeholder)
```

## Directory Overview

```
src/
  main/        # Electron main process: app.ts, hotkeys, windows, IPC
  preload/     # contextBridge, exposes overlay and service APIs
  renderer/    # React + Tailwind overlay UI
  shared/      # shared constants and types between main/renderer
```

Tailwind and Vite configs live at the repo root and use path aliases like `@renderer`, `@main`, and `@shared`.
