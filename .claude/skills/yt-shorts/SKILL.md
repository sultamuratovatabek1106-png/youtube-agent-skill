---
name: yt-shorts
description: >-
  Find the Shorts hiding inside a long video and write them, using the
  transcript to pick self-contained moments. Use for "cut this into shorts",
  "clip this", "repurpose this video", "what should I clip".
  По-русски: «шортсы из видео», «нарежь на Shorts» для Milo.
---

# yt-shorts

## Which channel

This repo runs two channels. Read the profile before anything else; it is the voice file.

- **Milo Wonders**: `channels/milo/profile.md`, published list in `channels/milo/videos.md`
- **UNSAID**: `channels/unsaid/profile.md`, published list in `channels/unsaid/videos.md`

Paths are from the repo root. If the channel is not clear from the request, ask which one. If the
request covers both, do them one after the other and never mix the voices. Talk to the user in
Russian; everything that goes on the channel is in English. Where a profile and this skill
disagree, the profile wins. Tools below live in this skill's folder: run them by their full path.

A Short cut out of a long video is not a clip of the best moment. It is a moment that **survives
without the video around it**, which is a much smaller set.

Milo only: UNSAID has no long videos, its Shorts are written by `/yt-script`.

For Milo cut whole shots, so a phrase is never broken, and keep to the Shorts rules in the profile.
Check `channels/milo/videos.md` first: a moment that is already a Short is not used twice.

## Picking

Read the transcript and find spans of 20-55 seconds where all three are true:

1. It opens on a complete thought. If the first sentence needs the previous minute, it is not a Short.
2. There is a turn in it - a claim, then something that complicates or proves it.
3. It ends on a line, not a trail-off.

Rank the candidates and show the user the top five with their timecodes and first line, so they can
reject one without reading the whole transcript.

## Writing each one

- **A NEW first line.** The long video's line assumes context this viewer does not have. Write the
  replacement and run it through `../yt-script/hookscore.py`.
- **On-screen text for the first two seconds**, different words from the spoken line.
- **A loop point**: what the last line sets up so the first line answers it.
- Vertical framing note - what gets cropped out of a 16:9 frame and whether that matters.

## The gate

Nothing here publishes. This skill writes and you publish. Every output ends in a block the user
copies, and the last line of every run is the question: **ship it, or change it?**
