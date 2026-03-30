---
title: "Spec: evrycallnote"
date: 2026-03-30
status: draft
type: spec
tags: [spec, evrycallnote, tauri, whisper, supabase]
related: ["[[docs/_index]]", "[[research/gravacao-calls-meet]]", "[[projects/llm-local/index]]"]
---

## Problema

Gravar calls (Meet, Zoom, Discord) de forma invisível, transcrever, identificar quem falou, resumir, e salvar como nota estruturada no vault Obsidian. 100% local, cross-platform (Mac + Linux), com opção de processar remotamente via Tailscale.

## User Stories

### US-1: Gravar uma call
**As** a developer numa call, **I want** clicar um botão pra gravar sistema+mic, **so that** capturo a conversa inteira sem trocar de app.

- AC-1.1: Botão "Start Recording" captura áudio do sistema (o que ouço) + microfone (o que falo) num único arquivo
- AC-1.2: Botão "Stop" encerra e salva o áudio raw
- AC-1.3: Indicador visual (timer + pulse vermelho) visível durante toda gravação
- AC-1.4: Erro de áudio (sem device, disco cheio) aparece em < 3s com ação recuperável

### US-2: Processar gravação em nota estruturada
**As** a user que acabou uma call, **I want** que o app transcreva, diarize e resuma automaticamente, **so that** tenho nota usável sem esforço manual.

- AC-2.1: Processamento inicia automaticamente após stop (configurável)
- AC-2.2: Transcrição lida com mix pt-br + en e produz segmentos com speaker labels
- AC-2.3: Resumo gerado com pontos-chave + action items + decisões
- AC-2.4: Progresso visível: normalizing → transcribing → diarizing → summarizing → done

### US-3: Escolher modo de processamento
**As** a user com GPU desktop e server remoto, **I want** escolher local ou remoto, **so that** uso o melhor hardware disponível.

- AC-3.1: Toggle Local/Remote nos settings com URL do server Tailscale
- AC-3.2: Local usa whisper.cpp + pyannote + Ollama na mesma máquina
- AC-3.3: Remote envia áudio pro server via Tailscale e recebe resultado
- AC-3.4: Se modo selecionado indisponível, erro claro antes de processar

### US-4: Buscar e navegar notas
**As** a user com muitas calls, **I want** dashboard com lista, busca e detalhe, **so that** encontro info de calls passadas rápido.

- AC-4.1: Lista de notas por data (newest first) com título, data, duração, speakers
- AC-4.2: Busca full-text em títulos, transcrições e resumos (< 2s pra 1000 notas)
- AC-4.3: Detalhe: resumo + transcrição diarizada + player de áudio
- AC-4.4: Click num segmento da transcrição pula o player pro timestamp

### US-5: Exportar pro vault Obsidian
**As** a Obsidian user, **I want** nota exportada como markdown com YAML frontmatter, **so that** integra no vault e funciona com Dataview.

- AC-5.1: Markdown com frontmatter: title, date, duration, speakers, tags, type, status, related
- AC-5.2: Body: resumo, decisões, action items, transcrição diarizada com timestamps
- AC-5.3: Path configurável (default: vault/research/meetings/)
- AC-5.4: Export automático após processamento (configurável)

### US-6: Persistir dados no Supabase
**As** o único user, **I want** dados no Supabase Cloud, **so that** persisto sem rodar infra local.

- AC-6.1: Setup pede Supabase URL + keys (armazenados no OS keychain)
- AC-6.2: Metadata no Postgres, áudio comprimido no Storage
- AC-6.3: App funciona offline pra gravação; sync quando rede disponível

### US-7: Notificação quando pronto
**As** a user que processa em background, **I want** notificação quando nota ficar pronta, **so that** não preciso ficar olhando.

- AC-7.1: Notificação nativa do OS quando processamento completa ou falha
- AC-7.2: Webhook opcional (Discord, Slack, n8n)
- AC-7.3: Notificações desativável nos settings

## Escopo

