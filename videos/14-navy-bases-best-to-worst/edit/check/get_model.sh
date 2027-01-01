#!/bin/bash
# get_model.sh MODEL_DIR : the speech model for hear.py, from the public package registries (61 MB)
set -e
mkdir -p "$1"; cd "$1"; [ -f decoder_model_merged.onnx ] && [ -f tokenizer.bin ] && { echo "model is there"; exit 0; }
npm pack --silent @usefulsensors/moonshine-js@0.1.15 > /dev/null; tar -xzf usefulsensors-moonshine-js-0.1.15.tgz --strip-components=5 package/dist/model/base/quantized
pip download -q --no-deps moonshine_voice==0.1.6 -d whl; python3 -I -c "import zipfile,glob; z=zipfile.ZipFile(glob.glob('whl/moonshine_voice*.whl')[0]); n=[k for k in z.namelist() if k.endswith('tiny-en/tokenizer.bin')][0]; open('tokenizer.bin','wb').write(z.read(n))"
rm -rf whl usefulsensors-moonshine-js-0.1.15.tgz; ls -l
