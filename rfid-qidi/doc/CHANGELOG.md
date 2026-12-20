# Changelog

## 0.2.0

- Every QIDI spool now reads by name. QIDI publishes its own tag guide, with the full list of
  material and colour codes, and the plugin now knows all of them: 35 materials from PLA to PPS-CF,
  and 24 colours. Before, it knew only the few codes we had seen on our own spools, so most QIDI
  spools showed as an unknown material.
- The PETG code we had already seen on a spool (41) now shows its full name, PETG Rapido, the way
  QIDI names it. QIDI's other PETG lines (Basic, Tough, Translucent) have codes of their own.
- QIDI's white is the slightly off-white QIDI gives in its guide, rather than pure white.
- Tags written in QIDI's format with a community tool read the same way as factory ones.
- A code QIDI's guide leaves blank still tracks, and the log names the code, as before.

## 0.1.1

- Documentation only, nothing about how the plugin works has changed. The list of what each byte
  on a QIDI tag means is now a plain list; the table it used before showed up in the app as raw
  text.

## 0.1.0

- First release. Tap a QIDI spool on the reader and the lane knows what is on the reel: the material,
  its sub-type and the colour. That is everything a QIDI tag carries, so the weight, the diameter and
  the temperatures keep coming from your slicer profile or from Spoolman, as they always did.
- Uses the reader you already have. Nothing to plug in, nothing to buy, nothing to set up.
- It only reads. It never writes anything onto a tag, so a QIDI spool stays exactly as QIDI made it.
- A spool that is not QIDI's own but carries the same kind of tag reads as QIDI-compatible.
- A spool whose material the card names in a way this plugin has not met before still tracks, and the
  log says exactly what the card said, so it can be named in the next release.
