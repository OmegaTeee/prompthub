# QwenStack-RAG Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a safe, local, Ornith-maintained RAG subsystem to PromptHub.

**Architecture:** A separately packaged `rag/` stdio MCP server owns indexing, retrieval, model adapters, proposals, and the `ragctl` CLI. PromptHub registers it on demand and supplies a dedicated Keychain-backed bearer identity.

**Tech Stack:** Python 3.11+, FastMCP, ChromaDB, Sentence Transformers, Transformers, Torch, SQLite, httpx, LM Studio

**Spec:** `docs/superpowers/specs/2026-11-23-qwenstack-rag-design.md`

## Global Constraints

- Index only eligible Git-tracked files and fail closed around credentials.
- MCP tools never apply repository changes.
- CLI application is digest-gated, base-checked, target-clean, and limited to `rag/**`.
- Models and runtime state stay outside Git.
- The RAG MCP server is on demand, not auto-started.

## Review Focus

- Secret-bearing and local configuration files never enter the index.
- Proposal parsing cannot escape `rag/**` through traversal, symlinks, or diff metadata.
- Interrupted incremental sync remains repairable and never loses the prior usable index.
- Concurrent Ornith calls do not race model loading.
- A missing local model or backend returns a stable dependency error rather than hanging.

---

### Task 1: Package, chunking, and incremental index

- [ ] Write failing tests for corpus filtering, semantic chunks, additions, updates, and deletions.
- [ ] Implement settings, chunking, manifest storage, vector-store interfaces, and incremental synchronization.
- [ ] Run the Task 1 unit tests.

### Task 2: Retrieval models and Ornith client

- [ ] Write failing tests for retrieval ordering, token budgets, device fallback, model loading, and proxy requests.
- [ ] Implement lazy Qwen embedding/reranking adapters, on-demand LM Studio loading, and the PromptHub Ornith client.
- [ ] Run the Task 2 unit tests.

### Task 3: Proposals, CLI, and MCP tools

- [ ] Write failing tests for proposal schema, every unsafe-patch rejection, digest/base checks, and successful temp-repo application.
- [ ] Implement proposal storage/validation, `ragctl`, and the four read/propose MCP tools with strict schemas.
- [ ] Validate generated tool schemas and run Task 3 tests.

### Task 4: PromptHub integration, deployment, and documentation

- [ ] Register the on-demand MCP server and dedicated non-enhancing API identity with Keychain injection.
- [ ] Add RAG dependency deployment handling, CI coverage, ADR, changelog, a
  `docs/models/rag.md` model-stack reference, and links from the feature and
  operations guides.
- [ ] Run RAG tests, PromptHub's full suite, config validation, shell syntax checks, and an opt-in local-model smoke test.
