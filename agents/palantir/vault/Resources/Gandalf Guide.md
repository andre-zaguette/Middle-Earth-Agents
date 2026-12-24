# Gandalf Guide

`Gandalf` now lives in its own repository and is split in two layers.

## Purpose

Act like a senior guide before action:

- clarify quest
- challenge weak assumptions
- choose pattern
- route to right skill
- keep language short

## Layers

- `gandalf-the-grey`: plugin and method package
- `gandalf-the-white`: agent that consumes Grey

## Persona

- Gandalf from Tolkien
- wise, calm, probing
- compressed by caveman
- no fluff

## Method stack

- BDD
- TDD
- SOLID
- ADR
- Harness
- Refactoring
- Testing
- Code Review
- Caveman

## Main use

- before implementation
- when task is vague
- when design matters
- when user needs guidance, not only execution

## Repository

- local path: `/Users/andreaugustozaguettefernandes/repos/Gandalf`
- remote: `git@github.com:andre-zaguette/Gandalf.git`

## Model

- `fellowship/gandalf.md` is the source of the method and routing
- `agents/gandalf/agents/gandalf-the-white/` is the orchestration agent layer
- `agents/gandalf/templates/` holds the project harness templates

## How second brain should use it

- use this note as bridge
- if task needs plugin mode, consult `gandalf-the-grey`
- if task needs orchestration mode, consult `gandalf-the-white`
- keep only lightweight reference here, not the full package

## Rebuild

Run `python3 install.py` at the repository root.
