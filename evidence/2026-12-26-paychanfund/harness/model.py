#!/usr/bin/env python3
"""Synthetic branch model of PayChanFund (PaymentChannelFund) at a pinned commit.

This harness is synthetic: it does NOT execute postfiatd, does not build or
link any upstream code, and observes no ledger. It mirrors, in pure Python
(standard library only), the branch order read from the pinned source:
the absent feature gate, the fix1543-dependent flag mask and base
extra-feature check in generic preflight, the transactor's own preflight,
generic preclaim checks with the base (no-op) preclaim, doApply (channel
peek, deadline-triggered close, owner permission, expiration extension,
account re-read, reserve and funds checks, destination existence, amount
transfer), and the closeChannel helper (owner directory, recipient
directory under its fix, refund, owner count, erase). Result strings are
the TER names used by that source; one label ("format_rejected") is a
modelling label for a path where the source produces no TER at all, and
is marked as such in the report. Amounts are modelled in drops.
"""

import hashlib
import json
import sys

PIN = "0085a1ff885d6a446369cf73a4430f75af22be55"

TF_FULLY_CANONICAL_SIG = 0x80000000
TF_INNER_BATCH_TXN = 0x40000000
TF_UNIVERSAL = TF_FULLY_CANONICAL_SIG | TF_INNER_BATCH_TXN
UNIVERSAL_MASK = (~TF_UNIVERSAL) & 0xFFFFFFFF

# (field, style): the type-specific fields, then common fields.
TX_FIELDS = (
    ("sfChannel", "soeREQUIRED"),
    ("sfAmount", "soeREQUIRED"),
    ("sfExpiration", "soeOPTIONAL"),
    ("sfTransactionType", "soeREQUIRED"),
    ("sfFlags", "soeOPTIONAL"),
    ("sfSourceTag", "soeOPTIONAL"),
    ("sfAccount", "soeREQUIRED"),
    ("sfSequence", "soeREQUIRED"),
    ("sfPreviousTxnID", "soeOPTIONAL"),
    ("sfLastLedgerSequence", "soeOPTIONAL"),
    ("sfAccountTxnID", "soeOPTIONAL"),
    ("sfFee", "soeREQUIRED"),
    ("sfOperationLimit", "soeOPTIONAL"),
    ("sfMemos", "soeOPTIONAL"),
    ("sfSigningPubKey", "soeREQUIRED"),
    ("sfTicketSequence", "soeOPTIONAL"),
    ("sfTxnSignature", "soeOPTIONAL"),
    ("sfSigners", "soeOPTIONAL"),
    ("sfNetworkID", "soeOPTIONAL"),
    ("sfDelegate", "soeOPTIONAL"),
)

ALL_REQUIRED = frozenset(
    name for name, style in TX_FIELDS if style == "soeREQUIRED")


def format_check(present_fields):
    for name, style in TX_FIELDS:
        if style == "soeREQUIRED" and name not in present_fields:
            return "format_rejected"
    return "format_ok"


def gate(amendment=None, enabled=False):
    """invokePreflight feature gate. This type's amendment is uint256{},
    which getTxFeature maps to no feature, so no temDISABLED can fire."""
    if amendment is not None and not enabled:
        return "temDISABLED"
    return "tesSUCCESS"


def check_extra_features():
    """No override in PayChanFund: the base implementation is true."""
    return True


def flags_mask(fix1543=True):
    """PayChanFund::getFlagsMask: fix1543 ? tfUniversalMask : 0,
    where 0 means allow any flags."""
    return UNIVERSAL_MASK if fix1543 else 0


def flag_check(flags, fix1543=True, feature_batch=True):
    if flags & flags_mask(fix1543):
        return "temINVALID_FLAG"
    if flags & TF_INNER_BATCH_TXN and not feature_batch:
        return "temINVALID_FLAG"
    return "tesSUCCESS"


