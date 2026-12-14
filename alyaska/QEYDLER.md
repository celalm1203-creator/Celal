# Layihə qeydləri — Alaska

- Mövzu: Rusiya Alyaskanı niyə satdı (12 hissə, Teil1.mp3 … Teil12.mp3), hədəf ≥ 22:24 dəq.
- Mətn: `script_tts/teil01.txt` … `teil12.txt` (səsləndirilən son variant), Azərbaycan dilində ssenari `ssenari_az.md`.
- Səs: ElevenLabs, Ralf Benz, Multilingual v2.
- İstifadəçinin xahişi: **səsə toxunma.** Sürət, pitch, kəsmə, EQ, kompressor yoxdur. Yalnız ümumi səs səviyyəsi
  (-14 LUFS) və səsin altında zəif musiqi/effektlər. Yalnız səsləndirmə xətası olarsa (səhv söz, uzun sükut) istifadəçiyə deyilir,
  özbaşına düzəldilmir.
- İş qaydası (Harzhorn/Mauer kimi): MP3 gəlir → transkripsiya mətnlə yoxlanır → söz-söz kadr planı → şəkil siyahısı
  (Leonardo promptları) + xəritələr + arxiv → render → yoxlama.
- Tələffüz riski: Seward, Sumner, Klondike, Nome, Tschirikow, Nowo-Archangelsk, Petropawlowsk, Tlingit, Concepción.

## Teil 1 (152 s, 14.12.2026)
- Səs yoxlanıb: transkripsiya mətnlə tam üst-üstə düşür, 0,9 s-dən uzun sükut yoxdur, kəsilmə (clipping) yoxdur,
  -14,9 LUFS. Səsə heç bir dəyişiklik edilməyib.
- Kadr planı: `plan/teil1_shots.json` (44 kadr: 40 Leonardo + 4 xəritə). Şəkil siyahısı: `BILDER_TEIL1.md`.
- 143,9 s-də 3,2 s fasilə əlavə olunub (cümlələr arasında, səsin özünə toxunmur): başlıq kadrı
  „ALASKA 1867 – DER SCHLECHTESTE DEAL DER GESCHICHTE?“.
- Xəritələr: `tools/map_alaska.py` (perqament + relyef, Lambert bərabər sahəli proyeksiya → ölçü müqayisəsi doğrudur).
  M1_01 dünya→Sitka (üç qat eyni proyeksiyada), M1_02 Rus Amerikası → ABŞ, M1_03 Alyaskada 5 Almaniya
  (yerləşdirmə üst-üstə düşməni azaltmaq üçün hesablanıb; NE 50m sahələri ilə nisbət 4,2, rəsmi ümumi sahə ilə 4,8),
  M1_04 Berinq boğazı, Dejnev burnu – Uels burnu „rund 82 km“.
- Məlumat: Natural Earth geojson (yüklə: `curl -sSfL -o geo/<ad>.geojson https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/<ad>.geojson`,
  adlar: ne_50m_admin_0_countries, ne_50m_admin_1_states_provinces, ne_10m_admin_0_countries); relyef plitələri avtomatik
  yüklənir (`geo/tiles/`). Lazım olan paketlər: `pip install faster-whisper shapely scipy pyproj`,
  `apt-get install fonts-linuxlibertine fonts-ebgaramond`.
- Musiqi: `python3 tools/music.py sound/bed_teil1.wav 160 --key D --seed 11` (vol 0.07).

## Əmrlər
```
HF_HUB_DISABLE_XET=1 python3 tools/whisper_words.py assets/Teil1.mp3 plan/teil1_whisper.json
python3 tools/map_alaska.py M1_01 M1_02 M1_03 M1_04
python3 tools/build_teil.py plan/teil1_shots.json out/teil1.mp4
```
