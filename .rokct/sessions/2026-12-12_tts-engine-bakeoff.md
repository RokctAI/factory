# Session report: TTS engine bake-off (2026-12-12)

Task: pick the text-to-speech route for lesson voices. Continued from the old project thread "Check renders since Oct 5" after the move to Duet (see docs/handoff/HANDOFF.md, section 2).

## PRs owned by this task (checked 2026-12-12)
The handoff lists these as factory PRs. They are in RokctAI/lessons (the repo that kept the old history at the factory split).

| PR | State | What |
|---|---|---|
| lessons #164 | closed 2026-10-01, not merged, branch deleted | voice clone samples |
| lessons #156 | merged 2026-08-24 | cloned voice at teaching pace (VoiceStudio, CPU) |
| lessons #122 | merged 2026-08-20 | speaking-rate and South African English samples |
| lessons #121 | merged 2026-08-18 | bake-off audio: Piper, Kokoro, Pocket TTS |
| lessons #77 | merged 2026-08-12 | VibeVoice reference audio |
| lessons #157 | merged 2026-08-24 | includes the TTS licence corrections in docs/tts-engine-options.md |
| this PR | draft, report only | session report |

## Findings
- lessons is private now, and the #164 branch no longer exists, so the clone samples are no longer readable on GitHub.
- docs/tts-engine-options.md in lessons already gives Piper as GPL-3.0-or-later and Pocket TTS weights as CC-BY-4.0. It has no VoiceStudio entry; VoiceStudio's non-commercial licence is noted in samples/voicestudio/README.md.

## Open asks to Ray
- Amazon Polly's South African English voice (Ayanda) as a synthetic option.
- Optional: a new 60-90 s recording at teaching pace from a voice-memo app.
- Revoke the Hugging Face token that was pasted in plain text.

No installs or renders this session.
