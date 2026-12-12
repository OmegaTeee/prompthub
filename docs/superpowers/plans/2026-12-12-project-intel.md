# Project Intel: Serena Fleet, Keeper, and Dashboard Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Offer Serena code intelligence, per-repo RAG, and session memory to every agent (via the PromptHub bridge fleet) across projects (prompthub, dotfiles, fontforge, future repos), keep those registrations healthy with a small Ornith-summarized keeper, and surface one "Project Intel" dashboard panel so the user can see — at a glance — where every project stands and pick up where they left off.

**Architecture:** Three complementary intel layers behind one distribution point (the PromptHub fleet/bridge):

1. **Serena** — LSP code intel: exact symbols, references, diagnostics, safe refactors ("what the code *is*").
2. **RAG** (`qwenstack-rag` per repo) — semantic search over file content with citations ("what the files *say*").
3. **Session Memory** — decisions, preferences, prior attempts; client-scoped, decaying ("what we *decided and tried*").

Distribution decision (recorded): **bridge fleet is the system of record** — one `mcp-servers.json` entry per project per tool (`serena-dotfiles`, `rag-fontforge`, …), lifecycle/audit/disclosure handled centrally. Direct per-client Serena entries remain only for clients that do not use the bridge; the keeper audits parity. **Never both paths for the same project + client** (duplicate servers confuse agents and contend for one LSP cache).

**Tech Stack:** FastAPI, HTMX, Jinja2, existing MCP proxy/bridge, Serena 2.x via `uv tool` (`serena-agent`), `prompthub-rag` per-repo instances, Ornith via the local llama-router (`:18080`), launchd, SQLite session memory.

**Related plans/specs:** `docs/superpowers/plans/2026-12-12-rag-dashboard.md` (RAG panel — proposals are read-only there; no Apply button), `docs/architecture/ADR-010-qwenstack-rag.md`, `docs/models/rag.md`, `AGENTS.md` (fleet schema, tool disclosure, doc queue).

## Best-case scenario (what "working effectively" looks like)

### For the user

- Opening `http://localhost:9090/dashboard` shows one **Project Intel** panel: per project — Serena status/version/index age/health, RAG indexed files + last sync, memory recency, keeper drift warnings, and per-client tool adoption.
- Starting a *new* agent session in any project, the agent already knows where things stand: the keeper's latest summary is a tagged session-memory fact, so "where did we leave off on dotfiles?" is answerable without re-derivation.
- Upgrades are one command (`uv tool upgrade serena-agent`) + fleet restarts; staleness, index drift, and config mismatches are flagged by the keeper before they cause mysterious agent failures.
- Nothing needs rediscovering per client: register once in the fleet, every bridge agent benefits.

### For the agents

- The *right* tool is the *easy* tool: coding clients get Serena/RAG in tier-1 (or `full`) disclosure; orchestrator/enhancement hints route questions to the correct layer (Serena for structure, RAG for concepts/docs, memory first for prior decisions).
- Tools are fresh (keeper-enforced index/sync age), so structured intel beats a shell workaround on merit — and when an agent still greps for a trivial task, that's fine and expected.
- Adoption is measured (audit/activity log → keeper → panel), so routing problems are visible as data ("Claude Code: Serena 0 calls this week") and fixable with a hint/disclosure tweak rather than blame.

## Global Constraints

