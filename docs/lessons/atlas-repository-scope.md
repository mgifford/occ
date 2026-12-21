# Atlas import repository-scoping lessons

Date: 2026-12-20. Evidence:
[Atlas repository-scope handover](../handover/2026-12-20-atlas-repository-scope.md)
and [issue #162](https://github.com/mgifford/occ/issues/162).

1. **A metric name is not an identity.** Repository observations need the
   canonical repository ID plus the metric as their boundary. A flat
   metric-keyed map lets two repositories that both publish `commits_12m`
   overwrite or reject each other. Use a repository-scoped collection and keep
   single-repository merges isolated.
2. **Failure state must be checked before the no-previous shortcut.** The
   `if not previous: accept` branch bypassed `ACCEPTABLE_STATES`, so a failed
   first observation became a recorded value. "No previous" is not evidence of
   success; reject it with diagnostics, and let a later valid observation fill
   the gap.
3. **Run the public import entry point in regression tests.** Exercise
   multi-repository imports through the repository-scoped batch adapter, use
   synthetic repositories and values, and assert the input collection is
   unchanged. A helper-only test can miss the boundary where real callers
   combine collections.
4. **Diagnostics need scope.** Accepted and rejected records should carry both
   repository and metric (plus a reason and applicable state/date on rejection)
   so duplicate metric names are not ambiguous. Do not include unnecessary
   payload details just to make a message.
5. **A verified code path is not a production incident.** The issue was
   confirmed by following the importer and tests; no production import caller
   or live score change was found. State that limit rather than implying an
   observed incident.
