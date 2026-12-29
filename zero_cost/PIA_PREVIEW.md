# Experimental PIA fallback — diagnostic only

A free Kaggle T4 UI experiment demonstrated real image-conditioned motion at
320 × 576, 16 frames, 8 fps (2 seconds), using Diffusers 0.35.2, pinned
PIA/SD1.5 weights, FP16, CPU offload and VAE slicing.
The prior LTX variants were rejected for corrupt frames. Raw PIA was rejected
for severe global color flicker; first-frame Lab distribution matching reduced
observed frame-average luma standard deviation from 29.165 to 0.069 on the
encoded diagnostic clip, with interframe RGB motion MAE 6.907. These are
experiment-specific measurements, not a guarantee of animation quality.
The corrected clip showed a blink and subtle character motion, but residual
texture flicker, low frame rate and limited duration remain. It is not a
production-ready anime shot.

The independent diagnostic runner checks the existing approved job manifest
and packet hash, requires explicit free Kaggle GPU confirmation, preserves raw
and corrected clips, rejects static/high-flicker output and emits a receipt
that can never authorize production or publishing. It does not replace the
approved LTX or V8.2 production runner, and diagnostic filenames/receipts must
not be passed to approved assembly. Human review and a separate model/shot
production approval are still required. No voice reference is used or uploaded.

In a private Kaggle notebook, select a free GPU in the UI and install the pinned
Diffusers version and compatible PyTorch, Transformers, Accelerate,
opencv-python-headless, NumPy, Pillow and video export dependencies. Use the
private approved job bundle; do not expose it in public notebooks. Run one
beat in a separate diagnostic output directory:

```python
from pathlib import Path
from zero_cost.pia_preview import run
run(Path("PRIVATE_JOB_BUNDLE"), "EXACT_APPROVAL_HASH", 1,
    Path("PRIVATE_DIAGNOSTIC_OUTPUT"), confirmed=True)
```

The optional diagnostic prompt is hashed in the receipt; it does not amend
creative approval. Stop if free compute is not available. No paid fallback,
duration padding, repeated frames, or publishing.

Automated gates measure only global color consistency and pixel motion.
They do not establish identity, acting, direction, local temporal coherence,
story alignment or absence of artifacts. Inspect every frame and the moving
clip before considering further work. The module reproduces the tested model
configuration and stabilization approach; the full module requires a new
Kaggle UI run to validate end-to-end.
