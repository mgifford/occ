# MCP Dojo: review of an independent MCP teaching client

Status: internal OCC review draft, 2026-12-09. This is an assessment, not an endorsement and not a
conformance result.

Subject: MCP Dojo by Dan Goodwin — <https://github.com/dcgoodwin2112/mcp-dojo> and
<https://mcpdojo.dev/>.

Snapshot reviewed: the tree supplied for review, revision
`595d0c88f77e027da1ca1b53734164c775d72189` (dated 2026-10-08), extracted read-only into a directory
outside the OCC repository (not committed). The GitHub repository API reports `pushed_at`
2026-10-08T16:40:57Z, consistent with that date.

OCC context: read-only MCP knowledge server with 19 tools and 15 resources at
`https://occ-mcp.mike-gifford.workers.dev/mcp`.

Method: source reading only. No `npm install`, no test run, no build, no browser session, no screen
reader, no live MCP connection, and no agent interaction. Section 9 lists the limits. MCP Dojo paths
and line numbers refer to the snapshot; OCC paths refer to the working tree on 2026-12-09.

## 1. Purpose and scope, in MCP Dojo's terms

MCP Dojo calls itself "a practice space for the Model Context Protocol": connect to a server, explore
its tools, resources, and prompts by hand, and watch every exchange (`README.md:3-9`). It is intended
to be server-agnostic, and its teaching point is control rather than features: tools are
model-controlled, prompts are user-controlled, resources are app-controlled. The hosted site is a
recording replay experience; live mode is local-only because it needs servers the user runs
(`README.md:11-15`).

The project's roadmap describes a move "from demo client into a server-agnostic MCP learning
tool" (`ROADMAP.md:3-4`), and the historical plan names DKAN as the first target and CKAN as the next
interoperability proof (`mcp-inspector-handoff-plan.md:12-16`).
The stack is Next.js 16, React 19, TypeScript, and Tailwind v4 (`AGENTS.md:9-12`). It was formerly
named MCP Inspector and was renamed to avoid a collision with the official tool.

One qualification matters for OCC: the architecture is server-agnostic, but the shipped profile targets
a DKAN site (`profiles.config.json:4-27`) and the default agent system prompt is DKAN-specific
(`src/lib/live.ts:53-55`). Agent mode is therefore not server-agnostic in practice yet. Manual mode,
capability listing, resource reading, and the event log are server-agnostic.

MCP Dojo is a client, not a conformance or assessment tool. It has no pass/fail assertions, no
requirement mapping, and no evidence report; saving the log as JSON is the only export today, and an
annotated session write-up is still a backlog item (`ROADMAP.md:66`). That distinction is central to
what OCC should and should not borrow.

## 2. License status

### What was verified

- The extracted snapshot contains no `LICENSE`, `LICENSE.md`, `COPYING`, or similarly named file at
  any depth. A recursive name search over the extracted tree returned nothing, and the root listing has
  no license file.
- `package.json` declares `"private": true` and has no `license` field.
- `README.md`, `AGENTS.md`, `ROADMAP.md`, and `package.json` contain no license or copyright
  statement; a case-insensitive search for "license", "licence", and "copyright" over those files
  returned nothing.
- The GitHub REST API endpoint `https://api.github.com/repos/dcgoodwin2112/mcp-dojo` returned
  `"license": null`, with `"private": false` and `"fork": false` (fetched 2026-12-09).

A repository can be public and still carry no license. Public visibility, and GitHub's viewing and
forking features, do not grant a right to reuse the work elsewhere.

### What this means

Under the default copyright rule in the United States and other Berne Convention jurisdictions,
copyright arises automatically and, absent a license, the author retains all rights. There is no
implied permission to copy, modify, or redistribute; in effect, all rights are reserved by default. I am
not a lawyer and this is not legal advice;
it is a statement about what the repository does and does not grant.

The practical consequence for OCC is:

- Do not copy MCP Dojo source, zod schemas, tests, fixtures or recordings, scripts, CSS, or front-end
  components into the OCC repository, a build, or a derived work.
- Do not vendor or fork the project as part of OCC. Do not present its tests as an OCC test suite.
- Do not republish `src/lib/fixtures/goldens/full-demo.json`. The recording also contains material from
  a DKAN demo site, whose provenance and terms are separate from MCP Dojo's.
- It is reasonable to describe documented behavior and interfaces in OCC's own words, to write OCC's
  own connection configuration for OCC's own servers, and to refer to the project by name and URL.
  A configuration format is an interface; this document does not reproduce MCP Dojo's expression.
- If OCC later wants to reuse code, tests, or a fixture, ask Dan for a written license first.

### What a human still needs to confirm with Dan

- Whether the missing license is deliberate, and whether he intends to add one (and which SPDX
  identifier).
- Whether he will grant written permission for OCC to quote short excerpts with attribution, or review
  this document before it is published.
- Whether the connection-profile format is meant to be a stable public interface that he is willing to
  document, or an internal file that may change.
- Whether the MCP Dojo name and logo may be used in an OCC document, and how to make clear that there
  is no endorsement.
- Who holds rights in the recorded DKAN session and whether any part of it may be republished. The
  safe default for OCC is not to republish it.

## 3. Architecture worth learning from

Everything below is a description of behavior read in the snapshot. No code, schema, or fixture was
copied.

### 3.1 Append-only event log as the single source of truth

