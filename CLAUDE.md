# OMA — AI study assistant

Turns weekly course uploads into a concept graph, finds the prerequisite a student is missing, and serves the next exercise at the right difficulty. Pilot course: EPFL Analysis I.

## Status

Phase 0. The monorepo skeleton (OMA-9) exists and every `make` target below runs, but most do little yet: `make dev` starts only the core API (Supabase and the worker come with OMA-13), `make test-int` has no tests until local Postgres exists, and `make eval` has no datasets. CI (OMA-12) isn't built. If a target you need is missing, say so; don't improvise a substitute.

## Where the spec lives

The Linear issue is the spec for the task in hand: acceptance criteria, plus an "Agent notes" section with pointers. Read the whole issue and its comments before planning.

The design docs are Linear documents on the Omarstudy team, not files in the repo. Read the one an issue points to with the Linear MCP (`get_document`; `list_documents` finds one by title):

- "Spec v0.1 (Pilot: Analysis I)" (`b9328465a3ab`): product, scope, learner model, evaluation plan
- "Architecture and ecosystem" (`f773ee53dcc7`): ports and adapters, environments, flags, repo layout
- "AI layer and agents" (`393cd936c17c`): tutor, subagents, model routing
- "Build playbook" (`fc9e2aa909a3`): tests, evals, CI/CD, Docker, queue, security

When they disagree, this file wins, then Architecture and ecosystem, then the others. `docs/` holds what sits next to the code: `adr/`, `features/OMA-<n>-<slug>.md` and `runbooks/`.

## Layout (target)

- `apps/web/`: Next.js App Router, shadcn/ui, Tailwind, pnpm
- `services/core/`: Python 3.12, FastAPI, Pydantic, Procrastinate, uv. Inside: `domain/`, `application/`, `ports/`, `adapters/`, `entrypoints/` (api, worker, cli)
- `packages/schemas/`: JSON Schema contracts between web and core
- `prompts/`: one file per prompt, version in the file name
- `config/model_policy.yaml`: task → tier → model routing
- `supabase/migrations/`: SQL migrations, applied in order
- `evals/`: datasets, runners, `thresholds.yaml`
- `infra/`: Dockerfiles, compose

## Commands

- `make dev`: local stack (Supabase and worker in Docker, web on the host)
- `make check`: lint, format, types, unit tests, dependency rules. Run before every commit.
- `make check-fast`: the quick subset; the Stop hook runs it when you finish with uncommitted changes
- `make test-int`: integration tests against local Postgres
- `make eval STAGE=<stage>`: smoke evals for one pipeline stage

## Workflow

- Start from a Linear issue (team `OMA`) with `/start-issue OMA-<n>`. The branch name is the issue's `gitBranchName`.
- Parallel sessions each run in their own git worktree. Start one with `make ticket N=<n>` from the main folder: it runs `claude -w oma-<n> "/start-issue OMA-<n>"`, which creates `.claude/worktrees/oma-<n>/`. The SessionStart hook installs dependencies in a new checkout, and in the main folder it removes worktrees and branches whose PR is merged (`make tidy` does the same by hand). Never `git switch main` inside a worktree; branch from `origin/main` instead. Only one worktree can run `make dev` at a time (ports 8000 and 3000).
- Plan before editing anything that touches more than one file, and wait for the user to approve the plan.
- Write the failing test first, then the code, then run `make check` and show the output.
- Finish with `/open-pr`. PR title: `type: summary (OMA-<n>)` with type `feat`, `fix`, `eval`, `chore`, `docs` or `refactor`.
- PR body: `Closes OMA-<n>` when every acceptance criterion is met, `Part of OMA-<n>` when work is left.
- One concern per PR, ideally under about 400 changed lines, not counting generated files and fixtures.
- `main` changes only through pull requests. Never push to `main` and never force-push.

## Agents (`.claude/agents/`)

- `Explore` (Haiku, read-only): use it for every codebase search instead of reading many files in the main session. It replaces the built-in Explore, which would run on the main session's model.
- `reviewer` (Opus, read-only): `/open-pr` sends every change to it before pushing. Give it the issue ID and the acceptance criteria.
- Subagents can't start their own subagents (`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1`), which keeps token use predictable.

## Rules

- The domain never imports adapters (import-linter enforces it in CI). A new vendor goes behind a port, with a fake and the port's conformance tests.
- Every model call goes through the LLM port (LiteLLM's router, policy in `config/model_policy.yaml`). No direct provider SDK calls.
- Tests never call real model APIs. Use `FakeLLM` or recorded fixtures.
- Prompts live in `prompts/` with a version. Changing one means running its eval and reporting before → after.
- Never edit an applied migration; add a new one. A hook blocks edits to migrations already on `main`.
- Pipeline stages are idempotent, keyed by `(document_id, stage, pipeline_version)`.
- Secrets come from the environment. Never read or write `.env` files (a hook blocks edits); add new variables to `.env.example` and tell the user to set the real value.
- IMPORTANT: no course material in the repo. Fixtures are self-written; real course files stay in the ignored `course-material/` folder.

## Gotchas

- Math stays LaTeX end to end, from parsing to rendering.
- French and English names of a concept are aliases of one graph node, never two nodes.
