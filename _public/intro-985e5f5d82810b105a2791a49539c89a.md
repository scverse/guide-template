---
site:
  hide_outline: true
---

# GUIDE_TITLE
<!-- END DROPDOWNS -->

:::{div}
:class: guide-hero
**Best practices for GUIDE_TOPIC analysis with the scverse ecosystem.**
Each chapter recommends one method for an analysis step, states the evidence behind it, and shows it in a notebook you can run.
:::

## Chapters

::::{grid} 1 1 2 2

:::{card} Preprocessing
:link: ../preprocessing/index.md
Quality control and normalization: from raw profiles to data you can compare.
:::

:::{card} Downstream analysis
:link: ../analysis/hit_calling.ipynb
Hit calling: which perturbations change the phenotype.
:::

::::

## How to read this guide

Every recommendation carries one of three evidence labels: an independent benchmark, the method authors' own evaluation, or community practice.
For single-cell basics and the scverse data structures, this guide links to [single-cell best practices](https://www.sc-best-practices.org) and to the [AnnData](https://anndata.readthedocs.io) and [SpatialData](https://spatialdata.scverse.org) documentation instead of repeating them.

## Contribute

The guide is written in the open on [GitHub](https://github.com/scverse/GUIDE_SLUG). Start from the [chapter template](../template/template.ipynb), and discuss ideas on the [scverse Zulip](https://scverse.zulipchat.com).
