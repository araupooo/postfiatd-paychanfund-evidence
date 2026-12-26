# PayChanFund — source evidence report

Pinned upstream: `postfiatorg/postfiatd` at commit `0085a1ff885d6a446369cf73a4430f75af22be55`. Every line citation below was taken
from a local checkout of that commit with `grep -n` / direct reading; no other source was used for line numbers.

Labels: [FAKTA] is a fact read directly from the pinned source, with its citation (source-proven). [ANALISIS] is modelled inference
about how those facts compose. [ESTIMASI] is a numeric example computed from a stated rule, not a measured value. The accompanying
harness (`harness/model.py`) is synthetic: it does not execute postfiatd, builds and links no upstream code, and observes no ledger.
It mirrors branch order only. Section A8 separates what is source-proven, what is only modelled, and what is unproven / not
executed. This topic is thin: the transactor is a one-check preflight and one apply function over two required fields, with no own
preclaim, so the case count is reached through gate, flag, format, amount, deadline, expiration-boundary, reserve-boundary,
directory-branch, and ordering permutations of the branches the source actually contains, never through invented branches.

## A1. Format, feature gates, and flags

- [FAKTA] The transaction type is `ttPAYCHAN_FUND`, numeric type 14, handled by class `PaymentChannelFund`
  (`include/xrpl/protocol/detail/transactions.macro:220`), which is an alias for `PayChanFund`
  (`src/xrpld/app/tx/detail/PayChan.h:78`). The macro comment states the type funds an existing unidirectional XRP payment channel
  (`include/xrpl/protocol/detail/transactions.macro:219`).
- [FAKTA] The macro entry marks the type `Delegation::delegatable` (`include/xrpl/protocol/detail/transactions.macro:221`), gives it
  amendment `uint256{}` (`include/xrpl/protocol/detail/transactions.macro:222`), and assigns `noPriv`
  (`include/xrpl/protocol/detail/transactions.macro:223`).
- [FAKTA] The type-specific format lists exactly three fields: `sfChannel` and `sfAmount`, both `soeREQUIRED`, and `sfExpiration`
  `soeOPTIONAL` (`include/xrpl/protocol/detail/transactions.macro:224-228`).
- [FAKTA] `sfChannel` is UINT256 code 22 (`include/xrpl/protocol/detail/sfields.macro:208`), `sfAmount` is AMOUNT code 1
  (`include/xrpl/protocol/detail/sfields.macro:252`), and `sfExpiration` is UINT32 code 10
  (`include/xrpl/protocol/detail/sfields.macro:76`).
- [FAKTA] The common fields shared by all transaction formats are added to the type-specific fields
  (`src/libxrpl/protocol/TxFormats.cpp:58-60`): required `sfTransactionType`, `sfAccount`, `sfSequence`, `sfFee`, and
  `sfSigningPubKey`, and optional `sfFlags`, `sfSourceTag`, `sfPreviousTxnID`, `sfLastLedgerSequence`, `sfAccountTxnID`,
  `sfOperationLimit`, `sfMemos`, `sfTicketSequence`, `sfTxnSignature`, `sfSigners`, `sfNetworkID`, and `sfDelegate`
  (`src/libxrpl/protocol/TxFormats.cpp:32-50`).
- [FAKTA] Common field codes include `sfTransactionType` UINT16 code 2 (`include/xrpl/protocol/detail/sfields.macro:51`), `sfFlags`
  UINT32 code 2 and `sfSourceTag` UINT32 code 3 and `sfSequence` UINT32 code 4 (`include/xrpl/protocol/detail/sfields.macro:68-70`),
  `sfNetworkID` UINT32 code 1 (`include/xrpl/protocol/detail/sfields.macro:67`), `sfLastLedgerSequence` UINT32 code 27
  (`include/xrpl/protocol/detail/sfields.macro:95`), `sfOperationLimit` UINT32 code 29
  (`include/xrpl/protocol/detail/sfields.macro:97`), and `sfTicketSequence` UINT32 code 41
  (`include/xrpl/protocol/detail/sfields.macro:109`).
