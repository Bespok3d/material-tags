"""QIDI's own material and colour code tables for its spool tags.

Source: QIDI's published tag guide, "QIDI BOX-RFID-Tag-Guide" on the QIDI Wiki
(https://wiki.qidi3d.com/en/QIDIBOX/RFID, read 2026-12-20). The maker's table is the primary
source for what each code means, so it is taken whole here; codes the guide leaves blank are left
out, and a spool carrying one still tracks and reports the code as a number.

Each material is (main type, sub-type), split from QIDI's own name: the base material as QIDI
spells it, then the variant words. The guide gives colours as RGB values only, with no names.
"""

# Material code: (main type, sub-type). Gaps in the numbering are QIDI's own.
MATERIALS = {
    1: ("PLA", ""),
    2: ("PLA", "Matte"),
    3: ("PLA", "Metal"),
    4: ("PLA", "Silk"),
    5: ("PLA-CF", ""),
    6: ("PLA-Wood", ""),
    7: ("PLA", "Basic"),
    8: ("PLA", "Matte Basic"),
    11: ("ABS", ""),
    12: ("ABS-GF", ""),
    13: ("ABS-Metal", ""),
    14: ("ABS-Odorless", ""),
    18: ("ASA", ""),
    19: ("ASA-AERO", ""),
    24: ("UltraPA", ""),
    25: ("PA-CF", ""),
    26: ("UltraPA-CF25", ""),
    27: ("PA12-CF", ""),
    30: ("PAHT-CF", ""),
    31: ("PAHT-GF", ""),
    32: ("Support", "For PAHT"),
    33: ("Support", "For PET/PA"),
    34: ("PC/ABS-FR", ""),
    37: ("PET-CF", ""),
    38: ("PET-GF", ""),
    39: ("PETG", "Basic"),
    40: ("PETG", "Tough"),
    41: ("PETG", "Rapido"),
    42: ("PETG-CF", ""),
    43: ("PETG-GF", ""),
    44: ("PPS-CF", ""),
    45: ("PETG", "Translucent"),
    47: ("PVA", ""),
    49: ("TPU-Aero", ""),
    50: ("TPU", ""),
}

# Colour code: RGB888.
COLORS = {
    1: 0xFAFAFA,
    2: 0x060606,
    3: 0xD9E3ED,
    4: 0x5CF30F,
    5: 0x63E492,
    6: 0x2850FF,
    7: 0xFE98FE,
    8: 0xDFD628,
    9: 0x228332,
    10: 0x99DEFF,
    11: 0x1714B0,
    12: 0xCEC0FE,
    13: 0xCADE4B,
    14: 0x1353AB,
    15: 0x5EA9FD,
    16: 0xA878FF,
    17: 0xFE717A,
    18: 0xFF362D,
    19: 0xE2DFCD,
    20: 0x898F9B,
    21: 0x6E3812,
    22: 0xCAC59F,
    23: 0xF28636,
    24: 0xB87F2B,
}
