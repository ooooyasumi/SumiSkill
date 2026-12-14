#!/usr/bin/env python3
"""Call the CompShare MiniMax H3 video task API."""

import argparse
import base64
from collections import Counter
from http.client import HTTPException
import json
import math
import mimetypes
import os
from pathlib import Path
import shutil
import sys
import tempfile
import time
from urllib.error import HTTPError
from urllib.parse import quote, urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from uuid import uuid4

API_URL = "https://cp.compshare.cn/minimax/v2"
CREDENTIAL_FILE = Path(__file__).resolve().parents[1] / ".api-key"
GENERATE = "/video_generation"
TASKS = "/query/video_generation"
SKILLS = "/skills"
MODELS = ("MiniMax-H3", "minimax-h3-lite")
RESOLUTIONS = ("480P", "768P", "1080P", "2K", "4K")
RATIOS = ("adaptive", "21:9", "16:9", "4:3", "1:1", "3:4", "9:16")
FILTER_STATES = ("queued", "running", "succeeded", "failed", "cancelled")
TERMINAL = {"succeeded", "failed", "cancelled", "blocked"}
MIB = 1024 * 1024
MEDIA = {
    "image_url": ("image", 30 * MIB, ("first_frame", "last_frame", "reference_image")),
    "video_url": ("video", 50 * MIB, ("reference_video",)),
    "audio_url": ("audio", 15 * MIB, ("reference_audio",)),
}
LIMITS = {"first_frame": 1, "last_frame": 1, "reference_image": 9, "reference_video": 3, "reference_audio": 3}


class H3Error(Exception):
    def __init__(self, message, *, retryable=False):
        super().__init__(message)
        self.retryable = retryable


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class HTTPSRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not is_web_url(newurl, ("https",)):
            raise H3Error("下载重定向地址不是有效的 HTTPS URL。")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


API_HTTP = build_opener(NoRedirect())
DOWNLOAD_HTTP = build_opener(HTTPSRedirect())


def is_web_url(value, schemes=("http", "https")):
    if not isinstance(value, str) or any(ch.isspace() for ch in value):
        return False
    try:
        parts = urlsplit(value)
        return parts.scheme in schemes and bool(parts.hostname) and parts.username is None
    except ValueError:
        return False


def get_key():
    key = os.environ.get("H3_VIDEO_API_KEY", "").strip()
    if not key and CREDENTIAL_FILE.is_file():
        key = CREDENTIAL_FILE.read_text(encoding="utf-8").strip()
    if not key.startswith("sk-ml-") or not key.isascii() or any(ch.isspace() for ch in key):
        raise H3Error("请在技能目录的 .api-key 或 H3_VIDEO_API_KEY 中配置 H3 专用 API Key。")
    return key


def parse_object(raw):
    value = json.loads(raw)
    if not isinstance(value, dict):
        raise H3Error("需要 JSON 对象。")
    return value


def read_object(file):
    if file == "-":
        return parse_object(sys.stdin.read()), Path.cwd()
    path = Path(file).expanduser().absolute()
    return parse_object(path.read_text(encoding="utf-8-sig")), path.parent


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def api_error(body):
    details = body.get("error")
    if isinstance(details, dict):
        message = details.get("message") or details.get("type")
    else:
        message = details or body.get("Message") or body.get("message")
    fields = [str(message or "服务端未返回错误详情")]
    if body.get("RetCode") is not None:
        fields.append(f"RetCode={body['RetCode']}")
    trace = body.get("request_id") or body.get("request_uuid")
    if trace:
        fields.append(f"request_id={trace}")
    return " | ".join(fields)


def call_api(key, method, endpoint, *, data=None, query=None, idempotency_key=None, timeout=40):
    url = API_URL + endpoint
    if query:
        url += "?" + urlencode({field: value for field, value in query.items() if value is not None})
    headers = {"Authorization": f"Bearer {key}", "Accept": "application/json"}
    if data is not None:
        headers["Content-Type"] = "application/json"
    if idempotency_key:
        headers["Idempotency-Key"] = idempotency_key
    request = Request(url, headers=headers, method=method, data=data)
    try:
        with API_HTTP.open(request, timeout=timeout) as response:
            result = parse_object(response.read())
    except HTTPError as error:
        with error:
            try:
                detail = api_error(parse_object(error.read(8192)))
            except (ValueError, H3Error):
                detail = "服务端未返回 JSON 错误详情"
        raise H3Error(f"HTTP {error.code} | {detail}", retryable=error.code == 429 or 500 <= error.code <= 599) from None
    except (OSError, HTTPException) as error:
        raise H3Error(f"网络请求中断（{type(error).__name__}）。", retryable=True) from None
    if result.get("type") == "error" or result.get("RetCode") not in (None, 0, "0"):
        raise H3Error(api_error(result))
    return result


