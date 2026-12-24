---
name: zeitrelikt
description: Makes complete history documentaries for the YouTube channel Zeitrelikt, from bare topic to finished Full HD film, in one fixed cinematic style (colour footage, real archive photos, relief maps, words built into the scene, calm transitions, German narration by default). Use this skill whenever the user says they want to make a new video, in any language ("yeni video yapacağız", "yeni video edək", "video düzəldək", "neues Video", "Zeitrelikt"), names a historical topic for a video ("piramitler", "Osmanlı", "Roma"), asks for a documentary script, voice text or a list of pictures to find, or sends a ZIP with MP3 voice parts and pictures for such a film. It is the default for this user's videos and takes precedence over tarix-video / tarih-videosu, which is only for the cartoon-character style when that is asked for by name.
---

# Zeitrelikt

A film goes back and forth between you and the user four times. They bring the topic, the voice and the pictures; everything else is yours: research, script, asset list, maps, edit, sound, delivery.

| | You | Then the user |
|---|---|---|
| 1 | Ask for the topic if it is missing | names it ("piramitler") |
| 2 | Research, write the voice text and the picture list, send both | reads, asks for changes |
| 3 | wait | records MP3s in ElevenLabs, finds the pictures, sends one ZIP |
| 4 | Check the ZIP, make the opening first, then the whole film, deliver | watches, names seconds to fix |

Talk to the user in the language of their latest message (Turkish or Azerbaijani, plain words, no jargon, short). The narration and on-screen words are German unless they say otherwise. They work from a phone and pay for ElevenLabs credits, so never make them redo work: get the text right before it is recorded, and do not send them hunting for pictures you can draw yourself.

If they only say "new video", ask one short question: which topic, and roughly how many minutes (default 10). Do not ask about style; the style is settled.

## Set up

```bash
SK=<this skill's folder>/scripts
bash $SK/setup.sh                    # once per machine, about 2 GB; safe to repeat; retries by itself
bash $SK/new_project.sh <folder>     # text/ voice/ media/ cache/ out/ project.json
export ZR_PROJECT=<folder>; PY=~/.zeitrelikt/venv/bin/python
```
Fill `project.json`: title, subtitle, lang, ui ("tr" or "az"). Sessions end and machines vanish: keep text, plan.json and film.py in the user's repository and commit them; media, voice and cache stay out of it. After you edited any script here, keep the copy in the project.

## Step 2a: research

Search before writing. Collect for the topic: turning points with dates, people with one telling detail each, numbers with a source, places that can go on a map, what is commonly told wrongly, and what is still disputed. Check every number and date that will be spoken against a source; where sources disagree, say "more than a thousand" or "at least" rather than pick one. Keep the links for the reply. Myths may appear as myths.

Look for the film's thread: one concrete thing that opens the film, returns in the middle and closes it (in the Ruhr film: the pumps that may never stop). A film with a thread is remembered; a list of events is not.

## Step 2b: voice text

Read `references/script.md` before writing. In short: 11 to 13 parts, 60 to 180 words each, about 1,400 words for ten minutes; the first sentence is a claim that sounds impossible and is true; people before processes; short sentences, spoken words; numbers and years written out as words so the voice reads them right; the last line returns to the first. One file per part: `text/S1.txt`, `text/S2.txt` ...

## Step 2c: picture list

Read `references/pictures.md`. Write `plan.json`: per part a title and the shots, each tied to the words where it starts. A new picture every 5 to 6 seconds on average, never more than about 9. Alternate footage, photograph, map. Mark what you draw yourself as `C` (maps, numbers, routes, cross-sections): roughly one shot in seven.

```bash
$PY $SK/assetlist.py    # out/<title>-plan.html with copy buttons, and a PDF
```
Send the PDF, and put the HTML up as a private page if a page tool is available, because copying prompts from a phone is far easier there. In the reply: the idea of the film in three sentences, the parts, the rules in a line each (one MP3 per part, exact file names, one ZIP), and the sources. Suggest recording only S1 first to check the voice. Then stop and wait.

## Step 4a: check the ZIP

Unpack into `media/` and `voice/` (rename voice files to S1.mp3 ... if needed), keep `linkler.txt`.

```bash
$PY $SK/voice.py          # listens to every part, compares with the text, stores word times
$PY $SK/check_media.py    # missing, small, upright; contact sheets
```
Look at the contact sheets yourself, every picture. What usually goes wrong: a photo from another country or century shown as this one, modern objects in an old scene, watermarks, the wrong Germany, a famous place that belongs elsewhere. Read `linkler.txt` for what a picture really shows. Report in a short table: complete or not, which ones mislead, what you will do. Replace unusable ones with your own maps and scenes instead of sending the user back, unless they have the means to find another. When a picture is from elsewhere but fits, either caption it truthfully or use it without a claim.

Never colourise archive photos (the user refused it), and keep real faces honest: list low-resolution pictures of identifiable people in `nosr.json` so they are not enlarged by AI. Put frames, borders and printed captions into `crops.json`. Then:

```bash
$PY $SK/prep_media.py     # enlargement and depth for every photo
```

## Step 4b: the opening first

Read `references/style.md` and `references/engine.md`. Build only part 1's opening (30 to 40 seconds) and send it alone. The opening is where the ideas go: words that live inside the scene, one unforgettable effect that explains something, transitions that grow out of the picture. Continue to the whole film when the user approves; if they already said "do it all", carry on.

## Step 4c: the film

Write `film.py` (see `references/engine.md`; a complete real one is in `references/ruhrgebiet/`). After the opening the film calms down: slow moves, soft dissolves, small captions, one chapter name per part, big words only for the few numbers that matter.

```bash
$PY film.py list            # clock of all shots; warns about too short and too long ones
$PY film.py stills          # one frame per shot, contact sheets: look at all of them, fix, repeat
$PY film.py render          # resumable; run in the background; about 40 min for 10 min on 4 cores
$PY film.py mix && $PY film.py check && $PY film.py deliver
```
You cannot hear. So measure: `mix` prints the loudest ambience and where; keep it under -15 dB, and tell the user you could not listen. No music unless they ask; if they send tracks, add them to `MUSIC`.

`deliver` never re-encodes the picture and splits at silent places when the file is above 380 MB (the sending limit was 400 MB). Do not compress further to save megabytes; the user explicitly wants full quality and would rather have more parts. Tell them the order to join the parts and to export at 1080p, 30 fps, high bitrate.

With the film send: a YouTube description (what is an effect or AI picture, credits by licence, under 5,000 characters) and the full source list. Remind them to tick YouTube's "altered or synthetic content" box when effects or AI pictures could be taken for real.

## When they ask for a change

They will name a second in a part. Convert it to film time, look at exactly that place (`at`), measure the sound there, fix the cause everywhere it occurs, then `render <from> <to>`, `mix`, `deliver`, and send only the files that changed. Say plainly what was wrong.
