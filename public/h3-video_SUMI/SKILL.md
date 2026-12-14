---
name: h3-video_SUMI
description: Generate, query, and download videos via CompShare's MiniMax H3 API, supporting text-to-video, first/last frame control, omni-reference (image/video/audio), muted video, and Context-IR. Use when the user specifies H3, MiniMax H3, Hailuo H3, or provides an H3 task ID, as well as for checking credit balance and managing platform prompt Skills.
author: ooooyasumi
repository: https://github.com/ooooyasumi/SumiSkill
---

# H3 Video Generation

Invoke CompShare MiniMax H3 via `scripts/h3_video.py` inside this skill directory. The client automatically loads local credentials from the skill directory (`.api-key`), and `H3_VIDEO_API_KEY` can override it.

1. **Generate a new video.** Always honor user-specified duration, aspect ratio, resolution, audio track, and reference assets first. Use `submit --prompt` for text-to-video, or `submit --request` when passing assets or callbacks. Context-IR is typically enabled. Check reference modes, asset limits, and credit rates in [Generation & Assets](references/generation.md), and run `balance` before submitting to verify available credits.
2. **Record task identifiers.** `submit` returns `task_id` and `idempotency_key`. If the request outcome is uncertain, retry once with the exact same request and `--idempotency-key`, or inspect the task list first. Always reuse the existing ID when operating on an existing task, and use a fresh idempotency key for every new task.
3. **Wait for completion and deliver.** `wait TASK_ID --output /absolute/path/output.mp4` polls until a terminal state and downloads the result. Record the actual delivered resolution. Use `ffprobe` to verify video stream, duration, pixel dimensions, and audio track, and inspect visual/audio quality against requirements when possible. Save the final video to the current task's output directory.
4. **Query tasks, credits, or platform Skills.** Use `status`, `tasks`, `balance`, `packages`, or `skills` commands — see [Tasks & Platform Management](references/management.md). Only cancel tasks or create/update/delete platform Skills when explicitly requested by the user.

Run all commands with Python 3; pass `--help` for full options.

---

> **Author:** [ooooyasumi](https://github.com/ooooyasumi)  
> **Skill Repository:** [ooooyasumi/SumiSkill](https://github.com/ooooyasumi/SumiSkill)
