---
id: adr-service-boundaries
title: Service Boundaries ADR (demo supplement)
owner: Vikram Malhotra
service: platform
date: 2026-12-11
authority: supplemental
---
# Service boundary reference

This illustrative ADR summarizes pos-architecture; it is not a historical company decision record.

Each service owns its tables; other services use an API or events rather than querying them directly. A new microservice needs a team boundary, independently justified scaling and deployment needs, a clean bounded context, and an operations budget. If those conditions are not satisfied, use a module inside an existing service. Synchronous calls are for work that cannot proceed without an immediate answer; other work uses asynchronous events. Wiki positions remain authoritative.
