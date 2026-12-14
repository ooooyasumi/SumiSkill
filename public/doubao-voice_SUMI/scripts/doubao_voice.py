#!/usr/bin/env python3
"""Call the Doubao TTS 3.0 and Seed Audio 1.0 HTTP APIs."""

import argparse
import base64
from contextlib import contextmanager
from http.client import HTTPException
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
from urllib.error import HTTPError
from urllib.parse import quote, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from uuid import uuid4

TTS_URL = "https://voice.cn-beijing.volces.com/api/v3/text-to-speech"
AUDIO_URL = "https://openspeech.bytedance.com/api/v3/tts/create"
CREDENTIAL_FILE = Path(__file__).resolve().parents[1] / ".api-key"
CLOSED = "TTS_STREAM_FINAL_REASON_CLOSED"
MAX_REFERENCE_BYTES = 10 * 1024 * 1024
EXTENSIONS = {".wav": "wav", ".mp3": "mp3", ".pcm": "pcm", ".ogg": "ogg_opus", ".opus": "ogg_opus"}
AUDIO_FIELDS = {"speaker", "audio_data", "audio_url", "audio_file"}
IMAGE_FIELDS = {"image_data", "image_url", "image_file"}
AUDIO_FILES = {".wav", ".mp3", ".pcm", ".ogg", ".opus"}
IMAGE_FILES = {".jpg", ".jpeg", ".png", ".webp"}


class VoiceError(Exception):
    pass


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


HTTP = build_opener(NoRedirect())


def api_key():
    key = os.environ.get("DOUBAO_VOICE_API_KEY", "").strip()
    if not key and CREDENTIAL_FILE.is_file():
        key = CREDENTIAL_FILE.read_text(encoding="utf-8").strip()
    if not key:
        raise VoiceError("缺少 API Key，请配置技能目录的 .api-key 或 DOUBAO_VOICE_API_KEY。")
    return key


def json_object(raw):
    data = json.loads(raw)
    if not isinstance(data, dict):
        raise VoiceError("预期 JSON 对象。")
    return data


def read_request(path):
    if path == "-":
        return json_object(sys.stdin.read()), Path.cwd()
    path = Path(path).expanduser().absolute()
    return json_object(path.read_text(encoding="utf-8-sig")), path.parent


def check_text(value, field, limit=None):
    if not isinstance(value, str) or not value.strip():
        raise VoiceError(f"{field} 必须是非空字符串。")
    if limit is not None and len(value) > limit:
        raise VoiceError(f"{field} 最多 {limit} 个字符。")


def prepare_references(references, base_dir):
    if not isinstance(references, list) or len(references) > 3:
        raise VoiceError("references 应为列表，最多包含 3 项。")
    modes = set()
    for ref in references:
        if not isinstance(ref, dict):
            raise VoiceError("每个参考必须是 JSON 对象。")
        fields = (AUDIO_FIELDS | IMAGE_FIELDS) & ref.keys()
        if len(fields) != 1:
            raise VoiceError("每个参考应选择 speaker、音频数据、音频 URL、图片数据或图片 URL 之一。")
        field = next(iter(fields))
        check_text(ref[field], field)
        kind = "image" if field in IMAGE_FIELDS else "audio"
        modes.add(kind)
        if field.endswith("_file"):
            file = base_dir / Path(ref.pop(field)).expanduser()
            allowed = IMAGE_FILES if kind == "image" else AUDIO_FILES
            if file.suffix.lower() not in allowed:
                raise VoiceError(f"参考文件格式不支持：{file.name}")
            with file.open("rb") as source:
                content = source.read(MAX_REFERENCE_BYTES + 1)
            if not 0 < len(content) <= MAX_REFERENCE_BYTES:
                raise VoiceError(f"参考文件必须非空且不大于 10 MB：{file.name}")
            ref[f"{kind}_data"] = base64.b64encode(content).decode("ascii")
    if "image" in modes and len(references) != 1:
        raise VoiceError("图片模式仅支持一张图片，音频参考请另行提交。")