- [FAKTA] Further common codes: `sfPreviousTxnID` UINT256 code 5 (`include/xrpl/protocol/detail/sfields.macro:189`),
  `sfAccountTxnID` UINT256 code 9 (`include/xrpl/protocol/detail/sfields.macro:193`), `sfFee` AMOUNT code 8
  (`include/xrpl/protocol/detail/sfields.macro:259`), `sfSigningPubKey` VL code 3 and `sfTxnSignature` VL code 4
  (`include/xrpl/protocol/detail/sfields.macro:291-292`), `sfAccount` ACCOUNT code 1 and `sfDelegate` ACCOUNT code 12
  (`include/xrpl/protocol/detail/sfields.macro:324`, `include/xrpl/protocol/detail/sfields.macro:335`), `sfSigners` ARRAY code 3
  (`include/xrpl/protocol/detail/sfields.macro:420`), and `sfMemos` ARRAY code 9 (`include/xrpl/protocol/detail/sfields.macro:426`).
- [ANALISIS] There is no destination, settle-delay, public-key, or cancel-after field in this transaction's format: the caller names
  only a channel ID, an amount, and optionally a new expiration, and everything else about the channel is read from the stored entry.
  A caller therefore cannot redirect the channel or change its terms beyond the expiration through this transaction.
- [FAKTA] Transaction construction applies the type template and may throw (`src/libxrpl/protocol/STTx.cpp:90-94`); a missing
  required field, including `sfChannel` or `sfAmount`, is therefore rejected before any result code exists.
- [ANALISIS] The harness labels that outcome `format_rejected`; it is a modelling label, not a TER from the source.
- [FAKTA] There is no feature gate for this type. The amendment slot is `uint256{}`
  (`include/xrpl/protocol/detail/transactions.macro:222`); the feature map is built from that slot
  (`src/libxrpl/protocol/Permissions.cpp:33-36`), and `getTxFeature` returns no feature when the stored value is `uint256{}`
  (`src/libxrpl/protocol/Permissions.cpp:158-160`). Generic preflight returns `temDISABLED` only when a feature exists and is not
  enabled (`src/xrpld/app/tx/detail/Transactor.h:416-420`), so that return cannot fire for this type on its own amendment. The
  retired `PayChan` amendment entry (`include/xrpl/protocol/detail/features.macro:151`) is not referenced by this type's macro slot.
- [FAKTA] Two fix amendments are read on paths reachable from this transactor. `PayChanFund::getFlagsMask` returns
  `tfUniversalMask` when `fix1543` is enabled and 0 otherwise, with the comment that 0 means allow any flags
  (`src/xrpld/app/tx/detail/PayChan.cpp:339-343`); `fix1543` is registered as supported with default-yes voting
  (`include/xrpl/protocol/detail/features.macro:121`). The `closeChannel` helper reached from `doApply` removes the recipient
  directory entry only when `fixPayChanRecipientOwnerDir` is enabled (`src/xrpld/app/tx/detail/PayChan.cpp:138-139`); that fix is
  likewise registered supported, default-yes (`include/xrpl/protocol/detail/features.macro:111`). No other `feature` or `fix`
  reference occurs in `PayChanFund::preflight` or `PayChanFund::doApply`
  (`src/xrpld/app/tx/detail/PayChan.cpp:346-425`).
- [ANALISIS] The one amendment-adjacent behaviour nearby is generic, not type-specific: delegation is permitted for this type
  (`include/xrpl/protocol/detail/transactions.macro:221`), and the generic delegation check allows delegation for a type with no
  required amendment regardless of the delegate fix state (`src/libxrpl/protocol/Permissions.cpp:182-188`). The harness does not
  model delegation execution (A8).
- [FAKTA] The transactor defines no `checkExtraFeatures` override — its header declares only the constructor,
  `makeTxConsequences`, `getFlagsMask`, `preflight`, and `doApply` (`src/xrpld/app/tx/detail/PayChan.h:56-76`), unlike
  `PayChanClaim`, which does declare one (`src/xrpld/app/tx/detail/PayChan.h:92`) — so the base implementation returning `true`
  applies (`src/xrpld/app/tx/detail/Transactor.h:375-379`); there is no second feature gate specific to this type. Generic preflight
  order is feature, extra features, `preflight1`, the transactor's own `preflight`, `preflight2`, then `preflightSigValidated`
  (`src/xrpld/app/tx/detail/Transactor.h:416-434`).
