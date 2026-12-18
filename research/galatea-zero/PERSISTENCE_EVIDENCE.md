# Galatea Zero: deterministic persistence qualification

Reference: 8f9bc70b944838ec01cff0d28aa8c8bfb648e9ea, tree f68488b5faf2de7eba519e63672273ee74be3afb.

The exported system prompt requires lasting facts in ~/MEMORY.md, acknowledgement only after a successful write, and correction of conflicting facts. docs/memory.md describes future-conversation memory; docs/self_improvement.md describes curated memory and dated notes. The archive contains documentation, not the proprietary runtime.

This experiment exercises a deliberately narrow test-only file adapter using the Python standard library. It does not substitute a new production memory architecture or claim compatibility with Muse's memory search, claim retraction, date-note consolidation, background jobs, or semantic retrieval.

Run from the repository root:

```sh
python3 research/galatea-zero/persistence_probe.py --out evidence/persistence.json
python3 -m unittest discover -s research/galatea-zero -v
```

The probe creates isolated synthetic homes and runs each operation in a new process. It checks actual on-disk bytes and the write receipt, missing state, recall following process exit, correction, unrelated-state preservation, fixture isolation, rejection of disallowed keys, injected atomic replacement failure, malformed storage, and a filesystem path failure. These are deterministic plumbing checks, not model inference or a proof of power-loss durability. The marker used for a read is not supplied to the new process.

Three independent executions of the final probe passed all 12 checks each. The raw JSON reports contain only generated markers and process receipts. The four local Ollama verdict regression tests from the transport branch also passed. No local Ollama inference was exercised here. The original reference and the active real-model smoke workflow are unchanged by this branch.

The concurrent smoke-branch experiment at workflow revision 0ff59f8f4402aaaf242ad58528d7e01171dbd8f2 passed all 17 live Qwen3-0.6B Q8 and PostgreSQL assertions in [run 50237262394](https://github.com/Azimn/Muse-Clone/actions/runs/50237262394). Its job log directly confirms a correct model-requested memory write, retrieval in a fresh model session after restart, controlled scheduled execution, and durable synthetic delivery. This is an independent short-control-prompt experiment with a different test storage adapter, not execution of this file-probe through an LLM or the complete Muse reference. The file probe remains useful as a model-free independent control. The first deterministic branch CI [run 50237297568](https://github.com/Azimn/Muse-Clone/actions/runs/50237297568) also passed, including reference verification before and after execution.

Next, compare matched workloads using the full reference versus the minimal baseline prompt on multiple locally installed model sizes, recording actual context admission and raw tool receipts. The full-reference optimized CPU run 50236954892 was still active when this comparison was recorded. Do not classify conversational repetition in the same context as durable memory. Keep Galatea I unchanged.
