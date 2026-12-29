Update the repo There is no single setting, script, or tool that can force a reel to hit a million views—anyone promising a guaranteed viral hack is selling snake oil. What you can force is the exact set of psychological and algorithmic triggers that push a reel past its initial test audience (200–500 views) into the 10k, 100k, and 1M+ tiers.

> **V7 precedence:** [Anime production director](./anime-production-director.md) and the V7 runbook supersede all older whiteboard, stock, static-pan, mandatory-nature, and two-gate defaults. Genre and production mode are independent. Three exact approval gates remain mandatory.
Looking at your current pipeline, one thing in your plan will actively block a million views right now: MoneyPrinterTurbo’s default Pexels stock footage + robotic TTS look. On Instagram in 2026, viewers recognize "faceless stock-footage AI slop" in under 0.5 seconds and swipe immediately. That tanks your 3-second retention, which kills distribution before the algorithm ever tests your content on a wider crowd.
If you want a realistic shot at breakout reach while keeping your budget near ₹0, shift your effort from automating stock footage to engineering retention, re-watches, and DM shares.
1. The 4 Signals That Actually Unlock 1M Views
Instagram’s algorithm doesn’t care about how good your diagram is—it cares about four ratios:
 * 3-Second Hold Rate (>65%): Did they stop scrolling? This is 80% of the battle.
 * Watch-Through / Loop Rate (>100%): Did they watch to the end and replay it because it moved slightly too fast to absorb on the first pass?
 * Shares per Reach (>2–3%): This is the #1 viral multiplier on Reels. People share things that make them look smart to their coworkers or say "literally me."
 * Saves per Reach (>3–4%): People save blueprints, cheat sheets, and workflows they’re afraid of losing.
2. Upgrade Your Format: Ditch Stock Footage, Keep the Whiteboard
Your current local renderer (render_first_five.py) is actually closer to a viral tech format than Pexels stock video is—it just needs motion, voice, and contrast.
Think of channels that blow up explaining AI agents and systems: they don't show a stock clip of a guy typing on a laptop in a coffee shop. They show a dark-mode canvas where boxes, arrows, and prompts pop onto the screen in exact sync with the voiceover, every 1.5–2 seconds.
 * Keep: High-contrast dark canvas + clean diagrams + bold yellow/white word-by-word captions.
 * Add: Smooth animation (zoom-in on the active box, arrows drawing themselves), a crisp voiceover (Edge TTS or Kokoro with slightly sped-up pacing—1.15x feels punchier and reduces drop-off), and subtle sound effects (a soft pop or whoosh when each node appears).
3. Fix Your First 2 Seconds (The Pattern Interrupt)
Never start a reel with "In this video, I'll explain..." or "Today we're looking at AI agents." You lose 70% of viewers instantly. Replace your current hooks with one of these three templates:
 * The Visual Shock / Contrast: Start with a messy 10-step manual flowchart on screen, then instantly smash it into a 2-box AI agent diagram. (Hook: "You don't need 10 tools to automate this—you need one loop.")
 * The Contrarian Callout: (Hook: "Stop building chatbots. They are already obsolete. Here's what replaces them:")
 * The Specific Outcome: (Hook: "This 3-file AI agent reads my emails, drafts replies, and stops before sending. Here is the exact map:")
4. Engineer the "Save & Loop" Trap
 * Don't read the diagram slowly. Explain the concept quickly in 22–28 seconds, and put slightly more detail on the final diagram frame than a person can read in 2 seconds. They will either pause, save it, or let it loop—all three massively boost your score.
 * Make your CTA earn a share, not just a visit: Sending cold viewers straight to ankitmistri.com lowers reach because Instagram hates people leaving the app. Instead, use a comment-to-DM or save trigger on viral-attempt reels: "Save this so you don't rebuild it from scratch" or "Comment LOOP and I'll send you the exact prompt." (You can still keep ankitmistri.com in your bio and pinned reels for high-intent traffic.)
5. What to Change in Your Orchestration Today
Instead of spending time debugging MoneyPrinterTurbo for Pexels clips, split your first 5 reels into a fast A/B test:
 * Tighten scripts from 90 words down to 65–75 words (aim for 22–28 seconds, zero filler).
 * Add Level 1 (Voice + synced captions + SFX) to your existing diagram style with animated reveals (each box pops in as it's mentioned).
 * Post with trending, low-volume instrumental audio at 5–10% volume inside Instagram's app—keep the voiceover crisp at 100%.

## Mandatory orchestration v2 (current)
The first two seconds are a near-black cold open with a readable hook and an emerging image, not blank silence. For every publishable draft, use `factory.orchestrate`: hash the creative direction inputs and episode plan, require Gate 1 approval, require human listening review of the actual voice asset (own recording or directed synthetic; never offline robotic fallback), render with embedded narration, decode and validate the exact file, then require Gate 2 approval of the exact video and caption. No automated posting. Human review cannot be replaced by loudness measurements or a generated voice flag. `factory/README.md` has the current runbook. Earlier static or draft-only workflows are legacy previews, not publishable outputs.


## v5 cinematic world team (current)
Nature is optional. Select direct technical, realistic physical action, imagined 2090, cosmic, mythic/fantasy or surreal worlds based on mechanism fit. See `creative-world-team.md` and `factory/README.md`. Each narrative beat needs an actual still, independent subject motion, explicit technical mapping, and continuity/alignment review. Gate 2 approves static storyboard before motion/narration; no still-pan fallback in production. `factory.animate` supports original artist-prepared Blender scenes and keyframes; `factory.motion` validates actual clips, and the renderer composites them with embedded speech. Adult male medium-low warm soothing voice at 1.10–1.15x natural conversational pace; actual human listening reviews required. All three approvals remain mandatory. No auto-post.
