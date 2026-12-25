# Postfiatd LoanSet evidence pack

Pinned postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`.
[FAKTA] Every source claim below was read at that commit in a
local checkout and cited by file and line. [ANALISIS] The
harness is a synthetic branch model of those citations; it
does not execute postfiatd and does not observe a ledger.
[ESTIMASI] No live-network quantities are estimated.

Paths: transactors `src/xrpld/app/tx/detail/`, protocol
`include/xrpl/protocol/`. LoanSet.cpp/.h are transactor-detail
files unless pathed.

## A1. Format, feature gate, flags, defaults

[FAKTA] `ttLOAN_SET` is transaction type 80, delegatable,
gated on `featureLendingProtocol`, marked
`mayAuthorizeMPT | mustModifyVault`, with required
`sfLoanBrokerID` and `sfPrincipalRequested` and optional
`sfData`, `sfCounterparty`, `sfCounterpartySignature`, the
four fee fields, the four rate fields, `sfPaymentTotal`,
`sfPaymentInterval`, and `sfGracePeriod`
(`include/xrpl/protocol/detail/transactions.macro:1022-1043`).
The created object is `ltLOAN` (0x0089)
(`include/xrpl/protocol/detail/ledger_entries.macro:559`).
[FAKTA] The class derives from `Transactor` with a `Normal`
consequences factory and overrides `checkExtraFeatures`,
`getFlagsMask`, `preflight`, `checkSign`,
`calculateBaseFee`, `getValueFields`, `preclaim`, and
`doApply` (`LoanSet.h:9-40`).
[FAKTA] `checkExtraFeatures` delegates to
`checkLendingProtocolDependencies` (`LoanSet.cpp:10-14`), so
the lending-protocol dependency check is an extra gate beyond
the macro feature. [ANALISIS] The harness models the combined
gate as a single boolean returning `temDISABLED`; the
dependency internals are not modelled.
[FAKTA] `getFlagsMask` returns `tfLoanSetMask`
(`LoanSet.cpp:16-20`), defined as
`~(tfUniversal | tfLoanOverpayment)`
(`include/xrpl/protocol/TxFlags.h:303-304`), with
`tfLoanOverpayment = 0x00010000` (`TxFlags.h:292`) and
`tfUniversal` the canonical-signature/inner-batch pair
(`TxFlags.h:62`). Any other flag bit is therefore invalid,
while the overpayment flag is the one LoanSet-specific bit.
[FAKTA] Defaults: minimum and default payment total are 1
(`LoanSet.h:43-45`), minimum and default payment interval
are 60 (`LoanSet.h:47-49`), and the default grace period is
60 (`LoanSet.h:51-52`).

## A2. Preflight

[FAKTA] Preflight runs in this order (`LoanSet.cpp:22-113`).
An inner Batch transaction with `featureBatch` enabled and no
`sfCounterparty` returns `temBAD_SIGNER`
(`LoanSet.cpp:29-37`). A non-inner transaction without a
counterparty signature returns `temBAD_SIGNER`
(`LoanSet.cpp:46-50`); a present signature is checked for a
valid signing key (`LoanSet.cpp:52-57`) and later for
simulate-key rules (`LoanSet.cpp:101-107`).
[FAKTA] Non-empty `sfData` longer than
`maxDataPayloadLength` (256, `include/xrpl/protocol/Protocol.h:261`)
returns `temINVALID` (`LoanSet.cpp:59-61`). Negative
`sfLoanServiceFee`, `sfLatePaymentFee`, or `sfClosePaymentFee`
returns `temINVALID` (`LoanSet.cpp:62-67`).
[FAKTA] `sfPrincipalRequested` must be positive, and
`sfLoanOriginationFee` must lie within the principal
(`LoanSet.cpp:68-72`). Each rate is range-checked:
`sfInterestRate`, `sfOverpaymentFee`, `sfLateInterestRate`,
`sfCloseInterestRate`, and `sfOverpaymentInterestRate`
against maxima that are all 100% (100000 tenth-bips)
(`LoanSet.cpp:73-84`;
`include/xrpl/protocol/Protocol.h:152,159,167,175,183`).
[FAKTA] A present `sfPaymentTotal` of zero or less returns
`temINVALID` (`LoanSet.cpp:86-88`). A present
`sfPaymentInterval` below the 60 minimum returns
`temINVALID` (`LoanSet.cpp:89-91`); otherwise the grace
period must lie between the 60 default and the effective
interval (`LoanSet.cpp:92-99`). A zero `sfLoanBrokerID`
returns `temINVALID` (`LoanSet.cpp:108-110`). Success is
`tesSUCCESS` (`LoanSet.cpp:112`).
[ANALISIS] Because the origination fee is bounded by the
principal, the amount later sent to the borrower
(principal minus fee, A5) cannot be negative on this path.

## A3. Counterparty signature check and base fee

[FAKTA] `checkSign` first runs the base-class check and
returns its error unchanged (`LoanSet.cpp:115-120`). The
counter signer is `sfCounterparty` if present, else the
loan broker's `sfOwner` if the broker exists, else none;
no counter signer returns `temBAD_SIGNER`
(`LoanSet.cpp:122-135`). With no counterparty signature the
check succeeds (`LoanSet.cpp:136-138`); otherwise the
signature is verified against the counter signer
(`LoanSet.cpp:139-145`).
[FAKTA] `calculateBaseFee` adds one base fee per
counterparty signer to the normal cost: the multisigner
array size if `sfSigners` is present, else 1 if a single
`sfTxnSignature` is present, else 0
(`LoanSet.cpp:149-174`). [ESTIMASI] With a synthetic normal
cost and base fee of 10 each, zero/one/three counterparty
signers give 10/20/40 in the harness.
[FAKTA] `getValueFields` lists principal, origination fee,
service fee, late payment fee, and close payment fee, and
explicitly excludes the overpayment fee as a rate
(`LoanSet.cpp:176-188`); this list drives both precision
checks in A4 and A5.

## A4. Preclaim

[FAKTA] Preclaim first checks schedule overflow against the
uint32 time limit 4294967295 (`LoanSet.cpp:197-215`): grace
period, interval, or total individually exceeding the
remaining time, or `(remaining - grace) / interval < total`,
each return `tecKILLED` (`LoanSet.cpp:223-250`; code 150,
`include/xrpl/protocol/TER.h:316`). Defaults from A1 fill
absent interval/total/grace (`LoanSet.cpp:217-221`).
[FAKTA] A missing loan broker returns `tecNO_ENTRY`
(`LoanSet.cpp:257-263`). The counterparty defaults to the
broker owner, and if neither the account nor the
counterparty is the broker owner the result is
`tecNO_PERMISSION` (`LoanSet.cpp:264-271`). The borrower is
the account when the counterparty is the owner, else the
counterparty; a missing borrower returns `terNO_ACCOUNT`
(`LoanSet.cpp:273-282`). A missing vault is `tefBAD_LEDGER`
(`LoanSet.cpp:284-287`).
[FAKTA] A vault whose non-zero `sfAssetsMaximum` is already
reached by `sfAssetsTotal` returns `tecLIMIT_EXCEEDED`
(`LoanSet.cpp:289-295`; code 195, `TER.h:361`). Any value
field (A3) not representable in the vault asset type
returns `tecPRECISION_LOSS` (`LoanSet.cpp:303-315`; code
197, `TER.h:363`). Holding-creation capability is checked
next and its error returned (`LoanSet.cpp:317-318`).
[FAKTA] Freeze checks follow in order, each returning its
error unchanged: vault pseudo-account frozen
(`LoanSet.cpp:320-325`), broker pseudo-account deep-frozen
(`LoanSet.cpp:330-334`), borrower frozen
(`LoanSet.cpp:340-344`), broker owner deep-frozen
(`LoanSet.cpp:347-351`). Success is `tesSUCCESS`
(`LoanSet.cpp:353`).

## A5. Apply: funding, guards, creation, accounting

[FAKTA] Apply re-loads broker, broker owner, vault,
borrower, and broker pseudo-account; any missing object is
`tefBAD_LEDGER` (`LoanSet.cpp:356-391`). If vault
`sfAssetsAvailable` is below the principal the result is
`tecINSUFFICIENT_FUNDS` (`LoanSet.cpp:396-402`; code 159,
`TER.h:325`).
[FAKTA] Loan properties are computed from asset, principal,
interest rate, interval, total, broker management fee rate,
and vault scale (`LoanSet.cpp:404-418`), and the initial
loan state from value outstanding, principal, and management
fee due (`LoanSet.cpp:420-423`). Interest due that would
push the vault past a non-zero maximum returns
`tecLIMIT_EXCEEDED` (`LoanSet.cpp:429-433`). A value field
not rounded at the loan scale returns `tecPRECISION_LOSS`
(`LoanSet.cpp:436-447`). Loan guards are checked and their
error returned (`LoanSet.cpp:449-456`). Negative management
fee, non-positive value outstanding, or non-positive
periodic payment returns `tecINTERNAL`
(`LoanSet.cpp:459-470`).
[FAKTA] The borrower receives principal minus origination
fee (`LoanSet.cpp:472-474`). New debt is principal plus
interest due; exceeding a non-zero broker `sfDebtMaximum`
returns `tecLIMIT_EXCEEDED` (`LoanSet.cpp:476-485`).
Cover available below the upward-rounded minimum cover rate
on the new debt total returns `tecINSUFFICIENT_FUNDS`
(`LoanSet.cpp:486-499`). The borrower's owner count is
incremented and a balance below the resulting reserve
returns `tecINSUFFICIENT_RESERVE` (`LoanSet.cpp:501-509`;
code 141, `TER.h:307`).
[FAKTA] Empty holdings are created for borrower and, when
the origination fee is non-zero, broker owner, ignoring
`tecDUPLICATE`, with strong-authorization checks
(`LoanSet.cpp:525-561`). Funds move in one multi-send from
the vault pseudo-account, waiving transfer fee: borrower
gets principal minus fee, owner gets the fee
(`LoanSet.cpp:563-570`).
[FAKTA] The loan object is keyed by broker ID and current
loan sequence (`LoanSet.cpp:576-578`), records scale, start
date (parent close time, `LoanSet.cpp:191-195`), interval,
sequence, broker, and borrower (`LoanSet.cpp:587-593`),
copies the overpayment flag to `lsfLoanOverpayment` and the
fee/rate/grace fields from the transaction
(`LoanSet.cpp:594-598`), and initializes principal
outstanding, periodic payment, total value outstanding,
management fee outstanding, previous due date 0, next due
date start plus interval, and payments remaining
(`LoanSet.cpp:599-607`) before insertion
(`LoanSet.cpp:608`).
[FAKTA] Vault available decreases by the principal and
vault total increases by interest due
(`LoanSet.cpp:610-618`). Broker debt total increases by
principal plus interest, broker owner count increments, and
the loan sequence increments, with rollover to zero
returning `tecMAX_SEQUENCE_REACHED` (`LoanSet.cpp:620-638`;
code 154, `TER.h:320`). The loan is linked into the broker
pseudo-account and borrower directories
(`LoanSet.cpp:641-646`), assets are associated
(`LoanSet.cpp:648-650`), and the result is `tesSUCCESS`
(`LoanSet.cpp:652`).
[ESTIMASI] Synthetic worked example in the harness:
principal 1000, origination fee 100, interest due 50 sends
900 to the borrower and 100 to the owner, moves vault
available by -1000 and total by +50, and adds 1050 of debt.

## A6. Result codes, negative cases, limits

[FAKTA] Preflight negatives are `temBAD_SIGNER` and
`temINVALID` (A2); signature negatives are `temBAD_SIGNER`
(A3). Preclaim negatives are `tecKILLED`, `tecNO_ENTRY`,
`tecNO_PERMISSION`, `terNO_ACCOUNT`, `tefBAD_LEDGER`,
`tecLIMIT_EXCEEDED`, `tecPRECISION_LOSS`, and the returned
holding/freeze errors (A4). Apply negatives are
`tefBAD_LEDGER`, `tecINSUFFICIENT_FUNDS`,
`tecLIMIT_EXCEEDED`, `tecPRECISION_LOSS`, the returned guard
error, `tecINTERNAL`, `tecINSUFFICIENT_RESERVE`, returned
holding/auth/send errors, `tecMAX_SEQUENCE_REACHED`, and
returned directory-link errors (A5).
[ANALISIS] The harness models branch order and arithmetic
splits only. It does not model lending-dependency internals,
signature cryptography, numeric-range helper internals,
loan-property/interest mathematics, freeze/holding/auth
internals, reserve pricing, or directory mechanics; those
enter as labelled synthetic inputs. No claim is made about
enablement on any live network.
