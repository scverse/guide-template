# scverse guide template

A starting point for a scverse best-practices book, such as a guide for phenomics or proteomics.
It is the scaffold of [single-cell best practices](https://github.com/theislab/single-cell-best-practices) with the single-cell content removed, so chapters written here follow the same format and can move between books.

## What you get

- A Jupyter Book 2 (MyST) book in `jupyter-book/`, with an intro page, a glossary and the chapter template.
- The chapter template in `jupyter-book/template/`: a notebook, a `.bib` file, an environment `.yml` and a key-takeaways file. Every chapter has these four files.
- Build scripts that add the key-takeaways, environment and data dropdowns to each chapter, and a PDF export.
- CI:
  - `build_book.yml` builds the HTML and the PDF on every pull request, and attaches the PDF to each release.
  - `build_environments.yml` checks that every chapter environment resolves.
  - `execute_chapters.yml` runs the chapters in folders a pull request touches, runs every chapter weekly, and opens an issue when the weekly run fails.
  - `publish_book.yml` deploys each release to Cloudflare Pages under `scverse.org/guides/GUIDE_SLUG`.
  - `pre_commit.yml` runs ruff and prettier.
- `CONTRIBUTING.md` with the chapter structure, style rules and LaminDB instructions.

## Start a new guide

1. Create a repository from this template, for example `scverse/phenomics-best-practices`.
2. Replace the placeholders:

   ```bash
   grep -rlI GUIDE_ . --exclude-dir=.git --exclude=README.md | xargs sed -i '' \
     -e 's/GUIDE_SLUG/phenomics-best-practices/g' \
     -e 's/GUIDE_TITLE/Phenomics best practices/g' \
     -e 's/GUIDE_TOPIC/image-based profiling/g'
   ```

3. Create a LaminDB instance with the same name (`scverse/<slug>`) for the book's datasets.
4. Add the repository secrets `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID` for publishing, and `LAMIN_API_KEY` if chapters need to log in to LaminDB.
5. Copy `jupyter-book/template/` into a section folder for each chapter, and add the chapter and its `.bib` file to `jupyter-book/myst.yml`.

## Build locally

```bash
uv run --no-project --with "jupyter-book==2.1.7" --with jupytext --with beautifulsoup4 \
  bash -c 'make dropdown && make build'
```

`make serve` starts a live preview.

## Chapter structure

Every chapter has these sections: Motivation, Data, Methods, Key takeaways, References and Contributors. The quiz is optional.
Each analysis step recommends one method, states the evidence behind it, and lists the alternatives in a table.
Link to single-cell best practices and the AnnData and SpatialData docs for shared basics, and don't copy them.

## License

Apache 2.0. This template is derived from [theislab/single-cell-best-practices](https://github.com/theislab/single-cell-best-practices), copyright 2021 Theislab. scverse changed it by removing the single-cell content, adding placeholders, and adding the chapter execution, environment discovery and Cloudflare publishing workflows.
