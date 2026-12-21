# CaboLabs EHRServer LHR run: correction stored but a stale version returned

Status: point-in-time review, 2026-12-21. This is a local automated API test and a recorded
partial result, not independent verification or a product-wide assessment.

## Scope and versions

- Requirement: [OCC-LHR-R001](../../data/requirements.json), using the shared
  [OCC-LHR-R001 kit](../assurance/occ-lhr-r001-test-kit.md) and its synthetic fixture.
- Software: CaboLabs EHRServer, built for production as version 2.3 from source commit
  `ca4088c6e78fb458346e1591b542f79532690400` (last upstream commit 2023-03-13).
- Environment: disposable local Tomcat-compatible Java 8 process after a Grails 3.3.10 WAR build;
  MySQL 8.0 in place of the upstream MySQL 5.7 compose image, which has no ARM64 manifest here.
  The database was reset with `create-drop` for the run. Only the REST API was used for the test.
- Fixture: the same synthetic blood-pressure contact and OPT as the EHRbase run. The CaboLabs
  copy of the OPT adds one XML namespace declaration (`xmlns:xs`) so its XSD validator accepts the
  existing `xsi:type="xs:string"` nodes. No model, term or value changed. The run record has all
  fixture and template SHA-256 digests.

The exact report is
[`demo/lhr-assessment/evidence/cabolabs-run.json`](../../demo/lhr-assessment/evidence/cabolabs-run.json).
It is reproducible with [`tools/lhr_assessment_cabolabs.py`](../../tools/lhr_assessment_cabolabs.py).

## What passed

The clean run passed 13 of its 14 checks:

- synthetic fixture and template digests matched;
- authentication and the indexed OPT were available;
- an EHR was created (201) and the first composition was accepted (201);
- the first version could be read back with systolic 118 and diastolic 76 mm[Hg];
- the first version's audit exposed time, system, committer and contribution;
- the correction was accepted as version 2 (201), with preceding version 1, change type
  `MODIFICATION`, and `lastVersion` true;
- version 1 was still retrievable after the correction;
- the composition list reported `lastVersion` true with version 2 as its parent; and
- the contributions endpoint listed both version UIDs.

## What failed

`corrected_version_retrievable` failed. After the server accepted version 2, a
`GET /rest/v1/compositions/{composition_uid}` still returned version 1's UID, creation audit and
systolic value **118**. The corrected value is **120**.

The other active record is consistent with the accepted correction: the composition list reports
`lastVersion: true` with `parent` set to version 2, and `/rest/v1/ehrs/{ehr_uid}/contributions`
lists both version UIDs. A direct read of the disposable database showed two composition-index rows
with the same composition UID (one marked not last, one marked last) and two version rows. The two
stored version files contain systolic 118 with `creation` and systolic 120 with `modification`.

So the evidence does not show that the correction was lost. It shows that the documented
single-composition endpoint returned the earlier version after a successful correction. We did not
find a documented REST route for fetching a specified version, and did not patch or contact the
upstream project.

## Disposition

Record `starter-cabolabs-ehrserver-lhr` as **partial** for `OCC-LHR-R001` at
`2.3+source.ca4088c6`: the creation, read-back, audit and new-version checks passed; the test's
required "retrieve both versions" step did not. This is a local automated `api-test` with
`assessor_independence: none`, not independent verification. It is not a finding that the stored
version is absent, and it is not a clinical, security, accessibility or procurement judgment.

The companion [EHRbase run](../../demo/lhr-assessment/evidence/ehrbase-run.json) passed all 11 of
its checks. Both records remain scoped to one requirement, one synthetic composition and one tested
version. Repeating the kit independently, or reporting the retrieval issue upstream, needs
maintainer review and approval.

## Records

- [CaboLabs adapter run report](../../demo/lhr-assessment/evidence/cabolabs-run.json)
- [Local storage corroboration](../../demo/lhr-assessment/evidence/cabolabs-storage-check.json)
- [Test kit method](../assurance/occ-lhr-r001-test-kit.md)
- [Assessment record](../../data/assessments.json)
- [Assessment programme](../assurance/assessment-programme.md)
