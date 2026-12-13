# Salvaged Features from Stale Notes Plans — Backlog Parking Lot

> **Status:** Backlog only — none of these are scheduled or committed work.
> Written 2026-12-13 when the source docs in `docs/notes/plans/` were
> deleted as stale/noisy (the rest of `docs/notes/` was removed the same
> day). Each item records provenance so the idea survives
> without the dead context around it.

## Source disposition

| Source doc (deleted 2026-12-13) | Age | Disposition |
|---|---|---|
| `idea-dashboard-refactor-review.md` | 248d | Salvage #3; rest is review commentary on a doc not in this repo |
| `idea-dashboard-refactor-tech-overview.md` | 248d | Duplicate of the review + link farm. Nothing unique salvaged |
| `idea-llmpm-vllm-migration.md` | 195d | Mostly superseded (see below); salvage #2 |
| `plan-development-operations-mcp-requirements.md` | 123d | Read-side superseded by cli-coder/RAG; salvage #4, #5 |
| `progressive-tool-disclosure.md` | ~123d | Phases 1–2 shipped (PRs #31–33); salvage #6 |
| `idea-clients-folder-sunset.md` | 22d | Deleted with `docs/notes/` removal (2026-12-13); salvage #1 |

Already-done / obsolete (explicitly *not* salvaged):

- **Clients-folder sunset migration** — done by other means: client MCP
  configs left the repo entirely; the bridge-entry pattern is documented in
  `docs/guides/getting-started.md`. No `clients/` directory remains.
- **llmpm migration** — superseded by `hf-link-models.py` + `presets.ini`
  (manifest + staging symlinks + cache scanning), which covers registration
  and both-format handling for our GGUF-only local stack.
- **vLLM daemon** — premise (LM Studio-only serving) is gone: the llama.cpp
  router (`:18080`, presets, `--models-max 3`) is the serving layer now.
- **Progressive disclosure Phases 1–2** — shipped (bridge meta-tools,
  router tool profiles). See `docs/architecture/ADR-008` lineage.
- **Ops-MCP read tools** (`workspace_status`, `git_status`, `docs_search`,
  `catalog_*`) — superseded by cli-coder (guarded read-only repo tooling),
  RAG (docs/code search), and PromptHub's tool registry (catalog).
- **Grafana/Prometheus/OpenTelemetry stack + Redis rate limiter** — deferred
  indefinitely by the review's own advice; the HTMX dashboard + audit log
  remain the observability surface. Revisit only on multi-machine scaling
  or a concrete debugging need logs can't serve.

## Salvaged features (unbuilt, still valuable)

### 1. agentsync pilot for bridge-entry config sync

- **From:** `idea-clients-folder-sunset.md` (deleted with `docs/notes/` on 2026-12-13; idea salvaged here)
- **Idea:** Single source of truth (`.agents/`) for the near-identical PromptHub
  bridge MCP entry every client needs, synced to each client's config via
  symlink (`agentsync apply`), `CLIENT_NAME` as the only per-client variable.
- **Status:** Sunset itself is done; the sync tooling was never adopted.
  Per-project `.mcp.json` files are still hand-maintained (de-dup pain is
  documented in `2026-12-12-project-intel.md` Task 1 Step 4).
- **Trigger to revisit:** when adding a client/project config becomes a
  ≥3-file edit, or drift incidents recur. Pilot candidate: `vscode` in this
  repo. Open questions from the source (env-override loss, coverage of
  newer clients) still stand.

### 2. Model-usage stats (audit roll-up)

- **From:** `idea-llmpm-vllm-migration.md` (step 5) + dashboard review labels
- **Idea:** "Which model did what this week" — per-client/per-model enhance
  counts and token volumes rolled up from the audit log. llmpm's own stats
  were just HF popularity; the real data lives in PromptHub's audit infra.
- **Home:** Project Intel panel adoption/usage rows
  (`2026-12-12-project-intel.md` Tasks 4–5 already plan adoption counts;
  this extends them to model-level usage).

### 3. Enhancement ROI / A-B panel

- **From:** `idea-dashboard-refactor-review.md` (final section)
- **Idea:** Measure whether enhancement *helps*, not just that the router is
  up: per-client enhanced-vs-raw outcome proxies (retry rates, session
  length, token ratio), and an enhancement on/off comparison view.
- **Status:** Deferred until #2's measurement basics exist. The review's
  own prioritization (labels → overview → alerts first) is already reflected
  in the current HTMX dashboard panels.

### 4. Worktree list/create MCP capability

- **From:** `plan-development-operations-mcp-requirements.md` (goal 5, MVP table)
- **Idea:** `worktree_list` (read) and `worktree_create` (write, gated)
  exposed as fleet MCP tools so bridge agents (Claude Code etc.) can work
  in isolated worktrees for repair workflows.
- **Status:** Unbuilt. OpenCode has native worktree support, but bridge-only
  clients have no equivalent. Natural home: cli-coder's planned
  approval-gated mutating tier — not a new server.

### 5. Capability-contract principles for mutating tools

- **From:** `plan-development-operations-mcp-requirements.md` (contract,
  execution context, result envelope, sandbox rules)
- **Principles to reuse when cli-coder grows write capabilities:**
  runtime input validation (types alone insufficient); risk levels
  read/write/destructive declared per tool; stable result envelope
  `{ok, data, error:{code,message,retryable}, metadata:{durationMs,
  truncated, warnings}}`; server-owned execution context (caller cannot
  inject workspace/policy); path confinement resolved through symlinks;
  output caps; structured errors without stack traces or leaked secrets.
- **Status:** Design checklist only; cli-coder's current read-only tools
  already honor the spirit (guarded, bounded, structured).

### 6. Data-driven tier-1 selection (progressive disclosure Phase 3)

- **From:** `progressive-tool-disclosure.md` Phase 3 (optional, data-driven)
- **Idea:** Derive per-client `tier1_servers` from measured usage (audit /
  keeper adoption data) instead of hand-tuning, and surface drift
  ("client X never loads server Y") in Project Intel.
- **Home:** serena-keeper adoption metrics (`2026-12-12-project-intel.md`
  Task 4) feeding Task 3 disclosure defaults.

## Success criteria

None scheduled. This doc succeeds by making the deleted notes unnecessary:
if an idea above gets picked up, it graduates into a real plan with tasks;
if not, git history (`git log --follow`) remains the archive.
