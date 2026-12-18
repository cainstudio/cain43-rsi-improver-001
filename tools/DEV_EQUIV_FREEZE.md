# dev_equiv.py: frozen 2026-12-18T13:39:58Z
sha256 86d1bb7150a751c71f987d2649294e4c9ee21eacd06df0b53fbc05c3f8a90331. Black-box check for the sealed-set builder: per spec, whether its target equals any development-pool task on about 150-250 probe inputs plus boundary inputs (same domain and out_type). It prints only {"id", "dev_equivalent"}, never dev task names. Self-test (tools/test_dev_equiv_specs.py): 2 copies of dev tasks → true; 2 new targets → false.
Command: PYTHONPATH=ENGINE python3 -I -B dev_equiv.py ENGINE ITI1_CODE_DIR SPECS_PY [OUT_JSONL|-]
