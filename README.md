# Agent Skills

> blackkcold 的 Agent Skills 导航索引 · 跨 Claude Code / OpenCode / Codex 等 agentskills.io 兼容 harness。

本仓库由 [GitHub Actions](.github/workflows/update-skills.yml) 每日自动生成，收录清单见 [skills.yml](skills.yml)。

本索引仓库许可：[MITNC-1.0（MIT + NO CLAUDE）](LICENSE)。这是源码公开许可，不是 OSI 认可的开源许可；适用于本仓库当前版本中项目自有内容，不撤销此前版本已授予的许可。第三方内容仍适用其原许可。 索引中的各 Skill 由各自仓库及其许可证约束。

## 总览

| 仓库 | Skill | 说明 |
|---|---|---|
| [sdd-skill](https://github.com/blackkcold/sdd-skill) | `sdd` | A compact, safety-gated workflow that turns unclear or risky coding requests into **controlled, verifiable changes**. |
| [release-skill](https://github.com/blackkcold/release-skill) | `release` | Universal release automation for AI coding agents. |
| [public-figure-research](https://github.com/blackkcold/public-figure-research) | `public-figure-research` | 通用公众人物调研 Skill —— 查询微博/抖音/小红书/B站四平台粉丝量，输出结构化 CSV 与标准报告，支持多领域（手机/3C、汽车、美妆等）。 |

## 详情与一键部署

### sdd — `sdd-skill`

A compact, safety-gated workflow that turns unclear or risky coding requests into **controlled, verifiable changes**.

<details>
<summary><b>sdd</b> · 一键部署</summary>

**通用 (任意 harness，下载到当前目录)**

```bash
git clone --depth 1 https://github.com/blackkcold/sdd-skill /tmp/sdd-skill-install && \
cp -r /tmp/sdd-skill-install/sdd/. ./sdd && \
rm -rf /tmp/sdd-skill-install
```

**OpenCode**

```bash
git clone --depth 1 https://github.com/blackkcold/sdd-skill /tmp/sdd-skill-install && \
cp -r /tmp/sdd-skill-install/sdd/. ~/.config/opencode/skills/sdd && \
rm -rf /tmp/sdd-skill-install
```

**Claude Code**

```bash
git clone --depth 1 https://github.com/blackkcold/sdd-skill /tmp/sdd-skill-install && \
cp -r /tmp/sdd-skill-install/sdd/. ~/.claude/skills/sdd && \
rm -rf /tmp/sdd-skill-install
```

**Codex CLI**

```bash
git clone --depth 1 https://github.com/blackkcold/sdd-skill /tmp/sdd-skill-install && \
cp -r /tmp/sdd-skill-install/sdd/. ~/.codex/skills/sdd && \
rm -rf /tmp/sdd-skill-install
```

</details>

### release — `release-skill`

Universal release automation for AI coding agents.

<details>
<summary><b>release</b> · 一键部署</summary>

**通用 (任意 harness，下载到当前目录)**

```bash
git clone --depth 1 https://github.com/blackkcold/release-skill /tmp/release-skill-install && \
cp -r /tmp/release-skill-install/release/. ./release && \
rm -rf /tmp/release-skill-install
```

**OpenCode**

```bash
git clone --depth 1 https://github.com/blackkcold/release-skill /tmp/release-skill-install && \
cp -r /tmp/release-skill-install/release/. ~/.config/opencode/skills/release && \
rm -rf /tmp/release-skill-install
```

**Claude Code**

```bash
git clone --depth 1 https://github.com/blackkcold/release-skill /tmp/release-skill-install && \
cp -r /tmp/release-skill-install/release/. ~/.claude/skills/release && \
rm -rf /tmp/release-skill-install
```

**Codex CLI**

```bash
git clone --depth 1 https://github.com/blackkcold/release-skill /tmp/release-skill-install && \
cp -r /tmp/release-skill-install/release/. ~/.codex/skills/release && \
rm -rf /tmp/release-skill-install
```

</details>

### public-figure-research — `public-figure-research`

通用公众人物调研 Skill —— 查询微博/抖音/小红书/B站四平台粉丝量，输出结构化 CSV 与标准报告，支持多领域（手机/3C、汽车、美妆等）。

<details>
<summary><b>public-figure-research</b> · 一键部署</summary>

**通用 (任意 harness，下载到当前目录)**

```bash
git clone --depth 1 https://github.com/blackkcold/public-figure-research /tmp/public-figure-research-install && \
cp -r /tmp/public-figure-research-install/. ./public-figure-research && \
rm -rf /tmp/public-figure-research-install
```

**OpenCode**

```bash
git clone --depth 1 https://github.com/blackkcold/public-figure-research /tmp/public-figure-research-install && \
cp -r /tmp/public-figure-research-install/. ~/.config/opencode/skills/public-figure-research && \
rm -rf /tmp/public-figure-research-install
```

**Claude Code**

```bash
git clone --depth 1 https://github.com/blackkcold/public-figure-research /tmp/public-figure-research-install && \
cp -r /tmp/public-figure-research-install/. ~/.claude/skills/public-figure-research && \
rm -rf /tmp/public-figure-research-install
```

**Codex CLI**

```bash
git clone --depth 1 https://github.com/blackkcold/public-figure-research /tmp/public-figure-research-install && \
cp -r /tmp/public-figure-research-install/. ~/.codex/skills/public-figure-research && \
rm -rf /tmp/public-figure-research-install
```

</details>

## 如何新增

在 [skills.yml](skills.yml) 的 `repos:` 列表追加一行目标仓库名并推送，Action 会自动重新生成本 README。
