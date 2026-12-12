# Layihə qeydləri

- Mövzu: Harzhorn, unudulmuş Roma döyüşü (8 hissə, Teil1.mp3 … Teil8.mp3)
- Şəkillər: Leonardo, yağlı boya, 16:9 (Mauer videosunun üslubu, isti torpaq rəngləri). Prompt siyahısı: `BILDER_TEILn.md`
- Arxiv: yalnız pulsuz lisenziya (Wikimedia Commons CC BY / CC BY-SA), kadrda müəllif və lisenziya yazılır; bax `QUELLEN.md`.
  Commons faylları bu mühitdən yavaş yüklənir (sürət limiti), lazım olsa linki verirəm, siz yükləyirsiniz.
- Xəritələr: `tools/map_roman.py` (perqament + real relyef, Roma sərhədi / Limes). Relyef faylları `geo/dem_*.npz`
  repoda saxlanmır, `tools/fetch_dem.py` ilə yenidən yüklənir (əmrlər faylın başında).
- Montaj: Mauer layihəsinin alətləri (`tools/build_teil.py`, `tools/montage.py`), musiqi `tools/music.py`.
- İş qaydası: mətn hissə-hissə → istifadəçi səsləndirir → hər MP3-dən sonra söz-söz şəkil siyahısı → şəkillər gəlir → render.
- Mətn yoxlaması (11.12.2026): 8 hissənin hamısı mənbələrlə yoxlanıb, `script_tts/` son variantdır. Düzəlişlər:
  ilk tapıntı 2000-ci ildə (2008 yox), forumdakı foto 2008-də; Varusdan sonra Germanicusun yürüşləri (Teil 1, 2, 5);
  Limes sonradan tikilib (Teil 2); Maximinus imperator kimi Romaya heç getməyib (Teil 4); „fast achtzehnhundert Jahre“.
  Teil1.mp3 yeni mətnlə yenidən səsləndirilib (81 s), transkripsiya mətnlə tam üst-üstə düşür.
- Teil 1 hazırdır (out/teil1.mp4, 84.5 s), bütün 21 Leonardo şəkli gəlib.
- Teil 2 (92 s): səs yoxlanıb, xəta yoxdur. 23 kadr: 15 Leonardo (BILDER_TEIL2.md), 5 xəritə, 3 arxiv
  (Koch 1909, Augustus Prima Porta, Historia Augusta Vat. Pal. lat. 899). Xəritələrdə 9-cu il üçün ayrıca
  Roma rəngi var (`RINGS["9"]`), M2_04/M2_05: Limesdən 300–400 / 30–40 mil zonası (`zone()`).
- Leonardo şəkillərindəki yazılar: plan faylında `blur` (düzbucaqlı, `poly`, `ring`, `keep`), bax build_teil.py.

## Əmrlər
```
HF_HUB_DISABLE_XET=1 python3 tools/whisper_words.py assets/Teil1.mp3 plan/teil1_whisper.json script_tts/teil1.txt
python3 tools/phrase_times.py script_tts/teil1.txt plan/teil1_whisper.json plan/teil1_phrases.json
python3 tools/map_roman.py M1_01 M1_02 M1_03
python3 tools/build_teil.py plan/teil1_shots.json out/teil1.mp4
python3 tools/map_roman.py M2_01 M2_02 M2_03 M2_04 M2_05
python3 tools/build_teil.py plan/teil2_shots.json out/teil2.mp4
```
