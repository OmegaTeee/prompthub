# QwenStack-RAG Integration Design

PromptHub gains a top-level `rag/` subsystem that indexes eligible Git-tracked
workspace content with Qwen3 embeddings, reranks retrieved chunks, and uses the
locally installed Ornith model for grounded answers and patch proposals.

The subsystem is an on-demand stdio MCP server plus an administrative CLI. It
has its own virtual environment and persists rebuildable data under
`~/.prompthub/rag/`. It calls Ornith through PromptHub's authenticated `/v1`
proxy using a dedicated non-enhancing client identity.

Ornith may synchronize the index and create patch proposals, but no MCP tool may
modify repository files. Applying a proposal is a digest-gated CLI action that
rejects stale bases, dirty targets, unsafe paths, symlinks, and malformed diffs.
Applied changes are restricted to `rag/**` and are never committed automatically.

The implementation adapts the QwenStack-RAG architecture rather than copying its
CUDA/Ollama/Wikipedia demo source. Defaults are Qwen3-Embedding-0.6B,
Qwen3-Reranker-0.6B, and `ornith-1.5-9b` with the approved 8,192-token LM Studio
configuration.

The documentation uses `docs/models/rag.md` as the authoritative model-stack
reference. The feature guide summarizes behavior and safety boundaries, while
the operations guide links to the reference for installation, model lifecycle,
configuration, and troubleshooting details.
