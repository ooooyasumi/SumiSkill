# Doubao Seed TTS 3.0

## Voice Casting for Dialogue

1. **Extract character traits from the script**: Identify language/accent, perceived age, vocal register, pacing, emotion, and interpersonal dynamics. Search the [official 3.0 voice catalog](https://docs.volcengine.com/docs/doubao-voice/voice-list-3-0-1?lang=zh) across relevant categories (companion chat, video dubbing, audiobook narration, regional dialects, foreign languages, etc.). Honor any voice specified by the user. Record each candidate's name, `voice_type`, language, and required capabilities. Verify IDs against official entries; actual account entitlement is confirmed at runtime.
2. **Prioritize distinctive, role-fitted voices**: Prefer specialized, expressive, or less common voices over generic defaults. During automatic casting, exclude common generic sample voices such as Tuanzi, Xiaotian, and Yunzhou. When choices exist, shortlist roughly 3 candidates per main character, listen to official samples first, and when possible run A/B auditions using the same short line containing representative emotion and tricky pronunciations. Finalize based on naturalness, character fit, articulation, and contrast against other cast members. Only report audition impressions if you actually listened to the audio.
3. **Keep voice consistency and clean formatting**: Assign one consistent voice ID per character and keep output format settings uniform. Use each character's own voice per turn, stripping character names and stage directions from spoken text. Express emotional shifts via `voice_settings.instructions` or [supported inline emotion tags](https://docs.volcengine.com/docs/doubao-voice/audio-emotion-tag-inline-best-practices). Reuse `session_id` serially only when continuous conversational context is genuinely required; use separate sessions for independent scenes. Preserve original wording and pauses, stitch turns in sequence, and produce music/SFX separately as needed.

## Invocation

Run the following commands from the skill directory, replacing `VOICE_ID` with a verified 3.0 voice ID:

```bash
python3 scripts/doubao_voice.py tts --voice-id "$VOICE_ID" --text 'You are back. I left the door unlocked for you.' --language en --output /path/dialogue.mp3
python3 scripts/doubao_voice.py tts --voice-id "$VOICE_ID" --request /path/tts.json --output /path/dialogue.mp3 --subtitles /path/dialogue.alignment.json
```

```json
{
  "text": "You are back. I left the door unlocked for you.",
  "language_code": "en",
  "output_format": {"format": "mp3", "sample_rate": 24000},
  "voice_settings": {"speed": 0.95, "instructions": ["Slightly surprised, then softening the voice"]},
  "text_normalization": true
}
```

- **Endpoint & Auth**: `POST https://voice.cn-beijing.volces.com/api/v3/text-to-speech/{voice_id}/streaming` using `X-Api-Key` authentication and a UUID `X-Request-Id`. Use 3.0 voices only. Default model: `doubao-seed-tts-3.0`. Pass either `text` (up to 10,000 characters) or `ssml` (exact SSML tag support follows the API spec).
- **Language & Dialects**: `language_code` defaults to `auto`. When specifying a region or dialect, consult [supported languages, dialects, and subtitles](https://docs.volcengine.com/docs/doubao-voice/seed-tts-3-0-language-support?lang=zh) (e.g., Sichuanese uses `zh-CN-x-sichuan`).
- **Audio Formats**: MP3 and PCM default to 24 kHz (supported: 8, 16, 22.05, 24, 32, 44.1, 48 kHz). Ogg Opus is fixed at 48 kHz with `.ogg` or `.opus` extension. MP3 and Ogg Opus bitrates are `64000` or `160000` bps (8 kHz MP3 supports `64000` bps only; omit bitrate for PCM).
- **Voice Settings & Pronunciation**: `voice_settings` supports `speed` and `volume` (`0.5`–`2.0`), `pitch` (integer `-12` to `12`), `instructions` (array of strings), `similarity_boost` (cloned voices only), and `dialect_boost` (follows the first instruction). `pronunciation_dictionary.tone` supports mappings like `Beijing/(bei3)(jing1)` or `omg/oh my god`.
- **Advanced Options**: Supports `session_id`, `text_normalization`, `enable_markdown_filter` (enable when reading LaTeX), `silence_duration` (`0`–`30000` ms trailing silence), and `watermark.aigc_watermark` / `watermark.aigc_metadata` (`enable`, `content_producer`, `produce_id`, `content_propagator`, `propagate_id`).
- **Streaming & Subtitles**: Each `audio` event in the stream is decoded and concatenated independently; the output file is kept only after a clean `final` event. `--subtitles` automatically enables `enable_subtitle` and saves an array of `alignment` objects (`startTime` and `endTime` in seconds). If the server returns no timestamps, the client warns you — verify subtitle support for the chosen language.
- [Full API Documentation](https://docs.volcengine.com/docs/doubao-voice/seed-tts-3-0-http-streaming?lang=zh) · [Error Codes](https://docs.volcengine.com/docs/doubao-voice/seed-tts-3-0-errors?lang=zh)
