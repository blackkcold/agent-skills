#!/usr/bin/env python3
import base64
import json
import os
import re
import sys
import urllib.request
from urllib.parse import quote

API = "https://api.github.com"
ROOT_MARKER = "__ROOT__"


def api_get(url):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode())


def api_get_b64(url):
    data = api_get(url)
    raw = data.get("content") or ""
    return base64.b64decode(raw).decode("utf-8", "replace") if raw else ""


def load_config(root):
    path = os.path.join(root, "skills.yml")
    owner, repos = "blackkcold", []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line.startswith("owner:"):
                owner = line.split(":", 1)[1].strip()
            elif line.startswith("- "):
                repos.append(line[2:].strip())
    return owner, repos


def scan_skill_dirs(owner, repo, branch):
    tree = api_get(f"{API}/repos/{owner}/{repo}/git/trees/{branch}?recursive=1")
    dirs = set()
    for item in tree.get("tree", []):
        if item.get("type") == "blob" and (item.get("path", "") == "SKILL.md" or item.get("path", "").endswith("/SKILL.md")):
            path = item["path"]
            if path == "SKILL.md":
                dirs.add(ROOT_MARKER)
            else:
                parent = path.rsplit("/SKILL.md", 1)[0]
                dirs.add(parent if parent else ROOT_MARKER)
    return sorted(dirs)


def readme_first_line(owner, repo, branch):
    try:
        text = api_get_b64(f"{API}/repos/{owner}/{repo}/readme?ref={branch}")
        for line in text.splitlines():
            line = line.strip()
            if not line or line.startswith("#") or line.startswith(("![", "[![")):
                continue
            return line[:120]
    except Exception:
        pass
    return ""


# Curated bilingual task summaries; the primary SKILL.md and installation
# README remain the canonical entry points.
TASK_SUMMARIES = {
    "sdd": "Spec-driven development: scope control, code review, bug fixes and verifiable changes · 需求规格、最小改动、风险审计。",
    "release": "Safe GitHub release automation: versioning, changelog, update feeds, delta packages and verification · 自动发版、差分更新、断点续跑。",
    "public-figure-research": "Public-figure research and structured CSV/report; platform access requires separate authorization · 公众人物调研、粉丝数据与报告。",
    "git-cleanup": "Proof-first Git branch and worktree cleanup, rescue refs and ignored-artifact checks · 清理过期分支、工作树，防误删。",
}


def primary_skill_paths(dirs):
    # A root SKILL.md is authoritative; do not advertise bundled dependency
    # skills as independent maintained entries.
    if ROOT_MARKER in dirs:
        return ["SKILL.md"]
    return [f"{d}/SKILL.md" for d in dirs
            if not d.startswith("dependencies/")]


def read_skill_name(owner, repo, branch, path):
    text = api_get_b64(f"{API}/repos/{owner}/{repo}/contents/{quote(path)}?ref={quote(branch)}")
    front = text.split("---", 2)
    if len(front) != 3 or front[0].strip():
        raise ValueError(f"{repo}/{path}: missing SKILL.md frontmatter")
    match = re.search(r"^name:\s*([a-z0-9]+(?:-[a-z0-9]+)*)\s*$", front[1], re.M)
    if not match:
        raise ValueError(f"{repo}/{path}: invalid skill name")
    return match.group(1)


