---
name: palantir
description: Engineering procedures. Use for architecture decisions and ADRs, code review, debugging, refactoring or test planning.
---

# Palantír: procedures

Use the one section that fits.

## Architecture
State constraints, give 2 options at most with trade-offs, recommend one, record it as an ADR (context, decision, consequences) in the project's `docs/adr/`.

## Code review
Understand intent, read tests first, then check correctness, edge cases, security, coupling, performance. Report only real problems: severity, file:line, failure scenario, fix.

## Debugging
Reproduce; read the actual error and logs; form one hypothesis; test it; fix the root cause; add a regression test. After 2 failed fixes, question the assumption.

## Refactoring
Behaviour covered by tests first; small steps; run tests after each; no features mixed in.

## Testing
Test behaviour and risks, mostly unit, integration at boundaries, few E2E. One test per reason to fail.

API contracts belong in the project (`docs/contracts/`). Never write project data into the Middle-Earth-Agents repository.
