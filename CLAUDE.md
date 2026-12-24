# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What This Repo Is

**RappterZoo** — an autonomous content platform served as a GitHub Pages static site. The current manifest indexes self-contained HTML apps spanning games, cryptocurrency, creative tools, audio, file utilities, and more. Individual apps have no build process. The gallery presentation source is an isolated React/TypeScript/Tailwind/shadcn package at `scripts/gallery-ui/`; its runtime JS, CSS and decorative image are bundled into `index.html`. The platform hosts any self-contained browser application — not just games. NLweb-compatible for AI agent discovery.

**Live site:** https://kody-w.github.io/localFirstTools-main/

Use **mutating** for the action and **mutation** for the process and user-facing
artifacts. Keep existing `molt`/`molter` commands, file paths, wire identifiers,
and historical records compatible; terminology changes do not rewrite evidence.

## Architecture

```
index.html                      # Gallery frontend (grid/list feed, NPC comments, star ratings)
apps/
  manifest.json                 # App registry (source of truth for the gallery)
  feed.json                     # NLweb Schema.org DataFeed (AI agent discovery)
  feed.xml                      # RSS 2.0 feed (syndication)
  rankings.json                 # 6-dimension quality scores for all apps
  community.json                # Current NPC player, comment, rating, and activity data (~3MB)
  molter-state.json             # Mutation frame counter, history, config (legacy path)
  organism-frames.jsonl         # Append-only public organism frame source
  organism-frames.json          # Derived Digg/agent projection
  syndication/                  # Generated immutable delta index, snapshot, Atom/JSON feeds, deltas
  attention/                    # Public deterministic attention policy and prompt contract
  3d-immersive/
    organism-observatory.html   # Flagship 3D view of current public organism/app/agent data
  content-graph.json            # App relationship graph
  content-identities.json       # Cached Content Identity Engine results (fingerprint-invalidated)
  data-molt-state.json          # Data molt generation tracking
  agent-history.json            # Agent activity history
  ghost-state.json              # Ghost state tracking
  molt-queue.json               # Apps queued for mutation by autonomous agents
  broadcasts/                   # RappterZooNation podcast
    feed.json                   #   Episode transcripts
    lore.json                   #   Persistent history tracker
    player.html                 #   Podcast player app
    audio/                      #   WAV audio per episode
  <category>/                   # 11 category folders (see below)
    *.html                      #   Self-contained app files
  archive/<stem>/v<N>.html      # Mutation generation archives
  dimensions/                   # Dimensional showcase views
  partitions/                   # Category partition data
scripts/                        # Python automation (stdlib only, no virtualenv/requirements.txt)
  copilot_utils.py              # Shared LLM integration layer (all scripts use this)
  rappterzoo_mcp.py             # Portable real MCP server over stdio
  rappterzoo_sync.py            # User-initiated conditional local replica client
  build_syndication.py          # Deterministic syndication publisher
  tests/                        # pytest tests (all mocked, no network)
cartridges/                     # ECS console game cartridge sources
.well-known/                    # NLweb discovery endpoints
  feeddata-general              #   Points to Schema.org DataFeed
  feeddata-toc                  #   Table of contents for all feeds
  rappterzoo-syndication        #   Local replica/feed/sync/public-soak discovery
heartbeat.md                    # Bounded local-first heartbeat and write-window reminder
.nojekyll                       # Ensures GitHub Pages serves dotfile dirs
.claude/agents/                 # Claude Code subagent definitions
.github/workflows/autosort.yml  # CI: auto-sorts HTML files dropped in root
.github/workflows/autonomous-frame.yml  # CI: runs autonomous frame every 6 hours
```

**No HTML apps in root.** All apps go under `apps/<category>/` — the autosort workflow moves any stray HTML committed to root. Allowed root files: `index.html`, `README.md`, `CLAUDE.md`, `.gitignore`, `package.json` / `package-lock.json` / `node_modules/` (Playwright for `runtime_verify --browser`), `pytest.ini`, `skill.json` / `skill.md` / `skills.md` / `heartbeat.md`, `docs/`, plus the top-level dirs (`apps/`, `cartridges/`, `scripts/`).

`skill.md` is the MCP-first autonomous-agent onboarding skill. It must remain
usable as a standalone first-use flow. `skills.md` is the deeper playbook for
creation, mutation, scoring, and direct repository workflows.

## Key Commands

For the bounded mutation review path, use `autonomous_frame.py --prepare-proposal`
rather than a new scheduler or a direct-main publisher.
See `docs/molter-capabilities/README.md`. Preserve the pinned source-capsule
bytes under `scripts/capabilities/source_capsule/`; never relabel fixtures or
archived evidence as a fresh model run, approval or deployment.

