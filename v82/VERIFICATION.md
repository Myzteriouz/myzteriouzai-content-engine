# V8.2 validation — original proof

- Recovered V8 regression suite: 36 existing tests, plus 15 V8.2 tests; 51 passed.
  The connector retrieved the relevant modules and tests; this is not a claim
  that the entire remote branch test suite or GitHub Actions has passed.
- CPU Blender Cycles rendered 120 actual scene frames at 270×480, 12 fps,
  in bounded ranges; FFmpeg composed the local frame sequence and exported
  a 10-second 720×1280 H.264/AAC portrait video at 30 fps.
- Three shot families have independent scene movement; sampled frames show a
  wide establishing view, an abstract ink treatment, a mechanical close-up,
  and a changed final perspective. Within-shot pixel change, full decode,
  file hash, audio-stream and duration checks passed.
- Audio: original non-musical effects only; peak -3.8 dB, mean -29.7 dB.
  No narration or music in this synthetic proof.
- Native low resolution and visible render grain are limitations. Geometry
  motion is not equivalent to a commercial character animation generator.
  The 30 fps output duplicates native frames and does not add true motion.
  Sampled visual QA is not a human creative sign-off.
- The bounded native-render and compose stages were run separately; the
  single-command orchestration was not timed end to end. No GPU, paid
  services, credits, or publication were used.
- Episode-level validation is separate from native rendering and requires
  verified approved assets and human review. Never commit private episode
  or voice materials or declare unrendered episodes complete.
