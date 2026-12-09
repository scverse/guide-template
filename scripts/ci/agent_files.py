"""Write agent-readable files next to the built site.

    python3 scripts/ci/agent_files.py <html_dir> <book_dir> <site_url>
    python3 scripts/ci/agent_files.py --demo

Reads MyST's resolved page data (<page>.json, with figures, cross-references and
citations already resolved) and writes, next to the HTML:

- <page>.md for every page: the content as Markdown, with breadcrumbs, links to the
  pages below it and previous/next links, all pointing to other .md files.
- llms.txt: the entry point, listing every page by part with a one-line summary.
- llms-full.txt: every page in one file.
- recommendations.json: every chapter's <chapter>_recommendations.yml, in reading order.

Every figure becomes an image link with its description (the figure's alt text) and
caption, as a screen reader would get it. A figure or image output without a
description of at least MIN_ALT_WORDS words fails the build.
"""

import html
import json
import posixpath
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

import yaml

MIN_ALT_WORDS = 5
SKIP_INCLUDES = (
    "_static/default_text"  # boilerplate setup instructions in the HTML dropdowns
)


class Page:
    def __init__(self, url: str, data: dict, site: str, md_url):
        self.url, self.data, self.site, self.md_url = url, data, site, md_url
        self.location = data.get("location", "/").lstrip("/")
        self.missing_alt: list[str] = []
        self.figures = 0

    # inline -----------------------------------------------------------------
    def inline(self, nodes) -> str:
        return "".join(self.inline_node(n) for n in nodes or [])

    def inline_node(self, n: dict) -> str:
        t = n.get("type")
        kids = n.get("children")
        if t == "text":
            return n["value"]
        if t == "strong":
            return f"**{self.inline(kids)}**"
        if t == "emphasis":
            return f"*{self.inline(kids)}*"
        if t == "inlineCode":
            return f"`{n['value']}`"
        if t == "inlineMath":
            return f"${n['value']}$"
        if t == "break":
            return "\n"
        if t == "link":
            return f"[{self.inline(kids)}]({self.href(n['url'])})"
        if t == "crossReference":
            text = self.inline(kids) or n.get("label", "")
            url = n.get("url")
            if not url or url == self.url:  # same page: the text is enough
                return text
            return f"[{text}]({self.href(url)})"
        if t == "citeGroup":
            return "[" + "; ".join(self.inline(c.get("children")) for c in kids) + "]"
        if t == "cite":
            return f"[{self.inline(kids)}]"
        if t == "image":
            return self.image(n)
        if t == "captionNumber":
            return ""
        return self.inline(kids)

    def href(self, url: str) -> str:
        """Links to pages of this book point to their .md version."""
        if url.startswith("#") or "://" in url or url.startswith("mailto:"):
            return url
        path, _, anchor = url.partition("#")
        if not path.startswith("/"):  # a source file, relative to this page's source
            source = posixpath.normpath(
                posixpath.join(posixpath.dirname(self.location), path)
            )
            return self.md_url(source) or f"{self.site}/{source}"
        return self.md_url(path) or self.asset(path)

    def site_origin(self) -> str:
        p = urlparse(self.site)
        return f"{p.scheme}://{p.netloc}"

    def asset(self, url: str) -> str:
        if "://" in url:
            return url
        base = urlparse(self.site).path.rstrip("/")
        return self.site_origin() + (url if url.startswith(base + "/") else base + url)

    def image(self, n: dict, label: str = "") -> str:
        alt = (n.get("alt") or "").strip()
        if len(alt.split()) < MIN_ALT_WORDS:
            self.missing_alt.append(
                label or n.get("urlSource") or n.get("url", "image")
            )
        return (
            f"![{alt or 'Image without a description'}]({self.asset(n.get('url', ''))})"
        )

    # blocks -----------------------------------------------------------------
    def blocks(self, nodes, indent: str = "") -> str:
        text = ""
        prev_card = False
        for n in nodes or []:
            b = self.block(n)
            if not (b and b.strip()):
                continue
            card = n.get("type") == "card"
            text += ("\n" if card and prev_card else "\n\n" if text else "") + b
            prev_card = card
        return (
            "\n".join(indent + line if line else line for line in text.split("\n"))
            if indent
            else text
        )

    def block(self, n: dict) -> str:
        t = n.get("type")
        kids = n.get("children")
        if t in ("comment", "captionNumber", "mystTarget"):
            return ""
        if t == "heading":
            return "#" * n.get("depth", 2) + " " + self.inline(kids)
        if t == "paragraph":
            return self.inline(kids)
        if t == "code":
            return f"```{n.get('lang') or ''}\n{n['value']}\n```"
        if t == "math":
            return f"$$\n{n['value']}\n$$"
        if t == "thematicBreak":
            return "---"
        if t == "blockquote":
            return self.quote(self.blocks(kids))
        if t == "list":
            items = []
            for i, item in enumerate(kids or []):
                marker = f"{n.get('start', 1) + i}." if n.get("ordered") else "-"
                body = self.blocks(
                    item.get("children"), indent=" " * (len(marker) + 1)
                ).lstrip()
                items.append(f"{marker} {body}")
            return "\n".join(items)
        if t == "table":
            rows = [
                [
                    self.inline(c.get("children")).replace("|", "\\|")
                    for c in r.get("children", [])
                ]
                for r in kids
            ]
            if not rows:
                return ""
            head = "| " + " | ".join(rows[0]) + " |\n|" + " --- |" * len(rows[0])
            return head + "".join("\n| " + " | ".join(r) + " |" for r in rows[1:])
        if t == "admonition":
            title_node = next(
                (c for c in kids if c.get("type") == "admonitionTitle"), None
            )
            kind = (n.get("kind") or "note").capitalize()
            title = self.inline(title_node.get("children")) if title_node else ""
            head = (
                f"**{kind}: {title}**"
                if title and title.lower() != kind.lower()
                else f"**{kind}**"
            )
            body = self.blocks([c for c in kids if c is not title_node])
            return self.quote(f"{head}\n\n{body}")
        if t == "details":
            summary = next((c for c in kids if c.get("type") == "summary"), None)
            body = self.blocks([c for c in kids if c is not summary])
            if not body.strip():
                return ""
            return (
                f"**{self.inline(summary.get('children'))}**\n\n{body}"
                if summary
                else body
            )
        if t == "include":
            return "" if SKIP_INCLUDES in n.get("file", "") else self.blocks(kids)
        if t == "card":
            title = next((c for c in kids if c.get("type") == "cardTitle"), None)
            text = self.blocks([c for c in kids if c is not title]).strip()
            name = self.inline(title.get("children")) if title else ""
            line = f"**{name}**: {text}" if name else text
            if n.get("url") and not n["url"].startswith("#"):
                line += f" ({self.href(n['url'])})"
            return f"- {line}"
        if t == "tabItem":
            body = self.blocks(kids)
            return f"**{n.get('title', '')}**\n\n{body}" if body.strip() else ""
        if t == "container" and n.get("kind") == "figure":
            return self.figure(n)
        if t == "image":
            self.figures += 1
            return self.image(n)
        if t == "definitionList":
            terms = []
            for c in kids:
                if c.get("type") == "definitionTerm":
                    terms.append(f"**{self.inline(c.get('children'))}**")
                else:
                    terms.append(": " + self.blocks(c.get("children")))
            return "\n".join(terms)
        if t == "output":
            return self.output(n)
        # root, block, outputs, grid, div, tabSet, glossary and anything new: keep the content
        return self.blocks(kids)

    def figure(self, n: dict) -> str:
        self.figures += 1
        kids = n.get("children") or []
        number = n.get("enumerator")
        label = f"Figure {number}" if number else "Figure"
        caption = next(
            (c for c in kids if c.get("type") in ("caption", "legend")), None
        )
        cap = self.blocks(caption.get("children")) if caption else ""
        parts = [f"**{label}.**"]
        for c in kids:
            if c.get("type") == "image":
                alt = (c.get("alt") or "").strip()
                link = self.image(c, label)
                parts.append(
                    link.replace(f"![{alt}]", f"![{label}]", 1) if alt else link
                )
                parts.append(
                    f"Image description: {alt}"
                    if alt
                    else "Image description: missing."
                )
            elif c is not caption:
                parts.append(self.block(c))
        if cap:
            parts.append(f"Caption: {cap}")
        return "\n\n".join(p for p in parts if p)

    def output(self, n: dict) -> str:
        jd = n.get("jupyter_data") or {}
        if jd.get("output_type") == "stream":
            return f"```text\n{jd.get('text', '').strip()}\n```"
        data = jd.get("data") or {}
        for mime, val in data.items():
            if mime.startswith("image/"):
                self.figures += 1
                url = val.get("path") or val.get("url") or ""
                return self.image(
                    {"url": url, "alt": (jd.get("metadata") or {}).get("alt", "")},
                    "image output",
                )
        text = (data.get("text/plain") or {}).get("content", "")
        return f"```text\n{text.strip()}\n```" if text.strip() else ""

    def quote(self, text: str) -> str:
        return "\n".join("> " + line if line else ">" for line in text.split("\n"))

    def references(self) -> str:
        cites = (self.data.get("references") or {}).get("cite") or {}
        items = []
        for key in cites.get("order", []):
            entry = cites["data"].get(key, {})
            text = html.unescape(re.sub(r"<[^>]+>", "", entry.get("html", key)))
            items.append(f"{entry.get('enumerator', len(items) + 1)}. {text}")
        return "## References\n\n" + "\n".join(items) if items else ""