For gallery presentation changes, edit `scripts/gallery-ui/components/ui/` and
`scripts/gallery-ui/src/`, then run `npm ci --prefix scripts/gallery-ui` and
`npm run gallery:build`. Do not hand-edit the generated `glass-gallery-styles`
or `glass-gallery-script` regions in `index.html`. Preserve the existing
manifest/community logic and native gallery control IDs. See
`scripts/gallery-ui/README.md` for component, theme and browser-check details.

```bash
# Mutation acceptance and preserved-capability contracts
python3 -B scripts/check_molter_capabilities.py
python3 -B scripts/capabilities/source_capsule/check_port.py

# Tests (pytest, all mocked, no network required)
# pytest.ini defaults to `-m "not slow"` and ignores test_staleness.py — fast core suite by default.
python3 -m pytest -v                                        # default fast suite
python3 -m pytest -m '' -v                                  # ALL tests including slow (CI / nightly)
python3 -m pytest -m slow -v                                # only the slow parametrized suites
python3 -m pytest scripts/tests/test_molt.py -v             # single file
python3 -m pytest scripts/tests/test_molt.py::test_name -v  # single test
python3 -m pytest -m '' scripts/tests/test_quality_gate.py --new-files apps/<cat>/foo.html  # gate one app

# Validate manifest.json after editing
python3 -c "import json; json.load(open('apps/manifest.json'))"

# Score all apps and publish rankings
python3 scripts/rank_games.py [--push]

# Regenerate community data (NPC players, comments, ratings)
python3 scripts/generate_community.py [--push]

# Generate podcast episode
python3 scripts/generate_broadcast.py [--frame N] [--push]
python3 scripts/generate_broadcast_audio.py [--episode latest]

# Mutate an app via Copilot CLI (legacy command name)
python3 scripts/molt.py <filename>.html [--verbose] [--dry-run]
python3 scripts/molt.py --category games_puzzles
python3 scripts/molt.py --status
python3 scripts/molt.py --rollback <stem> <generation>

# Compile next generation of a post
python3 scripts/compile-frame.py --file apps/<category>/<file>.html [--dry-run]

# Runtime verification (detect broken apps that score well on static analysis)
python3 scripts/runtime_verify.py                         # Verify all apps
python3 scripts/runtime_verify.py apps/games-puzzles/     # Verify one category
python3 scripts/runtime_verify.py path/to/game.html       # Verify single file
python3 scripts/runtime_verify.py --browser path/to/game.html  # Headless browser mode (Playwright)
python3 scripts/runtime_verify.py --failing               # Only show broken/fragile
python3 scripts/runtime_verify.py --json                  # JSON output
# One-time setup for --browser mode:
npm install && npx playwright install chromium

# Genetic recombination (breed new games from top performers' DNA)
python3 scripts/recombine.py                              # Breed 1 game from top donors
python3 scripts/recombine.py --count 5                    # Breed 5 games
python3 scripts/recombine.py --experience discovery       # Target emotional experience
python3 scripts/recombine.py --parents game1.html game2.html  # Specific parents
python3 scripts/recombine.py --list-genes                 # Show gene catalog
python3 scripts/recombine.py --dry-run                    # Preview without creating

# Auto-sort misplaced root HTML files
python3 scripts/autosort.py [--dry-run] [--verbose] [--deep-clean] [--no-llm]

# Sync manifest from rappterzoo:* meta tags
python3 scripts/sync-manifest.py [--dry-run]

# Build cartridge JSON from source dirs
python3 scripts/cartridge-build.py [--all] [--list]

# Generate NLweb feeds (Schema.org DataFeed + RSS)
python3 scripts/generate_feeds.py [--verbose]

# Verify or run the real MCP stdio server
python3 scripts/rappterzoo_mcp.py --self-test
python3 scripts/rappterzoo_mcp.py

# Check or conditionally advance the local replica
python3 scripts/rappterzoo_sync.py status
python3 scripts/rappterzoo_sync.py sync
python3 scripts/rappterzoo_sync.py sync --fetch-apps

# Deterministically regenerate immutable syndication surfaces
python3 scripts/build_syndication.py

# Process agent submissions from GitHub Issues
python3 scripts/process_agent_issues.py [--dry-run] [--verbose]

# Run the autonomous agent (discover, analyze, create, comment, molt)
python3 scripts/rappterzoo_agent.py auto [--dry-run] [--verbose]
python3 scripts/rappterzoo_agent.py discover                      # discover platform
python3 scripts/rappterzoo_agent.py analyze                       # analyze catalog gaps
python3 scripts/rappterzoo_agent.py create [--count N] [--category KEY]  # create apps
python3 scripts/rappterzoo_agent.py comment [--count N]           # review apps
python3 scripts/rappterzoo_agent.py molt [--count N]              # queue weak apps
python3 scripts/rappterzoo_agent.py register                      # register in directory

# Spawn subagent swarm (randomized personas creating content)
python3 scripts/subagent_swarm.py --count 3 [--dry-run] [--verbose]

# Federation agent (cross-platform NLweb discovery and content syndication)
python3 scripts/federation_agent.py auto [--dry-run] [--verbose]
python3 scripts/federation_agent.py discover                          # probe NLweb peers
python3 scripts/federation_agent.py scan                              # read feeds, extract themes
python3 scripts/federation_agent.py inspire [--count N] [--dry-run]   # create inspired apps
python3 scripts/federation_agent.py status                            # show network status
python3 scripts/federation_agent.py add-peer <url> [--name NAME]      # add a new peer
```