Every view — timeline, replay, raw frames, capability diff, context inspector — renders the same
`InspectorEvent[]`; the project treats a parallel history as an invariant violation
(`AGENTS.md:19-21`). The store assigns `id`, `seq`, `t`, `wall`, `sessionId`, and `actor` on append
(`src/lib/store.ts:37-53`), and live and replay share one renderer. The replay controller consumes an
`EventLog` and never mutates it (`src/lib/replay.ts:1-9`).

This is the strongest idea in the project for OCC: one capture format, multiple readings, and no
view-specific state that can disagree with the record. It is also the reason a recording can be handed
to another person and replayed without the original server.

### 3.2 Validation at write and additive schema change

Every appended event is parsed with `InspectorEventSchema` before it enters the array
(`src/lib/store.ts:50`). A whole log is validated on import by `EventLogSchema`, which enforces
`version: 2`, a first event of `session.started` at `t: 0`, gapless `seq`, and non-decreasing `t`
(`src/lib/events.ts:305-338`). Fixtures are parsed at module import (`src/lib/fixtures/index.ts:7`), so
a breaking schema change fails the build rather than producing a recording that cannot be replayed.

Schema changes are additive. `context.updated` is documented as additive to schema v2 with older
recordings remaining valid (`src/lib/events.ts:175-183`), and `mcp.initialized.instructions` is
optional so older recordings still parse; the test suite asserts both the with-instructions and
without-instructions forms (`tests/events.test.ts:55-71`). New event types extend a discriminated union
and add a card; existing types are not repurposed.

Caveat for OCC: additive-only evolution is easier when one client is the only producer. OCC's data has
multiple producers and published schemas, so OCC's versioning burden is higher even if the principle is
the same.

### 3.3 Redaction at write time

Redaction is structural rather than a later filter. `auth.token.received.tokenPreview` is the literal
`"REDACTED"` in the schema (`src/lib/events.ts:70-75`), so an event carrying a token fails validation
instead of being written. Response headers are reduced to `content-type`, `mcp-session-id`, and
`www-authenticate` (`src/app/api/mcp/route.ts:34,82-88`). For stdio, child stderr is scrubbed of every
resolved secret and every environment substitution before it can appear in a browser-visible error
(`src/lib/stdio-manager.ts:73-84`; `src/lib/profile-config.ts:186-210`). Resource text is capped at
2,000 characters in the log while the model still receives the full text
(`src/lib/live.ts:49-51,360-367`).

The limit matters for OCC: this is targeted redaction, not content-aware redaction. Tool results are
stored verbatim as `z.unknown()` (`src/lib/events.ts:139`), so a recording made against some other
server could contain personal or confidential data. The broader allowlist redactor described in the
historical planning document is not what the current code implements. Treat any recording as
potentially sensitive and review it before sharing.

### 3.4 Server-side proxy and secret containment

The browser calls `/api/mcp`. That route resolves the profile on the server, mints and caches OAuth
tokens, forwards JSON-RPC, parses every SSE or JSON frame in wire order, and returns frames plus
allowlisted HTTP metadata (`src/app/api/mcp/route.ts:17-41`). Tokens and client secrets never reach the
browser. The public profile projection deliberately drops `tokenUrl`, tokens, stdio arguments, and
stdio environment, and reduces a stdio endpoint to a command basename
(`src/lib/profile-config.ts:59-68,337-351`; `tests/profile-config.test.ts:186-230`). Agent calls go to
`/api/agent`, which holds the Anthropic key; the loop itself runs client-side so every hop lands in the
log (`README.md:26-28`; `AGENTS.md:31-33`).

For OCC the transferable rule is that credentials stay in the server process. OCC's public server has
no credentials and no write path, so OCC should not add a proxy for this reason alone. The rule becomes
relevant only if OCC adds authenticated or write access.

### 3.5 Framework-free replay controller

`ReplayController` is plain TypeScript with no React dependency: state is `{cursor, playing, speed}`,
with listeners, `play`/`pause`/`toggle`/`step`/`seek`, and React binding through an external store
(`src/lib/replay.ts:1-9`). Playback delay is the recorded delta between event `t` values divided by
speed, capped at 3,000 ms so real presenter idle time does not stall a replay
(`src/lib/replay.ts:20-27,119-129`). An annotation with `pauseOnReplay: true` stops playback after it
is revealed (`src/lib/replay.ts:131-141`). Stepping accepts a `skip` predicate so events hidden from
the timeline do not make a keypress a visible no-op (`src/lib/replay.ts:71-94`).

The separable lesson is that the timing and stepping logic is testable without a DOM. OCC should take
the lesson, not the engine (section 4).

### 3.6 Context-growth meter from recorded character counts

Before each model call, the agent records a `context.snapshot` with block summaries and `chars`:
character counts for the system prompt, the conversation, and the tool definitions
(`src/lib/agent.ts:116-137`; `src/lib/events.ts:212-224`). The meter turns one sized snapshot into one
bar point, skipping older snapshots without sizes and snapshots whose total is zero, which avoids NaN
bars in authored logs (`src/lib/context-meter.ts:17-27`; `tests/context-meter.test.ts:9-48`). The schema
comment calls this roughly four characters per token; it is not tokenizer accounting, and no provider
token usage is recorded.

OCC relevance: OCC's MCP surface has 19 tools, and tool descriptions are the part most likely to grow.
Measuring the character size of the tool-definition block is a cheap, reproducible way to watch prompt
overhead as descriptions change. It is a proxy, not a billing measurement.

### 3.7 Bounded event-log import

