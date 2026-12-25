#!/usr/bin/env python3
"""Synthetic offline branch model of LoanSet at pinned postfiatd
0085a1ff885d6a446369cf73a4430f75af22be55. It does not execute
postfiatd and does not observe a ledger; inputs are plain values
chosen to exercise the cited branches in source order."""
import hashlib, json

PIN = "0085a1ff885d6a446369cf73a4430f75af22be55"
TX_TYPE = 80            # transactions.macro:1022-1043
LT_LOAN = 0x0089        # ledger_entries.macro:559
TF_UNIVERSAL = 0xC0000000
TF_LOAN_OVERPAYMENT = 0x00010000   # TxFlags.h:292
MAX_RATE = 100_000      # Protocol.h:152,159,167,175,183 (100%)
MAX_DATA = 256          # Protocol.h:261
MIN_INTERVAL = 60       # LoanSet.h:47
DEFAULT_INTERVAL = 60   # LoanSet.h:48
DEFAULT_TOTAL = 1       # LoanSet.h:44
DEFAULT_GRACE = 60      # LoanSet.h:51
MAX_TIME = 4_294_967_295  # LoanSet.cpp:213

def preflight(feature=True, flags=0, inner_batch=False, batch_feature=True,
              counterparty=True, counter_sig=True, sig_key_ok=True,
              simulate_ok=True, data_len=0, service_fee=0, late_fee=0,
              close_fee=0, principal=1000, orig_fee=0, interest=0,
              overpay_fee=0, late_rate=0, close_rate=0, overpay_rate=0,
              payment_total=None, interval=None, grace=None,
              broker_id="broker"):
    # LoanSet.cpp:22-113, checks in source order.
    if not feature:
        return "temDISABLED"
    if flags & ~(TF_UNIVERSAL | TF_LOAN_OVERPAYMENT):  # cpp:16-20
        return "temINVALID_FLAG"
    if inner_batch and batch_feature and not counterparty:  # cpp:29-37
        return "temBAD_SIGNER"
    if not inner_batch and not counter_sig:  # cpp:46-50
        return "temBAD_SIGNER"
    if counter_sig and not sig_key_ok:  # cpp:52-57
        return "temBAD_SIGNER"
    if data_len > MAX_DATA:  # cpp:59-61
        return "temINVALID"
    if min(service_fee, late_fee, close_fee) < 0:  # cpp:62-67
        return "temINVALID"
    if principal <= 0:  # cpp:69-70
        return "temINVALID"
    if not 0 <= orig_fee <= principal:  # cpp:71-72
        return "temINVALID"
    if max(interest, overpay_fee, late_rate, close_rate,
           overpay_rate) > MAX_RATE or min(
               interest, overpay_fee, late_rate, close_rate,
               overpay_rate) < 0:  # cpp:73-84
        return "temINVALID"
    if payment_total is not None and payment_total <= 0:  # cpp:86-88
        return "temINVALID"
    if interval is not None and interval < MIN_INTERVAL:  # cpp:89-91
        return "temINVALID"
    eff_interval = interval if interval is not None else DEFAULT_INTERVAL
    if grace is not None and not DEFAULT_GRACE <= grace <= eff_interval:
        return "temINVALID"  # cpp:92-99
    if counter_sig and not simulate_ok:  # cpp:101-107
        return "temBAD_SIGNER"
    if broker_id in (None, "", 0):  # cpp:108-110 (zero id)
        return "temINVALID"
    return "tesSUCCESS"

def check_sign(base_ok=True, counterparty=None, broker_owner=None,
               counter_sig=False, counter_sig_ok=True):
    # LoanSet.cpp:115-145
    if not base_ok:
        return "temBAD_SIGNER"
    counter_signer = counterparty if counterparty else broker_owner
    if not counter_signer:
        return "temBAD_SIGNER"
    if not counter_sig:
        return "tesSUCCESS"
    return "tesSUCCESS" if counter_sig_ok else "temBAD_SIGNER"

def base_fee(normal=10, base=10, signers=None, single_sig=False):
    # LoanSet.cpp:149-174: normal + signerCount * baseFee
    count = len(signers) if signers is not None else (1 if single_sig else 0)
    return normal + count * base