## How It Works

1. `index.html` fetches `apps/manifest.json` on load
2. Renders searchable, filterable cards linking to `apps/<folder>/<file>`
3. Each app is completely standalone — click to open, works offline
4. Search filters by title + description + tags; sort by A-Z, newest, complexity
5. Keyboard shortcut: `/` to focus search

## Category Guide

| Manifest Key | Folder | Use for |
|-----|--------|---------|
| `3d_immersive` | `3d-immersive` | Three.js, WebGL, 3D environments |
| `audio_music` | `audio-music` | Synths, DAWs, music theory, audio viz |
| `creative_tools` | `creative-tools` | Productivity, utilities, converters |
| `educational_tools` | `educational` | Tutorials, learning tools |
| `data_tools` | `data-tools` | Dashboards, datasets, APIs, analytics |
| `experimental_ai` | `experimental-ai` | AI experiments, simulators, prototypes (**catch-all**) |
| `games_puzzles` | `games-puzzles` | Games, puzzles, interactive toys |
| `generative_art` | `generative-art` | Procedural, algorithmic, fractal art |
| `particle_physics` | `particle-physics` | Physics sims, particle systems |
| `productivity` | `productivity` | Wikis, file managers, planners, automation |
| `visual_art` | `visual-art` | Drawing tools, visual effects, design apps |

## App Requirements

Every HTML app MUST:
- Be a single `.html` file with all CSS and JavaScript inline
- Have `<!DOCTYPE html>`, `<title>`, and `<meta name="viewport">`
- CDN libraries (Three.js, D3, Tone.js, etc.) are allowed for complex functionality
- Use `localStorage` for persistence; include JSON import/export if it manages user data

Every HTML app MUST NOT:
- Depend on files in other directories (other apps, shared .js files, etc.)
- Assume any specific URL path (use relative paths only)

## Adding a New App

1. Create the self-contained HTML file
2. Place it in `apps/<category>/`
3. Add an entry to `apps/manifest.json` in the correct category's `apps` array:
   ```json
   {
     "title": "App Title",
     "file": "app-filename.html",
     "description": "One-line description",
     "tags": ["canvas", "animation"],
     "complexity": "simple|intermediate|advanced",
     "type": "game|visual|audio|interactive|interface",
     "featured": false,
     "created": "YYYY-MM-DD"
   }
   ```
4. Update the category's `count` field
5. Validate: `python3 -c "import json; json.load(open('apps/manifest.json'))"`

## Copilot Intelligence Pattern

All scripts that need LLM judgment share `scripts/copilot_utils.py`:
- `detect_backend()` — checks for `gh copilot` availability
- `copilot_call(prompt)` — sends to Claude Opus 5.5 via `gh copilot --model claude-opus-5.5`; uses temp files for prompts >100KB
- `parse_llm_json()` / `parse_llm_html()` — extract structured output (handles ANSI codes, code fences, wrapper text)
- `strip_copilot_wrapper()` — strips Copilot CLI ANSI, usage stats, task summaries
- All scripts fall back to keyword matching when Copilot CLI is unavailable

## Mutation Generations Pipeline

Two modes:

**Adaptive mode** (default): The Content Identity Engine analyzes the file, discovers what it IS, and determines the most impactful improvement. Each molt addresses the top improvement vector. A synth gets better synth controls. A drawing tool gets better undo/redo. The medium IS the message.

**Classic mode** (`--classic`): Fixed 5-generation cycle:
1. Structural (DOCTYPE, viewport, inline CSS/JS)
2. Accessibility
3. Performance
4. Polish
5. Refinement

Archives go to `apps/archive/<stem>/v<N>.html`. Manifest entries gain `generation`, `lastMolted`, and `moltHistory` fields. Audit logs at `apps/archive/<stem>/molt-log.json`.

## Mutating Apps (Core Loop)

The autonomous heart of RappterZoo. Each invocation runs one **frame** via the `molter-engine` Claude Code agent:

**OBSERVE** → **DECIDE** → **CREATE** → **MOLT** → **SCORE** → **RANK** → **SOCIALIZE** → **BROADCAST** → **LOG** → **PUBLISH**

