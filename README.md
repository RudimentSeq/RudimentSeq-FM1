# RudimentSeq for the M-VAVE FM-1

[![License: GPL-3.0-only](https://img.shields.io/badge/license-GPL--3.0--only-blue.svg)](LICENSE)

**The first groovebox firmware with drum rudiments built in.** RudimentSeq is a modified
[Felucca](https://github.com/hugelton/Felucca), Leo Kuroshita's open firmware for the M-VAVE FM-1.
Everything Felucca does is still here. On top of it, every track can play a rudiment instead of a
step pattern: the FM-1 becomes a rudiment groovebox with up to four rudiment lanes.

RudimentSeq began as a web app ([rudimentseq.com](https://rudimentseq.com)). This is its brain
rewritten in C for a 30-dollar synth.

## What a rudiment lane does

Turn **RUDI** on for a track (SEQ, second page) and the track stops reading its 16 steps. At every
step (or every 2nd, 3rd or 4th step: RUDI 1X to 4X) it plays the next hit of the chosen rudiment instead: right hand on one note, left hand on
another, with the accents, ghosts and grace notes of the real sticking.

- **174 rudiments**: the 40 PAS standard rudiments and the extended set of the web app, from a
  single stroke roll to flam paradiddle-diddles, in 16ths or triplets.
- **Hand notes** (NTE R / NTE L, shown by name: D2 is the kit's snare): any two notes of the DRUM kit, or
  of any engine, or two notes on external gear over USB MIDI.
- **Hand probability** (PRB R / PRB L): thin out one hand to open up the groove.
- **Random notes on the scale** (RUDI 3: RNG R / RNG L, CHG): a hand wanders over up to two octaves above
  its note, on the track's SCL scale, picking anew on CHG % of its hits. A bass that walks, a kit that roams.
- **RUDI KEYS** (the RUDI pages while RUDI is on): the 16 white keys are 16 rudiments, the 11 black keys the
  banks of 16: tap to switch and stay, hold to play one while held. Jam rudiments live, any jump; the panel shows
  the bank's names, the LEDs the current rudiment and bank.
- **PACK** (SEQ's page after RUDI 3): a pack of up to 16 rudiments per track, in the order you tapped them in
  (REC on the page, then the keys as in RUDI KEYS). CHAIN ON walks it, each rudiment for REPS passes, round and
  round; RESHUF shuffles the pack when picked (and at every further click of the knob), at PLAY and at every lap. Black key 1 shuffles it, black key 2 deals 16 new ones from
  all 174, a white key jumps to a slot; SAVE held undoes a shuffle, a deal or a fill. Saved with the project.
  KNOB 3 LOOP is how many of the pack play, 1 to 16 (a pack of 16 turned down to 3 loops its first three; the
  rest come back when turned up), KNOB 4 the track's DIV, the lane's pace: a few rudiments round and round, slow.
- **RESET** (hold SEQ, F5): the way back when LOOP, DIV and the clock have wandered: the selected track's LEN 16,
  DIV 1/16, swing 0 and gate, the song's 120 BPM and swing 0; steps, sound, rudiment and pack untouched, one undo.
- **STYLE FLAT MAX / LINE MAX** (MENU > DISPLAY > STYLE): every label, unit and note letter in the full text
  colour instead of a 70 % blend, and the quick layers' cell names (SEQ TOOLS, GLO, FX) in it too, for the LCD in
  daylight (the backlight has no dimmer: it is always at full).
- **PRINT** (SEQ held, E4 while RUDI is on): the lane's next LEN steps written into the track's steps,
  as they would have played, RUDI off: a fixed loop of up to 64 steps (4 bars at 1/16, 8 at 1/8) that every
  step tool can work on. SAVE held brings the lane back. **PRINT TO**: the black keys 1 to 4 print the
  lane into track 1 to 4 instead (that track's LEN, its own RUDI off), and the lane keeps rolling where it is.
- **SMART**: a 128-step cycle of scenes that raises and lowers the density on its own.
- **FTHR**: feathering, the ghost notes get quieter the higher it goes.
- **Four lanes**: each of the four tracks has its own rudiment, notes and settings. Two lanes on two
  kits, a paradiddle on a bass line, a roll on the hats: rudiments are a rhythm distributor, not only
  a drum exercise.

Rudiment settings save with the project and come back at power-on. A sound saved with SAVE while RUDI is on
(a named user sound) carries its rudiment too: load it on any track and the lane comes back with it.

## MIDI out (new in this firmware)

Felucca transmits the panel keys over USB MIDI. RudimentSeq also transmits what the sequencer,
the rudiment lanes and the arpeggiator play, on each track's channel (ROUTE), and never leaves a
note hanging on external gear (preset changes, engine changes and MIDI panic all send note-offs).
HOME > CLOCK > **SYNC** sends MIDI clock, Start and Stop at 24 ppqn when the FM-1 is the clock
master. The FM-1's TRS jack is MIDI in only; MIDI out is over USB.

## Install

**Quick guide:** [docs/QUICK-GUIDE.md](docs/QUICK-GUIDE.md) has every button, knob and quick-layer key of Felucca plus the RUDI pages on three pages; a printable PDF is attached to each release.

The FM-1 connects by USB; no extra hardware. Installing any firmware is at your own risk.

- Web installer: https://rudimentseq.github.io/RudimentSeq-FM1/ (Chrome or Edge, Web MIDI; the same page as Felucca's, built from this tree by `web/make_site.py`).
- From this tree, after [building](BUILDING.md): `python3 tools/fm1_install.py build/felucca.fwsc`
  (the package is named after upstream; the device reports itself as **RudimentSeq** on the MIDI
  bus and as FM-1_900 to installers, like Felucca).
- A complete backup from the terminal, before changing firmware: `python3 tools/fm1_backup.py FILE.json` (the
  current music, saved music, sound banks, samples and settings, the same file the web installer saves; restore it
  from the web installer or editor page).
- Going back: the installer's **Return to official V15**, or M-VAVE's own updater (FM1.dmg, stock
  V16). RudimentSeq keeps the stock OTA loader, as Felucca does.

Felucca's installer and web editor work with a RudimentSeq device: they accept both names.

## Status

r0.1.7, built on Felucca v1.9.0. Tested on one FM-1 (hardware revision with the UC25HQ80 flash).
The host test suite runs green but for one upstream text-spacing check. Please report problems in
the issues of this repository (https://github.com/RudimentSeq/RudimentSeq-FM1), not to Felucca's author. Contact: jem@rudimentseq.com.

Not yet here: a factory demo project that boots into two rudiment lanes; the rudiment list on the
web editor's pages. See [CHANGES-RUDIMENTSEQ.md](CHANGES-RUDIMENTSEQ.md) for what changed and when.

## Build

[BUILDING.md](BUILDING.md), unchanged from upstream. On a Mac the asset generators want Python 3.12:
`PYTHON=python3.12 bash build.sh`. The product string of the USB port is a build setting:
`FELUCCA_USB_PRODUCT=Felucca` builds a device that calls itself Felucca.

## Credits and licence

RudimentSeq is a modified Felucca. Felucca is Leo Kuroshita's
([@kurogedelic](https://github.com/kurogedelic), [Hügelton Instruments](https://hugelton.com));
its own README is kept at [docs/FELUCCA-README.md](docs/FELUCCA-README.md), its credits in
[CREDITS.md](CREDITS.md). The rudiment layer (`firmware/src/rudi.c`, `rudi_data.h`) and the
other changes are listed in [CHANGES-RUDIMENTSEQ.md](CHANGES-RUDIMENTSEQ.md).

GPL-3.0-only, like Felucca: the full source of this firmware is this repository. See
[LICENSE](LICENSE) and [LICENSING.md](LICENSING.md). NO WARRANTY.
