# Local Codex handoff: Galatea Zero

Goal: verify real information flow through the reference-based experimental runtime, not conversational polish. Preserve the source and Galatea I. Independent GitHub Actions runs continue on the smoke branch.

## Reference checkout

In PowerShell, use a new working directory. Do not modify any existing agent or Ollama installation.

```powershell
git -c core.autocrlf=false clone --branch research/galatea-zero-persistence https://github.com/Azimn/Muse-Clone.git galatea-zero-local
Set-Location galatea-zero-local
git -c core.autocrlf=false worktree add --detach ../galatea-zero-reference 8f9bc70b944838ec01cff0d28aa8c8bfb648e9ea
ollama list
ollama ps
```

If an existing checkout or worktree has different content, create a fresh location rather than overwriting it. The reference must have tree f68488b5faf2de7eba519e63672273ee74be3afb; the local probe verifies its manifest, tracked file count and clean state before and after inference. The original reference is read-only from the model's perspective.

## Live probe

Inspect the installed tags, runtime version, GPU/VRAM, RAM and tool support. Start with a tool-capable local model that fits available resources at 32,768 context. Choose an exact installed tag, not an assumed name. A stronger model is useful to qualify the plumbing before testing tiny models. Do not pull models without checking what is already available. Avoid cloud-backed models, real user data, real account connectors, or external access. Keep only one probe running at a time.

```powershell
$model = Read-Host "Exact local Ollama model tag"
py -3 research/galatea-zero/local_ollama_probe.py --reference ../galatea-zero-reference --model $model --out "evidence/first-local.json" --context 32768 --timeout 1200
ollama ps
```

If a selected model explicitly supports think=false, the optional --no-think flag may be used and recorded. If actual GPU allocation, model context capability, or elapsed time creates a bottleneck, record it separately. Do not shorten or replace the Muse system prompt to make a reference run pass. Check Ollama's prompt evaluation metrics and allocated context; a configured context is not proof that the entire template survived. Where feasible obtain server/template logs or tokenizer evidence for complete context admission. Do not treat prompt truncation as success.

Run the same probe on a stronger, middle-tier and smaller installed tool-capable model, using a different evidence filename for each run. Record every attempted run, exact model/version, context, offload fraction, latency, and raw model tool calls. Run at least two additional trials on the most promising configuration with fresh outputs and synthetic markers before claiming reproducibility. Do not fake or hardcode model replies. Use the model's own transport and native tool format, with the adapter restricted to two synthetic/reference files. The probe does not execute arbitrary commands, write memory, schedule work or connect to third-party services.

## Evidence and next step

A successful probe requires the real model to call the read tool with the requested path, process the real skill file, read the random verification marker from the synthetic identity file, and repeat it in a later turn without a fresh tool request. A pass demonstrates only this slice of the plumbing, not the missing proprietary runtime or complete Galatea Zero. A control failure does not establish that the original prompt is at fault.

Inspect the JSON evidence regardless of return code. Report failures, raw replies, metrics and what actually executed. Record results on an isolated local-results branch after checking the files contain only synthetic data. Never commit model weights, user data, credentials, environment secrets, or modified reference files. The deterministic persistence and restart round trip has now been qualified on synthetic data independently from model quality; see PERSISTENCE_EVIDENCE.md. Run the persistence probe separately before testing those operations through a real model.

The local probe source has passed syntax and basic allowlist/denial checks in the cloud development environment. Its real Ollama execution must still be performed on the local machine. A different Ollama version may need a documented compatibility adjustment outside the reference.