def toc_entries(toc, out=None, part=None):
    """Flatten myst.yml's toc into (file or None, title, part) in reading order."""
    out = [] if out is None else out
    for e in toc:
        if "file" in e:
            out.append((e["file"], e.get("title"), part))
            if e.get("children"):
                toc_entries(e["children"], out, e["file"])
        elif e.get("children"):
            out.append((None, e.get("title"), part))
            toc_entries(e["children"], out, e.get("title"))
    return out


def main(html_dir: Path, book_dir: Path, site_url: str) -> int:
    site = site_url.rstrip("/")
    config = yaml.safe_load((book_dir / "myst.yml").read_text())["project"]
    book = config.get("title", "")
    xref = json.loads((html_dir / "myst.xref.json").read_text())

    pages = {}  # source file (relative to book_dir) -> (url, data)
    for ref in xref["references"]:
        if ref.get("kind") == "page":
            data = json.loads((html_dir / ref["data"].lstrip("/")).read_text())
            pages[data["location"].lstrip("/")] = (ref["url"], data)
    url_to_md = {
        url: f"{site}/" + ("index.md" if url == "/" else url.strip("/") + ".md")
        for url, _ in pages.values()
    }

    file_to_md = {f: url_to_md[u] for f, (u, _) in pages.items()}

    def md_url(path: str):
        """.md URL for a page URL (/a/b) or a source file (a/b.ipynb)."""
        return url_to_md.get(path.rstrip("/") or "/") or file_to_md.get(path)

    entries = toc_entries(config.get("toc", []))
    parents = {f: p for f, _, p in entries if f}
    titles = {
        f: pages[f][1]["frontmatter"].get("title", t)
        for f, t, _ in entries
        if f in pages
    }

    def describe(f: str) -> str:
        fm = pages[f][1]["frontmatter"]
        return fm.get("description") or ""

    rendered, failures, n_fig, recommendations = [], [], 0, []
    for f, _, _ in entries:
        if f not in pages:
            continue
        url, data = pages[f]
        page = Page(url, data, site, md_url)
        body = page.blocks(data["mdast"].get("children"))
        title = titles[f]
        if not body.lstrip().startswith("# "):
            body = f"# {title}\n\n{body}"

        crumbs = [f"[{book}]({url_to_md['/']})"] if url != "/" else []
        p = parents.get(f)
        while p:
            if p in pages:
                crumbs.insert(1, f"[{titles[p]}]({url_to_md[pages[p][0]]})")
            p = parents.get(p)
        authors = ", ".join(
            a.get("name", "") for a in data["frontmatter"].get("authors", [])
        )
        header = [f"<!-- {site}{'' if url == '/' else url} -->"]
        if crumbs:
            header.append("You are here: " + " › ".join(crumbs) + f" › {title}")
        if authors:
            header.append(f"Authors: {authors}")

        children = [c for c, _, par in entries if par == f and c in pages]
        sections = []
        if children:
            sections.append(
                "## Pages in this section\n\n"
                + "\n".join(
                    f"- [{titles[c]}]({url_to_md[pages[c][0]]})"
                    + (f": {describe(c)}" if describe(c) else "")
                    for c in children
                )
            )
        refs = page.references()
        if refs:
            sections.append(refs)
        nav = (data.get("footer") or {}).get("navigation") or {}
        links = [
            f"{k.capitalize()}: [{v['title']}]({md_url(v['url']) or site + v['url']})"
            for k, v in nav.items()
            if v
        ]
        if links:
            sections.append("\n".join(links))

        md = (
            "\n".join(header)
            + "\n\n"
            + body.strip()
            + ("\n\n" + "\n\n".join(sections) if sections else "")
            + "\n"
        )
        out = html_dir / url_to_md[url][len(site) + 1 :]
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(md)
        # Also <page>/index.md, so a request for <page>/ with Accept: text/markdown can be
        # rewritten to <page>/index.md without regex rules at the CDN.
        if url != "/":
            (html_dir / url.strip("/") / "index.md").write_text(md)
        rendered.append((f, title, url_to_md[url], md))
        failures += [f"{f}: {what}" for what in page.missing_alt]
        n_fig += page.figures

        recs = (book_dir / f).with_name(Path(f).stem + "_recommendations.yml")
        if recs.is_file():
            for rec in yaml.safe_load(recs.read_text()) or []:
                recommendations.append({**rec, "chapter": title, "url": site + url})

    # llms.txt: the entry point, by part, with one line per page
    index = [
        f"# {book}",
        "",
        f"> {config.get('description', '')}",
        "",
        f"Start here: [{titles.get(entries[0][0], book)}]({url_to_md['/']})",
        "",
    ]
    part = object()
    for f, t, par in entries:
        if f == entries[0][0]:
            continue
        if f is None:
            index += ["", f"## {t}", ""]
            part = t
            continue
        if f not in pages:
            continue
        if par is None and part is not None:
            index += ["", f"## {titles[f]}", ""]
            part = None
        index.append(
            f"- [{titles[f]}]({url_to_md[pages[f][0]]})"
            + (f": {describe(f)}" if describe(f) else "")
        )
    index += ["", "## Optional", "", f"- [All pages in one file]({site}/llms-full.txt)"]
    if recommendations:
        index.append(
            f"- [Recommended method per analysis step, with evidence]({site}/recommendations.json)"
        )
    (html_dir / "llms.txt").write_text(
        re.sub(r"\n{3,}", "\n\n", "\n".join(index)) + "\n"
    )
    (html_dir / "llms-full.txt").write_text(
        "\n\n---\n\n".join(md for *_, md in rendered)
    )
    (html_dir / "recommendations.json").write_text(
        json.dumps(
            {"guide": book, "url": site, "recommendations": recommendations}, indent=2
        )
        + "\n"
    )
    print(
        f"wrote {len(rendered)} .md pages ({n_fig} figures), llms.txt, llms-full.txt, {len(recommendations)} recommendations"
    )
    if failures:
        print(
            f"\nFigures need a description of at least {MIN_ALT_WORDS} words (`:alt:` on the figure):"
        )
        print("\n".join(f"  {x}" for x in failures))
        return 1
    return 0


