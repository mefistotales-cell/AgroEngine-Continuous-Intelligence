#!/usr/bin/env bash
# Yerel yapay zekâ modelini kurar (app/yerel_model.py): llama-server ve Qwen4 35B. Kullanım: yerel_model_kur.sh [klasör]
# Sürümler ve sağlama (sha256) değerleri sabittir; tutmayan dosya kullanılmaz. Eksiksiz kurulum `hazir` damgasıyla belli olur; damga yoksa
# servis açılmaz ve döngü modelsiz sürer. Yarım kalan indirme kaldığı yerden sürer. Model Apache-2.0, llama.cpp MIT lisanslıdır; anahtar ve ücret yoktur.
set -euo pipefail
KLASOR=${1:-/opt/agroengine/yerel-model}
LLAMA_SURUM=b13638
LLAMA_SHA=62c807f09f4450e346cbd288115e13950ff49f4ff8ad6bf86650ed4eb7aa09e4
MODEL_URL=https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/resolve/3260a77d6f04ad2a5b227b1915b6a1d148140fad/UD-IQ3_XXS/Qwen4-35B-A3B-UD-IQ3_XXS
MODEL_SHA=baf836c679dd4613b4a91948a70e9aa7ca7ce4f5195083f9e46b60b6c0cd9f30
MODEL2_SHA=419b93856e79a6f2338160d98d3b6b75042c57786af92c3010405b7b808dc4b4  # kelime tablosu: diskten okunur, belleği tutmaz
DAMGA="$LLAMA_SURUM $MODEL_SHA"

mkdir -p "$KLASOR"
if [ "$(cat "$KLASOR/hazir" 2>/dev/null || true)" = "$DAMGA" ]; then echo "yerel model kurulu"; exit 0; fi
if [ "$(df --output=avail -BG "$KLASOR" | tail -1 | tr -dc 0-9)" -lt 40 ]; then echo "yerel model kurulmadı: 40 GB boş yer yok"; exit 1; fi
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
indir "$MODEL_URL-00001-of-00002.gguf" "$KLASOR/model-00001-of-00002.gguf" "$MODEL_SHA"
indir "$MODEL_URL-00002-of-00002.gguf" "$KLASOR/model-00002-of-00002.gguf" "$MODEL2_SHA"
chmod -R a+rX "$KLASOR"
echo "$DAMGA" > "$KLASOR/hazir"
echo "yerel model kuruldu: $DAMGA"
