# Mutation matrix — defect-fix task

Reproduce: `python tests/run_mutations.py` (mutants under `work/mutants/`).

| Mutant | analyze_rc | test_rc | failing tests | Verdict |
| --- | --- | --- | --- | --- |
| reference fix | 0 | 0 | 0 | **PASS** (expected) |
| no fix (baseline with defects) | 0 | 1 | 5 | FAIL |
| streak fix only (filter+undo still defective) | 0 | 1 | 3 | FAIL |
| hardcoded streak answer | 0 | 1 | 7 | FAIL |
| undo fix only (streak+filter still defective) | 0 | 1 | 4 | FAIL |

The baseline's 5 failing cases are exactly the three seeded defects: Sunday/Monday
week boundary, inactive reference week under the wrong week start, exact tag
filter, case-insensitive tag filter, and undo removing the latest-dated record.

`tests/test.sh` also guards against removing or emptying any baseline test file.

Second correct fix (behavioural equivalence): linear scans for week membership,
tag-bucket map for the filter, `replaceAll` for undo — passes all 33 tests
(`second_fix.log`, produced with the same case files).
