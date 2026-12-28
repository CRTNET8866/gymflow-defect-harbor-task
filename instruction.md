# GymFlow — fix the streak, filter and undo defects

You are working on **GymFlow**, a small Flutter gym-class attendance app in `/app`.

The app opens a two-tab screen:

- **Check in** — enter a class name, pick one tag (`cardio`, `strength`, `mobility`), press `Log check-in`. A `Undo` button sits next to it.
- **History** — filter chips `all`, `cardio`, `strength`, `mobility`, and a list of check-ins.

`flutter analyze` is clean and the nine tests in `/app/test` pass. Users report three bugs.

## Environment

- Flutter 3.27.3 / Dart 3.6.1 is installed in the image; the working copy is `/app`.
- Dependencies are already resolved and cached. Commands used by the verifier:

```
cd /app
flutter pub get --offline
flutter analyze --fatal-infos
flutter test
```

No network and no GPU at test time.

## Defect 1 — weekly streak counts from the wrong day

`AttendanceStats.currentWeekStreak({DateTime? referenceDate})`
(`lib/src/services/attendance_stats.dart`) must count the number of consecutive
weeks, ending with the week of `referenceDate` (default today), that contain at
least one check-in.

Reported behaviour:

- A week must start on **Monday 00:00** and end on **Sunday 23:59:59** (local time).
  Currently a Sunday check-in and the following Monday check-in land in the same
  week, so a streak that should be 2 is reported as 1.
- Everything else about the streak is as documented in the code: multiple check-ins
  in one week count once; the walk back stops at the first week with no check-in;
  an inactive week of `referenceDate` gives `0`; an empty list gives `0`.

## Defect 2 — tag filter matches substrings

`AttendanceStats.filter({String? tag, DateTime? from, DateTime? to})` is used by
the History tab chips. It must keep records whose `tag` equals `tag` **exactly**
(case-sensitive): asking for `cardio` must not return `cardio-boxing` or
`Cardio`.

Reported behaviour: chips return records whose tag merely contains the chip text.
The date range (`from` / `to`, calendar days, inclusive) and the preservation of
the original record order are already correct and must stay so.

## Defect 3 — Undo removes the wrong record

`AppState.undoLastCheckIn()` (`lib/src/state/app_state.dart`) must remove the
**most recently logged** record — the last one in `checkIns` — not the record
with the latest date. When records were imported or back-dated, pressing Undo
currently deletes a seeded record instead of the one just added.

It must return `true` when a record was removed, `false` when there is nothing to
undo, and notify listeners when it removes something. `canUndo` must be true
exactly when a record can be removed.

## Existing behaviour that must keep working

- `CheckInRepository`: `add` rejects duplicate ids; `removeById` returns whether a
  record was removed; the default repository seeds seven records.
- `AttendanceStats.total`, `byClass`, `latest`.
- Logging from the Check-in tab updates the total; History tab chips still filter.
- All tests in `/app/test` must keep passing, unedited.

## How the work is judged

The verifier runs `flutter analyze --fatal-infos`, the unchanged baseline tests,
and its own cases under `tests/cases`, including a widget test that pumps the real
screens. Tests check behaviour through public APIs only; any correct
implementation is accepted.
