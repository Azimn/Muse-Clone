# Galatea Zero integration evidence, 2026-12-18

The immutable reference remains commit `8f9bc70b944838ec01cff0d28aa8c8bfb648e9ea` and tree `f68488b5faf2de7eba519e63672273ee74be3afb`. The original reference and Galatea Zero branches remain at that commit. All implementation changes are confined to research/galatea-zero-smoke.

## Live model and storage

[Run 50237262394](https://github.com/Azimn/Muse-Clone/actions/runs/50237262394) completed successfully at workflow revision `0ff59f8f4402aaaf242ad58528d7e01171dbd8f2`. All 17 assertions passed with the actual Qwen3-0.6B Q8 model (llama.cpp b6401, native template, CPU) and PostgreSQL 16. The prior nine-assertion run [50236920001](https://github.com/Azimn/Muse-Clone/actions/runs/50236920001) also passed.

| Path | Observed result |
| --- | --- |
| Model to database read and response | Model called the tool and reported an unpredictable marker retrieved from PostgreSQL. |
| Mailbox and checkpoint | Actual model reply survived rollback and restart. |
| Delivery | Exact reply arrived once at its destination; binding matched and the other queued message remained unchanged. |
| Memory | Model requested a write of the exact marker; a fresh conversation recovered it through a read tool after PostgreSQL restart. |
| Scheduler | A controlled clock reached a stored one-shot occurrence; it was claimed once. No early execution, and future or disabled jobs were untouched. |
| Background model execution | The persisted job prompt started a fresh model exchange, which retrieved the marker from memory. |
| Outbox | Actual background response remained pending across restart, then arrived once and its delivery state was confirmed. |

The schema is a test projection of the documented mailbox, checkpoint, message binding, jobs, runs and outbox tables with fixture-specific storage, not the proprietary database migration. The schedule is explicitly controlled by a test clock and one-shot dispatch function. The sink is a synthetic inbox, not a chat provider. Memory is a test file representation backed by PostgreSQL. This does not establish a general scheduler daemon, exactly-once external delivery, crash recovery during inference, memory consolidation, all seven maintenance processes, or full Muse behavior.

## Full reference prompt and model configuration

The previous [run 50174256325](https://github.com/Azimn/Muse-Clone/actions/runs/50174256325) passed the native tool control, but timed out after 1200 seconds during full-prompt prefill (last recorded progress 12,291 / 15,589 tokens, 78.8%). The optimized experiment enables Flash Attention, uses 512/256-token batches, four prompt-processing threads, and passes the native Qwen template setting enable_thinking=false. It retains the full unmodified Muse system prompt and 32,768-token context. The first optimized launch failed at metadata initialization due to a Python boolean typo, which was corrected before [run 50236954892](https://github.com/Azimn/Muse-Clone/actions/runs/50236954892). That run is still active at the time of this record. No full-prompt success is claimed.

## Verdict correction

The original smoke probe could retain an early pass flag when the follow-up failed. The workflow now requires the follow-up to return the marker without another tool request. The independently corrected local Ollama probe and its regression tests were carried over from commit `de7ef932944629bb328059dce3c79797429b7b3d`. All four transport-fixture tests passed again in the local executor, covering the valid repeat, timeout, extra tool call and wrong marker. No local live-model inference is claimed by that test.

## Interpretation

The real model, tool exchange, durable storage, synthetic delivery and scheduled dispatch paths have now worked in one experiment. The short control prompt is an explicit test condition. Full reference-prompt compatibility and actual maintenance behavior still require separate live evidence. Galatea I is unchanged.
