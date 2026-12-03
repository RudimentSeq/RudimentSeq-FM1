# RudimentSeq: changes to Felucca

This tree is a modified version of Felucca (https://github.com/hugelton/Felucca), GPL-3.0-only,
Copyright (C) 2026 Leo Kuroshita. The modifications are Copyright (C) 2026 RudimentSeq
(rudimentseq.com), released under the same licence, GPL-3.0-only. This file is the notice of
modification that section 5(a) of the licence asks for; the files changed carry a one-line
notice in their header as well.

Upstream base: Felucca commit 7435517 (2026-11-03, "fix(flash): recognize UC25HQ80 in newer
FM-1 units"), version v1.9.0.

## 2026-11-07 .. 2026-11-09: the rudiment layer

- New `firmware/src/rudi.c`, `firmware/src/rudi_data.h` (174 rudiments, generated from the
  RudimentSeq web app), `tests/rudi_test.c`.
- `core.h`: eight track parameters P_RUDION, P_RUDI, P_RUDPR, P_RUDPL, P_RUDSMA, P_RUDFEA,
  P_RUDNR, P_RUDNL (ids 106..113; P_E0 moved to 114, P_COUNT to 122).
- `params.c`: their descriptors; the SEQ page group gained the RUDI and RUDI 2 pages.
- `seq.c`: a track in rudi mode plays the rudiment's next hit at each step instead of its pattern.
- `project.c`: the rudiment settings persist with the project; `ui.c`, `ui_graph.c`, `ui_help.c`:
  the pages, the help lines and the step display in rudi mode.
- Tests: the suite's page, persistence, help and parameter-count pins updated; rudi_test added.

## 2026-11-09: MIDI out from the sequencer, rudiments, arpeggiator; SYNC

- `seq.c`: seq_note_on / seq_note_off send USB MIDI for sequencer, rudiment and arpeggio notes on
  the track's channel. With ARP on, the arpeggio is transmitted, not the held keys. Note-offs are
  sent on preset or engine change (arp_forget), MIDI All Sound Off / All Notes Off
  (`midi_control.c`), and the MIDI-in overflow path.
- `params.c`: the unused global G_SYNC became HOME > CLOCK > SYNC (OFF/ON): MIDI clock at 24 ppqn,
  Start and Stop, when the internal clock runs.
- `tests/scale_test.c`, `tests/ui_test.c`, `tests/rudi_test.c`, `tests/run_tests.sh`: the new truths.

## 2026-11-10: the web editor and its test; the fork's identity

- `web/editor.html`: the mock device knows the rudiment parameters and SYNC; the port filter
  accepts a device named RudimentSeq; page titles. `web/test_web.mjs`: the layout constants,
  a path fix for checkouts with spaces.
- `core.h`: RUDISEQ_NAME, RUDISEQ_VERSION, RUDISEQ_AUTHOR, RUDISEQ_URL. `ui_draw.c` (splash),
  `ui_menu.c` (about page and credits), `console.c` (banner), `editor.c` (INFO string): the fork
  names itself. `tools/build.py`: the USB product string, i.e. the MIDI port name, is RudimentSeq
  (FELUCCA_USB_PRODUCT in the environment overrides it). `tools/fm1_install.py`, `web/fm1ota.js`:
  the port filter accepts both names. `web/index_pkg.html`: titles.
- `README.md` is RudimentSeq's; Felucca's moved to `docs/FELUCCA-README.md`. `CREDITS.md`,
  `LICENSING.md`: this notice.

Unchanged: the update loader, the hardware layer (`firmware/bsp/`, MPL-2.0), the engines
(`firmware/engines/`, MIT), the package identity FM-1_900 and the USB ids, so Felucca's installer,
M-VAVE's updater and the recovery paths all still apply.

## 2026-12-03: LOOP and DIV on the PACK page (r0.1.9)

- `ui_input.c` pack_loop_turn, `ui_draw.c`: the PACK page's KNOB 3 is LOOP, the pack's count, 1 to 16: a pack of 16
  turned down to 3 is a pack of 3, its first three round and round, 6 or 9 widens it again (practice: a few rudiments
  looping, DIV slow). The slots past the count keep their rudiments (pack[] is 16 bytes and saves whole), so turning
  up brings them back; shrinking under the slot playing makes slot 1 the next (`rudi.c` rudi_pack_trim). Not a
  parameter (P_COUNT is full, core.h), so the column is drawn by hand and is not recorded or locked; the knob never
  empties a pack (REC's fill does). `ui_graph.c` graph_pack: the panel lists the count's rows only.
- `params.c`: KNOB 4 on PACK is the track's DIV, the PATTERN page's parameter (the lane's pace; RUDI 1X..4X divides
  it further), without holding SEQ. `core.h` RUDISEQ_VERSION r0.1.9.
- `tests/ui_test.c`: the PACK page's knobs; LOOP 3 of 16 loops its first three and 16 brings the rest back.
- `ui_tools.c` TL_RESET, `ui_layer.c`, `ui_help.c`: SEQ TOOLS gains RESET on F5 (its cell on the third row): the
  selected track's LEN, DIV, SWING and GATE at their defaults, the song's BPM 120 and swing 0; the steps, sound,
  lane and pack untouched; one undo of the track's part. `tests/seq155_test.c`: the tool and its undo.

## 2026-12-02: RESHUF shuffles at once (r0.1.8)

- `rudi.c` rudi_pack_reshuf: CHAIN RESHUF shuffles the pack the moment the knob picks it (`ui_input.c` edit_param, "PACK
  RESHUFFLED"), at every click further clockwise once at RESHUF (the knob's end is a reshuffle button) and at every PLAY
  (rudi_restart), as well as at the end of every lap as before. A lap of 16 slots x REPS
  passes is many bars, so the first shuffle used to come long after the knob turn and looked like none. A pack of one
  is left alone. `core.h` RUDISEQ_VERSION r0.1.8; the guide and README say so.

## 2026-11-25: PACK, a pack of rudiments the lane walks (r0.1.7)

- `core.h` track_t pack[16] / npack: each track's pack of rudiments; P_RUDCH CHAIN (OFF / ON / RESHUF) and P_RUDREP REPS
  (1..8), the two last parameter ids there can be (P_COUNT 127: a motion record's id has 7 bits). `rudi.c` rudi_pack_step:
  when a pass of the rudiment ends (its hit 0 is next) and CHAIN is on, after REPS passes the next slot's rudiment becomes
  RUDMT; past the last slot the first again, RESHUF shuffling the pack first (the lane's dice). rudi_restart: PLAY starts a
  lap from slot 1. rudi_pack_jump / rudi_pack_pos for the UI.
- `params.c`: the PACK page after RUDI 3 (CHAIN, REPS; GR_PACK). `ui.c` pk, pack_page_on / pack_keys_on (song.grid 5: the
  keys silent, `ui_name.c` keys_mode, `seq.c` keyboard_block). `ui_input.c` pack_keys: REC tapped on the page fills the
  pack (rec_tap; no arming): the white keys are the bank's rudiments as in RUDI KEYS (rk's bank, the black keys change
  it), each tap writes the next slot and plays it, the 16th, REC again, another page or track ends it (nothing tapped:
  the pack stays). Not filling: a white key jumps to its slot (CHAIN off too), black key 1 shuffles (Fisher-Yates, the
  UI's dice), black key 2 deals 16 different rudiments of the 174; each takes the undo copy first (pack_undo:
  ui_tools.c tl_undo_take + undo.rudi). `ui.c` undo: the pack is copied with the steps and swapped with them (SAVE
  held). pack_leds: the slot playing's white key (filling: the bank's). The REC LED lit while filling.
- `ui_graph.c` graph_bank (the bank panel, out of graph_rudi), graph_pack: the 16 slots in two columns, numbered, the
  slot playing filled (CHAIN off: the first slot holding RUDMT); filling: the bank; empty: how to fill it. `ui_help.c` PACK.
- `project.c`: the packs are saved. MOTION_MAX 112 -> 88 (core.h) makes the room: byte 67 bit 0 (PROJ_FL_PACK) says the
  motion block holds 88 records and the four packs (17 bytes each) follow it; a FUN10 without the flag (r0.1.6 and before)
  loads its first 88 records (proj_motion_old) and no packs; 127 parameters by count. 1 byte to spare before MIDI IN's.
- `core.h`: RUDISEQ_VERSION r0.1.7; track_t's pad (rsv_sz) resized. `web/editor.html`, `test_web.mjs`, `EDITOR_PROTOCOL.md`:
  CHAIN, REPS (117, 118), P_COUNT 127, P_E0 119. `tests/ui_test.c` test_pack (9 checks), the SEQ page cycle has PACK;
  `tests/project_test.c`: the layout, the pack round trip, an old block of 100 records loads 88; `tests/ui_render.c`:
  pack, pack_fill, pack_empty.

## 2026-11-25: RUDI KEYS, the keyboard picks the rudiment (r0.1.6)

- `ui.c` rk, rudi_keys_on: on a RUDI page while the selected track's RUDI is on the keys are the rudiments'
  (song.grid 4; `ui_name.c` keys_mode; `seq.c` keyboard_block mutes every key, as NAME). `ui_input.c` rudi_keys:
  a white key F3..G5 sets RUDMT to the bank's rudiment at once (the lane takes it on its next hit); let go within
  500 ms it stays, held longer it goes back to the one before (RK_HOLD_MS); a black key F#3..F#5 picks the bank
  (11 of 16); the bank follows RUDMT when the knob moves it; the last bank's empty keys say NO RUDIMENT THERE.
  rudi_leds: the rudiment's white key and the bank's black key lit. `ui_graph.c` graph_rudi: for 2.5 s after
  any of these keys the panel shows the bank's 16 short names with the keys' letters, RUDMT's
  filled, two columns of eight rows (the bank: the lit black key).
- `core.h`: RUDISEQ_VERSION r0.1.6. `tests/ui_test.c`: test_rudi_keys (7 checks); `tests/ui_render.c`: two scenes.

## 2026-11-23: STYLE FLAT MAX / LINE MAX, the text at full (r0.1.5)

- `gfx.c` ux.hi, ST_MAX: ui_style 3 / 4 = FLAT / LINE with MID set to TEXT and DIM to MID's blend (palette_set);
  `ui_draw.c` style_apply maps them; `settings_persist.c` keeps 3 and 4 (2 still PIXEL = LINE, above 4 FLAT);
  `menu_items.c` STYLE has four values. The FM-1's backlight is a plain on / off pin shared with the key
  matrix (no PWM), so brightness itself cannot be raised: this is the daylight option. `ui_layer.c` lc_fill:
  the quick layers' cell names (SEQ TOOLS, GLO, FX, EDIT, REC) in TEXT too, not THEME (on GREY a 70 % grey
  beside the header's white: what Jem saw).
- `core.h`: RUDISEQ_VERSION r0.1.5. `tests/ui_test.c`: test_style_max; the STYLE ladder test covers four values.

## 2026-11-20: PRINT TO any track (r0.1.4)

- `ui_tools.c` tl_print takes a source and a destination track; tl_print_to: a black key 1..4 in SEQ TOOLS
  while the selected track's RUDI is on prints its lane into that track (the destination's LEN, its own RUDI
  OFF, the undo copy taken of it: SAVE held undoes it there); the source lane keeps rolling. Its own black
  key does what E4 does. "PRINTED n HITS TO T3".
- `ui_layer.c`: the SEQ layer's black keys 1..4 dispatch to tools_print_to while RUDI is on (before a DRUM
  track's lane pick); the lanes row shows T1..T4 (a DRUM track: in place of lanes 1..4; a melodic track:
  four cells with the track icons); the LEDs breathe for them.
- `core.h`: RUDISEQ_VERSION r0.1.4. `tests/ui_test.c`: test_rudi_print_to (into T3, undo there, own key).

## 2026-11-20: PRINT, and the hands' notes by name (r0.1.3)

- `ui_tools.c` tl_print: SEQ TOOLS' E4 (BEAT's key) is PRINT while the track's RUDI is on: the lane's next
  LEN steps become the track's steps, from the top of the sticking, with the rate (2X..4X: the hit, then
  TIEs), PRB and SMART rolled on the lane's own dice, the velocity model (an accent a step accent), RUDI 3's
  notes as they fall; on a DRUM track the notes on a lane's note become that lane's hits. Then RUDI OFF.
  "PRINTED n HITS"; SAVE held undoes it and brings the lane back (`ui.c` undo_swap: UNDO_PAT with
  undo.rudi swaps P_RUDION..P_E0-1 too). `rudi.c`: rudi_fires and rudi_vel, shared with rudi_step.
