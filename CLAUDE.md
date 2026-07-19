# CLAUDE.md

Guidance for Claude Code (and any AI coding agent) working in the **Rhumb** repository.

Rhumb is an open-core flight-routing / operational flight-planning engine. See
`docs/airline-routing-oss-pitch.md` for the product thesis and positioning.

---

## Feature development is spec-driven (OpenSpec)

**All non-trivial feature work in this repo goes through [OpenSpec](https://openspec.dev)
first.** OpenSpec is our lightweight spec-driven framework: we write and agree on a
change proposal (the *what* and *why*) and its spec deltas *before* writing code. Specs
are living, version-controlled documentation that live alongside the code in
`openspec/`.

This is the standard. Do not jump straight to implementation for anything that adds,
removes, or changes a capability's behavior.

### When OpenSpec is required vs. optional

**Required — start with a change proposal** when the work:
- adds a new capability or user-facing behavior,
- changes or removes existing behavior (including breaking changes),
- affects an architectural decision, public API, data format, or contract,
- is large enough that a reviewer would want to see the plan before the diff.

**Optional — skip straight to a PR** for:
- typo/comment/docs-only fixes, formatting, dependency bumps,
- obvious bug fixes that restore already-specified behavior (no spec change),
- throwaway spikes (but fold the learnings back into a proposal before merging).

When in doubt, propose. A proposal is cheap and catches misalignment early.

---

## The workflow

```
explore  →  propose  →  (review)  →  apply  →  archive
```

Slash commands (Claude Code) and the equivalent CLI steps:

| Step | Slash command | What it does |
|------|---------------|--------------|
| **Explore** | `/opsx:explore` | Collaborative discovery before committing to a plan. Optional but recommended for fuzzy work. |
| **Propose** | `/opsx:propose "<idea>"` | Scaffolds a change under `openspec/changes/<name>/` and generates its artifacts: `proposal.md`, `design.md`, `tasks.md`, and spec deltas. |
| **Review** | — | A human reviews the proposal + spec deltas. **Do not implement until the plan is agreed.** |
| **Apply** | `/opsx:apply` | Work through `tasks.md`, writing the actual code **and its tests**. Check off tasks as you go. |
| **Archive** | `/opsx:archive` | Fold the accepted spec deltas into `openspec/specs/` and move the change to `openspec/changes/archive/`. Run after the change is merged/complete. |

### Expectations for the agent

1. **Propose before you code.** For required work, create the change and let the human
   review `proposal.md` + the spec deltas before touching implementation files.
2. **One change = one coherent capability.** Keep proposals focused. Split unrelated work
   into separate changes.
3. **Keep the spec the source of truth.** If requirements shift mid-implementation,
   update the change's spec delta — don't silently diverge from it.
4. **Follow the generated artifacts.** Read `design.md` and work through `tasks.md` in
   order during `/opsx:apply`; check tasks off as completed.
5. **Write tests as part of the work — not after.** Every capability's `tasks.md` MUST
   include a tests task group, and each spec scenario SHALL have at least one corresponding
   test. A change is not "applied" until its tests are written and passing. See **Testing &
   coverage** below.
6. **Validate before hand-off.** Run `openspec validate <change>` (or `--all`) *and* the test
   suite (`pytest`), and fix any errors before asking for review or merging.
7. **Archive when done.** After a change ships, run `/opsx:archive` so `openspec/specs/`
   reflects reality and the `changes/` dir stays clean.

---

## Branching & version control

**While the project is early and greenfield, commit and push directly to `main`.** No feature
branches, no pull requests are required — the priority is momentum, and there are no external
contributors or released consumers to protect yet. CI still runs on every push to `main`
(tests + coverage gate + locked-deps check), so the gates are enforced regardless.

Each OpenSpec change should still be its own coherent commit (or small set of commits) with a
descriptive message, so history stays readable. Revisit this policy — moving to
branch-per-change + PR review — once the project stabilizes, ships a release, or takes on
outside contributors.

---

## Testing & coverage

Tests are a first-class, enforced part of the flow — not an afterthought.

- **Specs drive tests.** Each `#### Scenario` in a capability's spec is a test case. When you
  apply a change, write a test for every scenario, plus edge cases and (where relevant)
  reference-value checks.
- **Framework:** `pytest`, with tests under `tests/` mirroring the package layout.
- **Coverage gate (enforced):** coverage runs automatically on every `pytest` invocation and
  **fails the run below 90%** (`--cov-fail-under=90` in `pyproject.toml`). This is a hard
  floor, not a target — keep new code at or near 100%; the floor exists so regressions can't
  slip in. Do not lower the threshold to make a change pass; add the missing tests instead.
- **CI enforces it too.** `.github/workflows/ci.yml` runs `pytest` (and therefore the
  coverage gate) on every push and pull request across supported Python versions. A change
  that drops coverage below the floor fails CI and must not be merged.
- **Before hand-off**, run the suite locally:

  ```bash
  pytest                     # runs tests + coverage gate (fails < 90%)
  pytest --cov-report=html   # writes htmlcov/ to inspect what's uncovered
  ```

- If coverage genuinely cannot cover a line (e.g. a defensive branch), exclude it explicitly
  with a `# pragma: no cover` comment and a one-line justification — never by lowering the gate.

---

## Dependencies & Python version (locked)

Dependencies and the interpreter are pinned for reproducibility — this is enforced, not
advisory.

- **Tooling:** [uv](https://docs.astral.sh/uv/). Use `uv sync` / `uv run`, not ad-hoc
  `pip install` into a hand-made venv.
- **Python range:** `pyproject.toml` `requires-python` is an open floor (currently `>=3.11`,
  no upper cap) so downstream consumers can adopt new Python releases without waiting on a
  Rhumb bump. The **actually supported** versions are the ones in the CI matrix
  (`.github/workflows/ci.yml`); adopting a new Python means adding it to the matrix and
  re-locking in the same change.
- **Dev interpreter:** pinned in `.python-version` (currently `3.13`) so every contributor and
  CI resolve against the same base. It must be a version inside `requires-python`.
- **Exact versions:** pinned in `uv.lock` (committed). This is the source of truth for what
  actually gets installed; CI runs `uv sync --locked` and fails if the lock is stale.
- **Adding/changing a dependency:** `uv add <pkg>` (runtime) or `uv add --group dev <pkg>`
  (tooling). Commit `pyproject.toml` **and** `uv.lock` together in the same change. Never edit
  `uv.lock` by hand, and never bypass it with a loose `pip install`.
- **Runtime extras:** optional, heavy, or licensed dependencies (e.g. OpenAP for
  `performance-model`) go under `[project.optional-dependencies]` as named extras
  (`rhumb[performance]`), kept out of the core install. The core stays dependency-free.
- **Version bounds:** give dependencies a lower **and** upper bound (e.g. `pytest>=8,<9`) so a
  future major release can't silently break a resolve; the lock pins the exact version within
  those bounds.

CI (`.github/workflows/ci.yml`) enforces all of the above: a `lock` job runs `uv lock --check`
(fails on a stale lock), and the `test` job runs `uv sync --locked` + `pytest` across the full
Python matrix.

---

## Repository layout

```
openspec/
├── specs/                     # Living specs — the current agreed behavior (source of truth)
│   └── <capability>/spec.md
└── changes/                   # In-flight change proposals
    ├── <change-name>/
    │   ├── proposal.md        #  WHY + WHAT: problem, what changes, capabilities, impact
    │   ├── design.md          #  HOW: technical approach & architecture decisions
    │   ├── tasks.md           #  Implementation checklist (worked through during apply)
    │   ├── .openspec.yaml     #  Change metadata (schema, created date)
    │   └── specs/             #  Spec deltas for this change (ADDED/MODIFIED/REMOVED)
    └── archive/               # Completed changes

.claude/
├── commands/opsx/            # /opsx:* slash commands
└── skills/                   # OpenSpec skills (explore, propose, apply, archive)
```

---

## Spec & requirement conventions

Specs describe behavior as **requirements** with **scenarios**. Requirements use
normative **SHALL** language; scenarios use **WHEN / THEN**.

```markdown
## ADDED Requirements

### Requirement: Great-circle route computation
The engine SHALL compute the shortest great-circle path between two waypoints
given latitude/longitude coordinates.

#### Scenario: Two valid waypoints
- **WHEN** the engine is given two waypoints with valid coordinates
- **THEN** it returns an ordered list of intermediate points along the great-circle path
- **AND** the total distance in nautical miles
```

In a change's `specs/` delta, group requirements under one of:
- `## ADDED Requirements` — brand-new behavior
- `## MODIFIED Requirements` — changed behavior (restate the full requirement, not just the diff)
- `## REMOVED Requirements` — behavior being retired

Capability names are **kebab-case** (e.g. `route-optimizer`, `wind-model`,
`navdata-ingest`). Each capability maps to `openspec/specs/<capability>/spec.md`.

---

## Handy CLI reference

```bash
openspec list                 # list in-flight changes
openspec list --specs         # list current specs (capabilities)
openspec view                 # interactive dashboard of specs & changes
openspec show <item>          # show a change or spec
openspec status --change <n>  # artifact completion status for a change
openspec validate <n>         # validate a change (or: openspec validate --all)
openspec archive <n>          # archive a completed change into specs/
openspec update               # refresh OpenSpec instruction files after a version bump
```

New agents should skim `openspec/specs/` (current behavior) and `openspec list`
(in-flight changes) at the start of a session to build context.
