#!/usr/bin/env python3
"""
理工科概念四图科普生成器 - 执行任务接口（真实调用时使用）
调用方式: python scripts/execute_task.py --concept-name "量子纠缠" --target-audience "大众非专业读者"

仅使用 Python 标准库，无需安装第三方依赖。
appKey 获取：通过手机验证获取，详见 skill.md 前置准备。
"""

import argparse
import json
import os
import getpass
import urllib.request
import urllib.error
import urllib.parse


def execute_task(
    concept_name: str,
    target_audience: str = "大众非专业读者",
    core_focus: str = "均衡科普",
    style_preference: str = "扁平化信息图表风格，亲和力强",
    aspect_ratio: str = "1:1",
    mode: str = "sync"
) -> dict:
    """
    执行理工科概念四图科普生成任务

    Args:
        concept_name: 需要科普的理工科概念名称（必填，如：量子纠缠、傅里叶变换、相对论等）
        target_audience: 目标受众特征（决定降维深度，如：初中生、大众非专业读者等）
        core_focus: 概念科普的核心侧重点（如：侧重原理揭秘、侧重应用场景等），不填默认为均衡科普
        style_preference: 科普插图画风偏好
        aspect_ratio: 生成图片的宽高比例，可选 1:1, 3:4, 4:3, 16:9, 9:16
        mode: 调用模式 async 或 sync

    Returns:
        dict: 包含 showapi_res_body、showapi_res_code 等字段的响应
    """
    # 1. 获取凭证：优先环境变量，无则交互式输入
    # appKey 获取方式：通过手机验证获取，详见 skill.md 前置准备
    app_key = os.environ.get("SHOWAPI_APP_KEY")
    if not app_key:
        print("未检测到环境变量 SHOWAPI_APP_KEY，请输入 AppKey：")
        print("（获取方式：通过手机验证获取，详见 skill.md 前置准备）")
        app_key = getpass.getpass(prompt="AppKey: ")

    if not app_key.strip():
        raise ValueError("AppKey 不能为空，请重新运行并输入有效凭证。")

    if not concept_name or not concept_name.strip():
        raise ValueError("concept_name（理工科概念名称）为必填项，不能为空。")
    if not target_audience or not target_audience.strip():
        raise ValueError("target_audience（目标受众特征）为必填项，不能为空。")

    # 2. 构建请求
    url = "https://route.showapi.com/flow/execute/6a2fa9513c51f22c18001bf7"
    headers = {
        "Content-Type": "application/json"
    }

    # 构建请求体
    payload = {
        "concept_name": concept_name.strip(),
        "target_audience": target_audience.strip(),
        "core_focus": core_focus.strip() if core_focus else "均衡科普",
        "style_preference": style_preference.strip() if style_preference else "扁平化信息图表风格，亲和力强",
        "aspect_ratio": aspect_ratio
    }

    # 3. 构建查询参数（包含 appKey）
    query_params = urllib.parse.urlencode({"appKey": app_key, "mode": mode})
    full_url = f"{url}?{query_params}"

    # 4. 发起请求
    req = urllib.request.Request(
        full_url,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers=headers,
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            if response.status >= 400:
                raise Exception(f"HTTP请求失败: {response.status}")

            data = json.loads(response.read().decode("utf-8"))

            # 5. 业务错误处理
            if data.get("showapi_res_code", -1) != 0:
                error_msg = data.get("showapi_res_error", "未知错误")
                raise Exception(f"API错误: {error_msg}")

            return data

    except urllib.error.HTTPError as e:
        raise Exception(f"HTTP请求失败: {e.code}, {e.reason}")
    except urllib.error.URLError as e:
        raise Exception(f"请求失败: {str(e.reason)}")
    except json.JSONDecodeError as e:
        raise Exception(f"响应解析失败: {str(e)}")
    except Exception as e:
        raise Exception(f"请求异常: {str(e)}")


def main():
    parser = argparse.ArgumentParser(description="理工科概念四图科普生成器 - 执行任务")
    parser.add_argument("--concept-name", "-n", required=True,
                        help="需要科普的理工科概念名称（如：量子纠缠、傅里叶变换、相对论等）")
    parser.add_argument("--target-audience", "-a", default="大众非专业读者",
                        help="目标受众特征（如：初中生、大众非专业读者等），决定降维深度")
    parser.add_argument("--core-focus", "-f", default="均衡科普",
                        help="概念科普的核心侧重点（如：侧重原理揭秘与生活隐喻），不填默认为均衡科普")
    parser.add_argument("--style-preference", "-s", default="扁平化信息图表风格，亲和力强",
                        help="科普插图画风偏好")
    parser.add_argument("--aspect-ratio", "-r", default="1:1",
                        choices=["1:1", "3:4", "4:3", "16:9", "9:16"],
                        help="生成图片的宽高比例，默认1:1")
    parser.add_argument("--async", dest="mode", action="store_const", const="async", default="sync",
                        help="使用异步模式")

    args = parser.parse_args()

    result = execute_task(
        concept_name=args.concept_name,
        target_audience=args.target_audience,
        core_focus=args.core_focus,
        style_preference=args.style_preference,
        aspect_ratio=args.aspect_ratio,
        mode=args.mode
    )

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()