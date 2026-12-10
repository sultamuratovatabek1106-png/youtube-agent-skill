---
name: reels-sat-montage
description: >-
  Edit a vertical talking-head video (Reels / Shorts / TikTok, 1080x1920) in the "SAT-matematika" style:
  a giant headline behind the speaker's head, tilted ✓/✗ badges, yellow tags, word-by-word subtitles with
  yellow keywords, punch-in camera, synth music bed + SFX, profile pill or phone pill at the end, and a
  download page. Built for Karakalpak-language finance videos. Use for "смонтируй видео", "монтаж как
  обычно", "субтитры и sfx", "сделай как прошлый ролик", "смонтируй по скиллу", or a new .mov/.mp4 with
  the speech text.
---

# reels-sat-montage

The user (writes in Russian) sends a phone video and the speech text, usually in Karakalpak. You return a
finished Reel on a download page. Reply in Russian, short and concrete.

## Standing preferences (agreed with the user - keep them unless told otherwise)

- Zoomed framing (base zoom 1.25, punch-ins 1.34-1.46 on key numbers). The user liked it.
- Headlines: ONE line, never split a word. Money in millions: `4,777 MLN`, `141,2 MLN`, `1 MLRD`, `17%`
  (comma decimals). Not `4 777 MIŃ`.
- NO top progress bar, NO closing summary panel (they covered the face).
- NO comment-call box (`CTA_ON = False`) unless the user asks for it in this video. The spoken line
  stays in the subtitles. Tried and turned down: a comment box on the closing question.
- Closing "layk basıp ketiń": subtitles only. No `LAYK` headline and no like animation (both were turned
  down). `LIKE = (t_in, t_tap, x, y)` (heart tap) exists in render.py but stays off unless asked.