def demo() -> None:
    links = {
        "/b": "https://example.org/guide/b.md",
        "sec/c.ipynb": "https://example.org/guide/sec/c.md",
    }
    page = Page(
        "/a", {"location": "/sec/a.ipynb"}, "https://example.org/guide", links.get
    )
    tree = [
        {
            "type": "heading",
            "depth": 2,
            "children": [{"type": "text", "value": "Methods"}],
        },
        {
            "type": "paragraph",
            "children": [
                {"type": "text", "value": "See "},
                {
                    "type": "crossReference",
                    "url": "/b",
                    "children": [{"type": "text", "value": "B"}],
                },
            ],
        },
        {
            "type": "paragraph",
            "children": [
                {
                    "type": "link",
                    "url": "c.ipynb",
                    "children": [{"type": "text", "value": "C"}],
                }
            ],
        },
        {
            "type": "container",
            "kind": "figure",
            "enumerator": "1",
            "children": [
                {
                    "type": "image",
                    "url": "/_public/f.png",
                    "alt": "Bar chart of cell counts per well, one bar per plate",
                },
                {
                    "type": "caption",
                    "children": [
                        {
                            "type": "paragraph",
                            "children": [{"type": "text", "value": "Counts."}],
                        }
                    ],
                },
            ],
        },
        {"type": "image", "url": "/_public/g.png", "alt": "a plot"},
    ]
    md = page.blocks(tree)
    assert "## Methods" in md and "[B](https://example.org/guide/b.md)" in md, md
    assert "[C](https://example.org/guide/sec/c.md)" in md, md
    assert "![Figure 1](https://example.org/guide/_public/f.png)" in md, md
    assert "Image description: Bar chart" in md and "Caption: Counts." in md, md
    assert page.missing_alt == ["/_public/g.png"], page.missing_alt
    print("ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["--demo"]:
        demo()
    else:
        sys.exit(main(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]))
