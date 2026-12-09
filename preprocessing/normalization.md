<!-- https://scverse.org/guide-template/preprocessing/normalization -->
You are here: [GUIDE_TITLE](https://scverse.org/guide-template/index.md) › [Preprocessing](https://scverse.org/guide-template/preprocessing.md) › Normalization
Authors: Lorem Ipsum, Dolor Sit
Reviewers: Amet Consectetur

# Normalization

**Key takeaways**

- Lorem ipsum dolor sit amet: why normalization matters.
- Use Sit scaling by default; the alternatives are in the table.
- Duis aute irure dolor: check the result before moving on.

**Environment setup**

**yml**

```yaml
name: preprocessing
channels:
  - conda-forge
dependencies:
  - python=3.12
  - numpy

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
| Sit scaling | Independent benchmark | Duis aute irure dolor in reprehenderit in voluptate velit es... |
| Amet transform | Community practice | Duis aute irure dolor in reprehenderit in voluptate velit es... |

> **Tip: Recommendation**
>
> Use **Sit scaling** by default. Evidence: independent benchmark.

Duis aute irure dolor in reprehenderit in voluptate velit esse cillum dolore eu fugiat nulla pariatur. Excepteur sint occaecat cupidatat non proident, sunt in culpa qui officia deserunt mollit anim id est laborum.

**Figure 1.**

![Figure 1](https://scverse.org/guide-template/_public/normalization-e131a9567e19b4320f602046deff0022.svg)

Image description: Placeholder for a normalization figure: a dashed grey box with two crossing diagonal lines and the label "Figure placeholder" in the centre.

Caption: Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempor incididunt ut labore et dolore

## Interpretation

Duis aute irure dolor in reprehenderit in voluptate velit esse cillum dolore eu fugiat nulla pariatur. Excepteur sint occaecat cupidatat non proident, sunt in culpa qui officia deserunt mollit anim id est laborum.

> **Warning: Common pitfall**
>
> Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempor incididunt ut labore et dolore magna aliqua. Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris nisi ut aliquip ex ea commodo consequat.

## References

1. Ipsum, L., & Sit, D. (2026). Lorem ipsum dolor sit amet. Placeholder Journal. 10.0000/placeholder

Prev: [Quality control](https://scverse.org/guide-template/preprocessing/quality-control.md)
Next: [Hit calling](https://scverse.org/guide-template/analysis/hit-calling.md)
