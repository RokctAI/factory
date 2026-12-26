# lesson_preview: board preview GIFs

GIFs that show how a lesson's whiteboard will look and move in the app, in the
handwritten-board style (single-line handwriting, multi-pass sketchy drawings,
chalk grain, digital title). They are for checking content by eye, not shipping.

| Script | Reads | Writes (beside the source) |
| --- | --- | --- |
| `lesson_preview.py` | `animations.export.json` of each session package (lessons repo) | `preview.gif` (390x844 portrait phone), `preview.json` |
| `reel_preview.py` | tutor TikTok `brief.json` with a board format (agent repo) | `board_preview.gif` (360x640), `board_preview.json` |
| `board_layout.py` | **the layout rules, live** (mirrored by the Dart player) | |
| `glyphs_futural.json` | handwriting glyphs (Hershey futural), shared with Dart | |
| `board.py` | GIF renderer | |

```bash
pip install -r lesson_preview/requirements.txt   # plus ffmpeg on PATH
python lesson_preview/lesson_preview.py --lessons-root ../lessons --only trigonometry --max 1
python lesson_preview/reel_preview.py --tiktok-root ../agent/lms/team/marketing/tiktok --only tutor_001/day_01
```

CI: `.github/workflows/lesson_preview.yml` (weekly + manual). Lessons previews go to
lessons main; reel previews go to an agent PR on `bot/reel-board-previews`.

## Timing (voice stays in sync)

- Only the committed export is read. `manim_scene.py`, scripts and voice files are
  never changed, so nothing here can move the voice timing.
- Each primitive starts at its exported `time`. Writing runs at a human pace but is
  squeezed to end before the next event, so the board never runs late.
- The GIF uses the scene clock. The release stretches that same clock linearly to the
  real audio (`lesson_manifest.align_animations`); `--audio-seconds` previews on the
  audio clock. Same order and spacing either way.
- Reel briefs have no per-line timing yet: lines are spread evenly over
  `duration_seconds` until voice timing exists.

## Layout rules (live: `board_layout.py`)

Every primitive is laid out when it arrives, from what is already on the board, with
no look at later events: exactly what the app can do. `lms/dart/lib/src/common/controllers/board_layout.dart`
in RokctAI/agent is a line-for-line port; change one, change the other.
One event's writing is capped at 2.5 s.


- The board is one big scratchpad sheet. Each band gets its own patch inside the
  player's content area (14%-68% of the height, `lesson_player_page.dart`), placed by
  a walk in 8 directions that turns 90 degrees or more at every move (never the same way twice) and never lands
  on earlier work. Steps are a bit shorter than a screen, so
  the edge of earlier work stays in view, dimmed. Camera events pan there over 1.6 s.
- Colours carry meaning: band question yellow, working chalk white, labels pink.
  A boxed answer is green with a green tick. Struck-out working (a lone line through
  a just-written line, Manim's `strike`) turns red with a red strike and a red cross.
  Reels: `<-` notes become a pink note with an arrow pointing at the line; `Check` lines blue.
- **The player must match.** Today's Dart player pans straight down in 0.8 s and uses
  its big-newest-line layout. When this layout is agreed, the same rules go into
  `whiteboard_canvas.dart` / `whiteboard_player.dart`, and any later change here
  needs the same change there.
- The first band-0 text is the title: typed, big for 2 s, then a small header.
- Text is handwritten and wrapped to the phone width; lines that would collide
  flow downward. Short labels (6 chars or fewer) keep their authored spot.
- Maths is written on one line, so a stacked fraction keeps its meaning with brackets
  (`(x - 3)/2`). Powers and little letters are really raised and lowered: `latex_plain` marks them
  `x⌃2⌟` and `H⌄2⌟O`, and `write` moves them. Arrows, Greek and maths signs are drawn, not spelled
  out. `tests/fixtures/board_plain.json` lists the cases.
- A sign the pen can't write yet goes in `make_glyphs.py`, which writes `glyphs_futural.json` and the
  app's `board_glyphs.dart` from one table.
- `rect` around text (SurroundingRectangle) boxes the text where it actually landed.
  The scene's full-frame camera rect is skipped.
- Not yet: doodle pictures (need a free-path primitive in exporter and player), and
  shrinking/parking pieces to make room (needs authoring hints). Both need scene or
  exporter changes and are left for a later step.

Fonts: Hershey `futural` glyphs (exported once from the MIT `Hershey-Fonts` package; Hershey
data free for any use with acknowledgement: U.S. National Bureau of Standards). Title: DejaVu Sans Bold.
