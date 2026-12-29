# GymFlow — Harbor task package (Flutter defect fixing)

A complete, offline, deterministically verifiable benchmark task for the
ClawHunt brief **"B5 缺陷修复·Flutter 移动端·专家·#09771"** (problem 18784).

## What is in the box

| Customer requirement | Where it lives |
| --- | --- |
| 一道完整的「Flutter 移动端·缺陷修复」题 | `instruction.md`, `task.toml` |
| 任务说明 | `instruction.md` (three user-reported defects, expected behaviour, no fix hints) |
| 初始 workspace | `environment/app/` — runnable GymFlow app with 3 seeded defects, 9 passing baseline tests; `environment/Dockerfile` pins Flutter 3.27.3 |
| 参考解 | `solution/reference.patch` + `solution/solve.sh` |
| verifier | `tests/test.sh` + `tests/cases/*.dart` (24 defect cases + 3 widget tests; 33 total with baseline) |
| 独立复核 | `tests/test_review.md` |
| 来源与授权 | `docs/provenance.md`, `docs/licenses.md` |
| 实跑日志 / 截图 / 变异 | `docs/run_logs/`, `docs/screenshots/`, `tests/run_mutations.py` |

## The three seeded defects

1. **Week boundary** — `AttendanceStats._weekStart` starts weeks on Sunday, so a
   Sunday check-in and the following Monday check-in fall in the same week.
   Expected: Monday 00:00 → Sunday 23:59:59, as `instruction.md` states.
2. **Tag filter** — `AttendanceStats.filter` uses a case-insensitive substring
   match instead of an exact, case-sensitive `tag` match.
3. **Undo** — `AppState.undoLastCheckIn` removes the record with the greatest
   date instead of the most recently added record.

The defects are not marked in the shipped code; `instruction.md` gives the
symptoms and the expected behaviour only.

Baseline: `flutter analyze --fatal-infos` is clean; 9/9 baseline tests pass; the
verifier's 5 targeted cases fail (as designed) until the defects are fixed.

## Verified locally (Windows, Flutter 3.27.3, Dart 3.6.1)

- Baseline with defects: analyze clean, 9/9 baseline pass, 5 verifier cases fail
  (`docs/run_logs/baseline_with_defects.log`).
- Reference fix: 33/33 pass (`docs/run_logs/reference_fix_run.log`).
- Second, differently-structured correct fix: 33/33 pass (`docs/run_logs/second_fix.log`).
- Mutation matrix: no fix (5 failing), streak fix only (3), hardcoded streak (7),
  undo fix only (4) — all fail; reference fix passes
  (`docs/run_logs/mutation_results.json`).

## Applying the reference solution

In the harness, `bash solution/solve.sh` applies `solution/reference.patch` inside
`/app`. To reproduce from a clone of this repository, run from the repository root:

```
git apply --directory=environment/app solution/reference.patch
cp tests/cases/*.dart environment/app/test/_verify/
cd environment/app && flutter test
```

The repository ships `.gitattributes` (`* text=auto eol=lf`) so the patch applies
byte-for-byte on Windows checkouts as well.

## Verifier

```
bash tests/test.sh     # GYMFLOW_ROOT=/app GYMFLOW_CASES_DIR=/tests/cases GYMFLOW_OUT_DIR=/logs/verifier
```

`flutter analyze --fatal-infos` → baseline regression → `tests/cases` copied into
`test/_verify/` → `flutter test` → baseline-file guards → single `reward.txt` /
`reward.json` write.

## Environment

`environment/Dockerfile` uses `ghcr.io/cirruslabs/flutter:3.27.3` (pinned),
git + python3, `COPY app/ /app`, `flutter pub get` + warm-up at build time; no
network, no GPU at test time; Flutter SDK dependencies only.

## Provenance

All code, fixtures and tests written for this task (WorkBuddy Agent), MIT;
`instruction.md`/`docs` CC BY 4.0. Seed data is synthetic. No customer data,
credentials, PII or paid third-party media.

Delivery commit: see the `main` branch HEAD of this repository.
