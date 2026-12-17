# Galatea Zero: model and harness contribution

Owner research observation, December 17, 2026.

A functioning agent system is the joint product of its model, inference runtime, orchestration, available tools, state management, and deployment resources. A demonstration using a frontier model is not evidence that its harness will provide comparable behavior with a tiny local model. Conversely, a failure with a tiny model does not establish that the harness is defective.

Jay's prior DODAIOS experience motivates this distinction. The observed behavior did not transfer well from the powerful-model demonstrations to his local tests. That is an observation about the tested configurations, not a controlled causal finding about DODAIOS.

## Research protocol

Keep the original reference at commit 8f9bc70b944838ec01cff0d28aa8c8bfb648e9ea intact. Run the same synthetic tasks using the full reference prompt and an explicit, minimal baseline prompt with an identical real-tool adapter, tool permissions, fixture data, and evaluation criteria. Include multiple trials and counterbalance order. Compare Qwen3-0.6B with a more capable tool-capable local model and, if available and authorized, a frontier model. Record exact model version, context limit, prompt token count, quantization, backend, prompt processing time, decode time, tool calls/results, final answer, and resource envelope. Use model-native chat templates and tool formats; record any compatibility settings rather than treating them as changes to the original reference.

Evaluate deterministic harness operation independently from model behavior. Verify reference integrity, path routing, tool execution and receipts, context admission, persisted state, and delivery separately from instruction following, valid tool selection, response quality, cross-turn recall, and task completion. Test background jobs and connectors independently before claiming integrated capability. Only use synthetic fixtures and isolated permissions in baseline research.

For model comparisons, the workload and behavioral success criteria must remain fixed. Exact tool-call transport may differ by model. Record differences explicitly. A frontier model or Dot acting as a conversational evaluator is not the same as executing the harness; only direct, observed invocation of that harness is execution evidence. If a Dot does not expose the necessary model and tool transport controls, record that condition as unavailable rather than simulating it. Avoid real connected accounts until privacy and permission review is complete.

## Current evidence

Run 50169119819 demonstrated real inference, a native tool call, and interpretation of the adapter's error response. It also showed that the tiny model selected an incorrect path. The full-reference request timed out while the server was still processing input: 8,195 of 15,526 tokens. This does not establish full-reference incompatibility or successful operation. Retry 50174256325 changes the test-only canonical path, allowed path schema, and request timeout while preserving the reference. At the time of this note the retry is in progress. No frontier-model comparison has yet been performed.

## Interpretation

Galatea Zero is a reference-based compatibility experiment, not an executable copy of the unavailable proprietary Muse runtime. A strong model passing shows the necessary capabilities work under that model and the tested adapter; it does not prove equivalence to Muse. A tiny model failing after deterministic infrastructure checks is evidence of a limitation of the tested model-runtime configuration, not necessarily a defect in the original design. If a strong model and a small model are both tested with and without the reference instructions, differences within a model estimate the incremental contribution of those instructions on this workload. Differences across models estimate sensitivity to model capability under the tested conditions, not intelligence in isolation. Keep this distinction when evaluating Galatea Zero, Galatea I, and future Kiki/Dot integration.