- [FAKTA] The transactor does define `getFlagsMask`, and its value is amendment-dependent rather than the base mask: with `fix1543`
  enabled it is `tfUniversalMask`, and without it the mask is 0 (`src/xrpld/app/tx/detail/PayChan.cpp:339-343`), where `tfUniversal`
  is `tfFullyCanonicalSig | tfInnerBatchTxn` and `tfUniversalMask` is `~tfUniversal` (`include/xrpl/protocol/TxFlags.h:60-63`). The
  base mask it overrides also returns `tfUniversalMask` (`src/xrpld/app/tx/detail/Transactor.cpp:302-306`).
- [ANALISIS] With `fix1543` enabled, no transaction-specific flag bit is permitted: the only flag bits that can pass the mask are the
  two universal bits. With `fix1543` disabled, the mask check permits every flag bit, including bits this type never reads.
- [ESTIMASI] `tfUniversal` evaluates to `0xC0000000`, so `tfUniversalMask` evaluates to `0x3FFFFFFF`; under `fix1543`, flags
  `0x00000001`, `0x20000000`, and `0xFFFFFFFF` intersect the mask, while `0x00000000`, `0x80000000`, `0x40000000`, and `0xC0000000`
  do not; without `fix1543`, all of those values pass the mask check.
- [FAKTA] Generic `preflight0` returns `temINVALID_FLAG` when `ctx.tx.getFlags() & flagMask` is nonzero
  (`src/xrpld/app/tx/detail/Transactor.cpp:87-93`). Separately, `preflight1` returns `temINVALID_FLAG` when `tfInnerBatchTxn` is set
  but `featureBatch` is not enabled (`src/xrpld/app/tx/detail/Transactor.cpp:234-235`), and returns `temMALFORMED` when
  `sfTicketSequence` is present but `featureTicketBatch` is not enabled (`src/xrpld/app/tx/detail/Transactor.cpp:168-172`); it also
  returns `temDISABLED` when `sfDelegate` is present but `featurePermissionDelegation` is not enabled
  (`src/xrpld/app/tx/detail/Transactor.cpp:174-177`).
- [ANALISIS] Those generic checks are amendment-sensitive outcomes reachable around this type, and all are properties of the common
  fields, not of `sfChannel` or `sfAmount`. The harness models the inner-batch flag check; it does not model the ticket-field or
  delegate-field checks (A8).
- [FAKTA] The class uses the `Custom` consequences factory (`src/xrpld/app/tx/detail/PayChan.h:59`) and derives directly from
  `Transactor` (`src/xrpld/app/tx/detail/PayChan.h:56`). Its `makeTxConsequences` builds consequences from the transaction and
  `ctx.tx[sfAmount].xrp()` (`src/xrpld/app/tx/detail/PayChan.cpp:333-336`), so the declared potential spend is the funding amount.
- [FAKTA] `noPriv` is privilege value `0x0000`, meaning the transaction can perform none of the enumerated privileged operations
  (`src/xrpld/app/tx/detail/InvariantCheck.cpp:68-70`).
- [FAKTA] The ledger entry it funds is `ltPAYCHAN`, code `0x0078` (`include/xrpl/protocol/detail/ledger_entries.macro:369`), with
  required `sfAccount`, `sfDestination`, `sfAmount`, `sfBalance`, `sfPublicKey`, `sfSettleDelay`, `sfOwnerNode`, `sfPreviousTxnID`,
  and `sfPreviousTxnLgrSeq`, and optional `sfSequence`, `sfExpiration`, `sfCancelAfter`, `sfSourceTag`, `sfDestinationTag`, and
  `sfDestinationNode` (`include/xrpl/protocol/detail/ledger_entries.macro:370-385`).
- [FAKTA] Channel-entry field codes include `sfBalance` AMOUNT code 2 (`include/xrpl/protocol/detail/sfields.macro:253`),
  `sfDestination` ACCOUNT code 3 (`include/xrpl/protocol/detail/sfields.macro:326`), `sfPublicKey` VL code 1
  (`include/xrpl/protocol/detail/sfields.macro:289`), `sfCancelAfter` UINT32 code 36 and `sfSettleDelay` UINT32 code 39
  (`include/xrpl/protocol/detail/sfields.macro:104`, `include/xrpl/protocol/detail/sfields.macro:107`), `sfOwnerCount` UINT32 code
  13 (`include/xrpl/protocol/detail/sfields.macro:79`), and `sfOwnerNode` UINT64 code 4 and `sfDestinationNode` UINT64 code 9
  (`include/xrpl/protocol/detail/sfields.macro:142`, `include/xrpl/protocol/detail/sfields.macro:147`).
