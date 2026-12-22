---
name: proof-race
description: "Exercise two operations that can collide on a shared resource in an isolated test store."
---

# Reproduce a race

Identify the last shared read before the conflicting writes. Use separate sessions with a timed barrier at that point. Capture each worker’s observation and write result. Never leave a worker waiting indefinitely. Keep live services disconnected.

Compare sequential and overlapping schedules. Count committed state as well as responses. If locking changes the reachable interleaving, adapt the synchronization point and explain why. Include timeout, failure and retry cases in the result.
