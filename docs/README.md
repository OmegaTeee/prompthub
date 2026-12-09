# Developer Documentation

Technical documentation for PromptHub developers and maintainers.

```bash
cd ~/prompthub
source .venv/bin/activate
uvicorn router.main:app --host 127.0.0.1 --port 9090 --reload
```

## [Glossary](glossary.md)

Canonical definitions for project terms (router, bridge, proxy, enhancement, privacy level, circuit breaker, etc.). Check here first when naming things in configs, docs, or code.

## Folders

| Folder                             | Contents                                                                     |
| ---------------------------------- | ---------------------------------------------------------------------------- |
| **[api/](api/)**                   | OpenAPI spec, endpoint reference, enhancement API                            |
| **[architecture/](architecture/)** | ADRs (stdio, circuit breaker, async-first, etc.) and comparison docs         |
| **[features/](features/)**         | Feature docs (OpenAI proxy, memory system)                                   |
| **[guides/](guides/)**             | User reference: getting-started, features, operations                        |
| **[models/](models/)**             | Local model stacks, runtime roles, and operating requirements                |
| **[modules/](modules/)**           | Module documentation (servers, tool registry)                                |

### Key References

- **[OPENAI-API.md](features/OPENAI-API.md)** — Dual API support (native + OpenAI-compatible)
- **[api/openapi.yaml](api/openapi.yaml)** — Full OpenAPI 3.0 spec (50 endpoints)
- **[modules/servers.md](modules/servers.md)** — Server lifecycle and stdio bridge documentation
- **[features/MEMORY-SYSTEM-COMPLETE.md](features/MEMORY-SYSTEM-COMPLETE.md)** — Session memory and context management
- **[modules/README.md#tool-registry](modules/README.md#tool-registry)** — Tool registry cache and bridge schema minification
- **[models/rag.md](models/rag.md)** — QwenStack-RAG models, tools, configuration, and safety boundaries

#### Contributing

See the project [README.md](../README.md) and [CLAUDE.md](../CLAUDE.md).
