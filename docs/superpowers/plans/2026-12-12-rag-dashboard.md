# RAG Dashboard Module Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add an HTMX dashboard module to view and manage the PromptHub RAG subsystem (index status, sync, search, proposals) alongside existing dashboard panels.

**Architecture:** Extend the existing dashboard router with a new RAG partial that calls the RAG MCP server tools via the existing MCP proxy/gateway. The RAG server (`qwenstack-rag`) runs on-demand as a stdio MCP server; the dashboard uses the same proxy path (`/mcp/qwenstack-rag/tools/call`) that other clients use. This keeps the RAG venv isolated while surfacing its data in the dashboard.

**Tech Stack:** FastAPI, HTMX, Jinja2, existing MCP proxy infrastructure, `prompthub-rag` MCP tools (`rag_status`, `rag_sync`, `rag_search`, `rag_propose_change`)

**Spec:** `docs/architecture/ADR-010-qwenstack-rag.md`, `docs/models/rag.md`

## Global Constraints

- Python 3.11+, type hints required, 88-char lines (ruff format)
- Async everywhere (`httpx`, `asyncio`); never `requests`
- Route modules use factory-with-getter-callables pattern
- Tiered timeouts: httpx client 120s → middleware 60s (180s for slow paths)
- RAG server is on-demand (`auto_start: false`); dashboard must handle "not running" state
- RAG tools have long timeouts (sync: 900s, ask/propose: 420s); dashboard actions must not block UI
- No new global state; inject dependencies via factory callables
- Don't invent new config shapes when existing pattern fits
- RAG server runs in separate venv (`./rag/.venv/`) — cannot import `prompthub_rag` directly

## Review Focus

- **RAG server not running:** Dashboard shows "RAG server not running" with start button, not errors
- **Long-running sync:** Sync action returns immediately with "started" status; UI polls status
- **Empty index:** Search returns empty results gracefully; no 500 on no data
- **MCP proxy timeout:** Dashboard hx-trigger intervals respect proxy timeout (900s for sync)
- **Proposal review flow:** Dashboard shows proposal list + detail read-only; applying stays in the CLI (`ragctl apply <id> --digest …`) per ADR-010 — no apply action in the dashboard

---

### Task 1: Add RAG Dashboard Helper Functions in `main.py`

**Files:**
- Modify: `app/router/main.py` (add `_get_rag_info`, `_rag_action` helpers near line 299-386)

**Interfaces:**
- Consumes: `supervisor` (global), `registry` (global)
- Produces: `_get_rag_info() -> dict`, `_rag_action(action: str, **params) -> dict`

- [ ] **Step 1: Write the failing test**

```python
# tests/test_rag_dashboard_helpers.py
import pytest
from unittest.mock import AsyncMock, MagicMock, patch

async def test_get_rag_info_server_stopped():
    # When qwenstack-rag is not running, returns status="stopped"
    pass

async def test_get_rag_info_server_running():
    # When running, calls rag_status tool via MCP proxy
    pass

async def test_rag_action_sync_incremental():
    # Calls rag_sync(full=false) via MCP proxy
    pass

async def test_rag_action_sync_full():
    # Calls rag_sync(full=true) via MCP proxy
    pass
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_rag_dashboard_helpers.py -v`
Expected: FAIL (functions not defined)

- [ ] **Step 3: Implement helpers in `app/router/main.py`**

Add `_get_rag_info()` that:
1. Checks if `qwenstack-rag` server is running via `supervisor`/`registry`
2. If stopped: returns `{"status": "stopped", "message": "RAG server not running"}`
3. If running: calls MCP proxy `POST /mcp/qwenstack-rag/tools/call` with `{"name": "rag_status", "arguments": {}}`
4. Returns parsed status dict

Add `_rag_action(action: str, **params)` that:
1. Validates `qwenstack-rag` is running
2. Maps action to tool: `sync` → `rag_sync`, `search` → `rag_search`, `propose` → `rag_propose_change`
3. Calls MCP proxy with appropriate arguments
4. Returns tool result or error

Use `httpx.AsyncClient` with 120s timeout for status/search, 900s for sync.

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_rag_dashboard_helpers.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app/router/main.py tests/test_rag_dashboard_helpers.py
git commit -m "feat(dashboard): add RAG helper functions for status and actions"
```

---

### Task 2: Create RAG Dashboard Partial Endpoint and Template

**Files:**
- Modify: `app/router/dashboard/router.py` (add `/rag-partial` endpoint)
- Create: `app/templates/partials/rag.html` (new partial template)

**Interfaces:**
- Consumes: `get_rag_info` callable (injected via `create_dashboard_router`)
- Produces: HTML partial with RAG status, sync buttons, search form, proposal list

- [ ] **Step 1: Write the failing test**

```python
# tests/test_rag_dashboard_partial.py
import pytest
from fastapi.testclient import TestClient

