# Supplied data audit

The original data pack is preserved unchanged. The working copy is `data/technova`.

- Converted reciprocal conceptual links into `related_to` where they caused cycles: incident → deployment, code review → git/testing, performance → caching/database, stack → database/architecture. Rebuilt reverse dependency metadata.
- Added routing aliases for alternate phrasing; no source policy body was replaced.
- Four literal regression assertions did not match their own policy wording. RT-007 uses “ONLY for nova-catalog”; RT-008 uses “never lives outside”; RT-010 uses “never lock writes”; RT-033 uses “roll back the last deploy”. The original tests remain available in the supplied folder.
- RT-010 now expects escalation, as gateway Rule 2 requires for migrations above 10M rows.
- The original literal suite passed 46/50; the corrected working suite passed 50/50 in local extractive mode.
- The detailed deployment policy allows Friday before 14:00 only with SRE Lead approval and a written rollback plan. This takes precedence over shorthand descriptions in the guide. The application must not grant blanket approval.
- Four supplemental reference documents were authored as clearly labeled demonstrations derived from the supplied policies. They are not recovered RFCs or incident records.
