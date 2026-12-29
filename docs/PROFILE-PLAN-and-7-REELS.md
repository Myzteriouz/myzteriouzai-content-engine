# @myzteriouzai — Faceless Reels System (draft-only)

Account: **@myzteriouzai only** (connected/verified 29 Dec 2026). Other connected accounts (i_ahaan, poetic_era) are NOT used for this.
Rule: **nothing posts without Ankit's explicit approval of the exact draft.** No auto-posting, no spam, disclose AI where Instagram asks, original scripts/voice only.

## Niche (one line)
AI testing + AI agents, explained simply for QA/SDET and builders. Faceless: big text + voiceover + screen-style visuals. No client names, no paper-submission claims, neutral topics.

## Positioning
- Bio draft: `AI tests AI 🤖 | QA • SDET • Agents | 1 simple reel/day | Who tests the testers?`
- Pillars: 1) Who tests the testers (trust) 2) Agent tools in 30s 3) QA career hacks 4) Build-in-public demos
- Format: 9:16, 1080×1920, 18–35s, hook in first 2s, captions burned in, CTA = comment keyword / follow.
- Cadence test: 1/day × 7 days, then judge saves/shares (not views alone). Kill/keep rule: keep format if ≥2 reels beat median saves; else change hook style.

## Optimised stack (from stored Solution Map)
| Layer | Repo | Role here | Optimisation |
|---|---|---|---|
| Script/hooks | Jakeschincariol/instagram-agent-skill (MIT) | hooks, captions, weekly plan | draft-only, human approve |
| Render (main) | harry0703/MoneyPrinterTurbo (MIT) | topic→script→stock→TTS→subs→9:16, no GPU | 1080×1920, short script ≤90 words, Edge TTS free, stock only licensed/free, captions on |
| Visual upgrade | ATH-MaaS/Pixelle-Video (Apache-2.0) | ComfyUI visuals for hero reels | use only when GPU/API budget approved; not daily default |
| Voice/captions | Kokoro / Edge TTS + whisperX (from map) | free voice, word captions | ₹0 default |
| Approval | human gate | exact draft + caption shown first | hard gate |

Cost target: ~₹0/reel (free TTS/stock, own script). Paid LLM/GPU only with approval.
Safety note 29 Dec: clone attempt flagged execution-risk; repo code was NOT run/installed. Config below is our own template; before first real run, review repos / approve running them.

## First 7 reels (hook → script beats → CTA)
1. **"AI wrote the test. AI approved it. Nobody checked."** — broken test passes → trust gap → 3 checks (mutation, oracle, flake) → CTA: comment TRUST
2. **"Your Playwright test is lying to you"** — green ≠ correct, assert on wrong thing → fix: assert user outcome → CTA: follow for QA truths
3. **"3 free AI tools every SDET should try"** — browser agent, test generator, failure triage → one line each → CTA: save this
4. **"I let an agent fix failing tests"** — demo beats: fail→read log→patch→rerun → guardrail: human approves merge → CTA: comment AGENT
5. **"Flaky test? It's not random."** — timing/data/order causes → quarantine + root-cause → CTA: share to your QA group
6. **"RAG in 20 seconds"** — RAG (AI looks up your docs before answering) → why QA docs fit → CTA: comment RAG
7. **"Who tests the testers?"** — series intro, weekly trust checks → CTA: follow @myzteriouzai

Each script: ≤90 words voiceover, on-screen text = hook + 3 bullets max, caption = 2 lines + 5 hashtags (#SDET #Playwright #QAAutomation #AIAgents #SoftwareTesting), alt text written.

## Workflow
Idea (agent-skill) → script draft → Ankit approves script → render (MoneyPrinterTurbo default / Pixelle hero) → captions check → Ankit approves exact video+caption → post manually/official scheduler → log saves/shares/comments → next hook from winners.

## Update 29 Dec — 50-topic series replaces first-7 queue
Topics now Ankit's 50 reel ideas, Series 1–5 (architecture; self-evolution/reliability; memory/models/retrieval; security/trust; engineering/QA). Full list + first-five scripts: `TOPICS-50-AND-FIRST-FIVE-SCRIPTS.md`.
Format: 25–45s visual explainer, hook → animated diagram → takeaway → website CTA ankitmistri.com. **No Scorecard.**
First five rendered as silent 30s 1080×1920 drafts in `drafts/` (#1, #11, #17, #28, #38). Add licensed audio/voiceover in app. Nothing posted; exact draft approval required.
