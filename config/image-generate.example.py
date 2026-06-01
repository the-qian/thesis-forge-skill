"""
图片生成模块（模板）
复制到你的项目 config/ 目录下，填入 ARK_API_KEY 即可使用。

用法:
  cp config/image-generate.example.py <你的项目>/config/image-generate.py
  # 编辑 ARK_API_KEY，然后运行:
  python scripts/generate_image.py --batch

要求: 必须实现 generate_image(prompt, output_path, **kwargs) -> bool
"""

import requests

# ============================================================
# 用户配置
# ============================================================

ARK_API_KEY = ""  # 在这里填入你的 API Key
ARK_API_BASE = "https://ark.cn-beijing.volces.com/api/v3"
ARK_MODEL = "doubao-seedream-4-5-251128"
DEFAULT_SIZE = "2K"  # 2K | 4K

# ============================================================
# 生图函数（无需修改，如需自定义直接改）
# ============================================================

def generate_image(
    prompt: str,
    output_path: str,
    *,
    size: str = None,
    watermark: bool = True,
    **kwargs,
) -> bool:
    """调用 ARK API 生图并保存到 output_path。返回 True/False。"""
    if not ARK_API_KEY:
        print(f"  [跳过] 未配置 ARK_API_KEY，请在 config/image-generate.py 中设置")
        return False

    payload = {
        "model": ARK_MODEL,
        "prompt": prompt,
        "size": size or DEFAULT_SIZE,
        "watermark": watermark,
        "response_format": "url",
        "sequential_image_generation": "disabled",
        "stream": False,
    }

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {ARK_API_KEY}",
    }

    try:
        resp = requests.post(
            f"{ARK_API_BASE}/images/generations",
            headers=headers,
            json=payload,
            timeout=120,
        )
        resp.raise_for_status()
        body = resp.json()
    except requests.exceptions.Timeout:
        print(f"  API 请求超时 (>120s)")
        return False
    except requests.exceptions.ConnectionError:
        print(f"  网络连接失败")
        return False
    except requests.exceptions.HTTPError as e:
        print(f"  HTTP 错误: {e}")
        try:
            body = resp.json()
            if "error" in body:
                err = body["error"]
                print(f"  API 错误 [{err.get('code', 'N/A')}]: {err.get('message', '')}")
        except Exception:
            pass
        return False
    except Exception as e:
        print(f"  请求异常: {e}")
        return False

    if "error" in body:
        err = body["error"]
        print(f"  API 错误 [{err.get('code', 'N/A')}]: {err.get('message', '')}")
        return False

    try:
        data = body.get("data", [])
        if not data:
            print("  响应中无图片数据")
            return False
        url = data[0].get("url", "")
        if not url:
            print("  响应中无图片 URL")
            return False
        img = requests.get(url, timeout=60)
        img.raise_for_status()
        import os
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
        with open(output_path, "wb") as f:
            f.write(img.content)
        return True
    except Exception as e:
        print(f"  下载失败: {e}")
        return False
