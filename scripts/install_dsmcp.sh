#!/usr/bin/env bash
# DolphinScheduler MCP 一键安装脚本（目标机 dw1，用户 datagroup）
# 用法：
#   DOLPHINSCHEDULER_API_KEY=<你的DS令牌> bash install_dsmcp_dw1.sh
# 可选：
#   DS_URL=http://127.0.0.1:12345/dolphinscheduler   # 默认 http://127.0.0.1:12345/dolphinscheduler
#   SKIP_CONFIG=1                                     # 只安装，不改 mcp.json
set -euo pipefail

DS_URL="${DS_URL:-http://127.0.0.1:12345/dolphinscheduler}"
PIP_MIRROR="${PIP_MIRROR:-https://mirrors.tencentyun.com/pypi/simple/}"
REPO_TGZ="${REPO_TGZ:-https://ghfast.top/https://github.com/Chris-Lea/dolphinscheduler-mcp/archive/refs/heads/main.tar.gz}"
WORK="${HOME}/opt/ds-mcp"
VENV="${HOME}/.venvs/dsmcp"
MCP_JSON="${HOME}/.trae-cn-server/data/Machine/mcp.json"

echo "[1/5] 选择 Python (>=3.10)"
PY=""
for c in python3.12 python3.11 python3.10 python3 /opt/module/anaconda3/bin/python3; do
  if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; sys.exit(0 if sys.version_info>=(3,10) else 1)' 2>/dev/null; then
    PY="$c"; break
  fi
done
[ -n "$PY" ] || { echo "错误：未找到 Python >= 3.10"; exit 1; }
"$PY" -c 'import sys; print("     使用", sys.executable, sys.version.split()[0])'

echo "[2/5] 准备源码"
mkdir -p "$WORK" "$(dirname "$VENV")"
cd "$WORK"
LOCAL_SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/dolphinscheduler-mcp"
if [ -f "$LOCAL_SRC/pyproject.toml" ]; then
  echo "     使用离线源码 $LOCAL_SRC"
  SRC_DIR="$LOCAL_SRC"
else
  rm -rf dolphinscheduler-mcp-main ds-mcp.tar.gz
  curl -fL --retry 3 --connect-timeout 10 -o ds-mcp.tar.gz "$REPO_TGZ"
  tar xzf ds-mcp.tar.gz
  SRC_DIR="$WORK/dolphinscheduler-mcp-main"
fi
[ -f "$SRC_DIR/pyproject.toml" ] || { echo "错误：源码不存在"; exit 1; }

echo "[3/5] 创建 venv 并安装"
"$PY" -m venv "$VENV"
"$VENV/bin/pip" install -q -i "$PIP_MIRROR" --upgrade pip
"$VENV/bin/pip" install -q -i "$PIP_MIRROR" "$SRC_DIR"
"$VENV/bin/python" -c "import dolphinscheduler_mcp; print('     import ok')"

echo "[4/5] 校验 DS 连通性"
if [ -n "${DOLPHINSCHEDULER_API_KEY:-}" ]; then
  code=$(curl -s -o /dev/null -w '%{http_code}' -m 8 -H "Token: ${DOLPHINSCHEDULER_API_KEY}" "${DS_URL}/projects?pageNo=1&pageSize=1" || true)
  echo "     ${DS_URL} -> HTTP ${code}"
  [ "$code" = "200" ] || echo "     警告：接口未返回 200，请检查 URL 与令牌"
else
  echo "     跳过：未提供 DOLPHINSCHEDULER_API_KEY"
fi

echo "[5/5] 写入 MCP 配置"
if [ "${SKIP_CONFIG:-0}" = "1" ]; then
  echo "     SKIP_CONFIG=1，跳过"
elif [ -z "${DOLPHINSCHEDULER_API_KEY:-}" ]; then
  echo "     未提供令牌，请手工在 $MCP_JSON 加入："
  cat <<EOF
"dolphinscheduler": {
  "command": "$VENV/bin/python",
  "args": ["-m", "dolphinscheduler_mcp"],
  "env": {
    "DOLPHINSCHEDULER_API_URL": "$DS_URL",
    "DOLPHINSCHEDULER_API_KEY": "<你的令牌>"
  }
}
EOF
else
  mkdir -p "$(dirname "$MCP_JSON")"
  [ -f "$MCP_JSON" ] && cp -a "$MCP_JSON" "${MCP_JSON}.bak.$(date +%Y%m%d%H%M%S)"
  VENV_PY="$VENV/bin/python" DS_URL_V="$DS_URL" KEY_V="$DOLPHINSCHEDULER_API_KEY" MCP_JSON_V="$MCP_JSON" \
  "$VENV/bin/python" - <<'PY'
import json, os, pathlib
p = pathlib.Path(os.environ["MCP_JSON_V"])
data = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
servers = data.setdefault("mcpServers", {})
servers["dolphinscheduler"] = {
    "command": os.environ["VENV_PY"],
    "args": ["-m", "dolphinscheduler_mcp"],
    "env": {
        "DOLPHINSCHEDULER_API_URL": os.environ["DS_URL_V"],
        "DOLPHINSCHEDULER_API_KEY": os.environ["KEY_V"],
    },
}
p.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
os.chmod(p, 0o600)
print("     已写入", p)
PY
fi

echo
echo "完成。请重启 Trae 使 MCP 生效。验证："
echo "  curl -s -H 'Token: <令牌>' '${DS_URL}/projects?pageNo=1&pageSize=1' | head -c 200"
