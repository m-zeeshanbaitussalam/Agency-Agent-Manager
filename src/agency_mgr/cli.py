"""Cross-platform CLI for Agency Agent Manager."""
import argparse
from dataclasses import asdict
import json
from pathlib import Path
import shutil

from .catalog import CURATED_PACKS, detect_overlaps, scaffold_agent, scan_catalog, search_agents


def main(argv=None):
    parser = argparse.ArgumentParser(description="Search, lint, deduplicate, and selectively install AI agent personas.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_search = sub.add_parser("search", help="Search agents in a local agency-agents clone.")
    p_search.add_argument("catalog", type=Path)
    p_search.add_argument("--query", "-q", default="")
    p_search.add_argument("--division", "-d", default="")

    p_lint = sub.add_parser("lint", help="Validate frontmatter and structure of all agents.")
    p_lint.add_argument("catalog", type=Path)

    p_overlap = sub.add_parser("overlap", help="Find agents that overlap with already installed skills/agents.")
    p_overlap.add_argument("catalog", type=Path)
    p_overlap.add_argument("--installed", nargs="+", required=True)

    p_pack = sub.add_parser("install-pack", help="Copy a curated selective pack instead of all 284 agents.")
    p_pack.add_argument("catalog", type=Path)
    p_pack.add_argument("pack", choices=sorted(CURATED_PACKS))
    p_pack.add_argument("--dest", type=Path, required=True)
    p_pack.add_argument("--dry-run", action="store_true")

    p_new = sub.add_parser("new", help="Scaffold a new lint-clean custom agent Markdown file.")
    p_new.add_argument("--name", required=True)
    p_new.add_argument("--division", default="engineering")
    p_new.add_argument("--description", required=True)
    p_new.add_argument("--out", type=Path, required=True)

    args = parser.parse_args(argv)
    if args.cmd == "search":
        agents = search_agents(scan_catalog(args.catalog), args.query, args.division)
        print(json.dumps([asdict(a) for a in agents], indent=2))
    elif args.cmd == "lint":
        agents = scan_catalog(args.catalog)
        flagged = [asdict(a) for a in agents if a.issues]
        print(json.dumps({"total": len(agents), "valid": len(agents) - len(flagged), "flagged": flagged}, indent=2))
    elif args.cmd == "overlap":
        agents = scan_catalog(args.catalog)
        print(json.dumps(detect_overlaps(agents, args.installed), indent=2))
    elif args.cmd == "install-pack":
        agents = scan_catalog(args.catalog)
        keys = CURATED_PACKS[args.pack]
        chosen = [a for a in agents if any(k in f"{a.slug} {a.name} {a.description}".lower() for k in keys)]
        copied = []
        if not args.dry_run:
            args.dest.mkdir(parents=True, exist_ok=True)
        for a in chosen:
            dst = args.dest / f"{a.slug}.md"
            if not args.dry_run:
                shutil.copy2(a.path, dst)
            copied.append(str(dst))
        print(json.dumps({"pack": args.pack, "count": len(copied), "dry_run": args.dry_run, "files": copied}, indent=2))
    elif args.cmd == "new":
        p = scaffold_agent(args.name, args.division, args.description, args.out)
        print(f"Created {p}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
