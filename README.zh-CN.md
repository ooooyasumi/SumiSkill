<div align="center">

# SumiSkill

**AI Agent Skills 仓库集（`_SUMI` 系列）。**<br />
全英文编写、结构统一的技能库，涵盖 Git 自动化发布、克制 UI 设计、AI 视频生成与豆包声音制作。<br />
项目仓库：<a href="https://github.com/ooooyasumi/SumiSkill">github.com/ooooyasumi/SumiSkill</a>

<p>
  <img src="https://img.shields.io/badge/Version-0.1.0-6E63D6?style=flat-square" alt="版本 0.1.0" />
  <img src="https://img.shields.io/badge/Skills-4-292827?style=flat-square" alt="4 个 Skill" />
  <img src="https://img.shields.io/badge/Language-English-3178C6?style=flat-square" alt="全英文技能内容" />
  <a href="./LICENSE"><img src="https://img.shields.io/badge/License-MIT-2EA44F?style=flat-square" alt="MIT 协议" /></a>
  <a href="https://github.com/ooooyasumi"><img src="https://img.shields.io/badge/Author-ooooyasumi-000000?style=flat-square&logo=github&logoColor=white" alt="作者 ooooyasumi" /></a>
</p>

<p>
  <a href="./README.md">English</a>
  &nbsp;|&nbsp;
  <strong>简体中文</strong>
</p>

<p>
  <a href="#skill-一览">Skill 一览</a>
  &nbsp;·&nbsp;
  <a href="#安装与使用">安装使用</a>
  &nbsp;·&nbsp;
  <a href="./CHANGELOG.zh-CN.md">版本记录</a>
  &nbsp;·&nbsp;
  <a href="./LICENSE">MIT 协议</a>
</p>

</div>

---

## Skill 一览

### 1. [`gitauto_SUMI`](./public/gitauto_SUMI) — 自动化 Git、版本迭代与 Release 规范
- **英文提交与密钥防泄露**：在重要节点自动规范提交（英文 commit message），并在每次 commit/push 前强制扫描暂存区，拦截 `sk-`、`ghp_`、`AKIA`、`.env`、`.api-key` 和私钥泄露。
- **语义化版本迭代**：从 `0.x` 到 `1.x` 自动推进版本（大功能升次版本、小功能/修复升修订号），同步项目清单、徽章、Changelog 与 Git Tag。
- **双语文档模板**：内置 `README.md` / `README.zh-CN.md`（图标、徽章、预览图、中英切换）和 `CHANGELOG.md` / `CHANGELOG.zh-CN.md` 规范模板。
- **测试版与正式版隔离 + Release 发布**：本地测试包不直接推上主仓库，自动切出干净分支重新打包，并通过 `gh release create` 发布带直链附件与 SHA-256 校验的 Release。

### 2. [`restrained-ui_SUMI`](./public/restrained-ui_SUMI) — 克制界面设计与审查
- **去噪的界面文案规范**：适用于 Web、Android 和桌面应用，剔除多余副标题、常驻教程式提示（「点击放大」等）和自我宣传文案，同时保留影响用户决策的关键信息。
- **三层视觉秩序**：优先通过留白、对齐、字重与适度对比度建立清晰层级，避免卡片套卡片、满屏标签和无意义装饰。
- **文字与交互同步验收**：精简文案的同时确保对应交互真正可用（键盘焦点、触屏路径、空/加载/错误态），杜绝假按钮与交互死角。

### 3. [`h3-video_SUMI`](./public/h3-video_SUMI) — MiniMax H3 视频生成与管理
- **完整的优云智算 MiniMax H3 命令行封装**（`scripts/h3_video.py`）：支持文生视频、首尾帧控制、图片/视频/音频全能参考（最多 9 图 3 视频 3 音频）、无声视频及 Context-IR。
- **本地素材直传与幂等调度**：支持在 JSON 中直接写本地相对 `path` 自动编码为 Data URL，内置 `--idempotency-key` 防重复提交、积分余额预检与 `wait` 自动轮询下载。
- **任务与平台 Skill 管理**：支持任务分页查询、积分包查询、安全取消以及平台提示词 Skill 的增删改查。

### 4. [`doubao-voice_SUMI`](./public/doubao-voice_SUMI) — 火山引擎豆包语音与声音场景制作
- **双引擎音频工作流**（`scripts/doubao_voice.py`）：
  - **豆包语音合成大模型 3.0**：面向角色对白、旁白与逐字配音，涵盖按角色选角、排除通用默认音色、情绪指令控制、发音词典与词级字幕对齐。
  - **Seed Audio 1.0**：面向背景音乐、音效、环境氛围与含对白的影视级声场，支持文本、参考音频和参考图片驱动。
- **工程化交付规范**：支持分轨生成以便后期混音、自动处理本地参考文件 Base64 编码，并结合 `ffprobe` 校验成片时长与格式。

---

## 安装与使用

### 一键使用（发给 AI Agent 自动安装）

直接复制下面的提示词，发送给你的 AI Agent（Antigravity、Claude Code、Codex、Cursor 等）即可自动完成安装：

```text
请帮我从 https://github.com/ooooyasumi/SumiSkill 下载并安装 public/ 目录下的所有 Skill 到本机全局 Agent Skills 目录（~/.agents/skills/），安装完成后列出已安装的 Skill 清单。
```

### 手动安装

也可以克隆仓库后，将 `public/` 下任意 Skill 文件夹复制到 `~/.agents/skills/`：

```bash
git clone https://github.com/ooooyasumi/SumiSkill.git
cp -R SumiSkill/public/gitauto_SUMI ~/.agents/skills/
```

对于需要 API Key 的 Skill（`h3-video_SUMI`、`doubao-voice_SUMI`），可通过环境变量（`H3_VIDEO_API_KEY` / `DOUBAO_VOICE_API_KEY`）或在本地安装目录中创建 `.api-key` 文件配置凭据（切勿提交 `.api-key`）。

## 版本记录

完整的历史变更请查看 [CHANGELOG.zh-CN.md](./CHANGELOG.zh-CN.md)（[English Changelog](./CHANGELOG.md)）。

## 协议

本项目基于 [MIT License](./LICENSE) 发布 © 2026 [ooooyasumi](https://github.com/ooooyasumi)。
