# talking_head

Moving faces for team members, made on CPU from their one approved portrait and their
approved voice lines. The app gets, for each short line, **a moving picture without
sound**: it plays the line's own audio and lets the picture follow that audio's clock.
Lesson speech has no moving picture: the still portrait shows.

## One line

`make_face_pack.sh <portrait> <voice> <text> <set dir> <category>/<line> [normal|clear]`

1. `align.py`: lines the text up with the voice (torchaudio wav2vec2 base 960h, English).
2. `whole_face.py`: Ditto turns the voice into movement of the whole face (head, brows,
   cheeks, jaw, lips), and LivePortrait draws the portrait with it. On top of that:
   - the lips shut on every m, b and p, at the moment the voice itself goes dull;
   - blinks come unevenly, and the shoulders breathe and follow the head a little;
   - the portrait's own fine detail (beard, moles, pores) rides on the moving skin, so a
     beard neither smears nor stands still;
   - who smiles with the teeth showing in the portrait speaks from a calm mouth and comes
     back to the smile at the end;
   - the first and the last frame are the portrait itself, so nothing jumps.

   `clear` is the Grade R-3 mouth: it opens wider.
3. `face_set.py line`: makes the moving picture (240 wide, about 0.45 MB for 8 seconds) and
   its timing file. It stops when the first or last frame isn't the portrait.

The voice file is only read, never changed. The settings in `whole_face.py` are the ones
Ray chose on 2 January 2027 from three clips of Sifiso ("2 it is then").

## One member

`face_set.py set <set dir>` checks the lines and writes the two files that make it a set:

```
face.json                 size, base, moving: true, line list
base.webp                 the still portrait, shown between lines
<category>/<line>.webp    the moving picture, 25 frames a second
<category>/<line>.json    fps, frames
made_with.json            drawn with the tools listed below, which allow business use
```

The server gives a pupil no set without `made_with.json`, and the app then shows the
still portrait. Only `face_set.py` writes it: never put it into an older set by hand. An
app that is older than lms_sdk 1.93.0 doesn't know `moving` and shows the still portrait.

There is one set per style (`normal` and `clear`). A member with no voice yet has none:
draw them once their voice exists.

## Running it

```
source <(bash talking_head/setup.sh ~/.talking_head | sed 's/^/export /')
```

`.github/workflows/face_pack.yml` (manual run: members or `all`, style, lines)
makes members' sets and opens one draft pull request in the private voice repo next
to their voices (`voices/team/<kind>/CAPS/<persona>/face/<style>/`).
`plan_faces.py` decides from the repos' file lists which lines to draw. Each line is its
own job; a last job per member makes the set. Nothing is committed here.
Logs carry names, counts and sizes only.

**Speed:** roughly 25 minutes for an 8-second line on a GitHub runner, and all lines of a
member run side by side, so a member takes about an hour.

**Engines and their licences.** Supacharge is a paid school, so every model here,
code *and* weights, must allow business use. Read the maker's own licence for the
weights before adding one (read for these on 2 January 2027):

| What | Used for | Licence of the weights |
|---|---|---|
| Ditto (Ant Group, `digital-avatar/ditto-talkinghead`), its movement model | turns the voice into movement | Apache-2.0, stated for the whole weights page |
| HuBERT, the ear that comes with Ditto | hears the voice | Apache-2.0 with the rest of that page; Facebook's own HuBERT large is Apache-2.0 too |
| LivePortrait (KwaiVGI), with its `landmark.onnx` | draws the face; 203 points on it | MIT, without InsightFace's models |
| Google BlazeFace, from MediaPipe's `face_landmarker.task` | finds the face (`face_finder.py`) | Apache-2.0 (its model card) |
| wav2vec2 base 960h (torchaudio) | times the letters (`align.py`) | MIT |

Not to come back, whatever a guide says: InsightFace `buffalo_l` (research only; one of its
detectors also lies among Ditto's weights, and `setup.sh` doesn't fetch it), torchaudio
`MMS_FA` (CC-BY-NC), MuseTalk's face-parse weights (taught on CelebAMask-HQ,
non-commercial), GFPGAN (names StyleGAN2 and DFDNet parts, non-commercial), CodeFormer
(non-commercial). `setup.sh` removes InsightFace's folder from LivePortrait, so a step that
asks for it stops with an error. `test_licences.py` looks for these names.
