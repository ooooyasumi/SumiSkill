---
name: doubao-voice_SUMI
description: Produce audio assets using Volcengine Doubao Voice. Use Doubao Seed TTS 3.0 to cast voices and synthesize character dialogue, narration, and verbatim voiceovers; use Seed Audio 1.0 to generate background music, sound effects, ambience, and cinematic audio scenes with dialogue. Use when the user asks for character voice casting/dubbing, BGM, SFX, ambience, or film soundscapes, or explicitly specifies Doubao Voice.
author: ooooyasumi
repository: https://github.com/ooooyasumi/SumiSkill
---

# Doubao Voice

- **Character dialogue, narration, and verbatim voiceovers**: Use Doubao Seed TTS 3.0. Cast each character individually, prioritizing character-fitting specialized voices from the catalog over generic defaults. Read [TTS & Voice Casting](references/tts.md).
- **Background music, SFX, ambience, and cinematic soundscapes**: Use Seed Audio 1.0. It supports text prompts, reference audio, or reference images, and excels at generating cohesive mixed tracks containing performance, score, and environmental detail. Read [Audio Generation & Prompting](references/audio.md).
- **When both verbatim accuracy and independent stems are required**: Generate dry dialogue with TTS 3.0, music with Seed Audio 1.0, and SFX with Seed Audio 1.0 separately, then assemble on a local timeline. Explicitly exclude other audio layers when generating isolated stems. If the user only asks for a single asset type, deliver that track directly.

Run `scripts/doubao_voice.py tts` or `scripts/doubao_voice.py audio` inside this skill directory with Python 3. Both subcommands accept native API JSON via `--request` as well as direct text flags for basic calls (run `--help` for full usage). The client loads local credentials from the skill directory (`.api-key`), overridable via `DOUBAO_VOICE_API_KEY`; never read or print the credential file when invoking. Save final deliverables to the current task's output directory and keep auditions/request drafts in the working directory. After generation, check for truncation, silent tracks, or misread lines, and verify duration/format with `ffprobe` when available. Deliver the selected voice names and IDs alongside any requested timestamps or audio stems.

---

> **Author:** [ooooyasumi](https://github.com/ooooyasumi)  
> **Skill Repository:** [ooooyasumi/SumiSkill](https://github.com/ooooyasumi/SumiSkill)
