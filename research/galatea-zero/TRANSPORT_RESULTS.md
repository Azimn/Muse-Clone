# Galatea Zero: transport isolation and real-model diagnostics

Experiment date: 2026-12-17 (America/Chicago). The reference and Galatea I remain unchanged. This work exists only on research/galatea-zero-transport, derived from the dot-probe verdict-fix branch.

## What actually ran

| Experiment | Observed result |
| --- | --- |
| [Full-prompt retry, run 50174256325](https://github.com/Azimn/Muse-Clone/actions/runs/50174256325) | Qwen3-0.6B Q8_0 made a native file-read call and reported the random marker in 8.07 seconds across two responses. The 15,589-token full prompt reached 12,291 tokens (78.8%) during prefill before the 1,200-second timeout. No full-prompt generated response or tool call was obtained. |
| [Loopback HTTP, run 50236947626](https://github.com/Azimn/Muse-Clone/actions/runs/50236947626/job/154940099188) | All nine tests passed in 3.508 seconds with the clean pinned reference. Five exercise the actual HTTP adapter with a scripted server; four check verdict logic. The original 73,753-byte system prompt and 1,989-byte skill passed through without modification. The test checked the 1,624 manifest entries before and after and rejected unauthorized paths, HTTP errors, incomplete responses, wrong markers and false repeat passes. No inference was used in these nine tests. |
| [Real short-skill trial, run 50236947626](https://github.com/Azimn/Muse-Clone/actions/runs/50236947626/job/154940099506) | Real Qwen3-0.6B control passed. It correctly called the tool to obtain the untouched reference skill, but the next response consumed its 256 completion tokens and ended with finish_reason=length, no final text and no second tool call. Current-state refresh was blocked. Both manifest checks passed. This was a short diagnostic prompt, not the original system prompt. |
| [1,024-token completion-budget retry](https://github.com/Azimn/Muse-Clone/actions/runs/50237232829) | Started following the observed output-budget exhaustion. Same model, reference skill, context, and adapter. This is a configuration change to the experiment only. |

The pinned reference commit is 8f9bc70b944838ec01cff0d28aa8c8bfb648e9ea (tree f68488b5faf2de7eba519e63672273ee74be3afb). The original files remain unchanged. The test double is evidence of the transport implementation, not evidence of upstream behavior or cognition.

## Interpretation and next qualification

The original GitHub failure was an incomplete prefill rather than a demonstrated failure to reason about the entire prompt. The short-skill probe tests the ability to read and apply a real reference skill independently. Its refreshed-state case intentionally changes the synthetic identity marker between turns; the unmodified skill says to re-read relevant files. Conversational-history recall and fresh-state observation are different checks.

Use the corrected probe in LOCAL_CODEX_HANDOFF.md on the strongest installed, tool-capable Ollama model that fits the local GPU and context. Record actual prompt admission, native calls, tool receipts, elapsed times and exit code. Start strong and work downward. A successful model-independent transport or short-context test must never be reported as a full-prompt or upstream executable success. The supplied reference is not itself a complete executable runtime; persistent memory, scheduling, connectors, and end-to-end execution remain unverified. A frontier assistant or dot can be evaluated separately on the operating procedures using synthetic tasks, not mistaken for execution of the missing upstream runtime.