def path_with_id(endpoint, value):
    if not nonempty(value) or value in {".", ".."}:
        raise H3Error("任务或 Skill ID 无效。")
    return f"{endpoint}/{quote(value, safe='')}"


def encode_media(source, base_dir, category, limit):
    if not isinstance(source, dict):
        raise H3Error(f"{category} 素材应使用包含 url 或 path 的对象。")
    provided = {"url", "path"} & source.keys()
    if len(provided) != 1:
        raise H3Error("每项素材须填写 url 或 path 其中之一。")
    if "url" in source:
        url = source["url"]
        if not (is_web_url(url) or (isinstance(url, str) and url.startswith("data:") and "," in url)):
            raise H3Error("素材 URL 须为 HTTP(S) 或 Data URL。")
        return
    local_path = source.pop("path")
    if not nonempty(local_path):
        raise H3Error("素材 path 不能为空。")
    file = base_dir / Path(local_path).expanduser()
    mime, _ = mimetypes.guess_type(file.name)
    if not mime or not mime.startswith(category + "/"):
        raise H3Error(f"无法识别 {category} 文件类型：{file.name}")
    with file.open("rb") as handle:
        raw = handle.read(limit + 1)
    if not 0 < len(raw) <= limit:
        raise H3Error(f"素材必须非空且不超过 {limit // MIB} MiB：{file.name}")
    source["url"] = f"data:{mime};base64,{base64.b64encode(raw).decode('ascii')}"


def validate_content(content, base_dir):
    if not isinstance(content, list) or not content:
        raise H3Error("content 需要至少一个文本或素材项。")
    counts = Counter()
    texts = []
    media = []
    for item in content:
        if not isinstance(item, dict):
            raise H3Error("每个 content 元素须为 JSON 对象。")
        kind = item.get("type")
        if kind == "text":
            if not isinstance(item.get("text"), str):
                raise H3Error("text 类型需要 text 字符串字段。")
            texts.append(item["text"])
            continue
        if not isinstance(kind, str) or kind not in MEDIA:
            raise H3Error("content.type 仅支持 text、image_url、video_url 和 audio_url。")
        category, limit, roles = MEDIA[kind]
        role = item.get("role", roles[0])
        if role not in roles:
            raise H3Error(f"{kind} 的 role 应为 {' / '.join(roles)}。")
        counts[role] += 1
        media.append((item.get(kind), category, limit))

    joined_text = "\n".join(texts)
    if len(joined_text) > 10000 or not (media or joined_text.strip()):
        raise H3Error("文本合计最多 10,000 字符，纯文生视频需有非空文本。")
    for role, limit in LIMITS.items():
        if counts[role] > limit:
            raise H3Error(f"{role} 最多 {limit} 项。")
    frame_count = counts["first_frame"] + counts["last_frame"]
    reference_count = len(media) - frame_count
    if frame_count and reference_count:
        raise H3Error("首尾帧素材和全能参考素材需要分开提交。")
    if reference_count > 12:
        raise H3Error("全能参考的图片、视频和音频合计最多 12 项。")
    media_url_chars = 0
    for source, category, limit in media:
        encode_media(source, base_dir, category, limit)
        media_url_chars += len(source["url"])
        if media_url_chars > 72 * MIB:
            raise H3Error("素材地址已超过 72 MiB 请求体上限，请改用公网 URL。")


