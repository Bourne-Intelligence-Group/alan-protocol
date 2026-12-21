# 05 Persistence and crash points

A *crash* ends the owner at an arbitrary point: nothing in memory survives, and anything not yet recorded is lost. The external world is not affected by a crash; what it was asked to do it may still do.

## Atomic commits

**[PERSIST-1]** Each of the following is one atomic commit: after a crash, either all of it is recorded or none of it is.

| Commit | What it records |
| --- | --- |
| Create | The whole store of [OP-CREATE-1] |
| Open | The increased owner epoch |
| Admission | The admission, and for an accepted one its input observation ([OP-ADMIT-2]) |
| Fence | The fence ([EFF-18]) |
| Step | [PERSIST-2] |
| Decision | The result record and result observation of a call settled by decision ([EFF-2], [EFF-7]) |
| Dispatch record | The dispatch record ([EFF-3]) |
| Result | [PERSIST-4] |
| Release | The result record, the result observation and the release reason ([EFF-7], [EFF-13]) |
| Adoption | The result record, the result observation and the adopted statement ([EFF-7], [EFF-20], [EFF-21], [EFF-27]) |
| Contest | The mark that a call is contested and the retained conflicting statement ([EFF-30]); made by an adopt that fails with `conflict`, or when a contradicting late result is retained |

**[PERSIST-2]** A step commit records, together: the history entry; the run's new projection; the consumption of the observation, if the step consumed one; and every intent the step produced, each with its call in state `requested`.

**[PERSIST-3]** The dispatch-record commit precedes the dispatch ([EFF-3], [EFF-4]). No commit combines a dispatch record with anything the world must do.

**[PERSIST-4]** A result commit records, together: the result record and the result observation ([EFF-7]).

**[PERSIST-9]** Each commit in the table above, except create, also records its commit position ([STATE-19]) and its entry in the integrity record ([REPLAY-9]), atomically with the rest of the commit.

**[PERSIST-5]** *Recovery.* After a crash, the next successful open sees exactly the commits completed before the crash, and nothing of any commit that was not completed. An operation that crashed reports nothing to its caller; a vector does not expect a result from it.

## Crash points

A crash can happen anywhere. The points below are named so vectors can place a crash at one of them. Each says what is recorded and what the world may have done; the expected state after the next open follows from [PERSIST-5] and [chapter 04](04-effects.md).

| Point | Placed | Recorded afterwards | External world |
| --- | --- | --- | --- |
| **CP-ADMIT-BEFORE** | Before an admission commit | Not the admission | — |
| **CP-ADMIT-AFTER** | After an admission commit, before admit returns | The admission | — |
| **CP-STEP-BEFORE** | Before a step commit | Not the entry; the run keeps its projection | — |
| **CP-STEP-AFTER** | After a step commit, before any decision or dispatch record for its intents | The entry; its calls are `requested` | Nothing sent |
| **CP-DISPATCH-BEFORE** | After a call is decided dispatchable, before its dispatch record | No dispatch record; the call is `requested` | Nothing sent |
| **CP-SEND-BEFORE** | After the dispatch record, before the world receives the call | Dispatch record; the call is `unknown` ([EFF-1]) | Not received, not applied |
| **CP-SEND-AFTER** | After the world applied the call, before the result commit | Dispatch record; the call is `unknown` ([EFF-1]) | Received and applied |
| **CP-RESULT-AFTER** | After the result commit, before the run consumes the result observation | Result; the call is `settled` | Received |
| **CP-CONSUME-AFTER** | After the step commit that consumed the result observation | The consuming entry | Received |

**[PERSIST-6]** CP-SEND-BEFORE and CP-SEND-AFTER leave the same recorded state. An implementation cannot distinguish them, and MUST NOT behave differently after them. In both, the call is `unknown` from the crash on, and it is not dispatched again ([EFF-6]).

**[PERSIST-7]** After a crash at CP-STEP-AFTER or CP-DISPATCH-BEFORE, the call is `requested` with no dispatch record, so the world has not been asked. The next owner carries it forward like any other `requested` call: it decides it and, if allowed, dispatches it, with a dispatch record carrying the new owner epoch. This is the only case in which a call is dispatched by an owner other than the one that committed its intent.

**[PERSIST-8]** A crash during a decision, release, adoption, fence or open commit leaves either all or none of it ([PERSIST-1]). Vectors place those crashes only immediately before or after the commit.
