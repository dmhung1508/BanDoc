# BanDoc LightRAG - AI Features

## Overview
BanDoc LightRAG is an AI-first Retrieval-Augmented Generation platform focused on long-form content understanding, character extraction, and multi-workspace querying.

This README intentionally focuses only on the AI parts of this repository.

Web demo: https://graph.8am.vn/webui/

## AI Features
- Multi-workspace RAG engine:
  - Isolates data by workspace for safer multi-tenant usage.
  - Supports document indexing and retrieval across local/external storages.
  - Uses graph-aware retrieval strategies for better context quality.

- AI conversational query:
  - Supports standard query and streaming query modes.
  - Keeps context with configurable retrieval and reranking behavior.
  - Returns references/citations to improve answer traceability.

- Character extraction and roleplay context:
  - Extracts main characters from indexed content.
  - Generates structured fields such as description, avatar prompt, and roleplay prompt.
  - Exposes character-centric APIs for downstream chat or UI experiences.

- Avatar generation pipeline:
  - Generates avatar images from character prompts.
  - Applies prompt sanitization and style-consistency logic.
  - Serves generated images through local static avatar routes.

## AI Architecture
- Core RAG orchestration:
  - Main module: lightrag/lightrag.py
  - Supporting operations: lightrag/operate.py
  - Storage abstractions and adapters: lightrag/base.py and lightrag/kg/

- API server layer:
  - Entrypoint: lightrag/api/lightrag_server.py
  - Query endpoints: lightrag/api/routers/query_routes.py and lightrag/api/routers/multi_workspace_query_routes.py
  - Multi-workspace upload/graph endpoints: lightrag/api/routers/multi_workspace_upload_routes.py and lightrag/api/routers/multi_workspace_graph_routes.py

- Character and avatar AI services:
  - Character processing routes: lightrag/api/routers/character_routes.py
  - Avatar generation client: lightrag/api/grok_imagine.py
  - Avatar prompt templates: lightrag/api/avatar_prompts.py

## AI Configuration
1. Configure model/provider settings and keys:
- File: env.example (copy to .env)
- Set LLM_BINDING, LLM_MODEL, LLM_BINDING_HOST, LLM_BINDING_API_KEY
- Set EMBEDDING_BINDING, EMBEDDING_MODEL, EMBEDDING_DIM, and related fields

2. Configure runtime behavior for AI pipeline:
- File: .env
- Typical controls: MAX_ASYNC, MAX_PARALLEL_INSERT, WORKSPACE, TIMEOUT

3. Configure query and API behavior:
- File: lightrag/api/routers/query_routes.py
- Endpoints include /query/stream and /query/data with retrieval/rerank options

4. Configure character-avatar behavior:
- Files:
  - lightrag/api/routers/character_routes.py
  - lightrag/api/routers/multi_workspace_upload_routes.py
  - lightrag/api/avatar_prompts.py
- Tune extraction prompts, roleplay style, prompt sanitization, and avatar flow

## Run (AI Focus)
1. Install API stack:

```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -e .[api]
```

2. Prepare configuration:

```powershell
Copy-Item env.example .env
```

3. Start LightRAG API server:

```powershell
lightrag-server
```

4. Test key AI flows:
- Upload/index document in a workspace.
- Query with /query/data and /query/stream.
- Retrieve characters from /graphs/workspace/main-characters.
- Generate avatars and validate image serving via /avatars.

## Documentation Layout
- API guides: docs/api
- Server-specific deep documentation: lightrag/api/README.md

## Security Notes
- Never commit real API keys or connection secrets.
- Keep secrets in .env or external secret managers.
- Review output/log files before sharing externally.
