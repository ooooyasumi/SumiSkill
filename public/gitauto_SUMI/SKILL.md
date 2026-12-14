---
name: gitauto_SUMI
description: Autonomous Git, versioning, bilingual documentation, and GitHub Release workflow for coding projects. Use when developing a coding project and managing Git commits, secret/API-key leak checks, semantic version bumps (0.x to 1.x), polished bilingual README & CHANGELOG generation, separating test builds from open-source branches, or publishing GitHub Releases with downloadable build artifacts.
author: ooooyasumi
repository: https://github.com/ooooyasumi/SumiSkill
---

# gitauto_SUMI — Autonomous Git & Release Management

Use this workflow whenever developing a coding project to keep Git history clean, secrets safe, versions structured, documentation polished, and GitHub releases ready to download.

## 1. Git Commit Discipline & Secret Scanning

- **Commit meaningful milestones**: After completing a feature, fix, refactor, or config milestone, commit promptly rather than accumulating giant mixed diffs.
- **English commit messages**: Write clear, concise English commit messages in imperative mood (e.g., `Add lid-close display standby support`, `Fix token refresh race condition`).
- **Mandatory API Key / Secret Leak Check before every commit & push**:
  1. Inspect `git status` and `git diff --cached` before committing.
  2. Scan staged additions for secrets (`sk-`, `ghp_`, `gho_`, `AKIA`, `AIza`, `xoxb-`, `Bearer `, `PRIVATE KEY`, hardcoded passwords/tokens, `.env` files, `.api-key` files, credential JSONs).
  3. Ensure `.gitignore` excludes `.env*`, `.api-key`, `*.key`, build outputs (`build/`, `dist/`, `.build/`), and local secret files.
  4. If any secret is detected, **stop immediately**, unstage/remove it, replace with environment variables or placeholders, and alert the user.

## 2. Semantic Version Iteration

Manage versions proactively across project manifests (`package.json`, `Info.plist`, `pyproject.toml`, `Cargo.toml`, etc.), README badges, CHANGELOGs, and Git tags (`vX.Y.Z`):

- **Initial development**: Start at `0.x` (e.g., `0.1.0`, `0.2.0`, `0.4.0`).
- **Major feature / milestone update**: Increment the minor version in `0.x` (e.g., `0.4.x` -> `0.5.0`), or minor/major after `1.0.0`.
- **Small feature / polish / bug fix**: Increment the patch version (e.g., `0.4.0` -> `0.4.1`).
- Bump the version whenever shipping a noticeable update, and keep all version references synchronized.

## 3. Polished Bilingual README

Create and maintain open-source-quality documentation in the repository root:
- `README.md` — **Default English**
- `README.zh-CN.md` — **Simplified Chinese**

Required elements (see `references/templates.md` for copy-paste layouts and badge templates):
1. **Icon**: If the project has an app/brand icon, center it at the top (`width="96"`).
2. **Intro + Website + Direct Download**: Place the concise tagline, project website URL (if any), and direct Release download link (if packaged) right under the title.
3. **Badges**: Include clean `shields.io` badges (`flat-square` style) for platform, architecture, language/framework, release version, license, and website.
4. **Language Switcher**: Put a standalone line right above the quick-navigation links using native clickable blue text for the target language and bold non-clickable text for the current language:
   - In `README.md`: `<strong>English</strong> &nbsp;|&nbsp; <a href="./README.zh-CN.md">Simplified Chinese</a>` (render label in Chinese as `简体中文` on the actual link).
   - In `README.zh-CN.md`: `<a href="./README.md">English</a> &nbsp;|&nbsp; <strong>简体中文</strong>`
5. **Visual Previews**: If the project has UI screenshots, GIFs, or demo images, embed them prominently in a clean Preview section (e.g., side-by-side HTML table).
6. **Sections**: Features, Usage / Quick Start, Architecture or How It Works, Build & Test, and link to Changelog.

## 4. Bilingual Changelog

Maintain both files in the repository root and update them on every version bump:
- `CHANGELOG.md` (English)
- `CHANGELOG.zh-CN.md` (Simplified Chinese)

Include the same text-link language switcher and back-to-README link at the top of both files, grouping entries under `Added / Changed / Fixed` (and corresponding Chinese headings in `CHANGELOG.zh-CN.md`) with release dates (`YYYY-MM-DD`).

## 5. Test Builds vs. Open-Source Branch & GitHub Releases

- **Never push test/internal builds to open-source GitHub**:
  - When packaging a local test or trial build that contains debug settings, internal endpoints, or unfinished experiments unsuitable for public release, keep it out of the public branch.
  - Create a dedicated branch for the clean open-source release (e.g., `release/oss-vX.Y.Z` or `opensource`), remove test-only files/configs, rebuild the clean open-source package, and publish that clean state to GitHub.
- **Publish GitHub Releases with downloadable artifacts**:
  - Whenever a distributable artifact is built (`.dmg`, `.zip`, `.tar.gz`, `.apk`, `.exe`, `.AppImage`, etc.), create a GitHub Release via `gh release create vX.Y.Z <artifact_path> --title "<App> vX.Y.Z" --notes-file <notes> --latest`.
  - Include bilingual release notes and the artifact's `SHA-256` checksum (`shasum -a 256 <file>`).
  - Link the latest direct download URL (`https://github.com/<owner>/<repo>/releases/latest/download/<filename>`) in both README files.
  - Use English for the GitHub repository Description (`gh repo create` / `gh repo edit`), and configure Homepage URL and relevant Topics.

## References

- Read `references/templates.md` when drafting `README.md`, `README.zh-CN.md`, `CHANGELOG.md`, `CHANGELOG.zh-CN.md`, badge blocks, or running the pre-commit secret scan command.

---

> **Author:** [ooooyasumi](https://github.com/ooooyasumi)  
> **Skill Repository:** [ooooyasumi/SumiSkill](https://github.com/ooooyasumi/SumiSkill)
