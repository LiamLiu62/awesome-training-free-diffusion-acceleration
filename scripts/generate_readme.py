#!/usr/bin/env python3
"""Generate README.md from data/papers.json.

Standard-library only, so contributors can run:
    python3 scripts/generate_readme.py
"""

from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "papers.json"
README_PATH = ROOT / "README.md"


def slugify_anchor(heading: str) -> str:
    s = heading.lower().strip()
    s = re.sub(r"[^a-z0-9\s-]", "", s)
    s = re.sub(r"\s+", "-", s)
    return s


def shields_escape(text: str) -> str:
    return text.replace("-", "--").replace("_", "__").replace(" ", "%20")


def format_badges(paper: dict) -> str:
    badges = []
    arxiv_id = (paper.get("arxiv_id") or "").strip()
    paper_url = (paper.get("paper_url") or "").strip()
    code_url = (paper.get("code_url") or "").strip()

    if arxiv_id:
        aid_esc = shields_escape(arxiv_id)
        badges.append(
            f"[![arXiv](https://img.shields.io/badge/arXiv-{aid_esc}-b31b1b.svg)](https://arxiv.org/abs/{arxiv_id})"
        )
    elif paper_url:
        badges.append(
            f"[![Paper](https://img.shields.io/badge/Paper-Link-b31b1b.svg)]({paper_url})"
        )

    if code_url:
        badges.append(
            f"[![Code](https://img.shields.io/badge/Code-GitHub-2e8b57.svg)]({code_url})"
        )

    return " ".join(badges)


def format_paper_bullet(paper: dict) -> str:
    short_name = (paper.get("short_name") or "").strip()
    title = paper["title"].strip()
    year = str(paper.get("year") or "").strip()
    calib_star = r"\*" if (paper.get("calibration") or "").strip() != "Zero-Calib" else ""
    badges = format_badges(paper)
    suffix = f" {badges}" if badges else ""

    if short_name:
        return f'- **{short_name}{calib_star}** ({year}), *"{title}"*.{suffix}'
    return f'- **{title}{calib_star}** ({year}).{suffix}'


def main() -> None:
    with DATA_PATH.open("r", encoding="utf-8") as f:
        db = json.load(f)

    categories: list[str] = db["categories"]
    papers: list[dict] = db["papers"]
    meta = db.get("metadata", {})
    repo_title = meta.get("title", "Awesome Training-Free Diffusion Acceleration")

    cat_rank = {c: i for i, c in enumerate(categories)}
    papers_sorted = sorted(
        papers,
        key=lambda p: (
            cat_rank.get(p["category"], 999),
            -int(p.get("year") or 0),
            [-int(x) for x in str(p.get("date") or "0-0-0").split("-") if x.isdigit()],
            p["title"].lower(),
        ),
    )

    by_cat: dict[str, list[dict]] = {c: [] for c in categories}
    for p in papers_sorted:
        cat = p["category"]
        if cat not in by_cat:
            raise ValueError(f"Unknown category {cat!r} for paper {p.get('key')}")
        by_cat[cat].append(p)

    lines: list[str] = [
        '<div align="center">',
        "",
        f"# {repo_title}",
        "",
        "Companion repository for ***Training-Free Inference Acceleration for Diffusion Models: Methods, Trade-Offs, and Beyond***.",
        "",
        "[![Awesome](https://awesome.re/badge.svg)](https://awesome.re)",
        "[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)",
        "[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)",
        "",
        "</div>",
        "",
        "A continuously updated collection of training-free inference acceleration papers for diffusion and flow-matching models.",
        "",
        "> `*` denotes methods requiring forward-only calibration or offline profiling prior to deployment (strictly zero backpropagation).",
        "",
        "## Contents",
        "",
    ]

    for cat in categories:
        anchor = slugify_anchor(cat)
        lines.append(f"- [{cat}](#{anchor})")

    lines.append("")

    for cat in categories:
        lines.append(f"## {cat}")
        lines.append("")
        for p in by_cat[cat]:
            lines.append(format_paper_bullet(p))
        lines.append("")

    lines.extend([
        "## Contributing",
        "",
        "Contributions are welcome! To add a new paper or update a GitHub code link, please edit [`data/papers.json`](data/papers.json) and run:",
        "",
        "```bash",
        "python3 scripts/generate_readme.py",
        "```",
        "",
        "See [CONTRIBUTING.md](CONTRIBUTING.md) for inclusion criteria and formatting details.",
        "",
        "## Citation",
        "",
        "If you find this repository helpful, please consider citing our survey:",
        "",
        "```bibtex",
        "@article{liu2026trainingfree,",
        "  title={Training-Free Inference Acceleration for Diffusion Models: Methods, Trade-Offs, and Beyond},",
        "  author={Liu, Liang},",
        "  year={2026}",
        "}",
        "```",
        "",
    ])

    README_PATH.write_text("\n".join(lines), encoding="utf-8")
    print(f"Generated README.md ({len(papers_sorted)} entries across {len(categories)} categories).")


if __name__ == "__main__":
    main()
