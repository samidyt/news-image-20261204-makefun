# The World in One Day — Friday, 4 December 2026

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/samidyt/news-image-20261204-makefun/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/samidyt/news-image-20261204-makefun/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

An entry for the [make.fun "Sum up 4 December's world news in one image"](https://make.fun/bounty/news-image-20261204)
bounty. `main.py` (Python 3.13, standard library only) reads `news.json` and
draws a 1024×1024 newspaper front page — masthead, lead story, four story
cards, an ALSO strip and a footer — with an embedded 5×7 bitmap font, and
writes it as a PNG to `$MAKEFUN_OUTPUT_DIR/entry.png`.

The day's news, as first reported on Friday 4 December 2026:

- **Lead:** President Trump breaks ground on TSMC's fifth Phoenix chip
  plant, part of a $265 billion US chipmaking push.
- **Asia:** Kim Jong Un returns home at dawn after his first state visit
  to China, following talks with Xi Jinping in Beijing.
- **Europe:** Allies meet in Paris to step up boarding inspections of
  Russia's shadow-fleet tankers.
- **Culture:** A Pakistani drama premieres on Netflix worldwide as India
  asks the streamer to keep it off Indian screens.
- **Economy:** India's central bank is set to decide on rates as
  inflation bites.

## Run it

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

The output is deterministic: two runs produce byte-identical PNGs.