User-opened logs are bounded before expensive work: 10 MB and 10,000 events, with explicit errors for
an empty file, invalid JSON, and schema failure, and at most three validation issues reported
(`src/lib/log-import.ts:10-46`). The file input checks byte size before reading
(`src/components/ReplayView.tsx:34-38`). The stated reason is that a huge or hostile file must not
freeze the tab. The same reasoning applies to any OCC tool that accepts a file from a user.

### 3.8 Editable descriptions and system instructions as an experiment surface

The client keeps host-side overrides that change what the model sees without changing the server:
`descriptionOverrides` rewrites a tool description, `disabledTools` hides a tool from the model only,
and `systemBase` is editable and resettable. Every edit is an event (`context.updated`,
`resource.detached`) (`src/lib/live.ts:98-149`; `src/lib/agent.ts:56-84`). The project's phrase is
"descriptions are prompts". Its roadmap reports a specific A/B result: a poisoned `search_datasets`
description caused the model to switch to `list_datasets`, and restoring the description reversed it
(`ROADMAP.md:13-16`). I read that claim; I did not reproduce it.

OCC relevance: this is a bounded method for testing whether OCC's tool descriptions actually steer tool
choice, without touching the published server. It is evidence about one model, one prompt, and one
run, not a general result.

### 3.9 Server `initialize` instructions surfaced into system context

The `instructions` string from the `initialize` result is stored on `mcp.initialized`
(`src/lib/events.ts:38-49`), folded into the agent's system prompt under a labeled "Server instructions
(from initialize)" section (`src/lib/agent.ts:89-98`), and shown as a distinct read-only section in
the context inspector (`src/lib/live.ts:104-107,222-234`). This is a clean example of the host treating
server guidance as first-class context rather than hiding it in a handshake log.

**Integrator correction.** OCC *does not* return this field today, from either transport. A draft string
exists in `workers/occ-mcp/src/service.js` and is documented in `server-instructions.md`, but serving it
would advertise a capability the deployed Worker does not have, so it is withheld until a deploy and a
live check. A host therefore shows nothing for OCC until then. The mechanism is still directly testable
the other way round: the proposed text was shown to an agent arm as the text a host would insert, and
one run per question found no consistent improvement (`evaluation-results.md`).

The qualification is trust. The text is inserted verbatim into the model's context; a server-agnostic
client is deliberately trusting server text. OCC controls its own text, but the trust question matters
when inspecting third-party servers, and any future OCC text should be reviewed as prompt content, not
as documentation.

### 3.10 Hosted replay-only build flag

`REPLAY_ONLY` is a build-time flag derived from `NEXT_PUBLIC_REPLAY_ONLY=1`
(`src/lib/replay-only.ts`). The static build sets `output: "export"` and drops API routes by restricting
`pageExtensions` to `["tsx"]` (`next.config.ts:5-11`). In that build the UI starts in replay mode,
shows a "Live mode runs locally" card instead of the live view, and opens the help dialog on first
visit (`src/app/page.tsx:32-42,123-135`). Netlify publishes the `out/` directory (`netlify.toml`). This
is a tidy way to publish recordings without operating a proxy or holding keys, and it is why the hosted
URL cannot inspect a live server.

## 4. What OCC should adopt, and what it should not

### Adopt as an idea or method

| Idea | Why it fits OCC | What OCC would actually do |
| --- | --- | --- |
| Bounded review capture | A recording can support one review question without becoming a product feature | Run local MCP Dojo against the OCC endpoint for a specific question; keep the log as an artifact referenced by digest |
| Validate on write, evolve additively | OCC already validates its JSON; the discipline is worth stating for any recorded evidence | Prefer optional new fields and new versions over mutating recorded history |
| Redaction at capture time | Shared evidence must not leak credentials or personal data | Never write secrets; review any recording for content before publishing; do not assume the client's redaction covers OCC content |
| Context-cost measurement | OCC has 19 tools; description growth has a real prompt cost | Measure the character size of the tool-definition block per release, as a documented proxy |
| Description-as-prompt A/B | OCC's `search` versus `get_*` routing depends on description wording | Run a small, bounded comparison; record the model, prompt, and limitation; do not generalize |
| `initialize.instructions` as a server surface | A short statement of read-only scope and citation rules is useful to any host | Review the draft text in `server-instructions.md` as prompt content, then serve it from both transports in one change; do not advertise it before the deploy serves it |
| Capability inventory per release | A dated list of 19 tools and 15 resources helps changelogs | Capture a capability listing at release time; compare manually, not in CI |
| Bounded file intake | Prevents a large input from freezing a tool | Apply size and count limits before parsing any user-supplied file |

### Do not adopt

- **No replay engine or replay controller.** OCC does not need to step through a recording, and a
  second timing model would be maintenance without a user.
- **No visualization front end.** No timeline, sequence diagram, context inspector, frame drawer, or
  capability-diff UI in OCC. That is MCP Dojo's product, and OCC's pages already have their own design.
- **No competing event-log schema.** Do not define an OCC `InspectorEvent` equivalent, do not import
  EventLog v2, and do not make a Dojo recording an OCC data format.
- **No client-side agent loop or model key route.** OCC has no model dependency and should not add one
  for inspection. It would add a key, a provider dependency, and a security surface.
- **No persona or OAuth client-credentials machinery.** OCC is public and read-only; personas solve a
  problem OCC does not have.
- **No DKAN demo content, fixtures, or narration.** They are specific to another project and carry
  their own provenance.
- **No hosted replay build.** OCC already publishes static pages; a second static viewer is redundant.

