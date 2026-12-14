# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/) and semantic versioning.

## [Unreleased]

### Added

- **Deja transcript evidence in harness `ask`**: fourth evidence source via the fleet `deja` MCP (search mode, on-demand start, `--no-deja` to skip) with synthesis precedence rules (transcripts = narrative only, verified against RAG), synthesis retry/empty-response handling, a `deja-recall` eval task, and transcript-recall guidance in the `ornith-memory` skill.
- **Deja fleet server**: registered `deja` (deja-vu binary, offline mode) in the bridge fleet for cross-agent session-history search and handoff over local transcripts from 53 coding agents (local index, no LLM, credential redaction at index time); the OpenDock OpenCode plugin entry is V1-only, so the V2-compatible MCP server path is used instead.
- **Ornith harness `serena` subcommand**: read-only report of serena version, shell-adapter registration (dotfiles `serena-shell-adapter` in the uv venv), per-project languages/ignored paths/cache age/memories derived from fleet config, fleet instance status, and optional `--health` health-checks.
- **Ornith harness clean workflow with plan/act modes**: `ornith-harness clean` inventories stale living docs (≥99 days, archives excluded) with inbound-link counts, a numbered picklist, and a hashed plan file; execution requires an explicit act-mode switch, revalidates content/links/staleness, supports `--dry-run` preview of exact `git rm` commands, is single-use, and auto-reverts to plan mode — plus a full user guide for the harness.
- **Ornith harness probe, transcripts, and evals**: `probe` reports tool-call transport/reasoning for the configured model (native on llama.cpp b13245), `ask`/`draft` append JSONL transcripts, and `evals/run.py` scores harness answers against `tasks.json` (content/citation/evidence checks, pass@k) — patterns adapted from the MIT ornith-harness repo.
- **Ornith harness**: `utilities/ornith-harness` CLI (`ask`/`draft`/`status`) gathering memory + RAG + doc-inventory evidence deterministically and synthesizing with Ornith — plus `ornith-memory`/`ornith-rag`/`ornith-docs` skills symlinked into the global agent skill dirs; drafting is read-only via direct cli-coder stdio.
- **selection-daemon Quick Paste Window**: ⌥⌘P (or menu-bar item) opens a window pre-filled from the current selection or clipboard, with the action palette as buttons and streamed results inline — the recommended workflow in terminals; Esc or ⌥⌘P again closes it.
- **selection-daemon**: native Swift menu-bar Selection Assistant backed by the local llama-router (Accessibility selection capture, config-driven actions with per-action model routing, streaming result panel, replace-in-place opt-in) replacing Cherry Studio's Selection Assistant; installed as a launchd login agent.
- **LFM3-1.7B trial preset**: added the `lfm3` alias (Q4_K_M, card sampling) to the llama-router presets on llama.cpp b13245 as a daemon-successor candidate; it remains an alternate after failing the A/B extraction gate (empty replies on some inputs, ~14× latency, empty under grammar constraints) against LFM2-1.2B-Tool, which stays the `daemon` model.
- **Per-project Serena fleet servers**: Registered `serena-prompthub`, `serena-dotfiles`, and `serena-fontforge` in `app/configs/mcp-servers.json` (absolute `serena` binary path, on-demand (`auto_start: false`), 300s proxy timeout, Serena web dashboard disabled) so bridge agents get LSP code intel per project from one registry; Serena project configs switched the `bash` language server to the external `shell-lsp` adapter for `.zsh` coverage, and direct `oraios/serena`/`headroom` registrations were removed from `.mcp.json` (stale VS Code sampling keys dropped) in favour of the fleet/bridge path.
- **On-demand QwenStack-RAG subsystem**: Added a top-level `rag/` package with incremental repository indexing, Qwen3 embeddings and reranking, grounded Ornith answers, review-only patch proposals, digest-gated CLI application restricted to `rag/**`, strict MCP tools, isolated deployment dependencies, and a dedicated non-enhancing PromptHub identity.
- **`response_format` passthrough on `/v1/chat/completions`**: structured-output requests (`json_schema`, `json_object`) are forwarded to the LLM server on both the streaming and non-streaming paths, a non-object value is rejected with 422, and the server decides which types it supports (LM Studio accepts only `json_schema`; llama.cpp-based servers such as Unsloth Studio also accept `json_object`).
- **LM Studio model loader** `app/scripts/lms-start.sh` and LaunchAgent `com.prompthub.lms.plist`: at login, start LM Studio's server and load the router's model under the `qwen3.5-4b-distill` identifier the configs use, doing nothing if it is already loaded.
- **Deploy script** `app/scripts/prompthub-update.zsh`: fast-forwards the deployed checkout, reinstalls only changed deps, restarts the LaunchAgent, and health-checks it. It refuses when an update would overwrite local edits or delete files that client configs symlink to, and supports `--dry-run`, `--stash`, and `--rollback` (via `~/.prompthub/deploy-history.log`).
- **Goose ACP provider baseline**: Updated `clients/goose/config.yaml` to keep `lmstudio` active by default while adding selectable `codex-acp`, `pi-acp`, and `claude-acp` providers plus a repo-managed Top Of Mind policy file that routes Obsidian note work through `obsidian-mcp-tools_*` instead of raw shell writes.
- **Launchctl token environment audit**: Added `scripts/system/launchctl-env-audit.sh` and `docs/guides/12-launchctl-token-env-guide.md` to compare GUI-session `launchctl` token variables against Keychain-backed values without printing secrets, sync known token env vars when needed, and unset stale launchd values explicitly.
- **`GET /v1/health` endpoint** (PR #29): Lightweight OpenAI-style health probe under the `/v1` prefix for clients that follow the LM Studio convention of pre-flight-checking `/v1/health` before issuing requests. The existing root `/health` route remains the canonical detailed status endpoint with the full supervisor snapshot, services map, and cache statistics; `/v1/health` returns a minimal `{"status": "healthy", "servers": {"total", "running", "failed"}}` payload so probes get a 200 without paying the cost of the full snapshot. Falls back to just `{"status": "healthy"}` during early startup before the supervisor is initialized.
- **Codex router tool profile**: Added a `codex` `tool_profile` in `app/configs/enhancement-rules.json` so bridge sessions can use progressive disclosure with `desktop-commander`, `context7`, and `memory` as tier-1 servers instead of falling back to the router default `full` mode.
- **Headroom MCP server removal**: Dropped the extra `headroom mcp serve` registration from `clients/codex/config.toml` and `clients/vscode/mcp.json`; both clients still use Headroom through the shared `8787` proxy path without spawning separate stdio MCP processes.
- **Headroom CLI helper wrappers**: Added `hdiff`, `hloc`, and `hsg` in `clients/dotfiles/shell_common.sh` for Headroom-backed difftastic, scc, and ast-grep usage; noted MCP prompts/resources as the next follow-on in `TODOS.md`.
- **Progressive tool disclosure — bridge meta-tools** (PR #31): Added `discover_tools` and `load_server_tools` to `mcps/prompthub-bridge.js`, gated by two env vars: `TOOL_DISCLOSURE=full|progressive` (default `full`, preserves existing behavior) and `TIER1_SERVERS=a,b,c` (servers seeded into the active set on startup). In `progressive` mode, `tools/list` returns only tier-1 + explicitly loaded servers + meta-tools, cutting initial tool-context by ~80% on typical fleets. `discover_tools` returns a schemas-free catalog; `load_server_tools` promotes a server and emits `notifications/tools/list_changed` so the client refreshes.
- **Progressive tool disclosure — router profile API** (PR #32): New read-only endpoint `GET /clients/{name}/tool-profile` returns the resolved `{disclosure, tier1_servers, source}` for a client, derived from `app/configs/enhancement-rules.json`. The bridge fetches this at startup when `TOOL_DISCLOSURE` and `TIER1_SERVERS` are both unset, so disclosure config can be centralized in the router instead of duplicated per-client launch script. Precedence is explicit env > router profile > default `full`. Dashboard's Token Budget panel adds a "Tools" column showing each client's disclosure mode and tier-1 list. Opt-in clients seeded in config: `claude-desktop`, `claude-code`, `vscode`, `open-webui`.
- **Model profiles — opt-in mechanism for testing new model families** (PR #33): Added a top-level `model_profiles` block in `enhancement-rules.json` mapping a short name (`daemon`, `coder`, `claude_feel`) to a model id, plus a per-client `model_profile` key that resolves to the profile's model at enhancement time. Daemon defaults are unchanged (`qwen3-4b-instruct-2507`) so every existing client behaves identically; only clients that opt in see a different model. Seeded opt-ins: `vscode` and `claude-code` → `coder` (`Qwopus3.5-9B-Coder-GGUF`). New read-only endpoint `GET /clients/{name}/model-profile` returns `{model_profile, resolved_model, source}` with a distinct `profile_missing` source value when a client references an unregistered profile name (catches typos at config-edit time). New distilled models registered in `MODEL_CONTEXT_TOKENS` at 262K window: `Qwopus3.5-9B-Coder-GGUF`, `Qwen3.5-27B-Claude-4.6-Opus-Reasoning-Distilled-v2-GGUF`. Dashboard's Token Budget panel surfaces the profile name and resolved model side-by-side.
- **Model downloader script** (PR #34): Added `scripts/models/download-qwen-distilled.sh` and `scripts/models/qwen-distilled.env.example` for reproducibly fetching the coder-first distilled GGUF set (`Qwopus3.5-4B-v3-GGUF`, `Qwopus3.5-9B-Coder-GGUF`, `Qwen3.5-27B-Claude-4.6-Opus-Reasoning-Distilled-v2-GGUF`) via `huggingface-cli download`. Profile names (`daemon`, `coder`, `claude_feel`) match the `model_profiles` block in `enhancement-rules.json`. All repos and glob patterns are env-var-driven; the `.env.example` is the single swap point for deployment-time changes. Auth prefers `PH_HF_TOKEN`, falls back to `HF_TOKEN` then `HUGGINGFACE_API_KEY`. `--dry-run` prints the exact `huggingface-cli` invocations without running them and never echoes tokens. ShellCheck-clean.
- **llama.cpp router daemon utilities**: Added `utilities/llm-daemon-mcp/` FastMCP stdio server exposing `rewrite_text`, `summarize_text`, `extract_fields`, `classify_route`, and `daemon_status` tools backed by the resident LFM2-1.2B-Tool preset in the local llama.cpp router (`:18080`).
- **llama-router utilities**: Moved llama.cpp router presets, control scripts, HF linker, LaunchAgent templates, and guides into `utilities/llama-router/` next to `llm-daemon-mcp/` (runtime state remains in `~/.llama-router/` via symlinks; `install-links.zsh` recreates them).
- **CLI coder shell MCP**: Added `utilities/cli-coder-mcp/` read-only FastMCP server exposing typed, guarded git/rtk/ast-grep/difft/scc operations with Ornith/daemon summarization and commit drafting, delegating noisy repo work away from frontier-model context.
- **Doc harness tools**: `cli-coder-mcp` gained file-ingesting `summarize_file`/`extract_fields_file`, a deterministic `doc_inventory` stale-docs report, and Ornith-backed `draft_doc_update` proposals for documentation maintenance.
- **cli-coder fleet registration + user guide**: Registered `cli-coder` in `mcp-servers.json` (auto-start) for bridge clients, applied the Ornith doc-harness pilot as `rag/overview.md`, and added an Ornith-drafted `utilities/llama-router/USER-GUIDE.md` covering daily operation of the router/daemon stack.

### Changed
- **Shared local router model**: `LLM_MODEL` and `LLM_ORCHESTRATOR_MODEL` now
  default to the locally loaded `qwen3.5-4b-distill` alias, eliminating the
  stale dependency on `qwen3-4b-thinking-2507` for orchestration.
- **Single project MCP file**: VS Code now reads the root `.mcp.json`, which gains the `serena`, `headroom`, and `fetch_mcp` entries; `.vscode/mcp.json` is removed, and Claude Code still loads only the bridge.
- **Enhancement models moved to Phi-4 mini**: `enhancement-rules.json` now defaults to `phi-4-mini-instruct` (default rule, `daemon` and `instruct` profiles) with `phi-4-mini-reasoning` for the `coder` profile, both prepended to `fallback_chain`; `claude-code` adds `memory` to its tier-1 servers and the disabled `cursor` client is removed.
- **Dependency bumps (Dependabot #71–#89, batched)**: `@upstash/context7-mcp` 4.1.0, `chrome-devtools-mcp` 1.9.0, `@modelcontextprotocol/server-memory` and `server-sequential-thinking` 2026.8.31, `@types/node` ^26.5.1; minimums raised for `httpx` ≥0.28.1, `jinja2` ≥3.1.6, `pydantic` ≥2.13.4, `keyring` ≥25.7.0, and build-time `setuptools` ≥84.0.0.
- **Agent context consolidated**: `AGENTS.md` is now the single shared contract (architecture, commands, conventions, doc rules); `CLAUDE.md` imports it and adds only Claude Code tooling notes, recorded in the new `.claude/claude-project-config.md`. Root `.mcp.json` is back in Claude Code format with only `prompthub-bridge`, and the VS Code config lives at `.vscode/mcp.json` again.
- **User guides reduced to three files**: `docs/guides/getting-started.md`, `features.md`, and `operations.md` replace the twelve numbered guides, the enhancement notes, and `QUICKSTART.md`.
- **Headroom generated Codex config synced**: Added the PromptHub bridge stanza to `headroom/.codex/config.toml` so `headroom init` output still launches `prompthub-bridge` with the repo-local path.
- **Headroom wrapper cwd preservation**: Removed the extra `cd` from the Headroom shell helpers in `clients/dotfiles/shell_common.sh` so `headroom wrap codex` and `headroom wrap claude` launch from the caller's current directory.
- **Codex bridge path cleanup**: Replaced the `~/prompthub` working directory in `clients/codex/config.toml` and `clients/codex/codex-config.toml` with an explicit repo path so `prompthub-bridge` starts reliably under Codex.
- **Headroom OpenAI helper**: Added `headroom_openai()` to `clients/dotfiles/shell_common.sh` as a generic opt-in wrapper for ad hoc OpenAI-compatible calls through Headroom without changing the shared shell default.
- **Headroom shell default narrowed**: Restored the shared `OPENAI_BASE_URL` in `clients/dotfiles/shell_common.sh` to PromptHub on `9090` so only the Headroom wrappers route through `8787`.
- **Headroom shell helper tightening**: Corrected the proxy upstream token in `clients/dotfiles/shell_common.sh` to use `LM_API_TOKEN` and changed `headroom_proxy()` to restart the LaunchAgent instead of spawning a competing proxy process.
- **Headroom persistent startup**: Added `scripts/launch-agents/com.prompthub.headroom.plist` and hardened `headroom/launch.sh` so the proxy can be installed as a LaunchAgent and survive login sessions.
- **Headroom shell wiring**: Added repo-local Headroom shell helpers in `clients/dotfiles/shell_common.sh` (`headroom-proxy`, `headroom-doctor`, `headroom-codex`, `headroom-claude`) and pointed the Codex MCP server at the repo-local Headroom binary so the proxy and MCP server start reliably from this workspace.
- **Dotfile GitHub token aliases**: Exported `GITHUB_PAT_TOKEN` from the Keychain-backed `GITHUB_PAT` value so Codex MCP tools can use the same token source as existing GitHub shell aliases.
- **Codex client config refreshed**: Updated `clients/codex/config.toml` for current Codex defaults (`gpt-5.5`), bundled browser/node REPL support, Sites plugin enablement, and desktop context-detail settings used by the live `~/.codex/config.toml` symlink.
- **`applescript-mcp` now bundled in `prompthub-providers`**: Moved `@peakmojo/applescript-mcp` from an external global install (referenced by an absolute `command` path, `/opt/homebrew/bin/applescript-mcp`) to a pinned `0.1.3` dependency in `mcps/package.json`, launched as `node ./mcps/node_modules/@peakmojo/applescript-mcp/server.js` — the same bundled pattern as every other npm-package MCP server. Removes the lone server's coupling to a global toolchain (it was the only entry not reconstructable from the repo) and makes it reproducible via `npm install` in `mcps/`. Verified: router healthy, server starts and reaches `running`.
- **LLM backend moved to the llama.cpp router**: `LLM_HOST`/`LLM_PORT`/`LLM_MODEL`/`LLM_ORCHESTRATOR_MODEL` now target the local router on `:18080` with short preset aliases (`daemon` profile/orchestrator `lfm2`, `coder` `qwopus`, `instruct` `ornith`), `MODEL_CONTEXT_TOKENS` gained entries for the new preset/alias IDs, and `prompthub-start.zsh` preflight checks `:18080` instead of LM Studio `:1234`.

### Removed

- **Stale llama.cpp symlink**: deleted `utilities/llama.cpp.symlink` (its target `~/llama.cpp` is used directly via `LLAMA_CPP_HOME` and the launchd binary path; nothing tracked referenced the link) and dropped its now-moot Serena `ignored_paths` entry.
- **`docs/notes/` folder removed**: deleted the remaining working-notes tree (research, dashboard ideas, server/model notes, eval sketches, plus `.DS_Store`/`python.log` junk); valuable plan features had already been salvaged into `docs/superpowers/plans/2026-12-13-salvaged-notes-plan-features.md`, and living references (AGENTS.md, agent guides, harness archive prefixes) were updated. Git history remains the archive.
- **Stale notes plans removed after salvage**: deleted five superseded `docs/notes/plans/` files (dashboard review/tech-overview duplicates, llmpm/vLLM migration overtaken by the llama.cpp router, shipped progressive-disclosure plan, ops-MCP requirements superseded by cli-coder/RAG); still-valuable features were salvaged into `docs/superpowers/plans/2026-12-13-salvaged-notes-plan-features.md`, and living inbound links (TODOS, glossary, ADR-008) were repointed.
- **Trimmed llama-router model presets**: removed the `lfm26`, `nemotron`, and `deepseek` preset sections and deleted their GGUF repos (15.2 GB freed); the router now serves five core aliases plus the LFM3 trial preset, with `bge-small` retained for LM Studio embeddings.
- **Stale utility artifacts**: deleted `utilities/docs/models.jsonc` and the `utilities/llama-router.symlink` symlink, neither of which was referenced anywhere in the tracked tree.
- **Unused PromptHub wiki subsystem**: Removed the stale `docs/wiki/` corpus, its `/wiki-*` Claude commands, and the dedicated migration and link-check scripts.
- **Open WebUI and Perplexity Desktop clients**: removed their bearer keys from `api-keys.json`, the dashboard's Open WebUI status panel (`/dashboard/open-webui-partial`), and their mentions in the guides.
- **`obsidian-mcp-tools` and `knowledge-to-action` MCP servers**: dropped from `mcp-servers.json` (neither worked), along with the `@tac0de/knowledge-to-action-mcp` package and the unused disabled `perplexity` and `open-webui` enhancement clients.
- **Stale dev context**: Deleted `docs/audit/`, `docs/archive/`, `.claude/steering/`, the openskills-generated `app/AGENTS.md`, the absolute-path `app/README.md` symlink, and nine project skills (eight CherryStudio symlinks plus `serena`); disabled the `plugin-dev`, `hookify`, and `claude-api` plugins for this project.
- **Unused `browsermcp` and `applescript-mcp` servers**: Removed both MCP entries from `app/configs/mcp-servers.json`, dropped their npm dependencies from `mcps/package.json`, and updated current docs/prompts to reflect `chrome-devtools-mcp` as the only remaining on-demand router-managed server.
- **Stale GitHub Actions workflows**: Removed the redundant `tests.yml` workflow, the inactive OpenCode comment workflow, and the dead Docker build job that referenced a missing `app/Dockerfile`; CI now runs one current Python matrix plus bridge checks.
- **`homebrew` MCP server dropped**: Removed the `brew mcp-server` entry (registered in PR #18, `auto_start: false`) from `app/configs/mcp-servers.json`. Running Homebrew operations is already covered by `desktop-commander` shelling out to `brew`, so the dedicated server was redundant; nothing else referenced it (grep across configs/docs/bridge confirmed). No package to uninstall — `mcp-server` ships inside Homebrew. Server count: 11 → 10.

### Docs

- **Documentation hygiene for PRs #31–#33** (PR #35): Updated `CLAUDE.md` Key Patterns to point at `model_profile` / `tool_profile` rather than implying a single fixed model per client; added the two new `/clients/{name}/*-profile` endpoints to the API list; expanded the `enhancement-rules.json` description to mention `model_profiles` / `model_profile` / `tool_profile`. Added a "2026-05-25 — Per-Client Model Profiles (Opt-In)" update block to ADR-008 explaining the opt-in mechanism without superseding the canonical two-model architecture. Glossary gains `Model profile` and `Tool profile` entries and updates `Progressive disclosure` from `*(Planned)*` to shipped state. `TODOS.md` ticks Phase 2.

- **Copilot-review cleanup pass (this PR)**: Corrected the docstring claim that `discover_tools` POSTs to `/mcp/{server}/tools/list` (it actually goes through `/tools/call` with JSON-RPC `method: "tools/list"`) in `mcps/prompthub-bridge.js` and `docs/notes/plans/progressive-tool-disclosure.md`. Tightened the `model_profile` rendering in the dashboard Token Budget panel so a typo'd profile name shows a "not found" badge instead of misleadingly reading "via profile X" alongside the fallback model — added `model_profile_resolved` boolean from `dashboard/router.py` to the template. Sharpened the partial-env-config wording in `docs/glossary.md`, `docs/guides/11-progressive-tool-disclosure.md`, and `mcps/README.md` to specify that the router fetch fires only when _both_ `TOOL_DISCLOSURE` and `TIER1_SERVERS` are unset, and documented the two failure modes when only one is set. Made the meta-tools-always-present fact explicit in the user guide. Stripped manual column alignment in `MODEL_CONTEXT_TOKENS` so `ruff format` is stable. Replaced stale "(this PR)" references in earlier changelog entries with their canonical PR numbers.
- **Progressive Tool Disclosure user guide** (PR #36): Added `docs/guides/11-progressive-tool-disclosure.md` — an end-user guide covering what disclosure is (kitchen-drawer analogy + before/after), how to enable it per client (`tool_profile` block or `TOOL_DISCLOSURE`/`TIER1_SERVERS` env vars), how the agent discovers and loads tools on demand, tier-1 selection guidance, and a Testing & Verification section with five chat examples (including a false-pass warning). Added a "Progressive tool disclosure" component-reference section to `mcps/README.md` (env vars, the `discover_tools`/`load_server_tools` meta-tools, env > router > full precedence, active-set rules, startup log). Indexed the new guide in `docs/guides/README.md`.

### Fixed

- **ornith-harness latest-docs relevance**: `ask` now prefers recency when the question asks for latest/recent (age tie-breaks otherwise), inventories up to 300 docs instead of 80, and attaches daemon-engine summaries to top doc picks so answers describe content, not just filenames; covered by a new `latest-plans` eval task.
- **ornith-harness clean dry-run in plan mode**: `--execute --dry-run` previews exact deletion commands without act mode; act gates only real execution.
- **Ornith preset context-shift guard**: added `no-context-shift = true` to the ornith preset (hybrid-SSM corruption near the context limit; adapted from the MIT ornith-harness models.yaml notes).
- **cli-coder fleet timeout**: raised `proxy_timeout` to 900s so Ornith-backed cli-coder tools no longer die at the 30s bridge default.
- **selection-daemon hotkeys swallowed by CGEventTap**: ⌥⌘P/⌥⌘S are intercepted at head-insert session tap and consumed, so Cmd-P no longer leaks Print to the frontmost app (NSEvent monitors cannot swallow events); toolbar placement fixed for multi-display (AX bounds use the main screen's origin; zero-rect bounds fall back to cursor) and the Enabled toggle now persists to config.
- **selection-daemon placement and hide behavior (from Cherry Studio study)**: toolbar centers on the selection and flips above it when below doesn't fit the visible frame, hides on scroll/app-switch, defers showing until mouse-drag ends (no flicker), and Finder is blacklisted by default; installs now pin the codesign designated requirement to the bundle identifier so TCC grants survive rebuilds.
- **selection-daemon Quick Paste buttons show titles**: palette buttons now render icon + action name (window widened to fit) instead of icon-only with tooltips.
- **selection-daemon hotkeys with swapped Option/Command**: hotkey chords now accept any two of Cmd/Opt/Ctrl and hold-⌘ trigger mode accepts either modifier, so hidutil-flipped left modifiers (dotfiles `com.local.keyremap`) work; S/P keyDowns are logged with flags for diagnosis.
- **selection-daemon actions and terminal support**: result panel no longer uses frame autosave (could strand it off-screen), streaming requests retain their URLSession with a plain-request fallback, a hold-⌘ trigger mode was added, and AX-poor terminals are captured via drag-end Cmd-C fallback with clipboard restore.
- **selection-daemon visibility of Accessibility trust**: the app now logs trust transitions and shows Accessibility state in its menu, diagnosing the silent capture failure after reinstalls (ad-hoc signature changes revoke the grant until the app is removed + re-added in Settings).
- **selection-daemon ⌥⌘S hotkey ignored in immediate mode**: the shortcut now works in any trigger mode (keycode-based, layout-proof, re-captures the selection if needed), and a single-instance guard prevents duplicate processes when both a Login Item and the LaunchAgent start the app.
- **llm-daemon extraction is grammar-constrained**: `extract_fields` now requests JSON-schema output (verified honored by the router for the daemon model) with a plain-prompt fallback, guaranteeing exact keys and nulls structurally instead of relying on prompt obedience.
- **`rag/overview.md` frontmatter linked an unrelated VS Code extension**: removed the stray `DanLambiase.lmstudio-copilot-provider` extension id; the upstream repository `link:` remains the only external reference.
- **`/v1` error bodies were nested under `detail`**: every `/v1` error, including request validation failures, now returns OpenAI's top-level `{"error": {...}}` envelope as `openapi.yaml` documents, so OpenAI SDKs surface the real message; other routes keep FastAPI's `{"detail": ...}`.
- **LLM-server 4xx errors became 502s and tripped the circuit breaker**: `/v1/chat/completions` and `/v1/responses` now return the LLM server's own 4xx status and message (for example LM Studio rejecting `json_object`), without retrying or counting it as a breaker failure; 5xx errors still map to 502.
- **`/v1/chat/completions` dropped sampling fields**: the non-streaming path no longer drops `top_p` and `stop`, and both paths now forward `frequency_penalty`, `presence_penalty`, and `user`, which the request model accepted but never sent.
- **Credential-probing alert never fired**: `SecurityAlertManager` recorded each credential access before checking whether the credential was new, so a failed read of an unknown key always looked known; it now raises `credential_probing` when a `get` fails for a key that has never been read successfully, and handles keys containing colons.
- **`app/scripts/test.sh` ran from the wrong folder**: after its move into `app/scripts/` it resolved the app directory to `app/app` and exited immediately; it now finds `app/` and its usage text names the new path.
- **Bridge sends `X-Client-ID` on every router request**: a new `routerHeaders()` helper in `mcps/prompthub-bridge.js` sets both `X-Client-Name` and `X-Client-ID`, so audit context records the real client instead of `anonymous`.
- **CI broken by fastmcp 4.x**: `mcp_gateway` now imports `FastMCPProxy` from `fastmcp.server.providers.proxy` and mounts with `namespace=` instead of the removed `prefix=`; works on fastmcp 3.4 and 4.x. Pin capped at `<5`.
- **MCP bridge structured tool results**: Preserved proxied `tools/call` results that already include MCP `content` blocks, including `structuredContent` for tools with `outputSchema` such as `sequential-thinking`. This prevents strict MCP clients from rejecting bridged tools with "has an output schema but no structured content was provided."
- **Two `500`s on GET session routes surfaced by schemathesis fuzzing** (PR #51): `GET /sessions/{id}/facts?tags=…` and `GET /sessions` returned unhandled `500`s instead of the documented `200`/`422`. Both were unvalidated request values reaching SQLite unguarded. (1) The fact tag-filter built SQL with `json_extract(tags, '$[*]')`, but `$[*]` is not valid `json_extract` path syntax — SQLite raised `OperationalError: bad JSON path: '$[*]'` for _any_ non-empty `tags` value (the fuzzer's `tags=null` parses to the truthy list `["null"]`). Rewrote the filter with `json_each` + `EXISTS (… WHERE value IN (…))` so it matches exact tags and unknown tags return `200 []`. (2) `list_sessions` passed `offset`/`limit` straight into a `LIMIT ? OFFSET ?` bind, so a value above SQLite's signed-64-bit max (e.g. `offset=270164148743501611008`) raised `OverflowError`; `list_sessions` and `get_facts` now clamp pagination via a `_clamp_pagination` helper (mirroring the existing `search()` clamp). Verified by re-running the GET-only `app/schemathesis.toml` pass — Server-error count dropped 1 → 0.
- **OpenAPI schema now documents `404` on GET-by-resource routes** (PR #51): seven GET routes return `404` for unknown resources but previously declared only `200`/`422`, so the schema misrepresented reality to clients and fuzzers. Added `responses={404: …}` to `GET /sessions/{id}`, `/sessions/{id}/facts`, `/sessions/{id}/memory/{key}`, `/sessions/{id}/context`, `/tools/{server}`, `/health/{server}`, and `/servers/{name}`.
- **`api-keys.json` shape regression silently disabled the OpenAI-compat proxy**: The live `app/configs/api-keys.json` had been rewritten as a bare array (`{"keys": [ {...} ]}`), but `ApiKeyManager` loads into `ApiKeysRegistry` whose `keys` field is a `dict[str, ApiKeyConfig]` map keyed by the bearer token. The array failed Pydantic validation; `load()` caught the error, logged it, and left the registry empty — so the fail-closed loader rejected **every** `/v1/` request with 401 and no obvious cause. Restored the token-keyed map shape with a reconciled 10-client roster (`claude-code`, `claude-desktop`, `codex`, `vscode`, `open-webui`, `perplexity`, `lm-studio`, `comfyui`, `cherry-studio`, `default`); dropped unused `cursor`, `raycast`, `opencode`. Each client keyed by its `sk-prompthub-<client>-001` token. Corrected the `open-webui` `client_name` spelling (was `openwebui` in a prior backup), which must match the `enhancement-rules.json` lookup key or the client silently falls back to default enhancement.
- **`api-keys.json.example` had drifted to an unloadable shape**: The example was a top-level array with a bogus `api_key` _field_ (no such field exists on `ApiKeyConfig`) — copying it to `api-keys.json` reproduced the fail-closed bug above, making it the likely origin of the regression. Regenerated as a correct token-keyed map with placeholder `open-webui` + `default` entries. Added `TestShippedConfigArtifacts` to `tests/test_openai_compat.py` that loads both `api-keys.json` and `api-keys.json.example` through the real `ApiKeyManager` and asserts a non-empty, well-formed registry — so neither file can silently drift from the loader again. Also corrected the stale `sk-prompthub-openwebui-001` → `sk-prompthub-open-webui-001` token across all references so users following the guides/scripts don't hit 401s: `clients/_open-webui/setup.sh`, `scripts/_open-webui/start.sh`, `docs/guides/09-open-webui-guide.md`, `docs/guides/06-client-configuration-guide.md`, and the unreleased Open WebUI integration changelog entry.
- **`/v1/chat/completions` and `/v1/responses` model-name guard rejected legitimate names with spaces** (PR #28): the placeholder-rejection guard (`if " " in body.model`) was meant to catch OpenAPI swagger defaults like `"string"` and `"model"`, but it also rejected real provider display names like `"PromptHub Router · Qwen3 4B Instruct 2507"` or `"GPT-4 Turbo (via OpenRouter)"` that some clients (notably Qwen Code's VS Code Companion) send. Surfaced as `Internal error: 422 status code (no body)` because the error body was a plain `{"detail": "string"}` instead of the OpenAI-standard `{"error": {"message": ..., "type": ...}}` envelope that SDK clients parse. Fix: drop the space check (placeholder strings `"string"` / `"model"` / empty are still rejected) and reshape the 422 body to OpenAI's error format with `type`, `param`, and `code` fields. Same guard appears in both endpoints; both updated.
- **`LLMClient.has_model` alias matching**: model availability now matches llama.cpp router aliases via `/v1/models` and the native `/models` list, so alias-named daemon models pass the orchestrator health check instead of reporting not found.
- **`lms-start.sh` preload model**: defaults now load `qwen3.5-4b-mtp` instead of the removed `qwen3.5-4b-distill`.
- **RAG Ornith loading**: added `RAG_ORNITH_SKIP_LMS_LOAD` so `rag_ask` skips the redundant LM Studio load when answering through the PromptHub proxy (the llama.cpp router autoloads the `ornith` alias), and aligned the fleet env (`RAG_ORNITH_MODEL=ornith`).

### Security

- **Keyring migration for external API keys** (PR #5): Moved `OPENROUTER_API_KEY`, `OBSIDIAN_API_KEY`, `HF_API_KEY` from plaintext `.env` to macOS Keychain via Python `keyring` (service=`prompthub`). `Settings.model_post_init` now resolves `openrouter_api_key` from keyring when not set in env. Removed `CHERRYIN_API_KEY` (unused).
- **Auto-discovery in `manage-keys.py`**: Replaced hardcoded `KNOWN_KEYS` list with `discover_keys()` that scans `mcp-servers.json` for `{"source": "keyring"}` references plus a `SETTINGS_KEYS` dict for router-level keys. `list` command now shows which server or service consumes each key.

### Fixed

- **Daemon-safe Keychain account resolution** (PR #19): Replaced `os.getenv("USER")` with `getpass.getuser()` in `KeyringManager`, `Settings._get_from_keyring`, and `manage-keys.py`. `getpass.getuser()` falls through to `pwd.getpwuid(os.getuid())` when `USER` is unset (LaunchAgent context), preventing fallback to literal `"default"` account and unreachable credentials.
- **qwen-code config bugs surfaced by review** (PR #19): `check.sh` `DIRECT_FILE`/`ROUTER_FILE` aligned with `setup.sh` filenames (was reporting `unknown` mode); `settings.direct.json` env `LM_API_TOKEN` sourced from `${LM_API_TOKEN}` (was `${LMSTUDIO_API_KEY}`); `envKey` values switched from interpolation form to bare variable names that Qwen Code expects; `settings.router.json` `PROMPTHUB_API_KEY` references `${PROMPTHUB_QWEN_CODE_TOKEN}` (was hardcoded literal).
- **qwen-code config alignment** (PR #18): `setup.sh` filename references fixed (`settings.direct-lmstudio.json` → `settings.direct.json`, `settings.prompthub-router.json` → `settings.router.json`); `mcpServers` blocks separated from `settings.*.json` into standalone `mcp.json` matching Qwen Code's preferred layout; literal LM Studio token in `settings.router.json` replaced with `${LM_API_TOKEN}` env var reference.
- **Ruff debt cleared, lint CI strictened** (PR #16): Fixed 10 `router/` Ruff errors (E402/F841/F541/I001). Dropped `continue-on-error: true` from `ci.yml`'s Lint job, removed duplicate Ruff/mypy sub-steps from `tests.yml`, and deleted the `claude-code-review` auto-runner workflow.
- **Hygiene audit sources and client docs**: Updated the hygiene skill for the current Codex and client layout, removed retired `openclaw` and Copilot API keys, switched VS Code proxy examples to `sk-prompthub-vscode-001`, documented `.vscode/settings.json` and `clients/vscode/global-settings.json` as the active VS Code settings sources, and normalized Cherry Studio metadata and docs to `cherry-studio` including the live PromptHub token name.
- **Obsidian MCP wrapper Keychain mismatch** (PR #5): Wrapper scripts used `security -a $USER -s "key_name"` but Python `keyring` stores as `security -s "prompthub" -a "key_name"`. Fixed all three wrapper scripts.
- **`KeyringManager.delete_credential` crash on missing keys** (PR #5): Now catches `PasswordDeleteError` separately and returns `True` with `not_found` audit status.
- **`localhost` vs `127.0.0.1` bind address** (PR #6): Changed default `HOST` to `0.0.0.0`. Added startup warning when `HOST=127.0.0.1`.
- **Broken `test_process_env_config` assertions** (PR #5): Test asserted keys not in test config. Fixed to match actual data.
- **Perplexity tool name double-prefix** (PR #10): Bridge exposed `perplexity-comet_comet_connect` (double "comet"). Added `TOOL_PREFIX_ALIASES` system with built-in default mapping `perplexity-comet → perplexity` and stripping `comet_` from tool names. Result: `perplexity_connect`, `perplexity_ask`, etc. Bidirectional: forward in `getAllTools()`, reverse in `callTool()`. Extensible via env var for future servers.

### Added

- **Cross-session memory search**: New `POST /sessions/search` endpoint and `prompthub_memory_search` bridge meta-tool. SQLite FTS5-backed BM25 ranking over `session_facts` + `session_memory_blocks`; client_id-scoped by default with `cross_client: true` opt-in. Implements Tier 2 of the comet research-delegate plan — chat models now have a "thread context first" path before reaching for browser tools. Updates `clients/TOOL_USE.md` with a memory-search-first routing rule and a "Memory search before research" section.
- **Agent-initiated server start meta-tools** (PR #20): The bridge now exposes two synthetic tools for managing on-demand servers — `prompthub_list_available_servers` (returns all configured servers with status) and `prompthub_start_server` (POSTs to `/servers/{name}/start`, polls for `running` status, then sends a `notifications/tools/list_changed` so MCP clients re-fetch tools). Lets agents discover and start `auto_start: false` servers (`obsidian`, `chrome-devtools-mcp`, `browsermcp`, `applescript-mcp`, `homebrew`) without out-of-band intervention. Prerequisite for Progressive Tool Disclosure Phase 1.
- **`llm_api_key` keyring fallback** (PR #15): `Settings.model_post_init` now resolves `llm_api_key` from Keychain account `lm_api_token` (service `prompthub`) when not set in env, mirroring the existing `openrouter_api_key` resolution. Added `LM_API_TOKEN` env-var alias (LM Studio's official name).
- **`applescript-mcp` + `homebrew` MCP servers** (PR #18): `@peakmojo/applescript-mcp` and `brew mcp-server` registered with `auto_start: false`. Direct sidecar entries (`applescript-mcp-server`, `fetch`, `homebrew`, `applescript_mcp`) stripped from `qwen-code`, `claude`, and `vscode` client configs (now route through prompthub-bridge for circuit-breaker, audit, and enhancement). Server count: 9 → 11.
- **`manage-keys.py list --all` mode** (PR #18): Enumerates Keychain entries directly via `security dump-keychain`, surfacing orphaned (set but unreferenced) and legacy (`svce='prompthub'`, pre-migration) entries beyond the static discovery sources in `mcp-servers.json` + `SETTINGS_KEYS`.
- **Per-server `proxy_timeout` override**: New optional `ServerConfig.proxy_timeout` field (seconds, float) lets `mcp-servers.json` raise the bridge dispatch ceiling above the proxy default (`DEFAULT_BRIDGE_TIMEOUT = 30.0` in `app/router/routes/mcp_proxy.py`). Response `metadata.timeout_used` echoes the resolved value for dashboard/debug visibility. Set `"proxy_timeout": 180` on `perplexity-comet` so `comet_ask` (120 s default) no longer trips the circuit breaker mid-flight when agentic browsing exceeds 30 s. Other servers continue to use the 30 s default.
- **`mcp-obsidian` on-demand server** (PR #9): Registered Python-based Obsidian MCP server (`~/.local/bin/mcp-obsidian`, pipx) with `auto_start: false`. Adds batch file reads, periodic notes, recent changes, and complex search — capabilities the plugin binary doesn't have. Uses same keyring credentials as `obsidian-mcp-tools`. Server count: 9 → 10 (7 auto-start, 3 on-demand).
- **`clients/WORKFLOW.md`** (PR #8): Guide for the `wip/client-config-iteration` long-running branch pattern. Documents path-scoped checkout (recommended) and cherry-pick (fallback) strategies for promoting stable config slices to PRs. Includes troubleshooting, rebase safety, and common commands reference.
- **MCP tool usage hints in CLAUDE.md** (PR #9): Operational patterns for agents — launch Obsidian before vault tools, on-demand servers need manual start, desktop-commander always available, perplexity needs Comet browser.
- **Project-root `.mcp.json`** (PR #7): Relative symlink to `clients/claude/code-mcp.json` so Claude Code auto-discovers prompthub-bridge, skills-mcp, and fetch MCP servers.

### Removed

- **`mcps/obsidian-wrapper/`** (PR #9): Deleted shell wrapper scripts, README, and bin/ directory. Superseded by keyring env blocks in `mcp-servers.json` — the router's `process_env_config()` handles credential injection directly.
- **`@brave/brave-search-mcp-server`** (PR #9): Unused npm package. Keyring entry (`brave_api_key`) already cleaned in PR #5.
- **`@perplexity-ai/mcp-server`** (PR #9): Parked in favor of `perplexity-comet` (CDP browser bridge). Evaluation note at `docs/notes/research/eval-perplexity-ai-mcp.md`.
- **`webmcp-react` + `zod`** (PR #9): Leftovers from deleted `mcps/web/` clone. Evaluation note at `docs/notes/research/eval-webmcp-react.md`.
- **Legacy symlinks** (PR #7): `clients/claude-code`, `clients/claude-desktop` (superseded by `clients/claude/` folder), `mcp.json` at root (superseded by `.mcp.json`).

### Changed

- **Comet tool prefix renamed `perplexity_*` → `comet_*`**: Bridge `TOOL_PREFIX_ALIASES` for the `perplexity-comet` server now uses `displayPrefix: 'comet'` (was `'perplexity'`). The tools control a Comet browser via CDP; "comet" reflects what the tools do, while "perplexity" was leaning on the parent brand. Affected names: `comet_ask`, `comet_connect`, `comet_poll`, `comet_screenshot`, `comet_stop`, `comet_tabs`, `comet_mode`, `comet_upload`. The `perplexity` enhancement rule's system prompt was simultaneously tuned for Comet's UI behavior (complete-sentence questions, explicit URLs, mode hints), and `clients/TOOL_USE.md` plus the active LM Studio thinking preset were updated. The PR #10 alias scheme is unchanged otherwise; only the display prefix swapped.
- **Unified Keychain naming on `prompthub:<key>/$USER`** (PR #18): PromptHub credentials migrated from `service=prompthub, account=<key>` to `service=prompthub:<key>, account=$USER`. `KeyringManager`, `Settings._get_from_keyring`, and `manage-keys.py` build service names from a `prompthub:` prefix; `mcp-servers.json` `{source: "keyring"}` entries dropped the now-redundant `service` field. Each credential now appears as a distinct entry in Keychain Access. 12 entries migrated; 8 legacy duplicates and 5 orphan duplicates cleaned up post-verification. Shell helper `keychain_secret()` in `clients/dotfiles/shell_common.sh` extended to a 3-level fallback chain (`prompthub:<key>/$USER` → `prompthub/<key>` → `<KEY-UPPERCASE>/$USER`).
- **`manage-keys.py` moved to `app/scripts/`** (PR #18): Canonical invocation is now `python scripts/manage-keys.py` from `app/` with venv active. Empty `scripts/security/` directory removed. README, `app/.env.example`, `app/configs/README.md`, `mcps/README.md`, and `scripts/README.md` updated to match.
- **`mcps/README.md` accuracy** (PR #19): Server roster updated 10 → 11 (added `applescript-mcp` + `homebrew`, fixed `obsidian-mcp-tools` entry that was previously listed by command name `mcp-obsidian-vault`). Replaced `~/`-prefixed paths in markdown links (which GitHub doesn't expand) with repo-relative links and inline code spans. Keyring example dropped redundant `service` field.
- **`mcps/README.md` rewritten** (PR #9): Server count 7 → 10. Fixed every stale fact (memory auto_start, fetch binary path). Added bridge documentation (env vars, schema minification, tool prefixing), keyring pattern for new servers, and current diagnostics commands.

### Added (prior)

- **Per-client `setup.sh` scripts**: Each client directory now has a self-contained shell script that creates symlinks (for symlink-safe clients) or prints setup instructions (for GUI/shared-config clients). Scripts are idempotent and self-documenting — header comments declare source, target, and strategy.
- **`scripts/diagnose.sh`**: Pure-shell replacement for `python -m cli diagnose`. Checks node, bridge file, router health, server status, and per-client config symlinks. Auto-discovers clients by scanning `clients/*/setup.sh`.

### Removed

- **Python CLI** (`app/cli/`): Removed all 9 modules (main, models, generator, installer, validator, profiles, diagnostics, **init**, **main**) and `tests/test_cli.py` (91 tests). Replaced by per-client `setup.sh` scripts and `scripts/diagnose.sh`.
- **`/configs/*` API endpoints**: Removed `app/router/routes/client_configs.py` and its 5 HTTP endpoints (`/configs/claude-desktop`, `/configs/vscode`, `/configs/vscode-tasks`, `/configs/raycast`, `/configs/open-webui`). Client configs now live as static files in `clients/`.
- **`typer` dependency**: Removed from `requirements.txt` (was only used by CLI).

### Added (prior)

- **OpenCode client support**: New `ClientType.opencode` with `~/.opencode.json` config path, `type: stdio` extra field, and merge install strategy. OpenCode uses `["KEY=VALUE"]` array format for env vars (unlike the dict format used by all other clients) — handled transparently via new `env_as_array` property on `ClientType` and conversion in `wrap_for_client()`.
- **OpenCode enhancement profile**: Code-focused, Git-aware prompt rewriting (`enhancement-rules.json`). API key `sk-prompthub-opencode-001` with `enhance: true`.
- **OpenCode MCP config**: `clients/opencode/mcp.json` (bridge config with array env) and `clients/opencode/opencode.json` (LM Studio provider template with keyring placeholder).

### Fixed

- **LLM auth dropped by enhancement service**: `EnhancementService.__init__()` reconstructed `LLMConfig` from individual fields but omitted `extra_headers`, silently dropping the `Authorization` header. This caused `LLM: down` health status whenever LM Studio required auth. The OpenAI-compatible proxy and orchestrator were unaffected because they build their own httpx clients directly. Fixed by copying `extra_headers` through the reconstruction.
- **`LLM_HOST=localhost` → `127.0.0.1`**: Prevents IPv6 resolution issues when LM Studio listens on IPv4 only.

### Changed

- **Architecture and active docs refreshed for current terminology**: Rewrote `docs/architecture/README.md` around the current router/bridge/proxy split, moved dashboard refactor notes under `docs/notes/plans/`, cleaned current guides and client READMEs to match the repo-managed setup workflow, and labeled historical ADR/research documents so stale terms no longer read as current guidance.
- **LM Studio planner template**: Rewrote `clients/lm-studio/prompt_templates/planner.txt` to match the lightweight task-template format used by the other LM Studio presets and documented it in the template README.
- **LM Studio chat presets**: Rewrote the task presets in `clients/lm-studio/prompt_templates/` with consistent metadata, higher token budgets, clearer workflow-specific instructions, and an updated README for the on-disk template set.
- **5 new CLI clients**: `lm-studio`, `zed`, `jetbrains`, `codex`, `cherry-studio` added to `ClientType` enum. Each has `config_path()`, `config_key_path`, `install_strategy`, `extra_entry_fields`, and `is_bridge_client` properties. Cherry Studio is an HTTP client (like Open WebUI) connecting via `/v1/responses`. Codex uses TOML — `generate`/`install` raise `NotImplementedError` with a pointer to the manual config file.
- **`repo_dir()` method on `ClientType`**: Returns `clients/<name>/` relative to workspace root, preparing for per-client folder restructuring.
- **`build_cherry_studio_config()`**: Connection settings builder for Cherry Studio (mirrors `build_open_webui_config()`), targeting the `/v1/responses` endpoint.
- **28 new CLI tests** (63 → 91): Properties for all new clients, `wrap_for_client` for Zed/JetBrains, Cherry Studio generation, Codex `NotImplementedError`, generic merge, symlink install, JSONC parsing.

### Changed

- **Data-driven `wrap_for_client`**: Replaced if/elif chain with generic nesting using `client_type.config_key_path` tuple. Handles all formats: `mcpServers` (Claude/Cursor/Raycast/LM Studio), `mcp.servers` (VS Code), `context_servers` (Zed), `servers` (JetBrains). Adding future clients requires zero function changes.
- **Generic `ConfigInstaller._merge_generic()`**: Replaced `_merge_standard()` + `_merge_vscode()` with a single method navigating any key path depth. Supports all current and future config formats.
- **Symlink install strategy**: `ConfigInstaller` auto-detects symlink-safe clients (LM Studio, Cursor, Raycast) via `install_strategy` property. Writes config to `repo_dir()` and creates a symlink at the app's config path, making the repo the source of truth.
- **JSONC support**: `ConfigInstaller._load_jsonc()` and `ConfigValidator._strip_jsonc()` strip `//` comments and trailing commas, enabling merge/validation of Zed's `settings.json`.
- **Multi-format `ConfigValidator`**: `validate_config()` searches all known key paths (`mcpServers`, `mcp.servers`, `context_servers`, `servers`) instead of hardcoding two. `validate_file()` falls back to JSONC stripping on parse failure.
- **Multi-client `Diagnostician`**: `_check_installed_configs()` iterates all bridge clients with existing config files, replacing the single hardcoded Claude Desktop check.
- **CLI `list` command**: Now shows install strategy (`bridge, merge` / `bridge, symlink` / `http, merge`) for each client.

### Added (prior)

- **Local LLM recommendations guide** (`docs/guides/10-local-llm-recommendations.md`): Role-based model selection guide covering 8 use-case roles (Fast Chat, Reasoning, Coding, Assistant, Agent, Inline, Research, Embedding), 7 model families (Qwen3, Llama 4, Gemma 3, Phi-4, Mistral/Devstral, DeepSeek, GPT-OSS), quantization trade-offs with RAM formula, hardware requirement tables for 8/16/32/64 GB tiers, and PromptHub's current setup rationale.
- **New model cards**: `llm-qwen3-4b-2507`, `llm-qwen3-4b-thinking-2507`, `emb-nomic-embed-text-v1.5`, `emb-qwen3-embedding-0.6b` in `docs/notes/models/`. Removed 6 stale cards (gemma3-4b, gemma3-27b, qwen3-14b, qwen3-coder-30b, qwen35-2b, bge-m3).

### Changed

- **Simplified model inventory**: Reduced from 7 models to 4. All clients now use `qwen/qwen3-4b-2507` for enhancement (was per-client: gemma3:4b/gemma3:27b/qwen3-coder:30b). Orchestrator moved from `qwen3-14b-mlx` (14B, 40K ctx) to `qwen/qwen3-4b-thinking-2507` (4B thinking variant, 262K ctx). Total loaded memory: ~5 GB (down from ~13 GB+). No JIT model swapping — both LLMs stay resident.
- **LM Studio docs alignment**: Fixed reasoning field name in `/v1/responses` adapter — LM Studio v0.3.23+ uses `message.reasoning` (not `reasoning_content`). Now checks both fields for cross-server compatibility.
- **Documentation model audit**: Updated model references across 16+ documentation files (CLAUDE.md, steering/tech.md, ADR-008, 7 user guides, README.md, QUICKSTART.md, OLLAMA-OPENAI-API.md). Replaced all Ollama-style `model:tag` names with LM Studio `publisher/model` format. ADR-008 updated with 2026-03-28 simplification addendum.
- **Enhancement deduplication**: Extracted shared enhancement logic from `/v1/chat/completions` and `/v1/responses` into `_maybe_enhance()` helper — eliminates code duplication and drift risk.
- **Context window registry**: Simplified from 7 model entries to 2 (`qwen/qwen3-4b-2507`, `qwen/qwen3-4b-thinking-2507`), both with 262K context.
- **Cloud model local mappings**: Replaced 8 stale local model entries in `cloud-models.json` with 2 current models and their cloud fallback mappings.
- **LM Studio models inventory**: Updated `docs/notes/models/lm-studio-models.json` to reflect 4-model setup with engine versions (mlx-llm v1.4.0, llama.cpp v2.8.0) and loaded status.
- **.env.example**: Updated default model to `qwen/qwen3-4b-2507`, fixed "Ollama" comment to "LLM server".
- **`LLM_ORCHESTRATOR_MODEL` env var**: Orchestrator model is now configurable via `.env` instead of hardcoded in `agent.py`. Default: `qwen/qwen3-4b-thinking-2507`. Follows the same `Settings` → `Field` → `AliasChoices` pattern as `LLM_MODEL`.
- **Refactored duplicated code** (-87 lines net): Extracted `_handle_llm_error()` shared by `/v1/chat/completions` and `/v1/responses`; consolidated 3 identical `_restart/_start/_stop_server` helpers into parameterized `_server_action()`; extracted `_validated_server_action()` in dashboard router; extracted `_parse_json_response()` from nested orchestrator JSON parsing.
- **31 new unit tests** (125 → 156): `_parse_json_response()` (7 tests), `_handle_llm_error()` (4 tests), `_flatten_content()` (7 tests), `_build_responses_response()` edge cases (6 tests), `_server_action()` + thin wrappers (7 tests).

### Fixed

- **`temperature=0` bug in `/v1/responses`**: `body.temperature or 0.7` treated `0.0` as falsy, silently overriding deterministic output requests. Fixed to explicit `None` check.
- **SSE error JSON escaping**: Streaming error messages used hand-escaped string formatting that broke on newlines and backslashes. Replaced with `json.dumps()`.
- **JSON parse error in LLMClient**: `response.json()` on non-JSON responses (e.g., HTML error pages from misconfigured proxy) raised unhandled `JSONDecodeError`. Now caught and wrapped in `LLMError` with body preview.
- **Empty choices crash in `/v1/responses`**: `_build_responses_response()` accessed `choices[0]` without guard — empty LLM responses caused `IndexError`. Added null-safety with graceful empty response.

---

### Added (prior)

- **`clients/` directory**: Separated client application settings (VS Code, Codex, OpenClaw, Copilot OAI extension, Open WebUI MCPO example) from MCP bridge configs. `mcps/configs/` now holds only MCP bridge configs; `clients/` holds editor prefs, agent configs, and integration examples.
- **`docs/notes/` convention**: Established naming convention (`llm-`, `plan-`, `idea-`, `eval-` prefixes), YAML frontmatter with status lifecycle (`draft` → `review` → `final`), and README. Renamed misnamed `llm-gemma3:4b.md` → `llm-qwen3-14b-model-card.md`, `prompthub-rag-improvement-plan.md` → `plan-rag-improvement.md`.
- **Model cards** for all 5 local models: `qwen3:14b` (orchestrator + OpenClaw), `gemma3:4b` (default enhancement), `gemma3:27b` (Claude Desktop enhancement), `qwen3-coder:30b` (Claude Code enhancement), `bge-m3` (embeddings). Each card documents manifest, capabilities, parameters, PromptHub roles, and recommendations.
- **LLM stack inventory** (`docs/notes/llm-stack.md`): Rewritten with actual LM Studio state, three-layer pipeline docs (orchestrator → enhancement → proxy), per-client enhancement table from `enhancement-rules.json`, OpenClaw experimentation log, model-client pairing guide.
- **OpenClaw client**: API key `sk-prompthub-openclaw-001`, bridge config with `SERVERS` filter (duckduckgo, sequential-thinking, desktop-commander, browsermcp, context7). Configured with `qwen3:14b` as primary model after testing showed `qwen3:8b` and `glm-4.7-flash` inadequate for tool calling.
- **Chrome DevTools MCP server**: Added `chrome-devtools-mcp@latest` to MCP server roster. Connects to a running browser via CDP (`--browserUrl http://127.0.0.1:9222`) for debugging, profiling, performance analysis, network inspection, and browser automation. Set to `auto_start: false` (requires browser with remote debugging enabled). Google telemetry disabled via `--usageStatistics false`.
- **BrowserMCP server**: Added `@browsermcp/mcp` to MCP server roster. Drives existing Chrome tabs via extension WebSocket bridge — supports navigation, clicking, typing, screenshots, and accessibility snapshots. Set to `auto_start: false` (requires Chrome extension connection).
- **Open WebUI integration**: First-class PromptHub client connecting via HTTP (`/v1/` proxy + `/mcp-direct/mcp` Streamable HTTP). API key `sk-prompthub-open-webui-001` with enhancement disabled for lower latency. CLI support (`generate`, `install`, `validate`, `list`), `GET /configs/open-webui` endpoint, dashboard panel with connection status (15s HTMX polling), launch scripts (`start.sh`, `stop.sh`), and macOS LaunchAgent plist. 13 new tests (8 unit, 5 integration).
- **GATEWAY_SERVERS filter**: New `GATEWAY_SERVERS` env var (comma-separated) limits which MCP servers the Streamable HTTP gateway (`/mcp-direct/mcp`) exposes. Empty = all servers. Useful for reducing tool count when connecting smaller models (e.g., gemma3:4b) via Open WebUI. Applied in `build_mcp_gateway()` and respected on gateway rebuild.
- **MCP wrapper scripts** (`mcps/scripts/`): Secure shell wrappers for Obsidian MCP servers using macOS Keychain for API key retrieval. Includes `obsidian-mcp-tools.sh`, `obsidian-rest.sh`, `obsidian.sh`, and a README documenting the wrapper pattern, security benefits of `exec`, and template for new wrappers.
- **Cloud enhancement fallback (Path D)**: When the LLM server is unavailable, clients with `free_ok` or `any` privacy level fall back to OpenRouter free-tier models (e.g., `deepseek/deepseek-r1-0528:free`). `local_only` clients never leave localhost. Separate circuit breaker for OpenRouter (2 failures/60s).
- **Privacy boundary system (Path C)**: `PrivacyLevel` enum (`local_only`, `free_ok`, `any`) on per-client enhancement rules. `X-Privacy-Level` header can downgrade (more restrictive) but never upgrade. Perplexity and Raycast set to `free_ok`; all others default to `local_only`.
- **Persistent write-through cache (Path B)**: L1 in-memory + L2 SQLite hybrid cache. L2 survives restarts, L1 warmup on startup. Controlled via `CACHE_PERSISTENT=true` setting.
- **Client config .example files (Path A)**: `claude-desktop-config.json.example`, `vscode-settings.json.example`, `raycast-mcp-servers.json.example` for integration test contracts
- `app/tests/test_cloud_fallback.py` — 28 tests for cloud fallback flow, privacy gating, model mapping
- `app/tests/test_privacy_level.py` — 20 tests for privacy enum, downgrade-only semantics, config loading
- `app/tests/test_persistent_cache.py` — 24 tests for write-through cache, L2 persistence, warmup
- `extra_headers` field on `OpenAICompatConfig` — makes `LLMClient` reusable for any OpenAI-compatible provider
- `provider` field on `EnhancementResult` — tracks `"llm_server"` or `"openrouter"` for observability
- Cloud model mapping from `cloud-models.json` (`local_models` → free-tier cloud equivalents)
- 5 new settings: `OPENROUTER_ENABLED`, `OPENROUTER_API_KEY`, `OPENROUTER_BASE_URL`, `OPENROUTER_TIMEOUT`, `OPENROUTER_DEFAULT_MODEL`
- `app/tests/test_mcp_gateway.py` — 8 unit tests for dynamic client factory and gateway construction
- Gateway module docstring documenting the Streamable HTTP request path and dynamic factory pattern

### Changed (prior)

- **LLM backend abstraction**: Renamed all internal "Ollama" references to backend-agnostic "LLM" naming. Deleted native Ollama API client (~230 lines) and thinking-token NDJSON→SSE shim (~140 lines). One OpenAI-compatible code path works with LM Studio, Ollama, or any `/v1/` server. Settings: `LLM_HOST`, `LLM_PORT`, `LLM_MODEL`, `LLM_TIMEOUT` (old `OLLAMA_*` names still work as aliases). Routes: `/ollama/enhance` → `/llm/enhance`, `/ollama/stats` → `/llm/stats`, `/ollama/orchestrate` → `/llm/orchestrate`. Dashboard: "Ollama Models" → "Local Models".
- **Docs: LM Studio migration**: Removed user-facing references to Ollama and updated guides to recommend LM Studio as the local LLM provider (docs/guides, QUICKSTART.md, README.md). Added LM Studio CLI examples (`lms get`, `lms server start`) and switched enhancement examples to `/llm/enhance`.
- **Default enhancement model → qwen3.5:2b**: Replaced `gemma3:4b` with `qwen3.5:2b` (2.3B, Q8_0, 2.7 GB) as the default enhancement model across 6 clients (vscode, raycast, perplexity, cursor, comfyui, open-webui). Better instruction-following for text rewriting at lower resource cost. Fallback chain: `qwen3.5:2b → gemma3:27b → null`. Settings default updated. Cloud model mapping added. Model card created.
- **Raycast AI Chat provider**: Added `qwen3.5:2b` as second model in `clients/raycast-ai-providers.yaml` for fast text rewriting via Raycast prompt commands (Improve Writing, Change Tone, etc.).
- **Symlinks flipped to source-in-project**: All 8 client config symlinks were backwards (project symlinked to client location). Reversed so real files live in `clients/` and `mcps/configs/` (git-tracked), and client apps read through symlinks at their expected paths (e.g., `~/.config/raycast/mcp.json` → `~/prompthub/mcps/configs/raycast-mcp.json`). Exception: `vscode-ide.json` stays as inward symlink since VS Code's `settings.json` is a shared system file. Updated both READMEs with symlink convention docs.
- **Raycast AI provider config**: Added `clients/raycast-ai-providers.yaml` for Raycast Chat custom AI provider pointing to PromptHub's `/v1/` OpenAI-compatible proxy. Fixed 401 auth errors caused by `Bearer ` prefix duplication in the API key value.
- **MCP server cards**: Added 8 server cards in `docs/notes/servers/` documenting all MCP servers — tools, client availability, integration notes, and comparisons (browsermcp vs chrome-devtools-mcp).
- **`docs/notes/` subfolder reorganization**: Split flat `docs/notes/` into `models/`, `servers/`, `research/`, `plans/`, `dashboard/` subdirectories. Updated README with tables indexing all 23 files.
- **Scripts promoted to project root**: Moved `app/scripts/` → `scripts/` to sit alongside `docs/` for easier access. Moved `prompthub-start.zsh` and `prompthub-kill.zsh` from workspace root into `scripts/`. Deleted duplicate `open-webui-start.sh` and `open-webui-stop.sh` from root. Updated all references in CLAUDE.md, QUICKSTART.md, README.md, mcps/README.md, Open WebUI guide, LaunchAgent plist, and internal `sys.path`/`dirname` resolution in scripts.
- **LaunchAgent plists fixed**: Router plist symlink was backwards (repo pointed at `~/Library/LaunchAgents/`); reversed so repo is source of truth. Fixed OpenWebUI plist: expanded `~` to absolute paths (launchd doesn't expand tilde), added `WorkingDirectory`, and installed symlink to `~/Library/LaunchAgents/`. Both plists now use the repo copy as the canonical source.
- **Log consolidation**: All runtime logs now write to `logs/` in the project directory. Open WebUI logs moved from `~/.prompthub/open-webui.log` and `~/.prompthub/open-webui-launchd.log` to `logs/openwebui.log` (start script) and `logs/openwebui-stdout.log`/`logs/openwebui-stderr.log` (LaunchAgent). Router logs were already at `logs/router-stdout.log`/`logs/router-stderr.log`.
- **Docs migration to project root**: Moved `app/docs/` → `docs/` so documentation sits above both `app/` and `mcps/`, matching the actual system boundary. Updated all cross-references in CLAUDE.md, AGENTS.md, README.md, QUICKSTART.md, CHANGELOG.md, steering docs, and copilot-instructions.md. Removed `guides` symlink (no longer needed — `docs/guides/` is directly accessible).
- **MCP transport adapters doc**: Renamed `fastmcp-bridge.md` → `mcp-transport-adapters.md` and restructured into three clear sections: (1) Stdio Bridge, (2) Streamable HTTP Gateway, (3) Internal FastMCPBridge — with shared infrastructure (proxy route, cache-through, circuit breaker) in a common section.
- **main.py split (Path E)**: Reduced main.py from 1,421 → 505 lines by extracting 30+ route handlers into 7 focused modules under `router/routes/` (health, servers, mcp_proxy, enhancement, audit, pipelines, client_configs). Uses existing factory-with-getter-callables DI pattern.
- Enhancement service `enhance()` now attempts cloud fallback on all LLM server error paths
- `/llm/enhance` response includes `privacy_level` and `provider` fields
- `build_mcp_gateway()` now accepts `(supervisor, registry)` — mounts proxies for ALL configured servers, not just connected ones
- Architecture README: corrected `StdioBridge`/`ProcessManager` references to `FastMCPBridge`/`Supervisor`
- Modules README: updated dependency graph, integration test example, and error handling to reflect post-migration server module
- ADR-004: updated `Supervisor` constructor example (no longer takes `ProcessManager`)
- CLAUDE.md: updated with `routes/` module, privacy boundary, cloud fallback, `X-Privacy-Level` header, `OPENROUTER_*` env vars, `cloud-models.json` config
- Annotated historical audit/feature docs (`ASYNC-AUDIT.md`, `AUDIT-CODE-REVIEW.md`, `SECURITY-FIXES.md`, `KEYRING-INTEGRATION-COMPLETE.md`) with archival notes for removed `process.py`/`bridge.py` references
- Test suite: 153 → 225 passed (12 skipped)

### Fixed (prior)

- **Memory MCP client hardcoded port**: `MemoryMCPClient` was initialized with `base_url="http://localhost:9090"` instead of deriving host/port from `Settings`. Running the router on a non-default port (e.g., `PORT=8080`) caused Memory MCP sync to silently fail. Now derives the URL from `settings.host`/`settings.port` with `0.0.0.0` → `127.0.0.1` translation for loopback connectivity.
- **Script audit fixes**: Fixed broken `sys.path` in `test_security_alerts.py` and `test_keyring_integration.py` (pointed at `manual-tests/` instead of `app/`), stale `"obsidian"` server name → `"obsidian-mcp-tools"` in keyring test, and `((PASS++))` arithmetic crash under `set -e` in `validate-mcp-servers.sh`. Removed redundant `dev/run-tests.sh` (superseded by `test.sh`).
- **Open WebUI port configuration**: Dashboard panel (`_get_open_webui_info()`) now reads port from `~/.prompthub/open-webui.json` instead of hardcoding 3000, so the HTMX widget correctly detects Open WebUI on non-default ports
- **Open WebUI start script port precedence**: Fixed variable ordering in `start.sh` so the JSON config port is consulted before the hardcoded default (`env var > config file > 3000`)
- **Project path references**: Updated `~/.local/share/prompthub` → `~/prompthub` across 4 user guides, `validate-mcp-servers.sh`, and root start script (`$HOME/PromptHub` → `$HOME/prompthub`)
- **QUICKSTART.md script references**: Corrected `start-prompthub.zsh`/`kill-prompthub.zsh` to match actual filenames `prompthub-start.zsh`/`prompthub-kill.zsh`; fixed missing `~/` prefix in api-keys.json path
- **LLM setting defaults**: Changed `llm_host` from `host.docker.internal` (Docker) to `localhost` (local macOS), `llm_model` from `llama3.2:3b` (not installed) to `gemma3:4b`, and `llm_timeout` from 30s to 120s to match `.env` and documentation
- **Configs README phantom file**: Removed 4 references to nonexistent `mcp-servers-keyring.json`; replaced credentials section with actual inline keyring pattern used in `mcp-servers.json`
- **MCP gateway stale client references**: Rewrote `mcp_gateway.py` to use dynamic `FastMCPProxy(client_factory=...)` instead of `FastMCP.as_proxy(bridge.client)` — servers now survive restarts and late starts without gateway rebuild
- **Bridge.js tool name truncation**: Fixed `split('_', 2)` dropping tool name segments (e.g., `create_directory` → `create`); now uses `indexOf`/`substring` to split on first underscore only
- **Gateway topology rebuild**: Added `_rebuild_gateway()` in `main.py` for `install_server` and `remove_server` endpoints — gateway re-mounts after topology changes

- **Token budget for enhancement** (`context_window.py`): Caps enhancement input at 4,096 tokens — truncates at word boundaries with notice. Prevents wasting context on prompt rewrites for large inputs. `TokenBudget` class with `fits()`, `truncate()`, `summary()` methods.
- `register_model()` — register model context windows at runtime without editing source
- `app/tests/unit/test_context_window.py` — 20+ tests covering budget formula, truncation, word boundary snapping, registry mutations
- `app/templates/partials/token-budget.html` — Dashboard panel showing per-client token budgets
- `app/scripts/test.sh` — Test runner script (unit/integration/coverage/watch modes)
- Cloud model registry entries for task-specific models: `gemma3:4b`, `gemma3:27b`, `qwen3-coder:30b`, `qwen3:14b` with cloud upgrade/equivalent mappings
- `obsidian-mcp-tools` server entry in `mcp-servers.json` (keyring-sourced API key)
- API keys for `claude-code` and `obsidian` clients
- Project-level agent specs: `code-docs`, `user-manual` (`.claude/agents/`)
- **Data directory**: Cache DB moved from `/tmp/prompthub/cache.db` to `~/.prompthub/cache.db` via new `DATA_DIR` setting — persistent storage that survives reboots
- **`.mcp.json` consolidation**: Replaced 5 individual MCP server entries with single `prompthub` bridge — all tools now route through the PromptHub router for circuit breaking, caching, and audit
- **API key naming**: Renamed `*-dev001` keys to `*-001` across configs and docs
- **MCP client configs**: Replaced `claude-desktop-example.json` and `perplexity-mcp.json` with cleaner `claude-desktop.json`, `claude-code.json`, `perplexity.json`
- **LaunchAgent plist**: Changed from inline file to symlink pointing at `~/Library/LaunchAgents/`
- **Workspace**: Replaced `notes` symlink with Obsidian vault as VS Code workspace folder
- Enhancement `cache_db_path` fallback now reads from `settings.cache_db_path` (single source of truth)
- Disabled enhancement on raycast and vscode API keys (was enabled)
- CLAUDE.md: added token budget pattern, enhancement module description, available agents section, table formatting

### Removed

- `mcps/configs/claude-desktop-example.json` (replaced by `claude-desktop.json`)
- `mcps/configs/claude_desktop_config.json` (dangling symlink to Claude's live config)
- `mcps/configs/perplexity-mcp.json` (replaced by `perplexity.json`)
- `notes` symlink (replaced by workspace folder)

### Documentation TODO

- [x] **CLAUDE.md**: Add `X-Privacy-Level` header, `provider` response field, `OPENROUTER_*` env vars, `routes/` module, privacy/cloud patterns
- [x] **ADR-007**: Cloud fallback decision — why OpenRouter free-tier, why not Together/Groq/direct DeepSeek API
- [x] **`.env.example`**: Add `OPENROUTER_ENABLED`, `OPENROUTER_API_KEY`, `OPENROUTER_BASE_URL`, `OPENROUTER_TIMEOUT`, `OPENROUTER_DEFAULT_MODEL`, `CACHE_PERSISTENT`, `CACHE_DB_PATH`, `DATA_DIR`
- [x] **`docs/modules/`**: Update modules README with `routes/` package, enhancement privacy/cloud info
- [x] **`structure.md`**: Update steering doc with `routes/` package and updated line counts
- [ ] **Privacy & cloud fallback guide** (`docs/features/`): Privacy levels, per-client assignment, downgrade-only headers, cloud fallback flow, model mapping
- [ ] **Obsidian vault** (`~/Vault/PromptHub/`): User guide for getting OpenRouter API key and enabling cloud fallback

---

## [0.1.4] - 2026-02-14

### Added

- Steering documents for AI agents (`.claude/steering/product.md`, `tech.md`, `structure.md`)
- Complete OpenAPI 3.0 spec coverage (43 endpoints, including `/v1/*` proxy)
- Module coverage analysis (`docs/modules/COVERAGE-ANALYSIS.md`)

### Changed

- Documentation restructuring: fixed broken links, promoted completed features, archived stale docs
- Established documentation lifecycle pattern (reviews → features → archive)

### Fixed

- Stale `guides/` references across ~15 files updated to point to Obsidian vault

### Removed

- `PROJECT.md` (content incorporated into `.claude/steering/product.md`)

## [0.1.3] - 2026-02-13

### Changed

- Migrated user guides from `guides/` to Obsidian vault (`~/Vault/PromptHub/`)
- 28 user guide files created across 7 sections (Getting Started, Core Setup, Integrations, Workflows, Testing, Migration, Reference)
- New Cursor IDE integration guide added to Obsidian vault

### Removed

- `guides/` directory (50 files, 22,489 lines)

## [0.1.2] - 2026-02-12

### Added

- **Cursor IDE integration**: global `~/.cursor/mcp.json` with unified bridge
- **Obsidian MCP server**: configured with REST API plugin, SSL certificates
- **Greptile MCP server**: keyring-based API key authentication

### Fixed

- LLM_HOST normalization in settings (handles `http://localhost:11434` from env; also accepts OLLAMA_HOST for backward compatibility)
- Plaintext secrets removed from `.mcp.json`, stored in macOS Keychain
- Stale MCP paths updated from `~/.local/share/mcps/` to `~/prompthub/mcps/`

### Security

- GitHub token and API keys moved to keyring, removed from config files

## [0.1.1] - 2026-02-12

### Changed

- Renamed project from `agenthub` to `prompthub` across 169 files
- Standardized credential management on Python `keyring` (macOS Keychain)

## [0.1.0] - 2026-02-12

### Added

- **Core router**: FastAPI application at `localhost:9090`
- **MCP server management**: spawn, monitor, auto-restart stdio MCP servers
- **Prompt enhancement**: per-client LLM model routing (deepseek-r1, qwen2.5-coder)
- **OpenAI-compatible proxy**: `/v1/chat/completions` for desktop apps (Cursor, Raycast, Obsidian)
- **Circuit breakers**: per-server resilience (CLOSED → OPEN → HALF_OPEN)
- **Response caching**: SHA256-keyed L1 in-memory LRU cache
- **HTMX dashboard**: real-time monitoring UI
- **Audit system**: structured JSON logging, security alerts, integrity verification (score 9.0/10)
- **Unified MCP bridge**: single stdio server aggregating all MCP tools
- **Client configurations**: Claude Desktop, VS Code, Raycast setup scripts
- **Documentation pipeline**: multi-step LLM enhancement → Sequential Thinking → Obsidian workflow
- **7 MCP servers**: context7, desktop-commander, sequential-thinking, memory, deepseek-reasoner, obsidian, duckduckgo
- **30 API endpoints** + 10 dashboard endpoints + 3 OpenAI proxy endpoints
- **14 test files**: unit + integration tests (100% pass rate)
- **5 Architecture Decision Records** (ADRs)
- **OpenAPI 3.0 specification**

---

<!-- Release entries will be prepended here by scripts/release.sh -->
