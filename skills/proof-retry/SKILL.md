---
name: proof-retry
description: "Test duplicate delivery or a lost confirmation using a local fixture with simulated side effects."
---

# Replay an interrupted checkout

Use a local test store and recording fakes for payments, emails and external queues. Stop if real effects cannot be isolated. Arrange a failure immediately after persistence and before the client receives confirmation. Retry the same request ID on a fresh connection, then send a new ID with identical business data.

Count accepted responses, durable orders, queued messages and deliveries independently. Check the returned receipt as well as storage. Identify the first divergence and explain which effects the fixture cannot establish.
