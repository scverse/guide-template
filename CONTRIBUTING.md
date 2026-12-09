# Contributing

## Our philosophy

We aim for this book to be a resource for introducing people to GUIDE_TOPIC analysis while ensuring that newcomers and experienced analysts alike do things properly.
To ensure our recommendations reflect best practices, we try to rely exclusively on external and independent benchmarks.

## How can I contribute?

We warmly welcome contributions, especially those that help us keep our best practices up to date!
However, as mentioned [above](#our-philosophy), these recommendations are held to high standards.

If you're proposing new tutorials, corrections, or extensions, we strongly recommend opening an issue first to talk about your ideas with us.
We're always eager to learn about the latest developments and are happy to discuss the current state of best practices.
We also encourage contributions in the form of [quizzes and flashcards](#create-custom-quizzes-and-flashcards).
Whatever proposal you have: Just open an issue and let's get in touch!

[![Open an Issue](https://img.shields.io/badge/Open%20Issue-blue?logo=github)](https://github.com/scverse/GUIDE_SLUG/issues/new?title=Your+Issue+Title&body=Describe+your+issue+here)

To contribute changes, fork the repository or create a branch and open a pull request against `main`.
Every pull request runs CI and builds the book.
Pull requests from branches of this repository also get a preview of the book, linked in a comment.

## Book architecture

The `jupyter-book` folder contains the source content and configuration for the book.
In addition to several configuration files, all chapters are grouped into their respective section folders, for example the `preprocessing` folder.
Each section contains the relevant notebooks along with their [associated files](#essential-files-for-every-chapter).

Here’s an example of the folder layout:

```bash
├── preprocessing
│   ├── index.md
│   ├── preprocessing.yml
│   ├── quality_control.bib
│   ├── quality_control.ipynb
│   ├── quality_control_keytakeaways.txt
│   ├── quality_control_recommendations.yml
│   └── ...
├── ...
├── myst.yml
├── glossary.md
├── _static
│   ├── custom.css
│   └── images
│       ├── preprocessing
│       │   └── quality_control.svg
│       └── ...
```

A chapter only appears in the book once it is listed under `toc` in `jupyter-book/myst.yml`, and its `.bib` file has to be added to the `bibliography` list there.
A page's URL follows its file path, not its position in the `toc`, so move chapters between sections by editing the `toc` instead of moving files, which would break existing links.

## Building the book

The book is built with Jupyter Book 2, at the version pinned in [`requirements.txt`](/requirements.txt).
Install it and build the complete book with:

```bash
pip install -r requirements.txt
make dropdown build
```

`make serve` starts a local preview that rebuilds on changes.
This does not execute any notebooks and any updated chapters must be updated in a separate step.

To clean the build directory run:

```bash
make clean
```

### Building individual chapters

All chapters are available as Jupyter Notebooks and end-to-end executable.
The diverse requirements of tools for the chapters do not allow it for us to provide a single environment that can build all chapters.
Hence, we decided to provide minimal Conda environments per chapter.
These can be found in the respective folders.
Chapters of a section may share one environment named after the section folder, e.g. `preprocessing/preprocessing.yml`, which the environment dropdown then shows for all of them.
CI finds every environment file and checks that it can be created.
Use the latest Python release, pin the main packages, and only use pip packages that ship wheels for that Python version, since CI creates the environments on runners that cannot compile them.

> [!NOTE]
> Run the following command with the environment file of choice to create the environment for the chapter that you want to build.
>
> ```bash
> conda env create -f CHAPTER-NAME.yml
> ```
>
> Now you can execute all cells in the notebook.

CI executes the chapters a pull request changes, but the book shows the outputs saved in the notebooks, so execute every changed chapter in its environment and commit the outputs.
To execute a chapter without opening Jupyter, run `jupyter nbconvert --to notebook --execute --inplace CHAPTER-NAME.ipynb`, since `ln.track()` reads the notebook path from that command.

## Style guide for contributors

### Essential files for every chapter

Each chapter comes with a few essential files.
The `.ipynb` notebook contains the main content and includes citations drawn from the accompanying `.bib` file.
The `.yml` file defines a minimal Conda environment, as described [above](#building-individual-chapters), unless the chapter uses the environment of its section.
Finally, the `_keytakeaways.txt` file summarizes the chapter’s main ideas, following the specified [format](#key-takeaways-environment-and-lamin-dropdown).

```bash
├── SECTION-NAME
│   ├── CHAPTER-NAME.ipynb
│   ├── CHAPTER-NAME.bib
│   ├── CHAPTER-NAME.yml
│   ├── CHAPTER-NAME_keytakeaways.txt
│   ├── ...
```

### Notebook Structure

Each `.ipynb` notebook should follow this standard structure:

0. ✍️ **Authors and Reviewers**: At the top of the notebook, list the authors and reviewers by id. Define each person once under `contributors` in `jupyter-book/myst.yml`, with their name, GitHub handle and ORCID.
   The theme shows the authors under the chapter title, and `make dropdown` adds a line naming the reviewers:

```markdown
---
authors:
  - lorem-ipsum
  - dolor-sit
reviewers:
  - amet-consectetur
---
```

1. 🧠 **Title**
2. 🔽 **Dropdown Section**
   - Key Takeaways
   - Environment Setup
   - Lamin Setup
3. 📖 **Main Content**
4. 🔗 **See Also** _(Dropdown)_
5. ❓ **Quiz / Flashcards**
   The theme renders the references at the end of every page.
   Do not add a `## References` heading or a `{bibliography}` directive yourself, or the page ends up with two references sections.

All dropdowns immediately following the title are automatically inserted if they meet the corresponding [requirements](#key-takeaways-environment-and-lamin-dropdown).
In addition, each chapter should conclude with a few questions that reinforce the main concepts covered.
[Below](#create-custom-quizzes-and-flashcards) you will find instructions on how to create quizzes and flashcards in our custom format.
We’ve also prepared a chapter [template](/jupyter-book/template/template.ipynb) with which you can quickly and effectively create a chapter for our book.

### What agents read

Every page is also published as Markdown (`<page>.md`), listed in `llms.txt` with a one-line summary, so AI assistants can read the guide without the HTML. CI builds these files from the rendered pages, and three things in your chapter feed them:

- A `description:` in the notebook frontmatter: one sentence on what the chapter answers. It is the summary next to your chapter in `llms.txt` and in search results.
- A `<chapter>_recommendations.yml` next to the notebook, with one entry per analysis step: `step`, `method`, `evidence` (independent benchmark, method authors' evaluation or community practice), `alternatives` and `tools`. CI collects these into `recommendations.json`. Keep it in sync with the recommendation box in the text.
- An `:alt:` on every figure that says what the figure shows and what the reader should take from it, written for someone who cannot see it. Screen readers and agents both rely on it. The build fails when a figure has no description or one shorter than five words. For a plot your code makes, give the code cell a label (`#| label: qc-violin`) and show it with `{figure} #qc-violin` plus `:alt:`.

### Helpful links

- [Jupyter Book documentation](https://jupyterbook.org)
- [MyST Markdown documentation](https://mystmd.org)

### Rules

- Place each sentence on its own line to make reviewing easier.
- Use dropdowns so that the reader is not overwhelmed by the content.
- To reduce noise, we should aim to write clean code that avoids generating warnings, and also filter out any non-informative warnings at the start of the notebook.
  - Filter the warnings with `warnings.filterwarnings` in a separate code cell before the imports and add the cell tag `remove-input` to it, as done in the [template](/jupyter-book/template/template.ipynb).
- Keep code cells free of comments and put explanations in the text.
  A short hint is fine if it makes the code noticeably quicker to understand.
- In each chapter, link all used glossary terms with `` {term}`EXAMPLE TERM` ``.
  - Only link the **first occurrence** of each term within the chapter, not every time it appears.
  - Add a new term to the glossary only if it appears multiple times throughout the book and has not yet been listed.
    In this case, also add the link to this term in the other chapters.
    If the term is used just once and may be unclear, provide a direct explanation within the corresponding chapter.
  - To link a term that has the same meaning or a different spelling than its glossary entry, use this format: `` {term}`YOUR TERM <GLOSSARY TERM>` `` (e.g.: `` {term}`barcodes <Barcode>` ``).
  - Don't link terms in the key takeaways!
    The same goes for citations, cross references and plain markdown links: a key takeaway card is itself a link, and a link nested inside a link is invalid HTML.
    The browser reparents it, which breaks React hydration for the entire page — nothing on it stays interactive and the browser back button starts throwing.
    `make dropdown` fails if a key takeaway contains one.
- Cite with `` {cite:p}`KEY` ``, which renders as `[Smith et al., 2017]`. A bare `` {cite}`KEY` `` renders narratively as `Smith et al. (2017)`, which only reads well when the authors are the subject of the sentence — use `` {cite:t}`KEY` `` for that.
- Based on hours of proofreading: Always make a space before `{cite:p}` (e.g., ``"This was shown by {cite:p}`Smith2017`."``).
- References should always contain `doi` and `url`.
- Write in American English.
- Genes are written in _italic_ (e.g., _TP53_), while protein names are written in normal (non-italic) text (e.g., TP53).
- Use lowercase for package names whenever possible: write pertpy instead of PertPy. Only capitalize at the beginning of a sentence, e.g. “Pertpy is a package that …”.

### Key takeaways, environment and lamin dropdown

The environment dropdown is inserted after the title of every notebook that has an environment file (`<notebook>.yml` or `<section>.yml`), and the lamin dropdown after the title of every notebook whose code uses lamindb.
A key takeaways dropdown is only inserted if a file called `<name-notebook>_keytakeaways.txt` is in the same directory as your notebook.
This file has to contain the key takeaways in the following format:

```
1
The first sentence of key takeaway 1.
The second sentence of key takeaway 1.

2
The first sentence of key takeaway 2.

...
```

If you want to link a key takeaway to a certain heading in your chapter, add `<section-name>-<notebook-name>-key-takeaway-<key-takeaway-number>` as a label before the heading.
Replace all `_` of the section or notebook name with `-`, and the card of the key takeaway will be linked to the heading in the text (e.g., `(preprocessing-visualization-dimensionality-reduction-key-takeaway-2)=` for `jupyter-book/preprocessing_visualization/dimensionality_reduction.ipynb`).

> [!WARNING]
> MyST only allows a **single label per element**.
> This applies to any labeled element in the book, not just headings — figures, tables, admonitions, and dropdowns included.
> Stacking more than one `(label)=` — or a `:name:`/`:label:` option plus a stacked `(label)=` — on the same element means only the first one resolves; the rest silently become dead links, with no build warning to catch it.
>
> If a key takeaway should point at an element that already has a label (whether that label belongs to another key takeaway or to any other existing label in the book, e.g. one referenced via `{ref}` from another chapter), don't add a second label — suffix its number with `:<label>` in `_keytakeaways.txt` instead:
>
> ```
> 3:preprocessing-visualization-quality-control-key-takeaway-1
> The first sentence of key takeaway 3, which shares a heading with key takeaway 1.
> ```

> [!WARNING]
> A standalone `(label)=` line only binds to a heading or paragraph — it does **not** attach to a directive (`{figure}`, `{table}`, `{admonition}`, `{dropdown}`, ...), even if placed directly above it.
> The label is silently created but never resolves to that directive, again with no build warning.
> For figures and tables, use the `:name:` option instead:
>
> ```
> :::{figure} ../_static/images/example.png
> :name: example-fig
> :::
> ```
>
> Admonitions and dropdowns (`{admonition}`, `{dropdown}`, `{seealso}`) can't be linked to at all right now, `:name:` included — it's a known upstream rendering bug, not a syntax mistake. Don't rely on linking to them until it's fixed upstream.

CI calls `make dropdown` when it builds the book.
For testing, you can insert the dropdowns locally by calling `make dropdown` before `make build`.

> [!WARNING]
> Executing `make dropdown` locally will modify nearly all notebook files.
> These changes should never be committed or pushed to the repository.
> We recommend discarding these changes immediately after running the command using `git restore .`.
> Ensure you’ve staged your wanted changes (`git add`) beforehand.

### Lamindb

[Lamindb](https://github.com/laminlabs/lamindb) is an open-source data framework to enable learning at scale in computational biology.
We use lamindb to store, share, and load datasets and notebooks using the [scverse/GUIDE_SLUG](https://lamin.ai/scverse/GUIDE_SLUG) instance.
We acknowledge free hosting from [Lamin Labs](https://lamin.ai/).

When making contributions that got merged, ask us to be added to the `scverse/GUIDE_SLUG` instance.
Then, ensure that all used datasets are loaded directly from the instance.
If you upload a new dataset to the instance, create a separate notebook for it and place it in the [`scripts`](/scripts/) folder.
Finally, use `ln.track()` and `ln.finish()` while re-running the notebook to have the latest version in the instance as well.
Start the notebook with `ln.connect("scverse/GUIDE_SLUG")` and `ln.track("<uid>")` in a cell tagged `hide-output`, using the uid that `ln.track()` prints on the first run.
The [template](/jupyter-book/template/template.ipynb) shows the basic steps for tracking a notebook!

> [!Note]
>
> 1. **Create a lamin account**
>    - Sign up and log in following [the instructions](https://docs.lamin.ai/setup#sign-up-log-in).
>    - Ask us to be added to the `scverse/GUIDE_SLUG` instance.
> 2. **Install lamindb**
>    - Install the lamindb Python package in your environment:
>
>    ```bash
>    pip install lamindb
>    ```
>
> 3. **Connect to the [scverse/GUIDE_SLUG instance](https://lamin.ai/scverse/GUIDE_SLUG)**
>    - Run the `lamin connect` command:
>
>    ```bash
>    lamin connect scverse/GUIDE_SLUG
>    ```
>
>    - You should now see `→ connected lamindb: scverse/GUIDE_SLUG`.
>    - You are ready to use lamindb in your notebook!

### Figure style guide

We encourage contributors to include figures.
New illustrations must follow the visual style used in earlier chapters and use our existing icons where possible.
To keep the book visually consistent, give each data type or condition the same color in every figure.
If you would like to create a new figure, let us know and we can provide access to the icon set and design resources.
Set figure widths in percent (`:width: 100%`), because the PDF export shrinks or overflows widths given in pixels.

### Create custom quizzes and flashcards

To build quizzes or flashcards, use the helper functions in `scripts/quiz.py`.
You can create multiple-choice questions or simple flip cards.

1. Start your notebook code cell with

```python
%run ../../scripts/quiz.py
```

2. Then, add as many questions as you like, wrapped in `with quiz_tabs():` so they render as one tabbed widget instead of stacking one below the other. For example:

```python
with quiz_tabs():
    flip_card("q1", "What is 2 + 2?", "4")
    multiple_choice_question(
        "q2",
        "What is the capital of France?",
        ["Paris", "London", "Berlin", "Madrid"],
        "Paris",
        {
            "London": "London is the capital of the UK",
            "Berlin": "Berlin is the capital of Germany",
            "Madrid": "Madrid is the capital of Spain",
        },
    )
```

3. Run the code cell and it will build a tabbed widget with your multiple-choice questions and flip cards as output.

> [!WARNING]
> Add the cell tag `remove-input` to the code cell to remove the code, when building the book.

You can also adjust the font size, text color and much more.
For detailed information, check out the method descriptions in `scripts/quiz.py`.

### Pre commit

We use [prek](https://github.com/j178/prek), a fast reimplementation of pre-commit, to automatically check your markdown and code for mistakes before you commit it.
It reads the same `.pre-commit-config.yaml` and runs in CI on every pull request.

1. Please install `prek`:

```bash
pip install prek
```

2. Next, activate it in the root of the repository:

```bash
prek install
```

3. Afterwards, you can always manually run it:

```bash
prek run --all-files
```

If you try to commit changes, they are automatically checked for errors and adjusted if possible.
Simply add these changes to your commit with `git add`.
