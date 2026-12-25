---
name: yt-script
description: >-
  Write a YouTube video script from a raw idea - hook options off 21
  formulas, scored, then the full spoken script with the retention beats
  marked. Use whenever the user wants a video script, a hook, an opening
  line, "what should I say", "write my next video", or is about to record
  and does not have the first fifteen seconds yet.
  По-русски: «сценарий», «крючок», «новое видео Milo», «What If видео», «идея/новый ролик для UNSAID».
---

# yt-script

## Which channel

This repo runs two channels. Read the profile before anything else; it is the voice file.

- **Milo Wonders**: `channels/milo/profile.md`, published list in `channels/milo/videos.md`
- **UNSAID**: `channels/unsaid/profile.md`, published list in `channels/unsaid/videos.md`

Paths are from the repo root. If the channel is not clear from the request, ask which one. If the
request covers both, do them one after the other and never mix the voices. Talk to the user in
Russian; everything that goes on the channel is in English. Where a profile and this skill
disagree, the profile wins. Tools below live in this skill's folder: run them by their full path.

One idea into a script somebody finishes.

Two tools live in this folder and both actually run. Use them. Do not eyeball the hook.

```bash
python3 hookscore.py hooks.txt              # rank your hook options
python3 hookscore.py --hook "one line"      # score a single one
```

## Before you write

1. Read the channel profile and `videos.md` (see "Which channel"). Never repeat a published idea.
2. Never invent a number, a result or a source. If a figure would strengthen it and you do not have
   one, ask for it or write the line without it.

## UNSAID has no voice

Skip the spoken script, the word count and `hookscore.py` for UNSAID: the tool was calibrated on
spoken hooks and marks good caption lines as weak. Hand back instead:

- the idea in one line, and why a stranger gets the metaphor in two seconds with the sound off
- a table: seconds, what moves, caption, sound
- the caption (two lines, 32 characters each at most), the title, the description
- asked for several ideas? Make them different metaphors, not one scene in different rooms

## Milo long videos

Use the nine-part structure and the word count in the Milo profile. The hook still goes through
`hookscore.py`. Check every scientific claim against its source before handing the script over.

## The shape

**The first 15 seconds is the whole job.** It does three things or the video leaks: confirm the
click the title promised, open a question the viewer cannot close, and prove the payoff exists.

1. **Hook.** Write FIVE against [the 21 formulas](hooks.json), run them through `hookscore.py`,
   keep the top two, and show the user both with their scores. Never hand over one hook.
2. **The turn** (0:15-0:45). Say what the video is going to do, in one sentence, and start doing it.
   No channel intro, no "before we get started", no subscribe pitch. Those are the single most
   common cause of the 0:30 cliff.
3. **The body.** One idea per beat. Mark each beat with what is ON SCREEN, not just what is said -
   a talking head with nothing to look at is a podcast.
4. **The payoff.** Deliver the thing the hook promised, explicitly, and say that you are delivering
   it: "that is the prompt, it is in the description".
5. **The close.** One ask. Not three.

## What to hand back

- the two best hooks with their scored panels
- the script, beat by beat, with `[ON SCREEN: ...]` on every beat
- the runtime estimate at 150 words per minute
- one line naming which formula the winning hook used and why it fits this idea

## The gate

Nothing here publishes. This skill writes and you publish. Every output ends in a block the user
copies, and the last line of every run is the question: **ship it, or change it?**