def own_preflight(is_xrp=True, amount=1000):
    """PayChanFund::preflight: non-XRP or non-positive amount only."""
    if not is_xrp or amount <= 0:
        return "temBAD_AMOUNT"
    return "tesSUCCESS"


def base_preclaim():
    """No PayChanFund::preclaim is declared, so the base Transactor
    preclaim applies: it does nothing and returns tesSUCCESS."""
    return "tesSUCCESS"


def close_channel(owner_dir_ok=True, destination_node_present=False,
                  fix_recipient_dir=True, destination_dir_ok=True,
                  owner_account_present=True, channel_amount=1000,
                  channel_balance=300, owner_balance=5000,
                  owner_count=3):
    """closeChannel helper in source order. Returns (result, effects,
    info). The recipient directory is removed only when its node field
    is present and fixPayChanRecipientOwnerDir is enabled."""
    effects = []
    info = {"owner_balance": owner_balance, "owner_count": owner_count,
            "erased": False, "refund": 0}
    if not owner_dir_ok:
        return ("tefBAD_LEDGER", tuple(effects), info)
    effects.append("remove_owner_dir")
    if destination_node_present and fix_recipient_dir:
        if not destination_dir_ok:
            return ("tefBAD_LEDGER", tuple(effects), info)
        effects.append("remove_destination_dir")
    if not owner_account_present:
        return ("tefINTERNAL", tuple(effects), info)
    refund = channel_amount - channel_balance
    info["refund"] = refund
    info["owner_balance"] = owner_balance + refund
    effects.append("refund_owner")
    info["owner_count"] = owner_count - 1
    effects.append("owner_count_minus_1")
    effects.append("erase_channel")
    info["erased"] = True
    return ("tesSUCCESS", tuple(effects), info)


def do_apply(channel_present=True, src="alice", tx_account="alice",
             destination="bob", close_time=1000, cancel_after=None,
             expiration=None, extend=None, settle_delay=100,
             amount=250, owner_account_present=True,
             owner_balance=5000, reserve=100, destination_exists=True,
             channel_amount=1000, channel_balance=300,
             owner_count=3, **close_kwargs):
    """PayChanFund::doApply in source order. Returns (result, effects,
    info). The expiration write, when present, happens before the
    account, reserve, and destination checks, so its effect is recorded
    even on those later failures."""
    effects = []
    info = {"expiration": expiration, "channel_amount": channel_amount,
            "channel_balance": channel_balance,
            "owner_balance": owner_balance, "owner_count": owner_count,
            "erased": False, "refund": 0}
    if not channel_present:
        return ("tecNO_ENTRY", tuple(effects), info)
    if ((cancel_after is not None and close_time >= cancel_after)
            or (expiration is not None and close_time >= expiration)):
        result, close_effects, close_info = close_channel(
            channel_amount=channel_amount,
            channel_balance=channel_balance,
            owner_balance=owner_balance, owner_count=owner_count,
            **close_kwargs)
        info.update(close_info)
        return (result, tuple(close_effects), info)
    if src != tx_account:
        return ("tecNO_PERMISSION", tuple(effects), info)
    if extend is not None:
        min_expiration = close_time + settle_delay
        if expiration is not None and expiration < min_expiration:
            min_expiration = expiration
        if extend < min_expiration:
            return ("temBAD_EXPIRATION", tuple(effects), info)
        info["expiration"] = extend
        effects.append("set_expiration")
    if not owner_account_present:
        return ("tefINTERNAL", tuple(effects), info)
    if owner_balance < reserve:
        return ("tecINSUFFICIENT_RESERVE", tuple(effects), info)
    if owner_balance < reserve + amount:
        return ("tecUNFUNDED", tuple(effects), info)
    if not destination_exists:
        return ("tecNO_DST", tuple(effects), info)
    info["channel_amount"] = channel_amount + amount
    effects.append("channel_amount_plus")
    info["owner_balance"] = owner_balance - amount
    effects.append("owner_balance_minus")
    return ("tesSUCCESS", tuple(effects), info)


