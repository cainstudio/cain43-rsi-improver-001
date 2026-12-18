#!/usr/bin/env bash
# On the run host, as the run user: all engine tests against the deployed bundle. Usage: run_tests_remote.sh ENGINE_DIR
set -uo pipefail
ROOT=${ROOT:-/srv/rsix}; ED=$1; E=$ED/engine; I=$ED/iti1code; T=$ROOT/r001/engine/tests; W=$ROOT/work/tests; mkdir -p "$W"
cd "$W"; rc=0
for t in test_improver_metrics.py test_export.py; do TEST_TMP=$W python3 -I -B $T/$t > $t.out 2>&1 || rc=1; echo "$t: $(tail -1 $t.out)"; done
for t in test_g0_equivalence.py test_components.py test_crn_fix.py; do PYTHONPATH=$E python3 -I -B $T/$t $E $I > $t.out 2>&1 || rc=1; echo "$t: $(tail -1 $t.out)"; done
mkdir -p $W/campaign_logs; PYTHONPATH=$E python3 -I -B $T/test_campaign.py $E $I $W/campaign_logs > test_campaign.out 2>&1 || rc=1; echo "test_campaign.py: $(tail -1 test_campaign.out)"
sha256sum *.out > TEST_OUTPUTS.sha256; exit $rc
