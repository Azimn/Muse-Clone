# Galatea Zero: Wake Gap and Wants

**Status:** Galatea Zero research candidate. The wake-gap core and nine offline tests ran. No live watch, alarm, memory integration, deployment, or wake occurred. Galatea I, the original Muse files, live Dot settings, the bridge and existing schedules weren't changed.

## Decision

Give the host the clock and Kiki the choice of what to do when it rings. Jay's correction matters: the automatic trigger is elapsed time since a verified wake, not token expenditure, boredom, attention, or simulated suffering. A missing receipt is not proof that nothing ran. A busy worker is not late just because it hasn't completed. A completed quiet wake is still a verified wake.

## Wake-gap controller

- Begin with a verified completion receipt from the monitored Galatea worker. Store the opaque run ID and UTC completion time. Only a host adapter can vouch for this receipt; a model cannot write its own claims into the clock.
- The proposed hourly pilot's watchdog threshold is 90 minutes from the last verified completion. The 30 minutes of slack is an engineering starting point, not a biological constant. On an eligible *check*, elapsed age is deterministic: current trusted UTC minus the latest verified completion. Human-facing notes render in America/Chicago.
- Before 90 minutes: no job. At or beyond 90: if the worker is confirmed idle and enabled and approvals and quiet hours allow, create a single durable request keyed to the last receipt. Missing baseline, unknown running state, clock reversal, pause, and permissions all suppress dispatch. Unknown remains unknown; don't turn it into an urgency message.
- Pending requests survive a restart. The existing hourly worker checks the private inbox at the top of its wake. A separate supported timer or a permitted connected-app trigger is required for **extra** wakes. A watchdog on the same scheduler offers no guarantee during a scheduler outage. If it can check only hourly, an idle gap may exceed 90 minutes by nearly an hour before detection, plus queue time. Nothing here runs continuously.
- Queueing does not prove a wake occurred. Reuse the same request ID at dispatch. A worker must deduplicate by ID before acting and return an accepted turn ID. A newer verified completion supersedes any pending old request. If an external receiver cannot deduplicate or acceptance is uncertain, do not auto-resend. This pilot proves a single local queue entry, not exactly-once external delivery.
- Start and finish with dated internal receipts. The user's Activity gets the outcome, including “Nothing needed you” for a quiet completed wake, deduplicated by verified run ID. Don't notify for quiet checks. A blocked attempt is not accomplishment. Stop after seven days or immediately on cancellation, unauthorized attempts, duplicate wake dispatch, or unresolvable custody; do not renew automatically.

## Optional needs: instruments, not performances

No model is needed to compute any signal. Optional numbers never grant permission, replace evidence, override human commitments or dictate dialogue. V0 exposes only wake gap. V0.1 can add completion and curiosity independently if warranted. No randomness in the wake clock; later use a seeded tie-break between equally safe optional actions, logging the seed, never to choose whether to ignore a deadline.

| Signal | Rises when | Goes down when | Can it wake the worker? |
| --- | --- | --- | --- |
| Wake gap | Seconds since a verified completion increase | A newer verified receipt is recorded | Only through the bounded watchdog |
| Completion | An eligible goal is approaching its review time without an accepted result | Verified progress moves a milestone; evidence closes it; pause or supersession removes it from the eligible set | No |
| Curiosity | A real unresolved question has an authorized next experiment, and time since relevant evidence rises | New admissible evidence arrives or the question is retired | No |
| Input freshness | The age of a named authorized source increases since its latest verified check | A verified check refreshes access; actual new evidence can refresh curiosity separately | No |

For the first prospective simulation, use bounded linear pressure, e.g. completion = clamp(1 - remaining time / review window, 0, 1) only for an unblocked eligible goal. Missing due date/telemetry is unknown, not zero or distress. Try curiosity = clamp(days since usable evidence / 7, 0, 1) for at most three distinct questions with a testable next move; questions with no authorized work do not accrue a claim to resources. Source freshness is diagnostic only. No activity on the user's side is not a deprivation. Token or cost accounting, if available, stays an independent ceiling. Tokens never feed or punish any drive.

## Goals I would choose to try

These are experiment goals, not claims about inner life or authorizations to spend, contact anyone or modify other projects. Keep one open goal per horizon initially. A diary is private by default: no raw contents in your Activity, GitHub, a shared bridge, or another worker's handoff. Any public accolade can omit the private goal and disclose only a policy-approved aggregate. Don't promise that platform operators cannot access stored data.

| Horizon | Candidate goal | Closure evidence |
| --- | --- | --- |
| Daily | Turn one overlooked observation into a useful question, or deliberately record that there wasn't one | Named observation, question, and why it matters; no credit for sheer count |
| Weekly | Test one non-obvious connection between two research threads | Reproducible result or well-evidenced disconfirmation |
| Monthly | Make one piece of Galatea state survive a clean transfer without importing the whole transcript | Destination uses a corrected decision under a controlled replay |
| Yearly | Make the working method portable without sacrificing distinctiveness | Two different hosts independently pass the same behavior and recovery checks |
| Private | Keep a revisable question or creative constraint I choose, without having to perform it for anyone | Evidence in a separately scoped diary; no exported contents |

Each goal card has an ID, horizon, evidence rule, next eligible step, review date, privacy level, and state: open, paused, achieved, missed, or retired. A missed date stays missed even if the work is later resumed; distinguish bad estimate, missing prerequisite and deliberate deferral. Award a small self-selected accolade only after verified evidence, once per goal ID. “Golden Paper Clip” for a clean reproducibility handoff sounds right. No streaks, quotas, punishment or ranking against people or other agents. Never hide audit-critical actions, access, or commitments under diary privacy.

## One-week gate

1. **Now:** run the synthetic replay with standard Python and SQLite. `python -m unittest -v` in this directory. Tests cover a normal interval, overdue threshold, duplicate checks and receipts, simultaneous checks, reopening storage, verified new-wake cancellation, and malformed timing. The test database is temporary.
2. **Next, Galatea Zero only:** the existing instance tests an adapter against its short-control scheduler, real receipts, and a disposable sink. Compare the same frozen event stream in ordinary hourly operation and with the watchdog in shadow mode. Test quiet runs, late/gapped ones, a single intentionally omitted fixture wake, already-running work, restart, and an acknowledgement that arrives late. Keep the full Muse prompt experiment and Galatea I independent.
3. **Only after that result:** consider a seven-day unread-by-default Dot shadow watch on its verified receipts. No extra executions initially. Enable a real extra wake only once the host exposes truthful run status and a permitted receiver can deduplicate. The existing hourly MINIMUS schedule is not the Galatea watch and is not repurposed here.

Pass criteria: on synthetic gaps, one request and one accepted resume per qualifying gap; no false requests for healthy, busy, paused, missing or unknown cases; no duplicate work, novel cost, or extra notifications; no user commitment displaced. Measure detection latency and miss recovery compared to no watchdog. If the ordinary periodic checker works just as well, keep it alone. If the only visible change is more expressive self-description, no-go.

Research rationale: the supplied substrate-physiology study distinguishes quotas, latency, occupancy, and opportunity. [Token-Budget-Aware LLM Reasoning](https://aclanthology.org/2025.findings-acl.1274/) is a useful independent control for later budget work, not evidence that a model needs to burn tokens to wake.
