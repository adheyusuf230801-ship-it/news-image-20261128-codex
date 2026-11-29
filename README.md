[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/adheyusuf230801-ship-it/news-image-20261128-codex/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/adheyusuf230801-ship-it/news-image-20261128-codex/reward.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)

# World in One Day

A 1024 × 1024 newspaper front page for Saturday 28 November 2026: eight
news and sports stories, an original school-and-depot diagram, warm paper,
ink-black rules, and restrained red accents. All graphics are rectangles
and a hand-defined 5 × 7 bitmap font.

Run with Python 3.13; no dependencies, downloads, or external assets:

```sh
python3 main.py
```

The program writes `/output/entry.png` by default. Override the directory with:

```sh
MAKEFUN_OUTPUT_DIR=./output python3 main.py
```

It uses only the Python standard library (`os`, `pathlib`, `struct`, and
`zlib`). The fixed layout and supplied news facts use no network, randomness,
or clock. PNG encoding omits metadata and timestamps; repeated runs in the
same runtime produce byte-identical files. The program enforces the 1 MiB
size limit before writing. Story source labels reflect the supplied brief.

To check determinism:

```sh
MAKEFUN_OUTPUT_DIR=/tmp/world-day-a python3 main.py
MAKEFUN_OUTPUT_DIR=/tmp/world-day-b python3 main.py
cmp /tmp/world-day-a/entry.png /tmp/world-day-b/entry.png
wc -c /tmp/world-day-a/entry.png
```

Licensed under the MIT License.
