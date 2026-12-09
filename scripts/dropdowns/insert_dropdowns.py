"""Write a generated block under each chapter's title: reviewers, key takeaways, environment and data dropdowns.

Run from the guide root (`make dropdown`). The block ends at <!-- END DROPDOWNS --> and is rewritten
on every run, so don't commit it. A notebook gets the environment dropdown when it has an environment
file and the data dropdown when its code uses lamindb.
"""

import json
import re
from pathlib import Path

import yaml

BOOK = Path("jupyter-book")
ANCHOR = "<!-- END DROPDOWNS -->\n"
HERE = Path(__file__).parent
ENV, LAMIN = ((HERE / f).read_text() for f in ("env_setup.md", "lamin_setup.md"))
# A key takeaway card is itself a link, and a link nested in it breaks hydration of the whole page.
LINK = re.compile(r"\{(?:cite[a-z:]*|term|ref|doc|download|numref|eq)\}`|\]\(|\]\[|://|@\w")
CONTRIBUTORS = yaml.safe_load((BOOK / "myst.yml").read_text())["project"].get("contributors", [])
NAMES = {c["id"]: c.get("name", c["id"]) for c in CONTRIBUTORS}


def html_id(label: str) -> str:
    """The id MyST gives a label (myst-common createHtmlId)."""
    s = re.sub(r"^(?=[0-9-])", "id-", re.sub(r"[^a-z0-9-]", "-", label.lower()))
    return re.sub(r"-+", "-", s).strip("-")


def frontmatter(lines: list[str]) -> tuple[int, dict]:
    """The line after a leading --- block, and the block's YAML."""
    if lines and lines[0].strip() == "---":
        end = next((i for i, line in enumerate(lines[1:], 1) if line.strip() == "---"), 0)
        if end:
            return end + 1, yaml.safe_load("".join(lines[1:end])) or {}
    return 0, {}


def takeaways(page: Path) -> str:
    path = page.with_name(f"{page.stem}_keytakeaways.txt")
    if not path.is_file():
        return ""
    cards = {}
    for block in re.split(r"\n\s*\n", path.read_text(encoding="utf-8-sig").strip()):
        head, *lines = [line.strip() for line in block.strip().splitlines()]
        number, _, label = head.partition(":")
        if any(LINK.search(line) for line in lines):
            raise ValueError(f"{path}: key takeaway {number} contains a link, citation or cross reference")
        link = html_id(label or f"{page.parent.name}-{page.stem}-key-takeaway-{number}")
        cards[int(number)] = f":::{{card}}\n:link: #{link}\n" + "\n".join(lines) + "\n:::\n\n"
    return "```{dropdown} Key takeaways\n:open:\n\n" + "".join(cards[k] for k in sorted(cards)) + "```\n"


def generated(page: Path, fm: dict, code: str) -> str:
    out = ""
    if fm.get("reviewers"):
        names = ", ".join(NAMES.get(r, r) if isinstance(r, str) else r.get("name", "") for r in fm["reviewers"])
        out += f":::{{div}}\n:class: guide-reviewers\nReviewed by {names}\n:::\n"
    out += takeaways(page)
    if page.suffix == ".ipynb":
        envs = [page.with_suffix(".yml"), page.parent / f"{page.parent.name}.yml"]
        env = next((e for e in envs if e.is_file()), None)
        out += ENV.replace("?yml_file_path?", env.name) if env else ""
        out += LAMIN if "lamindb" in code else ""
    return out


def insert(lines: list[str], block: str) -> list[str] | None:
    """The lines with the block after the title, or None if they have no title."""
    start, _ = frontmatter(lines)
    title = next((i for i in range(start, len(lines)) if lines[i].startswith("# ")), None)
    if title is None:
        return None
    rest = lines[title + 1 :]
    end = next((i for i, line in enumerate(rest) if line.strip() == ANCHOR.strip()), None)
    if end is None and not block:
        return lines
    head = [*lines[:title], lines[title].rstrip("\n") + "\n"]
    return [*head, block, ANCHOR, *(rest if end is None else rest[end + 1 :])]


for section in sorted(p for p in BOOK.iterdir() if p.is_dir() and not p.name.startswith("_")):
    for nb in sorted(section.glob("*.ipynb")):
        data = json.loads(nb.read_text(encoding="utf-8"))
        cells = [(c, "".join(c["source"])) for c in data["cells"]]
        markdown = [(c, text) for c, text in cells[:5] if c["cell_type"] == "markdown"]
        first, first_text = cells[0] if cells else ({}, "")
        fm = frontmatter(first_text.splitlines(keepends=True))[1] if first.get("cell_type") == "markdown" else {}
        code = "".join(text for c, text in cells if c["cell_type"] == "code")
        block = generated(nb, fm, code)
        for cell, text in markdown:
            new = insert(text.splitlines(keepends=True), block)
            if new is not None:
                if "".join(new) != text:
                    cell["source"] = new
                    nb.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
                break
    for page in sorted(section.glob("*.md")):
        text = page.read_text(encoding="utf-8")
        lines = text.splitlines(keepends=True)
        new = insert(lines, generated(page, frontmatter(lines)[1], ""))
        if new and "".join(new) != text:
            page.write_text("".join(new), encoding="utf-8")
