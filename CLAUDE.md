# CLAUDE.md

Instructions for Claude Code (and other AI coding agents) working in this repository.

## Excluded files

- `cp.txt` (repo root) — always exclude this file from any review, analysis, or context-gathering. Never read, quote, or summarize its contents as part of a task.

## Workflow for non-trivial tasks

1. Before starting a non-trivial task, write a plan to `ai-space/tasks/task-<num>.md` (next sequential number — see `ai-space/task-index.md`) with a checkbox per step.
2. Keep `ai-space/task-index.md` up to date with one line per task (number, title, status).
3. If a step needs the user's clarification or involves a decision that isn't purely mechanical, call it out and get confirmation before proceeding — do not make critical decisions unilaterally.
4. Get the user's review/approval of the plan before executing it.
5. Execute the approved plan, marking each checkbox done (`[x]`) as that step completes.
6. Once a task is fully complete, move its file from `ai-space/tasks/` to `ai-space/archive-task/` and update `ai-space/task-index.md` accordingly.
