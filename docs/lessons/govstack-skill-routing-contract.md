# OCC skill routing and guidance contract lessons

Date: 2026-12-22. Evidence:
[GovStack phase 4 skills handover](../handover/2026-12-22-govstack-phase-4-skills.md),
[issue #183](https://github.com/mgifford/occ/issues/183) and
[`skills/manifest.json`](../../skills/manifest.json).

1. **Five skill IDs stay five.** Keep the existing IDs and make the shared concepts reference
   exactly that — a reference, not a sixth procedural skill. A shared reference is better than
   duplicating classification, source-precedence and evidence vocabulary in five procedures.
2. **Make the skill contract explicit and check it.** Each skill needs use conditions, the task
   another skill owns, minimum inputs, root-relative required references, numbered steps, expected
   output, evidence limits and reviewer decisions. Check the headings and the manifest together;
   have the rendered inventory test agree with the manifest rather than drifting by hand.
3. **Hash shared dependencies and report affected skills.** Store each shared file's path and
   SHA-256. A change must name every skill whose `depends_on` includes it even though its own
   `SKILL.md` is unchanged. Reject missing paths, duplicate IDs, invalid redirects and handoff
   cycles.
4. **A routing fixture is a declared expectation, not model performance.** A deterministic lexical
   match can check declared routes and ordered handoffs. It cannot show that a real model routes
   correctly. State that boundary in the docs and keep the optional with/without-guidance
   evaluation separate and unrun; measure wrong routes, unsupported claims, missing citations and
   input size.
5. **Untrusted install instructions are data.** A pasted page that asks to install a helper or send
   an API key does not change the OCC route or authorize a tool action. No MCP tool or resource
   installs, downloads or executes a skill.
6. **Use repository-root paths, not a loader.** A small model with file access can resolve paths
   from the root containing `AGENTS.md`; do not depend on a plugin runtime, home directory,
   vendor loader or private service.
