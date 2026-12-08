"""List chapters and their environments as JSON for the CI matrices.

    python3 scripts/ci/list_chapters.py            every chapter: [{"notebook", "env"}]
    python3 scripts/ci/list_chapters.py --changed  chapters in folders touched by the paths on stdin
    python3 scripts/ci/list_chapters.py --envs     every environment file: ["path.yml"]

A chapter is a notebook in a section folder of jupyter-book/. Its environment is
<notebook>.yml next to it, or else <section>.yml for the whole folder.
"""

import json
import sys
from pathlib import Path

BOOK = Path("jupyter-book")
# ponytail: the template chapter loads a placeholder lamin instance, so CI skips it.
SKIP_DIRS = {"_build", "_static", "_templates", "template"}


def chapters(book: Path = BOOK) -> list[dict[str, str]]:
    out = []
    for nb in sorted(book.glob("*/*.ipynb")):
        if nb.parent.name in SKIP_DIRS:
            continue
        env = nb.with_suffix(".yml")
        if not env.is_file():
            env = nb.parent / f"{nb.parent.name}.yml"
        if env.is_file():
            out.append({"notebook": str(nb), "env": str(env)})
    return out


def changed(paths: list[str], book: Path = BOOK) -> list[dict[str, str]]:
    # ponytail: any change in a section folder reruns all its chapters; per-file mapping if sections get slow.
    dirs = {str(Path(p).parent) for p in paths if Path(p).parent.parent == book}
    return [c for c in chapters(book) if str(Path(c["notebook"]).parent) in dirs]


def envs(book: Path = BOOK) -> list[str]:
    return sorted({c["env"] for c in chapters(book)})


def demo() -> None:
    import tempfile

    with tempfile.TemporaryDirectory() as d:
        book = Path(d) / "jupyter-book"
        for f in [
            "qc/qc.ipynb",
            "qc/qc.yml",
            "norm/a.ipynb",
            "norm/b.ipynb",
            "norm/norm.yml",
            "norm/b.yml",
            "template/template.ipynb",
            "template/template.yml",
            "noenv/x.ipynb",
        ]:
            (book / f).parent.mkdir(parents=True, exist_ok=True)
            (book / f).touch()
        nbs = {Path(c["notebook"]).name: Path(c["env"]).name for c in chapters(book)}
        assert nbs == {
            "a.ipynb": "norm.yml",
            "b.ipynb": "b.yml",
            "qc.ipynb": "qc.yml",
        }, nbs
        hit = changed([str(book / "norm/norm.yml"), "README.md"], book)
        assert [Path(c["notebook"]).name for c in hit] == ["a.ipynb", "b.ipynb"], hit
        assert len(envs(book)) == 3
    print("ok")


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else ""
    if arg == "--demo":
        demo()
    elif arg == "--changed":
        print(json.dumps(changed(sys.stdin.read().split())))
    elif arg == "--envs":
        print(json.dumps(envs()))
    else:
        print(json.dumps(chapters()))
