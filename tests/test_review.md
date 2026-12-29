# Test review (independent engineer checklist) — defect-fix task

Reviewer: WorkBuddy Agent (author), checked against the customer's brief.
Date: 2026-12-29.

| # | Question | Verdict | Evidence / fix |
| --- | --- | --- | --- |
| 1 | Do cases test requested behaviour through public API and rendered widgets only? | PASS | Cases call `AttendanceStats`, `AppState`, `CheckInRepository` public members; `widget_test.dart` checks visible text and button state. No private-field access. |
| 2 | Is the verifier deterministic (no RNG, no wall clock)? | PASS | All dates are literals; `referenceDate` is passed explicitly in every streak case; fixture committed. |
| 3 | Are all three seeded defects exercised, incl. edge cases? | PASS | Defect 1: Sunday/Monday boundary + inactive week + gap + duplicate same-week; Defect 2: exact vs substring + case + date range; Defect 3: last-added vs latest-dated + double undo + empty. |
| 4 | Is baseline regression covered? | PASS | test.sh runs the unchanged 9 baseline tests plus guards; `flutter analyze --fatal-infos` must be clean. |
| 5 | Does the verifier accept different correct fixes? | PASS | Behavioural assertions only; a second fix with linear scans + tag buckets + `replaceAll` undo was run and passed all 33 tests (`second_fix.log`). |
| 6 | Do incomplete or gaming fixes fail? | PASS | Baseline fails 5 cases; streak-only fix fails filter/undo cases; hardcoded expected values fail fixture/widget tests; weakened tests caught by test.sh guards; partial undo fix fails. |
| 7 | Does `instruction.md` avoid leaking the fix? | PASS | Describes symptoms and expected behaviour (Monday week start, exact tag, last-added undo) without code. |
| 8 | Are all customer acceptance criteria addressed? | PASS | Catalog (AC1), reproducible env (AC2), independent verifier + review (AC3), mutation & equivalence (AC4), provenance (AC5) map to files. |
| 9 | Hidden dependency / network / GPU at test time? | PASS | Flutter SDK only; `flutter test` on bundled `flutter_tester` (CPU); no sockets. |
| 10 | Is reward written exactly once? | PASS | `tests/test.sh` writes reward.txt then reward.json at the end; no other writer. |

## Notes

- The 3 defects are **not** marked with comments in the baseline code shipped to the
  solver (the earlier `// DEFECT n:` markers were removed before publication), so a
  solver must locate the three sites from the symptoms in `instruction.md` alone. The
  private authoring copy in `work/defect_base/` keeps the markers.
- Baseline failing cases: 5 (streak boundary, inactive week for the Sunday-start
  scheme, exact tag filter, case filter, undo last-added). All other 28 pass on the
  baseline, which is why the mutation matrix explicitly checks the 5 failures.