def prepare(args):
    body, base_dir = read_request(args.request) if args.request else ({}, Path.cwd())
    fmt = EXTENSIONS.get(args.output.suffix.lower())
    if args.command == "tts":
        if args.text is not None:
            body["text"] = args.text
        if args.ssml is not None:
            body["ssml"] = args.ssml
        fields = {"text", "ssml"} & body.keys()
        if len(fields) != 1:
            raise VoiceError("tts 请求须传入 text 或 ssml 之一。")
        field = next(iter(fields))
        check_text(body[field], field, 10000 if field == "text" else None)
        check_text(args.voice_id, "voice_id")
        if args.voice_id in {".", ".."}:
            raise VoiceError("voice_id 无效。")
        body.setdefault("model_id", "doubao-seed-tts-3.0")
        if args.language:
            body["language_code"] = args.language
        if args.subtitles:
            body["enable_subtitle"] = True
        config_name = "output_format"
        allowed = {"mp3", "pcm", "ogg_opus"}
    else:
        if args.prompt is not None:
            body["text_prompt"] = args.prompt
        check_text(body.get("text_prompt"), "text_prompt", 3000)
        body.setdefault("model", "seed-audio-1.0")
        config_name = "audio_config"
        allowed = set(EXTENSIONS.values())

    if fmt not in allowed:
        extensions = ", ".join(ext for ext, value in EXTENSIONS.items() if value in allowed)
        raise VoiceError(f"{args.command} 输出文件扩展名应为 {extensions}。")
    config = body.setdefault(config_name, {})
    if not isinstance(config, dict):
        raise VoiceError(f"{config_name} 必须是 JSON 对象。")
    if config.setdefault("format", fmt) != fmt:
        raise VoiceError(f"{config_name}.format 和输出文件扩展名应一致。")
    if args.command == "tts":
        config.setdefault("sample_rate", 48000 if fmt == "ogg_opus" else 24000)
    else:
        default_rates = {"wav": 40000, "pcm": 40000, "mp3": 44100, "ogg_opus": 48000}
        config.setdefault("sample_rate", default_rates[fmt])
        if args.subtitles:
            config["enable_subtitle"] = True
        if "references" in body:
            prepare_references(body["references"], base_dir)
    return body


@contextmanager
def staged_output(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".doubao-", delete=False) as stream:
        temp_path = Path(stream.name)
        try:
            yield stream
            stream.close()
            os.replace(temp_path, path)
        finally:
            temp_path.unlink(missing_ok=True)


def service_error(body, log_id=None):
    details = body.get("error")
    if not isinstance(details, dict):
        details = body
    fields = ("type", "code", "message", "param", "request_id")
    summary = " | ".join(f"{field}={details[field]}" for field in fields if details.get(field) is not None)
    summary = summary or "服务端未提供结构化错误"
    return f"{summary} | log_id={log_id}" if log_id else summary


def request_api(url, body, key, trace_header, request_id, timeout):
    request = Request(
        url,
        data=json.dumps(body, ensure_ascii=False, allow_nan=False).encode("utf-8"),
        headers={"Content-Type": "application/json", "X-Api-Key": key, trace_header: request_id},
        method="POST",
    )
    try:
        return HTTP.open(request, timeout=timeout)
    except HTTPError as error:
        with error:
            try:
                body = json_object(error.read(8192))
            except (ValueError, VoiceError):
                body = {}
            detail = service_error(body, error.headers.get("X-Tt-Logid"))
        raise VoiceError(f"HTTP {error.code} | {detail}") from None


def decode_audio(encoded):
    if not isinstance(encoded, str) or not encoded:
        raise VoiceError("服务端返回空音频片段。")
    return base64.b64decode(encoded, validate=True)


