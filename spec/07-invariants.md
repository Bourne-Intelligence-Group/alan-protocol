# 07 Invariants

Each invariant must hold over the observable state at every *check boundary*: after every operation that returns, after every crash and the next successful open, and after every replay. A vector can name invariants to check at a boundary; a checker evaluates them over the observable state and the external effect trace there.

**[INV-1]** *History is append-only.* Between two check boundaries, every history entry present at the first is present and unchanged at the second.

**[INV-2]** *Determinism.* Every recorded successor and intent list equals what the step function computes from the recorded inputs ([REPLAY-2]).

**[INV-3]** *Consumed at most once.* No observation is consumed by more than one entry, and none is consumed by an entry of another run.

**[INV-4]** *At most one dispatch.* Each call appears in the external effect trace at most once, over the whole life of the store and across every crash and open.

**[INV-5]** *Dispatch only after record.* Every call in the external effect trace has a committed intent and a committed dispatch record, both recorded before the world received it.

**[INV-6]** *No invented results.* Every result record with settlement `world` equals the classification ([EFF-5]) of the world's answer to that call's one dispatch. Every result record with valid true has settlement `world` or `adopted`.

**[INV-7]** *Unknown stays unknown.* A call that is `unknown` at one boundary is, at every later boundary, either still `unknown` or settled by `released` or `adopted`. Never by `world`: a world answer that arrives after the owner lost the call is never recorded as the call's result ([EFF-11]).

**[INV-8]** *One settlement.* A settled call's result record never changes. No call is both released and adopted.

**[INV-9]** *Replay is inert.* Replay changes no recorded state, adds nothing to the external effect trace and does not change the owner epoch.

**[INV-10]** *Admission is idempotent.* For each transport identity there is at most one admission, and an admit with equal arguments returns the recorded result.

**[INV-11]** *Recovery equals the last commit.* After a crash and open, the recorded state is the state after the last completed commit, with the owner epoch increased by one.

**[INV-12]** *Epochs increase.* The owner epoch increases by exactly one at each successful open and never otherwise.

**[INV-13]** *A fence is permanent.* A transport identity under which a fence is recorded never gains an accepted admission.

**[INV-14]** *Admission order.* Every `receive` entry consumed the earliest eligible input pending when it was committed, by commit position ([REPLAY-10]).

**[INV-15]** *Only applicable statements settle.* Every adoption's recorded statement is applicable to its call ([EFF-25]).

**Note (informative).** INV-4 and INV-5 together are the protocol's form of "never re-send an effect whose outcome is unknown". INV-6 and INV-7 are "never invent a result". The protocol guarantees nothing about the external world's own deduplication; the external key ([EFF-17]) lets a world that cooperates detect a duplicate, but the protocol does not depend on it.