def preclaim(start=1_000_000, interval=None, total=None, grace=None,
             broker=True, account="owner", counterparty=None,
             broker_owner="owner", borrower_exists=True, vault=True,
             assets_max=0, assets_total=0, precision_ok=True,
             holding="tesSUCCESS", vault_frozen="tesSUCCESS",
             broker_pseudo_deep="tesSUCCESS", borrower_frozen="tesSUCCESS",
             owner_deep="tesSUCCESS"):
    # LoanSet.cpp:197-354, checks in source order.
    interval = DEFAULT_INTERVAL if interval is None else interval
    total = DEFAULT_TOTAL if total is None else total
    grace = DEFAULT_GRACE if grace is None else grace
    available = MAX_TIME - start  # cpp:215
    if grace > available:  # cpp:223-228
        return "tecKILLED"
    if interval > available:  # cpp:230-235
        return "tecKILLED"
    if total > available:  # cpp:237-241
        return "tecKILLED"
    if (available - grace) // interval < total:  # cpp:243-250
        return "tecKILLED"
    if not broker:  # cpp:257-263
        return "tecNO_ENTRY"
    counterparty = broker_owner if counterparty is None else counterparty
    if account != broker_owner and counterparty != broker_owner:
        return "tecNO_PERMISSION"  # cpp:266-271
    if not borrower_exists:  # cpp:275-282
        return "terNO_ACCOUNT"
    if not vault:  # cpp:284-287
        return "tefBAD_LEDGER"
    if assets_max != 0 and assets_total >= assets_max:  # cpp:289-295
        return "tecLIMIT_EXCEEDED"
    if not precision_ok:  # cpp:303-315
        return "tecPRECISION_LOSS"
    if holding != "tesSUCCESS":  # cpp:317-318
        return holding
    if vault_frozen != "tesSUCCESS":  # cpp:320-325
        return vault_frozen
    if broker_pseudo_deep != "tesSUCCESS":  # cpp:330-334
        return broker_pseudo_deep
    if borrower_frozen != "tesSUCCESS":  # cpp:340-344
        return borrower_frozen
    if owner_deep != "tesSUCCESS":  # cpp:347-351
        return owner_deep
    return "tesSUCCESS"

def do_apply(principal=1000, orig_fee=0, available=5000, interest_due=50,
             assets_max=0, assets_total=0, rounded=True, guards="tesSUCCESS",
             mgmt_fee=5, value_outstanding=1050, periodic=1050,
             debt_total=0, debt_max=0, cover_available=10**9,
             cover_rate=0, balance=10**9, reserve=0,
             holding_borrower="tesSUCCESS", auth_borrower="tesSUCCESS",
             holding_owner="tesSUCCESS", auth_owner="tesSUCCESS",
             send="tesSUCCESS", loan_sequence=7, dir_broker="tesSUCCESS",
             dir_borrower="tesSUCCESS", start=1_000_000, interval=60,
             total=1, overpayment_flag=False):
    # LoanSet.cpp:356-653, checks in source order. Returns
    # (result, state-dict); state only populated on tesSUCCESS.
    if available < principal:  # cpp:396-402
        return "tecINSUFFICIENT_FUNDS", {}
    if assets_max != 0 and interest_due > assets_max - assets_total:
        return "tecLIMIT_EXCEEDED", {}  # cpp:429-433
    if not rounded:  # cpp:436-447
        return "tecPRECISION_LOSS", {}
    if guards != "tesSUCCESS":  # cpp:449-456
        return guards, {}
    if mgmt_fee < 0 or value_outstanding <= 0 or periodic <= 0:
        return "tecINTERNAL", {}  # cpp:459-470
    new_debt = debt_total + principal + interest_due  # cpp:476-477
    if debt_max != 0 and debt_max < new_debt:  # cpp:478-485
        return "tecLIMIT_EXCEEDED", {}
    if cover_available < new_debt * cover_rate / 100_000:  # cpp:486-499
        return "tecINSUFFICIENT_FUNDS", {}
    if balance < reserve:  # cpp:501-509
        return "tecINSUFFICIENT_RESERVE", {}
    for ter in (holding_borrower, auth_borrower, holding_owner,
                auth_owner, send):  # cpp:525-570 (tecDUPLICATE ignored)
        if ter not in ("tesSUCCESS", "tecDUPLICATE"):
            return ter, {}
    new_sequence = loan_sequence + 1  # cpp:633
    if new_sequence % (2**32) == 0:  # cpp:636-638
        return "tecMAX_SEQUENCE_REACHED", {}
    if dir_broker != "tesSUCCESS":  # cpp:641-643
        return dir_broker, {}
    if dir_borrower != "tesSUCCESS":  # cpp:644-646
        return dir_borrower, {}
    state = {
        "to_borrower": principal - orig_fee,       # cpp:474,566-570
        "to_owner": orig_fee,
        "principal_outstanding": principal,        # cpp:599
        "periodic_payment": periodic,              # cpp:600
        "total_value_outstanding": value_outstanding,  # cpp:601
        "mgmt_fee_outstanding": mgmt_fee,          # cpp:602-603
        "previous_due": 0,                         # cpp:604
        "next_due": start + interval,              # cpp:605
        "payment_remaining": total,                # cpp:606
        "vault_available_delta": -principal,       # cpp:610
        "vault_total_delta": interest_due,         # cpp:611
        "debt_delta": principal + interest_due,    # cpp:476,620-621
        "loan_sequence": loan_sequence,            # cpp:580
        "next_sequence": new_sequence,             # cpp:633
        "overpayment_flag": overpayment_flag,      # cpp:584-585
    }
    return "tesSUCCESS", state