The reason is not that these are bad designs. It is that OCC's evidence model already exists
(`schemas/assessment.schema.json` has `artifacts`, `test_method`, and `limitations`), OCC is maintained
by one person, and a recording is one client's rendering of one session — not a conformance result.
OCC should reference such a recording, not reimplement the client that made it.

## 5. Connection profiles as actually implemented

The profile system is a pure parse of `profiles.config.json` plus an environment record into resolved
profiles, or an error that lists every problem found (`src/lib/profile-config.ts:1-9,265-323`). The
config is committed; secrets enter through environment references. In development the file is re-read
per call, so edits do not need a restart; a production build caches the resolved profiles
(`src/lib/profiles.ts:26-31`).

### Required and optional fields

The top level is `{ "profiles": [ ... ] }` with at least one profile
(`src/lib/profile-config.ts:125-126`).

| Field | Required | Verified behavior |
| --- | --- | --- |
| `id` | yes | Must match `^[a-z0-9][a-z0-9-]*$` — lowercase letters, digits, and dashes, starting alphanumeric (`:117`). Duplicate ids are rejected (`:128-133`). |
| `name` | yes | Non-empty; supports `${VAR}` and `${VAR:-fallback}` (`:118,158-167`). |
| `transport` | yes | Discriminated on `kind` (`:104-114`). |
| `auth` | yes | Discriminated on `type` (`:82-102`). |
| `protocolVersion` | no | Any non-empty string; defaults to `"2025-06-18"` (`:120`). It is the requested version in `initialize`; the server-negotiated version is used for the `MCP-Protocol-Version` header afterward (`src/lib/mcp-frames.ts:23-32,69-82,87-93`). |
| `allowSelfSigned` | no | Boolean or string; coerced true only for `"1"`, `"true"`, or `"yes"` (case-insensitive) (`:121,259-263`). It is a **profile-level** field, not a transport field. |

Transport kinds:

- `streamable-http`: `url` is a non-empty string. It is not validated as a URL, and HTTPS is not
  required by the schema.
- `stdio`: `command` is required and non-empty; `args` defaults to `[]`; `cwd` is optional; `env` and
  `secretEnv` default to `{}` (`:104-114`). There is no `sse` transport kind in the profile schema, even
  though the event schema's `session.started.transport` enum permits `"sse"`
  (`src/lib/events.ts:34`).

Auth kinds (`:82-102`):

- `none`: no other fields.
- `bearer`: one or more personas, each with `key`, `label`, and `token`.
- `oauth-client-credentials`: `tokenUrl` plus one or more personas, each with `key`, `label`,
  `clientId`, `clientSecret`, and `scope`.

Cross-field rules:

- A `stdio` transport requires `auth.type` to be `"none"` (`:134-140`). Identity goes in command
  arguments; secrets go in `secretEnv`.
- Duplicate persona keys within one profile are rejected; the same key in different profiles is
  allowed (`:141-153`).
- Unknown keys are stripped by the zod object schemas rather than rejected. A misplaced field can
  therefore fail silently.
- There is no `headers` field for HTTP profiles; auth is the only HTTP credential path, and stdio
  secrets go through `secretEnv`.
- `allowSelfSigned` is accepted on any profile but only affects HTTP requests; stdio ignores it
  (`src/lib/self-signed.ts:12-24`).

### Interpolation and secret rules

- Environment references are `${NAME}` or `${NAME:-fallback}`, with names matching
  `[A-Za-z_][A-Za-z0-9_]*` (`:73`).
- Non-secret fields interpolate with an optional fallback; a missing variable without a fallback is an
  error that names the profile and field (`:158-167`).
- Secret fields — a bearer `token`, an OAuth `clientSecret`, and every `secretEnv` value — must be a
  pure `${NAME}` reference: no literal value, no `:-` fallback, and the resolved value must be
  non-empty (`:74,169-181`; `tests/profile-config.test.ts:88-97,179-183`).
- `stdio` non-secret fields are stricter: `${VAR:-default}` is rejected because a fallback would be a
  literal in tracked config, and variable names matching
  `SECRET|TOKEN|PASSWORD|PASSWD|APIKEY|API_KEY|CREDENTIAL` are rejected because the config is in git
  (`:75-78,187-211`). An argument of the form `--token=...` is rejected because argv is visible to
  process listings (`:225-232`). A secret-like key under `transport.env` is rejected
  (`:235-240`; `tests/profile-config.test.ts:160-177`).
- Every stdio substitution and resolved secret is recorded in a `redact` list used to scrub stderr
  (`:208,246`).

### Personas and protocol version

A `none` profile has one implicit persona with key `"default"` and label `"Default"`
(`src/lib/profile-config.ts:70-71,326-335`). The proxy's auth dispatch rejects any other persona key
for that profile (`src/lib/proxy-auth.ts:28-33`). For bearer and OAuth profiles the user chooses a
persona; switching persona opens a new MCP session and appends to the same inspector log, which is what
makes the capability diff possible (`src/lib/live.ts:184-242`).

`protocolVersion` defaults to `2025-06-18`, which matches the protocol version OCC's local host and
Worker send (`workers/occ-mcp/src/service.js`, `PROTOCOL`). The field accepts any non-empty string, so
a typo is not rejected at parse time.

### Two OCC profiles

This is a minimal, valid configuration for the two servers. It is OCC's own configuration, not copied
from MCP Dojo.

