---
description: Recall context from past Cascade transcripts via the virentic-rag MCP server
---

# /memory — recall from past threads

**IMPORTANT: This workflow has exactly one step. Make a single MCP tool call. Do NOT run shell commands, read files, or improvise.**

## Protocol

1. Extract the query from the slash-command line (everything after `/memory`). If blank, ask the user.
2. **Immediately call the `search_memory` MCP tool** (server: `virentic-rag`) with:
   ```json
   { "query": "<user's text verbatim>", "k": 8 }
   ```
3. Present the results. For each hit, give:
   - **Topic** (bold) — the `title` field or first line of snippet
   - One sentence of substance from the snippet
   - Source path in backticks
   Keep the total response under 300 words unless the user asks for more.
4. If the tool returns "No results found", say so. Do not pad.

## Rules
- **Never** fall back to shell commands or Python scripts — if the MCP tool is unavailable, tell the user to restart Windsurf.
- **Never** call `create_memory` — this workflow is read-only retrieval.
- **Never** call `search_memory` more than once per `/memory` invocation.
