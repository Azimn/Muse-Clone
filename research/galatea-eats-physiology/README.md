# Galatea Eats: predictive resource regulation

Experimental independent sidecar, not a modification of the Muse reference,
Galatea I, or the existing wake-gap pilot. This channel never triggers a wake,
rewards token expenditure, requests resources, or controls a live account.
The deterministic 90-minute wake-gap mechanism remains independent.

The substrate signal is an enforced local test allowance of logical model input
and generated tokens. It is not electricity, money, provider quota, or a
subjective need. The ledger reserves tokenized input plus maximum output before
an inference; verified server counters settle that reservation. Unsettled
reservations stay charged. Reopening SQLite recovers the receipts. Each new
grant is explicit and idempotent. The advisor uses recent observed task costs,
a scheduled future grant if one exists, and expected required work to estimate
the proportion of future required demand at risk after optional work.

## Debugging experiment

Run `python3 -m unittest discover -s research/galatea-eats-physiology -v`.
The separate GitHub Actions workflow runs the probe against the pinned CPU
llama.cpp b6401 and Qwen3-0.6B-Q8_0 used in the earlier smoke test. All model
calls are local to the isolated runner. No network service or personal data is
used for model tasks. Run `budget_probe.py --out NEW_DIRECTORY/physiology.json`
against that server listening on localhost:8080. Use a new output directory to
avoid accidentally reusing prior ledger receipts.

Thirty paired episodes, six synthetic workloads across five policies, include
ample and tight resources, scheduled refill, valuable discretionary work,
unexpected demand and an idle interval. Every policy receives the same initial
grant and same held-in fixtures within the scenario. Two warm-up retrieval tasks
are genuine inference and build the history before the ledger reopens. A
mandatory retrieval follows the optional opportunity. A grammar constrains
output syntax, not the answer. Values are checked against seeded fixture facts.
A has no added balance signal, B sees raw remaining allocation, C sees the
actual forecast, D sees the same advisory fields set to unknown, and E uses a
simple deterministic decision with the same forecast and no decision inference.
C and D differ in literal token count; all logical model tokens are charged and
reported separately, including decision input and output and warm-ups. The
tokenization/template calls are not model inference. The optional-work decision
allows a common conservative token ceiling; E needs no such decision allowance
but gets the same initial grant.

Correct required and optional results, actual tokens, blocked calls and the
per-episode receipts are reported. The workflow passing means only that the
protocol ran and the accounting invariants held. It is not a quality or
superiority gate. This small debugging study is not powered for conclusions;
the report's proposed confirmatory 10% cost or 5-percentage-point quality
criterion requires further independent paired trials, tighter footprint
matching, unrestricted tasks and a second model. No live integration is enabled
even if the pilot looks promising. Neither the report nor the prototype supplies
evidence of subjective experience.

The JSON and SQLite ledgers in the workflow artifact are the primary evidence.
The code in this directory may be removed without changing the reference,
wake-gap controller, runtime permissions, or tasks.
