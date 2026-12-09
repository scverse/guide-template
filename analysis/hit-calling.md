<!-- https://scverse.org/guide-template/analysis/hit-calling -->
You are here: [GUIDE_TITLE](https://scverse.org/guide-template/index.md) › Hit calling
Authors: Lorem Ipsum, Dolor Sit
Reviewers: Amet Consectetur

# Hit calling

**Key takeaways**

- Lorem ipsum dolor sit amet: why hit calling matters.
- Use Consectetur test by default; the alternatives are in the table.
- Duis aute irure dolor: check the result before moving on.

**Environment setup**

**yml**

```yaml
name: analysis
channels:
  - conda-forge
dependencies:
  - python=3.12
  - numpy
  - scipy

```

Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempor incididunt ut labore et dolore magna aliqua. Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris nisi ut aliquip ex ea commodo consequat.

## Motivation

Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempor incididunt ut labore et dolore magna aliqua. Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris nisi ut aliquip ex ea commodo consequat. Duis aute irure dolor in reprehenderit in voluptate velit esse cillum dolore eu fugiat nulla pariatur. Excepteur sint occaecat cupidatat non proident, sunt in culpa qui officia deserunt mollit anim id est laborum.

Nulla facilisi [Ipsum & Sit, 2026].

## Data

Duis aute irure dolor in reprehenderit in voluptate velit esse cillum dolore eu fugiat nulla pariatur. Excepteur sint occaecat cupidatat non proident, sunt in culpa qui officia deserunt mollit anim id est laborum.

```python
import numpy as np

rng = np.random.default_rng(0)
profiles = rng.normal(size=(384, 50))
profiles.shape
```

```text
(384, 50)
```

## Methods

Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempor incididunt ut labore et dolore magna aliqua. Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris nisi ut aliquip ex ea commodo consequat.

| Method | Evidence | Notes |
| --- | --- | --- |
| Consectetur test | Method authors’ evaluation | Duis aute irure dolor in reprehenderit in voluptate velit es... |
| Adipiscing score | Community practice | Duis aute irure dolor in reprehenderit in voluptate velit es... |

> **Tip: Recommendation**
>
> Use **Consectetur test** by default. Evidence: method authors’ evaluation.

Duis aute irure dolor in reprehenderit in voluptate velit esse cillum dolore eu fugiat nulla pariatur. Excepteur sint occaecat cupidatat non proident, sunt in culpa qui officia deserunt mollit anim id est laborum.

**Figure 1.**

![Figure 1](https://scverse.org/guide-template/_public/hit_calling-c869c752adf2d55e9125c5692acf9c4b.svg)

Image description: Placeholder for a hit calling figure: a dashed grey box with two crossing diagonal lines and the label "Figure placeholder" in the centre.

Caption: Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempor incididunt ut labore et dolore

## Interpretation

Duis aute irure dolor in reprehenderit in voluptate velit esse cillum dolore eu fugiat nulla pariatur. Excepteur sint occaecat cupidatat non proident, sunt in culpa qui officia deserunt mollit anim id est laborum.

> **Warning: Common pitfall**
>
> Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempor incididunt ut labore et dolore magna aliqua. Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris nisi ut aliquip ex ea commodo consequat.

## References

1. Ipsum, L., & Sit, D. (2026). Lorem ipsum dolor sit amet. Placeholder Journal. 10.0000/placeholder

Prev: [Normalization](https://scverse.org/guide-template/preprocessing/normalization.md)
Next: [Template Guide](https://scverse.org/guide-template/template/template.md)
