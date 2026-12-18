# Galatea Eats

Experimental Galatea Zero branch based on the previously verified smoke branch at `40b425058598cc4defdc23f19fe0114f3e9eae30`. Original Muse reference commit `8f9bc70b944838ec01cff0d28aa8c8bfb648e9ea` remains untouched. The five supplied pilot files are preserved byte for byte. Archive SHA-256: `d2e123b094c6adb84f24647c1c834bd732521e1eee2bdf7a375a62b589482db1`. Their checksums are in SOURCE_SHA256SUMS.txt.

This branch tests elapsed time after a verified completed wake. The threshold is the supplied pilot's 90 minutes. There are no token-driven needs, live timers, user notifications, or extra executions.

The original pilot tests pass locally. The additional shadow replay runs on an explicitly synthetic clock, with one omitted hourly fixture completion, an idle-only queue, temporary SQLite storage, and an idempotent disposable receiver for one simulated accepted resume. The ordinary replay is held fixed. Future complexity, including other needs and goal selection, remains a proposal. This does not qualify real scheduler availability or external receiver custody.

The branch-specific CI reruns the existing short-control Qwen/PostgreSQL test from Galatea Zero, then admits a host-verified completed model-run anchor after the scheduled result is confirmed in the synthetic inbox. Completion time is assigned using the controlled scheduler clock (scheduled time plus one second). The subsequent gap events and the extra receiver acceptance are simulated. It compares PostgreSQL work state before and after the shadow replay and records results in evidence artifacts. No production or Dot connection is configured.

Run the independent offline checks from this directory:

```sh
python3 -m unittest -v test_wake_gap
python3 shadow_replay.py
```

Galatea I, original reference, and prior Galatea Zero experiments are not modified.