- `ui_layer.c`: the cell says PRINT (the steps icon) while RUDI is on; `tests/ui_render.c`: two scenes.
- `params.c`: NTE R and NTE L show the note by name with its octave (D2 for 38); `web/editor.html` the same.
- `core.h`: RUDISEQ_VERSION r0.1.3. `tests/ui_test.c`: test_rudi_print (1X, 2X, RUDI 3, PRB 0, undo, redo).

## 2026-11-19: STOP TO SAVE on the card (r0.1.2)

- `ui.c` act_stop, `ui_draw.c`: when the picked action is a save and the transport runs, the card
  says STOP (accent) in place of a dark OCT+ keycap, and the footer's hint row reads
  "[PLAY] STOP TO SAVE", lit; both go back when the transport stops. The 2 s message stays.
  (Jem saved nothing for a day because the dark keycap said nothing.)
- `core.h`: RUDISEQ_VERSION r0.1.2 (ABOUT, splash, console, editor INFO).
- `tests/ui_test.c`: the card's text while playing and after the stop, PROJECT and USER pages.
- Built and flashed as one package (FM1-flashes flash 15, md5 028d78bc), tried on the FM-1, released as
  r0.1.2 with those exact bytes.

## 2026-11-19: release r0.1.1

- The three 2026-11-18 sections below, built and flashed as one package (FM1-flashes flash 14,
  md5 19de5c94), run on the FM-1 for a day and released as r0.1.1 with those exact bytes. The
  firmware's own version string (RUDISEQ_VERSION, MENU > SYSTEM > ABOUT) still reads r0.1 in
  this build; it is bumped with the next one rather than reflashing an untested image.
