# The World in One Day — Saturday 5 December 2026

[![news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/c/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/dekakz/news-image-20261205-kuzu-deka/rank.svg)](https://make.fun/c/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/dekakz/news-image-20261205-kuzu-deka/reward.svg)](https://make.fun/c/news-image-20261205)

A one-image front page summing up the world's news of Saturday 5 December
2026, drawn by a program — no photographs. An entry for the
[news-image-20261205](https://make.fun/c/news-image-20261205) competition on
[make.fun](https://make.fun).

## What the page shows

- **33 stories, 12 regions** — every story happened, or was first reported,
  on Saturday 5 December 2026, and every story names its source.
- **Three large hero scenes** lead the page: Russian missiles hit Kyiv and
  the Kaniv dam (12 killed), the US Army executes Nidal Hasan by firing squad
  at Fort Hood, and the siege ends at Pakistan's Reko Diq mine
  (8 hostages killed).
- **Ten smaller scenes** below: tankers ablaze off Hormuz, the F-16
  friendly-fire probe, the Fujian tunnel fire (26 killed), Gambia votes,
  gunmen kill at least 50 in Nigeria, the MI6 chief's AI warning, China's
  satellite-weapon test, Iran's Hormuz stand, the Houthi threat to Riyadh,
  and Hezbollah's defence campaign.
- **A numbers strip** under the masthead (12, 26, 8, 5, 50, 3,302),
  **a world map** with pins matching the scene numbers, **a one-line UTC
  timeline**, and **a date check** listing the near-miss stories that are
  *not* 5 December news (Kyiv mourning, KOSPI −5.01%, the US jobs report,
  the Bolton sentence, the TSMC event, the Mauritania capsize and more) —
  excluded from the page, with their real dates.
- **Verification badges on every story** — CONFIRMED (several wire sources),
  OFFICIAL (government / agency statement), REPORTED (one credible report),
  CLAIM (unverified claim) — with a legend under the masthead.

## How it is built

`render.py` draws the whole page with Pillow primitives (Python 3, standard
library plus Pillow, no network, no clock) and writes `entry.png`
(1024×1024, under 1 MiB). `main.ts` (Node 22, standard library only) copies
`entry.png` to the grader's output directory and checks the gate limits
(1 MiB, 1024×1024) first. Re-running either program writes byte-identical
output.

```sh
python3 render.py
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

## License

SPDX-License-Identifier: MIT — see [LICENSE](LICENSE).
