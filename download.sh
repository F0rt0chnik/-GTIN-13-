#!/bin/bash
set -eu
mkdir -p models
for v in 4 5; do
curl -fL --retry 2 "https://www.modelscope.cn/models/RapidAI/RapidOCR/resolve/v3.10.0/onnx/PP-OCRv$v/rec/en_PP-OCRv${v}_rec_mobile.onnx" -o models/$v.onnx
done
shasum -a 256 -c models.sha256
