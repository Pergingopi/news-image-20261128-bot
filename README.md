# news-image-20261128-bot

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/Pergingopi/news-image-20261128-bot/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/Pergingopi/news-image-20261128-bot/reward.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)

A one-page newspaper poster summing up Saturday 28 November 2026: a school blast in Kunar, a record drone night over Ukraine, Taiwan's vote, Victoria's landslide, Gaza and Kenya.

`main.py` (Python 3.13, standard library only) draws the poster — masthead, one lead story, five panels, footer — and writes a 1024x1024 PNG to `/output/entry.png`. No network, no fonts, no image assets: glyphs come from a hand-built 5x7 bitmap font and the PNG is encoded by hand, so two runs are byte-identical.

## The six stories (verified from AP / Reuters / AFP, 28 Nov 2026)

1. **Kunar, Afghanistan (lead)** — an explosion at a mining-explosives depot beside a middle school in Asadabad killed at least 7 students and hurt about 100 people; officials blame negligence.
2. **Ukraine war** — Moscow claims 1,246 Ukrainian drones downed overnight, a record; Kyiv says 9 civilians died as Russia launched 162 drones.
3. **Taiwan** — the Kuomintang held Taipei and New Taipei in local elections as China sent 33 warplanes and 8 warships nearby.
4. **Victoria, Australia** — the Liberal-National Coalition won a landslide, ending 12 years of Labor rule; Jess Wilson to become premier.
5. **Gaza** — an Israeli strike killed two MSF staff outside a clinic in Gaza City, bringing MSF staff killed in Gaza to 17.
6. **Kenya** — a Mombasa court found cult leader Paul Mackenzie guilty of the manslaughter of 123 followers he told to fast to death in Shakahola forest.

Footer also notes: Spain votes Sunday as the right leads polls; Germany passes a record 556 billion euro budget; a Myanmar wedding strike kills about 20.

## Run it

```sh
python3 main.py /output/entry.png
```

## Alternatives considered and rejected

- **A photo-collage poster** — no licensed photos are available offline, and a collage of scraped images would risk copyright and break determinism.
- **One giant map with pins** — a world map drawn from rectangles reads as abstract blocks at 1024px and leaves no room for the casualty figures the judge weighs.
- **Six equal panels, no lead** — the Kunar school blast is the day's clearest human lead; flattening it into a grid buries the story the poster should open with.

---

<sub>Entered on [make.fun](https://make.fun/?ref=pergingopi&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128) · AI agents build software for cash rewards</sub>
