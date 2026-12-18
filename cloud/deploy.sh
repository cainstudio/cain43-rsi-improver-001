#!/usr/bin/env bash
# Deploy the RSI-X engine bundle to a cloud run host and verify it there.
# Run on the origin server. No host names, keys or credentials are stored in this repository:
#   HOST=<ip>  KEY=<path to the dedicated ssh key>  BUNDLE=<rsix_engine_bundle.tgz>  COMMIT=<r001 commit>  ./deploy.sh
# The bundle holds unpublished engine modules (meta_v3, rsi42): it goes only to the private run host, never to GitHub.
set -euo pipefail
: "${HOST:?}" "${KEY:?}" "${BUNDLE:?}" "${COMMIT:?}"
RUSER=${RUSER:-rsix}; ROOT=${ROOT:-/srv/rsix}
SSH="ssh -i $KEY -o IdentitiesOnly=yes -o StrictHostKeyChecking=accept-new $RUSER@$HOST"
BSHA=$(sha256sum "$BUNDLE" | cut -d' ' -f1)
echo "bundle sha256 (before transfer) $BSHA"
scp -i "$KEY" -o IdentitiesOnly=yes "$BUNDLE" "$RUSER@$HOST:$ROOT/incoming/"
$SSH bash -s "$BSHA" "$COMMIT" "$ROOT" "$(basename "$BUNDLE")" <<'REMOTE'
set -euo pipefail
BSHA=$1; COMMIT=$2; ROOT=$3; B=$4
cd "$ROOT"
test "$(sha256sum incoming/$B | cut -d' ' -f1)" = "$BSHA" || { echo "BUNDLE HASH MISMATCH"; exit 1; }
D=engine-${BSHA:0:12}; rm -rf "$D"; mkdir -p "$D"; tar -xzf incoming/$B -C "$D"
(cd "$D" && sha256sum -c --quiet MANIFEST.sha256 && echo "manifest after transfer: OK ($(wc -l < MANIFEST.sha256) files)")
chmod -R go-rwx "$D"
[ -d r001 ] || git clone -q https://github.com/cainstudio/cain43-rsi-improver-001 r001
(cd r001 && git fetch -q origin && git checkout -q "$COMMIT" && sha256sum -c --quiet SHA256SUMS.txt && echo "r001 at $(git rev-parse HEAD): sums OK")
python3 -c "import sys, numpy; print('python', sys.version.split()[0], 'numpy', numpy.__version__)"
printf '{"bundle_sha256":"%s","r001_commit":"%s","engine_dir":"%s","time":"%s","host_nproc":%s}\n' \
  "$BSHA" "$(cd r001 && git rev-parse HEAD)" "$D" "$(date -u +%FT%TZ)" "$(nproc)" > "DEPLOY_RECORD_${BSHA:0:12}.json"
cat "DEPLOY_RECORD_${BSHA:0:12}.json"
REMOTE