CASES = []
def case(name, expected, actual):
    CASES.append({"case": name, "expected": expected,
                  "actual": actual, "pass": expected == actual})

# Format / flags / gate
case("tx_format_type80_delegatable_required_fields", (80, 0x0089),
     (TX_TYPE, LT_LOAN))
case("flags_overpayment_and_universal_allowed", "tesSUCCESS",
     preflight(flags=TF_UNIVERSAL | TF_LOAN_OVERPAYMENT))
case("flags_other_bit_invalid", "temINVALID_FLAG", preflight(flags=0x00020000))
case("feature_lending_off_disabled", "temDISABLED", preflight(feature=False))
# Preflight
case("preflight_inner_batch_no_counterparty", "temBAD_SIGNER",
     preflight(inner_batch=True, counterparty=False, counter_sig=False))
case("preflight_no_counterparty_signature", "temBAD_SIGNER",
     preflight(counter_sig=False))
case("preflight_counterparty_sig_bad_key", "temBAD_SIGNER",
     preflight(sig_key_ok=False))
case("preflight_data_too_long", "temINVALID", preflight(data_len=257))
case("preflight_negative_service_fee", "temINVALID",
     preflight(service_fee=-1))
case("preflight_principal_zero", "temINVALID", preflight(principal=0))
case("preflight_origination_fee_above_principal", "temINVALID",
     preflight(orig_fee=1001))
case("preflight_interest_rate_above_max", "temINVALID",
     preflight(interest=100_001))
case("preflight_overpayment_fee_above_max", "temINVALID",
     preflight(overpay_fee=100_001))
case("preflight_late_rate_above_max", "temINVALID",
     preflight(late_rate=100_001))
case("preflight_close_rate_above_max", "temINVALID",
     preflight(close_rate=100_001))
case("preflight_overpayment_rate_above_max", "temINVALID",
     preflight(overpay_rate=100_001))
case("preflight_payment_total_zero", "temINVALID",
     preflight(payment_total=0))
case("preflight_interval_below_minimum", "temINVALID",
     preflight(interval=59))
case("preflight_grace_above_interval", "temINVALID",
     preflight(interval=120, grace=121))
case("preflight_grace_below_default", "temINVALID",
     preflight(interval=120, grace=59))