def receive_tts(response, audio):
    alignments = []
    session_id = None
    for line in response:
        if not line.strip():
            continue
        event = json_object(line)
        kind = event.get("event")
        if kind == "ready":
            session_id = event.get("session_id")
        elif kind == "audio":
            audio.write(decode_audio(event.get("audio")))
        elif kind == "alignment":
            alignments.append(event)
        elif kind == "error":
            raise VoiceError(service_error(event, response.headers.get("X-Tt-Logid")))
        elif kind == "final":
            if event.get("reason") != CLOSED:
                raise VoiceError(f"语音流异常结束，reason={event.get('reason')}")
            return alignments, {"session_id": session_id}
    raise VoiceError("语音流提前终止，未收到最终结束事件。")


def receive_audio(response, audio, timeout):
    result = json_object(response.read())
    log_id = response.headers.get("X-Tt-Logid")
    if result.get("audio"):
        audio.write(decode_audio(result["audio"]))
    elif result.get("url") and result.get("code") in (None, 0, 200, 20000000):
        url = result["url"]
        if not isinstance(url, str) or urlsplit(url).scheme != "https":
            raise VoiceError("服务端未返回有效的 HTTPS 音频地址。")
        try:
            with HTTP.open(url, timeout=timeout) as source:
                shutil.copyfileobj(source, audio)
        except (HTTPException, OSError) as error:
            raise VoiceError(f"临时音频地址下载失败（{type(error).__name__}）。") from None
    else:
        raise VoiceError(service_error(result, log_id))
    metadata = {field: result[field] for field in ("duration", "original_duration") if field in result}
    return result.get("subtitle"), metadata


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    tts = commands.add_parser("tts", help="豆包语音合成 3.0（流式 HTTP）")
    tts.add_argument("--voice-id", required=True, help="账号可用的 3.0 音色 ID")
    tts.add_argument("--language", help="显式指定语种或方言代码")
    audio = commands.add_parser("audio", help="Seed Audio 1.0（非流式 HTTP）")
    for command, text_options in ((tts, ("--text", "--ssml")), (audio, ("--prompt",))):
        inputs = command.add_mutually_exclusive_group(required=True)
        inputs.add_argument("--request", help="原生请求 JSON 文件，- 表示标准输入")
        for option in text_options:
            inputs.add_argument(option)
        command.add_argument("--output", type=Path, required=True, help="成品路径，文件扩展名决定音频格式")
        command.add_argument("--subtitles", type=Path, help="启用并保存原生时间戳 JSON")
        command.add_argument("--timeout", type=float, default=300, help="网络阻塞超时秒数，默认 300")
    return parser.parse_args()


def main():
    args = parse_args()
    key = ""
    request_id = None
    try:
        if args.subtitles and args.subtitles.resolve() == args.output.resolve():
            raise VoiceError("字幕与音频需要不同的输出路径。")
        body = prepare(args)
        key = api_key()
        request_id = str(uuid4())
        if args.command == "tts":
            url = f"{TTS_URL}/{quote(args.voice_id, safe='')}/streaming"
            header = "X-Request-Id"
        else:
            url = AUDIO_URL
            header = "X-Api-Request-Id"
        with staged_output(args.output) as audio:
            with request_api(url, body, key, header, request_id, args.timeout) as response:
                log_id = response.headers.get("X-Tt-Logid")
                if args.command == "tts":
                    subtitle, metadata = receive_tts(response, audio)
                else:
                    subtitle, metadata = receive_audio(response, audio, args.timeout)
            if not audio.tell():
                raise VoiceError("服务端未返回可保存的音频。")
        if args.subtitles and subtitle:
            with staged_output(args.subtitles) as destination:
                destination.write((json.dumps(subtitle, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
        elif args.subtitles:
            print("服务端未返回时间戳。音频已保存。", file=sys.stderr)
        result = {"audio": str(args.output), "request_id": request_id, **metadata}
        if log_id:
            result["log_id"] = log_id
        if args.subtitles and subtitle:
            result["subtitles"] = str(args.subtitles)
        print(json.dumps(result, ensure_ascii=False))
        return 0
    except (VoiceError, OSError, ValueError, HTTPException) as error:
        message = str(error)
        if key:
            message = message.replace(key, "[REDACTED]")
        trace = f" | request_id={request_id}" if request_id else ""
        print(f"豆包语音：{message[:1500]}{trace}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
