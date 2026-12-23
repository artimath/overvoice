---
name: overvoice
description: Compose, audition, arrange and mix original scores through Overvoice Studio's local Blood MCP server or Mac executable. Use for synth patches, groove studies, drum programming, MIDI, private vocal cuts and WAV exports.
---

# Overvoice

## Start with a musical question

Write the change a listener should hear and the time it should happen. Listen to the last accepted mix. Preserve it. Test the same eight bars with one variable changed, then make a new full-length version. Compare at matched integrated loudness. Put the hook first in the handoff.

## Write a score

Use the local Overvoice MCP server. Read `songs`, `mixer` and `notes` before editing. `write_song` creates a new session. Pass a fresh song name, BPM, groove, swing and bars for a template. House, Half and Broken let you audition the same hook with different beats. Surge changes the second drop in a 76-bar song. A short study uses 1–16 bars.

For original music pass `chart` with bpm (65–220), bars (1–152, at most 298 seconds of score), swing (0–0.48) and nine tracks. Each track needs a unique name, instrument and notes array. Supply all nine parts even when some are silent.

| Slot | Synth | Alternative |
| --- | --- | --- |
| 1 | Felt modeled strings | Grand sample |
| 2 | Tines FM | |
| 3–4 | Mist wavetable pad, Opal pluck or Reed | Choose separately |
| 5 | Sub additive | |
| 6 | Kick sweep | |
| 7 | Crack drum | Snare sample |
| 8 | Alloy metal | Hats sample |
| 9 | Wash cymbal or rise | Ride sample |

Use zero-based quarter beats for at and length. Each note is like `{"at":1.52,"length":0.4,"velocity":0.83,"key":66,"pan":0.08}`. Keys are MIDI 24–103. Use velocity 0–1, pan −1 to +1 and lengths up to 32 beats. Use 36 for kick, 38 for backbeat, 37 for rim, 40 for ghost, 42/44/46 for hats, 49 for crash and 55 for riser. Enter actual performed times in a custom chart. The template applies swing to odd sixteenths before writing the score. Do not swing twice. Readback bar numbers start at 1. The notes page retains absolute positions and the original bar count.

## Make the parts agree

- Sketch a singable two-bar cell. Repeat its rhythm with one changed ending, then let the response occupy a gap. Try cutting the final note before adding another harmony.
- State the bass and top voice first. On a ii–V–I in C, try Dm9, G13 and Cmaj9. Hold F through the dominant and let it fall to E. Let C descend to B. Omit low roots in the right hand when the bass already has them.
- Check sustained notes across each chord change, including release tails and delayed entrances. Respect the absolute song bar. Audition a sustained minor second exposed against a third before keeping it. Passing tones need an arrival. Use contrary motion when two voices should separate, and unison when they should fuse.
- Keep the kick as a timing reference. Move hats and ghost notes first. Compare two, four and eight bars. Allow a short rest before a return. Reserve one rhythmic surprise for the second drop.

[Open Music Theory on ii–V–I](https://viva.pressbooks.pub/openmusictheory/chapter/ii-v-i/) and [counterpoint](https://viva.pressbooks.pub/openmusictheory/chapter/species-counterpoint/) offer exercises. Use them to generate alternatives.

## Design and verify sound

Pass `stack` to write_song for four additional saw parts. Spread ranges from 0–2, width 0–1, drive 0.25–3 and release 0.02–0.5 seconds. Horizon carries the chords. Crown adds an octave and delay. Spark follows the keys. Unison reinforces the lead. Mute each layer and identify what disappears. Check the actual engine and patch in mixer. A track title is insufficient evidence. For a synth-only render reject VCSL and unexplained Audio sources.

Use `print_mix` with solo or per-lane gains for checks. Use `finish` on write_song or print_mix for low_mid and presence in dB (±4), grit, warmth and deharsh (0–1). A bright, flat lead often needs a shorter filter envelope or less sustained unison. Give space a darker, delayed return. Check the vocal against the lead, then the whole mix in mono. Measure the decoded delivery file as well as the WAV. Keep private recordings, third-party presets and reference masters local.

For authorized vocal edits use the CLI `voice DIR EDIT INBOX` on a working copy. EDIT is a JSON object with clips and send. A clip has file (WAV basename), start/end in seconds, at in beats, level 0–2 and amount 0–1 for correction. Use clean 48 kHz stereo input. Start with amount 0 on speech. Cut breaths deliberately. Add voice.wav as a vocal lane in session.json before export. Keep the original recording.

[EDMProd on future bass](https://www.edmprod.com/how-to-make-future-bass-like-flume/), [Myloops on stacking leads](https://www.myloops.net/how-to-mix-layered-synth-leads) and [FabFilter on oversampling](https://www.fabfilter.com/help/pro-l/using/oversampling) cover useful listening tests. A meter cannot choose a hook.
