"""Write agent-readable files next to the built site.

    python3 scripts/ci/agent_files.py <html_dir> <book_dir> <site_url>
    python3 scripts/ci/agent_files.py --demo

Reads MyST's resolved page data (<page>.json, with figures, cross-references and
citations already resolved) and writes, next to the HTML:

- <page>.md and <page>/index.md for every page: the content as Markdown, with
  breadcrumbs, links to the pages below it and previous/next links, all pointing to
  other .md files. Anything a remove-* cell tag hides on the page is left out.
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
SKIP_INCLUDE = "_static/default_text"  # setup instructions in the HTML dropdowns
INLINE = {
    "text", "strong", "emphasis", "inlineCode", "inlineMath", "break", "link", "crossReference",
    "cite", "citeGroup", "superscript", "subscript", "abbreviation", "delete", "underline",
    "smallcaps", "span", "footnoteReference",
}  # fmt: skip
# `{figure} #label` shows a cell's output. MyST drops that figure's :alt:, so it is read from the source.
EMBED = re.compile(r"^[`:]{3,}\{figure\}[ \t]+#(\S+).*\n((?:[ \t]*:[\w-]+:.*\n)*)", re.M)


def output_image(n: dict) -> dict | None:
    """The image of an output node as {url, alt}, or None."""
    jd = n.get("jupyter_data") or {}
    for mime, val in (jd.get("data") or {}).items():
        if mime.startswith("image/") and isinstance(val, dict):
            alt = (jd.get("metadata") or {}).get("alt", "")
            return {"url": val.get("path") or val.get("url") or "", "alt": alt}
    return None


class Page:
    def __init__(self, url: str, data: dict, site: str, md_url, embed_alts: dict):
        self.url, self.data, self.site, self.md_url = url, data, site, md_url
        self.embed_alts = embed_alts
        self.location = data.get("location", "/").lstrip("/")
        self.missing_alt: list[str] = []
        self.figures = 0

    def inline(self, nodes) -> str:
        return "".join(self.inline_node(n) for n in nodes or [])

    def inline_node(self, n: dict) -> str:
        t = n.get("type")
        kids = n.get("children")
        if t == "text":
            return n["value"].replace("​", "")  # MyST's line-break hints in long URLs
        if t == "strong":
            return f"**{self.inline(kids)}**"
        if t == "emphasis":
            return f"*{self.inline(kids)}*"
        if t in ("superscript", "subscript"):
            return f"<{t[:3]}>{self.inline(kids)}</{t[:3]}>"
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
        if t == "footnoteReference":
            return f"[^{n.get('enumerator') or n.get('identifier')}]"
        if t == "image":
            return self.image(n)
        if t == "captionNumber":
            return ""
        return self.inline(kids)

    def href(self, url: str) -> str:
        """Links to pages of this book point to their .md version."""
        if url.startswith("#") or "://" in url or url.startswith("mailto:"):
            return url
        path = url.split("#")[0]
        if not path.startswith("/"):  # a source file, relative to this page's source
            source = posixpath.normpath(posixpath.join(posixpath.dirname(self.location), path))
            return self.md_url(source) or f"{self.site}/{source}"
        return self.md_url(path) or self.asset(path)

    def asset(self, url: str) -> str:
        if "://" in url:
            return url
        p = urlparse(self.site)
        base = p.path.rstrip("/")
        path = url if url.startswith(base + "/") else base + url
        return f"{p.scheme}://{p.netloc}{path}"

    def image(self, n: dict, label: str = "") -> str:
        """An image link. A figure's image (with a label) also gets its description."""
        auto = (n.get("data") or {}).get("altTextIsAutoGenerated")  # MyST copied the caption
        alt = "" if auto else (n.get("alt") or "").strip()
        if len(alt.split()) < MIN_ALT_WORDS:
            self.missing_alt.append(label or n.get("urlSource") or "image output")
        url = self.asset(n.get("url", ""))
        if label:
            return f"![{label}]({url})\n\nImage description: {alt or 'missing.'}"
        return f"![{alt or 'Image without a description'}]({url})"

    def blocks(self, nodes, indent: str = "") -> str:
        nodes = nodes or []
        if nodes and all(n.get("type") in INLINE for n in nodes):
            text = self.inline(nodes)  # e.g. a definition or a topic title
        else:
            text, prev_card = "", False
            for n in nodes:
                b = self.block(n)
                if not (b and b.strip()):
                    continue
                card = n.get("type") == "card"
                text += ("\n" if card and prev_card else "\n\n" if text else "") + b
                prev_card = card
        if not indent:
            return text
        return "\n".join(indent + line if line else line for line in text.split("\n"))

    def block(self, n: dict) -> str:
        t = n.get("type")
        kids = n.get("children")
        if n.get("visibility") == "remove" or t in ("comment", "captionNumber", "mystTarget"):
            return ""
        if t == "heading":
            return "#" * n.get("depth", 2) + " " + self.inline(kids)
        if t == "paragraph":
            return self.inline(kids)
        if t == "code":
            fence = "`" * max([3] + [len(r) + 1 for r in re.findall("`{3,}", n["value"])])
            return f"{fence}{n.get('lang') or ''}\n{n['value']}\n{fence}"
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
                body = self.blocks(item.get("children"), indent=" " * (len(marker) + 1)).lstrip()
                items.append(f"{marker} {body}")
            return "\n".join(items)
        if t == "table":
            rows = [[self.inline(c.get("children")).replace("|", "\\|") for c in r.get("children", [])] for r in kids]
            if not rows:
                return ""
            head = "| " + " | ".join(rows[0]) + " |\n|" + " --- |" * len(rows[0])
            return head + "".join("\n| " + " | ".join(r) + " |" for r in rows[1:])
        if t == "admonition":
            title_node = next((c for c in kids if c.get("type") == "admonitionTitle"), None)
            kind = (n.get("kind") or "note").capitalize()
            title = self.inline(title_node.get("children")) if title_node else ""
            head = f"**{kind}: {title}**" if title and title.lower() != kind.lower() else f"**{kind}**"
            body = self.blocks([c for c in kids if c is not title_node])
            return self.quote(f"{head}\n\n{body}")
        if t == "details":
            summary = next((c for c in kids if c.get("type") == "summary"), None)
            body = self.blocks([c for c in kids if c is not summary])
            if not body.strip():
                return ""
            return f"**{self.inline(summary.get('children'))}**\n\n{body}" if summary else body
        if t == "include":
            return "" if SKIP_INCLUDE in n.get("file", "") else self.blocks(kids)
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
        if t == "footnoteDefinition":
            label = n.get("enumerator") or n.get("identifier")
            return f"[^{label}]: " + self.blocks(kids)
        if t == "div" and "guide-reviewers" in (n.get("class") or ""):
            return ""  # the header lists the reviewers
        ident = n.get("identifier", "")
        if t == "outputs" and ident.endswith("-outputs") and ident[:-8] in self.embed_alts:
            return ""  # this cell's plot is shown, with its description, in a figure
        if t == "output":
            img = output_image(n)
            if not img:
                return self.output_text(n)
            self.figures += 1
            return self.image(img)
        # root, block, outputs, grid, div, tabSet, glossary and anything new: keep the content
        return self.blocks(kids)

    def figure(self, n: dict) -> str:
        self.figures += 1
        label = f"Figure {n['enumerator']}" if n.get("enumerator") else "Figure"
        embed_alt = self.embed_alts.get((n.get("source") or {}).get("label"))
        parts, caption = [f"**{label}.**"], ""
        for c in n.get("children") or []:
            t = c.get("type")
            if c.get("visibility") == "remove":
                continue
            if t == "image":
                parts.append(self.image(c, label))
            elif t == "outputs":
                for o in c.get("children") or []:
                    img = output_image(o)
                    if img:
                        img["alt"] = embed_alt or img["alt"]
                        parts.append(self.image(img, label))
                    else:
                        parts.append(self.output_text(o))
            elif t in ("caption", "legend"):
                caption = self.blocks(c.get("children"))
            else:
                parts.append(self.block(c))
        if caption:
            parts.append(f"Caption: {caption}")
        return "\n\n".join(p for p in parts if p)

    def output_text(self, n: dict) -> str:
        jd = n.get("jupyter_data") or {}
        if jd.get("output_type") == "stream":
            text = jd.get("text", "")
        else:
            text = ((jd.get("data") or {}).get("text/plain") or {}).get("content", "")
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


