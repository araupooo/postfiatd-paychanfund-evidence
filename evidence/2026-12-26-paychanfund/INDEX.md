# Claim index — PayChanFund

Pinned upstream commit `0085a1ff885d6a446369cf73a4430f75af22be55`. One row per harness case in `harness/model.py`, in harness order. The harness is synthetic and does not execute postfiatd.

| Claim | Citation; harness case | Expected | Status |
|---|---|---|---|
| C1 | `include/xrpl/protocol/detail/transactions.macro:224-228; src/libxrpl/protocol/TxFormats.cpp:32-50`; `format_required_fields_present` | format ok | verified |
| C2 | `include/xrpl/protocol/detail/transactions.macro:225; src/libxrpl/protocol/STTx.cpp:90-94`; `format_missing_channel_rejected` | format_rejected (modelling label, no TER) | verified |
| C3 | `include/xrpl/protocol/detail/transactions.macro:226; src/libxrpl/protocol/STTx.cpp:90-94`; `format_missing_amount_rejected` | format_rejected (modelling label, no TER) | verified |
| C4 | `src/libxrpl/protocol/TxFormats.cpp:36,41; src/libxrpl/protocol/STTx.cpp:90-94`; `format_missing_common_required_rejected` | format_rejected (modelling label, no TER) | verified |
| C5 | `include/xrpl/protocol/detail/transactions.macro:227; src/libxrpl/protocol/TxFormats.cpp:32-50`; `format_optional_expiration_absent_ok` | format ok | verified |
| C6 | `include/xrpl/protocol/detail/transactions.macro:222; src/libxrpl/protocol/Permissions.cpp:158-160; src/xrpld/app/tx/detail/Transactor.h:416-420`; `gate_no_amendment_never_disabled` | tesSUCCESS, no temDISABLED | verified |
| C7 | `src/xrpld/app/tx/detail/PayChan.h:56-76; src/xrpld/app/tx/detail/Transactor.h:375-379`; `gate_check_extra_features_base_true` | true, no second gate | verified |
| C8 | `src/xrpld/app/tx/detail/PayChan.cpp:339-343; include/xrpl/protocol/TxFlags.h:60-63`; `flags_mask_with_fix1543_is_universal_mask` | mask 0x3FFFFFFF | verified |
| C9 | `src/xrpld/app/tx/detail/PayChan.cpp:339-343`; `flags_mask_without_fix1543_allows_any` | mask 0, any flags pass mask check | verified |
| C10 | `include/xrpl/protocol/TxFlags.h:60-63; src/xrpld/app/tx/detail/PayChan.cpp:339-343`; `flags_zero_and_canonical_pass_with_fix` | tesSUCCESS | verified |
| C11 | `include/xrpl/protocol/TxFlags.h:60-63; src/xrpld/app/tx/detail/Transactor.cpp:234-235`; `flags_universal_both_pass_with_batch` | tesSUCCESS | verified |
| C12 | `src/xrpld/app/tx/detail/Transactor.cpp:234-235`; `flags_inner_batch_without_batch_feature_invalid` | temINVALID_FLAG | verified |
| C13 | `src/xrpld/app/tx/detail/PayChan.cpp:339-343; src/xrpld/app/tx/detail/Transactor.cpp:87-93`; `flags_low_bit_invalid_with_fix` | temINVALID_FLAG | verified |
| C14 | `src/xrpld/app/tx/detail/PayChan.cpp:339-343; src/xrpld/app/tx/detail/Transactor.cpp:87-93`; `flags_nonuniversal_high_bit_invalid_with_fix` | temINVALID_FLAG | verified |
| C15 | `src/xrpld/app/tx/detail/PayChan.cpp:348-350; include/xrpl/protocol/STAmount.h:795-799`; `preflight_non_xrp_amount_bad_amount` | temBAD_AMOUNT | verified |
| C16 | `src/xrpld/app/tx/detail/PayChan.cpp:348-350`; `preflight_zero_amount_bad_amount` | temBAD_AMOUNT | verified |
| C17 | `src/xrpld/app/tx/detail/PayChan.cpp:348-350`; `preflight_negative_amount_bad_amount` | temBAD_AMOUNT | verified |
| C18 | `src/xrpld/app/tx/detail/PayChan.cpp:348-352`; `preflight_one_drop_passes` | tesSUCCESS | verified |
| C19 | `src/xrpld/app/tx/detail/PayChan.cpp:346-352`; `preflight_reads_no_ledger_state` | tesSUCCESS for every positive XRP amount | verified |
| C20 | `src/xrpld/app/tx/detail/PayChan.h:56-76; src/xrpld/app/tx/detail/Transactor.h:232-238`; `preclaim_base_success_no_own_checks` | tesSUCCESS (base preclaim) | verified |
| C21 | `src/xrpld/app/tx/detail/applySteps.cpp:196-221`; `preclaim_generic_failure_passthrough` | generic result passthrough | verified |
| C22 | `src/xrpld/app/tx/detail/Transactor.h:232-238; src/xrpld/app/tx/detail/PayChan.cpp:357-360`; `preclaim_absent_channel_not_checked_until_apply` | tecNO_ENTRY in doApply only | verified |
| C23 | `src/xrpld/app/tx/detail/PayChan.cpp:357-360`; `apply_absent_channel_tec_no_entry` | tecNO_ENTRY, no effects | verified |
| C24 | `src/xrpld/app/tx/detail/PayChan.cpp:357-378`; `apply_absent_channel_precedes_all_apply_checks` | tecNO_ENTRY first | verified |
| C25 | `src/xrpld/app/tx/detail/PayChan.cpp:366-374`; `apply_cancel_after_equality_closes` | close, erased | verified |
| C26 | `src/xrpld/app/tx/detail/PayChan.cpp:366-374,418-424`; `apply_cancel_after_future_funds_normally` | funds, not erased | verified |
| C27 | `src/xrpld/app/tx/detail/PayChan.cpp:366-374`; `apply_expiration_equality_closes` | close, erased | verified |
| C28 | `src/xrpld/app/tx/detail/PayChan.cpp:366-374,418-424`; `apply_expiration_one_tick_before_funds` | funds, not erased | verified |
| C29 | `src/xrpld/app/tx/detail/PayChan.cpp:366-378,160-163`; `apply_expired_close_by_nonowner_refunds_owner` | tesSUCCESS close, refund to owner | verified |
| C30 | `src/xrpld/app/tx/detail/PayChan.cpp:366-392`; `apply_expired_close_precedes_extend_validation` | close, no temBAD_EXPIRATION | verified |
| C31 | `src/xrpld/app/tx/detail/PayChan.cpp:366-374`; `apply_both_deadlines_close_once` | one erase effect | verified |
| C32 | `src/xrpld/app/tx/detail/PayChan.cpp:376-378`; `apply_nonowner_tec_no_permission` | tecNO_PERMISSION | verified |
| C33 | `src/xrpld/app/tx/detail/PayChan.cpp:376-378`; `apply_destination_nonowner_tec_no_permission` | tecNO_PERMISSION | verified |
| C34 | `src/xrpld/app/tx/detail/PayChan.cpp:380-392`; `apply_extend_at_minimum_passes` | tesSUCCESS, expiration set | verified |
| C35 | `src/xrpld/app/tx/detail/PayChan.cpp:380-390`; `apply_extend_below_minimum_tem_bad_expiration` | temBAD_EXPIRATION | verified |
| C36 | `src/xrpld/app/tx/detail/PayChan.cpp:382-390`; `apply_extend_existing_earlier_expiration_is_floor` | floor is stored expiration | verified |
| C37 | `src/xrpld/app/tx/detail/PayChan.cpp:380-392`; `apply_extend_can_shorten_to_minimum` | tesSUCCESS, shortened to floor | verified |
| C38 | `src/xrpld/app/tx/detail/PayChan.cpp:380-392`; `apply_no_extend_leaves_expiration_unchanged` | expiration unchanged | verified |
| C39 | `src/xrpld/app/tx/detail/PayChan.cpp:380-408`; `apply_bad_expiration_precedes_reserve_check` | temBAD_EXPIRATION | verified |
| C40 | `src/xrpld/app/tx/detail/PayChan.cpp:394-396`; `apply_owner_account_absent_tef_internal` | tefINTERNAL | verified |
| C41 | `src/xrpld/app/tx/detail/PayChan.cpp:400-405`; `apply_balance_below_reserve_tec_insufficient_reserve` | tecINSUFFICIENT_RESERVE | verified |
| C42 | `src/xrpld/app/tx/detail/PayChan.cpp:404-408`; `apply_balance_equal_reserve_amount_unfunded` | tecUNFUNDED | verified |
| C43 | `src/xrpld/app/tx/detail/PayChan.cpp:404-408`; `apply_balance_one_below_reserve_plus_amount_unfunded` | tecUNFUNDED | verified |
| C44 | `src/xrpld/app/tx/detail/PayChan.cpp:404-424`; `apply_balance_exact_reserve_plus_amount_passes` | tesSUCCESS | verified |
| C45 | `src/xrpld/app/tx/detail/PayChan.cpp:411-416`; `apply_destination_absent_tec_no_dst` | tecNO_DST, no transfer | verified |
| C46 | `src/xrpld/app/tx/detail/PayChan.cpp:390-392,418-424`; `apply_success_effects_order_and_amounts` | tesSUCCESS, set then transfer | verified |
| C47 | `src/xrpld/app/tx/detail/PayChan.cpp:418-424`; `apply_success_owner_count_and_paid_balance_unchanged` | owner count and sfBalance unchanged | verified |
| C48 | `src/xrpld/app/tx/detail/PayChan.cpp:390-408`; `apply_expiration_write_precedes_unfunded_failure` | tecUNFUNDED, expiration write recorded first | verified |
| C49 | `src/xrpld/app/tx/detail/PayChan.cpp:390-416`; `apply_expiration_write_precedes_no_dst_failure` | tecNO_DST, expiration write recorded first | verified |
| C50 | `src/xrpld/app/tx/detail/PayChan.cpp:124-135`; `close_owner_dir_failure_tef_bad_ledger` | tefBAD_LEDGER, no effects | verified |
| C51 | `src/xrpld/app/tx/detail/PayChan.cpp:137-150`; `close_destination_dir_skipped_without_fix` | tesSUCCESS, recipient dir kept | verified |
| C52 | `src/xrpld/app/tx/detail/PayChan.cpp:137-150`; `close_destination_dir_removed_with_fix` | recipient dir removed second | verified |
| C53 | `src/xrpld/app/tx/detail/PayChan.cpp:137-150`; `close_destination_dir_failure_tef_bad_ledger` | tefBAD_LEDGER, owner removal kept | verified |
| C54 | `src/xrpld/app/tx/detail/PayChan.cpp:152-155`; `close_owner_account_absent_tef_internal` | tefINTERNAL, no erase | verified |
| C55 | `src/xrpld/app/tx/detail/PayChan.cpp:160-167`; `close_refund_and_owner_count_decrement` | refund amount-balance, count -1, erase last | verified |
| C56 | `include/xrpl/protocol/detail/transactions.macro:225; src/xrpld/app/tx/detail/Transactor.h:416-434`; `flow_format_rejected_precedes_flags_and_preflight` | format_rejected | verified |
| C57 | `src/xrpld/app/tx/detail/Transactor.h:425-429; src/xrpld/app/tx/detail/Transactor.cpp:87-93`; `flow_invalid_flag_precedes_bad_amount` | temINVALID_FLAG | verified |
| C58 | `src/xrpld/app/tx/detail/PayChan.cpp:348-360; src/xrpld/app/tx/detail/applySteps.cpp:196-221`; `flow_bad_amount_precedes_absent_channel` | temBAD_AMOUNT | verified |
| C59 | `src/xrpld/app/tx/detail/PayChan.cpp:346-424`; `flow_full_success_funds_channel` | tesSUCCESS, channel amount increases | verified |
| C60 | `src/xrpld/app/tx/detail/PayChan.cpp:355-425`; `never_creates_channel_or_account` | no creation effect | verified |