def json_bytes(body, max_bytes):
    data = json.dumps(body, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode("utf-8")
    if len(data) > max_bytes:
        raise H3Error(f"请求体不能超过 {max_bytes // 1024} KiB。")
    return data


def generation_data(args):
    if args.request:
        body, base_dir = read_object(args.request)
    else:
        body, base_dir = {"content": [{"type": "text", "text": args.prompt}]}, Path.cwd()
    for name, default in (
        ("model", "MiniMax-H3"), ("resolution", "768P"), ("duration", 5),
        ("ratio", "16:9"), ("use_context_ir", True),
    ):
        override = getattr(args, name)
        if override is None:
            body.setdefault(name, default)
        else:
            body[name] = override
    for name in ("skill_id", "mute_audio", "aigc_watermark"):
        override = getattr(args, name)
        if override is not None:
            body[name] = override

    for name, options in (("model", MODELS), ("resolution", RESOLUTIONS), ("ratio", RATIOS)):
        if body[name] not in options:
            raise H3Error(f"{name} 应为 {' / '.join(options)}。")
    duration = body["duration"]
    if type(duration) is not int or not 4 <= duration <= 30:
        raise H3Error("duration 须为 4–30 秒的整数。")
    for name in ("use_context_ir", "mute_audio", "aigc_watermark"):
        if name in body and not isinstance(body[name], bool):
            raise H3Error(f"{name} 须为布尔值。")
    if "skill_id" in body and (not nonempty(body["skill_id"]) or not body["use_context_ir"]):
        raise H3Error("skill_id 须为非空字符串，同时需要 use_context_ir=true。")
    callback = body.get("callback_url")
    if "callback_url" in body and (not is_web_url(callback) or len(callback) > 1024):
        raise H3Error("callback_url 须为最多 1024 字符的公网 HTTP(S) URL。")
    if "callback_token" in body:
        token = body["callback_token"]
        if not callback or not nonempty(token) or len(token) > 512:
            raise H3Error("callback_token 须与 callback_url 一起提供，上限 512 字符。")
    validate_content(body.get("content"), base_dir)
    return json_bytes(body, 72 * MIB)


def skill_data(file, updating):
    body, _ = read_object(file)
    for field in ("name", "content"):
        if not nonempty(body.get(field)):
            raise H3Error(f"{field} 须为非空字符串。")
    if updating or "description" in body:
        if not isinstance(body.get("description"), str):
            raise H3Error("更新时须提供完整 description，可使用空字符串。")
    return json_bytes(body, 64 * 1024)


def submit(args, key):
    data = generation_data(args)
    job_key = args.idempotency_key or str(uuid4())
    if not 1 <= len(job_key) <= 128 or any(not 33 <= ord(char) <= 126 for char in job_key):
        raise H3Error("幂等键须为 1–128 个可见 ASCII 字符。")
    print(f"idempotency_key={job_key}", file=sys.stderr, flush=True)
    result = call_api(key, "POST", GENERATE, data=data, idempotency_key=job_key)
    if not nonempty(result.get("task_id")):
        raise H3Error("创建响应未提供任务 ID，请以同一幂等键恢复。")
    return {**result, "idempotency_key": job_key}


def wait_for_task(key, task_id, interval, timeout, require_url):
    path = path_with_id(TASKS, task_id)
    deadline = time.monotonic() + timeout
    last_status = None
    last_message = None
    while (remaining := deadline - time.monotonic()) > 0:
        try:
            result = call_api(key, "GET", path, timeout=min(remaining, 30))
        except H3Error as error:
            if not error.retryable:
                raise
            last_message = str(error)
        else:
            task = result.get("task")
            if not isinstance(task, dict) or not nonempty(task.get("status")):
                raise H3Error("单任务查询未返回有效的 task.status。")
            status = task["status"]
            if status != last_status:
                print(f"{task_id} | {status}", file=sys.stderr, flush=True)
            last_status, last_message = status, None
            if status in TERMINAL:
                if status != "succeeded":
                    raise H3Error(f"任务 {task_id} 已结束（{status}）：{api_error(task)}")
                content = task.get("content")
                if not require_url or (isinstance(content, dict) and nonempty(content.get("url"))):
                    return task
        time.sleep(min(interval, max(0, deadline - time.monotonic())))
    detail = last_message or last_status or "未取得任务状态"
    raise H3Error(f"本次等待超时（{detail}），可使用原任务 ID {task_id} 继续查询。")


def save_video(url, output):
    if not is_web_url(url, ("https",)):
        raise H3Error("下载地址不是有效的 HTTPS URL。")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=output.parent, prefix=".h3-video-", delete=False) as destination:
        temp = Path(destination.name)
        try:
            with DOWNLOAD_HTTP.open(url, timeout=90) as source:
                content_type = source.headers.get("Content-Type", "").split(";", 1)[0].lower()
                if content_type and not (content_type.startswith("video/") or content_type in {
                    "application/octet-stream", "binary/octet-stream", "application/mp4"
                }):
                    raise H3Error(f"下载响应的媒体类型无效（{content_type}）。")
                shutil.copyfileobj(source, destination)
                expected = source.headers.get("Content-Length")
            size = destination.tell()
            if not size or (expected and size != int(expected)):
                raise H3Error("视频下载不完整。")
            destination.close()
            os.replace(temp, output)
        except HTTPError as error:
            error.close()
            raise H3Error(f"视频下载失败（HTTP {error.code}），可按原任务 ID 重新取得下载地址。") from None
        except (OSError, HTTPException) as error:
            raise H3Error(f"保存视频失败（{type(error).__name__}）。") from None
        finally:
            temp.unlink(missing_ok=True)


