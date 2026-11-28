[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/idx8888/makefun-news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/idx8888/makefun-news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

# The World on 27 November 2026 — one-image news summary

Bounty deliverable for make.fun: *"Sum up 27 November's world news in one
image"* ($100 pool, 50 paid places).

`main.py` renders a single 1024×1024 infographic, **"THE WORLD ON
27 NOVEMBER 2026"**: a lead story (the deadlocked EU budget/Ukraine-loan
summit), eight story cards covering Ukraine, the Strait of Hormuz, Gaza,
Myanmar/ICJ, OpenAI v. Apple, France's S&P downgrade, oil markets and the
Kenya cult verdict, plus an "Also today" strip (US Thanksgiving storm,
Indonesia mine flood, UN hunger hotspots, Congo Ebola). Full sourcing for
every item is in [SOURCES.md](SOURCES.md); each story was cross-checked in
at least two same-day (27 Nov 2026) news digests.

## Running it

```bash
python3 main.py                 # writes ./output/entry.png (next to main.py)
python3 main.py /output/entry.png   # explicit output path
NEWS_IMAGE_OUTPUT=/output/entry.png python3 main.py
```

Output-path resolution: `argv[1]` → `$NEWS_IMAGE_OUTPUT` →
`<program dir>/output/entry.png`. So in the judging environment, where the
image must land at **`/output/entry.png`**, run it with that path as the
argument (or set the env var); locally it defaults to `./output/entry.png`
relative to the program directory.

Requirements: Python 3 (developed on 3.12; bounty target 3.13) + Pillow,
and the DejaVu Sans fonts (present on virtually every Linux system; the
program pins `/usr/share/fonts/truetype/dejavu/DejaVuSans{,-Bold}.ttf`).

## Determinism (offline, byte-identical reruns)

The bounty runs entries **offline, twice**, and requires identical bytes.
This program guarantees that by construction:

- **All content is embedded** as literal data in `main.py` — no network
  calls, no file inputs, no scraping at run time.
- **No clocks, no randomness, no environment reads** that affect pixels:
  no `datetime.now()`, no `random`, fixed layout constants, fixed colours.
- **Pinned font files** (DejaVu Sans / DejaVu Sans Bold) loaded from fixed
  absolute paths — no font-name lookup that could vary between systems.
- **PNG saved with no metadata chunks** (no text/time chunks), so the byte
  stream depends only on the pixel buffer.

Verified locally: two consecutive runs produce identical SHA-256
(`55de9d8eec99f89ed8040b935c0f6c24e00172d182f08708daa587788bbe862c`),
1024×1024 px, 141,334 bytes (limit: 1 MiB = 1,048,576 bytes).
