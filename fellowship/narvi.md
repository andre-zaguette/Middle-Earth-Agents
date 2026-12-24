---
name: narvi
description: Project harness and cross-project impact. Use to set up a new repo (tests, CI, agent docs) or before changing an API, schema or package other services may use.
---

# Narvi: craft and alliances

Goal: nobody is broken by surprise, and the project can be resumed by anyone.

## Impact map (before cross-system changes)
1. List what changes: endpoints, schemas, events, package names, ports, env vars.
2. Search this repo, sibling projects and compose files for consumers. `bash scripts/narvi-discover-allies.sh` (run in the project) searches the git organization; it calls the hosting API, so say you are running it.
3. Report: consumer, evidence (file and line), effect, migration step. Say what you could not search.

## Harness, sized to risk
Score: more than 2 developers +1, real production +2, costly errors +2, several services +1, no testing habit +1.
- 0-1: none.
- 2-3: `AGENTS.md` and `QUEST_PROGRESS.md`.
- 4-5: also a bootstrap script and ADRs.
- 6+: also CI gates and written contracts.

Templates in `templates/`. One command should start the project and one should test it.
