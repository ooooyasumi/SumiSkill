# Generation & Assets

## Common Commands

Run the following commands from the skill directory:

```bash
python3 scripts/h3_video.py balance
python3 scripts/h3_video.py submit --prompt '6s, narrow alley after rain, low-angle camera dolly forward along puddles, neon reflections sharpening, light rainfall audio' --duration 6 --ratio 9:16 --resolution 768P
python3 scripts/h3_video.py submit --request /path/scene.json --idempotency-key "$JOB_KEY"
python3 scripts/h3_video.py wait "$TASK_ID" --output /path/scene.mp4
```

`submit` defaults to `MiniMax-H3`, 5 seconds, `768P`, `16:9`, and Context-IR enabled. Disable Context-IR via `--no-context-ir` or `use_context_ir: false` in JSON. Explicit parameters in the request override defaults. Context-IR **must** be enabled when specifying a platform `skill_id`. Pass `--mute-audio` or `mute_audio: true` for a silent video, and `--watermark` or `aigc_watermark: true` to add a watermark. Compatible model alias: `minimax-h3-lite`.

- **Duration & Aspect Ratio**: Output duration can be any integer from 4 to 30 seconds, including single-pass generation with reference videos. Supported ratios: `21:9`, `16:9`, `4:3`, `1:1`, `3:4`, `9:16`, or `adaptive` (matches input image ratio when images are provided, otherwise falls back to `16:9`).
- **Resolution & Post-Upscaling**: `480P` and `768P` are native. `1080P` for 4–15 s is native; `1080P` for 16–30 s, as well as `2K` and `4K`, use post-upscaling. If post-upscaling fails, the task may still succeed and deliver `768P` — always check the final `resolution` field on the task.
- **Credit Rates**: Public output rates for `480P / 768P / 1080P / 2K / 4K` are `5 / 10 / 19 / 20 / 22` credits per second, respectively. Context-IR adds 5 credits per task. Reference videos are billed by total seconds rounded up: +5 credits/sec at `480P`, +10 credits/sec at all other resolutions. Reference images and audio incur no extra charge. Always treat the console's latest pricing as authoritative. If credits are insufficient, state the deficit clearly and adjust resolution or duration per user intent.

## Input Modes

| Mode | `content` Usage |
| --- | --- |
| Text-to-Video | At least one non-empty `text` entry; total text across all entries up to 10,000 characters |
| First / Last Frame | At most one `image_url` for `first_frame` and one for `last_frame`; using only one of them is also valid |
| Omni-Reference | `image_url`, `video_url`, and `audio_url` tagged with `reference_image`, `reference_video`, and `reference_audio` in any combination |

Images without an explicit `role` default to `first_frame`. Keep First/Last Frame and Omni-Reference in separate requests. Omni-Reference allows up to 9 images, 3 videos, and 3 audio clips, with a combined maximum of 12 media items. Text may be omitted when media assets are provided, but include a prompt whenever you need to direct specific voice timbre, motion, or appearance assignments.

Media inputs accept publicly accessible HTTP(S) URLs or Data URLs. Inside `image_url`, `video_url`, or `audio_url` objects, you may replace `url` with the client-side field `path` (resolved relative to the JSON file's directory); the client encodes local files directly into Data URLs without needing an external upload service. Prefer public URLs when passing multiple large assets.

- **Image limits**: Up to 30 MiB per image; width and height each 256–5760 px; aspect ratio 0.4–2.5.
- **Video & Audio limits**: Up to 50 MiB per reference video and 15 MiB per reference audio. Videos and audio are validated separately: each clip must be at least 2 seconds, and each category's total duration must not exceed 15.08 seconds. Use `ffprobe` to verify local clip durations. Total JSON payload limit is 72 MiB (note that Data URL base64 encoding increases payload size).
- **Reference video audio**: Original audio from reference videos may influence generation. Strip the audio track first if you only want motion reference. Keep `mute_audio: false` when you want generated dialogue preserved.

## Prompt Writing

Establish the subject, setting, and opening shot first, then describe motion, camera movement, pacing, lighting transitions, and the closing frame. Specify audio requirements separately: speaker, language, dialogue lines, ambient sound, and music. Reference media items sequentially per type starting from 1 using `<Picture 1>`, `<Video 1>`, and `<Audio 1>`, matching their order inside `content`.

```json
{
  "content": [
    {
      "type": "text",
      "text": "Subject appearance references <Picture 1>. Eye-level camera slowly pushes in as the person looks toward the lens. Voice timbre references <Audio 1>, speaking new dialogue in Mandarin: <d>[Chinese] See you tomorrow.</d>, with lip-sync matching the new line."
    },
    {"type": "image_url", "role": "reference_image", "image_url": {"path": "person.png"}},
    {"type": "audio_url", "role": "reference_audio", "audio_url": {"url": "https://example.com/voice.mp3"}}
  ],
  "duration": 6,
  "resolution": "1080P",
  "ratio": "16:9",
  "use_context_ir": true
}
```

Reference videos work best for guiding motion, camera work, and pacing; reference audio works best for voice timbre, music, or ambience. Explicitly state which asset supplies appearance, motion, or sound, and whether to retain original dialogue or speak new lines using only the timbre. Always inspect the rendered output to verify voice, lip-sync, and motion fidelity.

[CompShare MiniMax H3 Video Task API Documentation](https://www.compshare.cn/docs/minimax-h3/api/minimax-h3-video-api)
