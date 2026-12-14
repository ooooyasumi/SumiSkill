<div align="center">

# SumiSkill

**AI Agent Skills collection (`_SUMI` series).**<br />
Structured, English-first skills for Git automation, restrained UI design, AI video generation, and voice/sound production.<br />
Repository: <a href="https://github.com/ooooyasumi/SumiSkill">github.com/ooooyasumi/SumiSkill</a>

<p>
  <img src="https://img.shields.io/badge/Version-0.1.0-6E63D6?style=flat-square" alt="Version 0.1.0" />
  <img src="https://img.shields.io/badge/Skills-4-292827?style=flat-square" alt="4 Skills" />
  <img src="https://img.shields.io/badge/Language-English-3178C6?style=flat-square" alt="English" />
  <a href="./LICENSE"><img src="https://img.shields.io/badge/License-MIT-2EA44F?style=flat-square" alt="MIT License" /></a>
  <a href="https://github.com/ooooyasumi"><img src="https://img.shields.io/badge/Author-ooooyasumi-000000?style=flat-square&logo=github&logoColor=white" alt="Author ooooyasumi" /></a>
</p>

<p>
  <strong>English</strong>
  &nbsp;|&nbsp;
  <a href="./README.zh-CN.md">简体中文</a>
</p>

<p>
  <a href="#skills">Skills</a>
  &nbsp;·&nbsp;
  <a href="#installation">Installation</a>
  &nbsp;·&nbsp;
  <a href="./CHANGELOG.md">Changelog</a>
  &nbsp;·&nbsp;
  <a href="./LICENSE">MIT License</a>
</p>

</div>

---

## Skills

### 1. [`gitauto_SUMI`](./public/gitauto_SUMI) — Autonomous Git & Release Workflow
- **Milestone-driven English commits** with a mandatory **pre-commit secret / API-key leak scan** (`sk-`, `ghp_`, `AKIA`, `.env`, `.api-key`, private keys).
- **Semantic version iteration** from `0.x` to `1.x` (minor bumps for major features, patch bumps for fixes) kept in sync across manifests, badges, changelogs, and Git tags.
- **Polished bilingual docs**: ready-to-use templates for `README.md` / `README.zh-CN.md` (with badges, icon, previews, and language switchers) and `CHANGELOG.md` / `CHANGELOG.zh-CN.md`.
- **Clean release separation**: keeps local test builds off release branches via dedicated clean branches, and automates `gh release create` with downloadable artifacts and SHA-256 checksums.

### 2. [`restrained-ui_SUMI`](./public/restrained-ui_SUMI) — Restrained UI Design & Review
- **Anti-noise UI discipline** for Web, Android, and desktop apps: strips redundant subtitles, permanent tutorial hints ("Click to enlarge"), and self-promotional filler while preserving decision-critical copy.
- **Three-level visual hierarchy**: prioritizes whitespace, alignment, typography, and restrained accent color over nested cards, excessive badges, and heavy shadows.
- **Actionable verification checklist**: pairs copy reduction with real working interactions (keyboard focus, touch targets, empty/loading/error states) so trimming text never creates fake buttons or dead ends.

### 3. [`h3-video_SUMI`](./public/h3-video_SUMI) — MiniMax H3 Video Generation
- **End-to-end CompShare MiniMax H3 CLI wrapper** (`scripts/h3_video.py`) supporting text-to-video, first/last frame control, omni-reference (up to 9 images, 3 videos, 3 audio clips), muted video, and Context-IR.
- **Smart local asset handling**: supports relative local `path` fields encoded automatically into Data URLs, idempotent task submission (`--idempotency-key`), credit balance checks, and automated polling/downloading via `wait`.
- **Platform management**: query task history, inspect credit packages, cancel tasks safely, and search/create/update platform prompt Skills.

### 4. [`doubao-voice_SUMI`](./public/doubao-voice_SUMI) — Volcengine Doubao Voice & Soundscapes
- **Dual-engine audio workflow** (`scripts/doubao_voice.py`):
  - **Doubao Seed TTS 3.0** for verbatim character dialogue and narration, with role-based voice casting guidelines, inline emotion instructions, pronunciation dictionaries, and word-level subtitle alignment.
  - **Seed Audio 1.0** for background music, sound effects, ambience, and full multi-layer cinematic soundscapes using text, audio, or image references.
- **Production-ready delivery**: enforces isolated stem generation when clean mixing is required, handles local Base64 reference encoding, and verifies final duration/format with `ffprobe`.

---

## Installation

### One-Click Install via AI Agent

Copy the prompt below and send it directly to your AI Agent (Antigravity, Claude Code, Codex, Cursor, etc.):

```text
Please install the AI Agent Skills from https://github.com/ooooyasumi/SumiSkill (under the public/ directory) into my global Agent Skills directory (~/.agents/skills/), and list the installed skills once done.
```

### Manual Installation

Alternatively, clone the repository and copy any skill folder from `public/` into `~/.agents/skills/`:

```bash
git clone https://github.com/ooooyasumi/SumiSkill.git
cp -R SumiSkill/public/gitauto_SUMI ~/.agents/skills/
```

For API-backed skills (`h3-video_SUMI`, `doubao-voice_SUMI`), provide your API key via environment variable (`H3_VIDEO_API_KEY` / `DOUBAO_VOICE_API_KEY`) or a local `.api-key` file inside the installed skill directory (never commit `.api-key`).

## Changelog

See [CHANGELOG.md](./CHANGELOG.md) for the full release history ([简体中文更新日志](./CHANGELOG.zh-CN.md)).

## License

Released under the [MIT License](./LICENSE) © 2026 [ooooyasumi](https://github.com/ooooyasumi).