- [FAKTA] `doApply` addresses the entry directly as `Keylet(ltPAYCHAN, ctx_.tx[sfChannel])`
  (`src/xrpld/app/tx/detail/PayChan.cpp:357`): the caller supplies the entry key itself. For comparison, creation derives that key as
  `keylet::payChan(src, dst, seq)`, hashing source, destination, and sequence under the XRP payment-channel namespace into an
  `ltPAYCHAN` key (`src/libxrpl/protocol/Indexes.cpp:402-408`).
- [ANALISIS] Identity is therefore the supplied 256-bit ID alone; there is no namespace confinement by caller account as in
  sequence-keyed types. Authorisation is instead enforced after the peek, by comparing the stored `sfAccount` to the transaction
  account (A4) — and, notably, only after the deadline-close check.

## A2. Preflight (own)

- [FAKTA] `PayChanFund::preflight` has exactly one check: if `sfAmount` is not XRP or is less than or equal to zero, it returns
  `temBAD_AMOUNT` (`src/xrpld/app/tx/detail/PayChan.cpp:346-350`); otherwise it returns `tesSUCCESS`
  (`src/xrpld/app/tx/detail/PayChan.cpp:351`).
- [FAKTA] The XRP test is the amount's native-asset test: `isXRP` returns `amount.native()`
  (`include/xrpl/protocol/STAmount.h:795-799`).
- [ANALISIS] Own preflight is therefore an asset-and-sign check on the amount only: a positive IOU amount, a zero XRP amount, and a
  negative XRP amount all fail with the same code, while one drop passes. It does not look at `sfChannel`, `sfExpiration`, the stored
  channel, the caller's balance, or the reserve; an expiration in the past is not a preflight matter at all.
- [FAKTA] Own preflight reads no ledger state, no account entry, and no stored channel
  (`src/xrpld/app/tx/detail/PayChan.cpp:346-352`).
- [FAKTA] The upstream test suite exercises both failing halves directly: funding with a non-XRP amount and funding with a negative
  XRP amount both give `temBAD_AMOUNT` (`src/test/app/PayChan_test.cpp:119-122`).
- [ANALISIS] Ordering around own preflight is generic: an invalid flag is reported before the amount check, because `preflight1` runs
  before the transactor's own `preflight` (`src/xrpld/app/tx/detail/Transactor.h:425-429`), and the amount check is reported before
  any preclaim or apply outcome, because preflight as a whole precedes preclaim dispatch
  (`src/xrpld/app/tx/detail/applySteps.cpp:196-221`).

## A3. Preclaim: proven absence, generic passthrough

- [FAKTA] `PayChanFund` declares no `preclaim`: its header lists only the constructor, `makeTxConsequences`, `getFlagsMask`,
  `preflight`, and `doApply` (`src/xrpld/app/tx/detail/PayChan.h:56-76`), where both sibling classes in the same header do declare a
  `preclaim` (`src/xrpld/app/tx/detail/PayChan.h:46`, `src/xrpld/app/tx/detail/PayChan.h:101`). No `PayChanFund::preclaim` definition
  exists in the implementation (`src/xrpld/app/tx/detail/PayChan.cpp:333-425`).
- [FAKTA] Dispatch therefore resolves to the base `Transactor::preclaim`, which does nothing after the generic checks and returns
  `tesSUCCESS` unconditionally (`src/xrpld/app/tx/detail/Transactor.h:232-238`).
- [FAKTA] Before that base preclaim runs, generic dispatch performs sequence-proxy, prior-transaction/last-ledger, and signature
  checks, then fee and permission checks, returning early on any failure
  (`src/xrpld/app/tx/detail/applySteps.cpp:196-221`).
- [ANALISIS] A generic failure therefore precedes and masks every fund-specific outcome below; the harness models that ordering with
  a passthrough but does not reimplement those generic checks.
