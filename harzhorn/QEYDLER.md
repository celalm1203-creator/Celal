# Layihə qeydləri

- Mövzu: Harzhorn, unudulmuş Roma döyüşü (8 hissə, Teil1.mp3 … Teil8.mp3)
- Şəkillər: Leonardo, yağlı boya, 16:9 (Mauer videosunun üslubu, isti torpaq rəngləri). Prompt siyahısı: `BILDER_TEILn.md`
- Arxiv: yalnız pulsuz lisenziya (Wikimedia Commons CC BY / CC BY-SA), kadrda müəllif və lisenziya yazılır; bax `QUELLEN.md`.
  Commons faylları bu mühitdən yavaş yüklənir (sürət limiti), lazım olsa linki verirəm, siz yükləyirsiniz.
- Xəritələr: `tools/map_roman.py` (perqament + real relyef, Roma sərhədi / Limes). Relyef faylları `geo/dem_*.npz`
  repoda saxlanmır, `tools/fetch_dem.py` ilə yenidən yüklənir (əmrlər faylın başında).
- Montaj: Mauer layihəsinin alətləri (`tools/build_teil.py`, `tools/montage.py`), musiqi `tools/music.py`.
- İş qaydası: mətn hissə-hissə → istifadəçi səsləndirir → hər MP3-dən sonra söz-söz şəkil siyahısı → şəkillər gəlir → render.
- Fakt qeydi (Teil 1): ilk tapıntı (hipposandal) əslində **2000-ci ildə** olub; tapıntılar alimlərə **2008 yayında** çatıb.
  Səsləndirilmiş mətn „Sommer zweitausendacht“ deyir. Ekranda ayrıca tarix yazısı qoymuram.

## Əmrlər
```
HF_HUB_DISABLE_XET=1 python3 tools/whisper_words.py assets/Teil1.mp3 plan/teil1_whisper.json script_tts/teil1.txt
python3 tools/phrase_times.py script_tts/teil1.txt plan/teil1_whisper.json plan/teil1_phrases.json
python3 tools/map_roman.py M1_01 M1_02 M1_03
python3 tools/build_teil.py plan/teil1_shots.json out/teil1.mp4
```