def test_rag_partial_renders_stopped_state():
    # GET /dashboard/rag-partial returns HTML with "Not running" and Start button
    pass

def test_rag_partial_renders_running_state():
    # When rag_info has indexed_files > 0, shows stats and search form
    pass
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_rag_dashboard_partial.py -v`
Expected: FAIL (endpoint/template not exist)

- [ ] **Step 3: Implement endpoint in `app/router/dashboard/router.py`**

Add to `create_dashboard_router()`:
- New parameter `get_rag_info: Callable[[], Any]`
- New endpoint `@router.get("/rag-partial", response_class=HTMLResponse)`
- Calls `get_rag_info()`, passes to `partials/rag.html`

- [ ] **Step 4: Create `app/templates/partials/rag.html`**

Template sections:
1. **Status header**: Server state (running/stopped), indexed files, last sync, embedding/reranker/Ornith models, device
2. **Actions**: 
   - If stopped: "Start RAG Server" button (POST `/dashboard/actions/start/qwenstack-rag`)
   - If running: "Sync (Incremental)", "Sync (Full Rebuild)" buttons (POST `/dashboard/actions/rag/sync`)
3. **Search form**: Input + submit → HTMX swap results into `#rag-search-results`
4. **Search results area**: Empty div `id="rag-search-results"` for HTMX
5. **Proposals list**: Table of stored proposals (from `rag_status` or separate call) with "View" buttons

Use existing CSS classes (`card`, `btn`, `btn-sm`, `badge`, `status-dot`, `table`)

- [ ] **Step 5: Run test to verify it passes**

Run: `pytest tests/test_rag_dashboard_partial.py -v`
Expected: PASS

- [ ] **Step 6: Register endpoint in `main.py`**

Pass `get_rag_info=_get_rag_info` to `create_dashboard_router()`

- [ ] **Step 7: Commit**

```bash
git add app/router/dashboard/router.py app/templates/partials/rag.html app/router/main.py tests/test_rag_dashboard_partial.py
git commit -m "feat(dashboard): add RAG partial with status, sync, search, proposals"
```

---

### Task 3: Add RAG Action Endpoints (Sync, Search, Proposals)

**Files:**
- Modify: `app/router/dashboard/router.py` (add POST endpoints for RAG actions)

**Interfaces:**
- Consumes: `_rag_action` helper (via closure or new injected callable)
- Produces: JSON responses for HTMX actions; HTML partials for search results/proposal detail

- [ ] **Step 1: Write the failing tests**

```python
# tests/test_rag_dashboard_actions.py
async def test_rag_sync_action_incremental():
    # POST /dashboard/actions/rag/sync?full=false returns {"status": "success", ...}
    pass

async def test_rag_sync_action_full():
    # POST /dashboard/actions/rag/sync?full=true returns {"status": "success", ...}
    pass

async def test_rag_search_action():
    # POST /dashboard/actions/rag/search with query returns HTML results partial
    pass

async def test_rag_proposals_list():
    # GET /dashboard/rag-proposals-partial returns HTML table of proposals
    pass
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/test_rag_dashboard_actions.py -v`
Expected: FAIL

- [ ] **Step 3: Implement action endpoints in `app/router/dashboard/router.py`**

Add to `create_dashboard_router()`:
- New parameter `rag_action: Callable[[str, dict], Any]` (or reuse existing pattern)
- `POST /actions/rag/sync` — accepts `full` query param, calls `rag_action("sync", {"full": bool})`
- `POST /actions/rag/search` — accepts `query` form field, calls `rag_action("search", {"query": str, "top_k": 5})`, returns HTML partial `partials/rag-search-results.html`
- `GET /rag-proposals-partial` — calls `rag_action("proposals", {})`, returns HTML partial `partials/rag-proposals.html`
- `GET /rag-proposals/{proposal_id}` — returns proposal detail HTML partial

- [ ] **Step 4: Create search results partial `app/templates/partials/rag-search-results.html`**

Renders list of hits with: path, line range, score, snippet, citation

- [ ] **Step 5: Create proposals partial `app/templates/partials/rag-proposals.html`**

Table with: ID, summary, created, files; actions (View only — read-only)

- [ ] **Step 6: Create proposal detail partial `app/templates/partials/rag-proposal-detail.html`**

Shows full proposal read-only: summary, patch (diff), tests, citations, digest, and the exact `ragctl apply <id> --digest …` command to run locally. No apply button or confirmation modal

- [ ] **Step 7: Run tests to verify they pass**

Run: `pytest tests/test_rag_dashboard_actions.py -v`
Expected: PASS

- [ ] **Step 8: Commit**

