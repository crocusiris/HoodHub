#!/usr/bin/env bash
# Linux / WSL 本机演示。使用独立的依赖、模型、Redis 和 ChromaDB。
set -euo pipefail
umask 077
root=$(cd "$(dirname "$0")/.." && pwd)
cache="${XDG_CACHE_HOME:-$HOME/.cache}/hoodhub"
mkdir -p "$cache"
cd "$cache"

if [[ ${1:-} == stop ]]; then
    pid=$(cat demo.pid 2>/dev/null || true)
    if [[ $pid =~ ^[0-9]+$ ]] && [[ $(readlink "/proc/$pid/cwd") == "$cache" ]] &&
        grep -q 'campus_demo.sh' "/proc/$pid/cmdline"; then
        kill -TERM "$pid"
        echo "正在关闭本地校园演示。"
    else
        echo "没有运行中的校园演示。"
    fi
    exit 0
fi
exec 9>demo.lock
flock -n 9 || { echo "校园演示已运行或正在启动。"; exit 1; }
[[ $(uname -sm) == 'Linux x86_64' ]] || { echo '需要 x86_64 Linux 或 WSL。'; exit 1; }
for cmd in uv redis-server redis-cli node npm curl tar sha256sum; do
    command -v "$cmd" >/dev/null || { echo "缺少依赖 $cmd"; exit 1; }
done
[[ -f "$root/Frontend/package-lock.json" ]] || { echo "找不到 Frontend 项目。"; exit 1; }
[[ -x venv/bin/python ]] || uv venv --python 3.12 venv
venv/bin/python - <<'PY'
import socket
for port in (16379, 18001, 18002, 8000, 5173):
    with socket.socket() as sock:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            sock.bind(("127.0.0.1", port))
        except OSError as exc:
            raise SystemExit(f"端口 {port} 不可用，已取消启动。{exc}")
PY

download() {
    local url=$1 file=$2 sha=$3
    if ! echo "$sha  $file" | sha256sum --check --status 2>/dev/null; then
        curl --fail --location --retry 3 --continue-at - "$url" -o "$file.part"
        if ! echo "$sha  $file.part" | sha256sum --check; then
            mv "$file.part" "$file.invalid"
            echo "校验未通过，下次启动会重新下载 $file。"
            exit 1
        fi
        mv "$file.part" "$file"
    fi
}

model=Qwen3.5-2B-Q4_K_M.gguf
download "https://huggingface.co/unsloth/Qwen3.5-2B-GGUF/resolve/f6d5376be1edb4d416d56da11e5397a961aca8ae/$model" \
    "$model" aaf42c8b7c3cab2bf3d69c355048d4a0ee9973d48f16c731c0520ee914699223
if [[ ! -x llama-b13171/llama-server ]]; then
    download https://github.com/ggml-org/llama.cpp/releases/download/b13171/llama-b13171-bin-ubuntu-x64.tar.gz \
        llama-b13171.tar.gz 9dfd06783e12d2d03db426fa77497f380acea847b8b3ce1c24b9d6b11b401e9b
    tar -xzf llama-b13171.tar.gz
fi
uv pip install --python venv/bin/python -r "$root/requirements-dev.txt"
export PATH="$cache/venv/bin:$PATH"
mkdir -p web
if [[ ! -x web/node_modules/.bin/vite ]] || ! cmp -s "$root/Frontend/package-lock.json" web/package-lock.json; then
    cp "$root"/Frontend/package{,-lock}.json web/
    (cd web && npm ci --no-audit --no-fund)
fi

run=$(mktemp -d "$cache/session.XXXXXXXX")
echo "本次演示的日志目录为 $run"
echo "$$" >demo.pid
pids=()
cleanup() {
    for pid in "${pids[@]}"; do kill -TERM "$pid" 2>/dev/null || true; done
    wait || true
    unlink demo.pid
}
trap cleanup EXIT
trap 'exit 0' INT TERM
start() {
    local name=$1
    shift
    "$@" >"$run/$name.log" 2>&1 &
    pids+=("$!")
}
wait_http() {
    for _ in {1..90}; do
        for pid in "${pids[@]}"; do
            kill -0 "$pid" 2>/dev/null || { echo "服务启动失败，请检查 $run 下的日志。"; exit 1; }
        done
        if curl -fs --max-time 2 "http://127.0.0.1:$1" >/dev/null; then return; fi
        sleep 1
    done
    echo "服务 $1 未就绪，请检查 $run 下的日志。"
    exit 1
}

export NO_PROXY=127.0.0.1,localhost,::1
export no_proxy="$NO_PROXY" ANONYMIZED_TELEMETRY=false
export REDIS_URL=redis://127.0.0.1:16379/0 CHROMA_HOST=127.0.0.1 CHROMA_PORT=18001
export CHROMA_PERSIST_DIRECTORY="$run/chroma-local" EVAL_BASELINE_PATH="$run/baseline.json"
export ECHOMIND_ENV=development ECHOMIND_SEED_DEMO_DOCS=false ECHOMIND_SKILLS_DIR="$root/examples/campus/skills"
export MCP_EXTERNAL_ENABLED=false PROMETHEUS_PORT=0 ALERT_WEBHOOK_URL='' INTENT_EMBEDDING_PROVIDER=local
export SILICONFLOW_API_KEY='' ECHOMIND_API_TOKENS=''
export ANTHROPIC_MODEL=qwen3.5-2b ANTHROPIC_BASE_URL=http://127.0.0.1:18002
export ECHOMIND_INTENT_TIMEOUT_S=12 ECHOMIND_LLM_TIMEOUT_S=35 ECHOMIND_COMPOSER_TIMEOUT_S=14
export PROFILE_UPDATE_MIN_INTERVAL_S=600
local_key=$(python -c 'import secrets; print(secrets.token_hex(24))')
start redis redis-server --bind 127.0.0.1 --port 16379 --save '' --appendonly no --dir "$run"
start chroma chroma run --host 127.0.0.1 --port 18001 --path "$run/chroma"
LLAMA_API_KEY="$local_key" start model ./llama-b13171/llama-server -m "$model" --alias "$ANTHROPIC_MODEL" \
    --host 127.0.0.1 --port 18002 -t 6 -tb 8 -b 256 -ub 256 -c 16384 -np 2 --cache-ram 256 --reasoning off --no-webui --seed 42
wait_http 18001/api/v2/heartbeat
wait_http 18002/health
redis-cli -p 16379 ping | grep -q PONG
ANTHROPIC_API_KEY="$local_key" start api python -m uvicorn api.main:app --app-dir "$root" --host 127.0.0.1 --port 8000
wait_http 8000/health
curl -fsS --max-time 300 -F "file=@$root/examples/campus/knowledge.json" http://127.0.0.1:8000/knowledge/upload
echo
mkdir "$run/web"
cp -r "$root"/Frontend/{src,public,index.html,vite.config.js,package.json} "$run/web/"
# Swagger 的接口描述和在线调试使用 API 自身的根路径。
echo 'window.__ECHOMIND_CONFIG__.pythonDocsUrl = "http://127.0.0.1:8000/docs"' >> "$run/web/public/runtime-config.js"
ln -s "$cache/web/node_modules" "$run/web/node_modules"
unset VITE_PYTHON_API_URL VITE_JAVA_API_URL VITE_DEFAULT_BACKEND
start frontend web/node_modules/.bin/vite "$run/web" --host 127.0.0.1 --port 5173 --strictPort
wait_http 5173/api/python/health
echo "HoodHub 已就绪 http://127.0.0.1:5173/  按 Ctrl+C 结束"
wait -n