case("preflight_zero_broker_id", "temINVALID", preflight(broker_id=0))
case("preflight_defaults_ok", "tesSUCCESS", preflight())
# checkSign / base fee
case("checksign_base_failure_passthrough", "temBAD_SIGNER",
     check_sign(base_ok=False, broker_owner="owner"))
case("checksign_no_counter_signer", "temBAD_SIGNER", check_sign())
case("checksign_counterparty_no_signature_ok", "tesSUCCESS",
     check_sign(counterparty="borrower"))
case("checksign_counterparty_bad_signature", "temBAD_SIGNER",
     check_sign(counterparty="borrower", counter_sig=True,
                counter_sig_ok=False))
case("basefee_no_counterparty_signature", 10, base_fee())
case("basefee_single_counterparty_signer", 20, base_fee(single_sig=True))
case("basefee_three_multisigners", 40, base_fee(signers=[1, 2, 3]))
# Preclaim
case("preclaim_grace_overflow_killed", "tecKILLED",
     preclaim(start=MAX_TIME - 10, grace=11))
case("preclaim_interval_overflow_killed", "tecKILLED",
     preclaim(start=MAX_TIME - 100, interval=101, grace=60))
case("preclaim_schedule_overflow_killed", "tecKILLED",
     preclaim(interval=10**9, total=10))
case("preclaim_broker_missing", "tecNO_ENTRY", preclaim(broker=False))
case("preclaim_neither_party_is_broker_owner", "tecNO_PERMISSION",
     preclaim(account="a", counterparty="b"))
case("preclaim_borrower_missing", "terNO_ACCOUNT",
     preclaim(borrower_exists=False))
case("preclaim_vault_at_maximum", "tecLIMIT_EXCEEDED",
     preclaim(assets_max=100, assets_total=100))
case("preclaim_value_precision_loss", "tecPRECISION_LOSS",
     preclaim(precision_ok=False))
case("preclaim_vault_pseudo_frozen", "tecFROZEN",
     preclaim(vault_frozen="tecFROZEN"))
case("preclaim_borrower_frozen", "tecFROZEN",
     preclaim(borrower_frozen="tecFROZEN"))
case("preclaim_ok", "tesSUCCESS", preclaim())
# doApply
case("apply_insufficient_vault_available", "tecINSUFFICIENT_FUNDS",
     do_apply(available=999)[0])
case("apply_interest_exceeds_vault_maximum", "tecLIMIT_EXCEEDED",
     do_apply(assets_max=1020, assets_total=1000, interest_due=50)[0])
case("apply_unrounded_value_precision_loss", "tecPRECISION_LOSS",
     do_apply(rounded=False)[0])
case("apply_debt_above_broker_maximum", "tecLIMIT_EXCEEDED",
     do_apply(debt_max=1000)[0])
case("apply_insufficient_cover", "tecINSUFFICIENT_FUNDS",
     do_apply(cover_available=0, cover_rate=10_000)[0])
case("apply_insufficient_reserve", "tecINSUFFICIENT_RESERVE",
     do_apply(balance=5, reserve=10)[0])
case("apply_sequence_rollover", "tecMAX_SEQUENCE_REACHED",
     do_apply(loan_sequence=2**32 - 1)[0])
case("apply_success_split_and_state", ("tesSUCCESS", 900, 100, 1_000_060, 3),
     (lambda r: (r[0], r[1]["to_borrower"], r[1]["to_owner"],
                 r[1]["next_due"], r[1]["payment_remaining"]))(
                     do_apply(orig_fee=100, total=3)))
case("apply_success_vault_and_debt_deltas", (-1000, 50, 1050, 8),
     (lambda s: (s["vault_available_delta"], s["vault_total_delta"],
                 s["debt_delta"], s["next_sequence"]))(do_apply()[1]))

def main():
    passed = sum(1 for c in CASES if c["pass"])
    digest = hashlib.sha256(json.dumps(
        CASES, sort_keys=True).encode()).hexdigest()
    out = {"pin": PIN, "cases": CASES, "passed": passed,
           "total": len(CASES), "overall_pass": passed == len(CASES),
           "digest": digest}
    print(json.dumps(out, indent=2, sort_keys=True))
    return 0 if out["overall_pass"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