- [ANALISIS] The absence is behaviourally meaningful: channel existence, channel ownership, deadlines, expiration validity, reserve,
  funds, and destination existence are none of them preclaim conditions for this type. Every one of those outcomes is decided in
  `doApply` (A4, A5), which is why most of this type's failure codes are tec codes rather than tem or ter codes (A6). In particular
  there is no `terNO_ACCOUNT` outcome anywhere in this transactor: a missing owner account surfaces only as `tefINTERNAL` inside
  `doApply` (A5).

## A4. Apply: channel peek, deadline close, permission, expiration

- [FAKTA] Step 1: `doApply` peeks the entry at `Keylet(ltPAYCHAN, sfChannel)`; if absent it returns `tecNO_ENTRY`
  (`src/xrpld/app/tx/detail/PayChan.cpp:357-360`). This precedes every other apply check.
- [FAKTA] The upstream test suite exercises this: funding a channel ID derived for a nonexistent account gives `tecNO_ENTRY`
  (`src/test/app/PayChan_test.cpp:133-137`).
- [FAKTA] Step 2: the stored owner `sfAccount`, the transaction account, and the stored optional `sfExpiration` are read
  (`src/xrpld/app/tx/detail/PayChan.cpp:362-364`). If the stored optional `sfCancelAfter` is present and the parent close time is
  greater than or equal to it, or the stored `sfExpiration` is present and the parent close time is greater than or equal to it,
  `doApply` returns the result of `closeChannel` on the entry directly
  (`src/xrpld/app/tx/detail/PayChan.cpp:366-374`).
- [ANALISIS] Both deadline comparisons are inclusive: touching the channel at exactly the cancel-after or expiration time closes it,
  while one tick before either deadline funds normally. When both deadlines have passed there is still exactly one close, because the
  first matching return is the transaction result.
- [ANALISIS] The deadline close precedes the ownership check, so any account that touches an expired or cancel-after-reached channel
  with this transaction triggers the close, and the refund goes to the stored owner, not the caller (A5). It also precedes
  expiration-extension validation, so an extend value that would otherwise be `temBAD_EXPIRATION` is never evaluated on an expired
  channel; funding an expired channel is unrepresentable — the same transaction either closes it or, before the deadline, funds it.
- [FAKTA] Step 3: if the stored owner differs from the transaction account, the result is `tecNO_PERMISSION`, with the comment that
  only the owner can add funds or extend (`src/xrpld/app/tx/detail/PayChan.cpp:376-378`).
- [ANALISIS] The destination is not an owner for this purpose: funding by the channel's destination fails with the same code as
  funding by an unrelated third party. The upstream test suite exercises the destination case directly
  (`src/test/app/PayChan_test.cpp:213-214`).
- [FAKTA] Step 4: only if the transaction carries `sfExpiration`, an extension floor is computed as parent close time plus the
  stored `sfSettleDelay`; if a stored expiration exists and is below that floor, the floor is lowered to the stored expiration. An
  extend value below the floor returns `temBAD_EXPIRATION`; otherwise the stored expiration is overwritten with the extend value and
  the entry is updated (`src/xrpld/app/tx/detail/PayChan.cpp:380-392`).
- [ANALISIS] The floor has two regimes. With no stored expiration, or a stored expiration at or beyond close-plus-settle-delay, the
  new expiration must be at least close-plus-settle-delay — which still permits shortening a far-future expiration down to that
  floor. With a stored expiration earlier than close-plus-settle-delay (but necessarily still in the future, or step 2 would have
  closed the channel), the floor is the stored expiration itself, so the expiration can be kept or extended but never shortened
  below its current value.
- [ESTIMASI] With parent close time 1000 and settle delay 100: no stored expiration admits extend 1100 and rejects 1099; stored
  expiration 1050 admits 1050 and rejects 1049; stored expiration 2000 admits a shortening to 1100. All values are in the same
  seconds-since-epoch units the source compares.
- [FAKTA] The upstream test suite exercises the shortening and floor behaviour: decreasing the expiration while staying above the
  minimum succeeds, and decreasing below the minimum gives `temBAD_EXPIRATION` with the stored expiration unchanged
  (`src/test/app/PayChan_test.cpp:489-501`).
