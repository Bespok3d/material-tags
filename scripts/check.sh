#!/usr/bin/env bash
# SPDX-FileCopyrightText: Copyright (C) 2026 unlucio and the Bespok3d contributors
# SPDX-License-Identifier: AGPL-3.0-or-later
# This repo's own gate: it must pass from this repo's root, with no sibling repo cloned
# (the shared tooling comes from npm). Eight tag decoders live side by side here, so most checks are per decoder. Exits
# non-zero on any failure.
set -uo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# The shared gate helpers and the detectors that enforce a workspace-wide rule come from the
# @bespok3d/tooling dev dependency pinned in package.json. This is the only line that knows where they are.
B3D_TOOLING="${B3D_TOOLING:-$(cd "$REPO_ROOT" && npx --no-install b3d-tooling-path 2> /dev/null)}"
if [ ! -f "$B3D_TOOLING/gate-lib.sh" ]; then
    echo "The shared gate helpers are missing: @bespok3d/tooling is not installed." >&2
    echo "Run this once from the repo root, then try again:" >&2
    echo "  npm ci" >&2
    echo "See CONTRIBUTING.md for the full environment setup." >&2
    exit 1
fi

# shellcheck source=/dev/null
. "$B3D_TOOLING/gate-lib.sh"

cd "$REPO_ROOT" || exit 1

DECODERS=(rfid-generic-ndef rfid-opentag rfid-elegoo rfid-bambu rfid-creality rfid-tigertag
          rfid-openprinttag rfid-anycubic rfid-qidi)
EXTRAS="files/klipper/klippy/extras"
OPENPRINTTAG_EX="rfid-openprinttag/$EXTRAS/rfid-tags/openprinttag"
CREALITY_EX="rfid-creality/$EXTRAS/rfid-tags/creality"
TIGERTAG_EX="rfid-tigertag/$EXTRAS/rfid-tags/tigertag"
QIDI_EX="rfid-qidi/$EXTRAS/rfid-tags/qidi"

echo ""
echo "all-the-tags gate"

b3d_python_tools

# Each decoder runs pytest in its own process: every decoder ships a tests/conftest.py that inserts
# its own extras dir on sys.path, and pytest's prepend import mode dedupes same-named conftests, so
# a single combined run would only honor the first decoder's path insert. The decoders also stub
# the same printer-provided module names (filament_protocol, fm175xx_reader) with different values,
# so they cannot share one process.
for decoder in "${DECODERS[@]}"; do
    run_check "pytest ($decoder)"  pytest_in_dir "$REPO_ROOT/$decoder" tests
done
run_check "pytest (collections)"  pytest_in_dir "$REPO_ROOT" tests

# One ruff pass from the repo root: the shared config's per-file-ignores match on paths relative to
# the working directory, and every decoder's tree is relative to here.
run_check "ruff"    ruff_in_dir "$REPO_ROOT" \
    rfid-generic-ndef/files rfid-generic-ndef/tests rfid-opentag/files rfid-opentag/tests \
    rfid-elegoo/files rfid-elegoo/tests rfid-bambu/files rfid-bambu/tests \
    rfid-creality/files rfid-creality/tests rfid-tigertag/files rfid-tigertag/tests \
    rfid-openprinttag/files rfid-openprinttag/tests rfid-anycubic/files rfid-anycubic/tests \
    rfid-qidi/files rfid-qidi/tests tests_support tests scripts

run_check "mypy"    mypy_in_dir "$REPO_ROOT" \
    "rfid-generic-ndef/$EXTRAS/rfid-tags/generic-ndef/generic_ndef_fields.py" \
    "rfid-opentag/$EXTRAS/rfid-tags/opentag/opentag_fields.py" \
    "rfid-elegoo/$EXTRAS/rfid-tags/elegoo/elegoo_fields.py" \
    "rfid-bambu/$EXTRAS/rfid-tags/bambu/bambu_keys.py" \
    "rfid-bambu/$EXTRAS/rfid-tags/bambu/bambu_fields.py" \
    "rfid-creality/$EXTRAS/rfid-tags/creality/aes_min.py" \
    "rfid-creality/$EXTRAS/rfid-tags/creality/creality_keys.py" \
    "rfid-creality/$EXTRAS/rfid-tags/creality/creality_type2.py" \
    "rfid-anycubic/$EXTRAS/rfid-tags/anycubic/anycubic_fields.py" \
    tests_support/decoder_package.py scripts/refresh_tigertag_names.py

# openprinttag_fields.py relatively imports its cbor_min sibling (from . import cbor_min), which
# resolves at runtime as a flat klippy.extras package member; mypy needs the package parent (the
# rfid-tags dir) on MYPYPATH plus explicit package bases to see it the same way the tests' conftest
# does, so it runs as its own package-aware check.
export MYPYPATH="$REPO_ROOT/rfid-openprinttag/$EXTRAS/rfid-tags"
run_check "mypy (openprinttag)"  mypy_in_dir "$REPO_ROOT" --explicit-package-bases \
    --namespace-packages "$OPENPRINTTAG_EX/cbor_min.py" "$OPENPRINTTAG_EX/openprinttag_fields.py"
unset MYPYPATH

# creality_fields.py relatively imports its creality_types sibling (from . import creality_types),
# the same flat-klippy.extras package pattern as openprinttag, so it needs the package parent on
# MYPYPATH plus explicit package bases and runs as its own package-aware check. aes_min,
# creality_keys and creality_type2 stay in the plain block above: they import no siblings.
export MYPYPATH="$REPO_ROOT/rfid-creality/$EXTRAS/rfid-tags"
run_check "mypy (creality)"  mypy_in_dir "$REPO_ROOT" --explicit-package-bases \
    --namespace-packages "$CREALITY_EX/creality_types.py" "$CREALITY_EX/creality_fields.py"
unset MYPYPATH

# tigertag_fields.py relatively imports its tigertag_names sibling, the same pattern again.
export MYPYPATH="$REPO_ROOT/rfid-tigertag/$EXTRAS/rfid-tags"
run_check "mypy (tigertag)"  mypy_in_dir "$REPO_ROOT" --explicit-package-bases \
    --namespace-packages "$TIGERTAG_EX/tigertag_names.py" "$TIGERTAG_EX/tigertag_fields.py"
unset MYPYPATH

# qidi_fields.py relatively imports its qidi_codes sibling, the same flat-klippy.extras package
# pattern as creality, so it runs as its own package-aware check.
export MYPYPATH="$REPO_ROOT/rfid-qidi/$EXTRAS/rfid-tags"
run_check "mypy (qidi)"  mypy_in_dir "$REPO_ROOT" --explicit-package-bases \
    --namespace-packages "$QIDI_EX/qidi_codes.py" "$QIDI_EX/qidi_fields.py"
unset MYPYPATH

release_trigger_check "$REPO_ROOT"
manifest_origin_check "$REPO_ROOT"
workflow_pinning_check "$REPO_ROOT"
em_dash_check "$REPO_ROOT"
shellcheck_repo "$REPO_ROOT"

gate_summary || exit 1