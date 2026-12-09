# scverse guide template

A starting point for a scverse best-practices book, such as a guide for phenomics or proteomics.
It is the scaffold of [single-cell best practices](https://github.com/theislab/single-cell-best-practices) with the single-cell content removed, so chapters written here follow the same format and can move between books.
The shared-config design follows [Project Pythia's cookbooks](https://cookbooks.projectpythia.org), which have run the same model for years.

Preview of this template: <https://scverse.org/guide-template/>

## What a guide changes, and what it inherits

A guide changes only these, as in `scverse/event-template`:

- Its identity in the marked block at the top of `jupyter-book/myst.yml`: title, description, repository and the list of contributors.
- Its accent colour in `jupyter-book/_static/custom.css`: copy one of the four presets (default blue, morphology orange, spatial teal, single-cell pink).
- Its citation in `CITATION.cff` and its gallery card in `_gallery_info.yml` and `thumbnail.svg`.

Everything else comes from this repository, as `scverse/scverse-doc` does for package docs:

- `brand/scverse.yml` is the shared MyST config: theme, logo for light and dark mode, favicon, footer, licences and cross-references to the scverse docs. Each guide inherits it through `extends`. A guide that sets its own `references` replaces the brand's list, so it has to copy the brand's entries.
- `brand/scverse.css` holds the scverse colours, copied from `scverse-doc`'s brand tokens, the Inter font, and the book styling from single-cell best practices.
- `.github/workflows/_*.yml` are reusable workflows. A guide keeps three short workflows (`ci.yml`, `publish.yml`, `weekly.yml`) that call them.

Guides load the brand through jsDelivr and the workflows through GitHub, both from a pinned tag of this repository, so a fix here reaches every guide when it moves to the new tag.
The workflows run the `Makefile` and `scripts/` of this repository at that tag, so CI ignores changes a guide makes to its own copies.

## CI and publishing

- `ci.yml` runs pre-commit, checks that every chapter environment resolves, and executes the chapters in folders a pull request touches.
- `publish.yml` builds the site on every push to `main` and publishes it to the `gh-pages` branch at `scverse.org/<repository>/`. Pull requests are built too, and those from branches of this repository get a preview under `_preview/<number>/` and a comment with the link. The preview is removed when the pull request closes. Releases also build the PDF and attach it to the release.
- `weekly.yml` executes every chapter and checks external links every Monday, and opens an issue when either fails.

## Agent-readable output

Every build also publishes, next to the HTML:

- `<page>.md` for every page: breadcrumbs, the content as Markdown, links to the pages below it and previous/next links, all pointing to other `.md` files, so an agent can move through the guide without HTML. Figures come with their full description and caption.
- `llms.txt`: the entry point, listing every page by part with its one-line `description`.
- `llms-full.txt`: every page in one file.
- `recommendations.json`: the recommended method per analysis step, with its evidence, from each chapter's `<chapter>_recommendations.yml`.

`scripts/ci/agent_files.py` builds them from MyST's resolved page data. The build fails when a figure has no description. MyST has no built-in for this yet ([jupyter-book/mystmd#1647](https://github.com/jupyter-book/mystmd/issues/1647)); this script can move upstream once it does.

## Start a new guide

1. Click "Use this template" and create the repository in the scverse org, for example `scverse/phenomics-best-practices`.
2. Replace the placeholders:

   ```bash
   grep -rlI GUIDE_ . --exclude-dir=.git --exclude=README.md | xargs sed -i '' \
     -e 's/GUIDE_SLUG/phenomics-best-practices/g' \
     -e 's/GUIDE_TITLE/Phenomics best practices/g' \
     -e 's/GUIDE_TOPIC/image-based profiling/g'
   ```

3. Delete the demo chapters in `jupyter-book/preprocessing/` and `jupyter-book/analysis/` and their entries in `myst.yml`, and replace the placeholder contributors.
4. Create a LaminDB instance with the same name (`scverse/<slug>`) for the book's datasets, and add the secret `LAMIN_API_KEY` if chapters need to log in.
5. After the first push, set GitHub Pages to deploy from the `gh-pages` branch.
6. Copy `jupyter-book/template/` into a section folder for each chapter, and add the chapter and its `.bib` file to `jupyter-book/myst.yml`.

## Build locally

```bash
uv run --no-project --with-requirements requirements.txt make dropdown build
```

`make serve` starts a live preview.

## Chapter structure

Every chapter has these sections: Motivation, Data, Methods, Key takeaways and References. The quiz is optional.
Authors and reviewers go in the notebook frontmatter by contributor id. The theme shows the authors under the title, and `make dropdown` adds a line naming the reviewers.
Each analysis step recommends one method, states the evidence behind it, and lists the alternatives in a table.
Link to single-cell best practices and the AnnData and SpatialData docs for shared basics, and don't copy them.

## Releasing the template

Replace the current tag with the new one everywhere, commit, tag the commit, and push the tag before `main`, because the workflows on `main` call the new tag:

```bash
OLD=v0.1.4 NEW=v0.1.4
git grep -lIF "$OLD" | xargs sed -i '' "s/$OLD/$NEW/g"
```

Guides move to the release by changing the same references.

## License

Guide content is licensed under CC-BY-4.0 and code under Apache-2.0.
This template is derived from [theislab/single-cell-best-practices](https://github.com/theislab/single-cell-best-practices), copyright 2021 Theislab, under Apache-2.0. scverse changed it by removing the single-cell content, adding placeholders, the shared brand and the reusable workflows.