- [ANALISIS] Negative space at this stage: absent an extend field, `doApply` writes nothing before the reserve checks; the stored
  expiration, cancel-after, settle delay, destination, and public key are never rewritten by this transaction, and the extend write
  is the only channel-field write that can precede a later failure (A5).

## A5. Apply: account, reserve, destination, transfer, and the closeChannel helper

- [FAKTA] Step 5: the transaction account entry is peeked; if absent the result is `tefINTERNAL`, a line the source marks
  `LCOV_EXCL_LINE` (`src/xrpld/app/tx/detail/PayChan.cpp:394-396`).
- [FAKTA] Step 6: reserve and funds are checked against that entry. The reserve is `accountReserve(sfOwnerCount)` — the current
  owner count, not owner count plus one (`src/xrpld/app/tx/detail/PayChan.cpp:400-402`), where `accountReserve` is reserve base plus
  owner count times reserve increment (`include/xrpl/protocol/Fees.h:48-52`). Balance below the reserve returns
  `tecINSUFFICIENT_RESERVE`; balance below reserve plus `sfAmount` returns `tecUNFUNDED`
  (`src/xrpld/app/tx/detail/PayChan.cpp:404-408`).
- [ANALISIS] The owner count is not incremented for funding, because the channel entry already exists and is already counted; the
  reserve test is whether the account still covers the reserve it already owes, plus the amount being sequestered. Both comparisons
  are strict-below, so balance exactly equal to reserve passes the first check (and then fails the second for any positive amount),
  and balance exactly equal to reserve plus amount passes both.
- [ESTIMASI] With reserve 100 and amount 250: balance 99 gives `tecINSUFFICIENT_RESERVE`, balance 100 and balance 349 give
  `tecUNFUNDED`, and balance 350 passes. The two codes are thus distinguishable by whether the pre-existing reserve itself is covered.
- [FAKTA] Step 7: if the stored destination account does not exist, the result is `tecNO_DST`
  (`src/xrpld/app/tx/detail/PayChan.cpp:411-416`). This check runs after the reserve and funds checks, so an unfunded funding attempt
  to a channel whose destination is gone reports the funds code, not the destination code.
- [ANALISIS] The expiration write of A4 step 4 precedes steps 5 to 7, so in source order a valid extend is written and the entry
  updated before a `tefINTERNAL`, `tecINSUFFICIENT_RESERVE`, `tecUNFUNDED`, or `tecNO_DST` return. Whether that write persists
  after such a return is a property of the surrounding apply machinery, which this pack does not model (A8); the harness records the
  write effect before those failures to mirror the source order.
- [FAKTA] Step 8, success: the channel's `sfAmount` is increased by the transaction amount and the entry updated, then the owner
  account's `sfBalance` is decreased by the same amount and that entry updated, and the result is `tesSUCCESS`
  (`src/xrpld/app/tx/detail/PayChan.cpp:418-424`).
- [ANALISIS] Funding is a sequestration move, not a payment: the destination is credited nothing, the channel's paid `sfBalance` is
  unchanged, the owner count is unchanged, and no directory is touched. The upstream test suite exercises the arithmetic: funding
  1000 raises the channel amount from 1000 to 2000 while the paid balance stays 0 and the owner balance falls by the amount plus fee
  (`src/test/app/PayChan_test.cpp:103-113`).
- [FAKTA] The `closeChannel` helper reached from A4 step 2 is a file-local function
  (`src/xrpld/app/tx/detail/PayChan.cpp:116-121`). Step 1: the channel is removed from the owner's directory at `sfOwnerNode`;
  failure returns `tefBAD_LEDGER`, marked `LCOV_EXCL_START`/`LCOV_EXCL_STOP`
  (`src/xrpld/app/tx/detail/PayChan.cpp:124-135`).
- [FAKTA] Step 2: only if `sfDestinationNode` is present and `fixPayChanRecipientOwnerDir` is enabled, the channel is removed from
  the recipient's directory; failure returns `tefBAD_LEDGER`, likewise coverage-excluded
  (`src/xrpld/app/tx/detail/PayChan.cpp:137-150`). With the fix disabled, or the node field absent, that directory reference is left
  in place by this helper.
