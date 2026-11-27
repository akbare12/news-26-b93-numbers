# The World in One Page — Thursday 26 November 2026

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b93-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b93-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

One image summing up the world's news of **Thursday 26 November 2026**:
50 stories — 3 heroes, 10 cards, 37 more in ALSO.

## The day

- **Macy's 100th Thanksgiving Parade postponed** — first time ever over
  weather; a storm brings 60 mph gusts to New York, parade moved to
  Saturday 28 Nov, 08:30 ET.
- **IRGC claims 2 tankers hit mines in Hormuz** — a supertanker carrying
  over 2M barrels among them; the claim is unverified.
- **Tariff shock fades, markets rebound** — STOXX +1.6% as new US levies
  will not stack on July tariffs; China faces 20%, the EU 15%.

Every story carries a literal tag: **[C] confirmed · [R] reported ·
[CL] claim / 25 Nov event**. Items marked [CL] happened on 25 Nov;
all others on 26 Nov. The DATE CHECK at the top of the image says so
plainly, and the footer lists what was deliberately left out
(COP31 failed 22 Nov, Shenzhou-24 launched 25 Nov, Cairo tanker blast
25 Nov, Cartagena hostages freed 25 Nov).

## Layout (V91)

Masthead → DATE CHECK → full-width timeline strip → left: tall world
map with 8 pins + pin index + ALSO in two columns → right: tall Macy's
hero (140 px art on top) + Hormuz band + tariff band + ten cards in
two columns × five rows → full-width footer.

## How it is built

- `gen.py` renders `entry.png` at build time with Pillow (1024×1024).
  Every string is measured with PIL font metrics and asserted to fit;
  nothing is silently truncated.
- `main.py` is standard-library only: it copies `entry.png` into
  `MAKEFUN_OUTPUT_DIR`. The grader runs stdlib-only, so `main.py`
  never imports Pillow. Run it locally with:
  `MAKEFUN_OUTPUT_DIR=out python3 main.py`.

## Verification

- `entry.png` sha256:
  `f43f76c56dc8b15958b52b8696d7cd242a748263e42cc1fe9133254effd21a5d`
- `entry.png` size: 199701 bytes (under the 1 MiB limit)
- `entry.png` dimensions: 1024×1024 px
- Rendered twice with `python3 gen.py`: identical sha256 both runs.
- Stdlib-venv simulation (venv without Pillow, different cwd, empty
  output dir, read-only repo copy): PASS, output sha256 matches.
- Story count: 3 heroes + 10 cards + 37 ALSO = 50.
- Regions covered: North America, the Gulf, Gaza, Ukraine, Russia,
  the UK, Germany, Thailand, Indonesia, China, and more.
- Sources: Reuters, AP, BBC, CNN, UKMTO, ONS, KCNA, FCC.
