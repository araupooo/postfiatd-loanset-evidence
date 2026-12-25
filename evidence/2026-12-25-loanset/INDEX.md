# Claim index — LoanSet

Pinned postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`.
Paths: transactors `src/xrpld/app/tx/detail/`, protocol
`include/xrpl/protocol/`. LoanSet.cpp/.h are transactor-detail
files unless pathed.

| Claim | Citation; harness case | Expected | Status |
|---|---|---|---|
| ttLOAN_SET=80 delegatable, ltLOAN=0x0089 (A1) | transactions.macro:1022-1043; ledger_entries.macro:559; tx_format_type80_delegatable_required_fields | format | verified |
| Universal + overpayment flags allowed (A1) | LoanSet.cpp:16-20; TxFlags.h:62,292,303-304; flags_overpayment_and_universal_allowed | tesSUCCESS | verified |
| Other flag bit invalid (A1) | TxFlags.h:303-304; flags_other_bit_invalid | temINVALID_FLAG | verified |
| Lending gate off (A1) | transactions.macro:1024; LoanSet.cpp:10-14; feature_lending_off_disabled | temDISABLED | verified |
| Inner batch, no counterparty (A2) | LoanSet.cpp:29-37; preflight_inner_batch_no_counterparty | temBAD_SIGNER | verified |
| No counterparty signature (A2) | LoanSet.cpp:46-50; preflight_no_counterparty_signature | temBAD_SIGNER | verified |
| Counterparty sig bad key (A2) | LoanSet.cpp:52-57; preflight_counterparty_sig_bad_key | temBAD_SIGNER | verified |
| Data over 256 (A2) | LoanSet.cpp:59-61; Protocol.h:261; preflight_data_too_long | temINVALID | verified |
| Negative service fee (A2) | LoanSet.cpp:62-67; preflight_negative_service_fee | temINVALID | verified |
| Principal zero (A2) | LoanSet.cpp:68-70; preflight_principal_zero | temINVALID | verified |
| Origination fee above principal (A2) | LoanSet.cpp:71-72; preflight_origination_fee_above_principal | temINVALID | verified |
| Interest rate above max (A2) | LoanSet.cpp:73-74; Protocol.h:159; preflight_interest_rate_above_max | temINVALID | verified |
| Overpayment fee above max (A2) | LoanSet.cpp:75-76; Protocol.h:152; preflight_overpayment_fee_above_max | temINVALID | verified |
| Late rate above max (A2) | LoanSet.cpp:77-78; Protocol.h:167; preflight_late_rate_above_max | temINVALID | verified |
| Close rate above max (A2) | LoanSet.cpp:79-80; Protocol.h:175; preflight_close_rate_above_max | temINVALID | verified |
| Overpayment rate above max (A2) | LoanSet.cpp:81-84; Protocol.h:183; preflight_overpayment_rate_above_max | temINVALID | verified |
| Payment total zero (A2) | LoanSet.cpp:86-88; preflight_payment_total_zero | temINVALID | verified |
| Interval below 60 (A2) | LoanSet.cpp:89-91; LoanSet.h:47; preflight_interval_below_minimum | temINVALID | verified |
| Grace above interval (A2) | LoanSet.cpp:92-99; preflight_grace_above_interval | temINVALID | verified |
| Grace below 60 (A2) | LoanSet.cpp:92-99; LoanSet.h:51; preflight_grace_below_default | temINVALID | verified |
| Zero broker ID (A2) | LoanSet.cpp:108-110; preflight_zero_broker_id | temINVALID | verified |
| Preflight defaults (A2) | LoanSet.cpp:22-113; preflight_defaults_ok | tesSUCCESS | verified |
| Base sign failure (A3) | LoanSet.cpp:115-120; checksign_base_failure_passthrough | temBAD_SIGNER | verified |
| No counter signer (A3) | LoanSet.cpp:122-135; checksign_no_counter_signer | temBAD_SIGNER | verified |
| Counterparty, no signature (A3) | LoanSet.cpp:136-138; checksign_counterparty_no_signature_ok | tesSUCCESS | verified |
| Bad counterparty signature (A3) | LoanSet.cpp:139-145; checksign_counterparty_bad_signature | temBAD_SIGNER | verified |
| Base fee, no counter sig (A3) | LoanSet.cpp:149-174; basefee_no_counterparty_signature | 10 | verified |
| Base fee, one signer (A3) | LoanSet.cpp:149-174; basefee_single_counterparty_signer | 20 | verified |
| Base fee, three signers (A3) | LoanSet.cpp:149-174; basefee_three_multisigners | 40 | verified |
| Grace overflow (A4) | LoanSet.cpp:223-228; preclaim_grace_overflow_killed | tecKILLED | verified |
| Interval overflow (A4) | LoanSet.cpp:230-235; preclaim_interval_overflow_killed | tecKILLED | verified |
| Schedule overflow (A4) | LoanSet.cpp:243-250; preclaim_schedule_overflow_killed | tecKILLED | verified |
| Broker missing (A4) | LoanSet.cpp:257-263; preclaim_broker_missing | tecNO_ENTRY | verified |
| Neither party is owner (A4) | LoanSet.cpp:264-271; preclaim_neither_party_is_broker_owner | tecNO_PERMISSION | verified |
| Borrower missing (A4) | LoanSet.cpp:273-282; preclaim_borrower_missing | terNO_ACCOUNT | verified |
| Vault at maximum (A4) | LoanSet.cpp:289-295; preclaim_vault_at_maximum | tecLIMIT_EXCEEDED | verified |
| Value precision loss (A4) | LoanSet.cpp:303-315; preclaim_value_precision_loss | tecPRECISION_LOSS | verified |
| Vault pseudo frozen (A4) | LoanSet.cpp:320-325; preclaim_vault_pseudo_frozen | tecFROZEN | verified |
| Borrower frozen (A4) | LoanSet.cpp:340-344; preclaim_borrower_frozen | tecFROZEN | verified |
| Preclaim ok (A4) | LoanSet.cpp:197-354; preclaim_ok | tesSUCCESS | verified |
| Insufficient vault available (A5) | LoanSet.cpp:396-402; apply_insufficient_vault_available | tecINSUFFICIENT_FUNDS | verified |
| Interest exceeds vault max (A5) | LoanSet.cpp:429-433; apply_interest_exceeds_vault_maximum | tecLIMIT_EXCEEDED | verified |
| Unrounded value (A5) | LoanSet.cpp:436-447; apply_unrounded_value_precision_loss | tecPRECISION_LOSS | verified |
| Debt above broker max (A5) | LoanSet.cpp:476-485; apply_debt_above_broker_maximum | tecLIMIT_EXCEEDED | verified |
| Insufficient cover (A5) | LoanSet.cpp:486-499; apply_insufficient_cover | tecINSUFFICIENT_FUNDS | verified |
| Insufficient reserve (A5) | LoanSet.cpp:501-509; apply_insufficient_reserve | tecINSUFFICIENT_RESERVE | verified |
| Sequence rollover (A5) | LoanSet.cpp:633-638; apply_sequence_rollover | tecMAX_SEQUENCE_REACHED | verified |
| Success split and due dates (A5) | LoanSet.cpp:563-607; apply_success_split_and_state | 900/100/next due | verified |
| Success vault/debt deltas (A5) | LoanSet.cpp:610-633; apply_success_vault_and_debt_deltas | -1000/+50/+1050 | verified |