- [FAKTA] Step 3: the owner account entry is peeked; if absent the result is `tefINTERNAL`, marked `LCOV_EXCL_LINE`
  (`src/xrpld/app/tx/detail/PayChan.cpp:152-155`). Otherwise the owner balance is increased by channel `sfAmount` minus channel
  `sfBalance`, the owner count is adjusted by -1, and the account entry is updated
  (`src/xrpld/app/tx/detail/PayChan.cpp:160-163`), under an assertion that channel amount is at least channel balance
  (`src/xrpld/app/tx/detail/PayChan.cpp:157-159`). Step 4: the channel entry is erased and the helper returns `tesSUCCESS`
  (`src/xrpld/app/tx/detail/PayChan.cpp:165-167`).
- [FAKTA] The count helper returns silently, changing nothing, when the account entry passed to it is null; otherwise it confines
  the adjusted count, records the change, writes `sfOwnerCount`, and updates the entry
  (`src/libxrpl/ledger/View.cpp:1110-1126`). In `closeChannel` that null case is unreachable, because the entry was just peeked and
  checked (`src/xrpld/app/tx/detail/PayChan.cpp:153-162`).
- [ESTIMASI] Refund examples under the modelled rule: channel amount 1000 with paid balance 300 refunds 700 and decrements the owner
  count by exactly one; a fully paid channel (amount equal to balance) refunds 0 and still decrements and erases.
- [ANALISIS] Failure ordering inside the helper is observable in the modelled effect list: owner-directory failure records no
  removal, recipient-directory failure keeps the owner removal, and the missing-owner failure keeps both removals. No failure path
  refunds, decrements, or erases, because all three happen after every directory removal. Whether partial removals persist after a
  `tefBAD_LEDGER` return is a property of the surrounding apply machinery, which this pack does not model (A8).
- [ANALISIS] Negative space in the helper: it never credits the destination, never rewrites the channel's terms, and never deletes
  the owner or destination account or a directory page object itself; it removes directory references, refunds the unspent
  sequestration to the owner, adjusts one count, and erases one entry.

## A6. Ordering composition

- [ANALISIS] The complete modelled order is: format construction; the absent feature gate and base extra-feature check; generic flag
  checks under the `fix1543`-dependent mask; own preflight amount check; generic preclaim passthrough; base preclaim; `doApply`
  channel peek; deadline close; owner permission; expiration extension; owner account re-read; reserve check; funds check;
  destination existence; channel amount increase; owner balance decrease. Each stage's failure masks every later stage, with the one
  source-order caveat that the expiration write precedes the account, reserve, funds, and destination failures (A5).
- [ANALISIS] Three distinct conditions share `tesSUCCESS` with opposite state effects: funding a live channel, closing an expired
  channel touched by its owner, and closing an expired channel touched by anyone else. Success therefore evidences only that the
  named channel was funded or is gone afterwards, not which of those happened; the transaction amount is sequestered in the first
  case and entirely ignored in the other two.
- [ANALISIS] The peek-by-ID addressing (A1), the deadline close before permission (A4), and the owner comparison compose into the full
  authorisation story of the type: anyone can close an expired channel by naming its ID, only the stored owner can fund or extend a
  live one, and no field in the transaction can widen that reach, because the format carries no destination or terms fields.
- [FAKTA] `tesSUCCESS` is code 0 (`include/xrpl/protocol/TER.h:244`). `temMALFORMED` is -299
  (`include/xrpl/protocol/TER.h:87`), and the tem codes then run in declaration order, with `temBAD_AMOUNT`
  (`include/xrpl/protocol/TER.h:89`), `temBAD_EXPIRATION` (`include/xrpl/protocol/TER.h:91`), `temINVALID_FLAG`
  (`include/xrpl/protocol/TER.h:111`), and `temDISABLED` (`include/xrpl/protocol/TER.h:114`) among them.
- [ESTIMASI] Counting from `temMALFORMED` at -299 in declaration order gives `temBAD_AMOUNT` -298, `temBAD_EXPIRATION` -296,
  `temINVALID_FLAG` -276, and `temDISABLED` -273; these are arithmetic on the cited declarations, not separately read constants.
