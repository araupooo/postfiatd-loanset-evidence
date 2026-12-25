#!/usr/bin/env bash
# Verify the pinned upstream commit and grep LoanSet anchor symbols.
# Anchors are spot checks only; they do not verify every cited line.
set -euo pipefail
PIN=0085a1ff885d6a446369cf73a4430f75af22be55
WORK="$(mktemp -d)"
git init -q "$WORK"
cd "$WORK"
git remote add origin https://github.com/postfiatorg/postfiatd.git
git fetch -q --depth 1 origin "$PIN"
git checkout -q FETCH_HEAD
HEAD_SHA="$(git rev-parse HEAD)"
echo "$HEAD_SHA"
test "$HEAD_SHA" = "$PIN"
echo "PIN VERIFIED: HEAD == $PIN"
grep -n "LoanSet::checkExtraFeatures" src/xrpld/app/tx/detail/LoanSet.cpp
grep -n "LoanSet::getFlagsMask" src/xrpld/app/tx/detail/LoanSet.cpp
grep -n "LoanSet::preflight" src/xrpld/app/tx/detail/LoanSet.cpp
grep -n "LoanSet::checkSign" src/xrpld/app/tx/detail/LoanSet.cpp
grep -n "LoanSet::calculateBaseFee" src/xrpld/app/tx/detail/LoanSet.cpp
grep -n "LoanSet::getValueFields" src/xrpld/app/tx/detail/LoanSet.cpp
grep -n "LoanSet::preclaim" src/xrpld/app/tx/detail/LoanSet.cpp
grep -n "LoanSet::doApply" src/xrpld/app/tx/detail/LoanSet.cpp
grep -n "TRANSACTION(ttLOAN_SET, 80, LoanSet," include/xrpl/protocol/detail/transactions.macro
grep -n "tfLoanSetMask" include/xrpl/protocol/TxFlags.h
grep -n "LEDGER_ENTRY(ltLOAN, 0x0089, Loan, loan," include/xrpl/protocol/detail/ledger_entries.macro
grep -n "tecKILLED = 150" include/xrpl/protocol/TER.h
echo "UPSTREAM PIN CHECK PASS"
