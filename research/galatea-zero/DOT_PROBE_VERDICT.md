# Galatea Zero probe verdict regression

The original probe could leave the full-prompt case marked as passed when the
repeat request threw a transport error. The deterministic transport fixture
reproduced a zero exit code after a simulated follow-up timeout on smoke
revision 3a06d40be52f912c1b4ce22528beaab7fcc200f0. The corrected probe tracks
the first exchange separately and requires a verified repeat for a pass.

Run from this directory:

```
python -m unittest -v test_local_ollama_probe
```

All four cases passed after the correction: a valid repeat, a timeout,
a repeat that tried to fetch the file again, and the wrong marker.
These use no model or user data. The original checkout at
8f9bc70b944838ec01cff0d28aa8c8bfb648e9ea matched all 1,624 manifest entries.
No live local-model inference was exercised in this test.

For the live experiment, use the corrected probe with the reference
checkout and the method in LOCAL_CODEX_HANDOFF.md. Capture actual context
admission separately from the probe's verdict. Do not change Galatea I.
