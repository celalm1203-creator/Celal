#!/bin/bash
# One-time tools for Zeitrelikt films: python packages, models, map data. Safe to run again.
set -e
H=${ZR_HOME:-$HOME/.zeitrelikt}; mkdir -p $H/{models/whisper,geo,tiles}; cd $H
[ -d venv ] || python3 -m venv venv
venv/bin/python -c "import cv2,scipy,PIL,onnxruntime,faster_whisper" 2>/dev/null || venv/bin/pip -q install numpy scipy pillow opencv-python-headless onnxruntime faster-whisper
get(){ [ -s "$1" ] && [ $(stat -c%s "$1") -ge $3 ] && return 0; for i in 1 2 3; do curl -sL -m 600 -o "$1" "$2"; [ $(stat -c%s "$1" 2>/dev/null || echo 0) -ge $3 ] && return 0; echo "retry $1"; sleep $((i*20)); done; echo "FAILED $1 ($2)"; rm -f "$1"; }
HF=https://huggingface.co; N=https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson
get models/depth.onnx $HF/onnx-community/depth-anything-v2-base/resolve/main/onnx/model.onnx 300000000 &
get models/sr.onnx $HF/Tomoali/realesr-general-x4v3-onnx/resolve/main/generalv3_nchw_256x256_fp32.onnx 4000000 &
W=$HF/deepdml/faster-whisper-large-v3-turbo-ct2/resolve/main
for f in config.json:500 tokenizer.json:1000000 vocabulary.json:500000 model.bin:1500000000; do get models/whisper/${f%:*} $W/${f%:*} ${f#*:} & done
get geo/land.json $N/ne_10m_land.geojson 5000000 & get geo/lakes.json $N/ne_10m_lakes.geojson 1000000 & get geo/r.json $N/ne_10m_rivers_lake_centerlines.geojson 3000000 & get geo/re.json $N/ne_10m_rivers_europe.geojson 1000000 &
wait
echo '{"feature_size":128,"sampling_rate":16000,"hop_length":160,"chunk_length":30,"n_fft":400}' > models/whisper/preprocessor_config.json   # the turbo model needs 128 mel bands
ls models models/whisper geo; echo "python: $H/venv/bin/python"