```bash
git add app/router/dashboard/router.py app/templates/partials/rag-search-results.html app/templates/partials/rag-proposals.html app/templates/partials/rag-proposal-detail.html tests/test_rag_dashboard_actions.py
git commit -m "feat(dashboard): add RAG action endpoints (sync, search, proposals)"
```

---

### Task 4: Integrate RAG Panel into Main Dashboard Layout

**Files:**
- Modify: `app/templates/dashboard.html` (add RAG card to grid)

**Interfaces:**
- Consumes: `/dashboard/rag-partial` endpoint
- Produces: Updated dashboard with RAG panel

- [ ] **Step 1: Write the failing test**

```python
# tests/test_dashboard_integration.py
def test_dashboard_includes_rag_card():
    # GET /dashboard returns HTML containing hx-get="/dashboard/rag-partial"
    pass
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_dashboard_integration.py -v`
Expected: FAIL

- [ ] **Step 3: Modify `app/templates/dashboard.html`**

Add new card in the grid (after Tool Registry, before Token Budget):
```html
<!-- RAG System -->
<div class="card" hx-get="/dashboard/rag-partial" hx-trigger="load, every 30s" hx-swap="innerHTML">
  <div class="loading">Loading RAG status</div>
</div>
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_dashboard_integration.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app/templates/dashboard.html tests/test_dashboard_integration.py
git commit -m "feat(dashboard): add RAG panel to main dashboard layout"
```

---

### Task 5: Wire RAG Server Auto-Start on Dashboard Actions

**Files:**
- Modify: `app/router/main.py` (ensure `_server_action` handles `qwenstack-rag`)

**Interfaces:**
- Consumes: Existing `_start_server`, `_stop_server`, `_restart_server` helpers
- Produces: RAG server starts automatically when user clicks "Start RAG Server" or "Sync"

- [ ] **Step 1: Write the failing test**

```python
# tests/test_rag_server_autostart.py
async def test_start_rag_server_from_dashboard():
    # POST /dashboard/actions/start/qwenstack-rag starts the server
    pass

async def test_sync_triggers_autostart():
    # POST /dashboard/actions/rag/sync starts server if stopped, then syncs
    pass
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_rag_server_autostart.py -v`
Expected: FAIL (or passes if already works via existing server actions)

- [ ] **Step 3: Verify existing server actions work for `qwenstack-rag`**

The `qwenstack-rag` server is already in `mcp-servers.json` with `auto_start: false`. The existing `/dashboard/actions/start/{server}` endpoint should work. Verify the supervisor can start it.

If needed, adjust `_server_action` to handle the 900s proxy timeout for RAG server.

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_rag_server_autostart.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app/router/main.py tests/test_rag_server_autostart.py
git commit -m "feat(dashboard): ensure RAG server auto-starts from dashboard actions"
```

---

### Task 6: Integration Test & Documentation

**Files:**
- Modify: `docs/guides/operations.md` (add dashboard RAG section)
- Create: `docs/superpowers/specs/2026-12-12-rag-dashboard.md` (optional design note)

**Interfaces:**
- Consumes: All previous tasks
- Produces: Verified end-to-end flow, updated docs

- [ ] **Step 1: Run full test suite**

Run: `cd app && pytest tests/ -v`
Expected: All tests pass

- [ ] **Step 2: Manual verification checklist**

- [ ] Start PromptHub router (`uvicorn router.main:app --reload --port 9090`)
- [ ] Open dashboard at `http://localhost:9090/dashboard`
- [ ] Verify RAG panel shows "Not running" with Start button
- [ ] Click Start → server starts, panel updates with status
- [ ] Click "Sync (Incremental)" → sync runs, indexed_files updates
- [ ] Enter search query → results appear in panel
- [ ] Create a proposal via `rag_propose_change` (MCP tool) → appears in proposals list
- [ ] View proposal detail → shows diff, citations
- [ ] Verify proposal detail is read-only: shows digest + `ragctl apply` command, and offers no apply action

- [ ] **Step 3: Update `docs/guides/operations.md`**

Add section under "QwenStack-RAG" describing dashboard usage:
- How to start/stop RAG server from dashboard
- Sync options (incremental vs full)
- Search interface
- Proposal review workflow

- [ ] **Step 4: Commit**

```bash
git add docs/guides/operations.md
git commit -m "docs: add RAG dashboard usage to operations guide"
```

---

### Task 7: CHANGELOG Entry

**Files:**
- Modify: `CHANGELOG.md`

- [ ] **Step 1: Add entry under `## [Unreleased]`**

```markdown
### Added
- RAG dashboard panel: view index status, trigger sync (incremental/full), search repository, review Ornith proposals from the PromptHub HTMX dashboard.
```

- [ ] **Step 2: Commit**

```bash
git add CHANGELOG.md
git commit -m "changelog: add RAG dashboard feature entry"
```