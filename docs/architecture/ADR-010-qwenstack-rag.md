# ADR-010: On-Demand QwenStack-RAG Subsystem

**Status:** Accepted
**Date:** 2026-11-23

## Context

PromptHub's removed Markdown wiki was unused and stale. Repository-aware local
agents still need grounded search and a controlled way to suggest maintenance
changes without granting an uncensored generation model direct write access.
The referenced QwenStack-RAG project demonstrates dense retrieval and reranking,
but its Wikipedia, Ollama, CUDA, and Gradio assumptions do not fit PromptHub.

## Decision

Maintain an independent top-level `rag/` Python package. It is an on-demand
stdio MCP server registered with PromptHub and an administrative `ragctl` CLI.
Persistent Chroma and manifest state lives under `~/.prompthub/rag/` and can be
rebuilt from eligible Git-tracked files.

Qwen3 0.6B embedding and reranking models perform retrieval. Ornith 1.5 9B is
loaded in LM Studio only for grounded answers and structured patch proposals,
and is called through PromptHub's authenticated `/v1` proxy. MCP never applies
patches. A separate CLI verifies proposal digest, Git base, clean targets, safe
`rag/**` paths, and `git apply --check`, then updates the worktree without
committing.

## Consequences

- Heavy model dependencies do not enter the router virtual environment.
- First use may download models and has cold-start latency.
- Index and proposals are local, disposable state rather than tracked content.
- Ornith's behavior is constrained by deterministic validation and human review,
  not by trusting the model prompt.