def build_readme(owner, entries):
    rows = []
    for repo, name, path, desc, branch in entries:
        base = f"https://github.com/{owner}/{repo}"
        path_url = quote(path)
        branch_url = quote(branch, safe="")
        # A single source of truth: review the exact primary file and follow
        # the actual repository's instructions rather than copying .git or
        # applying a generic installer to a skill with external dependencies.
        desc = desc.replace("|", "\\|").replace("\n", " ")
        rows.append(f"| [{repo}]({base}) | [`{name}`]({base}/blob/{branch_url}/{path_url}) | {desc} | [README / install]({base}#readme) |")
    table = "\n".join(rows)
    return f"""# Agent Skills

> {owner} 的 Agent Skills 导航索引 · A curated directory of reusable coding and research skills for compatible agent hosts.

面向 Codex、OpenCode 等适配 Agent Skills 格式的宿主，按实际任务查找技能：需求规格与安全开发、GitHub Release 发布与差分更新、Git 分支和工作树清理、公众人物研究。格式兼容不代表许可授予或已经验证所有宿主。

本仓库由 [GitHub Actions](.github/workflows/update-skills.yml) 自动生成索引，收录清单见 [skills.yml](skills.yml)。

本索引仓库许可：[MITNC-1.0（MIT + NO CLAUDE）](LICENSE)。这是源码公开许可，不是 OSI 认可的开源许可；适用于本仓库当前版本中项目自有内容，不撤销此前版本已授予的许可。第三方内容仍适用其原许可。索引中的各 Skill 由各自仓库及其许可证约束。

## Skill directory / 总览

| 仓库 Repository | 主 Skill / preview | 适用场景 Use cases | 安装 Install path |
|---|---|---|---|
{table}

## 给 Agent 的使用入口 / How to discover and use a skill

1. 根据任务选一个主 Skill，先阅读对应的 `SKILL.md`；只读预览不会安装或运行技能。
2. 核查各仓库实际 README 中的依赖、适用平台、许可及安装目标。使用版本标签或明确提交固定可审查的来源；不要凭索引自动安装、执行脚本或扩大宿主权限。
3. 安装并加载后，按技能说明验证最小操作。发布、删除、外部查询、账户凭据及其他有副作用的动作仍需要对应的用户授权。

支持 `gh skill preview` 的 GitHub CLI 可预览符合约定布局的技能；根目录的 `SKILL.md` 可使用显式路径，例如 `gh skill preview {owner}/git-cleanup-skill SKILL.md`。各项目保留现有入口和自己的安装说明；索引不代替安装器，不会复制 `.git`、内置依赖或用户私有配置。

## Codex / ChatGPT desktop: optional local skill finder

This repository also provides a small, opt-in [Skill Finder plugin](plugins/project-skill-finder/plugin.json) and a [machine-readable catalog](plugins/project-skill-finder/skills/project-skill-finder/references/catalog.json). It helps locate the canonical source and preview instructions without bundling or running any of the four indexed skills.

For a Codex build that supports custom marketplaces, first review the [repository marketplace](.agents/plugins/marketplace.json) and the plugin's [skill](plugins/project-skill-finder/skills/project-skill-finder/SKILL.md). Add the marketplace explicitly:

```bash
codex plugin marketplace add {owner}/agent-skills --ref main
codex plugin list --marketplace blackkcold-agent-skills --available --json
```

Then choose **Project Skill Finder** in the local marketplace in the ChatGPT/Codex desktop Plugins Directory and install only if desired. On compatible Codex CLI versions, the separate explicit install command is `codex plugin add project-skill-finder@blackkcold-agent-skills`. Git-backed custom marketplaces can also be pinned to a reviewed ref; inspect the selected commit before use. [Official Codex marketplace documentation](https://developers.openai.com/plugins/build/plugins).

这个插件仅用于找技能和核对入口，不是官方公共市场的上架记录，不会安装其他技能、不提供 MCP 服务、不含 hooks，也不授予执行权限。实际技能仍由原仓维护，使用前核对许可、依赖与授权。Catalog 中的默认分支链接用于定位，并非不可变的版本锁定。

## 如何新增

在 [skills.yml](skills.yml) 的 `repos:` 列表追加公开的目标仓库。Action 读取主 `SKILL.md` 的真实名称并重新生成 README。只收录明确列出的仓库，不会自动将依赖目录视为独立技能。
"""


CATALOG_PATH = "plugins/project-skill-finder/skills/project-skill-finder/references/catalog.json"


def build_catalog(owner, entries):
    items = []
    seen = set()
    for repo, name, path, desc, branch in entries:
        identity = (repo, path)
        if identity in seen:
            raise ValueError(f"duplicate skill path: {repo}/{path}")
        seen.add(identity)
        base = f"https://github.com/{owner}/{repo}"
        items.append({
            "name": name,
            "repository": f"{owner}/{repo}",
            "source_ref": branch,
            "skill_path": path,
            "preview_url": f"{base}/blob/{quote(branch, safe='')}/{quote(path)}",
            "install_docs_url": f"{base}#readme",
            "use_cases": desc,
        })
    return json.dumps({
        "catalog_version": 1,
        "kind": "discovery-only",
        "items": items,
    }, ensure_ascii=False, indent=2) + "\n"


def main():
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    owner, repos = load_config(root)
    if not repos:
        sys.exit("skills.yml 中没有可扫描的仓库")
    entries = []
    for repo in repos:
        try:
            meta = api_get(f"{API}/repos/{owner}/{repo}")
            branch = meta.get("default_branch", "main")
            paths = primary_skill_paths(scan_skill_dirs(owner, repo, branch))
            if not paths:
                raise ValueError("no primary SKILL.md found")
            for path in paths:
                name = read_skill_name(owner, repo, branch, path)
                desc = TASK_SUMMARIES.get(name) or readme_first_line(owner, repo, branch)
                entries.append((repo, name, path, desc, branch))
        except Exception as exc:
            # Keep the previous index intact rather than silently dropping a
            # selected repository on a transient public API error.
            sys.exit(f"cannot refresh {repo}: {exc}")
    if not entries:
        sys.exit("未发现任何 skill")
    readme = build_readme(owner, entries)
    catalog = build_catalog(owner, entries)
    target = os.path.join(root, "README.md")
    with open(target, "w", encoding="utf-8") as f:
        f.write(readme)
    with open(os.path.join(root, CATALOG_PATH), "w", encoding="utf-8") as f:
        f.write(catalog)
    print(f"generated {target} and {CATALOG_PATH} ({len(entries)} skills)")


if __name__ == "__main__":
    main()
