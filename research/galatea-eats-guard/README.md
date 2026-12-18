# Galatea Eats: commitment guard follow-up

Pilot 1 ([exact-head run](https://github.com/Azimn/Muse-Clone/actions/runs/50346144372)
at d7cb077ca733f1c098698b79362af9e9de204c15) found that Qwen3-0.6B chose
WORK in every optional opportunity, including an 87% forecast risk in the tight
condition. Forecast information did not improve completion over B. The
deterministic E controller avoided one blocked mandatory call but admitted
optional work before a mandatory fixture larger than its limited cost history
predicted. All policies also made a lookup error on one mandatory fixture.
See pilot-1-log-summary.json for the structured summary copied from that run.

This follow-up tests a narrow repair: protect a known mandatory task's host
preflight token ceiling, and check discretionary work against the remainder.
A verified scheduled future grant is counted only towards future work, never
as money available for an earlier inference. Unknown mandatory demand is
explicitly unknown and discretionary work is declined conservatively. The
underlying receipt ledger still enforces actual allocation and accounts for
every model call. Neither controller can wake a live agent.

Repeat E and F across the same six fixtures, seeds, local model, initial quota,
and grant schedule. Unlike E, F receives a directly measured future prompt
length and configured maximum generation, because the synthetic fixture is
already available to the host. This is a deliberately additional measurement,
not equal-information evidence of a better physiological forecast. It cannot
guarantee that genuinely unknown future demand will fit an allowance. F
does not resolve model extraction errors. The single-worker admission test
does not implement an atomic hold across concurrent workers; a live
multiprocess integration would require that independently.

A passing workflow means verified execution and accounting, not scientific
validation. The six original configurations are reused for a targeted repair,
not independent confirmatory scenarios. No production changes.
