# Seed Audio 1.0

## Sound Design Guidelines

- **Background Music (BGM)**: Specify duration, instrumental-only vs. vocals, emotional arc, instrumentation, tempo (BPM), ending style, and headroom left for dialogue. For loops, describe seamless head-to-tail transitions and verify loop points by ear before finalizing. Example: *"20-second instrumental, 70 BPM, felt piano and soft low strings; sparse single notes for the first 5 seconds, then swelling gently, fading naturally in the final 2 seconds. No vocals, no dialogue, no ambience."*
- **Sound Effects & Ambience**: Specify sound source, distance, movement, and timing cues. Include natural decay tails and padding for standalone SFX. Example: *"3 seconds: two close footsteps on wet ground, a metallic latch lifting at 1.2s, brief hinge creak, natural tail preserved. No music, no dialogue."*
- **Full Cinematic Soundscapes**: Specify total duration, location, and spatial acoustics; lay out dialogue, ambience, foley, and music across time intervals, separating foreground from background. Label dialogue speakers and quote spoken lines, keeping words separate from performance directions. Timeline cues are controlled via natural language — always verify actual duration and hit points before delivery. Make separate requests when isolated stems are required; each call returns one rendered audio track.
- **Reference Assets**: Reference uploaded audio in order using `@音频1`, `@音频2`, etc. (per API syntax) and specify which timbre, texture, or rhythm to inherit. For reference images, describe the visual scene and desired audio, or provide spoken dialogue alone.

## Invocation

Run the following commands from the skill directory:

```bash
python3 scripts/doubao_voice.py audio --prompt 'Generate an 8-second instrumental background track with low strings and piano, ending naturally.' --output /path/music.wav
python3 scripts/doubao_voice.py audio --request /path/scene.json --output /path/scene.wav --subtitles /path/scene.subtitle.json
```

```json
{
  "text_prompt": "Generate a 12-second soundscape. 0-3s distant light rain, 3-6s softly say 'I am here' using @音频1 timbre, 6-12s fade out to silence.",
  "references": [{"audio_file": "voice-reference.wav"}],
  "audio_config": {"format": "wav", "sample_rate": 48000}
}
```

- **Endpoint & Auth**: `POST https://openspeech.bytedance.com/api/v3/tts/create` with `X-Api-Key` authentication and a UUID `X-Api-Request-Id`. Default model: `seed-audio-1.0`. `text_prompt` accepts up to 3,000 characters; maximum generated raw duration is 120 seconds (`original_duration` is the billing metric). Split longer scenes into natural segments.
- **References**: Each object in `references` must use only one reference field. Audio mode supports up to 3 clips, each up to 30 seconds and 10 MB (WAV, MP3, PCM, Ogg Opus); fields include `speaker` ([2.0 voice IDs](https://docs.volcengine.com/docs/6561/1257544?lang=zh) or cloned voice ID), `audio_data`, `audio_url`, or client-side `audio_file`. Omit `references` for text-only prompts. Image mode supports up to 1 image (JPEG, PNG, WebP, max 10 MB) via `image_data`, `image_url`, or `image_file`, and must not be mixed with audio references in the same request.
- **Local File Encoding**: `audio_file` and `image_file` are automatically Base64-encoded by the client. Relative paths resolve against the request JSON's directory (or CWD when reading from stdin). Check reference audio durations beforehand with `ffprobe`.
- **Audio Config & Watermark**: WAV and PCM default to 40 kHz (supported: 8, 16, 24, 32, 40, 44.1, 48 kHz); MP3 defaults to 44.1 kHz (supported: 8, 16, 24, 32, 44.1, 48 kHz); Ogg Opus is fixed at 48 kHz. Supports `speech_rate`, `loudness_rate` (integer `-50` to `100`), `pitch_rate` (integer `-12` to `12`), and `enable_subtitle`. Top-level `watermark` supports `aigc_watermark` and `aigc_metadata`.
- **Download, Subtitles & Troubleshooting**: The client saves returned audio locally; if only a temporary URL is returned, it downloads immediately (URLs expire after 2 hours). `--subtitles` enables subtitles in `audio_config` and saves the returned `subtitle` object (`start_time` and `end_time` in milliseconds); audio is still delivered if no subtitles are returned. When a request is rejected, troubleshoot using the returned `X-Tt-Logid` and error code.
- [Full API Documentation](https://docs.volcengine.com/docs/doubao-voice/audio-generation-http?lang=zh) · [Error Codes](https://docs.volcengine.com/docs/6561/2534853?lang=zh)
