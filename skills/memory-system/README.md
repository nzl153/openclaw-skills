# Memory System

<p align="center">
  <img src="https://img.shields.io/github/stars/nzl153/openclaw-skills?style=flat-square">
  <img src="https://img.shields.io/github/license/nzl153/openclaw-skills?style=flat-square">
  <img src="https://img.shields.io/badge/OpenClaw-Skill-blue?style=flat-square">
</p>

A 10-layer persistent memory system for AI agents, built on markdown files and lightweight data structures.

## Architecture

```
┌─────────────────────────────────────────────────────┐
│                  Memory System                       │
├──────────┬──────────┬──────────┬────────────────────┤
│  L1-L2   │  L3-L4   │  L5-L6   │  L7-L10             │
│  Diary   │  Facts   │  Search  │  Maintenance         │
│  & Long  │  & Graph │  & Index │  & Self-Check        │
│  Term    │          │          │                      │
└──────────┴──────────┴──────────┴────────────────────┘
```

The system operates in **3 planes**:

### 1. Storage Plane (L1-L4)

**L1 · Diary** — Append-only daily markdown files. Each session writes entries with timestamps and optional tags. Human-readable, grep-friendly, version-controllable.

**L2 · Long-term Memory** — Manually or automatically promoted from diaries. Contains rules, lessons, and user preferences that persist across context resets.

**L3 · Structured Facts** — A lightweight key-value store (`memory.json`) with per-entry TTL. Used for user info, project config, and quick lookups. Expired entries are purged daily.

**L4 · Entity-Relation Graph** — A junction table tracking relationships between entities (people, projects, concepts). Each edge carries:
- A **temperature** badge: 🔥 (touched today), 💧 (this week), 🧊 (14d+ stale)
- A **last-updated** timestamp for pruning

Stale edges (45d+ untouched) are automatically removed.

### 2. Retrieval Plane (L5-L6)

**L5 · Session Index** — A curated list of session summaries, one per conversation. Enables cross-session keyword search without parsing raw trajectory files.

**L6 · Full-Text Search** — SQLite FTS index over all diary files. Supports real-time incremental updates and scheduled full rebuilds.

**Retrieval strategy (4-layer fallback):**
```
Session Index → FTS → Graph Context → File Grep
  10ms          50ms      100ms          500ms+
  precise       fuzzy    associative     exhaustive
```

### 3. Operations Plane (L7-L10)

**L7 · Daily Snapshot** — Auto-generated morning brief: today's focus, hot topics, upcoming deadlines, user status.

**L8 · Reflection Logs** — Periodic self-analysis. Extracts success patterns and failure modes from recent sessions. Written to structured markdown files.

**L9 · Correction History** — A living document of user corrections. Prevents the agent from repeating the same mistakes across sessions.

**L10 · Capability Registry** — A startup-time check that verifies every registered tool is actually available. If a tool is down (e.g., GPU offline, API expired), the agent knows before it tries to use it.

## Use Cases

**Cross-session continuity** — The agent remembers who you are, what you're working on, and what decisions were made last time.

**Knowledge accumulation** — Facts discovered in one session are available in the next, without manual re-entry.

**Self-improvement** — Corrections and mistakes are logged and analyzed. The agent gets better over time.

**Debugging** — Full-text search across months of interaction history. Find that one conversation about X from three weeks ago in seconds.

## Installation

```bash
git clone https://github.com/nzl153/openclaw-skills.git
cd openclaw-skills/skills/memory-system
chmod +x scripts/*.py
sudo ln -s $(pwd)/scripts/*.py /usr/local/bin/
mkdir -p ~/.claw memory
```

## Quick Start

```bash
# Record a fact
remember "User prefers dark mode" --perm

# Log a note
remember "Fixed the memory leak in serialize()"

# Search
search "memory leak"

# Check tools
cap_check
```

## Command Reference

| Command | Layer | Function |
|---------|-------|----------|
| `remember` | L1+L3+L6 | Write to diary, facts, and FTS index |
| `search` | L5+L6+L4 | Multi-layer keyword search |
| `cap_check` | L10 | Startup tool verification |
| `memory_tool` | L3 | Structured fact CRUD |
| `session_index` | L5 | Session history management |
| `graph` | L4 | Entity relation queries |
| `cleanup_graph` | L4 | Stale relation pruning |

## Scheduled Maintenance

```cron
30 23 * * *  extract_relations    # L1 → L4  (diary to graph)
35 23 * * *  extract_wisdom       # L1 → L2  (diary to long-term)
0  5  * * *  cleanup_memory       # L3 TTL  (expired facts)
30 4  * * *  fts_index init       # L6       (rebuild FTS)
0  6  * * *  gen_active_context   # L7       (daily snapshot)
```

## Technical Notes

- All data is stored as plain markdown or JSON. No databases, no cloud services, no vendor lock-in.
- The system is designed for OpenClaw agents but works with any AI framework that supports shell commands.
- FTS backend is SQLite — fast, portable, zero configuration.

## License

MIT
