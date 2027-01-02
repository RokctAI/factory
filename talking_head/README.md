# talking_head

Talking, blinking faces for team members, made on CPU from their one approved
portrait and their approved voice lines. The app gets **pictures and a timing
file, not video**: it plays the line's own audio and swaps mouth pictures on a
still base picture, with eye pictures for blinks.

## One line

`make_face_pack.sh <portrait> <voice> <text> <out dir> [normal|clear]`

1. `align.py`: lines the text up with the voice (torchaudio wav2vec2 base 960h, English).
2. `still_head.py` + `lpcore.py`: LivePortrait draws the face with the head held
   still; only jaw and lips move (letters pick the shape, loudness sets how open).
   `clear` is the Grade R-3 mouth: wider, rounder, held longer.
3. MuseTalk v1.5 redraws the lips from the voice.
4. `sharpen.py`: MuseTalk smears the lower face, so Real-ESRGAN sharpens the lips and
   teeth, and round them the portrait's own fine detail (beard, moles, pores) comes back.
5. `face_pack.py`: keeps the distinct mouth pictures (cut below the nostrils),
   a median base picture, eye pictures (open, half, shut) and `timing.json`.

The voice file is only read, never changed.

## One member

`pack_persona.py <lines dir> <face dir>` merges every line into one shared set
of mouth pictures, so all greetings and sign-offs reuse the same pictures and
each line keeps only a small timing file:

```
face.json                 size, mouth_box, eyes_box, line list
base.webp, eyes_*.webp, m000.webp ...
<category>/<line>.json    fps, mouth (picture per frame), blinks
made_with.json            drawn with the tools listed below, which allow business use
```

The server gives a pupil no set without `made_with.json`, and the app then shows the
still portrait. Only `pack_persona.py` writes it: never put it into an older set by hand.

There is one pack per style (`normal` and `clear`).

`play_face.py <face dir> <category>/<line> <out frames> [--sway]` previews a
line the way the app plays it. Any head movement is applied to the whole
composed picture, so eyes and mouth always move with the head.

Members with no voice yet get pictures only (`--no-lines`): their portrait
speaks a few stand-in lines and no timing files are kept. Their real lines are
drawn once their voice exists. Timing real lines against stand-in pictures was
tried and dropped: the mouth drifted off the words.

## Running it

```
source <(bash talking_head/setup.sh ~/.talking_head | sed 's/^/export /')
```

`.github/workflows/face_pack.yml` (manual run: members or `all`, style, lines)
makes members' packs and opens one pull request in the private voice repo next
to their voices (`voices/team/<kind>/CAPS/<persona>/face/<style>/`).
`plan_faces.py` decides from the repos' file lists which lines each member is
drawn from (their own voice, or the stand-in lines when they have no voice
yet). Each line is its own job, since a line takes about an hour on a GitHub
runner; a last job per member merges the lines. Nothing is committed here.
Logs carry names, counts and sizes only.

**Speed:** roughly 40 to 60 minutes for an 8-second line on a GitHub runner, about
a second a frame of it for the sharpening.

**Engines and their licences.** Supacharge is a paid school, so every model here,
code *and* weights, must allow business use. Read the maker's own licence for the
weights before adding one (read for these on 2 January 2027):

| What | Used for | Licence of the weights |
|---|---|---|
| Google BlazeFace, from MediaPipe's `face_landmarker.task` | finds the face (`face_finder.py`) | Apache-2.0 (its model card) |
| LivePortrait (KwaiVGI), with its `landmark.onnx` | draws the face; 203 points on it | MIT, without InsightFace's models |
| MuseTalk v1.5 (TMElyralab) | the lips | MIT, "for any purpose, even commercially"; taught on HDTF, which is CC BY 4.0 |
| sd-vae-ft-mse, whisper-tiny | inside MuseTalk | MIT |
| Real-ESRGAN `realesr-general-x4v3` and `-wdn-x4v3` | sharpens the mouth (`sharpen.py`) | BSD-3-Clause |
| wav2vec2 base 960h (torchaudio) | times the letters (`align.py`) | MIT |

Not to come back, whatever a guide says: InsightFace `buffalo_l` (research only),
torchaudio `MMS_FA` (CC-BY-NC), MuseTalk's face-parse weights (taught on CelebAMask-HQ,
non-commercial), GFPGAN (names StyleGAN2 and DFDNet parts, non-commercial), CodeFormer
(non-commercial). `setup.sh` removes InsightFace's folder from LivePortrait, so a step that
asks for it stops with an error. `test_licences.py` looks for these names.

MuseTalk's own mmpose face finder and face-parse network are replaced by
`musetalk_preprocessing.py` and `face_parsing.py`, which ask `face_finder.py`.
