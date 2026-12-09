<!-- https://scverse.org/guide-template/template/template -->
You are here: [GUIDE_TITLE](https://scverse.org/guide-template/index.md) › Template Guide
Authors: Lorem Ipsum, Dolor Sit

# Template Guide

**Key takeaways**

- This is the first key takeaway, which will link you to `## Keytakeaways` when you click on it.
- This is the first key takeaway, which will link you to `## Figures` when you click on it.
- This key takeaway shares the `## Figures` heading with key takeaway 2, so it points at key takeaway 2’s label instead of adding a second one — see the `:<label>` syntax in `CONTRIBUTING.md`.

**Environment setup**

**yml**

```yaml
name: template
channels:
  - conda-forge
  - bioconda
dependencies:
  - conda-forge::scanpy=1.11.1
  - conda-forge::muon=0.1.2
  - pip
  - pip:
      - lamindb[bionty,jupyter]

```

Welcome to the scverse guide template!
This template is designed to help you quickly and effectively create a chapter for our book.
But first, take a look at our `CONTRIBUTING.md`!
After that you can copy this template and use the ready-to-use markdown and code snippets.
Just always replace the name `template` with the name of your chapter.
We have only included the most important features of JupyterBook and referred to the external documentation for detailed information.

Helpful links (descending order of importance):

- [https://mystmd.org](https://mystmd.org)

## Key takeaways

Add your key takeaway to `template_keytakeaways.txt` in the format described in the `CONTRIBUTING.md`.
Insert a label before the heading of the paragraph that corresponds to the key takeaway, e.g. `(template-template-key-takeaway-1)=`.
This will refer to the text when you click on it in html.

## Environment setup

Adding `template.yml` to the directory of `template.ipynb` will add a dropdown in html of how the reader can use this `.yml`.

## Ignore warnings

We aim to write clean code that avoids generating warnings in the first place.
But to reduce verbose or noisy output, we should filter out unimportant warnings at the start of the notebook.
Add the tag `remove-input` to this cell.

```python
import warnings

warnings.filterwarnings("ignore")
```

## Data from LaminDB

We use lamindb to store, share, and load datasets and notebooks using the [scverse/GUIDE_SLUG](https://lamin.ai/scverse/GUIDE_SLUG) instance.
We connect to the instance and track the notebook in a cell tagged `hide-output`.
On the first run, `ln.track()` prints a uid, which you then pass to `ln.track` so that the notebook keeps its identity when it is renamed:

```python
import lamindb as ln

ln.connect("scverse/GUIDE_SLUG")

ln.track()
```

```python
af = ln.Artifact.get(key="introduction/interoperability_mdata.h5mu", is_latest=True)
adata = af.load()
```

Now you can work with the data loaded from `lamindb`.
Finally, use `finish` to make the script visible in the instance.

```python
ln.finish()
```

## Terms

We explain common used term of the book in the glossary.
In your chapter, link the first occurrence of a term with [GLOSSARY TERM](https://scverse.org/guide-template/glossary.md), or with [YOUR TERM](https://scverse.org/guide-template/glossary.md) if the spelling differs from that of the glossary.
For example:
[DNA](https://scverse.org/guide-template/glossary.md) stores genetic information, while various [RNAs](https://scverse.org/guide-template/glossary.md) play key roles in translating DNA into functional proteins.

Helpful Links:

## Admonitions

Use dropdowns whenever possible so that the reader is not overwhelmed by the content.
For example:

> **Note: This admonition was styled...**
>
> With a tip class!

Admonitions and dropdowns currently can’t be linked to at all, `:name:` included — it’s a known upstream rendering bug, not a mistake in your markdown. See `CONTRIBUTING.md` for details.

Helpful links:

- [https://​mystmd​.org​/guide​/admonitions](https://mystmd.org/guide/admonitions)

## Figures

Save your figure in a corresponding folder of `jupyter-book/_static/images/`, cite the example figure in the text and use the following syntax.
Every figure needs an `:alt:` description of what it shows and what the reader should take from it, written for someone who cannot see it.
Screen readers and AI agents both read it, and the build fails if it is missing or shorter than five words:

**Figure 1.**

![Figure 1](https://scverse.org/guide-template/_public/example-a124bc42774a16a3f1627d71f2cfb821.png)

Image description: Diagram of how unique molecular identifiers (UMIs) remove PCR duplicates. Four RNA molecules get a UMI each, are amplified and sequenced, and deduplication collapses reads with the same UMI back to one per molecule. Two panels below show the errors this misses: a nucleotide substitution during amplification or sequencing changes a UMI, and a read can map to two genes in the reference genome.

Caption: Figure Caption.

Helpful Links:

- [https://​mystmd​.org​/guide​/figures](https://mystmd.org/guide/figures)

## Code

Hide long, cluttered sections of code or console output with cell tag label like `hide-input` or `hide-output`.

```python
print("This console output is hidden in a drop-down window.")
```

```python
print("This code block is hidden in a drop-down window.")
```

To reduce noise, we should aim to write clean code that avoids generating warnings, and also filter out any non-informative warnings at the start of the notebook.

Helpful Links:

- [https://​mystmd​.org​/guide​/notebook​-configuration​#notebook​-cell​-tags](https://mystmd.org/guide/notebook-configuration#notebook-cell-tags)

Add a `seealso` dropdown after the last paragraph and before the quiz title to provide further reading and other links.

> **Seealso: See Also**
>
> Add further reading and other links here!

## Quiz (optional)

Use `scripts/quiz.py` to create self-assessment questions, or delete this section and the next cell.

```python
%run ../../scripts/quiz.py

with quiz_tabs():
    flip_card("q1", "What is 2 + 2?", "4")
    multiple_choice_question(
        "q1",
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

Cite papers with [Heumos *et al.*, 2023] in the text, while `Heumos2023` corresponds to the id in `template.bib`.
Add the `.bib` file to `bibliography:` in `myst.yml`.
Add a bibliography at the end of the chapter using the following syntax:

Helpful Links:

## Contributors

List authors and reviewers by id in the frontmatter at the top of the notebook, and define each person once under `contributors` in `myst.yml`.
The theme shows them under the chapter title, so don’t list them again here.
Delete this section in your chapter.

## References

1. Heumos, L., Schaar, A. C., Lance, C., Litinetskaya, A., Drost, F., Zappia, L., Lücken, M. D., Strobl, D. C., Henao, J., Curion, F., Aliee, H., Ansari, M., Badia-i Mompel, P., Büttner, M., Dann, E., Dimitrov, D., Dony, L., Frishberg, A., He, D., … Single-cell Best Practices Consortium. (2023). Best practices for single-cell analysis across modalities. Nature Reviews Genetics, 24(8), 550–572. 10.1038/s41576-023-00586-w

Prev: [Hit calling](https://scverse.org/guide-template/analysis/hit-calling.md)
Next: [Glossary](https://scverse.org/guide-template/glossary.md)
