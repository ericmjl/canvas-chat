# Agents

Instructions for AI coding agents working on this project.

## Maintaining this document

**CRITICAL:** When making architectural changes to the codebase, **you MUST update this AGENTS.md file** to reflect those changes.

This includes:

- **Adding new modules** - Update the "Codebase map" tables with new files
- **Changing architecture patterns** - Update the "Architecture patterns" section
- **Adding new constants** - Update the "Key constants and their locations" table
- **Deprecating patterns** - Remove outdated information and add migration notes
- **Refactoring features** - Update file locations and purposes
- **New testing patterns** - Document in the "Testing" section
- **New development workflows** - Add to relevant sections

**Why this matters:** This document is the primary onboarding guide for AI agents. If it's outdated, agents will:

- Use deprecated APIs
- Create files in the wrong locations
- Follow obsolete patterns
- Break existing conventions

**When to update:** Before completing a PR that changes architecture, review this document and update it. Include AGENTS.md changes in your PR.

**User corrections:** If a user corrects your workflow or tool usage, add a short note here documenting the correction so future agents follow it.

- 2026-01-16: Use `pixi run python` instead of `python` for project commands.
- 2026-01-17: Always run tests after adding tests.
- 2026-01-17: Always run tests after making changes.
- 2026-01-20: NEVER deploy directly to Modal environments (`modal deploy`). Let CI handle Modal deployments via GitHub Actions. Direct deploys bypass testing and can break production.
- 2026-01-20: Fix tag removal bug - canvas uses callback properties (`canvas.onTagRemove = handler`), not event emitter. Changed app.js to set `this.canvas.onTagRemove` instead of `.on('tagRemove', ...)`. Prefer event emitter pattern for new code.
- 2026-01-24: Used `--no-verify` flag with git commit after adding pre-commit hooks (tsc + jsdoc). NEVER use this - always let pre-commit hooks run. If hooks fail, fix issues and commit normally.
- 2026-01-24: Removed TypeScript type checking from pre-commit hooks and pixi tasks. Project uses plain JavaScript with JSDoc annotations for documentation only, not strict type checking.
- 2026-01-25: Consolidated `/code` command handling into CodeFeature plugin. All code node operations (`handleCode`, `handleNodeRunCode`, `handleNodeGenerate`, `handleNodeGenerateSubmit`, `gatherCodeGenerationContext`) have been moved from app.js to plugins/code.js. App.js now delegates to CodeFeature via canvas events (`nodeRunCode`, `nodeGenerate`, etc.).
- 2026-03-15: Always use `encoding="utf-8"` when calling `read_text()`. On Windows, the default encoding is cp1252 which causes UnicodeDecodeError when reading UTF-8 files.
- 2026-03-28: LLM backend migration (LiteLLM → llamabot) design lives under `docs/designs/llamabot-backend-proxy/` (LLD + EARS), linked from HLD and `docs/llds/backend-llm-proxy.md`. PocketFlow is not part of that plan.
- 2026-03-28: Pin `llamabot>=0.18.0` in `pyproject.toml` (PyPI includes `AsyncSimpleBot`/`AsyncStructuredBot`). Backend still uses sync bots + `asyncio.to_thread` until migrated.
- 2026-06-02: Agentic mode (`/agent` slash command) — tool-using ReAct loop. **UPDATED 2026-07-16:** The loop now runs in the frontend (`agent.js`), not the backend. The backend is a stateless LLM proxy (`/api/agent/completion`). The old backend loop (`/api/agent`, `AGENT_TOOLS`) is kept only for realtime-agent.js WebSocket compat. Design docs: `docs/designs/agentic-mode/`.
- 2026-06-02: **FeaturePlugin property access** — Never use `this.context.*` in plugins. The base `FeaturePlugin` constructor copies everything to `this.*` directly (`this.canvas`, `this.modelPicker`, `this.buildLLMRequest`, etc.). The context is stored as `this._context` (private). Accessing `this.context` is `undefined` and causes runtime errors. Use `this._context` only for properties NOT copied by the base class (e.g. `pyodideRunner`).
- 2026-06-02: **HTML node for Plotly** — Plotly figures are rendered in `html` node type (sandboxed iframe with `srcdoc`), NOT in `note` nodes. Note nodes render markdown and cannot execute `<script>` tags. The HTML node's `renderContent()` uses `<iframe sandbox="allow-scripts allow-same-origin" srcdoc="...">` so Plotly.js runs. Created by `code.js` and `agent.js` when `fig.type === 'plotly'`.
- 2026-06-02: **Agent mimics human behavior** — The `/agent` mode MUST reuse existing feature implementations, not build parallel pipelines. When the agent runs code, it MUST produce the same CODE node as `/code`. The agent is an orchestrator that chains existing features, not a separate system. See AGENT-REQ-010 in `docs/designs/agentic-mode/agent-loop-EARS.md` and TOOL-REQ-002 in `docs/designs/agentic-mode/tool-system-EARS.md`. **UPDATED 2026-07-16:** Agent search now uses the carousel model (see below), NOT the old REFERENCE-node fan-out.
- 2026-06-02: **Agent parent routing** — `/agent` does NOT create a HUMAN node. The agent node itself links to relevant existing canvas nodes via a fast LLM routing call (`set_parents` SSE event). **UPDATED 2026-07-16:** The ref/link_from system has been REMOVED. Search results no longer get ref labels or separate nodes. `create_note` no longer accepts `link_from`. Synthesis notes auto-link to the search node as a child (GENERATES edge); the search node's carousel results feed reply context via `resolveContextWithSearchResults`. See AGENT-REQ-009 in `docs/designs/agentic-mode/agent-loop-EARS.md`.
- 2026-06-06: **SDK async context managers** — Both `openai` (`AsyncOpenAI.realtime.connect()`) and `google-genai` (`client.aio.live.connect()`) return async context managers (`_AsyncGeneratorContextManager` / `AsyncRealtimeConnectionManager`), NOT awaitables. Awaiting them directly causes `TypeError: _AsyncGeneratorContextManager cannot be awaited`. Use `manager = client.aio.live.connect(...)` then `session = await manager.__aenter__()` / `await manager.__aexit__(None, None, None)`. For OpenAI, `manager.enter()` is an alias for `__aenter__()`.
- 2026-06-06: **Gemini Live model names** — Only Live-specific model names work with `bidiGenerateContent`. Standard chat models (e.g., `gemini-2.5-flash-preview`) are rejected with error 1008. Use `gemini-3.1-flash-live-preview` (validated against yarnsmith reference). Do NOT use `gemini-2.5-flash-preview-native-audio` — that model doesn't exist for the Live API.
- 2026-06-06: **Gemini Live AUDIO modality** — Gemini Live models only support `response_modalities: ["AUDIO"]`, NOT `["TEXT"]`. Requesting TEXT causes error 1007. Tool calls still work in AUDIO mode — audio output and tool calls are not mutually exclusive (confirmed in yarnsmith `gemini-provider.ts:166-182`). Audio output is discarded; use `output_audio_transcription` config to get the text of what the model said.
- 2026-06-06: **Gemini Live `send_realtime_input` deprecation** — The `media=` parameter is deprecated (error 1007: "realtime_input.media_chunks is deprecated"). Use `audio=types.Blob(...)` instead. See yarnsmith `gemini-provider.ts:382` for reference.
- 2026-06-06: **Realtime provider routing** — Voice mode is decoupled from the text model picker. `_create_realtime_bridge()` in `app.py` selects provider by key presence: Gemini key → `gemini-3.1-flash-live-preview`, OpenAI key → `gpt-realtime-2`. Do not add model-name-based matching.
- 2026-07-14: **Vertical tree layout** — New `verticalTreeLayout()` in `crdt-graph.js` (top-down tree, Y=depth, X=horizontal spread). Default layout algorithm. Uses top-down-only positioning (roots stay anchored, children cascade below). Center-of-mass preservation prevents left-edge drift. `resolveHorizontalOverlaps` in `layout.js` handles per-layer X overlap resolution.
- 2026-07-14: **createLinkedNode** — The canonical way to create a node linked to parents. `graph.createLinkedNode(type, content, parentIds, options)` creates the node, positions it via `autoPosition`, and creates REPLY/MERGE edges all atomically. ALWAYS use this instead of manual `createNode + addNode + addEdge` — it's impossible to forget edges this way. Emits `'linkedNodeCreated'` event.
- 2026-07-14: **autoPosition is type-aware** — `autoPosition(parentIds, nodeType)` now accepts the node type and uses `getDefaultNodeSize(type)` for correct centering. HUMAN nodes are 420px wide, AI nodes are 640px — using wrong dimensions causes 110px centering errors and bent edges.
- 2026-07-14: **Auto-layout disabled** — `scheduleAutoLayout()` in `app.js` is an intentional no-op. Running full `verticalTreeLayout` on every node creation was counterproductive — the bottom-up centering pass dragged root nodes off-center. `autoPosition` in `createLinkedNode` handles incremental placement correctly. Full re-layout available via Apply Layout (🔀) button.
- 2026-07-14: **Reply-to-selected fix** — `handleSend()` captures `selectedIds` and passes them to `sendChatMessage(content, parentIds)` and `runAgent(message, parentIds)`. Both use `createLinkedNode` to create edges from selected nodes to the new human node. The `/agent` slash command handler also passes selection.
- 2026-07-14: **Focus-centric layout** — `focusCentricLayout(focusNodeId, dimensions, navHistory)` in `crdt-graph.js` dynamically reorganizes the graph on j/k navigation using a **spine-based algorithm**. The spine (focus → parents → grandparents, focus → children → grandchildren) is pinned vertically at focus.cx for straight edges. When multiple parents/children exist, the **most recently visited** (from nav history, capped at 50) goes on the spine; fallback for first visit: oldest `created_at`. Other parents/children become branches spread by subtree half-widths. BFS with sibling expansion assigns layers. Triggered from `handleNodeNavigate` when layout algorithm is 'vertical'. Design docs: `docs/explanation/auto-layout.md`.
- 2026-07-14: **Layout code consolidation** — `getNodeSize`, `DEFAULT_WIDTH`, `DEFAULT_HEIGHT`, `START_X`, `START_Y` are now imported from `layout.js` by all layout methods in `crdt-graph.js` (previously duplicated 4-5 times with drift). Each method still defines its own algorithm-specific `HORIZONTAL_GAP` and `VERTICAL_GAP` locally since these vary by algorithm (50/80/120 for horizontal, 40/60 for vertical). If adding a new layout method, import from `layout.js` — do NOT redeclare `getNodeSize` or dimension constants.
- 2026-07-16: **Search results drawer + carousel (redesigned /search)** — `/search` no longer creates a REFERENCE-node fan-out. Results live in a carousel drawer (output panel) on the SEARCH node, stored as a JSON string in `node.searchResults` (`[{title,url,snippet,selected,expanded}]`) + `node.searchCarouselIndex`. `SearchNode` protocol (`plugins/search-node.js`) renders the carousel + emits canvas events; `ResearchFeature` (`plugins/research.js`) owns the logic via `getCanvasEventHandlers()` (`searchPrevResult`/`searchNextResult`/`searchToggleSelect`/`searchViewContent`). "View content" fetches the page (`fetchUrlContent` from `web-grounding.js`) and creates an opt-in child REFERENCE node (`url` field set for dedup). Reply context: `CRDTGraph.resolveContextWithSearchResults(nodeIds)` (in `crdt-graph.js`) — for each SEARCH node in the ancestor context, injects selected results (snippet) OR the expanded child's full page text (dedup by url); `App.sendChatMessage` calls it instead of `resolveContext`. Per-result context is clipped to `SEARCH_RESULT_CONTEXT_MAX_CHARS` (6000). Reusable collapse API: `App.setNodeCollapsed(nodeId, bool)` exposed on `AppContext` as `collapseNode`/`expandNode` (wraps the existing generic collapse mechanism; `handleNodeCollapse` is now a thin toggle around it).
- 2026-07-16: **Agent loop moved to frontend** — The agent ReAct loop now runs in JavaScript (`agent.js`), not Python. The backend is a stateless LLM proxy (`/api/agent/completion`). Tools are auto-generated from `featureRegistry.getSlashCommandsWithMetadata()` + `BUILTIN_SLASH_COMMANDS` and dispatched to the SAME feature handlers as slash commands (via `featureRegistry.handleSlashCommand`). This eliminates the structural decoupling that caused display-model drift (the root cause of the search fan-out bug). A `respond` tool handles synthesis — the model calls `respond(content="...", context_nodes=["node-1"])` to finalize. The old backend ReAct loop (`/api/agent` SSE endpoint, `AGENT_TOOLS`, `_agent_execute_tool`, `AGENT_SYSTEM_PROMPT`) is kept only for realtime-agent.js WebSocket compat. Design docs: `docs/designs/agentic-mode/LLD.md` (rewritten). **Additional features in this PR:** thinking-token stripping (`<think>` + markdown fences), search enrichment (auto-fetch top 2 pages per search), canvas context for replies, rate-limit retry (3x backoff), agent log side drawer, edge-only-via-`createLinkedNode` (bidirectional edges impossible by construction), `MAX_AGENT_TOOL_CALLS=30`.
- 2026-10-31: **tag_node agent tool** — Voice (`/mic`) still uses the backend `AGENT_TOOLS` pass-through: `_agent_execute_tool` returns a `tag_update` payload, and `plugins/realtime-agent.js` applies it with `applyTagUpdate` in `agent-utils.js`. Text `/agent` does not listen for that SSE event; `buildAgentTools()` registers `tag_node` and `executeAgentTool` calls `applyTagUpdate` directly. Tags stay in the client CRDT graph. `canvas.renderGraph()` clears the selection, so tag refreshes use `renderNode` plus `App.renderTagSlots`.

