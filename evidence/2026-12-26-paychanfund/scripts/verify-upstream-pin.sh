#!/usr/bin/env bash
# Anchors-only check: this script verifies that the pinned upstream commit
# exists and that the source anchors cited in REPORT.md are present at that
# commit. It does not build or execute upstream code and does not verify
# behaviour beyond the presence of those anchors.
set -euo pipefail

PIN="0085a1ff885d6a446369cf73a4430f75af22be55"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

git init -q "$WORK/repo"
git -C "$WORK/repo" remote add origin https://github.com/postfiatorg/postfiatd.git
git -C "$WORK/repo" fetch -q --depth 1 origin "$PIN"
git -C "$WORK/repo" checkout -q FETCH_HEAD

HEAD="$(git -C "$WORK/repo" rev-parse HEAD)"
if [ "$HEAD" != "$PIN" ]; then
  echo "PIN MISMATCH: HEAD=$HEAD expected=$PIN" >&2
  exit 1
fi
echo "PIN VERIFIED: $PIN"

cd "$WORK/repo"
grep -n "PayChanFund::makeTxConsequences" src/xrpld/app/tx/detail/PayChan.cpp
grep -n "PayChanFund::getFlagsMask" src/xrpld/app/tx/detail/PayChan.cpp
grep -n "PayChanFund::preflight" src/xrpld/app/tx/detail/PayChan.cpp
grep -n "PayChanFund::doApply" src/xrpld/app/tx/detail/PayChan.cpp
grep -n "temBAD_AMOUNT" src/xrpld/app/tx/detail/PayChan.cpp
grep -n "tecNO_ENTRY" src/xrpld/app/tx/detail/PayChan.cpp
grep -n "tecNO_PERMISSION" src/xrpld/app/tx/detail/PayChan.cpp
grep -n "temBAD_EXPIRATION" src/xrpld/app/tx/detail/PayChan.cpp
grep -n "tecINSUFFICIENT_RESERVE" src/xrpld/app/tx/detail/PayChan.cpp
grep -n "tecUNFUNDED" src/xrpld/app/tx/detail/PayChan.cpp
grep -n "tecNO_DST" src/xrpld/app/tx/detail/PayChan.cpp
grep -n "closeChannel" src/xrpld/app/tx/detail/PayChan.cpp
grep -n "fixPayChanRecipientOwnerDir" src/xrpld/app/tx/detail/PayChan.cpp
grep -n "ttPAYCHAN_FUND, 14" include/xrpl/protocol/detail/transactions.macro
grep -n "sfChannel, soeREQUIRED" include/xrpl/protocol/detail/transactions.macro
grep -n "using PaymentChannelFund = PayChanFund" src/xrpld/app/tx/detail/PayChan.h
grep -n "ltPAYCHAN, 0x0078" include/xrpl/protocol/detail/ledger_entries.macro
grep -n "sfChannel,                  UINT256,   22" include/xrpl/protocol/detail/sfields.macro
grep -n "getTxFeature" src/libxrpl/protocol/Permissions.cpp

echo "UPSTREAM PIN CHECK PASS"
