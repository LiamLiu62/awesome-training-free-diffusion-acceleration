#!/usr/bin/env python3
"""Generate README.md and bibtex/<key>.bib files from data/papers.json.

Standard-library only, so contributors can run:
    python3 scripts/generate_readme.py
"""

from __future__ import annotations

import json
import os
import re
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "papers.json"
BIB_DIR = ROOT / "bibtex"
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
    website_url = (paper.get("website_url") or "").strip()
    code_url = (paper.get("code_url") or "").strip()
    key = paper["key"]

    if arxiv_id:
        aid_esc = shields_escape(arxiv_id)
        badges.append(
            f"[![arXiv](https://img.shields.io/badge/arXiv-{aid_esc}-b31b1b.svg)](https://arxiv.org/abs/{arxiv_id})"
        )
    elif paper_url:
        badges.append(
            f"[![Paper](https://img.shields.io/badge/Paper-Link-b31b1b.svg)]({paper_url})"
        )

    if website_url:
        badges.append(
            f"[![Website](https://img.shields.io/badge/Website-Link-1f5f4a.svg)]({website_url})"
        )

    if code_url:
        badges.append(
            f"[![Code](https://img.shields.io/badge/Code-GitHub-2e8b57.svg)]({code_url})"
        )

    badges.append(
        f"[![BibTeX](https://img.shields.io/badge/BibTeX-Link-808080.svg)](bibtex/{key}.bib)"
    )
    return " ".join(badges)


def format_paper_bullet(paper: dict) -> str:
    short_name = (paper.get("short_name") or "").strip()
    title = paper["title"].strip()
    year = str(paper.get("year") or "").strip()
    badges = format_badges(paper)

    if short_name:
        return f'- **{short_name}** ({year}), *"{title}"*. {badges}'
    return f'- **{title}** ({year}). {badges}'


def main() -> None:
    with DATA_PATH.open("r", encoding="utf-8") as f:
        db = json.load(f)

    categories: list[str] = db["categories"]
    papers: list[dict] = db["papers"]
    meta = db.get("metadata", {})
    repo_title = meta.get("title", "Awesome Training-Free Diffusion Acceleration")

    BIB_DIR.mkdir(parents=True, exist_ok=True)
    for old_bib in BIB_DIR.glob("*.bib"):
        old_bib.unlink()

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
    counts = Counter()
    for p in papers_sorted:
        cat = p["category"]
        if cat not in by_cat:
            raise ValueError(f"Unknown category {cat!r} for paper {p.get('key')}")
        by_cat[cat].append(p)
        counts[cat] += 1

        bib_text = (p.get("bibtex") or "").strip()
        if not bib_text:
            raise ValueError(f"Missing bibtex for paper {p.get('key')}")
        bib_path = BIB_DIR / f"{p['key']}.bib"
        bib_path.write_text(bib_text + "\n", encoding="utf-8")

    total = len(papers_sorted)
    lines: list[str] = [
        '<div align="center">',
        "",
        f"# {repo_title}",
        "",
        "Companion literature repository for ***Training-Free Inference Acceleration for Diffusion Models: Methods, Trade-Offs, and Beyond***.",
        "",
        "[![Awesome](https://awesome.re/badge.svg)](https://awesome.re)",
        f"[![Papers](https://img.shields.io/badge/Papers-{total}-blue.svg)](#contents)",
        "[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)",
        "[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)",
        "",
        "</div>",
        "",
        "This continuously maintained repository curates **"
        f"{total}** verified **training-free** inference acceleration papers across continuous diffusion and flow-matching models (zero backpropagation, frozen backbone parameters), covering image, video, audio, 3D, joint audio-video, and world-model generation.",
        "",
        "## Contents",
        "",
        "| Category | Papers |",
        "| :--- | :---: |",
    ]

    for cat in categories:
        anchor = slugify_anchor(cat)
        lines.append(f"| [{cat}](#{anchor}) | {counts[cat]} |")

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
        "Contributions are welcome! To add a new paper or update a project/code link, please edit [`data/papers.json`](data/papers.json) and run:",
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
    print(f"Generated README.md ({total} papers across {len(categories)} categories) and {total} .bib files.")


if __name__ == "__main__":
    main()
