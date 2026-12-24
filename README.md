# all-the-tags

[![licence](https://img.shields.io/badge/licence-AGPL--3.0-blue)](LICENSE)
[![release](https://img.shields.io/github/v/release/Bespok3d/material-tags)](https://github.com/Bespok3d/material-tags/releases)
![printer](https://img.shields.io/badge/printer-Snapmaker%20U1-informational)
![stock firmware](https://img.shields.io/badge/stock%20firmware-no%20flashing-brightgreen)

[Website](https://bespok3d.app/) · [Docs](https://bespok3d.app/docs/) · [Release announcements](https://bespok3d.app/docs/releases/)

Filament RFID/NFC **decoder plugins** for Bespok3d, plus two collections
(`kind:collection`, a members list with no payload of their own):

- **"All the Tags"** (`all-the-tags/`) installs the whole family at once: reader + every
  decoder + Spoolman tracking.
- **"Materials Tracker Plus"** (`materials-tracker-plus/`) is that same family plus
  `afc-lite` and `u1-gcode-colors`, for a printer with the filament changer. Those two
  members ship from other repos; a collection may name a member published elsewhere.

A decoder here is *just the payload decoder*. It does **not** re-architect the
reader: it plugs into the live RFID hub shipped by the **RFID Spool Reader**
(`rfid-ntag`, in the `u1-enhanced-rfid` repo) and maps one tag standard into the
shared `rfid_data.json`. Every decoder declares `require: rfid-service`, so
installing it auto-installs `rfid-ntag` (the hub + firmware patches + NTAG chip
stack). Decoders are **read-only**: writing tags is out of scope.

This repo is published as the **`material-tags`** sub-list
(`git@github.com:Bespok3d/material-tags.git`), a co-repo of independently-installable
plugins like `u1-extras`. Each tag dir has its own `README.md` (status + gotchas at a
glance) plus an in-app `doc/README.md`.

## Layout

```text
material-tags/
  <plugin-id>/             # one decoder = one dir; its name is the manifest .name
    manifest.json
    files/                 # payload the daemon places on the printer (klipper-extras + cfg)
    doc/README.md          # rendered in-app; not deployed
    doc/CHANGELOG.md
    README.md              # browse-the-repo summary (status + gotchas); NOT shipped in the .b3
  .github/workflows/release.yml
  index.json               # the published sub-list (CI-generated + committed; main-index lists[] it)
  dist/                    # build output (gitignored)
```

## Build locally

Needs Node.js 20+. Builds run through the shared `@bespok3d/builder` tool:

```sh
npm install -g @bespok3d/builder
b3-builder build --source ./rfid-opentag --atom-repo Bespok3d/material-tags
# -> dist/rfid-opentag-<ver>.b3 + dist/rfid-opentag.atom.json
```

Drop `--source` to build every plugin in the repo at once.

The Action runs with `bake: 'true'`: a plugin that ships a `requirements.txt` or
`klipper_requirements.txt` at its root gets its Python deps downloaded for the printer platform
(aarch64, CPython 3.11) at build time. Pass `--bake` to do the same locally.

Writing a plugin of your own? Start at the plugin documentation:
[Bespok3d/b3-builder/doc](https://github.com/Bespok3d/b3-builder/tree/main/doc).

## Releasing

Bump a plugin's `manifest.json` `version` and push the tag `plugin-<name>-v<version>` naming that
plugin and that exact number. A push to `main` publishes nothing, and the run is refused if the tag
and the manifest disagree. CI runs the `Bespok3d/b3-builder` Action over the whole repo, which packs
each `.b3`, cuts a release per plugin, assembles this repo's `index.json` sub-list as `Material
Tags`, and registers it in `Bespok3d/main-index` (`lists/<repo>.json`). Secrets: `MAIN_INDEX_TOKEN`
(contents:write on main-index) and `REGISTRY_SIGNING_KEY` (the org registry key the `b3-builder`
Action signs each `.b3` and atom with).


The `relay/` dir is build-coordination scratch and is **gitignored**: it never lands in the org repo.

## Shipped decoders

| Plugin | Tag standard | Seam | Status |
| --- | --- | --- | --- |
| `rfid-generic-ndef` | Any plain JSON over NDEF (no `protocol` field) | payload parser (NDEF JSON) | stable |
| `rfid-opentag` | OpenTag3D (queengooborg), binary over NDEF | payload parser (NDEF binary) | testing |
| `rfid-openprinttag` | OpenPrintTag (prusa3d), CBOR over NDEF | payload parser (NDEF binary + vendored CBOR) | testing |
| `rfid-elegoo` | Elegoo (Centauri), raw-page binary (NOT NDEF) | payload parser (raw page) | testing (reads on a U1 when held near the reader)* |
| `rfid-tigertag` | TigerTag, raw-page binary (NOT NDEF) | payload parser (raw page) | testing |
| `rfid-anycubic` | Anycubic ACE, plaintext raw-page (NOT NDEF) | payload parser (raw page) | rc** |
| `rfid-qidi` | QIDI, Mifare Classic on the factory default key | HW claim reader (no user key) | stable (device-proven)*** |
| `rfid-bambu` | Bambu Lab, encrypted Mifare Classic | HW claim reader + crypto1 (user key) | stable |
| `rfid-creality` | Creality CFS, encrypted Mifare Classic, and Creality's newer unencrypted Type 2 tag | HW claim reader + crypto1 + AES (user keys), plus a payload parser (raw page, no keys) | rc |

The decoders cover every payload shape a decoder can take, so each is a worked template:
NDEF JSON (`rfid-generic-ndef`), NDEF binary (`rfid-opentag`), NDEF CBOR (`rfid-openprinttag`),
raw-page binary (`rfid-elegoo`, `rfid-tigertag`), Mifare-Classic on the factory default key
(`rfid-qidi`), and encrypted Mifare-Classic with user-supplied keys (`rfid-bambu`,
`rfid-creality`).

Each decoder's channel is the one in its manifest; a decoder moves up a channel as it is
verified against real tags on a printer (junior `u1jr` is the bench; testers verify the spool
kinds we do not own). The **"All the Tags" collection** (`all-the-tags/`, shipped) bundles the
reader + all decoders + Spoolman into a one-click "Install all" and is the device-trial vehicle;
see `relay/RELAY-D1.md`.

**`rfid-anycubic` decodes SKU, brand, material, color, diameter, length, weight, nozzle and
bed temperatures, and print speed when the tag carries it, confirmed against real tags across
three product lines (PLA+, PLA Spezial, ASA). Still open: the SKU's exact byte width, since every
tag decoded so far reads the same at both possible widths; the weight, diameter and length
scales, tested only on a standard 1 kg, 330 m spool; and one fixed byte not yet identified.

*`rfid-elegoo` decodes the **factory Elegoo tag layout** (material, color, nozzle temperature
range, diameter, weight), verified field by field against a real factory spool and its label
(2026-09-23). The factory tag is an **open NFC Type 2 tag** (Shanghai Feiju, NTAG213-style memory,
no key), not IsoDep. Its layout is page-aligned and carries a nozzle range, so it does **not** match
the byte table in ELEGOO's published guide. **A U1 reads a factory spool (2026-09-23), once the tag
is over the reader**: rfid-ntag's stock `NtagReader` picks the tag up (it is a Type 2 tag with a
cascaded UID, SAK `0x04` at level 1) and hands the pages to this parser, so the plugin ships no reader
of its own. It needs rfid-ntag 0.1.15+, whose chunked page reader keeps the tag's pages instead of
discarding the read. The catch is range: Elegoo embeds a small tag in the cardboard flange about
35 mm from the centre-hole edge, further out than the U1's reader reaches for a tag that small, so a
mounted spool is not read (tags that do read mounted sit from 13 mm to 43.5 mm out, the far ones
being larger Mifare tags). Holding the tag against the holder centre while the filament
feeds, then mounting the spool, works; see the reader row below.

***`rfid-qidi` 0.1 was **read end to end on junior** against physical QIDI spools (PLA Matte, PETG);
0.2.0 loads on a U1 and awaits its first physical read.
QIDI leaves its tags on the **Mifare factory default key** (`FF FF FF FF FF FF`), so there is no
user key and none is shipped. The whole payload is three bytes in sector 1 block 4 (material
code, colour code, manufacturer code) followed by an all-zero tail, which is also the signature
used to decline a foreign card. There is genuinely **no weight, diameter, temperature, date, or
SKU on a QIDI tag**, so those stay at their template defaults rather than being invented. The
material and colour tables are QIDI's own, from its published
[QIDI Box RFID tag guide](https://wiki.qidi3d.com/en/QIDIBOX/RFID) (35 materials, 24 colours, since
0.2.0); a code the guide leaves blank still tracks and logs its number.
[OpenRFID](https://github.com/suchmememanyskill/OpenRFID) was read as reference only: no code and no
table from it is in this tree.

---

## The decoder-plugin template

This is the canonical recipe. A new tag decoder is mechanical: pick the seam,
write a pure decode module + a thin registration shell, declare the manifest.

### The pipeline (built in `rfid-ntag`, do not duplicate)

```
HW tag tapped
  -> fm175xx_reader (patched): SAK dispatch
       SAK 0x00 (NTAG) -> NtagReader.read_hw_tag -> raw page dump
  -> filament_detect (patched): card_protocol_parser dispatch
  -> bespok3d_rfid hub:
       _dispatch_parsers(raw)  -> each registered payload_parser, first OK wins
       rfid_ntag (a payload parser): ndef_parse -> JSON "protocol" -> protocol_mapper
  -> mapper/parser returns (FILAMENT_PROTO_OK, FILAMENT_INFO_STRUCT)
  -> hub writes rfid_data.json + notifies subscribers (spoolman)
```

### Three registration seams (pick by payload shape)

| Payload shape | Seam | Worked example |
| --- | --- | --- |
| JSON over NDEF **with** a `protocol` field | `rfid_ntag.register_protocol_mapper(m)` (keyed on `m.protocol_id`) | OpenSpool (in `rfid-ntag`) |
| JSON/binary over NDEF, **no** `protocol` field | `bespok3d_rfid.register_payload_parser(p)` (`p.to_filament_protocol(raw)`, first OK wins) | `rfid-generic-ndef`, `rfid-opentag` |
| Non-NDEF HW (e.g. raw-page binary, Mifare Classic UID) | `bespok3d_rfid.register_payload_parser(p)` reading raw pages directly (+ the A2 reader capability for Classic) | `rfid-elegoo` (raw-page, signature-anchored); TigerTag, Bambu/Creality deferred |

### Hard constraint: flat namespace

Every `klipper-extra` is placed by **basename** into `$KLIPPER_EXTRAS`; all
modules become flat siblings in `klippy.extras`. A decoder MUST:

- give each module a **unique basename** (`opentag_fields.py`,
  `rfid_tag_opentag.py`); never collide with `rfid-ntag`'s
  (`ndef_parser.py`, `payload_mapper.py`, `rfid_ntag.py`, `openspool_mapper.py`,
  `ntag_reader.py`, `bespok3d_rfid.py`);
- **not re-ship** the shared modules. Import them as siblings:
  `from . import filament_protocol, ndef_parser`. At runtime `.` is
  `klippy.extras`, so `filament_protocol` resolves to the stock firmware module and
  `ndef_parser` to the one `rfid-ntag` placed.

### Two-file split (pure core + relative-import shell)

The relative imports above cannot be unit-tested in isolation, so each decoder is
two flat modules, mirroring how `rfid-ntag` splits `payload_mapper` (pure, tested)
from `openspool_mapper` (shell):

- **`<name>_fields.py`** (pure): stdlib only, **no relative imports**. Takes the
  parsed NDEF records (or raw bytes) plus a `FILAMENT_INFO_STRUCT` **template dict**
  and returns the filled struct (or `None`). 100% unit-tested, asserting struct
  fields, with the template injected as a parameter.
- **`rfid_tag_<name>.py`** (shell): the Klipper extra for the
  `[rfid_tag_<name>]` config section. Does the relative imports, calls
  `ndef_parser.ndef_parse`, hands records + `dict(filament_protocol.FILAMENT_INFO_STRUCT)`
  to the pure core, registers with the hub on `klippy:ready`. ~30 lines, no logic.

The section name **must equal** the shell's module basename (Klipper maps
`[rfid_tag_opentag]` to `klippy/extras/rfid_tag_opentag.py`).

### Directory layout

Every decoder's klipper-extras live under a shared `rfid-tags/` parent, in their **own
per-plugin subdir** (`rfid-tags/<name>/`). The subdir is source organization only; the
daemon still places each module by **basename** into the flat `klippy.extras`, so the
runtime sibling-import rule below is unchanged.

```
rfid-<name>/
  manifest.json                       # provides: [], require: [{service: rfid-service, cardinality: one}]
  files/klipper/rfid-<name>.cfg       # just: [rfid_tag_<name>]   (klipper-config, NOT under rfid-tags/)
  files/klipper/klippy/extras/rfid-tags/<name>/rfid_tag_<name>.py   # shell (section + registration)
  files/klipper/klippy/extras/rfid-tags/<name>/<name>_fields.py     # pure decode core
  doc/README.md
  doc/CHANGELOG.md                    # required by the plugin-invariants test
  tests/conftest.py                   # puts files/.../extras/rfid-tags/<name> on sys.path
  tests/test_<name>_fields.py         # captured-payload fixtures -> assert struct fields
```

Copy `rfid-generic-ndef` (JSON) or `rfid-opentag` (binary) and fill in the field
map / offsets. `channel: "experiment"` until device-verified.

**Authoring `doc/README.md`:** the in-app Doc tab renders markdown WITHOUT remark-gfm,
so GFM pipe tables show as raw text. Use bullet lists, not tables. (The repo-level
`README.md` here is GitHub-rendered, where tables are fine.)

### Avoiding collisions between decoders

Parsers are tried first-OK-wins, so each must decline payloads it does not own:

- `rfid-generic-ndef` decodes only `application/json` records (in any letter case)
  **without** a `protocol` field, so it never shadows OpenSpool or a protocol mapper.
- `rfid-opentag` decodes only `application/opentag3d` records (in any letter case).
- `rfid-openprinttag` decodes only `application/vnd.openprinttag` records (in any letter case).

### Tests + checks

`./scripts/check.sh` runs `pytest`/`ruff`/`mypy` on the new Python
(see the `Plugin: all-the-tags` block in `scripts/check.sh`) plus the
`plugin-invariants` vitest over every manifest. The pure `*_fields.py` modules are
mypy-checked; the relative-import shells are linted by ruff only (like
`rfid-ntag`'s shells).

---

## Blocked decoders (need real hardware input, not more code)

No decoder is blocked on hardware right now. Elegoo was the last one: a U1 read a factory spool on
2026-09-23. What is still open about reading it is recorded below so the next step stays mechanical.
(Anycubic was de-blocked earlier: it now decodes the fields listed above, confirmed on real tags;
what stays open is noted there.)

| Tag | Blocker | Notes for the follow-on |
| --- | --- | --- |
| **Elegoo factory (reader range)** | Not a decoder fault: a mounted spool's tag is not read. Measured from the centre-hole edge, tags that read mounted sit at 13 mm (Snapmaker), 22.5 mm (NTAG sticker), 27.2 mm (Bambu) and 43.5 mm (Creality); Elegoo's small, cardboard-buried tag sits at 35 mm and never answers, and a plain NTAG sticker taped at 35 mm is found but fails its first page read (`-29`). So 35 mm is at the edge of the reader's range for small NTAG-type tags. Held against the holder centre, the Elegoo tag reads in full on ch0, ch1 and ch3 (ch2 untried). The user-facing fix is procedural (hold the tag there while the filament feeds, then mount; the hub keeps the lane's spool until unload) or a sticker, including a confirmed copy of the Elegoo block, 13 to 20 mm from the hole edge. **Needs more spools and printers, not code.** | RELAY-A5: the tag is an open NFC Type 2 tag (Feiju, UID prefix `0x53`, 7-byte cascaded UID, final SAK `0x00`, ATQA `0x4400` as TagInfo reports it), NTAG213-style memory, no password. A factory spool carries two such tags, one per flange, different UIDs, identical data. Junior's June "never wakes" result most likely had the same cause. Full notes: `rfid-elegoo/rfid-elegoo-notes.md`. |

(`rfid-elegoo` ships the decode, verified against a real factory spool and read on a real U1.)

## Repos this depends on

- `u1-enhanced-rfid/rfid-ntag` provides `rfid-service` (the hub + chip stack +
  firmware patches). Decoders resolve it cross-repo through main-index, like
  `webcam-*` resolve `camera-hw-accel`.

## Licence

Copyright (C) 2026 unlucio and the Bespok3d contributors

This program is free software: you can redistribute it and/or modify it under the terms of the GNU
Affero General Public License as published by the Free Software Foundation, either version 3 of the
License, or (at your option) any later version.

This program is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without
even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU Affero
General Public License for more details.

You should have received a copy of the GNU Affero General Public License along with this program. If
not, see <https://www.gnu.org/licenses/>. The full text is in [LICENSE](LICENSE).

Bespok3d is a project of the Bespok3d Organisation, which is not a legal entity. Copyright is held by
the individual authors named above.

## Questions and help

Talk about Bespok3d on the [Bespok3d Discord](https://discord.gg/ErHMzNCHrE).
Botspok3d is there: it knows all the docs, answers questions, helps sort issues and reports bugs.

## Support this project

Bespok3d is built and maintained in the open, on stock printer firmware. If it saved you an
afternoon, you can [buy me a coffee](https://buymeacoffee.com/unlucio).
