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

The next integration milestone is to present the same narrow save/read operations to a stronger real, local tool-capable model, using a new model session for retrieval and the same isolated persistent home. Require actual write/read receipts; compare against a fresh independent home and an otherwise identical baseline prompt. Do not classify conversational repetition in the same context as durable memory. Preserve this deterministic probe as a separate control and keep Galatea I unchanged.
