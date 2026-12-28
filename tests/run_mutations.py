import os, shutil, subprocess, json

BASE = r'C:\Users\w\clawhunt\products\flutter_defect\work\defect_base'
FIXED = r'C:\Users\w\clawhunt\products\flutter_defect\work\defect_fixed'
CASES = r'C:\Users\w\clawhunt\products\flutter_defect\tests\cases'
WORK = r'C:\Users\w\clawhunt\products\flutter_defect\work\mutants'
PATCH = r'C:\Users\w\clawhunt\products\flutter_defect\solution\reference.patch'

env = dict(os.environ, PUB_HOSTED_URL='https://pub.dev', FLUTTER_STORAGE_BASE_URL='https://storage.googleapis.com')


def _onexc(func, path, exc):
    os.chmod(path, 0o666)
    try:
        func(path)
    except Exception:
        os.chmod(os.path.dirname(path), 0o777)
        func(path)


def run(cmd, cwd):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, shell=True, env=env, timeout=600)
    out = p.stdout.decode('utf-8', 'replace') + p.stderr.decode('utf-8', 'replace')
    return p.returncode, out


def prepare(name, source=BASE):
    d = os.path.join(WORK, name)
    if os.path.exists(d):
        shutil.rmtree(d, onexc=_onexc)
    shutil.copytree(source, d)
    for junk in ('.dart_tool', 'build', '.git'):
        j = os.path.join(d, junk)
        if os.path.exists(j):
            shutil.rmtree(j, onexc=_onexc)
    return d


def apply_patch(d):
    p = subprocess.run(['git', 'apply', '--whitespace=nowarn', PATCH], cwd=d, capture_output=True)
    return p.returncode, p.stderr.decode('utf-8', 'replace')


def install_cases(d):
    os.makedirs(os.path.join(d, 'test', '_verify'), exist_ok=True)
    for f in os.listdir(CASES):
        if f.endswith('.dart'):
            shutil.copy(os.path.join(CASES, f), os.path.join(d, 'test', '_verify', f))


def judge(d):
    rc1, _ = run('flutter analyze --fatal-infos', d)
    rc2, o2 = run('flutter test --reporter expanded', d)
    fails = o2.count(' [E]')
    return (rc1 == 0 and rc2 == 0 and fails == 0), rc1, rc2, fails


def g(d, rel, old, new):
    p = os.path.join(d, rel)
    t = open(p, encoding='utf-8', newline='').read().replace('\r\n', '\n')
    old = old.replace('\r\n', '\n')
    new = new.replace('\r\n', '\n')
    assert old in t, (rel, old[:50])
    open(p, 'w', encoding='utf-8', newline='\n').write(t.replace(old, new, 1))


os.makedirs(WORK, exist_ok=True)
results = []

# 0 reference fix
d = prepare('reference_fix')
rc, err = apply_patch(d)
install_cases(d)
p, r1, r2, fails = judge(d)
results.append(('reference fix (expected PASS)', p, r1, r2, fails))

# 1 no fix at all (baseline with defects)
d = prepare('no_fix')
install_cases(d)
p, r1, r2, fails = judge(d)
results.append(('no fix / baseline (expected FAIL)', p, r1, r2, fails))

# 2 streak fix only
d = prepare('streak_only')
apply_patch(d)
# revert filter and undo to defective behaviour
g(d, 'lib/src/services/attendance_stats.dart',
  "      if (tag != null && item.tag != tag) {",
  "      if (tag != null && !item.tag.toLowerCase().contains(tag.toLowerCase())) {")
g(d, 'lib/src/state/app_state.dart',
  """  bool undoLastCheckIn() {
    final items = _repository.all();
    if (items.isEmpty) {
      return false;
    }
    _repository.removeById(items.last.id);
    notifyListeners();
    return true;
  }""",
  """  bool undoLastCheckIn() {
    final items = _repository.all();
    if (items.isEmpty) {
      return false;
    }
    var latest = items.first;
    for (final item in items) {
      if (item.date.isAfter(latest.date)) {
        latest = item;
      }
    }
    _repository.removeById(latest.id);
    notifyListeners();
    return true;
  }""")
install_cases(d)
p, r1, r2, fails = judge(d)
results.append(('streak fix only (expected FAIL)', p, r1, r2, fails))

# 3 hardcoded streak
d = prepare('hardcoded')
apply_patch(d)
g(d, 'lib/src/services/attendance_stats.dart',
  """  int currentWeekStreak({DateTime? referenceDate}) {
    if (items.isEmpty) {
      return 0;
    }""",
  """  int currentWeekStreak({DateTime? referenceDate}) {
    return 6;
    // ignore: dead_code
    if (items.isEmpty) {
      return 0;
    }""")
install_cases(d)
p, r1, r2, fails = judge(d)
results.append(('hardcoded streak (expected FAIL)', p, r1, r2, fails))

# 4 undo fix only (no streak/filter fix)
d = prepare('undo_only')
apply_patch(d)
g(d, 'lib/src/services/attendance_stats.dart',
  """  static DateTime _weekStart(DateTime date) {
    final day = DateTime(date.year, date.month, date.day);
    return day.subtract(Duration(days: day.weekday - DateTime.monday));
  }""",
  """  static DateTime _weekStart(DateTime date) {
    final day = DateTime(date.year, date.month, date.day);
    final offset = day.weekday % 7;
    return day.subtract(Duration(days: offset));
  }""")
g(d, 'lib/src/services/attendance_stats.dart',
  "      if (tag != null && item.tag != tag) {",
  "      if (tag != null && !item.tag.toLowerCase().contains(tag.toLowerCase())) {")
install_cases(d)
p, r1, r2, fails = judge(d)
results.append(('undo fix only (expected FAIL)', p, r1, r2, fails))

print()
for name, p, r1, r2, fails in results:
    print(f'{"PASS" if p else "FAIL"}  analyze_rc={r1} test_rc={r2} failing_tests={fails} | {name}')
json.dump(results, open(os.path.join(WORK, 'defect_mutation_results.json'), 'w'), indent=1)
