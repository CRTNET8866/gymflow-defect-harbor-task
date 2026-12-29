# Changelog

## 2026-12-29 — v1.0 defect-fix task package

- Task package for ClawHunt problem 18784 (Flutter 移动端 · 缺陷修复 · 专家).
- Baseline app "GymFlow" with **three seeded defects** (no markers in the shipped code):
  1. `AttendanceStats._weekStart` starts weeks on Sunday, so Sunday/Monday
     boundary streaks are wrong.
  2. `AttendanceStats.filter` uses a case-insensitive substring match for `tag`
     instead of an exact match.
  3. `AppState.undoLastCheckIn` removes the record with the greatest date
     instead of the last-added record.
- Baseline `flutter analyze` clean; all 9 baseline tests pass.
- Verifier `tests/cases` (26 cases incl. widgets) fails 5 cases on the baseline
  as designed, and passes 33/33 once `solution/reference.patch` is applied.
- Docs: provenance, licenses, run logs, mutation matrix, second implementation,
  test review, screenshots.