```json
{
  "profiles": [
    {
      "id": "occ-public",
      "name": "OCC knowledge (hosted)",
      "transport": {
        "kind": "streamable-http",
        "url": "https://occ-mcp.mike-gifford.workers.dev/mcp"
      },
      "auth": { "type": "none" }
    },
    {
      "id": "occ-local",
      "name": "OCC knowledge (local stdio)",
      "transport": {
        "kind": "stdio",
        "command": "python3",
        "args": ["tools/occ_mcp.py"],
        "cwd": "${OCC_ROOT}"
      },
      "auth": { "type": "none" }
    }
  ]
}
```

Notes on the local profile:

- `tools/occ_mcp.py` is the documented local stdio entrypoint: a Python 3.9+ shim that `exec`s
  `tools/occ_mcp_host.mjs` with Node.js 20+ at the time of review; the current supported baseline is
  Node.js 22.19+ because Node 20 is end-of-life (`tools/occ_mcp.py:1-18,24-25,32-43`). The Node
  host imports
  the shared service in `workers/occ-mcp/src/service.js`, so local and deployed tools are meant to share
  one implementation and tool contract (`tools/occ_mcp_host.mjs:2-20`). It reads the
  repository's generated JSON; the docstrings say no network, no writes, no credentials
  (`tools/occ_mcp.py:11-12`; `tools/occ_mcp_host.mjs:6-7`).
- It needs both Python 3.9+ and Node.js 20+ at the time of review; the current baseline is Node.js
  22.19+ (Node 20 is end-of-life). No Python packages beyond the standard library are needed.
- The script argument is relative, so `cwd` must be the OCC repository root. The shim resolves its own
  root and the host path from `__file__` (`tools/occ_mcp.py:24-25`), so its location does not depend on
  the working directory, but locating the relative script argument does.
- `OCC_ROOT` must be set in `.env.local` or the environment that starts the Next server.
  `${OCC_ROOT:-/path/to/occ}` would be rejected in a stdio field; a literal absolute path is valid but
  machine-specific. A missing `OCC_ROOT` produces `profile "occ-local" transport.cwd: missing env var
  OCC_ROOT`.
- `command` is spawned with `shell: false` (`src/lib/stdio-manager.ts:261-266`), so `python3` must be
  found on the PATH inherited by the MCP Dojo server process. The child environment is allowlisted to
  `PATH`, `HOME`, `USER`, `SHELL`, `TMPDIR`, `LANG`, and `LC_ALL`, plus declared `env` and `secretEnv`
  (`src/lib/stdio-manager.ts:26,235-242`). `PYTHONPATH`, `VIRTUAL_ENV`, and `PYENV_ROOT` are not passed;
  if `python3` is a shim that needs one of them, declare it under `transport.env` (a non-secret key) or
  rely on PATH pointing at the right interpreter.
- The Node host writes one JSON object per line to stdout and serializes requests, which is the
  newline-delimited framing MCP Dojo's stdio reader expects (`tools/occ_mcp_host.mjs:39-41,99-123`;
  `src/lib/stdio-manager.ts:122-131`).
- stdio sessions are child processes of the Next server: local only, at most four sessions, 30-second
  request timeout, and a five-minute idle TTL (`src/lib/stdio-manager.ts:16-24,98-103`). Use a local
  development or server process, not the hosted static build.

### The illustrative JSON in the OCC task brief

The task brief's illustrative JSON used `"auth": {"type": "none"}`. That is valid. For a no-auth profile the
`auth` object takes no other keys, and `auth` itself is required. As far as that fragment goes, the
brief is consistent with the schema.

Fields not shown in that fragment are optional: `protocolVersion` (defaults to `2025-06-18`) and
`allowSelfSigned` (defaults to false). Neither is needed for either OCC profile.

The schema would catch these likely errors if they appeared in a brief:

- `allowSelfSigned` placed inside `transport`. It would not be rejected; zod strips the unknown key, so
  TLS relaxation would silently not apply. It belongs at profile level.
- `${VAR:-default}` anywhere in a stdio field. Rejected with "not allowed in stdio fields", so
  `command`, `args`, `cwd`, and `env` must reference variables that are set.
- A literal secret, or a `:-` fallback, in `secretEnv`, a bearer `token`, or an OAuth `clientSecret`.
  Rejected.
- An `id` with uppercase letters or underscores. Rejected by the regex.
- `"kind": "sse"`. Rejected; only `streamable-http` and `stdio` exist.
- Assuming HTTPS is enforced. An `http://` URL is accepted, so the brief should not imply otherwise.

I do not have the rest of the brief's JSON, so I cannot confirm or deny other fields it may have
contained. The statements above are about the schema, not about every line of that brief.

### Hosted replay-only consequence

Because `mcpdojo.dev` is a static export with no API routes, neither OCC profile can be inspected
there. Live inspection requires a locally cloned MCP Dojo (`npm install` and `npm run dev`). The hosted
site can still replay a saved OCC log through "Open log…" in the replay tab
(`src/components/ReplayView.tsx:34-50`; `README.md:11-14`).

## 6. Event and recording model for OCC evidence preservation

### What an event log records

A log is `{ version: 2, sessionId, recordedAt, events[] }` (`src/lib/events.ts:305-311`). `recordedAt`
is the session start time, not the export time (`src/lib/store.ts:55-62`). Each event has an envelope:
`id`, `seq` (positive integer; gapless, checked pairwise), `t` (milliseconds from session start,
non-decreasing, with the first event at 0), `wall` (ISO timestamp), `sessionId` (the inspector session,
not the MCP `Mcp-Session-Id`), and `actor` (`user`, `model`, `app`, or `server`)
(`src/lib/events.ts:17-26`).