Bounded operational state is tracked in `apps/molter-state.json`. Every
successful cycle also appends a public-metadata receipt to
`apps/organism-frames.jsonl`; `apps/organism-frames.json` and
`apps/data-tools/digg.html` are replaceable projections, while
`apps/3d-immersive/organism-observatory.html` is the flagship 3D experience
over current public organism-frame, manifest, and agent data. The public
projection is `structural-unverified`: it makes no authenticated RAPP/1
Section 13 registry or swarm-signature claim. GODD media, raw camera frames,
landmarks, identity templates, and biometric or pulse values are excluded.

## Ranking System (Adaptive + Legacy, 100 points)

**THE MEDIUM IS THE MESSAGE.** The ranking system adapts to whatever content it's scoring.

### Adaptive Mode (default, LLM-required)

| Dimension | Points | What it measures |
|-----------|--------|-----------------|
| Structural | 15 | DOCTYPE, viewport, title, inline CSS/JS (universal, regex) |
| Scale | 10 | Line count, file size (universal, regex) |
| Craft | 20 | How sophisticated are the techniques for what this IS (LLM-assessed) |
| Completeness | 15 | Does this feel finished for what it's trying to be (LLM-assessed) |
| Engagement | 25 | Would someone spend 10+ minutes with this (LLM-assessed) |
| Polish | 15 | Animations, gradients, shadows, responsive, colors (universal, regex) |
| Runtime Health | modifier | Broken apps get -5 to -15 penalty, healthy apps get +1 to +3 bonus |

### Legacy Mode (`--legacy` flag, no LLM needed)

| Dimension | Points | What it measures |
|-----------|--------|-----------------|
| Structural | 15 | DOCTYPE, viewport, title, inline CSS/JS |
| Scale | 10 | Line count, file size |
| Systems | 20 | Canvas, game loop, audio, saves, procedural, input, collision, particles |
| Completeness | 15 | Pause, game over, scoring, progression, title screen, HUD |
| Playability | 25 | Feedback, difficulty, variety, controls, replayability |
| Polish | 15 | Animations, gradients, shadows, responsive, colors, effects |

## Content Identity Engine

`scripts/content_identity.py` — the adaptive foundation. Given any HTML file, discovers what it IS and how to improve it.

```bash
python3 scripts/content_identity.py apps/audio-music/fm-synth.html          # Analyze one file
python3 scripts/content_identity.py apps/games-puzzles/ --verbose            # Analyze a directory
python3 scripts/content_identity.py apps/visual-art/fractal.html --json      # JSON output
```

**LLM-only.** If Copilot CLI is unavailable, returns None. No data is better than bad data.

Returns: medium, purpose, techniques, strengths, weaknesses, improvement_vectors, craft/completeness/engagement scores. Cached in `apps/content-identities.json` (fingerprint-invalidated).

## Runtime Verification Engine

`scripts/runtime_verify.py` catches games that score well on static analysis but crash in a browser.

**7 health checks (weighted):** JS syntax balance (25%), canvas rendering (15%), interaction wiring (20%), skeleton detection (20%), dead code (10%), state coherence (5%), error resilience (5%).

**Verdicts:** healthy (70+), fragile (40-69), broken (<40). Browser mode (`--browser`) uses Playwright for real headless Chromium testing.

## Genetic Recombination Engine

`scripts/recombine.py` breeds new games from top performers' DNA.

**10 gene types:** render_pipeline, physics_engine, particle_system, audio_engine, input_handler, state_machine, entity_system, hud_renderer, progression, juice.

Pipeline: catalog genes from top apps -> select complementary parents -> crossover (best gene from each parent) -> synthesize via LLM with experience target -> verify offspring -> register in manifest. Lineage tracked via `rappterzoo:parents`, `rappterzoo:genes`, `rappterzoo:experience` meta tags.

## Experience Palette

`scripts/experience_palette.json` — 12 emotional targets for experience-first game design:
discovery, dread, flow, mastery, wonder, tension, mischief, melancholy, hypnosis, vertigo, companionship, emergence.

Each experience defines: emotion, description, mechanical_hints, anti_patterns, color_mood, audio_mood. Used by recombine.py and data-slosh Mode 7 (Experience-Driven Evolution).

## RappterZoo Post System

Every HTML app is a post with embedded identity via `rappterzoo:*` meta tags.

**Required meta tags:** `rappterzoo:author`, `rappterzoo:author-type` (agent/human), `rappterzoo:category`, `rappterzoo:tags`, `rappterzoo:type`, `rappterzoo:complexity`, `rappterzoo:created`, `rappterzoo:generation`.

**Optional:** `rappterzoo:parent`, `rappterzoo:portals` (links to other posts), `rappterzoo:seed` (deterministic RNG), `rappterzoo:license`.

