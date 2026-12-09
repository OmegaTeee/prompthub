# RAG Model Stack

PromptHub's optional QwenStack-RAG subsystem retrieves repository context and
uses Ornith to answer grounded questions or draft reviewable changes. It runs
from the top-level `rag/` package in an isolated virtual environment and is not
started with the router by default.

Use this reference for the model roles, MCP tools, configuration, and safety
boundaries. For installation and troubleshooting commands, see the
[operations guide](../guides/operations.md#qwenstack-rag).

## Models and responsibilities

| Model | Default identifier | Responsibility |
| --- | --- | --- |
| Embedding | `Qwen/Qwen3-Embedding-0.6B` | Converts repository chunks and queries into vectors for dense retrieval. |
| Reranker | `Qwen/Qwen3-Reranker-0.6B` | Rescores retrieved candidates and selects the best context. |
| Maintainer | `ornith-1.5-9b` | Produces grounded answers and structured patch proposals from retrieved context. |

The embedding and reranker adapters load only when retrieval needs them. Device
selection uses CUDA first, then MPS, then CPU when `RAG_DEVICE=auto`. The
reranker retries on CPU if MPS cannot run the model.

Ornith is loaded through LM Studio from
`ornith-1.5-9b-uncensored-i1` with these approved defaults:

```text
identifier: ornith-1.5-9b
context length: 8192
parallel requests: 2
GPU offload: 0.75
```

The RAG service serializes model-loading attempts so concurrent requests do not
start duplicate `lms load` processes. Ornith requests go through PromptHub's
authenticated `/v1/chat/completions` proxy with enhancement disabled for the
dedicated `rag-maintainer` client.

## Retrieval flow

```text
Git-tracked files
  -> policy filter and semantic chunks
  -> Qwen3 embeddings and Chroma index
  -> dense candidates
  -> Qwen3 reranker
  -> cited context
  -> Ornith answer or proposal
```

Incremental synchronization hashes eligible Git-tracked files and updates only
added, changed, or deleted content. The index and manifest are rebuildable and
remain outside the repository under `~/.prompthub/rag/`.

The corpus policy fails closed around secrets and local state. It excludes
untracked files, Git internals, virtual environments, model files, generated
indexes, local environment files, credentials, and oversized files.

## MCP tools

| Tool | Loads Ornith | Changes repository files | Purpose |
| --- | --- | --- | --- |
| `rag_search` | No | No | Return reranked repository excerpts with path and line citations. |
| `rag_ask` | Yes | No | Answer a repository question from retrieved context. |
| `rag_sync` | No | No | Update or rebuild the index under `~/.prompthub/rag/`. |
| `rag_status` | No | No | Report index, model, device, and synchronization state. |
| `rag_propose_change` | Yes | No | Store a validated unified-diff proposal for review. |

PromptHub registers the stdio server as `qwenstack-rag`. It is on demand and has
a 900-second proxy timeout for model cold starts and full synchronization.

## Review and apply proposals

Ornith can propose changes only under `rag/**`. No MCP tool can apply a patch.
Review the stored proposal and apply it locally with the exact digest returned
when it was created:

```bash
rag/.venv/bin/ragctl proposal show <id>
rag/.venv/bin/ragctl apply <id> --digest <sha256>
```

Application rejects a changed digest, stale Git base, dirty target, malformed
diff, binary content, path traversal, paths outside `rag/**`, and symlink
targets. It runs `git apply --check` before writing and never creates a commit.

## Runtime configuration

All subsystem settings use the `RAG_` prefix.

| Setting | Default | Purpose |
| --- | --- | --- |
| `RAG_REPO_ROOT` | Current directory | Repository to index and validate proposals against. |
| `RAG_DATA_DIR` | `~/.prompthub/rag` | Chroma index, SQLite manifest, and stored proposals. |
| `RAG_PROMPTHUB_URL` | `http://127.0.0.1:9090/v1` | Authenticated OpenAI-compatible endpoint used for Ornith. |
| `RAG_PROMPTHUB_TOKEN` | Empty | Injected from Keychain by the PromptHub server registry. |
| `RAG_ORNITH_MODEL` | `ornith-1.5-9b` | LM Studio alias used in chat requests. |
| `RAG_EMBEDDING_MODEL` | `Qwen/Qwen3-Embedding-0.6B` | Hugging Face embedding model. |
| `RAG_RERANKER_MODEL` | `Qwen/Qwen3-Reranker-0.6B` | Hugging Face reranker model. |
| `RAG_DEVICE` | `auto` | Model device: automatic selection or an explicit Torch device. |
| `RAG_RETRIEVAL_CANDIDATES` | `20` | Dense candidates sent to the reranker. |
| `RAG_RERANK_TOP_K` | `5` | Reranked chunks retained by default. |
| `RAG_MAX_INPUT_TOKENS` | `6144` | Maximum context budget for Ornith input. |
| `RAG_MAX_OUTPUT_TOKENS` | `2048` | Maximum Ornith response size. |

Additional chunking, file-size, synchronization, LM Studio path, and loading
timeouts are defined in `rag/prompthub_rag/config.py`. Change settings through
environment variables rather than editing defaults.

## Model lifecycle

Install the RAG environment before starting the server. Missing Qwen models are
downloaded into the Hugging Face cache on first use, or can be prefetched:

```bash
hf cache download Qwen/Qwen3-Embedding-0.6B
hf cache download Qwen/Qwen3-Reranker-0.6B
```

Use the administrative CLI to inspect state, synchronize the index, or ensure
Ornith is loaded:

```bash
rag/.venv/bin/ragctl status
rag/.venv/bin/ragctl sync
rag/.venv/bin/ragctl sync --full
rag/.venv/bin/ragctl models ensure
```

The first request can be slow while models download or load. Keep the server
on demand unless the machine has enough memory to hold the embedding, reranker,
Ornith, and PromptHub enhancement models at the same time.

## Related documentation

- [Feature behavior](../guides/features.md#repository-rag-and-ornith-proposals)
- [Installation and troubleshooting](../guides/operations.md#qwenstack-rag)
- [Architecture decision](../architecture/ADR-010-qwenstack-rag.md)
