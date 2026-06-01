#!/usr/bin/env bash
# ============================================
# Thesis Forge - 生图API调用脚本
# 当前适配: 阿里云 DashScope 万象图像生成
# ============================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
CONFIG_FILE="$PROJECT_DIR/config/api.yaml"
OUTPUT_DIR="$PROJECT_DIR/thesis/images"

# 简易YAML解析
parse_yaml_value() {
  local key="$1"
  grep -E "^\s*${key}:" "$CONFIG_FILE" | head -1 | sed "s/.*${key}:\s*//" | sed 's/\s*#.*//' | tr -d '"' | tr -d "'"
}

echo "=== Thesis Forge - 生图工具 (DashScope) ==="

if [ ! -f "$CONFIG_FILE" ]; then
  echo "错误: 配置文件不存在: $CONFIG_FILE"
  exit 1
fi

# 检查是否启用
ENABLED=$(parse_yaml_value "enabled")
if [ "$ENABLED" != "true" ]; then
  echo "生图功能未启用。请在 config/api.yaml 中设置 image_gen.enabled: true"
  exit 0
fi

# 读取配置
API_KEY="${DASHSCOPE_API_KEY:-$(parse_yaml_value "api_key")}"
API_BASE="${DASHSCOPE_API_BASE:-$(parse_yaml_value "api_base")}"
MODEL=$(parse_yaml_value "model")
SIZE=$(parse_yaml_value "size" || echo "2K")
N=$(parse_yaml_value "n" || echo "1")

# 检查API Key
if [ "$API_KEY" = "sk-your-key-here" ] || [ -z "$API_KEY" ]; then
  echo "错误: 请先配置 API Key"
  echo "  方式1: export DASHSCOPE_API_KEY=sk-xxx"
  echo "  方式2: 修改 config/api.yaml 中的 api_key"
  exit 1
fi

# 创建输出目录
mkdir -p "$OUTPUT_DIR"

# DashScope 图像生成 REST API 端点
ENDPOINT="${API_BASE}/services/aigc/image-generation/generation"

# 生图函数
generate_image() {
  local prompt="$1"
  local output_name="$2"
  local output_file="$OUTPUT_DIR/${output_name}.png"

  echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
  echo "生成: ${output_name}"
  echo "提示词: ${prompt:0:100}..."
  echo "模型: ${MODEL}  尺寸: ${SIZE}"
  echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

  # 调用 DashScope API
  RESPONSE=$(curl -s "${ENDPOINT}" \
    -H "Authorization: Bearer ${API_KEY}" \
    -H "Content-Type: application/json" \
    -d "$(cat <<EOF
{
  "model": "${MODEL}",
  "input": {
    "messages": [
      {
        "role": "user",
        "content": [
          {"text": "${prompt}"}
        ]
      }
    ]
  },
  "parameters": {
    "n": ${N},
    "size": "${SIZE}"
  }
}
EOF
)")

  # 输出原始响应用于调试
  echo ""
  echo "API 响应:"
  echo "$RESPONSE" | python3 -c "
import sys, json
try:
    data = json.load(sys.stdin)
    if 'output' in data and 'results' in data['output']:
        for i, result in enumerate(data['output']['results']):
            url = result.get('url', 'no url')
            print(f'  图片 {i+1}: {url}')
    elif 'code' in data:
        print(f'  API错误 [{data[\"code\"]}]: {data.get(\"message\", \"unknown\")}')
    elif 'message' in data:
        print(f'  错误: {data[\"message\"]}')
    else:
        print(f'  未知响应格式')
        print(json.dumps(data, indent=2, ensure_ascii=False)[:800])
except:
    print(sys.stdin.read()[:500])
" 2>/dev/null || echo "$RESPONSE" | head -20

  # 尝试下载图片
  IMAGE_URL=$(echo "$RESPONSE" | python3 -c "
import sys, json
try:
    data = json.load(sys.stdin)
    url = data['output']['results'][0].get('url', '')
    print(url)
except: pass
" 2>/dev/null)

  if [ -n "$IMAGE_URL" ] && [ "$IMAGE_URL" != "" ]; then
    echo ""
    echo "  下载图片: ${output_name}.png"
    curl -sL "$IMAGE_URL" -o "$output_file" && echo "  已保存: $output_file" || echo "  下载失败"
  fi
  echo ""
}

# 主逻辑
if [ $# -ge 2 ]; then
  generate_image "$1" "$2"
elif [ "$1" = "--batch" ]; then
  echo ""
  echo "批量生成论文所需全部图片..."
  echo ""

  # 从配置文件读取各场景提示词
  ARCH_PROMPT=$(parse_yaml_value "architecture")
  ER_PROMPT=$(parse_yaml_value "er_diagram")
  MODULE_PROMPT=$(parse_yaml_value "module_structure")
  LOGIN_PROMPT=$(parse_yaml_value "login_page")
  LIST_PROMPT=$(parse_yaml_value "main_list")
  FLOW_PROMPT=$(parse_yaml_value "flow_chart")
  DASH_PROMPT=$(parse_yaml_value "dashboard")

  generate_image "$ARCH_PROMPT" "architecture"
  generate_image "$ER_PROMPT" "er-diagram"
  generate_image "$MODULE_PROMPT" "module-structure"
  generate_image "$LOGIN_PROMPT" "login-page"
  generate_image "$LIST_PROMPT" "main-list"
  generate_image "$FLOW_PROMPT" "flow-chart"
  generate_image "$DASH_PROMPT" "dashboard"

  echo "=== 全部图片生成完成 ==="
  echo "输出目录: $OUTPUT_DIR"
  ls -la "$OUTPUT_DIR"
else
  echo ""
  echo "用法:"
  echo "  $0 \"<生图提示词>\" <输出文件名>      生成单张图片"
  echo "  $0 --batch                             批量生成论文所需全部图片"
  echo ""
  echo "示例:"
  echo "  $0 \"软件架构图 B/S三层 蓝色主题\" architecture"
  echo "  $0 --batch"
  echo ""
  echo "配置文件: config/api.yaml"
fi
