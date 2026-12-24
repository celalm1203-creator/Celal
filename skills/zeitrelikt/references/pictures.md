# Picture list (plan.json)

```json
{"title": "Die Pyramiden",
 "styles": {"old": "19th-century expedition photograph, sepia, aged paper, no text", "now": "realistic documentary film still, natural light, no text"},
 "parts": [{"id": 1, "title": "Der Eingang", "shots": [
   {"t": "V", "cue": "Tief im Inneren", "show": "Dar taş koridor, ışık yaklaşıyor", "search": "pyramid corridor torch, giza interior", "prompt": "Narrow stone passage ...", "style": "now", "motion": "A torch comes slowly closer"},
   {"t": "C", "cue": "Zwei Millionen Blöcke", "show": "Blok sayısı: piramit taş taş büyüyor"}]}]}
```
- `t`: V clip, S photo, R real archive photo, C drawn by you. `cue` must be an exact run of words in `text/S<id>.txt`, in order. `show` in the user's language, one plain line. `search` two or three short searches, English first, then the local language. File names S1_01, S1_02 ... are given automatically; C shots get none.
- For R shots of real people or real crimes leave `prompt` out: the page then tells the user not to use AI.
- 70 to 95 files for ten minutes. Fewer if the user is short of time: say which are the 25 that matter most.
- Ask for clips where something moves by itself (water, crowds, machines, sand, sky) and for photographs where stillness carries. The opening needs the strongest five: at least three clips in colour and one large, sharp aerial or frontal picture (1920 px or more) for the effect.
- Sources: Pexels and Pixabay for today, Wikimedia Commons, Library of Congress, Rijksmuseum, The Met Open Access and similar for the past. Never from other people's YouTube videos.
- Ask for links in linkler.txt: title, author, licence, page. Without them the film cannot be credited.
- You may be able to fetch from Wikimedia Commons yourself; it limits requests strictly. One request at a time, long pauses, and stop when it refuses.

What to draw yourself: every map, every route, borders of the time, growth and decline, prices, comparisons of size, cross-sections of buildings or ground, diagrams of how something worked.
