> This file lives in GitHub: RokctAI/factory, branch `rokct/duet-handoff`, path `docs/handoff/HANDOFF.md` (https://raw.githubusercontent.com/RokctAI/factory/rokct/duet-handoff/docs/handoff/HANDOFF.md). Memory index: https://raw.githubusercontent.com/RokctAI/factory/rokct/duet-handoff/docs/handoff/MEMORY_INDEX.md

# Vibevoice project handoff to Duet (written 2026-12-12 by the Claude coordinator)

Owner: Ray (GitHub RendaniSinyage; Africa/Johannesburg). Ray does not code: explain by outcome, ask only about goals, listening verdicts and merges.
Repos: RokctAI/factory (public engine), RokctAI/agent, plus private RokctAI/lessons, film, supacharge, the-rokct-protocol.
Full standing rules and decisions: project memory index (/channel_private/MEMORY.md and the linked files). READ IT FIRST.

## How to use this file (for Duet)
1. Read project memory (MEMORY.md and linked files). 2. Read this file. 3. Recreate one task per thread below, using the thread title as the task name.
4. For each OPEN task, the first thing it tells Ray is the "Last message / open ask" quoted below (so Ray sees the same ask he was last given). 5. Keep owning the PRs listed for that task.
6. Environment: each task has its own fresh box (4-core Xeon, 15 GB, Ubuntu 24.04). Nothing installed survives, so each task re-installs its tools from the notes below, and keeps anything worth keeping in GitHub.
   Known install facts: VibeVoice needs vibevoice-community/VibeVoice, a CPU venv with torch and transformers==4.51.3, model microsoft/VibeVoice-1.5B (5.1 GB, rev c00898d2, cfg 1.3, 10 steps). Memory cap is ~11 GB per tool call, one render at a time. Reach huggingface.co: needs the HF-enabled environment. Use org secret MONOREPO_PAT; never ask Ray for a new token. Talking tutors use LivePortrait + MuseTalk (CPU).
7. Standing process rules (from project instructions): run the "gatekeeper" skill (The-Rokct-Protocol) before marking any PR ready; Ray only merges ready PRs. Each session opens ONE draft report-only PR (never flipped to ready), task first in its description, listing every PR with state; code goes in separate PRs. Keep .rokct/memory.md, decision_log.md, project_map.md, active_session.txt current; session reports in .rokct/sessions/ (never delete). Run `python .rokct/initiate.py` at session start (cloud 403s are expected: note and tell Ray). Start thread sessions on claude-opus-5-5, no Fable. Use scripts for bulk work (token thrift). PR bodies start with the attribution lines from project settings. Never name voice donors in repos (use Voice A/B).
8. Keep-alive chain (old hourly poke) is no longer needed unless renders are running.

## OPEN tasks (need Ray)

### 1. Test video models on CI (thread cmsg_01UhyFVVLPgH34K3HW6sZH1EFjAQ4vekKQRpUeFy2nznfW) — BLOCKED on Ray
Goal: anime/microdrama stills and video on free CI (Glass Sneakers ep.1 board). PRs: agent #876 (draft), factory #85 (draft); film PR 43 holds the board + 18 s clip. Files: /mnt/project-files/anime-board/.
Last message (2026-12-08): "The second redraw is better, but panel 6 is still not right. The big background face is gone, but there's now a second floating head of Precious beside her, and her top is cropped again. Panel 1 shows a metal object on a table, still no sneaker. The new board and video are attached. The cause is panel 6's script line: it packs three people and three actions into one shot (Precious filming, Gugu giving an order, Thandeka). This model then draws extra faces to fit them in. My suggestion is to split that shot into one action per panel. Object-only shots like the sneaker need a different model, because this one only draws people well. I've stopped the retries until you say which way to go."
Ask to Ray: split panel 6 into one action per panel, and choose a different model for object shots (sneaker)?

### 2. TTS engine bake-off (thread cmsg_01UhyFVVLPgH34K3HW6sZH1E3oASncGTQxzmcp5SUJbYYn; titled "Check renders since Oct 5" in the list)
PRs: factory #164 (draft, clones of Ray's voice), merged #156, #122, #121, #77. Open asks to Ray (verbatim essence):
- Decide on Polly's Ayanda voice: "Amazon Polly has a real South African English voice called Ayanda, pay per character, no subscription. If a synthetic read is good enough and you don't need it to be a specific person, that's available today."
- Keep or pull factory #164: "that repo is public, and pushing the branch is what made those files readable, not merging. So the four clones are already out there... If you'd rather it weren't public, say so and I'll delete the branch and close the PR... If you're fine with it, nothing to do."
- Optional: record a new 60-90 s script at teaching pace, voice-memo app (not WhatsApp), file sent as is. Does not gate launch.
- Security: revoke the Hugging Face token pasted in plain text (huggingface.co/settings/tokens).
- Docs fix: docs/tts-engine-options.md has three licence errors (Piper GPL-3.0, Pocket TTS CC-BY-4.0 weights, VoiceStudio non-commercial); a small PR on Ray's go-ahead.
Last message in thread (2026-09-20): accent-conversion findings: call-centre tools (Sanas, Krisp, etc.) do not support South African; speech-to-speech (OpenVoice v2, RVC, MIT, CPU) keeps accent and swaps voice; Polly Ayanda exists. Voice conversion test was running. Related memory: tts-engine-bakeoff-cpu, accent-transfer-verdict, pocket-tts files.

### 3. G-Vita instant drink (thread cmsg_01UhyFVVLPgH34K3HW6sZH1EWmhb64sG4dapeVZdJy8bdt)
JuvoPops freezit R&D (see memory juvopops-freezit-project). Ray told it (2026-09-20) "ok not yet. keep yourself idle"; it replied "Sure thing — idle until you're ready." Earlier it was waiting for a pH meter reading of process water (acid dosing for freezit/iced-tea/flavoured-water) and the chili sauce container decision.
Ask to Ray: "tell me your target monthly volume (litres per month) and I can price the three routes (raw ingredients, bulk powder, compound + sugar) per litre properly." Bulk finds: Staple Suppliers 25 kg cooldrink powder R712.50, UKM Foods, Dynamiko premixes. Sugar-free powder freezes rock hard; JuvoPops spec is 9.5% real sugar.

## Paused / waiting
### 4. Make tutors talk and blink on screen (cmsg_01UhyFVVLPgH34K3HW6sZH1EHZmtivHCQNULFJboag6x89) — resolved but PAUSED by Ray
PRs merged: agent #641; factory #67, #76, #79, #82. Last message (2026-12-04): "The T-shirt work is paused. Nothing in the repos or packs has changed. One test picture of tutor_001 in a plain grey T-shirt had already finished before the pause came in. It took about 5 minutes on the CPU, and no one has looked at it yet. I've kept it, and I can show it whenever you want to pick this up again." Ray paused it as a waste of resources. Scope rules are in memory (talking-tutors).
### 5. Verify faces wired into lessons (cmsg_01UhyFVVLPgH34K3HW6sZH1E3LTAjiEr5TvLM1o9qareKt) — resolved
PRs: agent #880 closed (fix branch kept), agent #881 draft = its report PR (stays draft). Last message (2026-12-04): "Ray, the prompt for the other project is ready. Paste it in as it is: talking-tutors/faces-in-lessons-fix-prompt.md. It covers the five fixes: the download blocker, Kavitha's clear pack for R-3, the greet-then-share-screen opening, no faces during the break, and downloading each pack only when it's first needed." Code for those fixes is meant to be done in the other project (Duet can now take it; reuse the branch behind #880).

## DONE (resolved, for reference)
- Unify audio into one rokct-media engine (cmsg_...ECeKtXcoKt9wUD5UWRBXLgF). PRs merged: agent #640; factory #66 #69 #71 #74 #75 #80 #83; lessons #283; the-rokct-protocol #610 #612 #615 (closed: factory #73, protocol #611 #613). Last message (2026-11-29): "The animation export works now. Both lesson runs since you merged #83 finished in about 72 minutes and saved their work to lessons; the latest run saved 121 lessons. The remaining backlog will clear over the next few weeks of scheduled runs without anyone touching it." Needs nothing from Ray. Plan in memory: one-audio-engine-plan.
- Test Ray's face and voice for pitch (...EFEr52Vnv7dXvKitHqMBgZS): last status: headshots none look like Ray (needs eye-level daylight photo); pitch line at speed 1 with "Rocket" spelling is good; WAITING on Ray's new quiet recording to clone and render the presentation. Files: ray-avatar/pitch-test-2026-11-27/.
- Write Ray's appearance JSON for Gemini (...EDp816ZrwTVmSTZ5odZ9isG): last message asked "Which one is you now: the close-up selfie (clean-shaven, very short hair) or the outdoor one (beard, fuller hair)?" Not answered in thread. File: ray-avatar/ray_appearance_gemini.json.
- Find India's biggest microdrama companies (factory #70 merged); Make microdramas and TV ads with AI video (factory #68 merged); Check if a PS4 can run models (answered); Tenant container scaling (reports/tenant-container-scale.md); Session handover file; StartupOS markdownlint fix; Time-neutral lesson wording; Pause tutor_001 sample for board writing (agent #558); Find Afrikaans tutors and hosts (afrikaans-voices/, memory afrikaans-voices-c-to-f); Lessons repo releases count (factory #46 #47 #49 #50); Ship app release with demo lesson (supacharge #180); Make natural lesson voices for tutors (agent #543 #554, factory #53, lessons #282); VoiceStudio OmniVoice GGUF check; Render lesson audio on sandbox (factory #51 #52); Render check on Opus (agent #466 #499, factory #30 #31 #34 #37 #41 +more); New public factory split (agent #500, factory #28 #35 #36 +more, engine = RokctAI/factory public, content = RokctAI/lessons private). Their findings are all in project memory.

## Where things live
Shared files folder (/mnt/project-files): afrikaans-voices, anime-board, demo-lesson, microdrama-test, ray-avatar, reports, talking-tutors (face kits, picture_kit_kavitha, factory_wip, scripts). Handover notes from Ray: RokctAI/productivity/SESSION_HANDOFF.md. Recurring lesson render: factory workflow every 3 h, lesson run ~72 min, backlog ~1,788 animation exports clearing on its own.
