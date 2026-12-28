import '../models/check_in.dart';

/// Read-only statistics over attendance records.
///
/// Baseline behaviour: total count, per-class count and the latest record.
class AttendanceStats {
  const AttendanceStats(this.items);

  final List<CheckIn> items;

  int get total => items.length;

  Map<String, int> get byClass {
    final result = <String, int>{};
    for (final item in items) {
      result[item.className] = (result[item.className] ?? 0) + 1;
    }
    return result;
  }

  CheckIn? get latest {
    if (items.isEmpty) {
      return null;
    }
    var best = items.first;
    for (final item in items.skip(1)) {
      if (item.date.isAfter(best.date)) {
        best = item;
      }
    }
    return best;
  }

  // NOTE: the three members below contain the seeded defects for the
  // defect-fix variant (see instruction.md).

  /// The Monday 00:00 of the week containing [date].
  static DateTime _weekStart(DateTime date) {
    // DEFECT 1: starts weeks on Sunday instead of Monday.
    final day = DateTime(date.year, date.month, date.day);
    final offset = day.weekday % 7; // Sunday -> 0, Monday -> 1
    return day.subtract(Duration(days: offset));
  }

  /// Number of consecutive weeks, ending with the week of [referenceDate]
  /// (default: today), that contain at least one check-in.
  int currentWeekStreak({DateTime? referenceDate}) {
    if (items.isEmpty) {
      return 0;
    }
    final activeWeeks = <DateTime>{};
    for (final item in items) {
      activeWeeks.add(_weekStart(item.date));
    }
    var cursor = _weekStart(referenceDate ?? DateTime.now());
    var streak = 0;
    while (activeWeeks.contains(cursor)) {
      streak += 1;
      cursor = cursor.subtract(const Duration(days: 7));
    }
    return streak;
  }

  /// Records whose tag equals [tag] exactly (when given) and whose calendar
  /// day lies between [from] and [to] inclusive (both optional).
  List<CheckIn> filter({String? tag, DateTime? from, DateTime? to}) {
    final fromDay = from == null ? null : DateTime(from.year, from.month, from.day);
    final toDay = to == null ? null : DateTime(to.year, to.month, to.day);
    return items.where((item) {
      // DEFECT 2: substring match instead of exact match.
      if (tag != null && !item.tag.toLowerCase().contains(tag.toLowerCase())) {
        return false;
      }
      final day = item.day;
      if (fromDay != null && day.isBefore(fromDay)) {
        return false;
      }
      if (toDay != null && day.isAfter(toDay)) {
        return false;
      }
      return true;
    }).toList();
  }
}