### In
- Desktop app Mac + Linux (Tauri v2 + Svelte 5)
- Captura system audio + mic (PipeWire monitor no Linux, ScreenCaptureKit no Mac)
- Pipeline local: whisper.cpp (Vulkan/Metal) + pyannote + Ollama
- Pipeline remoto: FastAPI server over Tailscale
- Supabase Cloud (Postgres + Storage)
- Dashboard: lista, busca full-text, detalhe com player
- Markdown export (Obsidian-compatible YAML frontmatter)
- Mix pt-br/en transcription
- Diarização (Speaker 1, Speaker 2)
- Multiple LLM support (Ollama default, Claude API, OpenAI)
- Job queue sequencial
- Dark mode, clean modern (Linear style)
- Single-user, API key auth
- Webhook notifications
- Docker compose pro server
- .dmg + .AppImage packaging
- MIT open-source

### Out
- Windows support
- Mobile app
- Multi-user / team features
- Live transcription durante a call
- Video recording
- Calendar integration
- CRM integration
- Speaker name identification (é "Speaker 1", não "João")
- End-to-end encryption

### Deferred (v2+)
- Speaker name mapping persistente
- Auto-tagging via LLM
- Batch reprocessing com modelos novos
- Global hotkey pra start/stop
- CLI companion headless
- Custom prompt templates pra summary
- Audio trimming pre-processing
- Export PDF / Notion / Google Docs

## Requisitos Técnicos

### Stack

| Camada | Tecnologia |
|---|---|
| Desktop app | Tauri v2 (Rust + webview) |
| GUI | Svelte 5 + TailwindCSS |
| Processing | Python 3.11+ (sidecar ou server) |
| API server | FastAPI |
| Database | Supabase Cloud (Postgres + Storage) |
| Transcription | whisper.cpp (Vulkan Linux, Metal Mac) |
| Diarization | pyannote.audio 4.0 |
| Summarization | Ollama (default) + Claude/OpenAI (alternativa) |
| Audio capture | cpal (Rust) + PipeWire monitor / ScreenCaptureKit |
| Packaging | .dmg, .AppImage, Docker |

### Constraints técnicas

- **System audio loopback:** PipeWire monitor source no Linux, ScreenCaptureKit no Mac. cpal sozinho não resolve — precisa de lógica OS-specific pra capturar o que o user ouve
- **Python sidecar lifecycle:** Tauri precisa matar processo filho ao fechar. Usar `tauri-sidecar-manager` plugin ou `Arc<Mutex<Child>>` com handler on_window_event
- **PyInstaller bundle:** ~800MB-1.2GB otimizado (torch CPU + pyannote). Modelos baixados separado na primeira execução
- **whisper.cpp:** distribuir binário pré-compilado via `externalBin` no Tauri. Não pedir user pra compilar
- **HuggingFace token:** necessário pro pyannote na primeira execução. UI de onboarding explícita
- **GPU sequencial:** NUNCA rodar whisper + pyannote + ollama em paralelo. Pipeline sequencial, descarrega modelo anterior antes de carregar o próximo
- **Supabase Storage:** comprimir WAV → opus antes de upload (150MB → 15MB). Free tier = 50MB/arquivo

### Progresso real-time
- Modo local: SSE do FastAPI sidecar (sem dependência de rede)
- Modo remote: Supabase Realtime subscriptions na tabela jobs

### Referências de implementação
- `Zackriya-Solutions/meetily` — Tauri v2 + whisper-rs + cpal
- `silverstein/minutes` — Tauri v2 + pyannote-rs + cpal
- `dieharders/example-tauri-v2-python-server-sidecar` — pattern sidecar
- `AlanSynn/vue-tauri-fastapi-sidecar-template` — template funcional

## Data Model

### CallNote (entidade principal)
- id, title (editável), recorded_at, duration_seconds
- audio_file_path (Supabase Storage, opus comprimido)
- processing_mode (local | remote), processing_status (state machine)
- source (local | remote | upload)

### Transcript
- call_note_id (FK), raw_text (plain text pra busca)
- segments: [{speaker, start, end, text}]
- language_detected

### Summary
- call_note_id (FK), summary_text
- decisions[], action_items[], key_points[], open_questions[]
- model_used, prompt_version