def positive_seconds(value):
    number = float(value)
    if not math.isfinite(number) or number <= 0:
        raise argparse.ArgumentTypeError("秒数须为有限正数。")
    return number


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    generate = commands.add_parser("submit", help="创建视频任务")
    source = generate.add_mutually_exclusive_group(required=True)
    source.add_argument("--request", help="请求 JSON 文件，- 表示标准输入")
    source.add_argument("--prompt", help="文生视频提示词")
    generate.add_argument("--model", choices=MODELS)
    generate.add_argument("--duration", type=int)
    generate.add_argument("--resolution", choices=RESOLUTIONS)
    generate.add_argument("--ratio", choices=RATIOS)
    generate.add_argument("--skill-id")
    generate.add_argument("--context-ir", dest="use_context_ir", action=argparse.BooleanOptionalAction)
    generate.add_argument("--mute-audio", action=argparse.BooleanOptionalAction)
    generate.add_argument("--watermark", dest="aigc_watermark", action=argparse.BooleanOptionalAction)
    generate.add_argument("--idempotency-key", help="请求结果未知时使用和首次提交相同的值")

    for name, help_text in (("status", "查询单个任务"), ("wait", "等任务到终态，可下载成片"), ("cancel", "取消任务")):
        command = commands.add_parser(name, help=help_text)
        command.add_argument("task_id")
        if name == "wait":
            command.add_argument("--interval", type=positive_seconds, default=10)
            command.add_argument("--timeout", type=positive_seconds, default=900)
            command.add_argument("--output", type=Path, help="成片本地路径")

    for name, help_text in (("tasks", "分页查询任务"), ("skills", "分页查询平台 Skill")):
        command = commands.add_parser(name, help=help_text)
        command.add_argument("--page", type=int, default=1)
        command.add_argument("--page-size", type=int, default=20)
        if name == "tasks":
            command.add_argument("--status", choices=FILTER_STATES)
            command.add_argument("--model", choices=MODELS)
        else:
            command.add_argument("--keyword")

    commands.add_parser("balance", help="查询积分余额")
    commands.add_parser("packages", help="查询积分套餐")
    for name, help_text in (("create", "创建平台 Skill"), ("update", "更新平台 Skill"), ("delete", "删除平台 Skill")):
        command = commands.add_parser(f"skill-{name}", help=help_text)
        if name != "create":
            command.add_argument("skill_id")
        if name != "delete":
            command.add_argument("--request", required=True, help="平台 Skill JSON 文件，- 表示标准输入")
    return parser.parse_args()


def run(args, key):
    match args.command:
        case "submit":
            return submit(args, key)
        case "status":
            return call_api(key, "GET", path_with_id(TASKS, args.task_id))
        case "wait":
            task = wait_for_task(key, args.task_id, args.interval, args.timeout, args.output is not None)
            if args.output is None:
                return {"task": task}
            save_video(task["content"]["url"], args.output)
            result = {field: task[field] for field in ("status", "duration", "resolution", "ratio", "usage") if field in task}
            return {"task_id": args.task_id, "video": str(args.output), **result}
        case "cancel":
            return call_api(key, "DELETE", path_with_id(GENERATE, args.task_id))
        case "tasks" | "skills":
            if args.page < 1 or not 1 <= args.page_size <= 100:
                raise H3Error("页码从 1 开始，每页 1–100 条。")
            query = {"page_num": args.page, "page_size": args.page_size}
            if args.command == "tasks":
                query.update({"filter.status": args.status, "filter.model": args.model})
                return call_api(key, "GET", TASKS, query=query)
            query["keyword"] = args.keyword
            return call_api(key, "GET", SKILLS, query=query)
        case "balance":
            return call_api(key, "GET", "/query/point_usage_summary")
        case "packages":
            return call_api(key, "GET", "/query/point_packages")
        case "skill-create":
            return call_api(key, "POST", SKILLS, data=skill_data(args.request, updating=False))
        case "skill-update":
            return call_api(key, "PUT", path_with_id(SKILLS, args.skill_id), data=skill_data(args.request, updating=True))
        case "skill-delete":
            return call_api(key, "DELETE", path_with_id(SKILLS, args.skill_id))
    raise H3Error("未知命令。")


def main():
    args = parse_args()
    key = ""
    try:
        key = get_key()
        result = run(args, key)
        output = json.dumps(result, ensure_ascii=False, indent=2)
        print(output.replace(key, "[REDACTED]"))
        return 0
    except (H3Error, OSError, ValueError) as error:
        message = str(error)
        if key:
            message = message.replace(key, "[REDACTED]")
        print(f"H3视频生成：{message[:1500]}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("本地等待已中断。可用原任务 ID 继续查询。", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main())
