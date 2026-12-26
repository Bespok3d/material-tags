# rfid-qidi

Clean-room decoder for **QIDI** filament spool tags: a Mifare Classic 1K left on the Mifare
**factory default key**, with the whole payload in the first data block of sector 1.

- **Status:** stable, read end to end on a real U1 against physical QIDI spools (PLA Matte,
  PETG) with version 0.1; 0.2.0 is unit-tested against QIDI's tables and loads on a U1, with a
  physical read still to come.
  **No key to supply** and none shipped, no reader change (HW claim reader on the factory default
  key).
- **Decodes:** material, sub-type, and colour.
- **A QIDI tag is tiny.** The card carries three bytes: a material code, a colour code, and a
  manufacturer code. There is no weight, diameter, temperature, date or SKU written on it, so
  those keep coming from your slicer profile or Spoolman.
- **Knows every code QIDI publishes.** The material and colour tables are QIDI's own, from its
  [QIDI Box RFID tag guide](https://wiki.qidi3d.com/en/QIDIBOX/RFID): 35 materials (codes 1 to
  50) and 24 colours. Tags written in QIDI's format with a community tool read the same way.
- **Unknown codes still track.** A code QIDI's guide leaves blank is reported as its number in
  the log and on the spool, never guessed.
- Requires the RFID Spool Reader (`rfid-ntag`, auto-installed via `require: rfid-service`).

In-app doc: [doc/README.md](doc/README.md) - Changelog: [doc/CHANGELOG.md](doc/CHANGELOG.md)

## Support this project

Bespok3d is built and maintained in the open, on stock printer firmware. If it saved you an
afternoon, you can [buy me a coffee](https://buymeacoffee.com/unlucio).
