import 'package:flutter/foundation.dart';

import '../data/check_in_repository.dart';
import '../models/check_in.dart';

/// Application state shared by the screens.
class AppState extends ChangeNotifier {
  AppState({required CheckInRepository repository}) : _repository = repository;

  final CheckInRepository _repository;

  List<CheckIn> get checkIns => _repository.all();

  int get count => checkIns.length;

  bool get canUndo => _repository.all().isNotEmpty;

  void logCheckIn({required String className, required String tag}) {
    final now = DateTime.now();
    final id = 'c${DateTime.now().microsecondsSinceEpoch}';
    _repository.add(
      CheckIn(
        id: id,
        className: className,
        date: DateTime(now.year, now.month, now.day),
        tag: tag,
      ),
    );
    notifyListeners();
  }

  /// Removes a check-in.
  bool undoLastCheckIn() {
    final items = _repository.all();
    if (items.isEmpty) {
      return false;
    }
    // DEFECT 3: removes the record with the greatest date instead of the
    // most recently added one.
    var latest = items.first;
    for (final item in items) {
      if (item.date.isAfter(latest.date)) {
        latest = item;
      }
    }
    _repository.removeById(latest.id);
    notifyListeners();
    return true;
  }
}
