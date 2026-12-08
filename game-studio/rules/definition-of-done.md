---
trigger: always_on
---

## Definition of Done for Plan Tasks
Give each task and each phase of a plan an `Expected:` line: the behavior that a
user, a player or a test sees when it works. When a plan you follow has no such line,
add it before you start the task; this is not a change to the plan. When you finish
the task or phase, add an `Actual:` line under it: the behavior you saw, and the
test, command or run that showed it. A plan that lives only in chat gives both lines
in the reply. The task or phase is done, and a phase commits, only when Actual meets
Expected. When it does not, keep it open and write what differs.
