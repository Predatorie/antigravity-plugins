---
trigger: model_decision
description: Apply when starting, monitoring, or stopping background processes or long-running jobs.
---

## Stop a Stuck Background Job

Run every long job with a time limit and an estimate of its run time. Give the job, and each process it starts, `/dev/null` as stdin (`</dev/null`, or `stdin=subprocess.DEVNULL` in Python), unless it reads its input there.
- When a job runs past twice its estimate, or prints nothing it should have printed by then, stop it at once.
- Run long jobs in their own process group so a time limit kills the whole group (`timeout -s KILL`, or `start_new_session=True` with `os.killpg`).
- Find the cause before restarting.

## Stop Only the Process You Started

Other sessions and the user run programs from the same engines, SDKs and tools at the same time as you.
- Start a long job in the background (via `run_command`'s `WaitMsBeforeAsync` / `IsDaemon`), and stop it with `manage_task` on its task id.
- When starting a process outside the harness, keep its PID (`$!` or `Popen.pid`), verify it is still yours with `ps -o lstart=,command= -p <pid>`, stop its children with `pkill -P <pid>`, then stop the wrapper.
- Never stop a process by broad name or path pattern (`pkill`, `killall`, `kill $(pgrep ...)`). When unsure, list candidates and ask the user.
