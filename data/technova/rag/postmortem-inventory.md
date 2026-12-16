---
id: postmortem-inventory
title: Cache Invalidation Exercise (demo supplement)
owner: Vikram Malhotra
service: nova-inventory
date: 2026-12-11
authority: supplemental
---
# Cache invalidation exercise

This is a fictional teaching exercise derived from pos-caching, not the missing INC-2025-014 postmortem.

Updating a cached row after a database write can create races and permanently stale values. The policy specifies DB first, then invalidate the cache key. Pricing and discounts have a five-minute cap, while inventory counts have a 60-second TTL and require a database check at checkout. Review the current TTL table before acting. During an incident, the incident commander controls mitigation; this exercise is not operational authorization.