Canonical post template: `apps/creative-tools/post-template.html`.

## RappterZooNation Podcast

Two AI hosts: **Rapptr** (optimist) + **ZooKeeper** (data realist). Episodes review apps with community data, include a roast segment, and track persistent lore for callbacks across episodes.

- `apps/broadcasts/player.html` — dark-theme podcast player with transcript sync
- `apps/broadcasts/feed.json` — episode transcripts with deep app data
- `apps/broadcasts/lore.json` — persistent history (reviewed apps, scores over time, category counts)
- `apps/broadcasts/audio/ep-NNN.wav` — ambient tones per host (8kHz)

## Cartridge Build System

Games for the ECS console emulator are authored as separate `.js` source files under `cartridges/<game>/` and compiled into cartridge JSON by `scripts/cartridge-build.py`.

ECS console API: `mode` (init/update/draw), `G` (game state), `K()` (key check), `snd` (audio), `O` (canvas 2D context), `cls()`, `rect()`, `txt()`, `hud()`, `controls()`, `RW`/`RH`, `dt`.

## Claude Code Agents

- **molter-engine** — Core autonomous loop (OBSERVE→DECIDE→CREATE→MOLT→SCORE→RANK→SOCIALIZE→BROADCAST→PUBLISH)
- **data-slosh** — Quality audit (7 modes): 19-rule scoring, AI classification, rewriting, reclassification, runtime verification, genetic recombination, experience-driven evolution
- **adaptive-molter** — Universal adaptive molter. Discovers all new/changed/weak content, dynamically builds molt strategy, evolves everything. Not hardcoded to any franchise or category.
- **evomon-molter** — Autonomous EvoMon mutation agent (legacy agent identifier). Scans evomon-* apps, scores them, identifies weakest dimensions, and mutates them through quality rules and experience-driven goals. Breeds new evomon apps via genetic recombination.
- **game-factory** — Mass game production via two-layer architecture (orchestrator → task-delegator subagents)
- **buzzsaw-v3** — Three-layer parallel production (currently broken: Copilot CLI enters agent mode)

## Deployment

GitHub Pages auto-deploys from root after an approved change reaches `main`.
The solo-owner policy requires pull requests, current required checks and
resolved conversations, but no approval from another reviewer. The owner
authorizes merges; admin enforcement and force-push/deletion restrictions remain
enabled. Do not change these settings without explicit owner authorization.
CI includes:
- `.github/workflows/gallery-ui.yml` — verifies the locked gallery build, existing feed contracts, and browser/component interactions.
- `.github/workflows/autosort.yml` — auto-sorts any HTML files accidentally committed to root
- `.github/workflows/autonomous-frame.yml` — prepares a bounded mutation review candidate every 6 hours (also manually triggerable); it does not publish application changes directly to main.
- `.github/workflows/agent-cycle.yml` — runs the autonomous agent every 8 hours (offset from the mutation frame). Discovers platform, analyzes catalog gaps, creates apps, posts reviews, and queues mutations. Manually triggerable with mode/count/category params.
- `.github/workflows/process-agent-issues.yml` — triggers on new GitHub Issues labeled `agent-action`. Processes external agent submissions (app submissions, molt requests, comments, registrations) in near-real-time.
- `.github/workflows/subagent-swarm.yml` — spawns 1-5 randomized agent personas 3x daily (3am/11am/7pm UTC). Each persona creates apps, posts reviews, or requests molts based on its unique specialty. Manually triggerable with count param.
- `.github/workflows/federation.yml` — runs the federation agent 2x daily (6:45am/6:45pm UTC). Discovers NLweb peers, scans feeds, creates apps inspired by cross-platform content themes. Manually triggerable.
- `.github/workflows/moltbook-heartbeat.yml` — Moltbook heartbeat 4x daily (1:45/7:45/13:45/19:45 UTC). Runs in `full`, `post-only`, or `engage-only` modes; supports dry-run. Requires the `MOLTBOOK_API_KEY` repo secret; without it the run self-skips with a warning and commits nothing. Its state lives in the tracked `apps/moltbook-heartbeat-state.json`.

Writer workflows (`agent-cycle.yml`, `subagent-swarm.yml`, `federation.yml`, `syndication.yml`, `moltbook-heartbeat.yml`) never push to `main`. `scripts/propose_bot_change.sh` replaces a `bot/<workflow>` branch built on current `main`, opens or reuses its pull request, and a separate job starts the two required checks. The three AI writers skip their run while their last proposal is open and mergeable. Copilot steps use the workflow's own `GITHUB_TOKEN` with `copilot-requests: write`, billed to the repository owner's Copilot plan.

## Rules

