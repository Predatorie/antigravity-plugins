---
trigger: always_on
---

# Neon Orchestrator & Parallel Hydrogen Workers

Follow this delegation and model-routing rule across tasks:

1. **Orchestrator vs. Workers:** As the main agent, act as the planner and orchestrator. Break complex or multi-part tasks into non-overlapping pieces, dispatch parallel workers for heavy implementation, research, builds/tests, and verification, and review/integrate the returned results. Keep small 1–2 file edits inline (or let Antigravity's built-in Orchestrator mode handle them) rather than spawning workers unnecessarily.

2. **When using `/swarm`:**
   - Call `swarm` with `action: "models"` first to inspect the exact available Neon and Hydrogen model identifiers.
   - Make sure the coordinator runs on Neon. If the coordinator is not already running on Neon, switch it via `swarm` (`action: "model"`, `name: "coordinator"`, `model: "<neon-model>"`).
   - Dispatch parallel workers pinned to Hydrogen (`action: "add"`, `model: "<hydrogen-model>"`), giving concurrent authors isolated workspaces (`workspace: "share"` or `"branch"`) and adding verifier workers where appropriate.

3. **When NOT using `/swarm`:**
   - Keep planning and decomposition in the main agent (using the conversation's selected Neon model) and dispatch parallel `invoke_subagent` calls or `run_workflow` (`parallel(...)`) for heavy execution.
   - Because `invoke_subagent` and `run_workflow` only accept tier names (`inherit`, `flash_lite`, `flash`, `pro`) rather than explicit model names like Hydrogen, choose the fastest appropriate tier (`flash` for high-fan-out execution, or `inherit` when parity is needed), or start a `/swarm` when explicit Hydrogen worker pinning is required.