### Job (fila de processamento)
- id, call_note_id (FK), status (state machine), progress (0-100)
- error_message, started_at, completed_at
- State machine: queued → normalizing → transcribing → diarizing → summarizing → saving → done | error

### Config (local, não no Supabase)
- Armazenado em `~/.evrycallnote/config.toml` (não-sensível)
- Secrets no OS keychain (Supabase keys, HF token, API keys)

## Edge Cases & Security (MUST HANDLE)

### Pipeline
- **Silêncio:** detectar >95% silence via ffmpeg silencedetect, abortar pipeline early
- **Calls longas (3h+):** chunk em segmentos de 30min, summarize per-chunk + meta-summary
- **Pipeline parcial:** state machine per-step, cada step salva output independente. Transcript sem summary é válido
- **Crash durante gravação:** streaming write pro disco (flush cada 5-10s), temp file com atomic rename. Recovery de orphaned recordings no próximo launch
- **VRAM exhaustion:** pipeline sequencial, descarrega modelo anterior. Config `max_vram_gb: 14`
- **Ollama não rodando:** health check antes do pipeline. Oferecer skip summary
- **ffmpeg missing:** check na startup, bundlar com o app

### Rede
- **Supabase unreachable:** offline-first. Salva local PRIMEIRO, sync async. Retry queue. UI mostra "3 pending upload"
- **Network fail no remote:** chunked upload com resume, retry 3x com backoff
- **Vault path inválido:** validar na startup E antes de cada write. Fallback pra `~/evrycallnote/output/`

### Segurança
- **Credentials:** OS keychain (macOS Keychain, Linux libsecret). NUNCA em TOML plaintext
- **Repo leak:** `.gitignore` com *.toml, .env, pre-commit hook pra scan de keys. `config.example.toml`
- **Supabase content:** texto claro, RLS policies, confia no Supabase. Compliance pesado = self-host
- **Audio em trânsito:** Tailscale WireGuard encryption. Suficiente
- **HF token:** read-only, usado só no setup, pode remover depois

### Retenção
- Local: auto-delete áudio WAV após 7 dias (configurável)
- Supabase: sem auto-delete (user gerencia manualmente)
- Delete cascade: deletar nota = deleta áudio + transcript + summary

### Device
- **Audio device muda mid-recording:** monitor eventos PipeWire/CoreAudio, pausar e notificar
- **Disk cheio:** pre-check espaço antes de gravar, warn < 1GB
- **Sleep/hibernate:** salvar o que tem, notificar, não tentar resumir

### Retry
- Jobs falhados: auto-retry 3x com exponential backoff
- Partial results salvos e visíveis (transcript sem summary OK)
- Após 3 falhas: erro final, user pode re-trigger manual

### Legal
- Disclaimer no README: responsabilidade do usuário
- App não é polícia de consent

## Complexidade

| Componente | Rating |
|---|---|
| Tauri app shell | simples |
| Audio — microfone (cpal) | moderado |
| Audio — system loopback | **complexo** |
| Python sidecar management | moderado |
| whisper.cpp integration | simples |
| pyannote diarization | moderado |
| Ollama summarization | simples |
| Supabase persistence | simples |
| Real-time progress (SSE + Realtime) | moderado |
| Dashboard UI (Svelte) | moderado |
| Vault markdown output | simples |
| Server mode (FastAPI) | moderado |
| Packaging (.dmg, .AppImage, Docker) | moderado |

**Risco mais alto:** system audio loopback cross-platform.

## Success Criteria

1. Gravar call no Linux, processar local, nota aparece no vault em < 15 min pra 1h de call
2. Gravar no Mac, enviar pro Linux server via Tailscale, nota aparece em < 15 min
3. Dashboard mostra todas as notas com busca full-text funcional
4. Upload de arquivo existente funciona (pra áudio gravado por outro meio)
5. `pip install evrycallnote-server` + app desktop funciona out of the box
6. App lida com falhas graciosamente (offline, GPU OOM, Ollama down)

---

← Voltar: [[docs/_index]]
