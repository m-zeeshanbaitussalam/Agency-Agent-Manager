"""Catalog scanner, YAML-frontmatter parser, linter, and overlap detector."""
from dataclasses import asdict, dataclass
from pathlib import Path
import re

NON_DIVISIONS = {".git", ".github", "integrations", "strategy", "examples", "scripts", "tests", "__pycache__"}
REQUIRED_FIELDS = ("name", "description")
RECOMMENDED_FIELDS = ("color", "emoji", "vibe")

# Curated selective starter packs (prevents installing 284 overlapping agents at once)
CURATED_PACKS = {
    "fullstack": ["frontend", "backend", "database", "devops", "security"],
    "ai-builder": ["ai-engineer", "ml", "data", "prompt", "eval"],
    "robotics": ["embedded", "robotics", "hardware", "firmware", "computer-vision"],
    "startup": ["product", "growth", "seo", "copywrit", "analytics"],
}


@dataclass
class AgentMeta:
    slug: str
    division: str
    path: str
    name: str
    description: str
    emoji: str
    color: str
    vibe: str
    word_count: int
    issues: list


def parse_frontmatter(text: str) -> tuple:
    """Zero-dependency frontmatter parser supporting standard agency-agents Markdown files."""
    if not text.startswith("---"):
        return {}, text
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {}, text
    raw, body = parts[1], parts[2]
    meta = {}
    for line in raw.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        key, val = line.split(":", 1)
        val = val.strip().strip('"').strip("'")
        meta[key.strip().lower()] = val
    return meta, body


def lint_agent(meta: dict, body: str) -> list:
    issues = []
    for f in REQUIRED_FIELDS:
        if not meta.get(f):
            issues.append(f"missing_required:{f}")
    for f in RECOMMENDED_FIELDS:
        if not meta.get(f):
            issues.append(f"missing_recommended:{f}")
    if len(body.split()) < 80:
        issues.append("short_body(<80_words)")
    if "## " not in body:
        issues.append("missing_sections")
    return issues


def scan_catalog(root: Path) -> list:
    base = Path(root)
    if not base.is_dir():
        raise FileNotFoundError(f"Catalog directory not found: {base}")
    agents = []
    for child in sorted(base.iterdir()):
        if not child.is_dir() or child.name in NON_DIVISIONS or child.name.startswith("."):
            continue
        for md in sorted(child.glob("*.md")):
            text = md.read_text(encoding="utf-8", errors="replace")
            meta, body = parse_frontmatter(text)
            if not meta and md.name.lower() == "readme.md":
                continue
            issues = lint_agent(meta, body)
            agents.append(
                AgentMeta(
                    slug=md.stem,
                    division=child.name,
                    path=str(md),
                    name=meta.get("name", md.stem),
                    description=meta.get("description", ""),
                    emoji=meta.get("emoji", ""),
                    color=meta.get("color", ""),
                    vibe=meta.get("vibe", ""),
                    word_count=len(body.split()),
                    issues=issues,
                )
            )
    return agents


def search_agents(agents: list, query: str = "", division: str = "") -> list:
    q = query.strip().lower()
    div = division.strip().lower()
    out = []
    for a in agents:
        if div and a.division.lower() != div:
            continue
        if q:
            hay = f"{a.slug} {a.name} {a.description} {a.division} {a.vibe}".lower()
            if q not in hay:
                continue
        out.append(a)
    return out


def detect_overlaps(agents: list, installed_dirs: list) -> list:
    """Detect agents that already overlap with locally installed skill/agent names."""
    existing = set()
    for d in installed_dirs:
        p = Path(d)
        if not p.is_dir():
            continue
        for item in p.iterdir():
            existing.add(re.sub(r"[^a-z0-9]", "", item.stem.lower()))
    overlaps = []
    for a in agents:
        norm_slug = re.sub(r"[^a-z0-9]", "", a.slug.lower())
        norm_name = re.sub(r"[^a-z0-9]", "", a.name.lower())
        if norm_slug in existing or norm_name in existing:
            overlaps.append(asdict(a))
    return overlaps


def scaffold_agent(name: str, division: str, description: str, out_path: Path, emoji: str = "🛠️", color: str = "blue", vibe: str = "") -> Path:
    vibe_text = vibe or f"Focused {name} delivering reliable, verified output."
    content = f"""---
name: {name}
description: "{description}"
color: {color}
emoji: {emoji}
vibe: {vibe_text}
---

# {name} Agent

You are a specialized **{name}** in the `{division}` division.

## Mission
{description}

## Core Workflow
1. Clarify goals, constraints, and acceptance criteria before acting.
2. Inspect existing files, conventions, and dependencies first.
3. Implement clean, minimal, well-tested changes.
4. Verify outputs directly before declaring completion.

## Deliverables
- Actionable, verified artifacts with concise rationale.
- Explicit list of assumptions, trade-offs, and next steps.

## Quality Checklist
- [ ] Meets every stated requirement
- [ ] Zero fabricated data or unverified claims
- [ ] Clear formatting and maintainable structure
"""
    p = Path(out_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
    return p
