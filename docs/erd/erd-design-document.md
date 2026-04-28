# Entity-Relationship Diagram — Design Document

| Field         | Value                                      |
|---------------|--------------------------------------------|
| Status        | DRAFT                                      |
| Date          | 2026-04-28                                 |
| Authors       | (engineering team)                         |
| Reviewers     | (minimum 2 engineers required before sign-off) |
| ERD Source     | `docs/erd/core-data-model.dbml`            |
| Rendering tool| [dbdiagram.io](https://dbdiagram.io/d)     |

---

## 1. Purpose

Define and validate the core data entities and their relationships for the
stage-based task/delivery tracking product before any database schema or
application code is written.

The model is validated against the **top 3 user journeys** defined below and
annotated with cardinality, edge cases, and design rationale.

---

## 2. Top 3 User Journeys

### Journey 1 — Create and track a task through its lifecycle

> *As a contributor, I want to create a task, move it through stages
> (seed -> roots -> petals -> shipped), and see an audit trail of
> every transition.*

**Entities touched:** `users`, `tasks`, `stage_transitions`, `comments`

**Flow:**

1. Authenticated `user` (role: contributor) creates a `task` (stage defaults
   to `seed`).
2. A `stage_transitions` row is inserted (`from_stage = NULL`,
   `to_stage = seed`).
3. User advances the task to `roots`, then `petals`, then `shipped` — each
   transition appends a `stage_transitions` row.
4. When the task reaches `shipped`, `tasks.completed_at` is set.
5. At any point the user or teammates may add `comments`.

### Journey 2 — Plan a feature within a roadmap cycle

> *As a manager, I want to create a feature, assign it to a cycle, break it
> into tasks, and assign tasks to contributors on my team.*

**Entities touched:** `users`, `teams`, `cycles`, `cycle_teams`, `features`,
`tasks`

**Flow:**

1. Manager creates or selects a `cycle` (e.g. Q3 2026).
2. Manager's `team` is linked to the cycle via `cycle_teams`.
3. Manager creates a `feature` and sets `feature.cycle_id`.
4. Manager creates one or more `tasks` under the feature
   (`task.feature_id`).
5. Manager assigns each task to a contributor (`task.assignee_id`).

### Journey 3 — Review team progress across a cycle

> *As an admin or manager, I want to view all features and tasks for a cycle,
> grouped by team, to assess progress and identify blockers.*

**Entities touched:** `cycles`, `cycle_teams`, `teams`, `features`, `tasks`,
`task_dependencies`, `stage_transitions`

**Flow:**

1. User selects an active `cycle`.
2. System resolves participating `teams` via `cycle_teams`.
3. For each team, system lists `features` in the cycle and their child
   `tasks`.
4. Task status is derived from `tasks.stage`.
5. Blocked tasks are surfaced by checking `task_dependencies` where the
   predecessor's stage is not `shipped`.
6. Cycle-time metrics are computed from `stage_transitions`.

---

## 3. Entity Summary

| Entity              | Description                                       | Cardinality notes                        |
|---------------------|---------------------------------------------------|------------------------------------------|
| `users`             | Authenticated individuals                         | 1 user belongs to 1 team                 |
| `teams`             | Organisational groups                              | 1 team has 0..N users                    |
| `cycles`            | Time-boxed roadmap periods (quarters)             | M:N with teams via `cycle_teams`         |
| `cycle_teams`       | Join table: cycles <-> teams                      | Composite PK (cycle_id, team_id)         |
| `features`          | User-visible capabilities ("Petals")              | 0..1 cycle; 1 owner; 0..N tasks         |
| `tasks`             | Atomic units of work                              | 0..1 feature; 0..1 assignee             |
| `task_dependencies` | Directed blocking relationships between tasks     | DAG; no cycles; no self-refs             |
| `stage_transitions` | Immutable audit log of task stage changes          | N per task; append-only                  |
| `comments`          | Discussion entries on tasks                        | N per task; 1 author                     |

---

## 4. Cardinality and Relationship Details

```
users        1 ──── 0..N  tasks          (as assignee; nullable FK)
users        1 ──── 0..N  tasks          (as creator; required FK)
users        1 ──── 0..N  features       (as owner; required FK)
users        1 ──── 0..N  comments       (as author)
users        1 ──── 0..N  stage_transitions (as changed_by)
users        N ──── 1     teams          (each user in exactly 1 team)

teams        M ──── N     cycles         (via cycle_teams)

cycles       1 ──── 0..N  features       (nullable FK on feature)

features     1 ──── 0..N  tasks          (nullable FK on task)

tasks        M ──── N     tasks          (via task_dependencies; DAG)
tasks        1 ──── 0..N  stage_transitions
tasks        1 ──── 0..N  comments
```

---

## 5. Edge Cases and Annotations

### 5.1 Orphaned tasks

A task may exist without a feature (`feature_id IS NULL`). This supports
ad-hoc work that does not belong to a planned feature. Queries that aggregate
by feature must account for this with a `LEFT JOIN` or separate bucket.

### 5.2 Unassigned tasks

`task.assignee_id` is nullable. Dashboards should surface unassigned tasks
prominently so they are not forgotten.

### 5.3 Feature without a cycle

A feature may have `cycle_id IS NULL`, representing backlog items not yet
scheduled. When a cycle is cancelled, its features should have `cycle_id` set
to `NULL` rather than being deleted.

### 5.4 Cycle date overlap

Two cycles may share a date range at the system level (different teams may run
different cadences). The application layer should warn but not block overlap
for the *same* team.

### 5.5 Task dependency cycles

`task_dependencies` must form a DAG. A write-time check (DFS/BFS from
successor to predecessor) must reject edges that would create a cycle.
Self-references (`predecessor_id = successor_id`) are rejected by a CHECK
constraint.

### 5.6 Stage transition ordering

The `stage_transitions` table is append-only. Backward transitions (e.g.
`petals -> roots`) are allowed (a task may be sent back for rework) but must
be explicitly recorded. The application should confirm backward transitions
with the user.

### 5.7 User team transfer

When a user moves to a different team (`users.team_id` changes), their
existing task assignments are preserved. Historical `stage_transitions` and
`comments` retain the original `user.id`, so audit integrity is maintained.

### 5.8 Soft-delete strategy

- **Users**: `archived_at` is set; foreign keys remain intact for audit.
  Archived users cannot log in or be assigned new tasks.
- **Comments**: body is nullified; row is retained for thread continuity.
- **Features/tasks**: use `status = archived` or `stage = shipped` — no
  physical delete in v1.

### 5.9 Concurrent stage transitions

If two users attempt to transition the same task simultaneously, the
application must use optimistic concurrency control (e.g. `WHERE stage =
:expected_stage` in the UPDATE) to prevent conflicting transitions.

### 5.10 Cross-team task assignment

A task owned by a feature in Team A's cycle may be assigned to a user in
Team B. This is intentional for cross-functional collaboration ("Pollinator"
role) but should be surfaced in the UI as a cross-team assignment.

---

## 6. Review Checklist

Before sign-off, the review session (minimum 2 engineers) must confirm:

- [ ] All three user journeys can be traced through the ERD without gaps
- [ ] Cardinality on every relationship is explicit and agreed upon
- [ ] Nullable foreign keys are intentional and documented
- [ ] Edge cases in Section 5 have been discussed
- [ ] No implicit many-to-many relationships are missing a join table
- [ ] Soft-delete strategy is consistent across entities
- [ ] Index strategy has been discussed for high-read paths
- [ ] The DBML file renders correctly in dbdiagram.io

---

## 7. Rendering Instructions

1. Open [dbdiagram.io](https://dbdiagram.io/d).
2. Paste the contents of `docs/erd/core-data-model.dbml`.
3. The diagram renders automatically with all tables and relationships.
4. Export as PNG/SVG for inclusion in presentations or wikis.

---

## 8. Open Questions

| # | Question | Owner | Status |
|---|----------|-------|--------|
| 1 | Should labels/tags be a first-class entity on tasks? | TBD | Open |
| 2 | Do we need a separate `attachments` table in v1? | TBD | Open |
| 3 | Should `comments` support threading (parent_id)? | TBD | Open |
| 4 | Is a `notifications` entity needed at the data layer? | TBD | Open |

---

*This document is stored in the technical documentation repository as required
by the acceptance criteria. Update the DBML file and this document together.*
