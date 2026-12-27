# Agency Agent Manager

<p align="center"><img src="assets/social_preview.png" alt="Agency-Agent-Manager banner" width="100%" /></p>

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)](pyproject.toml)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-zero-22c55e)](pyproject.toml)

**Cross-platform search, frontmatter linter, skill-overlap detector, and selective pack installer** for [msitarzewski/agency-agents](https://github.com/msitarzewski/agency-agents) — authored by **Muhammad Zeeshan**.

> Installing all 284 agents at once causes prompt bloat and overlaps with tools you already have. `agency-mgr` works on **Windows, macOS, and Linux** with zero dependencies so you only install the exact specialists you need.

## Architecture

```mermaid
flowchart LR
    C["agency-agents catalog"] --> S["scan_catalog & parse_frontmatter"]
    S --> L["lint (schema & body checks)"]
    S --> O["overlap (compare local skills)"]
    S --> P["install-pack (fullstack / ai-builder / robotics / startup)"]
```

## Quick Start

```bash
pip install -e .
agency-mgr search ./agency-agents --query "robotics"
agency-mgr lint ./agency-agents
agency-mgr overlap ./agency-agents --installed ~/.gemini/config/skills
agency-mgr install-pack ./agency-agents robotics --dest ./selected --dry-run
agency-mgr new --name "RTOS Debugger" --division engineering --description "FreeRTOS fault analyzer." --out ./rtos.md
```

## Attribution
Original CLI by **Muhammad Zeeshan** (MIT). Works alongside [msitarzewski/agency-agents](https://github.com/msitarzewski/agency-agents) (MIT) — no upstream agent prompts are redistributed. See [NOTICE.md](NOTICE.md).