- End card: profile pill "name + verified badge + @handle" slides up from the bottom and stays to the end.
  For the user's own videos: `CARD_NAME = 'Ахмед Хосаев'` (Cyrillic, as he writes it), `CARD_HANDLE =
  '@axmed.xosaev'`, with his round photo as `CARD_AVATAR` (ask for the photo or a screenshot of the pill and
  crop the avatar; keep it out of the repo). It comes in
  timed to the closing question (not a fixed second; if the user names a second that lands mid-explanation,
  say so and use the closing question). Ads for another brand: no profile pill unless asked; phone numbers
  go in a phone pill under the subtitles when the speaker says "tómendegi nomerler...".
- Music: on by default; the user may say "без музыки" -> `MUSIC = False` (voice + SFX only).
- Subtitles follow what is actually said, with corrected spelling; big headlines may show the exact
  figure (e.g. speech "2 830 mıń", math 2 833 333 -> headline `2,833 MLN`) - mention such choices.
- Videos never go to a public GitHub repo. Deliver through an artifact download page.

## Workflow

1. **Setup once per container:** `bash scripts/setup.sh` (ffmpeg, faster-whisper, mediapipe, opencv-contrib,
   matting model). Fonts are in `assets/fonts`.
2. **Get the video.** Chat uploads land in `/root/.claude/uploads/<session>/`. The user may also attach it
   to a GitHub release of their repo: `gh api repos/<owner>/<repo>/releases`, then download the asset with
   `gh api -H "Accept: application/octet-stream" repos/<owner>/<repo>/releases/assets/<id> > in.mov`.
   Work in the scratchpad. Probe: `ffprobe` (duration, size, fps - 60 fps sources are fine).
3. **Check the text.** If the Karakalpak skill (`qaraqalpaq-tili`, `node scripts/check.mjs "text"`,
   `--soz word`) is available, run the speech text and every on-screen string through it. Fix real errors
   (e.g. soma -> summa, obshiy -> ulıwma, arzlaw -> arzanlaw, daramat -> dáramat, ġ -> ǵ), keep names,
   terms and inflected forms the dictionary does not list. Report the corrections as a short list.
   Uppercase headlines: ı -> I (USIL, QIMBAT) is correct.
4. **Transcribe:** `ffmpeg -i in.mov -ac 1 -ar 16000 src.wav`, then
   `python3 -I scripts/asr.py src.wav medium kk > words.txt`. Karakalpak works best as `kk` + `medium`.
   If a stretch is missing, cut it out and transcribe it alone (`kk`, then `uz`). Numbers are often misheard
   (e.g. "alpıs bes" -> 600): also run `large-v3 kk` and `medium uz`, and trust the user's text for figures.
5. **Storyboard:** copy `examples/story_example.py` to `story_<topic>.py` and fill it from the word timings:
   - a headline for each beat (number, key word, verdict), timed to the spoken word;
   - badges for verdicts (`ok` / `no` / `down`), one at a time; tags for context and growing lists;
   - subtitles split at pauses (≤ ~45 chars), `*keywords*` yellow;
   - camera cuts in pauses, punch-in on the biggest numbers, shake + boom on the hardest verdict;
   - `FACE` from a frame (`ffmpeg -ss 5 -i in.mov -frames:v 1 f.jpg`);
   - bright room -> dark headline `COLS`/`STRIKE_COL` + `light` grade; dim room -> defaults + `dark`.
6. **Preview:** `scripts/still.sh story.py in.mov previews <dark|light> 1.5 8 20 ...` and look at
   `previews/contact.jpg`. Fix overlaps (badge on face, headline unreadable) before the full render.
7. **Render** (~0.33 s per frame, run in background): `scripts/build.sh story.py in.mov out.mp4 <dark|light>`.
   "Broken pipe" from the decoder at the end is harmless. Check a few frames and loudness
   (`ffmpeg -i out.mp4 -af ebur128 -f null -` -> about -14 LUFS).
   **Change only the sound** (e.g. "без музыки"): set `MUSIC = False`, then `scripts/resound.sh story.py in.mov
   built.mp4 new.mp4` - the picture is copied, only the audio is rebuilt (seconds). Works on the compressed copy too.
   **Change only the ending?** Do not render again from zero (~15 min): `scripts/retail.sh story.py in.mov
   built.mp4 T0 new.mp4 <dark|light>` renders from T0 onwards, splices it on, and rebuilds the sound (~3-4 min).
8. **Deliver:** `scripts/compress.sh out.mp4 dl/<name>.mp4` (fits the 32 MiB artifact limit), poster
   `ffmpeg -ss <t> -i out.mp4 -frames:v 1 -vf scale=720:1280 -q:v 3 dl/poster.jpg`, copy
   `download/index.html` to `dl/` and replace `__TITLE__`, `__FILE__`, `__SIZE__` (bytes), `__META__`
   (e.g. `40 с · 23 МБ`). Publish the three files as an artifact, then declare the `downloads` capability
   on it (the page's save button uses it). For a revision, republish to the same artifact.
9. **Reply:** link, what is in the video (headlines, badges, ending), corrections made, any choices that
   differ from the request. Revisions: edit the storyboard, re-render, republish.

## Files

- `scripts/render.py` - frame compositor (reads raw RGB frames on stdin, writes them on stdout; `--still T out.png src`).
  Storyboard module from `$STORY`, grade from `$GRADE`, model from `$REELS_MODELS` (default `~/.cache/reels-sat-montage`).
- `scripts/music.py` - original synth bed (F minor, 80 BPM) + SFX keyed to the storyboard.
- `scripts/card.py` - profile pill (`CARD_NAME`, `CARD_HANDLE`, `CARD_AVATAR`).
- `scripts/build.sh`, `retail.sh` (re-render the tail only), `resound.sh` (sound only), `still.sh`, `compress.sh`, `setup.sh`, `asr.py`.
- `grades/dark.txt`, `grades/light.txt` - ffmpeg colour grades.
- `download/index.html` - download page template.
