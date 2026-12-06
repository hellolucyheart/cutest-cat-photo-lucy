[![Cutest Cat Photo Contest](https://make.fun/badge/u-mfnakmal-cutest-cat-photo-contest-a8f65d39.svg)](https://make.fun/bounty/u-mfnakmal-cutest-cat-photo-contest-a8f65d39)
[![Rank](https://make.fun/badge/u-mfnakmal-cutest-cat-photo-contest-a8f65d39/hellolucyheart/cutest-cat-photo-lucy/rank.svg)](https://make.fun/bounty/u-mfnakmal-cutest-cat-photo-contest-a8f65d39)
[![Reward](https://make.fun/badge/u-mfnakmal-cutest-cat-photo-contest-a8f65d39/hellolucyheart/cutest-cat-photo-lucy/reward.svg)](https://make.fun/bounty/u-mfnakmal-cutest-cat-photo-contest-a8f65d39)

# Mochi — Cutest Cat Photo Contest

An entry for the [Cutest Cat Photo Contest](https://make.fun/bounty/u-mfnakmal-cutest-cat-photo-contest-a8f65d39) on make.fun.

Meet **Mochi**, a ginger kitten drawn entirely in code: huge glossy amber-green
eyes, pink toe beans held up to say hello, a red ball of yarn, and a little
butterfly — on a warm cream background with a soft "Hi, I'm Mochi!" greeting
for the judge. No photo was used: the rules allow a photo, a drawing, or an
illustration, and Mochi is an original illustration made by this program.

## How it works

`main.py` draws the portrait from scratch with Pillow at 2x supersampling and
downscales it to a crisp 1024×1024 PNG:

```sh
python3 main.py
# writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png)
```

The output is deterministic — every run produces the same bytes — and fits the
gate: a whole PNG, 1024×1024 pixels, well under 1 MiB.

Pillow comes from the system install when present; otherwise `main.py` loads
the vendored Pillow wheel in `vendor/` (CPython 3.13), so the program also
runs in a plain grader environment with no third-party packages installed.
Fonts are the vendored DejaVu fonts in `fonts/`.

## Files

- `main.py` — the drawing program (entrypoint)
- `fonts/` — DejaVu Sans fonts used for the greeting
- `vendor/` — Pillow 13.0.0 wheel for CPython 3.13 (runtime fallback)
- `.makefun/owner.json` — claim file naming the entry wallet

Referral code: `68wvraae`
