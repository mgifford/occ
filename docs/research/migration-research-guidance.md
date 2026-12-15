# Migration and software research guidance

Status: guidance, 2026-12-15. This extends OCC's existing research and software-assessment conventions to
the forthcoming investigations into Medblocks, openEHR on SQL, openFHIR, Strangler Fig, data-first
modernization, clinical data migration, interoperability and institutional transition. It is not a new
evidence model, a maturity framework or a mandate to use any project.

## Reuse the existing infrastructure

- Research records remain one source per record in `data/research.json` under
  `schemas/research.schema.json`. Follow the provenance semantics in `docs/data-format.md`.
- Software claims remain in `data/software.json` with the existing licensing, limitations and
  implementation fields. Community Health, software maturity and clinical assurance stay separate.
- Assurance evidence uses the existing evidence tiers on `assurance.html` and the requirements model in
  `data/requirements.json`. Do not invent a parallel maturity or certification scale.
- A running system, successful build or automated test is not clinical assurance. Do not use a single
  score to hide differences between domains, contexts or evidence types.

## Claim types and required evidence

| Claim type | Required supporting evidence |
| --- | --- |
| Repository exists | Repository metadata from the canonical host |
| Software is open source | The applicable licence: SPDX expression and licence file |
| Software is maintained | Maintenance and release evidence, with dates |
| Feature is documented | Relevant upstream documentation, with version |
| Feature is implemented | Source code or implementation evidence |
| Feature works | Reproducible execution with a stated environment and result |
| Database is supported | Successful representative tests on that database |
| Standard is implemented | Relevant conformance evidence for the stated scope |
| Clinical meaning is preserved | Semantic reconciliation and appropriate clinical review |
| Software is production-ready | Context-specific operational evidence |
| Migration reduces costs | Measured or appropriately researched economic evidence |
| Migration improves patient outcomes | Appropriate clinical outcome evidence |

The weakest acceptable evidence for the claim must be shown as a limitation, not rounded up to a stronger
claim. For example, a repository README is evidence that a feature is documented, not that it works, and a
green unit test is not evidence that a clinical workflow is safe.

## Specific cautions for openEHR on SQL

These cautions apply to the Medblocks openEHR on SQL investigation and to any similar contract or
relational-projection approach:

- SQL compatibility does **not** establish openEHR conformance.
- Data-contract validation does **not** establish clinical correctness.
- Export functionality does **not** establish lossless migration.
- Support in an underlying dependency does **not** establish support in the complete implementation.
- A reference implementation does **not** establish production readiness.
- An experimental or vendor-maintained specification is **not** an officially adopted standard unless
  the relevant standards body has adopted it.
- Repository activity or popularity does **not** establish clinical maturity or safety.

Record the implementation version, specification status, tested database engines, template constructs,
terminology bindings, missing repository capabilities (such as versioning, audit, contributions, access
control and repository APIs), and what was not executed. Distinguish demonstrated, dependency-supported,
proposed, untested, unsupported and unknown capabilities. Verify the implementation licence and any
specification, template, generated-contract and terminology licences separately. See the current
upstream repository and specification before making claims:
<https://github.com/medblocks/openehr-on-sql> and <https://medblocks.com/openehr-on-sql/spec/>.

## Specific cautions for Medblocks, openFHIR and Strangler Fig

- Treat Medblocks as a potential upstream collaborator, not a mandatory supplier or an established
  partner. Verify ownership, repository location, archival status, licence, release history and current
  maintenance for each project individually. Do not treat an educational example as a maintained product.
- For openFHIR, confirm the current upstream organization and update the existing software record rather
  than creating a duplicate. Separate mapping-engine claims from clinical evidence.
- Do not infer that an institution used Strangler Fig merely because a migration was incremental.
  Document the boundary, routing or interface introduced, the retained legacy component, the replacement
  scope and the evidence used before any legacy retirement. A vendor migration or hosting change may be a
  different pattern.
- Treat data-first modernization, same-vendor coordination and vendor consolidation as research
  questions. Evidence that challenges OCC's architectural assumptions must be acknowledged, not
  dismissed; evidence that supports them must still be tested for alternative explanations.

## Review workflow

1. Start from the primary source or repository metadata. Check title, owner, version and date.
2. Classify each claim using the table above and record its evidence type.
3. Separate repository observations from execution, clinical review, independent reproduction and
   production evidence.
4. Keep unknown values unknown. Record blocked or inaccessible sources without inventing a result.
5. Publish limitations and counterevidence alongside positive findings.
6. Update existing records and relationships; do not create duplicate catalogues or competing maturity
   models.
7. Keep clinical authority and patient safety claims out of scope unless the relevant clinical evidence
   and review actually exist.
