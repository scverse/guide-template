"""Write the table of contents of the PDF export (run from the guide root).

MyST treats the first entry of a table of contents as the project root and leaves it out of every multi-page export, so the PDF built from the book's table of contents has no preamble.
This writes the same table of contents in the Jupyter Book v1 format with the preamble as both the root and the first chapter.
"""

from pathlib import Path

import yaml


def to_chapters(entries: list[dict]) -> list[dict]:
    """myst.yml toc entries as Jupyter Book v1 chapters, with paths relative to _build/."""
    chapters = []
    for entry in entries:
        chapter = {k: v for k, v in entry.items() if k != "children"}
        if "file" in chapter:
            chapter["file"] = "../" + chapter["file"]
        if entry.get("children"):
            chapter["sections"] = to_chapters(entry["children"])
        chapters.append(chapter)
    return chapters


toc = to_chapters(yaml.safe_load(Path("jupyter-book/myst.yml").read_text())["project"]["toc"])
out = Path("jupyter-book/_build/pdf_toc.yml")
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(yaml.safe_dump({"format": "jb-book", "root": toc[0]["file"], "chapters": toc}, sort_keys=False))
