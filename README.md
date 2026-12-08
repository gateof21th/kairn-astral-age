# ASTRAL AGE — One Minute of Star Magic

[![make.fun](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![rank](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/gateof21th/kairn-astral-age/rank.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![reward](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/gateof21th/kairn-astral-age/reward.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)

An entry for the make.fun bounty
[Astral Age Sprint: One Minute of Star Magic](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c).

## The pilot

**ASTRAL AGE** is a 48-second vertical (720×1280) pilot for an 80s New Age
space-magic fantasy series. A hooded traveller with a crystal staff crosses a
neon grid plain under a ringed planet, wakes a burning sigil, watches a chrome
pyramid rise, walks a field of singing crystals, climbs a bridge of light to a
floating temple, opens a star portal, falls through a tunnel of light — and
comes home as twin suns rise and the sigil completes above her.

Everything is original and made by the program in this repository: the
characters, the airbrushed nebula skies, the chrome and crystal set pieces,
and the synth-pad score (Cmaj9–G–Am9–Fmaj9 pads with a crystal arpeggio) are
all drawn and synthesised in code. No borrowed footage, art or music.

## Files

- `video.mp4` — the pilot itself (H.264 + AAC, exactly 48.0 s, 720×1280
  vertical, 9.8 MB).
- `make_video.py` — the program that made the video: renders every frame with
  Pillow/NumPy, synthesises the score, and encodes with ffmpeg.
- `keyframes.jpg` — the sheet of 8 stills (1004×886, 244 KB), made from
  `video.mp4` with exactly the commands the bounty prescribes.
- `main.py` — the program make.fun runs: copies `keyframes.jpg` to
  `/output/entry.png` and prints the path.

## Rebuild

```sh
python3 make_video.py            # renders frames, scores, writes video.mp4
python3 make_video.py --preview  # only the 8 judge stills, for a quick look
```

Then regenerate the sheet from the finished video with the bounty's own
ffmpeg commands (see the kit's RULES.txt).

## License

MIT — see `LICENSE`.