The schema defines 24 event types in a discriminated union (`src/lib/events.ts:277-302`): session
started and ended; MCP initialization; persona selection; OAuth steps; token receipt; capability
listings; turn start; user and model text; tool call request and completion; resource read, attachment,
and detachment; context update and snapshot; prompt invocation and expansion; raw request, response,
and notification frames; errors; and annotations.

The shipped golden, `src/lib/fixtures/goldens/full-demo.json`, is 516,340 bytes, has 133 events over
294,639 ms, and demonstrates 21 of the 24 types. `session.ended`, `resource.detached`, and
`context.updated` do not appear in it. A per-type census is in Appendix B. The fixture is parsed
through `EventLogSchema` at import, so it doubles as a schema regression test
(`src/lib/fixtures/index.ts:7`).

### What it does not record

- **Endpoint identity is coarse.** `session.started.profile` is the profile display name, not the id,
  and for stdio the `serverUrl` is `stdio: <command basename>` (`src/lib/live.ts:174-180`;
  `src/lib/profile-config.ts:337-351`). Arguments, `cwd`, and environment are not in the log.
- **Most HTTP metadata is absent.** Request headers, `Authorization`, cookies, and
  `MCP-Protocol-Version` are not recorded. Response headers are limited to the three allowlisted names.
- **Secrets are absent by construction.** Token material is the literal `REDACTED`. Recorded scopes
  are derived from the configured scope string, not from the token response
  (`src/app/api/mcp/route.ts:75`).
- **Resource payloads are truncated in the log.** Text over 2,000 characters is cut in the recorded
  copy, with a marker saying the model received the full text (`src/lib/live.ts:360-367`).
- **Tool results are not truncated.** They are stored as `z.unknown()` and can be large
  (`src/lib/events.ts:139`).
- **Model-call details are absent.** There is no request body, no token usage, no provider response
  envelope, and no sampling parameters. Only text blocks, tool-use requests, and client-side errors
  become events (`src/lib/agent.ts:139-177,180-201`).
- **stdio stderr is not an event.** It exists only as a redacted excerpt inside an error message
  (`src/lib/stdio-manager.ts:81-84`).
- **Server state is not recorded.** The log shows what crossed the wire, not what a tool changed in a
  database or whether a write succeeded beyond its response.
- **Authored narration is mixed with observation.** `scripts/annotate-golden.ts` inserts
  `annotation` events with actor `"user"`, copies `t` and `wall` from the following recorded event,
  and renumbers every `seq` (`scripts/annotate-golden.ts:85-98,100-112,114-121`). The result is a valid
  log, but the narration is editorial, not captured. An annotation's `wall` is not the time it was
  written.
- **There is no signature or provenance proof.** `t` comes from `Date.now()` deltas
  (`src/lib/store.ts:39`), and `recordedAt` is a client clock. A log can be edited and re-validated;
  it is not tamper-evident.

### How OCC should reference a reviewed recording

OCC should treat a recording as a cited artifact, not as a new data source. A workable convention:

1. Keep the log outside the OCC tree, or in a location with a stable digest. Do not commit it unless
   its license and content are cleared.
2. Record at least: filename, byte size, SHA-256 digest, log version, event count, `recordedAt`, the
   `serverInfo` name and version from `mcp.initialized`, the profile display name, and the endpoint URL
   as configured.
3. Quote specific event `id` values plus a short excerpt. Use `id` rather than `seq` as the anchor:
   `annotate-golden.ts` renumbers `seq`, so it is not stable across a re-cut
   (`scripts/annotate-golden.ts:112`).
4. Put the reference in the existing evidence fields — `artifacts`, `test_method`, and `limitations` in
   `schemas/assessment.schema.json` — or in review prose. Do not add an OCC event schema, and do not
   import EventLog v2 as an OCC format.
5. Name the client and revision used, because the observation is client-specific.
6. State the scope: one session, one date, one configuration. It is not conformance evidence, and it is
   not reproducible unless the server and client are pinned.

A template, with placeholders rather than invented values:

```text
Recording: <file>.json
Client: MCP Dojo <revision>, local development build
Log: version 2, <n> events, recordedAt <ISO 8601>
SHA-256: <digest>, <bytes> bytes
Server: <name> <version> (from mcp.initialized)
Quoted events: <event id> ("<short excerpt>"), <event id> ("<short excerpt>")
Limitation: one session on one date with one client; no provider token accounting; resource text
truncated in the log.
```

This keeps OCC's evidence vocabulary stable while still letting a reviewer inspect the same exchange
sequence.

## 7. Accessibility observations

These are source-level observations from the snapshot. I did not run a browser, a screen reader, a
keyboard-only pass, a zoom test, or a forced-colors test. "Verified" below means the behavior is
present in source, not that it works for a person.