def embed_alts(book_dir: Path, files) -> dict[str, str]:
    """The :alt: of every `{figure} #label` in these source files, by label."""
    alts = {}
    for f in files:
        text = (book_dir / f).read_text(encoding="utf-8")
        if f.endswith(".ipynb"):
            cells = json.loads(text)["cells"]
            text = "\n".join("".join(c["source"]) for c in cells if c["cell_type"] == "markdown")
        for label, options in EMBED.findall(text + "\n"):
            alts[label] = next(iter(re.findall(r":alt:[ \t]*(.*)", options)), "").strip()
    return alts


def names(people) -> str:
    return ", ".join(p if isinstance(p, str) else p.get("name", "") for p in people)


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

    def md_path(url: str) -> str:
        return "index.md" if url == "/" else url.strip("/") + ".md"

    url_to_md = {url: f"{site}/{md_path(url)}" for url, _ in pages.values()}
    file_to_md = {f: url_to_md[u] for f, (u, _) in pages.items()}

    def md_url(path: str):
        """.md URL for a page URL (/a/b) or a source file (a/b.ipynb)."""
        return url_to_md.get(path.rstrip("/") or "/") or file_to_md.get(path)

    entries = toc_entries(config.get("toc", []))
    parents = {f: p for f, _, p in entries if f}
    titles = {f: pages[f][1]["frontmatter"].get("title", t) for f, t, _ in entries if f in pages}
    summaries = {f: f": {d}" if (d := data["frontmatter"].get("description")) else "" for f, (_, data) in pages.items()}
    alts = embed_alts(book_dir, pages)

    rendered, failures, n_fig, recommendations = [], [], 0, []
    for f, _, _ in entries:
        if f not in pages:
            continue
        url, data = pages[f]
        fm = data["frontmatter"]
        page = Page(url, data, site, md_url, alts)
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
        header = [f"<!-- {site}{'' if url == '/' else url} -->"]
        if crumbs:
            header.append("You are here: " + " › ".join(crumbs) + f" › {title}")
        if fm.get("authors"):
            header.append(f"Authors: {names(fm['authors'])}")
        if fm.get("reviewers"):
            people = {c.get("id"): c for c in fm.get("contributors", [])}
            header.append(f"Reviewers: {names(people.get(r, r) for r in fm['reviewers'])}")

        children = [c for c, _, par in entries if par == f and c in pages]
        sections = []
        if children:
            sections.append(
                "## Pages in this section\n\n"
                + "\n".join(f"- [{titles[c]}]({url_to_md[pages[c][0]]}){summaries[c]}" for c in children)
            )
        refs = page.references()
        if refs:
            sections.append(refs)
        nav = (data.get("footer") or {}).get("navigation") or {}
        links = [
            f"{k.capitalize()}: [{v['title']}]({md_url(v['url']) or site + v['url']})" for k, v in nav.items() if v
        ]
        if links:
            sections.append("\n".join(links))

        md = "\n".join(header) + "\n\n" + body.strip() + ("\n\n" + "\n\n".join(sections) if sections else "") + "\n"
        out = html_dir / md_path(url)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(md)
        # Also <page>/index.md, so a request for <page>/ with Accept: text/markdown can be
        # rewritten to <page>/index.md without regex rules at the CDN.
        if url != "/":
            (html_dir / url.strip("/") / "index.md").write_text(md)
        rendered.append(md)
        failures += [f"{f}: {what}" for what in page.missing_alt]
        n_fig += page.figures

        recs = (book_dir / f).with_name(Path(f).stem + "_recommendations.yml")
        if recs.is_file() and Path(f).parts[0] != "template":  # the template's are examples
            for rec in yaml.safe_load(recs.read_text()) or []:
                recommendations.append({**rec, "chapter": title, "url": site + url})

    # llms.txt: the entry point, with a heading per part and one line per page
    root = next(f for f, _, _ in entries if f)
    index = [
        f"# {book}",
        "",
        f"> {config.get('description', '')}",
        "",
        f"Start here: [{titles.get(root, book)}]({url_to_md['/']})",
    ]
    for f, t, par in entries:
        if f is None:
            index += ["", f"## {t}", ""]
        elif f != root and f in pages:
            if par is None:
                index += ["", f"## {titles[f]}", ""]
            index.append(f"- [{titles[f]}]({url_to_md[pages[f][0]]}){summaries[f]}")
    index += ["", "## Optional", "", f"- [All pages in one file]({site}/llms-full.txt)"]
    if recommendations:
        index.append(f"- [Recommended method per analysis step, with evidence]({site}/recommendations.json)")
    (html_dir / "llms.txt").write_text(re.sub(r"\n{3,}", "\n\n", "\n".join(index)) + "\n")
    (html_dir / "llms-full.txt").write_text("\n\n---\n\n".join(rendered))
    (html_dir / "recommendations.json").write_text(
        json.dumps({"guide": book, "url": site, "recommendations": recommendations}, indent=2) + "\n"
    )
    print(
        f"wrote {len(rendered)} .md pages ({n_fig} figures), llms.txt, llms-full.txt, {len(recommendations)} recommendations"
    )
    if failures:
        print(f"\nFigures need a description of at least {MIN_ALT_WORDS} words (`:alt:` on the figure):")
        print("\n".join(f"  {x}" for x in failures))
        return 1
    return 0


