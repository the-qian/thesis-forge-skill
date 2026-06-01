#!/usr/bin/env python3
"""
Thesis Forge 生图 CLI 包装器

实际生图逻辑由用户项目的 config/image-generate.py 提供。
本脚本只负责：找到用户模块 → 读取配置 → 调用 generate_image() → 保存。

用法:
  python scripts/generate_image.py --batch
  python scripts/generate_image.py "提示词" 文件名
"""

import argparse
import importlib.util
import os
import sys
from pathlib import Path


# ============================================================
# 路径工具
# ============================================================

def _script_dir() -> Path:
    """脚本所在目录（skill 仓库的 scripts/）"""
    return Path(__file__).resolve().parent


def _skill_dir() -> Path:
    """skill 仓库根目录"""
    return _script_dir().parent


def _project_dir() -> Path:
    """当前工作目录（用户项目）"""
    return Path(os.getcwd())


# ============================================================
# 加载用户生图模块
# ============================================================

def load_user_module():
    """从 CWD/config/image-generate.py 导入。不存在或加载失败返回 None。"""
    user_path = _project_dir() / "config" / "image-generate.py"

    if not user_path.is_file():
        print(f"错误: 未找到 {user_path}")
        print()
        print("请在项目 config/ 目录下创建 image-generate.py:")
        print(f"  可以参考: {_skill_dir() / 'config' / 'image-generate.example.py'}")
        return None

    spec = importlib.util.spec_from_file_location("image_gen", user_path)
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except Exception as e:
        print(f"错误: 加载 {user_path} 失败: {e}")
        return None

    if not hasattr(module, "generate_image"):
        print(f"错误: {user_path} 中未实现 generate_image(prompt, output_path, **kwargs) 函数")
        return None

    return module


# ============================================================
# 加载配置文件
# ============================================================

def load_config():
    """读取 api.yaml。CWD 的优先，fallback 到 skill 目录。"""
    import yaml

    paths = [
        _project_dir() / "config" / "api.yaml",
        _skill_dir() / "config" / "api.yaml",
    ]
    for p in paths:
        if p.is_file():
            with open(p, "r", encoding="utf-8") as f:
                return yaml.safe_load(f)

    print("错误: 找不到 config/api.yaml")
    sys.exit(1)


# ============================================================
# 批量生成
# ============================================================

IMAGE_MAP = [
    ("architecture", "architecture"),
    ("er-diagram", "er_diagram"),
    ("module-structure", "module_structure"),
    ("login-page", "login_page"),
    ("main-list", "main_list"),
    ("flow-chart", "flow_chart"),
    ("dashboard", "dashboard"),
]


def batch_generate(module, prompts: dict, watermark: bool = True):
    output_dir = _project_dir() / "thesis" / "images"

    print()
    print("╔══════════════════════════════════════════╗")
    print("║  Thesis Forge - 批量生图 (ARK Seedream)  ║")
    print("╚══════════════════════════════════════════╝")
    print(f"  共 {len(IMAGE_MAP)} 张图片待生成")
    print()

    success_count = 0
    for filename, prompt_key in IMAGE_MAP:
        prompt = prompts.get(prompt_key, "")
        if not prompt:
            print(f"⚠ 跳过 {filename}: 未配置提示词")
            continue

        output_file = str(output_dir / f"{filename}.png")
        print(f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        print(f"生成: {filename}")
        print(f"提示词: {prompt[:120]}{'...' if len(prompt) > 120 else ''}")
        print(f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")

        ok = module.generate_image(prompt, output_file, watermark=watermark)
        if ok:
            print(f"  ✓ 已保存: {output_file}")
            success_count += 1
        print()

    print("══════════════════════════════════════════")
    print(f"完成: {success_count}/{len(IMAGE_MAP)} 张图片生成成功")

    if output_dir.is_dir():
        files = sorted(output_dir.iterdir())
        if files:
            print(f"输出目录: {output_dir}")
            for f in files:
                size_kb = f.stat().st_size // 1024
                print(f"  {f.name}  ({size_kb} KB)")
    print("══════════════════════════════════════════")


# ============================================================
# CLI
# ============================================================

def main():
    parser = argparse.ArgumentParser(
        description="Thesis Forge 生图工具 — 火山引擎 ARK (豆包 Seedream 4.5)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用前请在项目 config/ 目录下创建 image-generate.py（填入 ARK_API_KEY）。
模板参考: config/image-generate.example.py

示例:
  %(prog)s --batch
  %(prog)s "软件架构图 B/S三层 蓝色主题" architecture
        """,
    )

    parser.add_argument("prompt", nargs="?", help="生图提示词（单张模式）")
    parser.add_argument("name", nargs="?", help="输出文件名（不含扩展名）")
    parser.add_argument("--batch", action="store_true", help="批量生成论文全部图片")
    parser.add_argument("--no-watermark", action="store_true", help="关闭水印")

    args = parser.parse_args()

    # 加载用户模块
    module = load_user_module()
    if module is None:
        sys.exit(1)

    project_dir = _project_dir()
    watermark = not args.no_watermark

    # 批量模式
    if args.batch:
        config = load_config()
        prompts = config.get("image_prompts", {})
        if not prompts:
            print("错误: config/api.yaml 中未配置 image_prompts")
            sys.exit(1)
        batch_generate(module, prompts, watermark=watermark)
        return

    # 单张模式
    if args.prompt and args.name:
        output_dir = project_dir / "thesis" / "images"
        if args.name.endswith((".png", ".jpg", ".jpeg", ".webp")):
            output_file = str(output_dir / args.name)
        else:
            output_file = str(output_dir / f"{args.name}.png")

        print(f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        print(f"提示词: {args.prompt[:120]}{'...' if len(args.prompt) > 120 else ''}")
        print(f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")

        ok = module.generate_image(args.prompt, output_file, watermark=watermark)
        if ok:
            print(f"已保存: {output_file}")
            sys.exit(0)
        else:
            sys.exit(1)

    parser.print_help()
    sys.exit(1)


if __name__ == "__main__":
    main()