- `docs/QUICK-GUIDE.md`: the RUDI 3 page and the SEQ page cycle; `README.md`: status r0.1.1.

## 2026-11-18: RUDI 3, random notes on the track's scale

- Three track parameters after NTE L: `RNG R`, `RNG L` (0..24 semitones; 114, 115) and `CHG` (%, 116; default 100):
  with a range, the hand plays a random note of the track's scale (SCL: ROOT, SCALE; CHR = chromatic) between its
  NTE and NTE + RNG, drawn anew on CHG % of its hits and kept on the rest (`rudi.c` rudi_note, scale_has; `seq.c`
  declares scale_mask ahead of the include). The engine ids move from 114..121 to 117..124: P_E0 117, P_COUNT 125.
  Projects and user sounds of before load by count as always (the new three take their defaults, motion ids move
  with P_E0); MOTION_MAX 114 -> 112 makes room in the fixed project store (4 bytes spare). A new SEQ page, RUDI 3
  (K4 empty); `ui_help.c`; `web/editor.html` (its table, P_COUNT, P_E0); the tests' pins; `tests/rudi_test.c`: T4.

## 2026-11-18: RUDI 1X .. 4X, the lane's rate

- `params.c`: RUDI (K1 of the RUDI page) is OFF, 1X, 2X, 3X or 4X instead of OFF / ON: the lane steps every 1..4
  steps of its track (`rudi.c` rudi_step: skip; the hit holds through the skipped steps). 3X on a 1/16 track is the
  dotted-eighth feel the track's DIV cannot give. Stored values 0 / 1 mean what they did. `ui_graph.c`: the rate in
  the card's header; `ui_help.c`; `web/editor.html`: the editor's list. `tests/rudi_test.c`: T3 at 3X.

