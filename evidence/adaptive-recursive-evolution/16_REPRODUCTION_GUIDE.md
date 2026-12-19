# 16 Reproduction guide
```bash
git clone -b la-arx-90ab58 https://github.com/cainstudio/cain43-rsi-improver-001.git && cd cain43-rsi-improver-001/evidence/adaptive-recursive-evolution
sha256sum -c 17_SHA256_MANIFEST.txt                    # integrity of every file in this directory
python3 -I -B code/test_arx.py code ../../code         # unit tests
python3 -I -B verify_arx.py --rerun 2                  # V1-V7 + C1-C8, 2 audit re-executions (about 5 min each)
python3 -I -B verify_arx.py --tamper                   # 10 forgeries + untampered control
python3 -I -B code/arx.py <seed> --lib1 ../../code code/CONFIG.json > world.json   # re-run any world; must equal confirm/world_<seed>.json
sh run_confirm.sh 6740067 32 2                         # full re-run (about 76 min on 2 cores); writes into confirm/
```
Python 3.14, standard library only. The verifier must be run from a git clone: V7 reads the commit time of RAW_LOCK.json.