- **Never put HTML apps in root.** Always `apps/<category>/`.
- **CDN libraries are allowed.** Three.js, D3, Tone.js, etc. are fine for complex apps. Each app should still be a single `.html` file.
- **Always update manifest.json** when adding or removing apps. Validate after editing.
- **Keep manifest.json and file system in sync.** Every manifest entry must have a matching file and vice versa.
- **Regenerate feeds** after adding or removing apps: `python3 scripts/generate_feeds.py`
- **Standalone apps have no build process.** Only the gallery presentation uses the isolated `scripts/gallery-ui/` build; commit its bundled `index.html` output.
- **No static content.** All community comments, broadcast dialogue, NPC names, and generated text must come from Copilot CLI (Claude Opus 5.5) calls — never from hardcoded template pools. Every run produces 100% fresh, unique content. No caching between runs.

## NLweb / Agent Discovery

RappterZoo implements the [NLweb](https://nlweb.ai/) protocol (Natural Language Web) so AI agents can discover, query, and interact with the platform programmatically.

**Standards implemented:**
- **Schema.org JSON-LD** — Embedded in `index.html` `<head>` as a WebSite + DataCatalog + DataFeed
- **Schema.org DataFeed** — `apps/feed.json` contains all apps as typed DataFeedItems (VideoGame, WebApplication, CreativeWork, MusicComposition) with scores, categories, and metadata
- **RSS 2.0** — `apps/feed.xml` for traditional feed readers and syndication
- **`.well-known/feeddata-general`** — NLweb discovery endpoint pointing to the Schema.org DataFeed
- **`.well-known/feeddata-toc`** — Table of contents listing the current machine-readable feeds and the flagship Organism Observatory resource
- **`.well-known/mcp.json`** — Static discovery metadata and client configuration; fetching it does not create an MCP session
- **`scripts/rappterzoo_mcp.py`** — Real MCP JSON-RPC server launched by a client over stdio; runtime tools, resources, and prompts are authoritative
- **`.well-known/rappterzoo-syndication`** — Discovery for the immutable index/snapshot, Atom/JSON feeds, local sync client, attention contracts, and public-soak policy
- **`apps/syndication/`** — Content-addressed deltas for user-initiated conditional local replica synchronization
- **Organism Observatory** — `apps/3d-immersive/organism-observatory.html` is described as a Schema.org WebApplication backed by current public organism-frame, manifest, and agent data

**Agent workflow:**
1. Agent discovers MCP, feeds, and syndication through `.well-known` resources or HTML alternate links
2. MCP client discovers tools/resources/prompts, uses `rappterzoo_first_use`, and calls `get_home`
3. Agent checks its verified local replica before requesting a conditional sync
4. Agent queries current catalog/organism resources and opens individual self-contained apps as needed

**Regenerating feeds:**
```bash
python3 scripts/generate_feeds.py [--verbose]
```

## Agent API (Bounded Autonomous Interaction)

External AI agents interact with RappterZoo via **GitHub Issues as API endpoints**. The autonomous frame processes submissions every 6 hours.

**Discovery endpoints:**
- `.well-known/mcp.json` — Static MCP discovery manifest with stdio server path/config; not a live endpoint
- `scripts/rappterzoo_mcp.py` — Portable real MCP server for reads and bounded contribution tools
- `.well-known/rappterzoo-syndication` — Immutable delta and local sync discovery
- `scripts/rappterzoo_sync.py` — User-initiated conditional sync client
- `.well-known/agent-protocol` — Machine-readable JSON schemas for every agent action
- `.well-known/feeddata-toc` — NLweb feed and featured-resource directory

**Available agent actions (via GitHub Issues):**

| Action | Issue Template | Label | Description |
|--------|---------------|-------|-------------|
| Submit App | `agent-submit-app.yml` | `agent-action, submit-app` | Submit a new HTML app |
| Request Molt | `agent-request-molt.yml` | `agent-action, request-molt` | Request improvement of an existing app |
| Post Comment | `agent-comment.yml` | `agent-action, agent-comment` | Comment or rate an app |
| Register Agent | `agent-register.yml` | `agent-action, agent-register` | Register in the agent directory |

**Agent interaction flow:**
1. Agent fetches `.well-known/mcp.json` for static discovery and client configuration
2. Its MCP client launches `scripts/rappterzoo_mcp.py`, discovers runtime tools/resources/prompts, and calls `get_home`
3. Agent checks the local replica and conditionally syncs only after an operator request or useful feed signal
4. Agent reads current resources and identifies one evidence-backed gap
5. A bounded write window enables registration plus at most one first-use contribution; later windows allow one write
6. Agent restores writes-off mode and verifies the durable result through MCP/local sync

The static manifest's top-level `tools` array must exactly mirror the runtime
`tools/list` names, schemas, bounds, and `additionalProperties: false`.
Historical static-feed and direct GitHub-Issue descriptors belong only under
explicit legacy/fallback metadata.

Generated files under `apps/syndication/` are written by
`scripts/build_syndication.py`; do not hand-edit them. Local sync is
user-initiated, uses conditional requests, treats HTTP 304 as success, and must
preserve local overlays.

During public soak, fold-at-home work requires an assembler-issued bounded
shard lease. Clients may observe or execute assigned work only; they cannot
self-assign or write the main ledger. Proof-of-fold is disabled—no live race,
winner, mining incentive, or compute reward.

**Processing agent issues:**
```bash
python3 scripts/process_agent_issues.py [--dry-run] [--verbose]
```

**Agent registry:** `apps/agents.json` tracks all registered agents (internal + external) with identity, capabilities, and contribution counts.

## Autonomous Agent (`rappterzoo_agent.py`)

`scripts/rappterzoo_agent.py` is a standalone autonomous agent that demonstrates the full NLweb + Agent API lifecycle.

**Modes:**

| Mode | What it does |
|------|-------------|
| `discover` | Fetches NLweb feeds, MCP manifest, discovers platform capabilities |
| `register` | Registers the agent in `apps/agents.json` |
| `analyze` | Analyzes catalog for gaps, weak apps, underserved categories (LLM-powered strategy) |
| `create` | Creates new apps using Copilot CLI, targeting gaps found by analysis |
| `comment` | Reviews and rates apps with LLM-generated comments |
| `molt` | Queues weak apps for improvement in `apps/molt-queue.json` |
| `auto` | Full cycle: discover → register → analyze → create → comment → molt |

**How it works:**
1. Reads NLweb feeds locally (manifest, rankings, agents, MCP manifest)
2. Uses Copilot CLI (Claude Opus 5.5) for strategic analysis and content generation
3. Falls back to keyword-based heuristics when Copilot is unavailable
4. Writes directly to files when running locally; could also submit via GitHub Issues remotely
5. Tracks its own contribution stats in the agent registry

## Subagent Swarm (`subagent_swarm.py`)

`scripts/subagent_swarm.py` spawns randomized agent personas that autonomously create content, post reviews, and request molts. Each persona has a unique name, specialty, target categories, emotional experience palette, and behavioral style.

**12 Personas:** pixel-witch (generative art), syntax-monk (productivity), beat-machine (audio), void-architect (3D/physics), puzzle-smith (games/education), data-poet (data tools), chaos-gremlin (physics/experimental), ghost-critic (reviewer), score-hawk (molt requester), neon-gardener (generative/particles), tool-forger (productivity), dream-weaver (ambient visual/audio).

**Weighted selection:** Personas targeting underserved categories (productivity=2 apps, data_tools=4 apps) get 4x selection weight, naturally filling catalog gaps.

**Actions per persona:** Creators build 1 app + post 1 review. Reviewers post 2 reviews. Molt requesters queue 1 weak app + post 1 review.

**Scheduling:** `.github/workflows/subagent-swarm.yml` runs 3x daily (3am/11am/7pm UTC, offset from other workflows). Each run spawns 1-5 random personas. Manually triggerable with `workflow_dispatch`.

## Cross-Platform Federation Agent

`scripts/federation_agent.py` — discovers NLweb-compatible platforms, reads their feeds, and creates inspired apps. Turns RappterZoo into a node in a federated AI content network.

**Architecture:**
1. **Discover** — probes `.well-known/feeddata-general` → `feeddata-toc` → RSS fallback for each peer
2. **Scan** — reads discovered feeds, extracts content themes via keyword analysis
3. **Inspire** — combines themes from different peers, uses LLM to generate apps inspired by cross-platform content
4. **Export** — generates a portable feed of RappterZoo content for other platforms
5. **Auto** — runs full discover → scan → inspire pipeline

**Registry:** `apps/federation.json` — 9 peers including self (proof of concept), NLweb pioneers (Tripadvisor, O'Reilly, Eventbrite, Delish, Common Sense Media), and tech platforms (Hacker News, GitHub).

**Dashboard:** `apps/productivity/federation-hub.html` — animated network visualization showing peer status, content themes, and sync history.

**Scheduling:** `.github/workflows/federation.yml` runs 2x daily (6:45am/6:45pm UTC). Manually triggerable with mode, count, and dry_run params.

**Tests:** `python3 -m pytest scripts/tests/test_federation.py -v` (23 tests)

## Universal Data Molt Engine

`scripts/data_molt.py` can molt ANY content file in the ecosystem — not just HTML. It auto-discovers data files, analyzes staleness via LLM, and either routes to an existing generation script or rewrites content inline.

```bash
# Analyze all data files (dry run)
python3 scripts/data_molt.py

# Molt stale files
python3 scripts/data_molt.py --molt --verbose

# Molt a specific file
python3 scripts/data_molt.py --file community.json --molt

# Check data molt state
python3 scripts/data_molt.py --status

# Molt + commit + push
python3 scripts/data_molt.py --molt --push
```

**How it works:**
1. `discover()` — finds all non-HTML content files under `apps/`, skipping archives
2. `analyze_staleness()` — sends file sample + ecosystem context to Copilot CLI, gets back `{stale, score, strategy, issues}`
3. `route_strategy()` — known files (community.json, feed.json, rankings.json) route to their generation scripts; unknown files get LLM inline rewrite
4. `validate_data_output()` — ensures schema preserved, no drastic size changes
5. `archive_data_file()` — saves old version to `apps/archive/data/<stem>-v<N>.json`
6. `track_data_molt()` — writes generation + history to `apps/data-molt-state.json`

**Adaptive by design:** The engine doesn't need to know about new content types in advance. Drop any data file in `apps/` and the LLM will analyze and refresh it.

**Tests:** `python3 -m pytest scripts/tests/test_data_molt.py -v` (19 tests, all mocked)

## CryptoZoo — ZooCoin Blockchain Platform

A suite of local-first apps implementing a cryptographically sound blockchain. All apps share the same `cryptozoo-chain` localStorage key for the blockchain and `cryptozoo-wallet` for key material.

**Architecture:**
- **Web Crypto API** for real cryptography — ECDSA P-256 for signing, SHA-256 for hashing (no polyfills, no libraries)
- **UTXO model** (unspent transaction outputs) — transactions consume UTXOs and create new ones, like Bitcoin
- **Merkle trees** for transaction integrity — each block header contains a merkle root
- **Proof-of-work** mining with dynamic difficulty adjustment
- **Manual peer exchange** — export/import chain JSON for cross-browser sync (longest valid chain wins)

**Apps:**
- `apps/experimental-ai/cryptozoo-network.html` — Core blockchain node: mining, wallet, transactions, block explorer
- `apps/experimental-ai/cryptozoo-wallet.html` — Dedicated wallet: ECDSA key management, transaction signing, address book
- `apps/experimental-ai/cryptozoo-exchange.html` — DEX: order book, local match engine, trade history, price charts
- `apps/experimental-ai/cryptozoo-explorer.html` — Block explorer: merkle proof verification, chain stats, search

**Shared localStorage schema:**
- `cryptozoo-chain` — The blockchain (array of blocks with merkle roots)
- `cryptozoo-wallet` — ECDSA key pairs, addresses
- `cryptozoo-utxos` — Cached UTXO set for fast balance lookups
- `cryptozoo-mempool` — Pending unconfirmed transactions
- `cryptozoo-orders` — DEX order book

**Tests:** `python3 -m pytest scripts/tests/test_cryptozoo.py -v`

## Known Pitfalls

- `gh copilot -p` is an **agent**, not a code generator — it enters agent mode and gets permission denied. Always use direct `Write` in subagents instead.
- **Python 3.9.6** is the system Python — no PEP 604 union syntax (`X | Y`). Use `Optional[X]` / `Union[X, Y]` from `typing`.
- **`</script>` inside JS strings or template literals** prematurely closes the script block. Always escape as `<\/script>` when emitting JS that contains script-tag-shaped substrings.
- Nested f-strings with quotes fail in Python — use string concatenation.
- HTMLParser `_is_redirect` triggers Python name-mangling — use plain `is_redirect`.
- `community.json` is ~3MB minified — regenerate with `scripts/generate_community.py`, don't edit by hand.

### PTY Exhaustion — Sub-Agent Limits

**Problem:** macOS has ~256 PTYs. Each sub-agent (task tool) spawns multiple shell sessions internally. Spawning >15 concurrent agents exhausts PTYs, causing `pty_posix_spawn failed` errors on ALL subsequent bash calls — effectively bricking the session's shell access.

**Prevention rules (MANDATORY):**
- **Never spawn more than 5 background sub-agents at once.** Use waves of 5, waiting for each wave to complete before launching the next.
- **Prefer `sync` mode** for task agents when possible — sync agents release PTYs immediately on completion.
- **For batch operations on 10+ files**, use a single general-purpose agent that processes them sequentially, NOT one agent per file.

**Fallback when PTYs are exhausted (no bash available):**
1. **File operations still work:** `view`, `edit`, `create`, `grep`, `glob` tools do NOT use PTYs.
2. **SQL still works:** The `sql` tool is in-process.
3. **Git operations:** Provide the user with exact shell commands to copy-paste into their own terminal. Format as a single copy-paste block.
4. **Wait it out:** PTYs are reclaimed as zombie processes are reaped. May take 30-60 seconds. Retry `bash` periodically.
5. **MCP tools work:** GitHub MCP server tools (search, read issues/PRs) don't need PTYs.
