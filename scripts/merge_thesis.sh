#!/usr/bin/env bash
# ============================================
# Thesis Forge - 论文合并与转换脚本
# 将各章 Markdown 合并为完整论文并转为 Word
# ============================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
THESIS_DIR="$PROJECT_DIR/thesis"
OUTPUT_MD="$THESIS_DIR/论文完整版.md"
OUTPUT_DOCX="$THESIS_DIR/毕业论文.docx"

echo "=== Thesis Forge - 论文合并工具 ==="

# 检查论文目录
if [ ! -d "$THESIS_DIR" ]; then
  echo "错误: 论文目录不存在: $THESIS_DIR"
  echo "请先完成阶段二论文生成后再运行此脚本。"
  exit 1
fi

# 合并所有章节
echo "[1/3] 合并章节..."
> "$OUTPUT_MD"  # 清空或创建文件

for chapter in "$THESIS_DIR"/0*.md; do
  if [ -f "$chapter" ]; then
    echo "  + $(basename "$chapter")"
    cat "$chapter" >> "$OUTPUT_MD"
    echo "" >> "$OUTPUT_MD"
    echo "\\newpage" >> "$OUTPUT_MD"
    echo "" >> "$OUTPUT_MD"
  fi
done

echo "  合并完成: $OUTPUT_MD"

# 统计字数
echo "[2/3] 统计字数..."
WORD_COUNT=$(wc -m < "$OUTPUT_MD" 2>/dev/null || echo "0")
echo "  总字符数: $WORD_COUNT"

# 转换为 Word
echo "[3/3] 转换为 Word..."
if command -v pandoc &> /dev/null; then
  REF_DOC="$PROJECT_DIR/config/reference.docx"
  if [ -f "$REF_DOC" ]; then
    pandoc "$OUTPUT_MD" -o "$OUTPUT_DOCX" --reference-doc="$REF_DOC" --from=markdown --to=docx
  else
    pandoc "$OUTPUT_MD" -o "$OUTPUT_DOCX" --from=markdown --to=docx
  fi
  echo "  转换完成: $OUTPUT_DOCX"
else
  echo "  未安装 Pandoc，跳过 Word 转换。"
  echo "  安装方法: choco install pandoc  (Windows)"
  echo "           brew install pandoc    (macOS)"
  echo "           apt install pandoc     (Linux)"
fi

echo "=== 完成 ==="