- Python 3.11+, type hints, 88-char lines; async everywhere; no new global state (factory-with-getter/closure injection, as existing dashboard helpers).
- Fleet entries: stdio, **absolute binary paths** (LaunchAgent `PATH` is unreliable), `auto_start: false` for heavyweight per-project servers (Serena LSP, RAG), `restart_on_failure: true`, explicit `proxy_timeout` for slow first calls.
- Middleware timeout is 60s default (180s on extended paths) — fleet calls that can exceed it (cold index, first health-check) must be designed around it (background/refresh pattern), not by silently widening everything.
- **Typed actions only:** local models (Ornith) never generate shell commands. Keeper mutations are allowlisted argv (`serena project health-check|index`, PromptHub API restart) and, in v1, *report-only* — upgrades/restarts on external repos require user confirmation. Server lifecycle actions stay audited (`audit_admin_action`).
- RAG on external repos is **read-only in practice** in v1: `rag_propose_change` hardcodes the `rag/**` path allowlist (`_safe_diff_path`), meaningless outside PromptHub. Proposals for external repos wait for a configurable allowlist (Phase 2, separate decision).
- Memory namespacing: search filters by **client**, not project. Convention: one session per project and/or `project:<name>` tags on facts; keeper-written facts always tagged `project:<name>` + `source:serena-keeper`.
- Tests live in `app/tests/unit/` (existing stub-supervisor/fake-callable patterns); run from `app/` (`cd app && pytest tests/`). No real-HTTP tests (`conftest.block_real_http`); fleet/Serena integration verified manually + via `validate-mcp-servers`.
- One logical change per commit; CHANGELOG bullet under `## [Unreleased]`; docs updated in place (`docs/guides/operations.md`), no new guide files.

## Review Focus

- **FontForge gate: RESOLVED (PASSED).** The local `fontforge` checkout is a 64-file Python toolkit, not upstream C FontForge — activation/indexing are trivial (4.2s / 1.3s). Only caveat: bare-import cross-file references need `pyrightconfig.json` `extraPaths` (added). Revisit only if the upstream C codebase is ever onboarded.
- **Shell LS dependency:** the `shell` language server depends on the external-adapter install inside Serena's uv venv; `uv tool upgrade serena-agent` wipes it (reinstall per `dotfiles/scripts/serena-shell-adapter/README.md`). The keeper (Task 4) checks `shell` registration as part of binary-currency checks.
- **No duplicate paths:** for any (client, project) pair, exactly one Serena registration (fleet *or* direct).
- **Graceful degradation:** panel and keeper must render cleanly when servers are stopped, keeper report is missing/stale, or a project has no RAG instance.
- **Adoption, not enforcement:** never block shell/grep fallbacks; measure and nudge via disclosure + hints.

---

### Task 1: Onboard Serena per project + register fleet entries

