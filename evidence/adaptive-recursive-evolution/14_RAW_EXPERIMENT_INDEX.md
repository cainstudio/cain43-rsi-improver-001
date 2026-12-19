# 14 Raw experiment index
| Artifact | Path | Produced by |
|---|---|---|
| Seeds (drand 6740067, 4/4 relays) | confirm/SEEDS.json | code/derive_seeds_arx.py |
| 32 raw worlds | confirm/world_<seed>.json | code/arx.py @ 4ef038d with code/CONFIG.json |
| Analysis | confirm/ANALYSIS.json, confirm/ANALYSIS_STDOUT.txt | code/analyze_arx.py |
| Raw lock | confirm/RAW_LOCK.json (commit 653611e) | code/raw_lock.py |
| Derived records | CAPABILITY_REGISTRY.json, CAPABILITY_SELECTION_RESULTS.json, CAPABILITY_RETIREMENT_RESULTS.json, GENERATION_LINEAGE.json, IMPROVEMENT_PROVENANCE.json, RECURSIVE_CAUSAL_CHAIN.json | code/derive_records.py (post-lock, descriptive) |
| Verifier output | VERIFY_OUTPUT.txt, TAMPER_OUTPUT.txt, TAMPER_RESULTS.json | verify_arx.py |
| Dev pilots (not confirmatory) | dev/pilot, dev/pilot2 (seeds 2101–2108) | code/arx.py (dev versions; see D2/D3) |
| Failure diagnostics (dev) | dev/diag (seeds 2001–2008) | code/diag.py |
| Overhead/proxy audit (dev) | dev/audit (seeds 2201–2202) | code/profile_meta.py |
| Run log | confirm_run.log (wall 4564 s, 2 workers, nice 10) | run_confirm.sh |
