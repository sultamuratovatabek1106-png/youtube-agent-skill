---
name: yt-package
description: >-
  Write and lint the title and thumbnail for a YouTube video as one pairing,
  checking truncation, duplication and vagueness before publish. Use for
  "title ideas", "what should I call this", "thumbnail text", "my CTR is
  bad", packaging, or any request to rename or repackage an existing video.
  По-русски: «название», «обложка», «придумай заголовок» для Milo или UNSAID.
---

# yt-package

## Which channel

This repo runs two channels. Read the profile before anything else; it is the voice file.

- **Milo Wonders**: `channels/milo/profile.md`, published list in `channels/milo/videos.md`
- **UNSAID**: `channels/unsaid/profile.md`, published list in `channels/unsaid/videos.md`

Paths are from the repo root. If the channel is not clear from the request, ask which one. If the
request covers both, do them one after the other and never mix the voices. Talk to the user in
Russian; everything that goes on the channel is in English. Where a profile and this skill
disagree, the profile wins. Tools below live in this skill's folder: run them by their full path.

The title and the thumbnail are ONE unit. Writing them separately is why most packaging fails: the
thumbnail repeats the title, and half the click surface says the same thing twice.

```bash
python3 title.py --title "..." --thumb "AI RAN IT"
python3 title.py titles.txt            # one per line, ranked
```

## Before you write

1. Read the channel profile and `videos.md` (see "Which channel"). Never repeat a published idea.
2. Never invent a number, a result or a source. If a figure would strengthen it and you do not have
   one, ask for it or write the line without it.

## Rules the tool enforces, and why

- **60 characters** is where desktop search truncates, **40** is a mobile home feed. Both are
  reported because they fail differently: a desktop cut loses the tail, a mobile cut can lose the
  subject.
- **The thumbnail must not repeat the title.** Different words, same promise.
- **Three words maximum on the thumbnail.** At feed size a fourth word is a grey smear.
- **A number, a name or a date** beats every adjective available to you.
- **Two all-caps words is the ceiling** before a title reads as spam.

## Per channel

- **Milo long video**: title and thumbnail. The bottom-right corner stays empty for the duration.
- **Milo Shorts**: title only. A concrete moment of the story, not another "What if".
- **UNSAID**: title only, one third-person sentence. The no-number warning does not apply to it.

## Write ten, keep two

Generate ten titles, run them all through `title.py`, show the user the top three with their scores
and the specific issue on each. For the winner, write the thumbnail brief: the expression, the
framing, the three words, and what the background has to do to hold contrast at feed size.

## The gate

Nothing here publishes. This skill writes and you publish. Every output ends in a block the user
copies, and the last line of every run is the question: **ship it, or change it?**
