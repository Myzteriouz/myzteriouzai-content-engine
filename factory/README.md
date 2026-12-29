# Cinematic factory v1 — draft only
The first episode uses three original AI-generated visual plates, kinetic composition, timed synthetic narration and an animated technical overlay. This is a 2.5D cinematic reel, not photorealistic 3D character animation. The interactive world in world/index.html is a separate lightweight, perspective-projected simulation.

## Run
- Python 3.10+, Pillow, NumPy and FFmpeg (ffprobe); DejaVu fonts.
- Generate three portrait plates in a single landscape 3:2 triptych: ant-level forest macro, overhead trail, underground chambers. No words or logos. Generate a 28-second dry narration using the episode beats; supply the WAV locally.
- python renderer/cinematic_reel.py --plates assets/ant-triptych.png --voice assets/narration.wav --output drafts/ant.mp4
- python -m factory.pipeline factory/episode.json --video drafts/ant.mp4 --out drafts/review.json
- python -m unittest discover -s tests -v
- Open world/index.html directly in a modern browser.
- Human reviews exact MP4 and caption. Approval is bound to their hashes; edits invalidate it. No automatic posting code, credentials, or uploads are included. Use the authorized Instagram integration only after exact approval.
- Record actual reach, saves, shares and average watch time; metrics() reports ratios. Compare against comparable episodes, not guaranteed thresholds. This v1 does not have live trend collection, automatic analytics ingestion, generative video, or a production scheduler.

Source assets and generated media stay local/private as in the existing repository policy. The public code contains no credentials or account tokens.
