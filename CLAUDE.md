# evrycallnote — Claude Code Instructions

## What This Is

Desktop app (Tauri v2) that records calls, transcribes (whisper.cpp), diarizes (pyannote), summarizes (Ollama), and saves structured notes. Cross-platform (Mac + Linux). Supabase Cloud for persistence.

## Stack

| Layer | Tech |
|---|---|
| Desktop | Tauri v2 (Rust) |
| GUI | Svelte 5 + TailwindCSS |
| Processing | Python 3.11+ (FastAPI sidecar/server) |
| DB | Supabase Cloud (Postgres + Storage) |
| Transcription | whisper.cpp (Vulkan Linux, Metal Mac) |
| Diarization | pyannote.audio 4.0 |
| Summarization | Ollama local API |
| Audio | cpal (Rust) + OS-specific loopback |

## Architecture

```
src-tauri/     → Rust: Tauri core, audio recording (cpal), sidecar management
src/           → Svelte 5: GUI (record button, dashboard, settings)
server/        → Python: FastAPI processing engine (whisper, pyannote, ollama)
```

The app has two modes:
- **Local:** Python sidecar runs on same machine, processes via GPU
- **Remote:** Sends audio to FastAPI server over Tailscale

## Key Patterns

- **Audio recording:** cpal for mic, PipeWire monitor (Linux) / ScreenCaptureKit (Mac) for system audio
- **Pipeline:** sequential GPU tasks (never parallel). Unload model before loading next
- **Progress:** SSE for local mode, Supabase Realtime for remote mode
- **Credentials:** OS keychain (never plaintext in config)
- **Offline-first:** save local first, sync to Supabase async

## Commands

```bash
# Development
cd src-tauri && cargo tauri dev          # run Tauri app
cd server && uvicorn main:app --reload   # run Python server
pnpm dev                                  # run Svelte frontend

# Build
cargo tauri build                        # build .dmg / .AppImage
docker compose build                     # build server container

# Python
uv sync                                  # install Python deps
uv run pytest                            # run Python tests
uv run ruff check server/                # lint Python
```

## Conventions

- Language: code and comments in English
- Python: ruff for linting, uv for package management, type hints everywhere
- Rust: standard cargo fmt + clippy
- Svelte: TypeScript strict, Svelte 5 runes ($state, $derived, $effect)
- Git: conventional commits (feat:, fix:, docs:, chore:)
- Config: TOML for non-sensitive, OS keychain for secrets

## Spec

Full specification: `docs/spec.md` (copied from vault)
