# V8 verification — 2026-12-29

Base main: ba1e657f55c51e91ac393a179c81f2e327d77ebc. Baseline: 39 unit tests pass.
V8: 45 unit tests pass including actual CPU animation and negative static-file test.
Test host: Linux, 9 logical CPU threads, 9.73 GiB reported RAM, no detected CUDA,
FFmpeg, Blender 4.3.2, Godot 4.8. These are **not** measurements on Ankit's laptop.

| Check | Evidence/status |
|---|---|
| Low-end hardware routing | 8 GB/no CUDA modeled profile recommends CPU 2D; explicit 3D selects installed Blender; AI blocked |
| Actual 2D video | 3 seconds, 360x640, 24 source fps / 30 MP4 fps, two-core affinity, 1.49s wall time, SHA256 d2f7996c4539034d3944927da46e99f7b47b205243303b1847669391abfc9940 |
| Actual Blender 3D video | 1 second, 180x320, 12 source fps / 30 MP4 fps, two-core affinity, 5.39s wall time, SHA256 9b33f618930da4182c8682b4a2c96dd96ee725272a45ecbb998d77b7aabe2671 |
| Both renders | motion sampling and full decode passed, synthetic original test scene, no narration, not publication-eligible |
| Godot | script parse and headless scene startup exercised; no graphical movie capture on headless host |
| Three.js | Node syntax checked only; local Three.js/Playwright package installation and browser rendering not verified |
| LTX | existing pinned V7.1 integration retained; no eligible GPU/model inference tested |
| Voice | existing pinned Chatterbox Nano gated/offline wrapper; no authorized raw voice sample/model cache available for a take |
| Approval | existing pipeline tests plus missing gate, changed scene/route, wrong duration, no overwrite and no publication tests |

No paid services called, no credit purchase, no upload/publishing of a reel. V8 smoke
samples are low-complexity examples and not fully cinematic final assets. Exact user
story/character assets require implementation and creative review. No claim that a
real laptop sustained full resolution, that any untested engine ran, or that human
quality review has passed.
