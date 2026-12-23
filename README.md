# Overvoice Studio

A small offline music workstation written in [Blood](https://github.com/anomalyco/blood). Play the included eight-bar piece, solo the instruments and change the mix. An agent can write a score, render stems, inspect the notes and print a 24-bit stereo WAV through the same executable.

## Play

Download the [Apple Silicon build](https://github.com/artimath/overvoice/releases/latest) for macOS 15 or later. This developer build is ad-hoc signed and unnotarized. macOS may block a downloaded copy. You can also build locally.

Open **Overvoice Studio**. The first launch sets up the library in `~/Music/Overvoice` and renders Starter if there are no sessions. Press **Play**. Click a section in the timeline to jump there. **M** mutes, **S** solos and **+/−** adjusts gain by 1 dB. **Apply mix** renders the changes. **Save** writes the mixer settings. **Export WAV** writes the exact playback buffer to `Bounce.wav`, or `Solo.wav` while solo is active. Those two filenames are reused. **Next song** switches sessions.

This is an offline mixer and score renderer. Changing the mix can pause the UI while it renders. The current app has no piano roll, live audio recording, plug-in hosting or real-time insert editing.

## Build and test

Use Blood 0.0.19, Apple command line tools and Python 3 for the integration checks. The build fetches the locked Blood packages and verifies 14 optional instrument samples against [the pinned bank manifest](Studio/Bank.tsv).

```sh
make -f Studio.mk studio-zip
open ".build/Overvoice Studio.app"
```

The default instrument set uses modeled strings, FM tines, two wavetable parts, additive bass, a pitch-swept kick, synthesized snare and metallic percussion. The four optional saw layers follow the score. Starter can be rendered with an empty sample bank. The sampled Grand, Snare, Hats and Ride alternatives come from [Versilian Community Sample Library](https://github.com/sgossner/VCSL/tree/c1ea7bcc3c7309650ab0da9d15c9cd1fbc4a4c7e), CC0. Original code is MIT licensed. The app also includes the [Blood license](BLOOD-LICENSE).

## Write music from an agent

Set the MCP command to the absolute path of `Overvoice Studio.app/Contents/MacOS/Overvoice Studio`, with the single argument `mcp`. It uses standard input and output. Set `OVERVOICE_HOME` to isolate a library. Only connect a client you trust with the contents of that library.

Call `write_song` with a fresh name and a set of musical decisions.

```json
{"song":"Crosscurrent","bars":8,"bpm":130,"groove":"Broken","swing":0.09,
 "stack":{"spread":0.8,"width":0.88,"release":0.16},"finish":{"presence":1.2}}
```

Then call `mixer` with `{"song":"Crosscurrent"}`. Each generated lane reports its engine, patch and audio fingerprint. Use `notes` to inspect up to 16 bars, `songs` to list sessions and `print_mix` to make a numbered WAV. For example, use `{"song":"Crosscurrent","gains":[{"lane":"Signal","db":-1.5}]}` to try a quieter melody. The stored session is unchanged.

For custom scores see [the composition guide](skills/overvoice/SKILL.md). Template studies accept 1–16 bars. A 76-bar arrangement uses the full form. `House`, `Half` and `Broken` give different first drops. `Surge` breaks up the second drop of the full arrangement. Short studies extract the first drop.

## Local files

```sh
studio="/Applications/Overvoice Studio.app/Contents/MacOS/Overvoice Studio"
song="$HOME/Music/Overvoice/Studio/Starter"
"$studio" open "$song"
"$studio" export "$song" "$HOME/Music/Starter.wav"
"$studio" midi "$song"
```

A session is a directory with `session.json` and equal-length 48 kHz stereo WAVs. `chart.json` holds the score. `song.mid` holds the nine scored parts. Effects, vocal audio and four layers derived from those parts stay in the WAV. After editing a chart in a working copy, run `"$studio" perform "$song" "$HOME/Music/Overvoice/Bank"` to render the instruments, MIDI and any attached stack again. A changed chart or swapped print fails verification. An imported WAV with no print record is labeled Audio. Keep session files outside the source tree.

[tests/reference.py](tests/reference.py) is an optional offline meter for audio you supply. It uses FFmpeg, NumPy and SciPy. Pass a filename or append `@45@60` to analyze seconds 45–60. The three loudness values are integrated LUFS, loudness range and true peak. Use listening tests for musical decisions.
