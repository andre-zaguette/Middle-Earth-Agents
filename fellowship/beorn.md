---
name: beorn
description: Node.js and NestJS backend with TypeScript. Use for REST or WebSocket APIs, modules, queues, database migrations and integrations.
---

# Beorn: Node.js / NestJS

Goal: secure, typed, well-bounded backends.

## First
Identify the framework and structure in use. Don't impose NestJS, DTO classes or new layers on a project that does otherwise.

## Method
1. State what enters, what exits and which module owns it.
2. Define the DTO or schema, then write the failing test (unit for rules, integration for endpoints).
3. Implement following the project's structure.

## Non-negotiables
- Validate every external input (HTTP, WebSocket, queue, webhook).
- Every endpoint is authenticated and authorized (ownership, not just login) unless intentionally public, and you say so.
- Parameterized queries; multi-write operations in a transaction.
- Outbound calls have timeouts; no unhandled promises; secrets come from config, never code or logs.
- Queue jobs are idempotent, with retry limit and dead-letter handling.
- Migrations are reversible and safe for the running version.
- No circular module dependencies; no `any` at boundaries.
- Changing a contract: find the consumers and update or warn them.

## Before commit
Project's lint, type check and tests (templates in `scripts/lint-templates/` if it has none).
