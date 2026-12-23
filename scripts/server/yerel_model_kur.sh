#!/usr/bin/env bash
# Yerel denetçi modelini kurar (app/yerel_model.py): llama-server ve Gemma 4 26B. Kullanım: yerel_model_kur.sh [klasör]
# Sürümler ve sağlama (sha256) değerleri sabittir; tutmayan dosya kullanılmaz. Eksiksiz kurulum `hazir` damgasıyla belli olur; damga yoksa
# denetim adımı modelsiz geçer. Yarım kalan indirme kaldığı yerden sürer. Model Apache-2.0, llama.cpp MIT lisanslıdır; anahtar ve ücret yoktur.
set -euo pipefail
KLASOR=${1:-/opt/agroengine/yerel-model}
LLAMA_SURUM=b13638
LLAMA_SHA=62c807f09f4450e346cbd288115e13950ff49f4ff8ad6bf86650ed4eb7aa09e4
MODEL_URL=https://huggingface.co/unsloth/gemma-4-26B-A4B-it-GGUF/resolve/c099eb48e663fd284577b04978a94ffccb261841/gemma-4-26B-A4B-it-UD-Q3_K_M.gguf
MODEL_SHA=811882f6df81c8ea204a5d382f196d6bd601245091786912d4c70df41cdfa052
DAMGA="$LLAMA_SURUM $MODEL_SHA"

mkdir -p "$KLASOR"
if [ "$(cat "$KLASOR/hazir" 2>/dev/null || true)" = "$DAMGA" ]; then echo "yerel model kurulu"; exit 0; fi
if [ "$(df --output=avail -BG "$KLASOR" | tail -1 | tr -dc 0-9)" -lt 16 ]; then echo "yerel model kurulmadı: 16 GB boş yer yok"; exit 1; fi
rm -f "$KLASOR/hazir"

indir() {  # indir <adres> <dosya> <sha256>
  if [ -f "$2" ] && echo "$3  $2" | sha256sum -c --status; then return 0; fi
  curl -sSfL --retry 8 --retry-all-errors --retry-delay 5 -C - -o "$2.yarim" "$1"
  if ! echo "$3  $2.yarim" | sha256sum -c --status; then
    echo "sağlama tutmadı: $(basename "$2") $(sha256sum "$2.yarim" | cut -d' ' -f1)"
    rm -f "$2.yarim"
    return 1
  fi
  mv -f "$2.yarim" "$2"
}

indir "https://github.com/ggml-org/llama.cpp/releases/download/$LLAMA_SURUM/llama-$LLAMA_SURUM-bin-ubuntu-x64.tar.gz" "$KLASOR/llama.tar.gz" "$LLAMA_SHA"
rm -rf "$KLASOR/llama"
mkdir "$KLASOR/llama"
tar -xzf "$KLASOR/llama.tar.gz" -C "$KLASOR/llama" --strip-components=1 --no-same-owner
if ! LD_LIBRARY_PATH="$KLASOR/llama" "$KLASOR/llama/llama-server" --version >/dev/null 2>&1; then
  echo "llama-server bu makinede çalışmadı"; LD_LIBRARY_PATH="$KLASOR/llama" ldd "$KLASOR/llama/llama-server" | grep "not found" || true
  exit 1
fi
indir "$MODEL_URL" "$KLASOR/model.gguf" "$MODEL_SHA"
chmod -R a+rX "$KLASOR"
echo "$DAMGA" > "$KLASOR/hazir"
echo "yerel model kuruldu: $DAMGA"
