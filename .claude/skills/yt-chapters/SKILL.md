---
name: yt-chapters
description: >-
  Write YouTube chapters from a transcript, validated against YouTube's own
  rules so they actually render. Use for "add chapters", "timestamps",
  "break this video into sections".
  По-русски: «главы», «таймкоды».
---

# yt-chapters

## Which channel

This repo runs two channels. Read the profile before anything else; it is the voice file.

- **Milo Wonders**: `channels/milo/profile.md`, published list in `channels/milo/videos.md`
- **UNSAID**: `channels/unsaid/profile.md`, published list in `channels/unsaid/videos.md`

Paths are from the repo root. If the channel is not clear from the request, ask which one. If the
request covers both, do them one after the other and never mix the voices. Talk to the user in
Russian; everything that goes on the channel is in English. Where a profile and this skill
disagree, the profile wins. Tools below live in this skill's folder: run them by their full path.

```bash
python3 chapters.py transcript.srt --target 8
```

UNSAID has no chapters. For Milo use the long video's `subtitles.srt`.

## The rules, which are not optional

A chapter list that breaks any of these silently does not become chapters at all - the block just
sits in the description doing nothing:

- The first entry must be **00:00**.
- There must be **at least three**.
- Each must be **at least 10 seconds** long.

The tool checks all three and tells you when a list is invalid rather than letting you paste it.

## Retitle every line

`chapters.py` finds the BOUNDARIES well - it scores the pauses you actually took by how much the
vocabulary shifts across them. The titles it emits are the topic words, and they are a draft. A
chapter called "Thumbnails Titles Packaging" is a placeholder. Rewrite each one as the promise of
that section, in the user's voice, three to five words.

Chapters are also a retention diagnostic: if a section cannot be named in five words, it is two
sections or it is filler.

## The gate

Nothing here publishes. This skill writes and you publish. Every output ends in a block the user
copies, and the last line of every run is the question: **ship it, or change it?**