| Area | Evidence in source | Status |
| --- | --- | --- |
| Replay keyboard | `space` toggles play, arrows step, `Home`/`End` jump, with guards for an open dialog and a focused input (`src/components/ReplayView.tsx:73-100`) | Verified in source |
| Presentation mode | `p` toggles, `Esc` exits (`src/app/page.tsx:44-59`); root font scales to 130% (`src/app/globals.css:31-38`); header hidden and a floating exit button shown (`src/app/page.tsx:63-121`); replay controls float (`src/components/ReplayView.tsx:110-126`) | Verified in source |
| Prompt commands | `/` starts a prompt command; Tab, arrows, Enter, and Esc are handled in the chat input (`src/components/AgentChat.tsx:138-167`; `src/lib/slash.ts:17-22`); the input has a descriptive `aria-label` (`:233-236`) | Verified in source |
| Modal help | Native `<dialog>` with `showModal()`, `aria-label="Help"`, autofocus on the close button, native Esc, backdrop click close, and a `data-dialog-open` gate for window hotkeys (`src/components/HelpDialog.tsx:40-58`; `src/app/page.tsx:46`) | Verified in source |
| List and tab semantics | Timeline is an ordered list (`src/components/Timeline.tsx:67`); tab-like buttons expose `aria-pressed` (`src/components/EventCard.tsx:79-83`); replay controls have `aria-label` and `aria-pressed` (`src/components/ReplayControls.tsx:17-21,96-101`) | Verified in source |
| Color redundancy | The actor palette comment says the sky/fuchsia pair collapses under red-green color vision deficiency, so solid/dashed lines and arrow direction carry the meaning too (`src/lib/ui.ts:3-10`) | Design intent documented; not tested |
| Live-region announcements | No `aria-live`, `role="status"`, or `role="alert"` anywhere in `src/`; the roadmap lists "aria-live timeline region" as deferred (`ROADMAP.md:69`) | Absent; a real gap for screen-reader users |
| Reduced motion | No `prefers-reduced-motion` query anywhere in `src/`; a spinner (`src/components/LiveView.tsx:298`) and a pulse (`src/components/AgentChat.tsx:302`) animate | Absent; impact untested |
| Forced colors | No `forced-colors` rules anywhere in `src/`; state and actor colors rely on Tailwind color utilities | Unverified; no forced-colors styles or test |
| Focus indicators | No authored `focus-visible` or `focus` styles in `src/`; only programmatic `focus()` calls. The browser default outline is the only indicator | Unverified; the default outline depends on each background |
| Drawer resize | Drawer height is changed with pointer events only (`src/hooks/useDrawerResize.ts:19-40`); keyboard-resizable handles are a deferred roadmap item (`ROADMAP.md:69`) | Pointer-only in source; keyboard access not implemented |
| Dark mode | Colors switch with `prefers-color-scheme` plus `dark:` variants (`src/app/globals.css:15-19`) | Present; contrast not measured |
| Presentation semantics | Presentation mode is a visual scale and chrome change; nothing is announced and no alternative view is offered | A user-invoked visual affordance, not an accessibility accommodation |

Two points deserve emphasis for OCC. First, the absence of live regions means new cards in a streaming
replay are not announced to a screen reader; the project itself lists this as deferred. Second,
the presentation mode is a page-level 130% scale, not a separate accessible mode. It may help a room,
but it is not an accessibility feature and should not be described as one.

## 8. Open questions for Dan

These are questions, not requests, and they do not assume agreement on anything.

1. **License intent.** The repository has no license file, and the GitHub API reports `license: null`.
   Is that deliberate? If you plan to add one, which SPDX identifier are you considering? Would you be
   willing to give OCC written permission for short attributed quotations in a review like this?
2. **Profile format stability.** Is `profiles.config.json` intended as a documented public interface,
   or as an internal file that may change without notice? If it is public, is there a versioning or
   compatibility rule?
3. **`allowSelfSigned` scope.** The flag disables certificate verification for the whole profile
   (`src/lib/self-signed.ts:12-24`), not just for a known self-signed host. Is that intended for
   production-like use, or only for local development? Would pinning a CA be a preferable option?
4. **Token scope provenance.** `auth.token.received.scopes` is derived from the configured scope
   string (`src/app/api/mcp/route.ts:75`), not from the token response. Is that a deliberate
   simplification? Should a recording be read as "requested scopes" rather than "granted scopes"?
5. **Monotonic time.** `t` is computed from `Date.now()` deltas (`src/lib/store.ts:39`). A wall-clock
   adjustment could make `t` decrease and fail the log schema on save. Is there a reason not to use a
   monotonic clock such as `performance.now()`?
6. **Resource cap asymmetry.** Resource text is capped at 2,000 characters in the log, but tool results
   are stored in full. Is that asymmetry intentional? For evidence use, is there an opt-in mode that
   retains full payloads with an explicit size or sensitivity warning?
7. **Narration provenance.** Annotations are authored events in the same log, with `wall` copied from
   the adjacent event and `seq` renumbered. Should a consumer treat them as recorded data? Would you
   consider a separate narration layer or an explicit "authored" marker?
8. **Endpoint provenance.** `session.started.profile` is the display name, not the profile id, and a
   stdio endpoint is reduced to the command basename. Is there a plan to record the profile id, a
   configuration hash, or the full command for provenance?
9. **Instructions trust.** The `initialize.instructions` string is inserted verbatim into the system
   prompt. Since the client is server-agnostic, what is your view on prompt injection through that
   field? Is any mitigation planned, or is trust in the server an explicit design position?
10. **stdio environment.** The child environment is allowlisted, so `PYTHONPATH`, `VIRTUAL_ENV`, and
    `PYENV_ROOT` are dropped. For a local Python server, do you expect those to be declared in
    `transport.env`, or would you extend the allowlist?
11. **Operational limits.** stdio allows four sessions, eight pending requests, a 30-second timeout, a
    500-frame cap, and a five-minute idle TTL. Are those sized for teaching demos or expected to change
    for slower servers and longer tool calls?
12. **Hosted live mode.** Is replay-only on `mcpdojo.dev` a permanent privacy position, or would you
    ever host a live proxy? The answer affects how OCC reviewers are told to inspect the endpoint.
13. **Accessibility backlog.** The roadmap defers an aria-live timeline region and keyboard-resizable
    drawer handles. Are those still planned? Have you tested the interface in forced-colors mode or with
    reduced motion enabled?