**Files:**
- Modify: `app/configs/mcp-servers.json` (add `serena-prompthub`, `serena-dotfiles`, `serena-fontforge`)
- External (per project, one-time): `serena project create <path> [--language …] [--index]` (prompthub/dotfiles already onboarded — verify, don't re-create), `serena project health-check`
- Create (dotfiles repo): `scripts/serena-shell-adapter/` — SolidLSP entry-point adapter registering the external `shell-lsp` binary as the `shell` language server (`.sh`/`.bash`/`.zsh`); installed into Serena's uv-tool venv
- Modify (local Serena state, not committed as code): `.serena/project.yml` in prompthub + dotfiles (`bash` → `shell`, `shell_lsp_path` set)

**Interfaces:**
- Consumes: installed `serena` binary (`uv tool` `serena-agent`, `~/.local/bin/serena`), PromptHub fleet schema (`ServerConfig`: command/args/env/auto_start/restart_on_failure/max_restarts/health_check_interval/proxy_timeout)
- Produces: three fleet entries, e.g.
  ```json
  "serena-dotfiles": {
    "package": "serena-agent",
    "transport": "stdio",
    "command": "/Users/visualval/.local/bin/serena",
    "args": ["start-mcp-server", "--project", "/Users/visualval/workspaces/dotfiles",
             "--context=vscode", "--enable-web-dashboard", "false"],
    "env": {},
    "auto_start": false,
    "restart_on_failure": true,
    "max_restarts": 3,
    "health_check_interval": 30,
    "proxy_timeout": 300,
    "description": "Serena LSP code intel for dotfiles"
  }
  ```

- [x] **Step 1a: Prompthub gate — PASSED (2026-12-12).** Project already onboarded (python/typescript/bash/yaml/json/markdown). Health-check passed; LS init 13.0s (json slowest at 12.9s due to a **1.4 GB JSON symbols cache** vs 3.7 MB python cache). Applied: pruned `.serena/cache/json`, added `ignored_paths` (`utilities/llama.cpp.symlink/**`, `mcps/node_modules/**`) — note the bash LS still scans the symlink tree itself and emits a few harmless warnings. Post-fix health-check: **6.5s wall** (was 51.4s).
- [x] **Step 1b: Shell language server — shell-lsp adapter (2026-12-12).** Serena's built-in `bash` LS only matches `.sh`/`.bash` and hardcodes npm `bash-language-server` (no command override), leaving dotfiles' 30 `.zsh` files and prompthub's 4 `.zsh` scripts (incl. `prompthub-update.zsh`) invisible. Built `scripts/serena-shell-adapter` in the dotfiles repo: SolidLSP entry-point registration (`solidlsp.language_server_registration`) launching `~/.local/bin/shell-lsp serve` (verified capabilities: documentSymbol/definition/references/completion all present). Installed into the serena-agent uv venv (`uv pip install --python …/uv-tools/serena-agent/bin/python …`); **must be reinstalled after every `uv tool upgrade serena-agent`** (venv recreated) — keeper (Task 4) must check for the `shell` registration. Switched `bash` → `shell` in dotfiles + prompthub `project.yml`. Verified: dotfiles health-check **passed in 3.1s** (shell LS startup 0.018s; `find_symbol` hit a `.zsh` symbol with 5 references); prompthub health-check **passed in 4.5s** (shell startup 0.068s vs bash 3.3–4.1s; symlink warnings dropped to ~1).
- [x] **Step 1c: Fontforge gate — PASSED (2026-12-12).** Correction to plan assumptions: `~/workspaces/fontforge` is a small Python font toolkit (64 tracked files, 19 `.py`), **not** the upstream C FontForge codebase. Already onboarded (old-format `languages:` auto-migrated by Serena 2.1.0 to `language_servers: [python]`). Health-check passed (**4.2s** wall; python LS startup 0.75s); `serena project index` indexed 19 files in **1.3s**, cache 588 KB. Accuracy probe (throwaway stdio MCP client spawning `serena start-mcp-server --project …/fontforge`): `find_symbol` exact; `find_referencing_symbols` initially missed cross-file bare-import references (`from kern import …` with runtime `sys.path` insertion) — fixed by adding `pyrightconfig.json` (`extraPaths: ["scripts"]`, venv pointed at `./venv`), after which references matched grep ground truth across `scripts/kern.py`, `mcp-server/server.py`, `tests/test_integration.py`. **Fleet-ready** at `proxy_timeout: 300` (cold-start needs ≪60s middleware cap).
- [x] **Step 2: Add fleet entries — DONE (2026-12-12).** `serena-prompthub`, `serena-dotfiles`, `serena-fontforge` added to `app/configs/mcp-servers.json` (absolute binary path, `auto_start: false`, `proxy_timeout: 300`, `--context=vscode --enable-web-dashboard false`); JSON validated; deployed to the running daemon (backup `mcp-servers.json.bak-20261212-serena-fleet` in deployed configs) + daemon restarted. **Dev-side commit still pending** (deploy script ff-merges from main, so the formal merge must land the identical file).
- [x] **Step 3: Validate — DONE (2026-12-12).** `validate-mcp-servers.sh`: all three `FOUND /Users/visualval/.local/bin/serena`. Live via daemon API + `/mcp/{server}/` proxy: each `POST /servers/{name}/start` → `running`; `tools/list` → 20 tools per instance (vscode context); symbol calls correct — dotfiles `find_symbol p10k_config_opts` → `config/zsh/.p10k.zsh:24` (230 ms, `timeout_used: 300.0` confirms fleet timeout applied), fontforge `find_referencing_symbols extract_kerning` → `scripts/kern.py` + `mcp-server/server.py` + `tests/test_integration.py`, prompthub `find_symbol create_dashboard_router` → `app/router/dashboard/router.py:32`. All three stopped afterward to restore on-demand state.
- [x] **Step 4: De-duplicate — DONE for repo-tracked configs (2026-12-12).** Direct `oraios/serena` and `headroom` entries removed from `.mcp.json` (user edit; bridge entry remains), stale `oraios/serena`/`headroom` sampling keys removed from `.vscode/settings.json`. Remaining (keeper, Task 4): audit user-level client configs outside this repo (Claude Code/Codex/OpenCode/VS Code user settings) for direct Serena registrations; keep direct only for non-bridge clients. Note: the VS Code bridge entry in `.mcp.json` pins `TOOL_DISCLOSURE=progressive` with tier-1 `sequential-thinking,context7,memory` — `serena-prompthub` is discoverable via `load_server_tools` but not seeded until Task 3.
- [x] **Step 5: Commit — DONE (2026-12-12, local `main`, not pushed).** `feat(fleet): register per-project Serena instances and dedupe direct entries` + `docs: add project intel (Serena fleet, keeper, dashboard) plan`. Deployed daemon already runs the identical `mcp-servers.json` (manual copy + restart during validation); the next `prompthub-update.zsh` ff-merge converges it.

---

### Task 2: Per-repo RAG fleet entries (read-only) for dotfiles + fontforge

**Files:**
- Modify: `app/configs/mcp-servers.json` (add `rag-dotfiles`, `rag-fontforge` modeled on `qwenstack-rag`)

**Interfaces:**
- Consumes: `prompthub-rag` MCP (`rag_status`, `rag_sync`, `rag_search`, `rag_ask`), per-server `env` (`RAG_REPO_ROOT`, `RAG_DATA_DIR`, `RAG_ORNITH_SKIP_LMS_LOAD`, `RAG_ORNITH_MODEL=ornith`)
- Produces: two additional on-demand RAG servers with isolated data dirs (`~/.prompthub/rag-dotfiles`, `~/.prompthub/rag-fontforge`); proposals explicitly out of scope for external repos in v1

- [ ] **Step 1: Add entries** — clone the `qwenstack-rag` shape; set per-repo `RAG_REPO_ROOT`/`RAG_DATA_DIR`; keep `proxy_timeout: 900` for sync-class calls; `auto_start: false`.
- [ ] **Step 2: Initial sync per repo** (background/manual — first sync is minutes, models cold); verify `rag_status` shows expected file count and `rag_search` returns cited hits.
- [ ] **Step 3: Document the proposal limitation** in the server `description` + operations guide: search/ask assigned; `rag_propose_change` not offered for external repos until the `rag/**` allowlist becomes configurable (Phase 2).
- [ ] **Step 4: Commit** — `feat(fleet): add per-repo RAG instances for dotfiles and fontforge (read-only)`

---

### Task 3: Agent routing — disclosure defaults + prompt hints + memory namespacing

**Files:**
- Modify: `app/configs/enhancement-rules.json` (`tool_profile` tier-1 / disclosure for coding clients)
- Modify: `app/router/orchestrator/agent.py` (repo-intel routing block next to the existing memory-routing block in `SYSTEM_PROMPT`)
- Modify (per project, may be other repos): one-line preference in each project's `AGENTS.md`/`CLAUDE.md` — "Prefer Serena tools for symbol/reference work and RAG for conceptual/doc search; fall back to grep only when unavailable."
- Docs: `docs/guides/operations.md` (namespacing convention)

**Interfaces:**
- Consumes: bridge meta-tools (`discover_tools`/`load_server_tools`), per-client `tool_profile`, orchestrator `context_hints` (`check_memory_first` precedent)
- Produces: coding clients see Serena/RAG without a discovery round-trip; orchestrator emits `check_repo_first`-style hints; memory convention = session-per-project and/or `project:<name>` tags

- [ ] **Step 1: Disclosure** — add `serena-*` (matching project) and `rag-*` servers to tier-1 for clients that do heavy code work in those projects; leave chat/general clients on progressive discovery.
- [ ] **Step 2: Orchestrator hint block** — symbol/reference/rename questions → Serena; conceptual/"how does X work" → RAG; prior decisions/attempts → memory first, then verify against Serena/RAG. Keep explicit user intent supreme (mirroring the memory block's carve-out).
- [ ] **Step 3: Memory convention** — document + apply: sessions per project, facts tagged `project:<name>`; keeper facts always `source:serena-keeper`.
- [ ] **Step 4: Project instruction one-liners** in prompthub/dotfiles/fontforge agent docs.
- [ ] **Step 5: Verify** — fresh bridge session for a coding client: Serena tools visible without discovery; ask "where did we leave off on X" and a symbol-reference question; confirm correct tool paths taken (audit log).
- [ ] **Step 6: Commit** (split per repo if needed) — `feat(routing): repo-intel disclosure defaults, orchestrator hints, memory namespacing`

---

### Task 4: `serena-keeper` — deterministic checks, Ornith summary, memory write-back

**Files:**
- Create: `utilities/serena-keeper/check.py` (stdlib-only, like `hf-link-models.py`)
- Create: `utilities/serena-keeper/launchd/com.visualval.serena-keeper.plist` (daily; installed to `~/Library/LaunchAgents`)
- Create: `utilities/serena-keeper/README.md`

**Interfaces:**
- Consumes: project registry (its own small list: name → path → fleet server name → client config locations); `serena --version`; `serena project health-check`; git status/diff for index-age; PromptHub fleet API (`GET /servers`); audit/activity data for adoption counts; Ornith via `http://127.0.0.1:18080` (`ornith` alias); session-memory API (`POST /sessions`, facts)
- Produces: `~/.prompthub/serena-keeper/report.json` + `report.md` (panel + human readable); one Ornith summary fact per project in session memory (tagged, only when something changed or weekly); exit code/log lines for launchd

**Checks (per project):**
1. Binary currency — installed `serena-agent` version vs available (`uv tool upgrade --dry-run`-style check; report-only).
2. Health — `serena project health-check` pass/fail + first failing detail.
3. Index freshness — changed-file count since last index/sync; stale threshold → recommend `serena project index` / RAG sync.
4. Config parity — fleet entries ↔ direct client entries ↔ expected project list; missing `AGENTS.md`/`CLAUDE.md` preference line flagged.
5. Adoption — Serena/RAG/memory call counts per client from audit/activity (last 7d) vs shell-search proxies; report-only, feeds the panel.

- [ ] **Step 1: Checker skeleton** — registry-driven; each check isolated in try/except (one project's failure never fails the run); JSON report schema versioned.
- [ ] **Step 2: Ornith summary** — fixed prompt template over the JSON report (never raw shell access for the model); output stored in report + memory fact; dedupe (skip write-back if summary unchanged).
- [ ] **Step 3: Actions (v1 report-only)** — recommended commands printed in report (`uv tool upgrade serena-agent`, `serena project index <path>`, fleet restart via dashboard). No auto-mutation; `--auto-restart` deferred to Phase 2 decision.
- [ ] **Step 4: Launchd install** — daily `StartCalendarInterval`, log file, `install-links`-style symlinking if runtime copies are needed.
- [ ] **Step 5: Tests** — unit tests with fixture reports/configs (no live Serena/LLM): schema, parity logic, freshness thresholds, dedupe.
- [ ] **Step 6: Commit** — `feat(utilities): add serena-keeper project health checker with Ornith summaries`

---

### Task 5: Project Intel dashboard panel

**Files:**
- Modify: `app/router/main.py` (`_get_project_intel()` helper near `_get_memory_info`/`_get_tool_registry_info`)
- Modify: `app/router/dashboard/router.py` (add `get_project_intel` injection + `GET /projects-partial`)
- Create: `app/templates/partials/projects.html`
- Modify: `app/templates/dashboard.html` (Project Intel card; place after Memory card)

**Interfaces:**
- Consumes: live fleet status (`_get_servers`), keeper `report.json` (mtime = "last checked"), RAG status via existing patterns only when the server is already running (never auto-start from a poll)
- Produces: one row per project — Serena (status, version, index age, health), RAG (indexed files, last sync; "not running" state), Memory (recent sessions for the project namespace), Keeper (summary line + drift warnings), Adoption (7d call counts per client)

- [ ] **Step 1: Failing tests** (fake `get_project_intel`, missing-report and stopped-server fixtures) in `app/tests/unit/`.
- [ ] **Step 2: Helper** — merge fleet status + keeper report; tolerate missing/stale report (`"Keeper: not run yet / stale"`), unknown projects, stopped RAG. No subprocess, no Serena CLI, no LLM calls on the poll path.
- [ ] **Step 3: Partial + template** — reuse `card`/`table`/`badge`/`status-dot` classes; escape all keeper/model text (no `|safe`); include "last checked" age.
- [ ] **Step 4: Layout card** — `hx-get="/dashboard/projects-partial"`, `hx-trigger="load, every 60s"` (keeper-paced data; 30s is wasteful).
- [ ] **Step 5: Verify** — dashboard renders with all servers stopped, with Serena running, with keeper report absent; visual check via screenshot/console (artifact-emulator skill if applicable).
- [ ] **Step 6: Commit** — `feat(dashboard): add Project Intel panel (Serena/RAG/memory/keeper per project)`

---

### Task 6: End-to-end verification — "pick up where I left off"

**Files:** none (verification only; fix-forward commits if gaps found)

- [ ] **Step 1: Full suite** — `cd app && pytest tests/ -v`; `ruff check router/`; RAG suite if `rag/` touched.
- [ ] **Step 2: Fresh-session pickup test** — new agent session (bridge client) in dotfiles: asks "where did we leave off?", a symbol-reference question, and a conceptual question. Expected: memory fact surfaces keeper state; Serena answers structure; RAG answers concept — each cited correctly, no shell-grep detour for the structural question.
- [ ] **Step 3: Keeper run** — execute once manually; confirm report, memory fact (tagged, deduped on re-run), and panel update.
- [ ] **Step 4: Upgrade drill** — `uv tool upgrade serena-agent` (if available), restart one fleet instance via dashboard, confirm version row updates and health stays green.
- [ ] **Step 5: Failure paths** — stop the daemon's RAG instance mid-panel-poll (graceful "not running"), corrupt/rename keeper report (panel still renders), stop a Serena instance (panel shows stopped, start button works).

---

### Task 7: Documentation + CHANGELOG

**Files:**
- Modify: `docs/guides/operations.md` (Project Intel section: registry, keeper job, upgrade procedure, memory namespacing, fleet-vs-direct rule)
- Modify: `docs/glossary.md` (Serena, keeper, project intel entries — if the term is introduced to users)
- Modify: `CHANGELOG.md`

- [ ] **Step 1: Operations guide** — per-project onboarding checklist (create/index/health-check → fleet entry → tier-1 → instruction one-liner), keeper report locations, upgrade+restart procedure, adoption-row interpretation.
- [ ] **Step 2: CHANGELOG** — one sentence under `## [Unreleased] > Added`.
- [ ] **Step 3: Commit** — `docs: document project intel (Serena fleet, keeper, panel)`

---

## Phase 2 candidates (explicitly out of scope)

- Configurable RAG proposal allowlist (`RAG_PROPOSAL_ROOTS`) → enable `rag_propose_change` for external repos.
- Keeper `--auto-restart` after Serena upgrades (typed, audited, opt-in per project).
- Direct-entry generator: keeper writes per-client Serena blocks from the fleet registry instead of auditing humans' copies.
- Adoption nudges: when a client's shell-search ≫ structured calls for a week, keeper drafts a hint/disclosure change for review (never auto-applies prompt changes).
- FontForge-scoped Serena indexing (subdirectory projects) if full-repo activation proves too heavy.

## Success criteria

- [ ] Any bridge agent, in any registered project, reaches Serena/RAG/memory without per-client config hunting.
- [ ] A fresh session can state where work left off (memory) and back structural/conceptual claims with Serena/RAG evidence.
- [ ] The dashboard answers "is everything healthy, fresh, and current?" for all projects in one glance, including adoption drift.
- [ ] Serena/RAG upgrades and reindexing are one-command, audited, and never silent.