def apply_flow(present_fields=None, flags=0, fix1543=True,
               feature_batch=True, is_xrp=True, amount=250,
               generic_preclaim="tesSUCCESS", **apply_kwargs):
    """Full modelled order: format, gate, extra features, flags, own
    preflight, generic preclaim passthrough, base preclaim, doApply."""
    if present_fields is None:
        present_fields = ALL_REQUIRED
    if format_check(present_fields) != "format_ok":
        return ("format_rejected", (), {})
    result = gate()
    if result != "tesSUCCESS":
        return (result, (), {})
    if not check_extra_features():
        return ("temDISABLED", (), {})
    result = flag_check(flags, fix1543, feature_batch)
    if result != "tesSUCCESS":
        return (result, (), {})
    result = own_preflight(is_xrp, amount)
    if result != "tesSUCCESS":
        return (result, (), {})
    if generic_preclaim != "tesSUCCESS":
        return (generic_preclaim, (), {})
    result = base_preclaim()
    if result != "tesSUCCESS":
        return (result, (), {})
    return do_apply(amount=amount, **apply_kwargs)


def check(name, detail, condition):
    return {"case": name, "detail": detail, "pass": bool(condition)}


def run_cases():
    cases = []
    add = cases.append

    # Format, gate, flags.
    add(check("format_required_fields_present",
              "sfChannel and sfAmount plus common required fields "
              "present: format ok",
              format_check(ALL_REQUIRED) == "format_ok"))
    add(check("format_missing_channel_rejected",
              "sfChannel absent: construction rejects, no TER",
              format_check(ALL_REQUIRED - {"sfChannel"})
              == "format_rejected"))
    add(check("format_missing_amount_rejected",
              "sfAmount absent: construction rejects, no TER",
              format_check(ALL_REQUIRED - {"sfAmount"})
              == "format_rejected"))
    add(check("format_missing_common_required_rejected",
              "sfAccount or sfFee absent: construction rejects, no TER",
              format_check(ALL_REQUIRED - {"sfAccount"})
              == "format_rejected"
              and format_check(ALL_REQUIRED - {"sfFee"})
              == "format_rejected"))
    add(check("format_optional_expiration_absent_ok",
              "sfExpiration and every common optional field absent: "
              "format ok",
              format_check(ALL_REQUIRED) == "format_ok"))
    add(check("gate_no_amendment_never_disabled",
              "amendment uint256{} maps to no feature: gate passes "
              "regardless of enabled state",
              gate() == "tesSUCCESS" and gate(enabled=True)
              == "tesSUCCESS"))
    add(check("gate_check_extra_features_base_true",
              "no checkExtraFeatures override in PayChanFund: base "
              "returns true, no second gate",
              check_extra_features() is True))
    add(check("flags_mask_with_fix1543_is_universal_mask",
              "fix1543 enabled: getFlagsMask returns tfUniversalMask "
              "0x3FFFFFFF",
              flags_mask(True) == 0x3FFFFFFF))
    add(check("flags_mask_without_fix1543_allows_any",
              "fix1543 disabled: mask is 0, so even 0xFFFFFFFF passes "
              "the mask check",
              flags_mask(False) == 0
              and flag_check(0xFFFFFFFF, fix1543=False)
              == "tesSUCCESS"))
    add(check("flags_zero_and_canonical_pass_with_fix",
              "flags=0 and tfFullyCanonicalSig alone pass with fix1543",
              flag_check(0) == "tesSUCCESS"
              and flag_check(TF_FULLY_CANONICAL_SIG) == "tesSUCCESS"))
    add(check("flags_universal_both_pass_with_batch",
              "both universal bits pass when featureBatch is enabled",
              flag_check(TF_UNIVERSAL, feature_batch=True)
              == "tesSUCCESS"))
    add(check("flags_inner_batch_without_batch_feature_invalid",
              "tfInnerBatchTxn with featureBatch off -> temINVALID_FLAG",
              flag_check(TF_INNER_BATCH_TXN, feature_batch=False)
              == "temINVALID_FLAG"))
    add(check("flags_low_bit_invalid_with_fix",
              "fix1543 on: flags=0x00000001 and 0xFFFFFFFF -> "
              "temINVALID_FLAG",
              flag_check(0x00000001) == "temINVALID_FLAG"
              and flag_check(0xFFFFFFFF) == "temINVALID_FLAG"))
    add(check("flags_nonuniversal_high_bit_invalid_with_fix",
              "fix1543 on: flags=0x20000000 -> temINVALID_FLAG",
              flag_check(0x20000000) == "temINVALID_FLAG"))

    # Own preflight: the amount check.
    add(check("preflight_non_xrp_amount_bad_amount",
              "non-XRP (IOU) amount, even positive -> temBAD_AMOUNT",
              own_preflight(is_xrp=False, amount=1000)
              == "temBAD_AMOUNT"))
    add(check("preflight_zero_amount_bad_amount",
              "XRP amount 0 -> temBAD_AMOUNT",
              own_preflight(amount=0) == "temBAD_AMOUNT"))
    add(check("preflight_negative_amount_bad_amount",
              "XRP amount -1000 -> temBAD_AMOUNT",
              own_preflight(amount=-1000) == "temBAD_AMOUNT"))
    add(check("preflight_one_drop_passes",
              "XRP amount 1 (one drop) passes own preflight",
              own_preflight(amount=1) == "tesSUCCESS"))
    add(check("preflight_reads_no_ledger_state",
              "own preflight outcome depends only on asset and sign: "
              "every positive XRP amount passes",
              all(own_preflight(amount=v) == "tesSUCCESS"
                  for v in (1, 250, 1000000, 10 ** 17))))

    # Preclaim: proven absence of an own preclaim.
    add(check("preclaim_base_success_no_own_checks",
              "no PayChanFund::preclaim declared: base preclaim "
              "returns tesSUCCESS unconditionally",
              base_preclaim() == "tesSUCCESS"))
    add(check("preclaim_generic_failure_passthrough",
              "a generic preclaim failure propagates before base "
              "preclaim and doApply",
              apply_flow(generic_preclaim="terPRE_SEQ")[0]
              == "terPRE_SEQ"
              and apply_flow(generic_preclaim="terPRE_SEQ")[1] == ()))
    add(check("preclaim_absent_channel_not_checked_until_apply",
              "generic and base preclaim pass with no channel; the "
              "absence surfaces only in doApply as tecNO_ENTRY",
              apply_flow(channel_present=False)[0] == "tecNO_ENTRY"))

    # doApply: channel peek and deadline-triggered close.
    add(check("apply_absent_channel_tec_no_entry",
              "no ltPAYCHAN entry at sfChannel -> tecNO_ENTRY, no "
              "effects",
              do_apply(channel_present=False)[:2]
              == ("tecNO_ENTRY", ())))
    add(check("apply_absent_channel_precedes_all_apply_checks",
              "absent channel plus non-owner, past extend, and low "
              "balance -> tecNO_ENTRY first",
              do_apply(channel_present=False, tx_account="carol",
                       extend=1, owner_balance=0)[0] == "tecNO_ENTRY"))
    add(check("apply_cancel_after_equality_closes",
              "closeTime == sfCancelAfter: channel closes and "
              "refunds instead of funding",
              do_apply(close_time=1000, cancel_after=1000)[0]
              == "tesSUCCESS"
              and do_apply(close_time=1000, cancel_after=1000)[2]
              ["erased"] is True))
    add(check("apply_cancel_after_future_funds_normally",
              "closeTime one tick before sfCancelAfter: funding "
              "proceeds, no erase",
              do_apply(close_time=999, cancel_after=1000)[0]
              == "tesSUCCESS"
              and do_apply(close_time=999, cancel_after=1000)[2]
              ["erased"] is False
              and do_apply(close_time=999, cancel_after=1000)[2]
              ["channel_amount"] == 1250))
    add(check("apply_expiration_equality_closes",
              "closeTime == stored sfExpiration: channel closes "
              "instead of funding",
              do_apply(close_time=1000, expiration=1000)[2]["erased"]
              is True))
    add(check("apply_expiration_one_tick_before_funds",
              "closeTime one tick before stored sfExpiration: "
              "funding proceeds",
              do_apply(close_time=999, expiration=1000)[2]["erased"]
              is False
              and do_apply(close_time=999, expiration=1000)[2]
              ["channel_amount"] == 1250))
    add(check("apply_expired_close_by_nonowner_refunds_owner",
              "expired channel touched by a non-owner still closes; "
              "refund goes to the owner, permission not reached",
              do_apply(tx_account="carol", expiration=1000)[0]
              == "tesSUCCESS"
              and do_apply(tx_account="carol", expiration=1000)[2]
              ["refund"] == 700))
    add(check("apply_expired_close_precedes_extend_validation",
              "expired channel plus an extend below any minimum: "
              "close wins, no temBAD_EXPIRATION",
              do_apply(expiration=1000, extend=1)[0] == "tesSUCCESS"
              and do_apply(expiration=1000, extend=1)[2]["erased"]
              is True))
    add(check("apply_both_deadlines_close_once",
              "sfCancelAfter and sfExpiration both reached: one "
              "close, one erase effect",
              do_apply(cancel_after=900, expiration=1000)[1].count(
                  "erase_channel") == 1))

    # Permission and expiration extension.
    add(check("apply_nonowner_tec_no_permission",
              "third party funding a live channel -> "
              "tecNO_PERMISSION, no effects",
              do_apply(tx_account="carol")[:2]
              == ("tecNO_PERMISSION", ())))
    add(check("apply_destination_nonowner_tec_no_permission",
              "the channel destination is not the owner: funding by "
              "the destination -> tecNO_PERMISSION",
              do_apply(tx_account="bob")[:2]
              == ("tecNO_PERMISSION", ())))
    add(check("apply_extend_at_minimum_passes",
              "no stored expiration, close 1000, settleDelay 100: "
              "extend 1100 equals the minimum and passes",
              do_apply(extend=1100)[0] == "tesSUCCESS"
              and do_apply(extend=1100)[2]["expiration"] == 1100))
    add(check("apply_extend_below_minimum_tem_bad_expiration",
              "extend 1099 is below close+settleDelay 1100 -> "
              "temBAD_EXPIRATION, expiration unchanged",
              do_apply(extend=1099)[0] == "temBAD_EXPIRATION"
              and do_apply(extend=1099)[2]["expiration"] is None))
    add(check("apply_extend_existing_earlier_expiration_is_floor",
              "stored expiration 1050 below close+delay 1100: floor "
              "is 1050, so 1050 passes and 1049 fails",
              do_apply(expiration=1050, extend=1050)[0]
              == "tesSUCCESS"
              and do_apply(expiration=1050, extend=1049)[0]
              == "temBAD_EXPIRATION"))
    add(check("apply_extend_can_shorten_to_minimum",
              "stored expiration 2000: extend 1100 shortens it to "
              "close+settleDelay and passes",
              do_apply(expiration=2000, extend=1100)[0]
              == "tesSUCCESS"
              and do_apply(expiration=2000, extend=1100)[2]
              ["expiration"] == 1100))
    add(check("apply_no_extend_leaves_expiration_unchanged",
              "no sfExpiration in the transaction: stored expiration "
              "is untouched on success",
              do_apply(expiration=2000)[2]["expiration"] == 2000
              and "set_expiration" not in do_apply(expiration=2000)[1]))
    add(check("apply_bad_expiration_precedes_reserve_check",
              "extend below minimum plus balance below reserve -> "
              "temBAD_EXPIRATION, reserve not reached",
              do_apply(extend=1099, owner_balance=0)[0]
              == "temBAD_EXPIRATION"))

    # Account, reserve, destination, success effects.
    add(check("apply_owner_account_absent_tef_internal",
              "owner account entry absent in doApply -> tefINTERNAL",
              do_apply(owner_account_present=False)[0]
              == "tefINTERNAL"))
    add(check("apply_balance_below_reserve_tec_insufficient_reserve",
              "balance 99 below reserve 100 -> "
              "tecINSUFFICIENT_RESERVE regardless of amount",
              do_apply(owner_balance=99, reserve=100, amount=1)[0]
              == "tecINSUFFICIENT_RESERVE"))
    add(check("apply_balance_equal_reserve_amount_unfunded",
              "balance 100 equals reserve 100 but amount 1 needs "
              "more -> tecUNFUNDED, not insufficient reserve",
              do_apply(owner_balance=100, reserve=100, amount=1)[0]
              == "tecUNFUNDED"))
    add(check("apply_balance_one_below_reserve_plus_amount_unfunded",
              "balance 349, reserve 100, amount 250: one below "
              "reserve+amount -> tecUNFUNDED",
              do_apply(owner_balance=349, reserve=100, amount=250)[0]
              == "tecUNFUNDED"))
    add(check("apply_balance_exact_reserve_plus_amount_passes",
              "balance 350 equals reserve 100 + amount 250: funding "
              "passes both checks",
              do_apply(owner_balance=350, reserve=100, amount=250)[0]
              == "tesSUCCESS"))
    add(check("apply_destination_absent_tec_no_dst",
              "destination account absent after reserve checks pass "
              "-> tecNO_DST, no transfer effects",
              do_apply(destination_exists=False)[:2]
              == ("tecNO_DST", ())))
    add(check("apply_success_effects_order_and_amounts",
              "success with extend: set_expiration, channel amount "
              "1000+250=1250, owner balance 5000-250=4750",
              do_apply(extend=1100)[:2]
              == ("tesSUCCESS", ("set_expiration",
                                 "channel_amount_plus",
                                 "owner_balance_minus"))
              and do_apply(extend=1100)[2]["channel_amount"] == 1250
              and do_apply(extend=1100)[2]["owner_balance"] == 4750))
    add(check("apply_success_owner_count_and_paid_balance_unchanged",
              "funding changes neither owner count nor the paid "
              "sfBalance of the channel",
              do_apply()[2]["owner_count"] == 3
              and do_apply()[2]["channel_balance"] == 300))
    add(check("apply_expiration_write_precedes_unfunded_failure",
              "valid extend then tecUNFUNDED: the expiration write "
              "effect is already recorded in source order",
              do_apply(extend=1100, owner_balance=349)[0]
              == "tecUNFUNDED"
              and do_apply(extend=1100, owner_balance=349)[1]
              == ("set_expiration",)
              and do_apply(extend=1100, owner_balance=349)[2]
              ["expiration"] == 1100))
    add(check("apply_expiration_write_precedes_no_dst_failure",
              "valid extend then tecNO_DST: the expiration write "
              "effect is already recorded in source order",
              do_apply(extend=1100, destination_exists=False)[0]
              == "tecNO_DST"
              and do_apply(extend=1100, destination_exists=False)[1]
              == ("set_expiration",)))

    # closeChannel helper.
    add(check("close_owner_dir_failure_tef_bad_ledger",
              "owner directory removal fails first -> tefBAD_LEDGER, "
              "no effects, not erased",
              close_channel(owner_dir_ok=False)[:2]
              == ("tefBAD_LEDGER", ())
              and close_channel(owner_dir_ok=False)[2]["erased"]
              is False))
    add(check("close_destination_dir_skipped_without_fix",
              "destination node present but fixPayChanRecipientOwnerDir "
              "off: recipient directory not removed, close succeeds",
              "remove_destination_dir" not in close_channel(
                  destination_node_present=True,
                  fix_recipient_dir=False)[1]
              and close_channel(destination_node_present=True,
                                fix_recipient_dir=False)[0]
              == "tesSUCCESS"))
    add(check("close_destination_dir_removed_with_fix",
              "destination node present and fix on: recipient "
              "directory removed after owner directory",
              close_channel(destination_node_present=True)[1][:2]
              == ("remove_owner_dir", "remove_destination_dir")))
    add(check("close_destination_dir_failure_tef_bad_ledger",
              "recipient directory removal fails -> tefBAD_LEDGER "
              "with the owner removal kept, not erased",
              close_channel(destination_node_present=True,
                            destination_dir_ok=False)[:2]
              == ("tefBAD_LEDGER", ("remove_owner_dir",))
              and close_channel(destination_node_present=True,
                                destination_dir_ok=False)[2]["erased"]
              is False))
    add(check("close_owner_account_absent_tef_internal",
              "owner account absent after directory removals -> "
              "tefINTERNAL, no refund or erase",
              close_channel(owner_account_present=False)[0]
              == "tefINTERNAL"
              and close_channel(owner_account_present=False)[2]
              ["erased"] is False))
    add(check("close_refund_and_owner_count_decrement",
              "channel amount 1000, paid balance 300: refund 700 to "
              "owner, owner count 3->2, erase last",
              close_channel()[2]["refund"] == 700
              and close_channel()[2]["owner_balance"] == 5700
              and close_channel()[2]["owner_count"] == 2
              and close_channel()[1][-1] == "erase_channel"))

    # Full flow ordering.
    add(check("flow_format_rejected_precedes_flags_and_preflight",
              "missing sfChannel plus invalid flag and zero amount: "
              "format_rejected, nothing else reached",
              apply_flow(present_fields=ALL_REQUIRED - {"sfChannel"},
                         flags=1, amount=0)[0] == "format_rejected"))
    add(check("flow_invalid_flag_precedes_bad_amount",
              "invalid flag with fix1543 plus zero amount -> "
              "temINVALID_FLAG, own preflight not reached",
              apply_flow(flags=1, amount=0)[0] == "temINVALID_FLAG"))
    add(check("flow_bad_amount_precedes_absent_channel",
              "zero amount plus absent channel -> temBAD_AMOUNT from "
              "preflight, doApply not reached",
              apply_flow(amount=0, channel_present=False)[0]
              == "temBAD_AMOUNT"))
    add(check("flow_full_success_funds_channel",
              "valid format, flags, amount, live own channel: "
              "tesSUCCESS, channel amount increases by the amount",
              apply_flow()[0] == "tesSUCCESS"
              and apply_flow()[2]["channel_amount"] == 1250))
    add(check("never_creates_channel_or_account",
              "no modelled effect creates a channel or an account",
              not any("create" in e
                      for e in do_apply()[1] + apply_flow()[1]
                      + close_channel()[1])))

    return cases


def main():
    results = run_cases()
    passed = sum(1 for r in results if r["pass"])
    total = len(results)
    compact = json.dumps(results, sort_keys=True, separators=(",", ":"))
    digest = hashlib.sha256(compact.encode("utf-8")).hexdigest()
    payload = {
        "pin": PIN,
        "passed": passed,
        "total": total,
        "overall_pass": passed == total,
        "digest": digest,
        "cases": results,
    }
    sys.stdout.write(json.dumps(payload, sort_keys=True, indent=2) + "\n")
    if passed == total:
        sys.stderr.write(
            "HARNESS PASS: %d/%d cases passed\n" % (passed, total))
    else:
        sys.stderr.write(
            "HARNESS FAIL: %d/%d cases passed\n" % (passed, total))
    sys.stderr.write("digest: %s\n" % digest)
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
