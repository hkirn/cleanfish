#!/bin/sh
# Fetch the pinned third-party Python packages and unpack them into
# python/vendor/. Run on the host whenever a version below changes, then
# commit the result.
#
# Not handled here:
# - dreame_client: git submodule third_party/python-dreame-client, installed by
#   cleanfish.pro without changes
# - pycryptodome (C extension): stored as sdist in third_party/ and compiled
#   inside the Sailfish build target by the RPM spec
set -eu

ROOT=$(cd "$(dirname "$0")/.." && pwd)
VENDOR="$ROOT/python/vendor"
DL=$(mktemp -d)
trap 'rm -rf "${DL:?}"' EXIT

PACKAGES="
certifi==2026.11.20
httpx==0.28.1
httpcore==1.0.9
h11==0.16.0
anyio==4.16.0
idna==3.20
typing_extensions==4.16.0
"
PYCRYPTODOME="pycryptodome==3.24.1"

# Download everything first, so that a failure leaves the old files alone
# shellcheck disable=SC2086
python3 -m pip download -q --no-deps --only-binary=:all: \
    --python-version 3.11 --implementation py -d "$DL" $PACKAGES
python3 -m pip download -q --no-deps --no-binary=:all: -d "$DL" "$PYCRYPTODOME"

rm -rf "${VENDOR:?}"
mkdir -p "$VENDOR"
for whl in "$DL"/*.whl; do
    python3 -m zipfile -e "$whl" "$VENDOR"
done
# Keep the license texts, then drop the metadata we do not ship
python3 "$ROOT/tools/collect_licenses.py" dist-info "$VENDOR"
rm -rf "${VENDOR:?}"/*.dist-info "${VENDOR:?}"/bin
find "${VENDOR:?}" -name '*.pyc' -delete

mv "$DL"/pycryptodome-*.tar.gz "$ROOT/third_party/"
echo "Vendored packages:"; ls "$VENDOR"
echo "Remove the old pycryptodome archive from third_party/ if its version changed."