## 2026-11-18: a saved sound carries its rudiment

- `upreset.c` (up_load): a user sound saved while RUDI was on brings the eight lane values (RUDI, RUDMT, NTE R / L,
  PRB R / L, SMART, FTHR) with it. Before, the lane was `param_kept` on every load, so SAVE on a paradiddle bass
  stored the lane (the record always held it) but loading the sound left the track's lane as it was: on a fresh
  track or after power-on the sound came back without its rudiment. A sound saved with RUDI off, and every Felucca
  record, still leaves the lane alone. `ui.c`: SAVE held (undo) swaps the lane back too (undo.rudi).
- `tests/rudi_save_test.c`: the project and user-sound round trips of the lane, the undo, STOP TO SAVE.

## 2026-11-12: the splash

- `firmware/src/ui_draw.c` draw_splash: a new power-on screen in the web app's colours (a paradiddle in the two hands'
  colours, the name in the large face, the version, the upstream and its maker), not the saved palette;
  `tools/gen_aa_font.py` L_CHARS: the large face gains the name's eight lower-case glyphs.
- `firmware/src/gfx.c` glyph: a lower-case letter a face has is drawn as itself; the capital stands in only for one it
  lacks (the large face had none; it keeps mapping the rest).
- `firmware/src/main.c`: the splash stays RUDISEQ_SPLASH_MS (2.5 s, was 0.4 s; `firmware/src/core.h`); a key or
  button after 0.5 s ends it, and is waited out before the UI reads it.
- `platforms/host/felucca_host.c`, `platforms/sdl/felucca_sdl.c`, `platforms/libretro/lr_check.c`,
  `platforms/web/emu_test.mjs`, `tests/ui_render.c`: follow the new length and layout; the GREY / MONO pixel lint
  skips the splash (its colours are fixed in every palette).

## 2026-11-12: CI

- `platforms/web/emu_test.mjs`: the controller-knob checks boot their devices past the 2.5 s splash (they turned the
  knob under it).
- `firmware/src/params.c`, `firmware/src/ui_draw.c`: a rudiment's name is free text to the layout lint (fmt_free), so
  a long one may ellipsise on its card, plain and MENU > LARGE, like a preset name. No change on the screen.