- [FAKTA] `tefFAILURE` is -199 (`include/xrpl/protocol/TER.h:166`), with `tefBAD_LEDGER` (`include/xrpl/protocol/TER.h:170`) and
  `tefINTERNAL` (`include/xrpl/protocol/TER.h:173`) following in declaration order. The tec codes used here carry explicit values:
  `tecNO_DST` 124 (`include/xrpl/protocol/TER.h:290`), `tecUNFUNDED` 129 (`include/xrpl/protocol/TER.h:295`), `tecNO_PERMISSION`
  139 (`include/xrpl/protocol/TER.h:305`), `tecNO_ENTRY` 140 (`include/xrpl/protocol/TER.h:306`), and
  `tecINSUFFICIENT_RESERVE` 141 (`include/xrpl/protocol/TER.h:307`).
- [ESTIMASI] The same declaration-order counting gives `tefBAD_LEDGER` -195 and `tefINTERNAL` -192.
- [ANALISIS] Complete negative-case map, in the order the checks can first fire: missing required field (construction rejection, no
  TER); any non-universal flag bit under `fix1543`, or the inner-batch bit without `featureBatch` (`temINVALID_FLAG`); non-XRP,
  zero, or negative amount (`temBAD_AMOUNT`); generic preclaim failure (passthrough); absent channel (`tecNO_ENTRY`); non-owner
  funding a live channel (`tecNO_PERMISSION`); extend below the expiration floor (`temBAD_EXPIRATION`); owner account missing in
  `doApply` or in `closeChannel` (`tefINTERNAL`); balance below reserve (`tecINSUFFICIENT_RESERVE`); balance below reserve plus
  amount (`tecUNFUNDED`); destination account missing (`tecNO_DST`); owner- or recipient-directory removal failure in the close
  helper (`tefBAD_LEDGER`). No `temDISABLED` case exists for this type's own amendment, and no wrong-destination, expired-funding,
  or signature case exists anywhere in the path — expiry closes instead of failing.
- [ANALISIS] The code families are as informative as the codes: caller-input problems detectable without ledger state are tem codes,
  every live-channel state problem is a tec code (a consequence of the absent preclaim, A3), there is no ter code in the map at all,
  and every tef code indicates ledger-state inconsistency rather than a malformed request, which matches the coverage-exclusion
  marks on those returns (A5).

## A8. Limitations: proven, modelled, unproven

- Source-proven [FAKTA]: format, the absent gate, the two fix-amendment reads (`fix1543` in the flag mask,
  `fixPayChanRecipientOwnerDir` in the close helper), the absent `checkExtraFeatures` override, the absent own preclaim, branch
  order, result codes, deadline-close precedence over permission, the expiration floor regimes, reserve and funds boundaries, the
  sequestration transfer, and the close helper's directory, refund, count, and erase order, as cited above, at the single pinned
  commit named at the top. Behaviour at any other commit is out of scope.
- Thinness [ANALISIS]: this transactor is a one-check preflight and one apply function over two required fields and one optional
  field, with no gate, no own preclaim, and no arithmetic beyond the expiration floor, two reserve comparisons, and the amount
  transfer, plus the shared close helper. The 60 harness cases therefore reach their count through format, flag (both `fix1543`
  states), amount-sign, deadline-equality, expiration-floor, reserve-boundary, directory-branch, and ordering permutations of real
  branches. No branch was invented to reach the count; where the source has no branch, the report says so instead of modelling one.
- Modelled only [ANALISIS]/[ESTIMASI]: the harness mirrors that branch order in Python with synthetic inputs, amounts in drops and
  times as plain second counts. It does not execute postfiatd, does not serialize transactions, and observes no ledger, so it cannot
  evidence consensus, fee, signature, sequence-proxy, ticket, delegation, or reserve-schedule behaviour beyond the rules stated in
  the source. The numeric TER values counted from declaration order and all numeric examples are modelled interpretations of the
  cited code, checked for internal consistency by the harness cases, not measured on a ledger.
- Unproven / not executed: paths the source marks coverage-excluded (both `tefINTERNAL` returns and both `tefBAD_LEDGER` returns)
  are modelled from the code text; no claim is made that upstream tests reach them. Partial-effect persistence after the expiration
  write on a later failure, and after a failing directory removal in the close helper, directory-page behaviour, the
  amount-at-least-balance assertion, owner-count confinement at its limits, invariant enforcement, and metadata contents are not
  analysed. The missing-required-field path produces no TER in the source; its harness label is a modelling label, flagged wherever
  it appears.