def demo() -> None:
    def node(type_, *children, **attrs):
        return {"type": type_, "children": list(children), **attrs}

    def text(value):
        return {"type": "text", "value": value}

    def outputs(data, **attrs):
        return node("outputs", node("output", jupyter_data={"data": data}), **attrs)

    png = {"image/png": {"path": "/_public/p.png"}}
    alts = {"plot": "Line plot of counts per well, one line per plate"}
    page = Page("/a", {"location": "/a.ipynb"}, "https://ex.org/g", {"/b": "https://ex.org/g/b.md"}.get, alts)
    md = page.blocks([
        node("heading", text("Methods"), depth=2),
        node("paragraph", text("See "), node("crossReference", text("B"), url="/b")),
        node("paragraph", text("10"), node("superscript", text("6")), text(" cells")),
        node("code", value="secret()", visibility="remove"),
        outputs({"image/png": "iVBOR"}, visibility="remove"),  # raw, as MyST leaves it
        outputs(png, identifier="plot-outputs"),  # shown in the figure below instead
        node("definitionList", node("definitionTerm", text("DNA")), node("definitionDescription", text("A molecule."))),
        node("container", outputs(png), node("caption", node("paragraph", text("Counts."))), kind="figure", enumerator="1", source={"label": "plot"}),
        node("image", url="/_public/g.png", urlSource="g.png", alt="Counts per well across plates", data={"altTextIsAutoGenerated": True}),
    ])  # fmt: skip
    assert "## Methods" in md and "[B](https://ex.org/g/b.md)" in md, md
    assert "10<sup>6</sup> cells" in md and "secret" not in md and "iVBOR" not in md, md
    assert "**DNA**\n: A molecule." in md, md
    assert "![Figure 1](https://ex.org/g/_public/p.png)\n\nImage description: Line plot" in md, md
    assert "Caption: Counts." in md and md.count("p.png") == 1 and page.figures == 2, md
    assert page.missing_alt == ["g.png"], page.missing_alt
    print("ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["--demo"]:
        demo()
    else:
        sys.exit(main(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]))