- 2026-11-17: **Loopback origin normalization (#293 Part A)** — `127.0.0.1` / `0.0.0.0` / `[::1]` are separate browser origins with separate localStorage + IndexedDB. `runLoopbackNormalization()` (`loopback-migration.js`) is the FIRST statement of the `DOMContentLoaded` handler in `app.js`, before `new App()`. It redirects to `localhost` (scheme/port/path/query preserved; LAN/tailnet/public hosts never touched; once per tab via `sessionStorage` guard). If sessions exist under the old origin it shows `#loopback-migration-modal` first (Export sessions → one `.canvaschat` bundle via `storage.exportSessionsBundle()`; `storage.importSession()` accepts bundles). Pure helpers in `origin-normalization.js`; `storage.isLocalhost()` shares `LOOPBACK_HOSTNAMES`. `__main__.py` opens the browser at `http://localhost:<port>` via `browser_url_for()`. **Cypress `baseUrl` is now `http://localhost:7865`** so E2E tests never hit the redirect mid-test. Part B (sync backend) is NOT implemented — it is blocked on the HLD decision in #293. Docs: `docs/how-to/local-addresses.md`.
- 2026-11-17: **Cypress under Electron hosts** — `ELECTRON_RUN_AS_NODE=1` is exported by T3 / VS Code / Cursor to every child shell and makes Cypress's Electron binary run as plain Node (`bad option: --no-sandbox`, "Cypress failed to start"). It cannot be fixed in `cypress.config.js` (the binary is spawned before config loads) or in dotfiles (agent shells are `bash -c`). Fix: `scripts/run-cypress.mjs` deletes the variable and spawns the CLI; exposed as `pixi run cypress <args>` (`package.json` `cy:open`/`cy:run` delegate to it). Use it instead of `npx cypress`. Known pre-existing flake: `html_slides.cy.js` "shows placeholder when slides node has no content" types into `#chat-input` before the app finishes booting (fails on `main` too; not in the CI spec list).
- 2026-12-12: **Copilot models and structured output (llamabot >=0.19.23)** — `prepare_copilot_openai_request` in `app.py` sends Copilot requests under the bare model name (`copilot_bot_model_name`), routed as `responses/<id>` for Responses-only models, with `custom_llm_provider="openai"`; llamabot then omits `temperature` for Responses-only models, routes them through LiteLLM's Responses bridge, and gates every `StructuredBot` with its own `model_supports_structured_output`. Copilot requests carry the bare name, but LiteLLM catalogs these models as `github_copilot/<id>`, so at import `register_copilot_structured_output_models()` copies each schema-capable Copilot chat row under its bare name with `litellm.register_model` (only names LiteLLM does not know; rows labeled `openai`). **Pre-checks must call `app.model_supports_structured_output(model)`**, which runs llamabot's check on the name the bot receives, so the endpoint and the bot always agree and an unsupported model gets a 400 (#321). Do not call `litellm.supports_response_schema` directly, and do not patch LiteLLM or llamabot from this app; the old workarounds are gone. Keep the `llamabot` pin in `modal_app.py` in sync with `pyproject.toml`.
- 2026-12-12: **Python floor raised to 3.13–3.14** — `llamabot>=0.19.20` requires Python `>=3.13,<3.15`, and canvas-chat needs `llamabot>=0.19.23` for Copilot Responses-only models. Keep these in sync: `requires-python` in `pyproject.toml`, `python` in `[tool.pixi.dependencies]`, the `python-version` matrix in `.github/workflows/tests.yaml` (`3.13`, `3.14`), the release-notes job in `auto-release.yaml`, and `modal_app.py`'s `Image.debian_slim(python_version=...)`. CI skips the Modal deploy for fork PRs, so a wrong Python in the Modal image only fails after a merge reaches `main`.
- 2026-12-10: **ESLint 10 + flat config** — Linting uses `eslint.config.js` (ESLint 10 dropped `.eslintrc*`). `eslint-plugin-jsdoc` must be `>=62.7.0` for the ESLint 10 peer range. The pre-commit eslint hook is a local `npx --no-install eslint` so it uses the same install as `npm run lint`; do not go back to `mirrors-eslint` additional_dependencies (flat-config ESM imports resolve from the project, not the hook env). Any workflow that runs `pre-commit` (Code style, Auto-release) must `npm ci` first, or the eslint hook fails because `npx --no-install` finds no `node_modules`. Do not use `--legacy-peer-deps` / `--force` to paper over peer conflicts.

**Python commands:** Use `pixi run python` when running project Python commands so the pixi environment and dependencies are active.

## Codebase map

Quick reference for which files to edit for common tasks.

### Design documents (LLM backend migration)

| Location | Purpose |
| -------- | ------- |
| [`docs/designs/llamabot-backend-proxy/LLD.md`](docs/designs/llamabot-backend-proxy/LLD.md) | Low-level design: llamabot SimpleBot/StructuredBot adapter; LiteLLM retained for images, token count, Copilot model list |
| [`docs/designs/llamabot-backend-proxy/llm-proxy-EARS.md`](docs/designs/llamabot-backend-proxy/llm-proxy-EARS.md) | EARS requirements for API parity and bot usage |
| [`docs/llds/backend-llm-proxy.md`](docs/llds/backend-llm-proxy.md) | Narrative LLM proxy + links to the LLD |

### Directory structure

```text
canvas-chat/
├── src/canvas_chat/          # Main Python package
│   ├── app.py                # FastAPI backend routes
│   ├── llm_messages.py       # OpenAI-style dicts → llamabot message tuples
│   ├── config.py             # Configuration management
│   ├── __main__.py           # CLI entry point
│   └── static/               # Frontend assets
│       ├── index.html        # Main HTML
│       ├── css/              # Stylesheets (9 files)
│       └── js/               # JavaScript modules
│           ├── app.js        # Main application orchestrator
│           ├── canvas.js    # SVG canvas rendering
│           ├── crdt-graph.js # Graph data model
│           ├── chat.js      # LLM API integration
│           ├── feature-*.js # Feature plugins
│           └── example-plugins/ # Example plugins (test, smart-fix, poll node)
├── tests/                    # Test files
├── scripts/
│   └── run-cypress.mjs      # Cypress CLI wrapper (drops ELECTRON_RUN_AS_NODE; use `pixi run cypress`)
├── docs/                     # Documentation (Diataxis)
├── modal_app.py              # Modal deployment config
└── pyproject.toml            # Project config (pixi)
```

### File organization principles

- **Frontend**: Vanilla JavaScript (ES modules), no frameworks
- **Backend**: Python with FastAPI
- **Styling**: Modular CSS files imported by `style.css`
- **Plugins**: Three-level architecture (node types → features → extensions)
- **Tests**: Mirror source structure in `tests/` directory

### Frontend (Vanilla JS)

#### Core modules

| File                                       | Purpose                                                                   | Edit for...                                                                                              |
| ------------------------------------------ | ------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------- |
| `src/canvas_chat/static/js/app.js`         | Main application, orchestrates everything                                 | Slash commands, keyboard shortcuts, App class methods, graph breadcrumb (`getNavigableParents` / `getNavigableChildren`, `#relationship-panel` / `#relationship-breadcrumb`) |
| `src/canvas_chat/static/js/canvas.js`      | SVG canvas, pan/zoom, node/edge rendering with defensive edge deferral    | Node appearance, drag behavior, viewport logic, node event handlers, edge rendering, deferred edge queue |
| `src/canvas_chat/static/js/graph-types.js` | Node/edge types, factory functions                                        | Node types, edge types, createNode/createEdge utilities                                                  |
| `src/canvas_chat/static/js/crdt-graph.js`  | CRDT-backed graph (Yjs), graph traversal                                  | Graph data model, `createLinkedNode`, `autoPosition`, `verticalTreeLayout`, `resolveContext` / `resolveContextWithSearchResults`, graph traversal                      |
| `src/canvas_chat/static/js/layout.js`      | Pure layout functions for overlap detection                               | Overlap detection, overlap resolution, `resolveHorizontalOverlaps`, node positioning algorithms                                       |
| `src/canvas_chat/static/js/chat.js`        | LLM API calls, streaming                                                  | API integration, message formatting, token estimation                                                    |
| `src/canvas_chat/static/js/storage.js`     | localStorage persistence                                                  | Session storage, API key storage, settings                                                               |
| `src/canvas_chat/static/js/search.js`      | Node search functionality                                                 | Search UI, filtering logic                                                                               |
| `src/canvas_chat/static/js/sse.js`         | Server-sent events utilities                                              | Streaming connection handling                                                                            |
| `src/canvas_chat/static/js/utils.js`       | Pure utility functions                                                    | Image resizing, error formatting, text processing, wheel zoom + semantic-zoom band helpers              |
| `src/canvas_chat/static/js/model-utils.js` | Model utility functions                                                   | Model-related utilities                                                                                  |
| `src/canvas_chat/static/js/origin-normalization.js` | Loopback origin normalization (pure functions)                          | `LOOPBACK_HOSTNAMES`, `normalizeLoopbackUrl`, `planLoopbackRedirect` (once-per-tab guard)               |
| `src/canvas_chat/static/js/loopback-migration.js` | Boot-time loopback redirect flow + migration modal                      | `runLoopbackNormalization` (first statement of `DOMContentLoaded` in `app.js`), `countLocalData`, modal wiring |
| `src/canvas_chat/static/js/keybindings.js` | Default shortcuts, merge, lookup; user overrides via Settings → Shortcuts | Adding/remapping keyboard shortcut actions                                                               |

#### Plugin architecture modules

| File                                                      | Purpose                                 | Edit for...                                                                                     |
| --------------------------------------------------------- | --------------------------------------- | ----------------------------------------------------------------------------------------------- |
| `src/canvas_chat/static/js/feature-plugin.js`             | FeaturePlugin base class, AppContext    | Plugin base class, dependency injection                                                         |
| `src/canvas_chat/static/js/feature-registry.js`           | Plugin registration and lifecycle       | Registering plugins, slash command routing                                                      |
| `src/canvas_chat/static/js/plugin-events.js`              | Event system for plugin communication   | Event types, cancellable events                                                                 |
| `src/canvas_chat/static/js/node-registry.js`              | Custom node type registration           | Registering custom node types                                                                   |
| `src/canvas_chat/static/js/node-protocols.js`             | Node protocol classes, wrapNode utility | Node rendering, actions, protocol implementations                                               |
| `src/canvas_chat/static/js/plugin-test-harness.js`        | Testing utilities for plugins           | Writing plugin tests                                                                            |
| `src/canvas_chat/static/js/file-upload-handler-plugin.js` | FileUploadHandlerPlugin base class      | File upload handler plugin base class                                                           |
| `src/canvas_chat/static/js/file-upload-registry.js`       | File upload handler registration        | Registering file upload handlers (CSV, Excel, Prism produce table nodes with csvData for /code) |

#### Feature plugins (built-in)

| File                                                   | Purpose                            | Edit for...                                                                         |
| ------------------------------------------------------ | ---------------------------------- | ----------------------------------------------------------------------------------- |
| `src/canvas_chat/static/js/flashcards.js`              | FlashcardFeature class             | Flashcard generation, spaced repetition UI                                          |
| `src/canvas_chat/static/js/committee.js`               | CommitteeFeature class             | Multi-LLM consultation, synthesis                                                   |
| `src/canvas_chat/static/js/matrix.js`                  | MatrixFeature class                | Comparison matrix creation, cell filling                                            |
| `src/canvas_chat/static/js/factcheck.js`               | FactcheckFeature class             | Claim verification, web search integration                                          |
| `src/canvas_chat/static/js/plugins/research.js`        | ResearchFeature class              | `/research`, `/search`; DDG/Exa SSE; activity log in ResearchNode output panel; `/search` stores results in `node.searchResults` (carousel drawer) + carousel canvas-event handlers (`searchPrev/Next/ToggleSelect/ViewContent`) |
| `src/canvas_chat/static/js/plugins/agent.js`           | AgentFeature class                 | `/agent` agentic mode; **frontend ReAct loop** — auto-generates tools from feature registry + BUILTIN_SLASH_COMMANDS, dispatches to slash command handlers via `featureRegistry.handleSlashCommand`, `respond` tool for synthesis, `code` tool with auto-execution, `tag_node` tool (`applyTagUpdate`), search enrichment (auto-fetch top 2 pages), thinking-token stripping, canvas context for replies |
| `src/canvas_chat/static/js/plugins/research-node.js`   | ResearchNode protocol              | Research node header/actions; bottom drawer shows streaming research activity lines  |
| `src/canvas_chat/static/js/code-feature.js`            | CodeFeature class                  | Self-healing code execution                                                         |
| `src/canvas_chat/static/js/plugins/git-repo.js`        | GitRepoFeature class               | Git repository fetching with file selection (`/git` command)                        |
| `src/canvas_chat/static/js/plugins/youtube.js`         | YouTubeFeature class               | YouTube video fetching with transcript (`/youtube` command)                         |
| `src/canvas_chat/static/js/plugins/url-fetch.js`       | UrlFetchFeature class              | Generic URL fetching (`/fetch`), PDF viewer hydration + pagination (Prev/Next, ←/→) |
| `src/canvas_chat/static/js/plugins/powerpoint-node.js` | PowerPointFeature + PowerPointNode | PPTX upload, slide navigation drawer, per-slide captioning, slide extraction        |
| `src/canvas_chat/static/js/plugins/html-slides.js`     | HtmlSlidesFeature + HtmlSlidesNode | HTML slides output node (`/slides`), single-file presentation embed, Prev/Next nav  |
| `src/canvas_chat/static/js/plugins/excel-node.js`      | ExcelNode + Excel upload handler   | Excel (.xlsx, .xls) upload, one node per sheet, csvData for /code                   |
| `src/canvas_chat/static/js/plugins/prism-node.js`      | PrismNode + Prism upload handler   | Prism (.pzfx) upload, one node per table, csvData for /code                         |
| `src/canvas_chat/static/js/plugins/html-node.js`       | HtmlNode protocol                  | Renders HTML content (Plotly, widgets) via sandboxed iframe with `srcdoc`           |
| `src/canvas_chat/static/js/plugins/realtime-agent.js`  | RealtimeAgentPlugin class          | `/mic` voice session; WebSocket bidirectional; mic button, status bar, tool events; applies `tag_update` via `applyTagUpdate` |
| `src/canvas_chat/static/js/agent-utils.js`             | Shared agent utilities             | `createNodeFromInstruction`, `gatherViewportContext`, `formatViewportForPrompt`, `applyTagUpdate` (shared by agent.js + realtime) |

#### Example plugins

| File                                                               | Purpose                                | Edit for...                 |
| ------------------------------------------------------------------ | -------------------------------------- | --------------------------- |
| `src/canvas_chat/static/js/example-plugins/smart-fix-plugin.js`    | SmartFixPlugin - Enhanced self-healing | Example of extension hooks  |
| `src/canvas_chat/static/js/example-plugins/example-test-plugin.js` | Simple test plugin                     | Plugin development examples |
| `src/canvas_chat/static/js/example-plugins/example-poll-node.js`   | Example poll node custom node type     | Custom node type examples   |

#### Support modules

| File                                               | Purpose                               | Edit for...                                                   |
| -------------------------------------------------- | ------------------------------------- | ------------------------------------------------------------- |
| `src/canvas_chat/static/js/streaming-manager.js`   | Concurrent streaming state management | Managing multiple LLM streams                                 |
| `src/canvas_chat/static/js/modal-manager.js`       | Modal lifecycle management            | Modal creation, event handling                                |
| `src/canvas_chat/static/js/file-upload-handler.js` | File upload dispatcher                | Routes uploads to registered handlers                         |
| `src/canvas_chat/static/js/undo-manager.js`        | Undo/redo functionality               | Action history, undo operations                               |
| `src/canvas_chat/static/js/web-grounding.js`       | Web search grounding for LLM context  | deriveSearchQuery, runWebSearch, appendWebContextToMessages   |
| `src/canvas_chat/static/js/slash-command-menu.js`  | Slash command autocomplete UI         | Command menu behavior                                         |
| `src/canvas_chat/static/js/pyodide-runner.js`      | Python code execution (Pyodide)       | Code execution, environment setup                             |
| `src/canvas_chat/static/js/highlight-utils.js`     | Text highlighting utilities           | Text selection, excerpt extraction                            |
| `src/canvas_chat/static/js/scroll-utils.js`        | Scroll container detection            | Scroll event handling, DOM traversal                          |
| `src/canvas_chat/static/js/plugins/pdf-viewer.js`  | PDF.js viewer + text extraction       | PDF worker config, load/render/extract, IndexedDB for uploads |
| `src/canvas_chat/static/js/event-emitter.js`       | Event emitter pattern                 | Event-driven architecture                                     |
| `src/canvas_chat/static/js/realtime-audio-worklet.js` | Audio worklet for voice capture    | PCM16 capture, 48→24kHz downsampling, ~100ms chunks           |

### Frontend (HTML/CSS)

| File                                        | Purpose                       | Edit for...                                                                                                                                                                                            |
| ------------------------------------------- | ----------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `src/canvas_chat/static/index.html`         | Main HTML, modals, templates  | New modals, toolbar buttons, HTML structure; `#relationship-panel` / `#relationship-breadcrumb` (graph context). Settings modal: sidebar categories (LLM, Search, Custom models, Proxy, Features, Plugins) + single visible panel; all panels in DOM for `saveSettings()`. |
| `src/canvas_chat/static/css/style.css`      | Main stylesheet (imports all) | Main CSS entry point, CSS variables                                                                                                                                                                    |
| `src/canvas_chat/static/css/base.css`       | Base styles, resets           | Global resets, base typography                                                                                                                                                                         |
| `src/canvas_chat/static/css/canvas.css`     | Canvas-specific styles        | SVG canvas, pan/zoom, viewport                                                                                                                                                                         |
| `src/canvas_chat/static/css/components.css` | Reusable components           | Buttons, inputs, tooltips, shared components                                                                                                                                                           |
| `src/canvas_chat/static/css/input.css`      | Input area styles             | Chat input, textarea, input controls                                                                                                                                                                   |
| `src/canvas_chat/static/css/matrix.css`     | Matrix node styles            | Matrix table, cell styling                                                                                                                                                                             |
| `src/canvas_chat/static/css/modals.css`     | Modal styles                  | Modal dialogs, overlays, forms                                                                                                                                                                         |
| `src/canvas_chat/static/css/nodes.css`      | Node-specific styles          | Node containers, content, headers                                                                                                                                                                      |
| `src/canvas_chat/static/css/toolbar.css`    | Toolbar styles                | Top toolbar, buttons, controls                                                                                                                                                                         |

### Backend (Python/FastAPI)

| File                                            | Purpose                            | Edit for...                                                                     |
| ----------------------------------------------- | ---------------------------------- | ------------------------------------------------------------------------------- |
| `src/canvas_chat/app.py`                        | FastAPI routes, LLM proxy          | API endpoints; `/api/agent/completion` stateless streaming LLM proxy (frontend agent loop); `/api/agent` legacy SSE ReAct loop (kept for realtime-agent.js compat); `run_structured_summarize` / `run_structured_string_list` + Pydantic outputs; `AsyncSimpleBot` + `_stream_text_deltas_async_simple_bot` for streams; `/ws/agent` WebSocket endpoint for realtime voice; LiteLLM for `drop_params`, token count, the Copilot model list, `aimage_generation`, and `register_model` for bare Copilot names; `model_supports_structured_output` is the only structured-output pre-check |
| `src/canvas_chat/llm_messages.py`               | Message shape helpers              | Map OpenAI-style dicts / Pydantic messages to `(system_prompt, list[BaseMessage])` for llamabot |
| `src/canvas_chat/config.py`                     | Configuration management           | Model definitions, plugins, admin mode                                          |
| `src/canvas_chat/__main__.py`                   | CLI entry point                    | Command-line interface, dev server; `browser_url_for()` maps loopback binds to `http://localhost:<port>` (#293 Part A) |
| `src/canvas_chat/__init__.py`                   | Package initialization             | Package metadata, version                                                       |
| `src/canvas_chat/file_upload_registry.py`       | File upload handler registration   | Registering Python file upload handlers                                         |
| `src/canvas_chat/file_upload_handler_plugin.py` | FileUploadHandlerPlugin base class | File upload handler plugin base class                                           |
| `src/canvas_chat/plugins/pptx_handler.py`       | PPTX file upload handler           | PowerPoint slide rendering (LibreOffice) + text extraction (python-pptx)        |
| `src/canvas_chat/plugins/ddg_endpoints.py`      | DuckDuckGo search + research API   | DDG search/research endpoints (fallback when no Exa key); edit for DDG behavior |
| `src/canvas_chat/plugins/pptx_endpoints.py`     | PPTX API endpoints                 | PPTX caption/title and narrative preset endpoints                               |
| `src/canvas_chat/plugins/`                      | Python plugin modules              | Backend plugins (matrix_handler, code_handler, etc.)                            |
| `src/canvas_chat/realtime_providers/__init__.py` | Provider bridge ABC + ProviderEvent | RealtimeProviderBridge base class, ProviderEvent dataclass                     |
| `src/canvas_chat/realtime_providers/openai.py`   | OpenAI Realtime 2 bridge           | OpenAI WebSocket connection, event mapping, tool format conversion             |
| `src/canvas_chat/realtime_providers/gemini.py`   | Gemini Live API 3.1 bridge         | Gemini WebSocket connection, event mapping, tool format conversion             |
| `modal_app.py`                                  | Modal deployment config            | `pip_install` list MUST include runtime deps imported by `canvas_chat.app` (e.g. `llamabot`, matching `pyproject.toml`) |

### Key constants and their locations

| Constant                                   | Location                                                   | Purpose                                                                         |
| ------------------------------------------ | ---------------------------------------------------------- | ------------------------------------------------------------------------------- |
| `NodeType`                                 | `graph-types.js`                                           | All node type definitions (includes CSV, EXCEL, PRISM, html_slides for /slides, html for Plotly/widgets) |
| `EdgeType`                                 | `graph-types.js:82-94`                                     | All edge type definitions                                                       |
| `DEFAULT_NODE_SIZES`                       | `graph-types.js:40-68`                                     | Default dimensions by node type                                                 |
| `PRIORITY`                                 | `feature-registry.js:8-12`                                 | Plugin priority levels (BUILTIN > OFFICIAL > COMMUNITY)                         |
| `PluginConfig`                             | `config.py:78-197`                                         | Plugin configuration dataclass (JS/PY/paired plugins)                           |
| `CANVAS_CHAT_ENABLE_GITHUB_COPILOT`        | `config.py:is_github_copilot_enabled()`                    | Enable/disable GitHub Copilot (default: true)                                   |
| `DEFAULT_KEYBINDINGS` / keybinding storage | `keybindings.js`, `storage.js` (`canvas-chat-keybindings`) | Default shortcuts; user overrides in Settings → Shortcuts                       |
| Zoom wheel sensitivity                     | `storage.js` (`canvas-chat-zoom-wheel-sensitivity`), `utils.js` (`DEFAULT_ZOOM_WHEEL_SENSITIVITY` = 50) | Settings → Canvas; slider 50 = former “max” step, 100 = stronger; live `input` updates canvas |
| `DEFAULT_SYSTEM_PROMPT` / system prompt storage | `utils.js`, `llm_messages.py`, `storage.js` (`canvas-chat-system-prompt`) | Settings → Features; main chat + `/agent` prefix. Blank falls back to `"You are a helpful assistant."` |
| CSS variables                              | `style.css:10-75`                                          | Colors, sizing, theming                                                         |
| `DDG_PAGE_BODY_MAX_INPUT_TOKENS`           | `ddg_endpoints.py`                                         | Input token budget for fetched page markdown before per-page LLM summarize (clipped via `clip_page_markdown_to_input_token_budget`) |
| `SEARCH_RESULT_CONTEXT_MAX_CHARS`          | `crdt-graph.js`                                            | Per-result char cap when injecting a search result into reply context via `resolveContextWithSearchResults` (default 6000) |
| `SEARCH_PAGE_BODY_MAX_CHARS`               | `plugins/research.js`                                      | Max chars of a fetched page stored on a "View content" child REFERENCE node (default 8000) |
| `LOOPBACK_HOSTNAMES` / `CANONICAL_LOOPBACK_HOST` | `origin-normalization.js` (JS), `__main__.py` (Python mirror)      | Loopback literals collapsed to `localhost` at boot (#293 Part A); LAN/tailnet/public hosts never redirected |
| `LOOPBACK_REDIRECT_GUARD_KEY`              | `origin-normalization.js`                                  | `sessionStorage` key (`canvas-chat-loopback-redirected`) enforcing one redirect per tab |

### Zoom levels (semantic zoom)

Nominal bands (CSS class selection uses **hysteresis** — see `resolveSemanticZoomBand` in `utils.js` and CANV-REQ-004): full ↔ summary at **0.58 / 0.62**; summary ↔ mini at **0.33 / 0.37**. Drag behavior still uses numeric scale (`> 0.6` vs `<= 0.6`) in `canvas.js`.

| Nominal scale | Class (typical) | Behavior                          |
| ------------- | --------------- | --------------------------------- |
| > 0.6         | `zoom-full`     | Full node content visible         |
| 0.35 - 0.6    | `zoom-summary`  | Summary text shown, drag anywhere |
| <= 0.35       | `zoom-mini`     | Minimal view, drag anywhere       |

## Documentation

All documentation must follow the [Diataxis framework](https://diataxis.fr/):

- **docs/explanation/**: Design decisions, architecture rationale, "why" documents
- **docs/how-to/**: Task-oriented guides for accomplishing specific goals
- **docs/reference/**: Technical descriptions of APIs, configuration options, data structures

Do not mix documentation types. Each document should serve one purpose.

### Documentation Map

Quick reference guide for finding the right documentation based on what you need to do:

#### Plugin Development

| Task/Question                                             | Documentation                                                              | Description                                                                                   |
| --------------------------------------------------------- | -------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------- |
| **I want to build a plugin**                              | [build-plugins.md](docs/how-to/build-plugins.md)                           | Comprehensive guide with prompt templates for all plugin types (JS-only, Python-only, paired) |
| **I want to create a feature plugin with slash commands** | [create-feature-plugins.md](docs/how-to/create-feature-plugins.md)         | Step-by-step guide for Level 2 plugins (feature plugins)                                      |
| **I want to create a custom node type**                   | [create-custom-node-plugins.md](docs/how-to/create-custom-node-plugins.md) | Guide for Level 1 plugins (custom node types)                                                 |
| **What is the plugin architecture?**                      | [plugin-architecture.md](docs/explanation/plugin-architecture.md)          | Design decisions and rationale for the three-level plugin system                              |
| **What APIs are available to plugins?**                   | [feature-plugin-api.md](docs/reference/feature-plugin-api.md)              | Complete API reference for FeaturePlugin base class                                           |
| **What is AppContext and what APIs does it provide?**     | [app-context-api.md](docs/reference/app-context-api.md)                    | Dependency injection and available Canvas-Chat APIs                                           |
| **How do I register and manage plugins?**                 | [feature-registry-api.md](docs/reference/feature-registry-api.md)          | Plugin registration, lifecycle, and management                                                |
| **How do I hook into existing features?**                 | [extension-hooks.md](docs/reference/extension-hooks.md)                    | Level 3 plugins - hooking into existing features                                              |
| **How do node protocols work?**                           | [node-protocols.md](docs/explanation/node-protocols.md)                    | Design decisions for node protocol system                                                     |

#### User Features

| Task/Question                                    | Documentation                                                    | Description                                       |
| ------------------------------------------------ | ---------------------------------------------------------------- | ------------------------------------------------- |
| **How does deep research work?**                 | [deep-research.md](docs/how-to/deep-research.md)                 | Using the /research command for deep research     |
| **How does web search work?**                    | [web-search.md](docs/how-to/web-search.md)                       | Using the /search command for web searches        |
| **Why does 127.0.0.1 redirect to localhost? How do I move sessions?** | [local-addresses.md](docs/how-to/local-addresses.md) | Loopback origin normalization, migration modal, what the export carries |
| **How does the committee feature work?**         | [llm-committee.md](docs/how-to/llm-committee.md)                 | Multi-LLM consultation and synthesis              |
| **How does fact-checking work?**                 | [factcheck.md](docs/how-to/factcheck.md)                         | Claim verification with web search                |
| **How do I use the matrix evaluation?**          | [use-matrix-evaluation.md](docs/how-to/use-matrix-evaluation.md) | Creating and using comparison matrices            |
| **How do I create HTML slides?**                 | [html-slides.md](docs/how-to/html-slides.md)                     | /slides command, paste or generate, embed in node |
| **How do I import PDFs?**                        | [import-pdfs.md](docs/how-to/import-pdfs.md)                     | Uploading and working with PDF documents          |
| **How do I use images?**                         | [use-images.md](docs/how-to/use-images.md)                       | Adding and working with images                    |
| **How do I navigate nodes?**                     | [navigate-nodes.md](docs/how-to/navigate-nodes.md)               | Keyboard shortcuts, header ↑/↓, graph breadcrumb (parent › current › child) |
| **How do I highlight and branch conversations?** | [highlight-and-branch.md](docs/how-to/highlight-and-branch.md)   | Creating conversation branches                    |
| **How do I add OpenRouter models?**              | [openrouter-models.md](docs/how-to/openrouter-models.md)         | Using OpenRouter with one API key for many models |
| **What keyboard shortcuts are available?**       | [keyboard-shortcuts.md](docs/reference/keyboard-shortcuts.md)    | Complete list of keyboard shortcuts               |
| **How do canvas zoom and semantic zoom work?**   | [canvas-zoom.md](docs/reference/canvas-zoom.md)                 | Ctrl+scroll, sensitivity slider, semantic zoom bands |

#### Architecture & Design

| Task/Question                                             | Documentation                                                           | Description                                                 |
| --------------------------------------------------------- | ----------------------------------------------------------------------- | ----------------------------------------------------------- |
| **Breadcrumb graph context (EARS / traceability)**        | [breadcrumb-nav-specs.md](docs/specs/breadcrumb-nav-specs.md)           | Requirements for parent › current › child bar and hover preview |
| **Why is the plugin system designed this way?**           | [plugin-architecture.md](docs/explanation/plugin-architecture.md)       | Design rationale for three-level plugin architecture        |
| **How does streaming work?**                              | [streaming-architecture.md](docs/explanation/streaming-architecture.md) | Server-sent events and streaming design                     |
| **LLM backend (llamabot vs LiteLLM) — LLD + EARS**         | [LLD](docs/designs/llamabot-backend-proxy/LLD.md), [EARS](docs/designs/llamabot-backend-proxy/llm-proxy-EARS.md) | Design-driven migration: SimpleBot/StructuredBot adapter; LiteLLM for images/tokens/Copilot utilities |
| **Agentic mode — LLD + EARS**                              | [LLD](docs/designs/agentic-mode/LLD.md), [Agent Loop](docs/designs/agentic-mode/agent-loop-EARS.md), [Tools](docs/designs/agentic-mode/tool-system-EARS.md), [Plotly](docs/designs/agentic-mode/plotly-integration-EARS.md) | Tool-using ReAct loop, viewport context, Plotly default |
| **Realtime voice agent — LLD + EARS**                      | [LLD](docs/designs/realtime-voice-agent/LLD.md), [Session](docs/designs/realtime-voice-agent/session-management-EARS.md), [Audio](docs/designs/realtime-voice-agent/audio-capture-EARS.md), [Provider](docs/designs/realtime-voice-agent/provider-abstraction-EARS.md) | WebSocket voice sessions, provider bridges, mic button UI |
| **How does auto-layout work?**                            | [auto-layout.md](docs/explanation/auto-layout.md)                       | Node positioning and overlap resolution                     |
| **How does the committee feature work internally?**       | [committee-architecture.md](docs/explanation/committee-architecture.md) | Multi-LLM consultation design                               |
| **How does matrix evaluation work?**                      | [matrix-evaluation.md](docs/explanation/matrix-evaluation.md)           | Matrix cell filling and evaluation design                   |
| **How does matrix resizing work?**                        | [matrix-resize-behavior.md](docs/explanation/matrix-resize-behavior.md) | Matrix node resize behavior                                 |
| **How does URL fetching work?**                           | [url-fetching.md](docs/explanation/url-fetching.md)                     | URL content extraction design                               |
| **How does WebRTC signaling work?**                       | [webrtc-signaling.md](docs/explanation/webrtc-signaling.md)             | WebRTC peer connection signaling                            |
| **What is admin mode and how is it secured?**             | [admin-mode-security.md](docs/explanation/admin-mode-security.md)       | Admin mode security design                                  |
| **Why is viewport focus explicit (no pan on nodeAdded)?** | [viewport-focus.md](docs/explanation/viewport-focus.md)                 | Rationale for explicit focus; do not revert to reactive pan |

#### Configuration & Deployment

| Task/Question                   | Documentation                                 | Description                      |
| ------------------------------- | --------------------------------------------- | -------------------------------- |
| **How do I set up admin mode?** | [admin-mode.md](docs/how-to/admin-mode.md)    | Configuring server-side API keys |
| **What is the search API?**     | [search-api.md](docs/reference/search-api.md) | Search API reference             |

#### Code Reference

| Task/Question                                    | Where to Look                                                       | Description                          |
| ------------------------------------------------ | ------------------------------------------------------------------- | ------------------------------------ |
| **What methods are available on FeaturePlugin?** | [feature-plugin-api.md](docs/reference/feature-plugin-api.md)       | Complete FeaturePlugin API reference |
| **What APIs can I access via AppContext?**       | [app-context-api.md](docs/reference/app-context-api.md)             | Graph, Canvas, Chat, Storage APIs    |
| **How do I register a plugin?**                  | [feature-registry-api.md](docs/reference/feature-registry-api.md)   | FeatureRegistry registration methods |
| **What events can I subscribe to?**              | [extension-hooks.md](docs/reference/extension-hooks.md)             | Available events and hooks           |
| **What keyboard shortcuts exist?**               | [keyboard-shortcuts.md](docs/reference/keyboard-shortcuts.md)       | Complete keyboard shortcut reference |
| **How does auto-zoom work?**                     | [auto-zoom.md](docs/reference/auto-zoom.md)                         | Auto-zoom for plugin node creation   |
| **How do canvas event handlers work?**           | [canvas-event-handlers.md](docs/reference/canvas-event-handlers.md) | Event handler registration           |
| **What is the JSDoc linting setup?**             | [jsdoc-linting.md](docs/reference/jsdoc-linting.md)                 | JSDoc validation rules               |

## Code style

- Backend: Python with FastAPI, use type hints
- Frontend: Vanilla JavaScript (no frameworks), CSS, HTML
- Prefer simple, greedy algorithms over complex optimal solutions
- Local-first: no server-side user data storage

### JSDoc Documentation

JSDoc linting runs automatically via pre-commit hooks on commit. JSDoc errors will block commits. ESLint 10 reads `eslint.config.js` (flat config); `npm run lint` and the pre-commit eslint hook both load that file.

**Note:** The project uses plain JavaScript (`.js` files) with JSDoc type annotations for documentation purposes only. TypeScript type checking is not enforced - JSDoc annotations are used to improve code documentation and IDE support, but the code remains JavaScript.

```bash
# Using pixi
pixi run jsdoc

# Direct tool (run by pre-commit hooks)
npx -y jsdoc -c .jsdoc.json
```

### Type Annotation Pattern

When adding types to JavaScript files, use JSDoc annotations that TypeScript understands:

```javascript
/**
 * @typedef {Object} NodePosition
 * @property {number} x - X coordinate
 * @property {number} y - Y coordinate
 */

/**
 * @typedef {Object} Node
 * @property {string} id - Unique node identifier
 * @property {NodePosition} position - Node position
 * @property {number} [width] - Optional width override
 * @property {number} [height] - Optional height override
 */

/**
 * @param {Node & {position: NodePosition, width?: number, height?: number}} nodeA
 * @returns {{ overlapX: number, overlapY: number }}
 */
function getOverlap(nodeA, nodeB, padding = 40) {
    // ...
}
```

### Adding JSDoc Annotations

When adding JSDoc annotations to JavaScript files, focus on improving documentation and IDE support rather than strict type checking. Add annotations for:

- Function parameters and return types
- Complex data structures (using `@typedef`)
- Class properties and methods
- Important type relationships

JSDoc annotations are optional but encouraged for better code documentation. The project does not enforce TypeScript-style strict type checking.

## Post-task review

After completing a task, take a moment to review the code you've written and look for refactoring opportunities:

- Duplicated logic that could be extracted into shared functions
- Overly complex conditionals that could be simplified
- Inconsistent patterns that should be unified
- Dead code or unused variables

It's fine if there's nothing to refactor, but if improvements exist, address them before committing.

## Arrow of intent audit (design-driven)

Non-negotiable chain: **intent → specs/tests → code** (see design-driven development: align behavior with stated goals before and after implementation).

**Before merge on substantive UI or behavior work:** run an **intent audit** so shortcuts and copy do not drift from the goal. The **main agent** may do this directly or delegate to a **checking pass** (e.g. a subagent) whose **only** job is:

1. Re-read the relevant user intent and any specs/EARS/tests that define the feature.
2. List **departures** from arrow of intent (code without tests, tests without spec, UX that contradicts the goal).
3. Return that list so the main agent can fix gaps before merge.

This is not a substitute for automated tests; it catches mismatches between what we meant to build and what shipped.

## When implementing a new feature

When you implement a new feature, before considering the work complete, think through and deliver **at most one** highest-priority item in each of these categories. Each item can be either **add** or **modify**. This compounds test coverage and documentation over time.

1. **Highest-priority end-to-end test** — Identify the single most valuable E2E test (Cypress) that would protect or demonstrate the feature. Add it or update an existing E2E test. Only one.
2. **Highest-priority unit test** (for code not touching the UI) — For non-UI work, identify the single most valuable unit test (add or modify) that would improve test coverage. Only one.
3. **Highest-priority documentation** — Identify the single most valuable doc change (add or modify) so users or future agents can discover, use, or maintain the feature. Add a new doc or update an existing one. Only one.

Prioritize impact: choose the one E2E test, one unit test (when applicable), and one doc change that give the most compounding value.

## Git workflow

### Committing changes

**ALWAYS wait for user approval before committing.** Do not commit changes automatically. Ask the user if they want to commit, or wait for explicit instruction to commit.

### Branching strategy

**NEVER push directly to main.** All changes must be made via pull request.

1. Create a feature branch for your changes
2. Make commits on the feature branch
3. Push the feature branch and create a PR
4. Merge via the PR after review/checks pass

```bash
# Create and switch to a new branch
git checkout -b fix/descriptive-name

# Make changes, commit, push
git add .
git commit -m "fix: description"
git push -u origin fix/descriptive-name

# Create PR - ALWAYS write body to /tmp file first to avoid shell parsing issues
echo "## Summary
...
## Changes Breakdown
..." > /tmp/pr_body.md
gh pr create --title "Fix: Description" --body-file /tmp/pr_body.md
```

**CRITICAL: Always write PR bodies to a `/tmp` file first.** Complex PR descriptions with special characters, quotes, or multi-line content can cause shell parsing errors. Use `--body-file` instead of `--body`:

```bash
# Write PR body to temp file
cat > /tmp/pr_body.md << 'EOF'
## Summary
Complex PR description with special characters, quotes, etc.
EOF

# Create PR using the file
gh pr create --title "Title" --body-file /tmp/pr_body.md
```

- Keep PR descriptions aligned with the actual diff before review.
- Use a detailed PR description template (Summary, Root Cause, Solution, Changes breakdown, Tests, Manual Testing if needed).
- Include concrete file references and test counts when available, and call out any doc/lockfile updates.

### Merging PRs

**NEVER use `--squash` when merging PRs.** Always use the default merge strategy to preserve commit history.

```bash
# WRONG - Never squash commits
gh pr merge 180 --squash

# CORRECT - Use default merge (preserves history)
gh pr merge 180 --delete-branch
```

**Why:** Squashing loses commit history and makes it harder to track when specific changes were introduced. We want to preserve the full commit history for debugging and attribution.

### Closing issues

**NEVER close issues directly with `gh issue close`.** Issues should only be closed via pull requests using GitHub's "Closes #N" or "Fixes #N" syntax in the PR description or commit messages.

- Use `Closes #100` in PR description to auto-close when merged
- Sub-issues for implementation tracking can be closed directly, but the main feature issue must be closed via PR
- This ensures proper traceability between code changes and issue resolution

### Pre-commit hooks

**NEVER use `--no-verify` or `-n` when committing.** Pre-commit hooks ensure code quality and must always run.

If pre-commit hooks fail:

1. Fix the issues reported by the hooks
2. Run `uvx pre-commit run --all-files` to verify fixes
3. Commit again without `--no-verify`

If hooks fail due to sandbox restrictions (e.g., `PermissionError`), use `required_permissions: ['all']` when running git commands, but still ensure hooks pass before committing.

**Example of what NOT to do:**

```bash
# WRONG - Never do this
git commit --no-verify -m "message"
```

**Example of correct workflow:**

```bash
# Fix issues first
uvx pre-commit run --all-files

# Then commit normally (hooks will run automatically)
git commit -m "message"
```

## Architecture patterns

### Plugin architecture

Canvas-Chat uses a **three-level plugin architecture** for extensibility:

1. **Level 1: Custom Node Types** - Custom rendering and visual appearance
2. **Level 2: Feature Plugins** - Complex workflows, slash commands, multi-step LLM operations
3. **Level 3: Extension Hooks** - Hook into existing features to modify behaviors

**For detailed information**, see:

- [Plugin Architecture Explanation](docs/explanation/plugin-architecture.md) - Design decisions and rationale
- [How to Build Plugins](docs/how-to/build-plugins.md) - Comprehensive guide with prompt templates for all plugin types
- [Create Feature Plugins Guide](docs/how-to/create-feature-plugins.md) - Step-by-step plugin development
- [Feature Plugin API](docs/reference/feature-plugin-api.md) - Complete API reference

**Plugin Configuration:**

Plugins can be configured in `config.yaml` with three formats:

- **JavaScript-only**: `- path: ./plugins/my-plugin.js` or `- js: ./plugins/my-plugin.js`
- **Python-only**: `- py: ./plugins/my_handler.py`
- **Paired (JS + Python)**: `- js: ./plugins/my-plugin.js, py: ./plugins/my_handler.py, id: my-plugin`

Python plugins are loaded dynamically at startup via `importlib`. JavaScript plugins are served via `/api/plugins/{name}` and injected into HTML. Python endpoint plugins (e.g. `pptx_endpoints`, `ddg_endpoints`) register routes via `register_endpoints(app)` in `app.py`.

#### When to use each level

**Custom Node Types** (Level 1):

- You need custom rendering (polls, charts, forms)
- You need custom action buttons on nodes
- You DON'T need slash commands or complex workflows

**Feature Plugins** (Level 2):

- You need slash commands (`/mycommand`)
- You need multi-step LLM workflows
- You need state management across operations
- You need access to graph, canvas, chat APIs

**Extension Hooks** (Level 3):

- You want to enhance existing features (not replace them)
- You need to intercept operations (logging, validation)
- Multiple plugins need to react to the same event

#### Adding a new feature plugin

1. **Create plugin file** in `src/canvas_chat/static/js/my-feature.js`:

```javascript
import { FeaturePlugin } from './feature-plugin.js';

export class MyFeature extends FeaturePlugin {
    constructor(context) {
        super(context);
        this.graph = context.graph;
        this.canvas = context.canvas;
        this.chat = context.chat;
    }

    getSlashCommands() {
        return [
            {
                command: '/mycommand',
                description: 'Does something cool',
                placeholder: 'Enter input...',
            },
        ];
    }

    async handleCommand(command, args, context) {
        // Implement command logic
    }

    getCanvasEventHandlers() {
        // Optional: Handle canvas events from custom nodes
        return {
            myCustomEvent: this.handleMyEvent.bind(this),
        };
    }

    async onLoad() {
        console.log('[MyFeature] Loaded');
    }
}
```

1. **Register in FeatureRegistry** (`feature-registry.js`):

    ```javascript
    static registerBuiltInFeatures(app) {
        // ... existing features ...

        registry.registerFeature(new MyFeature(ctx), PRIORITY.BUILTIN);
    }
    ```

2. **Add getter in App** (`app.js`):

    ```javascript
    get myFeature() {
        return this._getFeature('my-feature', 'MyFeature');
    }
    ```

3. **Write tests** (`tests/test_my_feature.js`):

    ```javascript
    import { PluginTestHarness } from '../src/canvas_chat/static/js/plugin-test-harness.js';
    import { MyFeature } from '../src/canvas_chat/static/js/my-feature.js';

    asyncTest('MyFeature handles command', async () => {
        const harness = new PluginTestHarness();
        await harness.loadPlugin(MyFeature, 'my-feature');

        const result = await harness.executeCommand('/mycommand arg');
        assertTrue(result);
    });
    ```

#### Plugin Modal Registration

**CRITICAL:** If your plugin needs a modal, you MUST register it in the `onLoad()` lifecycle hook using `this.modalManager.registerModal()`.

**Common Error:**

```text
Error: [ModalManager] Plugin modal my-plugin:settings not registered.
Call registerModal() in onLoad().
```

**Pattern to follow:**

```javascript
export class MyFeature extends FeaturePlugin {
    async onLoad() {
        console.log('[MyFeature] Loaded');

        // Register modal with HTML template
        const modalTemplate = `
            <div id="my-feature-settings-modal" class="modal" style="display: none">
                <div class="modal-content modal-narrow">
                    <div class="modal-header">
                        <h2>My Feature Settings</h2>
                        <button class="modal-close" id="my-feature-close">&times;</button>
                    </div>
                    <div class="modal-body">
                        <!-- Your modal content here -->
                        <div class="api-key-group">
                            <label for="my-setting">Setting Name</label>
                            <input type="text" id="my-setting" class="modal-text-input" />
                        </div>

                        <div class="modal-actions">
                            <button id="my-feature-save" class="primary-btn">Save</button>
                            <button id="my-feature-cancel" class="secondary-btn">Cancel</button>
                        </div>
                    </div>
                </div>
            </div>
        `;

        // Register with modalManager (pluginId, modalId, htmlTemplate)
        this.modalManager.registerModal('my-feature', 'settings', modalTemplate);
```

#### Plugin Undo/Redo Handlers

Plugins can register custom undo/redo handlers for their action types:

```javascript
async onLoad() {
    console.log('[MyFeature] Loaded');

    // Register undo/redo handlers
    this.context.undoManager?.registerActionHandler('MY_ACTION', {
        undo: this.undoMyAction.bind(this),
        redo: this.redoMyAction.bind(this),
    });
}
```

When a plugin pushes an action with a registered type, UndoManager delegates to the plugin's handlers instead of using core switch statements. This keeps plugin-specific logic within plugins.

**Example:** Matrix plugin handles `FILL_CELL` actions through its own handlers, removing matrix-specific code from app.js.

**When to use:**

- Your feature needs custom undo/redo behavior (not covered by core actions)
- Your action type is specific to your plugin (won't conflict with others)
- You need to update graph, canvas, and UI in handlers

**Don't:**

- Don't register handlers for core action types (DELETE_NODES, ADD_NODE, MOVE_NODES, EDIT_TITLE, TAG_CHANGE)
- Don't modify core undo/redo logic in app.js

#### Disabling editing on node types

Node types that should not open the edit content modal (and should not respond to the E key) can opt out via the node protocol:

- **`isContentEditable()`** – Override in your node protocol class to return `false`. BaseNode returns `true`. When false, the edit content modal is not opened and the E shortcut does nothing for that node type.
- **`getKeyboardShortcuts()`** – Override to omit the `e` key (or return only the shortcuts you support) so E is not bound to edit for that node type.
- **`getActions()`** – Return only the actions you want in the action bar; omit `Actions.EDIT_CONTENT` so the Edit button is not shown.

**Example:** Factcheck nodes are read-only. FactcheckNode overrides `isContentEditable()` to return `false`, overrides `getKeyboardShortcuts()` to return only `{ c: { action: 'copy', handler: 'nodeCopy' } }`, and `getActions()` returns only `[Actions.COPY]`. The app and modal-manager check `isContentEditable()` before opening the edit modal and before dispatching the E key.

## Design standards

- New features must be coherent with existing design patterns and visual language
- User interactions should be seamless and elegant
- Follow the Excalidraw-inspired aesthetic: clean, minimal, hand-drawn feel
- Use existing CSS variables for colors, spacing, shadows, and typography
- Prefer keyboard shortcuts for power users (document them in tooltips)
- Animations should be subtle and purposeful (0.15s-0.3s transitions)

### Streaming controls placement

Stop/Continue buttons for LLM generation are placed in the **node header next to the delete button**,
not in the scrolling action bar. This design choice supports parallel generations:

- Multiple AI nodes can stream responses simultaneously
- Each node needs its own accessible stop control
- The button must not move as content streams in (would be hard to click)
- Placing controls in a fixed location (like the chat input) wouldn't work because
  it's ambiguous which generation should be stopped

### Text selection interactions

When showing tooltips or popups near text selections, **never auto-focus input fields**.
Focusing an input clears the browser's text selection. Instead:

- Store the selected text immediately when the tooltip appears
- Let the user click into input fields manually
- Use the stored text when processing the action

### User dialogs and confirmations

**NEVER use browser `alert()`, `confirm()`, or `prompt()`.** These block the UI and feel jarring.
Always use in-app modals for user interactions that require confirmation or input.

- For simple notifications, use toast messages or inline feedback
- For confirmations, create a modal with Cancel/Confirm buttons
- For complex input, create a modal with form fields (see committee modal as example)

### Viewport focus

**Viewport focus is always explicit.** Adding nodes does not move the viewport unless the caller explicitly requests focus.

- **Core (single-node add + focus):** Use `app.addUserNode(node)` for the common "add one node and show it" case (chat, summarize, image extract, highlight reply, etc.). It adds the node and calls `canvas.zoomToSelectionAnimated([node.id], 0.8, 300)`.
- **Plugins:** When a plugin adds node(s) and wants them in view, call `this.canvas.zoomToSelectionAnimated(nodeIds, 0.8, 300)` or `this.canvas.panToNodeAnimated(nodeId)` after adding.
- **Rule:** Creation does not imply focus. Use the focus API when you want the view to move.

**Why not reactive "pan on every nodeAdded"?** Do not add pan/zoom to the `nodeAdded` handler or reintroduce a global flag. (1) Undo/redo and session load use `graph.addNode` — we must not pan there. (2) Batch creation (e.g. committee) would trigger one pan per node (N+1 pans). (3) Distinguishing "pan-worthy" adds would require a flag or batch API again, with the same downsides we removed. Full rationale: [Viewport focus (explanation)](docs/explanation/viewport-focus.md).

### Agent tool ↔ slash command parity

**Design invariant:** A slash command (`/search`, `/code`, etc.) and its agent-mode counterpart are **two invocation paths for the same feature**. Modifying a node type, display model, or data structure for a slash command MUST automatically propagate to agent tools — without requiring a developer to manually update a separate backend code path.

**How this is enforced (2026-07-16 rewrite):** The agent loop runs in the **frontend** (`agent.js`). Tools are auto-generated from `featureRegistry.getSlashCommandsWithMetadata()`. When the agent calls a tool, the frontend dispatches to `featureRegistry.handleSlashCommand()` — the **exact same code path** as the user typing the slash command. There is no backend tool layer. The backend is a stateless LLM proxy (`/api/agent/completion`) that does NOT execute tools. This eliminates the structural decoupling entirely — there is no second code path to drift.

**Custom tools:** `code` (auto-executes Python and returns output), `respond` (creates the synthesis AI node), and `tag_node` (add, remove, create, or rename canvas tags via `applyTagUpdate`) are the non-slash-command tools. They are defined in `agent.js` `buildAgentTools()`. Voice mode also exposes `tag_node` through backend `AGENT_TOOLS`, because `/ws/agent` executes tools on the server and sends a `tag_update` event for the client to apply.

**When you add a new slash command:** It automatically becomes an agent tool — no changes needed. Just register it in the feature registry with `getSlashCommands()`.

**RCA (2026-07-16):** This invariant was previously violated because the agent ran as a backend Python ReAct loop with hardcoded `AGENT_TOOLS` that duplicated the frontend's feature handlers. When `/search` was redesigned from fan-out to carousel (client-side JS), the backend agent's search kept the old fan-out. The fix was to move the entire loop to the frontend, eliminating the duplication.

## Testing

**CRITICAL:** Always run unit tests after making code changes to ensure nothing is broken.

### EARS Specification Management

**When renumbering EARS specs, you MUST sync with the codebase:**

1. **Check for @spec annotations:** Before renumbering, search the codebase for `@spec` annotations that reference the specs being changed:

    ```bash
    rg '@spec' src/canvas_chat/static/js/
    ```

2. **Update all code references:** If specs are renumbered, update all `@spec` annotations in source files to match the new IDs.

3. **Update spec Location fields:** Verify that the `**Location**:` field in each spec points to the correct file and function. Run grep commands to verify the function exists:

    ```bash
    rg 'functionName' src/canvas_chat/static/js/
    ```

4. **Keep IDs sequential:** EARS spec IDs should be sequential within each spec file (e.g., CHAT-REQ-001, CHAT-REQ-002, ...). Avoid gaps or non-sequential numbers.

5. **Document new specs:** When adding new specs, assign the next available sequential ID and add a proper `**Location**:` field pointing to the implementing code.

**Why this matters:** Spec IDs are the source of truth for traceability. Code annotations link implementation to requirements. If they drift, you lose the ability to trace changes back to requirements.

```bash
pixi run test      # Python tests
pixi run test-js   # JavaScript tests
```

Run both test suites before committing changes. If tests fail, fix the issues before proceeding.

Run the dev server with `pixi run dev` before testing UI changes.

**Important:** Never kill the dev server process. The developer runs it in reload mode,
so code changes are automatically picked up. Just make your edits and the server will reload.

### E2E tests (Cypress)

**CRITICAL:** Always run relevant Cypress E2E tests when making UI changes, keyboard interactions, or feature modifications.

**When running a single test file, always use `--spec`** so Cypress runs only that file:

```bash
# Run a specific Cypress test file (use --spec)
pixi run cypress run --browser electron --headless --spec cypress/e2e/matrix.cy.js

# Sanity-check that the Cypress binary installs and launches
pixi run cypress verify
```

**Test pattern:** `pixi run cypress run --browser [chrome|electron] --headless --spec cypress/e2e/<file>.cy.js`

**Always go through `pixi run cypress`** (→ `scripts/run-cypress.mjs`), never bare `npx cypress`. Electron-based hosts (T3, VS Code, Cursor) export `ELECTRON_RUN_AS_NODE=1` to every child shell; Cypress is an Electron app, so under that variable it starts as plain Node and dies with `bad option: --no-sandbox` / "Cypress failed to start" before `cypress.config.js` is even loaded. The wrapper deletes the variable in the process that spawns the CLI. `cypress.config.js` `baseUrl` is `http://localhost:7865` (the canonical loopback origin, see #293 Part A).

**E2E test files:**

- `cypress/e2e/ai_chat.cy.js` - AI chat interaction tests
- `cypress/e2e/matrix.cy.js` - Matrix creation and interaction tests
- `cypress/e2e/matrix_undo_redo.cy.js` - Matrix undo/redo tests
- `cypress/e2e/matrix_row_column_click.cy.js` - Matrix row/column header click (slice modal) tests
- `cypress/e2e/matrix_fill_all_spinners.cy.js` - Matrix Fill All cell spinners (mocked, fast)
- `cypress/e2e/matrix_copy.cy.js` - Matrix copy-to-clipboard tests
- `cypress/e2e/note_node.cy.js` - Note node tests
- `cypress/e2e/settings_modal.cy.js` - Settings modal tests
- `cypress/e2e/slash_command_menu.cy.js` - Slash command menu (open, filter, select) tests
- `cypress/e2e/keyboard_interactions.cy.js` - Keyboard shortcut tests
- `cypress/e2e/canvas_interactions.cy.js` - Canvas pan/zoom/select tests
- `cypress/e2e/node_selection.cy.js` - Node selection behavior tests
- `cypress/e2e/relationship_panel.cy.js` - Graph breadcrumb (single neighbor, navigate to parent)
- `cypress/e2e/help_modal.cy.js` - Help modal tests
- `cypress/e2e/new_canvas.cy.js` - New canvas creation tests
- `cypress/e2e/undo_redo.cy.js` - Global undo/redo tests
- `cypress/e2e/url_fetch_no_ui_break.cy.js` - URL fetch: dangerous HTML does not break UI
- `cypress/e2e/html_slides.cy.js` - HTML slides node (/slides with pasted HTML, toolbar, blob URL iframe)
- `cypress/e2e/reply_to_selected.cy.js` - Reply-to-selected edge creation (single + multi-parent merge)
- `cypress/e2e/search_carousel.cy.js` - `/search` results carousel drawer (navigate, context checkbox, View content)

### Unit tests

Write unit tests for logic that does not require API calls:

- **Python**: Test pure functions, data transformations, parsing logic
- **JavaScript**: Test graph algorithms, node/edge operations, utility functions, DOM manipulation

**JavaScript test files:**

- `tests/test_setup.js` - Shared test environment setup and module loading
- `tests/run_tests.js` - Automatic test discovery runner (similar to pytest)
- `tests/test_app_init.js` - Integration test to verify App class initializes without errors (catches undefined method references)
- `tests/test_utils.js` - Concurrent state management tests
- `tests/test_utils_basic.js` - Basic utility functions (extractUrlFromReferenceNode, formatMatrixAsText, formatUserError, etc.)
- `tests/test_wheel_zoom.js` - Ctrl+scroll zoom math (`normalizeWheelDeltaY`, `scaleAfterWheelZoom`)
- `tests/test_origin_normalization.js` - `normalizeLoopbackUrl` / `planLoopbackRedirect` (which hosts redirect, scheme+query preserved, once-per-tab guard)
- `tests/test_loopback_migration.js` - `runLoopbackNormalization` under JSDOM (no-data → redirect; data → modal; Export/Continue wiring)
- `tests/test_web_grounding.js` - Web grounding helper (appendWebContextToMessages)
- `tests/test_utils_messages.js` - buildMessagesForApi edge cases
- `tests/test_layout.js` - Layout, overlap resolution, and `resolveHorizontalOverlaps` functions
- `tests/test_vertical_layout.js` - Vertical tree layout algorithm and type-aware `autoPosition`
- `tests/test_graph_types.js` - Node creation functions and default node sizes
- `tests/test_crdt_graph.js` - Graph traversal and visibility functions
- `tests/test_search_context.js` - `resolveContextWithSearchResults` (search results in reply context)
- `tests/test_matrix.js` - Matrix rendering and concurrent cell updates
- `tests/test_flashcards.js` - SM-2 algorithm and flashcard logic
- `tests/test_storage.js` - localStorage functions
- `tests/test_canvas_helpers.js` - Zoom class and popover selection logic
- `tests/test_search.js` - BM25 search algorithm tests
- `tests/test_ui.js` - DOM manipulation tests using jsdom simulation
- `tests/test_node_protocols.js` - Node protocol implementations
- `tests/test_node_registry.js` - Custom node type registration
- `tests/test_tags.js` - Tag system (creation, assignment, queries)
- `tests/test_streaming_manager.js` - Concurrent streaming state management

**Plugin system tests:**

- `tests/test_feature_plugin.js` - FeaturePlugin base class and lifecycle
- `tests/test_feature_registry.js` - Plugin registration and conflict resolution
- `tests/test_plugin_harness.js` - PluginTestHarness testing utilities
- `tests/test_plugin_registration.js` - Custom node type registration patterns
- `tests/test_extension_hooks.js` - Extension hooks system
- `tests/test_code_plugin.js` - CodeFeature plugin tests
- `tests/test_committee_plugin.js` - CommitteeFeature plugin tests
- `tests/test_factcheck_plugin.js` - FactcheckFeature plugin tests
- `tests/test_flashcards_plugin.js` - FlashcardFeature plugin tests
- `tests/test_html_slides.js` - HTML slides helpers (isPastedHtml, stripMarkdownHtmlWrapper)
- `tests/test_matrix_plugin.js` - MatrixFeature plugin tests
- `tests/test_research_plugin.js` - ResearchFeature plugin tests
- `tests/test_apply_tag_update.js` - `applyTagUpdate` add/remove/create/rename and viewport tag catalog
- `tests/test_realtime_providers.py` - Realtime provider bridges (ProviderEvent, OpenAI/Gemini event parsing, tool format conversion, routing)
- `tests/test_main_cli.py` - CLI `browser_url_for()` loopback → `localhost` mapping and `open_browser_when_ready`
- `tests/test_structured_output_gate.py` - Structured-output pre-check agrees with `StructuredBot` on every Copilot model; bare Copilot names registered with LiteLLM; unsupported models return 400

Do not write tests that require external API calls (LLM, Exa, etc.) - these are tested manually.

### Never copy implementations into tests

**NEVER copy function implementations from source files into test files.**

This is a critical anti-pattern that causes tests to pass while production code is broken.
When you copy an implementation:

1. The test validates the copied code, not the actual source
2. Changes to the source file don't affect tests (false confidence)
3. Bugs in production go undetected

**The correct approach:**

1. Extract testable logic into pure functions in separate modules (e.g., `layout.js`, `highlight-utils.js`)
2. Import those functions in both the source files that need them AND the test files
3. Tests validate the actual implementation that runs in production

```javascript
// WRONG: Copying implementation into test file
function resolveOverlaps(nodes) {
    /* copied from graph.js */
}
test('resolveOverlaps works', () => {
    resolveOverlaps(testNodes); // Tests the COPY, not the real code!
});

// CORRECT: Import the actual implementation
const { resolveOverlaps } = require('../src/canvas_chat/static/js/layout.js');
test('resolveOverlaps works', () => {
    resolveOverlaps(testNodes); // Tests the REAL code
});
```

If a function is tightly coupled to a class and hard to test, that's a design smell.
Refactor to extract pure functions that can be imported and tested directly.

### Testing DOM-dependent code with JSDOM

**CRITICAL:** Always use JSDOM for testing code that manipulates the DOM (Canvas, UI elements, node rendering, etc.)

The project has JSDOM as a dependency specifically for this purpose. Many tests already use this pattern successfully.

**IMPORTANT:** Before running tests that use JSDOM, ensure jsdom is installed via npm:

```bash
npm install  # or pixi run npm install
```

If JSDOM tests fail with `Cannot find package 'jsdom'`, this indicates the node_modules are not installed. JSDOM is listed in package.json but must be installed before tests can run.

**Pattern to follow:**

```javascript
/**
 * Tests for Canvas defensive edge rendering
 */

import { JSDOM } from 'jsdom';

// Setup global DOM BEFORE importing modules that use DOM APIs
const dom = new JSDOM('<!DOCTYPE html><div id="canvas-container"></div>');
global.window = dom.window;
global.document = dom.window.document;
global.SVGElement = dom.window.SVGElement;
global.requestAnimationFrame = (cb) => setTimeout(cb, 0);

// NOW import Canvas after globals are set
const { Canvas } = await import('../src/canvas_chat/static/js/canvas.js');

// Test using actual DOM APIs
test('Canvas creates SVG elements', () => {
    const container = document.getElementById('canvas-container');
    const canvas = new Canvas(container);

    // Canvas is real, DOM is real, test behavior is real
    assertTrue(canvas.svg !== null);
});
```

**Why this pattern?**

1. **Tests real code** - Not mocks, not stubs, actual Canvas class with actual DOM
2. **Catches regressions** - DOM API changes, SVG issues, element creation problems
3. **Fast execution** - JSDOM is fast enough for unit tests
4. **No browser needed** - Runs in CI/CD, on any machine

**Existing examples to follow:**

- `tests/test_ui.js` - DOM manipulation tests
- `tests/test_canvas_output_panel_animation.js` - Canvas-specific tests
- `tests/test_canvas_edge_positioning.js` - SVG edge rendering
- `tests/test_find_scrollable_container.js` - DOM traversal

**What to test with JSDOM:**

- ✅ Canvas rendering (nodes, edges, SVG elements)
- ✅ DOM manipulation (createElement, appendChild, setAttribute)
- ✅ Event listeners (click, mousemove, etc.)
- ✅ CSS class manipulation
- ✅ Element queries (querySelector, getElementById)

**What NOT to test with JSDOM:**

- ❌ Visual layout (getBoundingClientRect is mocked, not real)
- ❌ CSS styling (JSDOM doesn't compute styles)
- ❌ Animation timing (requestAnimationFrame is mocked)
- ❌ Actual rendering to screen

**Anti-pattern to avoid:**

```javascript
// WRONG: Mock DOM instead of using JSDOM
global.document = {
    createElement: () => ({ setAttribute: () => {} }), // Fake!
    getElementById: () => null, // Broken!
};

// This "test" passes but doesn't test real behavior
```

**If you're tempted to mock the DOM, use JSDOM instead.**

### When to use jsdom for testing

**CRITICAL:** Don't skip jsdom because tests "seem complex."

In this session, we initially skipped `readSSEStream` tests because mocking Fetch Response seemed hard. This was a mistake - we should have set up jsdom immediately.

**Signs you need jsdom:**

- Code uses `fetch()` or `Response`
- Code uses `TextEncoder`/`TextDecoder`
- Code reads from `ReadableStream` or `response.body`
- Code uses `window.location`, `document`, etc.

**Common mistake to avoid:**

```javascript
// WRONG: Skipping tests because "mocking is hard"
console.log('(readSSEStream tests require jsdom setup - skipped for now)');
// ... later you discover a bug that would have been caught by tests ...
```

**Correct approach:**

```javascript
// RIGHT: Set up jsdom even for complex tests
import { JSDOM } from 'jsdom';
import { TextEncoder, TextDecoder } from 'util';

// Setup jsdom
const dom = new JSDOM('<!DOCTYPE html><html><body></body></html>');
global.window = dom.window;
global.document = dom.window.document;
global.TextEncoder = TextEncoder; // Node.js native
global.TextDecoder = TextDecoder;

// Create mock response with real TextEncoder
function createMockResponse(chunks) {
    const encoder = new TextEncoder();
    const encodedChunks = chunks.map((chunk) => encoder.encode(chunk));
    let chunkIndex = 0;

    return {
        body: {
            async getReader() {
                return {
                    async read() {
                        if (chunkIndex >= encodedChunks.length) {
                            return { done: true };
                        }
                        return { done: false, value: encodedChunks[chunkIndex++] };
                    },
                };
            },
        },
    };
}

// Now test works with real code
test('readSSEStream works', async () => {
    const mockResponse = createMockResponse(['data: hello\n\n']);
    await readSSEStream(mockResponse, {
        onEvent: (type, data) => {
            /* ... */
        },
        onDone: () => {
            /* ... */
        },
    });
});
```

**Lesson learned:** The initial effort to set up jsdom pays off when tests catch real bugs (like `normalizeText` not handling spaces after apostrophes).

### When NOT to write unit tests

**Not all code needs unit tests.** Some code is better tested through integration tests, E2E tests, or manual QA.

**Don't write unit tests for:**

1. **Complex instance methods** that require full class instantiation with many dependencies
    - Example: `App.buildLLMRequest()` requires App constructor, modelPicker, storage, chat instances
    - Why: Would require either duplicating logic (violates "never copy" rule) or brittle mocking
    - Instead: Test through integration tests or manual QA with real configurations

2. **Methods with runtime state dependencies**
    - Methods that depend on DOM state, user interactions, or async operations in progress
    - Why: Mocking the entire runtime environment is fragile and doesn't test real behavior
    - Instead: Test the pure functions they call, verify behavior manually in the UI

3. **Code already covered by structural guarantees**
    - Example: Helper function that's the ONLY way to build requests (prevents bugs structurally)
    - Why: The refactoring itself ensures correct usage
    - Instead: Code review + manual testing of the happy path

**When in doubt, ask:**

- Would I need to duplicate code to test this? → Don't test it
- Would I need complex mocking of multiple systems? → Don't test it
- Is this already guaranteed by the structure of the code? → Don't test it
- Is this a pure function with no dependencies? → Test it!

**Example from PR #98:**

- ❌ `App.buildLLMRequest()` - Complex instance method, requires mocking
- ✅ `extract_provider()` - Pure function, easily testable
- ✅ Refactoring that makes `base_url` impossible to forget - Structural guarantee

### Testing method bindings after refactoring

When refactoring large files or moving methods between classes, use the method binding test pattern to catch undefined method references.

**The problem:** When methods are moved (e.g., from `App` to `ModalManager`), event listeners or callbacks might still reference the old location, causing runtime errors like `Cannot read properties of undefined (reading 'bind')`.

**The solution:** Create integration tests that verify method bindings **before** they're used. This catches errors at test time, not runtime.

#### Patterns to Test

##### 1. Event Listener Bindings

Pattern: `.on('event', this.method.bind(this))`

When it breaks: Method moved to another class but event listener not updated.

```javascript
test('Event listeners can be set up', () => {
    const instance = new MyClass();

    // Actually execute the binding - this will throw if method doesn't exist
    instance.emitter
        .on('event1', instance.handleEvent1.bind(instance))
        .on('event2', instance.handleEvent2.bind(instance));
});
```

##### 2. Delegated Methods

Pattern: `this.manager.handleX()` when method moved to manager.

When it breaks: Method moved but reference not updated.

```javascript
test('Delegated methods exist', () => {
    const instance = new MyClass();

    const delegated = {
        handleX: 'manager.handleX',
        handleY: 'manager.handleY',
    };

    for (const [methodName, target] of Object.entries(delegated)) {
        const [targetName, targetMethod] = target.split('.');
        if (typeof instance[targetName][targetMethod] !== 'function') {
            throw new Error(`${methodName} -> ${target} is not a function`);
        }
    }
});
```

##### 3. Callback Assignments

Pattern: `this.canvas.onNodeXxx = this.handleXxx.bind(this)`

When it breaks: Method moved but callback assignment not updated.

```javascript
test('Callbacks can be assigned', () => {
    const canvas = new Canvas();
    const app = new App();

    // This will throw if method doesn't exist
    canvas.onNodeSelect = app.handleNodeSelect.bind(app);
    canvas.onNodeDelete = app.handleNodeDelete.bind(app);
});
```

#### Complete Example

See `tests/test_app_init.js` for a complete example that tests:

- Direct methods on App class
- Delegated methods (moved to ModalManager, FileUploadHandler)
- Event listener setup (actually executes .bind() calls)

```javascript
test('App event listener methods exist', () => {
    const app = new App();

    // Test direct methods
    const requiredMethods = ['handleNodeSelect', 'handleNodeDelete', ...];
    for (const methodName of requiredMethods) {
        if (typeof app[methodName] !== 'function') {
            throw new Error(`Method ${methodName} is not a function`);
        }
    }

    // Test delegated methods (moved to other classes)
    const delegatedMethods = {
        handleNodeTitleEdit: 'modalManager.handleNodeTitleEdit',
        handlePdfDrop: 'fileUploadHandler.handlePdfDrop'
    };
    for (const [methodName, target] of Object.entries(delegatedMethods)) {
        const [targetName, targetMethod] = target.split('.');
        if (typeof app[targetName][targetMethod] !== 'function') {
            throw new Error(`Delegated method ${methodName} -> ${target} is not a function`);
        }
    }

    // Test event listener setup (actually executes .bind() calls)
    app.canvas
        .on('nodeSelect', app.handleNodeSelect.bind(app))  // Would throw if method doesn't exist
        .on('nodeDelete', app.handleNodeDelete.bind(app));
});
```

#### When to Use This Pattern

- **Before major refactoring** - Establish baseline
- **After extracting modules** - Verify nothing broke
- **When moving methods** - Catch missed references
- **When adding new features** - Ensure event listeners work

#### Reusable Helpers

For future ESM conversion, see `tests/test_helpers/method-binding-test.js` for reusable utilities:

- `testMethodBindings(instance, methodNames, options)` - Test that methods exist before they're bound
- `testCallbackAssignments(instance, callbackAssignments, options)` - Test callback pattern assignments
- `testEventListenerSetup(setupFunction, options)` - Test event listener setup by executing binding code
- `createMockEventEmitter()` - Create a mock EventEmitter for testing

For now, inline the pattern as shown in `test_app_init.js`.

### Testing DOM-dependent functions

For functions that require DOM APIs (document, TreeWalker, etc.), follow this pattern:

1. **Extract to a utility module** (e.g., `highlight-utils.js`) that takes `document` as a parameter
2. **Use ES module exports** for modern module support:

    ```javascript
    // At end of file - ES module export
    export { myFunction };

    // Also expose to global scope for backwards compatibility
    if (typeof window !== 'undefined') {
        window.myFunction = myFunction;
    }
    ```

3. **Add script tag** in `index.html` with `type="module"` if it's an ES module, or regular script tag if it uses global scope
4. **In tests**, use ES module imports:

    ```javascript
    import { myFunction } from '../src/canvas_chat/static/js/my-utils.js';
    import { JSDOM } from 'jsdom';

    test('myFunction works', () => {
        const dom = new JSDOM('<!DOCTYPE html><div></div>');
        const result = myFunction(dom.window.document, '<p>test</p>', 'test');
        // assertions...
    });
    ```

    Or if the module exposes to global scope, import it for side effects then access via global:

    ```javascript
    await import('../src/canvas_chat/static/js/my-utils.js');
    const { myFunction } = global.window;
    ```

**Existing utility modules:**

- `layout.js` - Pure layout/positioning functions (no DOM needed, global scope)
- `highlight-utils.js` - Text highlighting functions (DOM needed, takes document param, global scope)
- `node-registry.js` - Plugin system registry (ES module with global scope fallback)
- `node-protocols.js` - Node protocol classes (ES module with global scope fallback)

Run tests with:

```bash
pixi run test      # Python tests
pixi run test-js   # JavaScript tests (runs all JS test files)
```

**Note:** Before running JavaScript tests, ensure npm dependencies are installed:

```bash
pixi run npm install  # Installs jsdom for DOM simulation tests
```

### Test command source of truth

**pixi (`pyproject.toml`) is the single source of truth for test commands.**

- Test commands are defined in `[tool.pixi.tasks]` in `pyproject.toml`
- `package.json` scripts delegate to pixi (e.g., `"test": "pixi run test-js"`)
- When modifying test commands, update `pyproject.toml`, not `package.json`
- This ensures consistency across all environments (local, CI/CD, pixi users, npm users)

### Syntax checking

Always check JavaScript for syntax errors before considering a change complete:

```bash
node --check static/js/app.js
```

Common issues to watch for:

- Variable name collisions (e.g., reusing `context` in different scopes)
- Missing imports or incorrect function names

### Debugging meta-loop: Always verify fixes work

**CRITICAL:** When fixing bugs, especially after editing JavaScript files, always:

1. **Test the fix immediately** - Don't assume it works
2. **Check browser console** - Look for errors or warnings
3. **Verify data structures match** - When passing data between frontend/backend or between functions, ensure:
    - Key names match exactly (case-sensitive)
    - Data formats match (e.g., `filePath` vs `file_path`)
    - Object structures are preserved (e.g., nested objects, arrays)
4. **Add defensive checks** - If data might not match exactly, add fallback logic:
    - Case-insensitive matching
    - Partial path matching
    - Logging available keys when lookup fails
5. **Add debug logging** - When debugging data flow issues, add console.log statements at key points:
    - When data is received from backend
    - When data is stored in node
    - When data is retrieved from node
    - When data is used in operations
6. **Document learnings in AGENTS.md** - After solving a bug, add notes about:
    - What the issue was
    - Why it happened (data format mismatch, timing issue, CRDT storage, etc.)
    - How to prevent it in the future
    - Similar patterns to watch for

**Example pattern:** File path mismatches between backend (normalized paths) and frontend (display paths) - always normalize or match flexibly.

**Meta-reminder:** After solving any bug, update this section with what you learned, and remember to follow this meta-loop for future bugs!

- 2026-12-02: Session export must serialize `this.graph.toJSON()` at export time. `this.session` is session metadata and is not kept synchronized with CRDT graph edits, so exporting it directly can produce files with empty `nodes`, `edges`, and `tags`.

### Common debugging patterns

**File path mismatches:**

- Backend may normalize paths (remove leading slashes, normalize separators)
- Frontend may use display paths (from file tree structure)
- **Solution:** Always try exact match first, then case-insensitive, then filename-only match
- **Example:** `selectGitRepoFile()` in `canvas.js` handles path mismatches between tree display paths and backend file keys

**Data structure mismatches:**

- Backend returns data in one format (e.g., `metadata.files`)
- Frontend expects it in another (e.g., `gitRepoData.files`)
- **Solution:** Check where data is transformed and ensure keys match exactly
- **Example:** Git repo files stored in `metadata.files` but accessed via `gitRepoData.files` - ensure transformation preserves all keys

**CRDT nested object storage:**

- Nested objects must be stored as `Y.Map` in CRDT to preserve nested properties
- If stored as primitives, nested properties are lost on save/load
- **Solution:** CRDT now handles ALL nested objects generically (not just specific ones like `metadata`)
- **Pattern:** Any plain object (`value.constructor === Object`) is recursively converted to `Y.Map`
- **Why generic:** Follows pluginification principle - plugins can add nested objects without core changes
- **Special cases:** `position`, `cells`, `metadata` have explicit handling for backward compatibility, but generic handler covers all other nested objects
- **When to apply:** No action needed - generic handler automatically preserves any nested object structure

## Modal Deployment

### Production URL

The app is deployed at: **[ericmjl--canvas-chat-fastapi-app.modal.run](https://ericmjl--canvas-chat-fastapi-app.modal.run/)**

### Architecture: Bring Your Own Keys

This app uses a **local-first architecture** where users provide their own API keys
via the settings panel in the UI. Keys are stored in the browser's localStorage and
sent with each request. **No server-side secrets are required for deployment.**

### Automatic Deployment (CI/CD)

The app is automatically deployed to Modal on every push to `main` via GitHub Actions.
The workflow is defined in `.github/workflows/modal-deploy.yaml`.

### GitHub Actions Secrets Required

The CI/CD workflow requires these secrets in GitHub Actions:

- `MODAL_TOKEN_ID` - Modal token ID
- `MODAL_TOKEN_SECRET` - Modal token secret

Set them using the GitHub CLI:

```bash
gh secret set MODAL_TOKEN_ID --body "$MODAL_TOKEN_ID"
gh secret set MODAL_TOKEN_SECRET --body "$MODAL_TOKEN_SECRET"
```

### Important: API Keys Policy

**Do NOT store API keys in Modal secrets for this app.**
Users bring their own keys via the UI settings panel. This design:

- Prevents unauthorized usage of personal API quotas
- Keeps the deployment simple (no secrets to manage)
- Gives users full control over their API usage

### Manual Deployment

For local testing or manual deployment:

```bash
# Test locally with live reload
pixi run modal serve modal_app.py

# Deploy to Modal
pixi run modal deploy modal_app.py
```

### Deprecated: registerFeatureCanvasHandlers()

**The `registerFeatureCanvasHandlers()` method in `app.js` has been removed.**

**Old pattern (deprecated):**

- Call `app.registerFeatureCanvasHandlers()` to register canvas event handlers
- Required modifying both `app.js` and the plugin file

**Current pattern (required):**

- Use `getCanvasEventHandlers()` in your FeaturePlugin class
- FeatureRegistry handles registration automatically
- No `app.js` modifications needed

```javascript
// DEPRECATED - Do NOT do this
app.registerFeatureCanvasHandlers();

// CORRECT - Use getCanvasEventHandlers() in your plugin
class MyFeature extends FeaturePlugin {
    getCanvasEventHandlers() {
        return {
            myEvent: this.handleMyEvent.bind(this),
        };
    }
}
```

See [Canvas Event Handlers Registration](docs/reference/canvas-event-handlers.md) for details.
