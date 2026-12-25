# Postfiatd LoanSet evidence pack

LoanSet transactor rules at a pinned commit: transaction
format (type 80, delegatable, featureLendingProtocol) and
lending-dependency gate, overpayment-only specific flag,
preflight counterparty-signature, data, fee, principal,
rate, payment-total, interval, grace, and broker-ID rules,
counterparty signature check, per-signer base fee,
preclaim schedule-overflow, broker/owner/borrower, vault
maximum, precision, holding, and freeze checks, apply
vault funding, loan guards, debt and cover limits, reserve,
holding/auth, principal-minus-origination-fee split, loan
object creation, vault and broker accounting, sequence
rollover, directory links, and result codes.
Evidence: `evidence/2026-12-25-loanset/` (REPORT.md,
INDEX.md, harness/model.py, scripts/verify-upstream-pin.sh,
unedited logs, MANIFEST.sha256, clean-clone transcript
archived in repo; the clean-clone check also runs in CI).
CI: harness, upstream pin, manifest, tamper detection,
clean clone; separate tamper-abort expected-failure
workflow. `ci-evidence.md` at the repository root archives
the verification evidence for this pack: harness result and
digest, manifest and tamper checks, and clean-clone
evidence.
