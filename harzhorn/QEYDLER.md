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
- **Limes tələffüzü (12.12.2026):** ElevenLabs „Limes“ sözünü ingiliscə „Laims“ kimi oxuyur (Teil 2 və Teil 3, formantlarla
  yoxlanıb: sait /aɪ/, „weit/Zeit“ ilə eyni). `script_tts/` faylında artıq „Liemes“ yazılıb (Teil 2, 3, 4).
  Teil 2: bir cümlə, Teil 3: son abzas yenidən səsləndirilməlidir; yeni klip gələndə həmin yerə yapışdırılır.
- Teil 3 (83 s): 26 kadr: 17 Leonardo (BILDER_TEIL3.md), 7 arxiv (A3_05 = A2_01, plan faylında `src`), 2 xəritə.
  M3_01: Harzhorn yaxın xəritəsi (z13/z15 relyef, `geo/dem_z13_harz.npz`, `geo/dem_z15_harz.npz`), tapıntı sahələri
  CC0 xəritədən. M3_02: Kalkriese → Harzhorn, Limesdən rund 170 km. Xəritə vaxtları `M3_01_T` / `M3_02_T`.
  Sürətli tapıntı montajında `xf: 0.3` (qısa keçid).
  Leonardo şəkilləri L3_01–L3_16 gəlib. L3_03: qadının çənəsi görünür, `zin:1.30:0.5:1.0` ilə kadr aşağıdan
  kəsilir (yalnız əllər). L3_01: etiketdə „2024-06“ tarixi bulanıqdır. L3_17 sonradan gəlib.
  L3_08 (top kimi görünür) və L3_10 (böyük zəncir) üçün yeni prompt təklif olunub.
- Teil 4 (77 s): 21 kadr: 17 Leonardo (BILDER_TEIL4.md), 2 arxiv (Maximinus büstü, Historia Augusta 1787), 2 xəritə.
  Whisper bu hissədə skript promptu ilə ilk 28 s-ni uydurdu: `teil4_whisper.json` promptsuz çıxarılıb (doğru).
  „Limes“ yenə „Laims“ oxunub (11,6 s, formantlar /aɪ/): bir cümlə yenidən səsləndirilməlidir.
  Leonardo L4_01–L4_16 gəlib. L4_01 (St. Peter günbəzi) və L4_16 (masa lampası) `zin` ilə kəsilib, L4_14 (müasir Roma)
  də aşağıdan kəsilib, yeni prompt verilib. L4_17 sonradan gəlib.
  M4_01: Limes üzərindən basqın oxları + yanan kəndlər; M4_02: İtaliyadan Mogontiacum-a (Mainz) ox. Vaxtlar `M4_01_T` / `M4_02_T`.
- Teil 5 (80 s): 20 kadr: 16 Leonardo (BILDER_TEIL5.md), 1 arxiv (Herodian, Oksford 1699, titul), 3 xəritə.
  TTS düzgündür; Whisper „Sperrwerfer“ yazır, amma formantlar /eː/ göstərir („Speerwerfer“ doğrudur).
  M5_01: Maynsdan şimala „vermutete Route“; M5_02: Harzhorn Limesdən rund 170 km; M5_03: geri yürüş, sonra
  z15 relyefdə Vogelberg ilə Kahlberg arasından keçən ox, „Engpass“. Vaxtlar `M5_01_T` / `M5_02_T` / `M5_03_T`.
  Musiqi `sound/bed_teil5.wav` (88 s, seed 7).
- Teil 6 (72 s): 17 kadr: 13 Leonardo (BILDER_TEIL6.md), 1 arxiv (Koch, Teil 2-dəki, `src`), 3 xəritə. TTS düzgündür.
  M6_01: z15 relyef: romalılar şimaldan, keçid, germanlar Harzhorn silsiləsində (tapıntı sahəsi 1), sədd keçiddə.
  M6_02: katapult və oxçu atəşi silsiləyə, yamaca üç hücum oxu. M6_03: sədd yarılır, ox cənuba. Vaxtlar `M6_0x_T`.
  Mövqelər sadələşdirilib (dəqiq yerlər tapıntılardan bəlli deyil). Musiqi `sound/bed_teil6.wav` (seed 8).
- Hamısını birləşdirmək: `python3 tools/join_all.py out/harzhorn_gesamt.mp4 out/teil1.mp4 out/teil2.mp4 …` (-14 LUFS).
- Leonardo şəkillərindəki yazılar: plan faylında `blur` (düzbucaqlı, `poly`, `ring`, `keep`), bax build_teil.py.

## Əmrlər
```
HF_HUB_DISABLE_XET=1 python3 tools/whisper_words.py assets/Teil1.mp3 plan/teil1_whisper.json script_tts/teil1.txt
python3 tools/phrase_times.py script_tts/teil1.txt plan/teil1_whisper.json plan/teil1_phrases.json
python3 tools/map_roman.py M1_01 M1_02 M1_03
python3 tools/build_teil.py plan/teil1_shots.json out/teil1.mp4
python3 tools/map_roman.py M2_01 M2_02 M2_03 M2_04 M2_05
HF_HUB_DISABLE_XET=1 python3 tools/whisper_words.py assets/Teil4.mp3 plan/teil4_whisper.json   # promptsuz
python3 tools/map_roman.py M4_01 M4_02
python3 tools/build_teil.py plan/teil4_shots.json out/teil4.mp4
python3 tools/build_teil.py plan/teil2_shots.json out/teil2.mp4
python3 tools/fetch_dem.py <cache> geo/dem_z13_harz.npz 13 9.90 10.25 51.70 51.90
python3 tools/fetch_dem.py <cache> geo/dem_z15_harz.npz 15 10.00 10.17 51.785 51.865
python3 tools/map_roman.py M3_01 M3_02
python3 tools/build_teil.py plan/teil3_shots.json out/teil3.mp4
python3 tools/map_roman.py M5_01 M5_02 M5_03
python3 tools/build_teil.py plan/teil5_shots.json out/teil5.mp4
python3 tools/map_roman.py M6_01 M6_02 M6_03
python3 tools/build_teil.py plan/teil6_shots.json out/teil6.mp4
```
