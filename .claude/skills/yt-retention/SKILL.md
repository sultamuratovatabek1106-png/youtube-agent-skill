---
name: yt-retention
description: >-
  Read a YouTube Studio audience-retention export and find where viewers
  actually leave, then say what to change. Use for "why do people stop
  watching", "my retention is bad", a pasted retention chart or CSV, or "fix
  my pacing".
  По-русски: «удержание», «почему уходят зрители», «почему не досматривают».
---

# yt-retention

## Which channel

This repo runs two channels. Read the profile before anything else; it is the voice file.

- **Milo Wonders**: `channels/milo/profile.md`, published list in `channels/milo/videos.md`
- **UNSAID**: `channels/unsaid/profile.md`, published list in `channels/unsaid/videos.md`

Paths are from the repo root. If the channel is not clear from the request, ask which one. If the
request covers both, do them one after the other and never mix the voices. Talk to the user in
Russian; everything that goes on the channel is in English. Where a profile and this skill
disagree, the profile wins. Tools below live in this skill's folder: run them by their full path.

The retention graph is the only honest feedback YouTube gives you. Almost nobody exports it.

```bash
python3 retention.py retention.csv --duration 600
python3 retention.py retention.csv --transcript transcript.srt
```

Getting the file: Studio -> a video -> Analytics -> Engagement -> the audience-retention chart ->
the download icon -> "Audience retention".

A 14-second UNSAID Short has no "first 30 seconds": read the first 2 seconds and the "viewed vs
swiped away" number from Studio instead, and ask for a screenshot if there is no export.

## Three different problems

- **HOOK LEAK** - what is lost in the first 30 seconds. Under 25% is healthy. This is always the
  first thing to fix and it is always the first fifteen seconds of script, never the edit.
- **CLIFFS** - single steep drops. A cliff is a moment: a topic change with no signposting, a
  sponsor read, a long setup. With `--transcript` the tool prints what was being said there, which
  is what makes the report actionable instead of interesting.
- **SLIDE** - the steady bleed across the middle. A flat slide is pacing. The fix is cutting, not
  rewriting.

## What to hand back

Name the single biggest leak and one change for it. Not a list of five. Then, only if asked, the
rest. And if the hook leak is healthy and the slide is flat, say the video is fine and the problem
is packaging - send them to `/yt-package`.

## The gate

Nothing here publishes. This skill writes and you publish. Every output ends in a block the user
copies, and the last line of every run is the question: **ship it, or change it?**