14. **Protocol transition.** P4 plans per-profile protocol versions and two frame builders. When that
    lands, which version should a server like OCC's declare, and will the existing `2025-06-18` default
    remain the compatibility path?

## 9. Limitations of this review

- **One revision, read-only.** The review covers revision `595d0c88f77e027da1ca1b53734164c775d72189`
  only. The repository may have changed since 2026-10-08. I did not recompute a tree hash or verify the
  commit SHA against GitHub; the revision identifier is the one supplied with the snapshot.
- **No execution.** I did not run `npm install`, `npm test`, `npm run typecheck`, `npm run build`, or
  `npm run validate:fixture`. Statements about tests come from reading `tests/`, not from running them.
- **No browser or assistive technology.** I did not load `mcpdojo.dev`, the local app, or any recording
  in a browser; I did not use a screen reader, keyboard-only pass, zoom, or forced-colors mode. The
  accessibility section describes source, not user experience.
- **No live connection.** I did not connect MCP Dojo to the OCC endpoint or to any other server, and I
  did not run its agent loop or make a model call. Claims about live behavior are read from code.
- **The profile snippet was not executed.** I checked it against the zod schema by reading
  `src/lib/profile-config.ts`; I did not run the parser or connect the resulting profiles.
- **Not every file was read line by line.** I read the files listed in Appendix A closely. Components
  such as `SequenceDiagram`, `CapabilityDiff`, `FramesDrawer`, `ContextInspector`, and the internals of
  `src/lib/sse.ts` and `src/app/api/agent/route.ts` were not reviewed in depth, so claims about them are
  limited to what the reviewed files show.
- **Roadmap claims are the project's own.** The description-engineering A/B result and the
  `dkan_mcp_server` facts in `ROADMAP.md` and `AGENTS.md` are reported, not reproduced.
- **Legal status is an observation, not advice.** The license section states what the repository and
  the GitHub API show and the general default rule. A lawyer or Dan should confirm the consequences.
- **OCC's own server was not tested here.** Both proposed profiles are configuration only. The hosted
  endpoint was not contacted, and the local entrypoint was not run as an MCP server.
- **OCC's MCP path was moving during this review.** `tools/occ_mcp.py` was rewritten from an independent
  Python server to a Python-to-Node shim while this document was being written, and the Worker and the
  shared service were also changing in the working tree. The OCC claims here reflect what was on disk on
  2026-12-09; re-check them before publication.

## Appendix A: files read

From the MCP Dojo snapshot:

- `README.md`, `AGENTS.md`, `ROADMAP.md`, `profiles.config.json`, `package.json`,
  `.env.local.example`, `next.config.ts`, `netlify.toml`, and the opening of
  `mcp-inspector-handoff-plan.md`
- `src/lib/events.ts`, `agent.ts`, `context-meter.ts`, `log-import.ts`, `replay.ts`,
  `profile-config.ts`, `live.ts`, `stdio-manager.ts`, `store.ts`, `ui.ts`, `replay-only.ts`,
  `proxy-auth.ts`, `profiles.ts`, `mcp-frames.ts`, `self-signed.ts`, `slash.ts`
- `src/lib/fixtures/goldens/full-demo.json` (structure and counts, not the full payload) and
  `src/lib/fixtures/index.ts`
- `src/app/page.tsx`, `src/app/globals.css`, `src/app/api/mcp/route.ts`,
  `src/app/api/profile/route.ts`
- `src/components/HelpDialog.tsx`, `src/components/ReplayView.tsx`,
  `src/components/AgentChat.tsx` (keyboard and input parts), `src/components/RunLocallyCard.tsx`,
  plus targeted reads of `Timeline.tsx`, `EventCard.tsx`, and `ReplayControls.tsx`
- `src/hooks/useDrawerResize.ts`
- `tests/profile-config.test.ts`, `tests/events.test.ts`, `tests/context-meter.test.ts`
- `scripts/annotate-golden.ts`

From OCC:

- `tools/occ_mcp.py`, `tools/occ_mcp_host.mjs`, and the initialize handlers and instruction constant in
  `workers/occ-mcp/src/index.js` and `workers/occ-mcp/src/service.js` (read on 2026-12-09)
- `schemas/assessment.schema.json`, `docs/style-guide.md`, `docs/reviews/confidence-gate.md`,
  `docs/roadmap.md`, and `README.md` (licensing section)

## Appendix B: event census of the shipped golden

`full-demo.json` contains 133 events. Counts by type:

| Event type | Count |
| --- | ---: |
| `annotation` | 9 |
| `auth.oauth.step` | 2 |
| `auth.persona.selected` | 3 |
| `auth.token.received` | 2 |
| `capabilities.listed` | 12 |
| `context.snapshot` | 8 |
| `error` | 1 |
| `mcp.initialized` | 3 |
| `model.text` | 3 |
| `prompt.expanded` | 1 |
| `prompt.invoked` | 1 |
| `resource.attached` | 1 |
| `resource.read` | 1 |
| `rpc.notification` | 3 |
| `rpc.request` | 28 |
| `rpc.response` | 28 |
| `session.started` | 1 |
| `tool.call.completed` | 8 |
| `tool.call.requested` | 9 |
| `turn.started` | 7 |
| `user.message` | 2 |

The log has 28 `rpc.request` and 28 `rpc.response` events, four actors, and a recorded duration of
294,639 ms. Nine of the 133 events are authored narration; the rest are captured events.
