# Config Directory

- `settings.default.json`: app defaults. On first launch, Electron copies this to the user directory (macOS: `~/Library/Application Support/Tip/settings.json`). Includes LLM settings, shortcuts, and feature flags like `features.guiAgentEnabled`, `features.youtuAgentEnabled`, and `features.youtuAgentConfig`.
- `settings.schema.json`: JSON Schema for settings used by Electron and the Python sidecar.
- `youtu-agent/configs`: built-in Youtu-Agent Hydra configs (default `agents/simple/base`, examples like `agents/examples/file_manager` with tool/model configs). PyInstaller bundles this directory into the sidecar build, and `YoutuAgentService` discovers it at runtime.
