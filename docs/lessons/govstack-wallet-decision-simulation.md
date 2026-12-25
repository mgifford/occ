# GovStack Wallet decision-simulation lessons

Date: 2026-12-22. Evidence:
[GovStack phase 2 Wallet handover](../handover/2026-12-22-govstack-phase-2-wallet.md),
[issue #181](https://github.com/mgifford/occ/issues/181) and
[`demo/govstack-wallet/`](../../demo/govstack-wallet/README.md).

1. **A synthetic decision model is not a wallet test.** Record `synthetic_only: true` and keep
   wallet, cryptographic, clinical, accessibility and trust-network validation explicitly false.
   Do not add a simulated pass to a product assessment or an independent-reproduction claim.
2. **Compute from inputs, not expectations.** Evaluate the input before comparing with the expected
   result. A deliberate extra disclosed field must fail; a changed expected value or a changed input
   must show that the runner is not echoing the fixture table. Publish the extra-field control.
3. **Make a freshness boundary explicit and test both sides.** State whether the limit is inclusive;
   test just inside, exactly at, and one second outside. Age beyond the limit makes verification
   *unknown*, not a negative eligibility decision. The interval is illustrative, not clinical or
   legal policy.
4. **Unknown is not denial of care or school.** Every unknown path offers an assisted route, discloses
   no fields and says it is not an exclusion. A denial is different from an unknown result.
5. **Simulated accessibility is only a channel choice.** Paper or assisted routes can show the same
   minimum-claim rule in a model, but keyboard, screen reader, plain language, language change and
   assisted-service scripts still need a person and recorded evidence. Leave the scripts pending.
6. **Share the synthetic identifiers.** One subject, credential, certificate, issued version,
   clinical record and grant id across the Wallet simulation and the Document Management profile
   prevent the two decision models from drifting apart.
