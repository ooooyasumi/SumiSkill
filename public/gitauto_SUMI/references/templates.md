# gitauto_SUMI Templates & Checklists

## 1. Pre-Commit Secret Scan Command

Run before committing to catch accidental API keys, tokens, or private keys in staged changes:

```sh
git diff --cached | grep -Ein '(sk-[A-Za-z0-9]{16,}|gh[pousr]_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{30,}|xox[baprs]-[A-Za-z0-9-]+|-----BEGIN [A-Z ]*PRIVATE KEY-----|api[_-]?key\s*[:=]\s*["'\''][^"'\'']{8,}|secret\s*[:=]\s*["'\''][^"'\'']{8,}|password\s*[:=]\s*["'\''][^"'\'']{6,})' || echo "No obvious secrets found in staged diff."
```

Also verify no `.env`, `.api-key`, or credential files are staged:

```sh
git diff --cached --name-only | grep -Ei '(^\.env|\.api-key$|\.pem$|\.key$|credentials|secrets?\.json)' || echo "No sensitive filenames staged."
```

---

## 2. README.md Template (English Default)

```markdown
<div align="center">

<!-- Omit if no icon exists -->
<img src="./Brand/AppIcon.svg" alt="<Project Name> Icon" width="96" height="96" />

# <Project Name>

**<One-line value proposition.>**<br />
<Concise 1-sentence description of what it does and who it is for.><br />
<!-- Include Website and/or Direct Download if applicable -->
Website: <a href="https://example.com">example.com</a>
&nbsp;·&nbsp;
<a href="https://github.com/<owner>/<repo>/releases/latest/download/<artifact>">Download (vX.Y.Z)</a>

<p>
  <img src="https://img.shields.io/badge/Platform-macOS%20%7C%20Linux%20%7C%20Windows-000000?style=flat-square" alt="Platform" />
  <img src="https://img.shields.io/badge/Language-TypeScript-3178C6?style=flat-square&logo=typescript&logoColor=white" alt="Language" />
  <a href="https://github.com/<owner>/<repo>/releases/latest"><img src="https://img.shields.io/badge/Release-vX.Y.Z-6E63D6?style=flat-square" alt="Release" /></a>
  <img src="https://img.shields.io/badge/License-MIT-2EA44F?style=flat-square" alt="License" />
  <a href="https://example.com"><img src="https://img.shields.io/badge/Website-project-292827?style=flat-square" alt="Website" /></a>
</p>

<p>
  <strong>English</strong>
  &nbsp;|&nbsp;
  <a href="./README.zh-CN.md">简体中文</a>
</p>

<p>
  <a href="https://example.com">Product Page</a>
  &nbsp;·&nbsp;
  <a href="https://github.com/<owner>/<repo>/releases">Releases</a>
  &nbsp;·&nbsp;
  <a href="#features">Features</a>
  &nbsp;·&nbsp;
  <a href="#quick-start">Quick Start</a>
  &nbsp;·&nbsp;
  <a href="./CHANGELOG.md">Changelog</a>
</p>

</div>

---

## Preview

<!-- Include when screenshots or demo GIFs exist -->
<table>
  <tr>
    <td align="center" width="50%">
      <img src="./docs/preview-1.png" alt="Preview 1" width="420" />
      <br />
      <sub>Main Interface</sub>
    </td>
    <td align="center" width="50%">
      <img src="./docs/preview-2.png" alt="Preview 2" width="420" />
      <br />
      <sub>Key Workflow</sub>
    </td>
  </tr>
</table>

## Features

- **Feature 1** — Clear benefit.
- **Feature 2** — Clear benefit.

## Quick Start

...

## Changelog

See [CHANGELOG.md](./CHANGELOG.md) for full release history ([Simplified Chinese](./CHANGELOG.zh-CN.md)).
```

### Common Badge Snippets (`flat-square`)

- **macOS**: `https://img.shields.io/badge/macOS-13.0%2B-000000?style=flat-square&logo=apple&logoColor=white`
- **Arch**: `https://img.shields.io/badge/Arch-Apple%20Silicon%20%7C%20Intel-555555?style=flat-square`
- **Swift**: `https://img.shields.io/badge/Swift-6-F05138?style=flat-square&logo=swift&logoColor=white`
- **Python**: `https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&logo=python&logoColor=white`
- **TypeScript**: `https://img.shields.io/badge/TypeScript-5-3178C6?style=flat-square&logo=typescript&logoColor=white`
- **Next.js**: `https://img.shields.io/badge/Next.js-15-000000?style=flat-square&logo=nextdotjs&logoColor=white`
- **Rust**: `https://img.shields.io/badge/Rust-stable-000000?style=flat-square&logo=rust&logoColor=white`
- **GitHub Release**: `https://img.shields.io/badge/Release-v0.1.0-6E63D6?style=flat-square`
- **License**: `https://img.shields.io/badge/License-MIT-2EA44F?style=flat-square`

---

## 3. CHANGELOG Template (English & Simplified Chinese)

### `CHANGELOG.md`
```markdown
# Changelog

<p>
  <strong>English</strong>
  &nbsp;|&nbsp;
  <a href="./CHANGELOG.zh-CN.md">简体中文</a>
  &nbsp;·&nbsp;
  <a href="./README.md">Back to README</a>
</p>

All notable changes to **<Project Name>** are documented in this file.

---

## [0.1.0] - YYYY-MM-DD

### Added
- Initial release.
```

### `CHANGELOG.zh-CN.md`
Use the exact same structure localized into Simplified Chinese (with `<a href="./CHANGELOG.md">English</a> &nbsp;|&nbsp; <strong>简体中文</strong>`, `Back to README` translated, and sections grouped by Added / Changed / Fixed).

---

## 4. Open-Source Release Branch & `gh release` Flow

```sh
# 1. Create a clean open-source release branch (when current branch has test-only builds/configs)
git checkout -b release/oss-v0.5.0

# 2. Remove test-only files or configs, build clean artifact, verify no secrets
# ... build step ...
shasum -a 256 build/<artifact>

# 3. Push clean branch/main and publish GitHub Release with downloadable attachment
gh release create v0.5.0 build/<artifact> \
  --title "<Project Name> v0.5.0" \
  --notes-file release-notes.md \
  --latest
```
