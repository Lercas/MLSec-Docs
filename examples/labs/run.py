#!/usr/bin/env python3
"""Run lab checks against the learner's task.py or the reference solution.py.

Usage:
  python3 run.py lab-01              check task.py
  python3 run.py lab-01 --solution   check solution.py
  python3 run.py --self-test         solutions must pass, untouched tasks must fail
  python3 run.py --bundle            rebuild labs-bundle.json for download
"""
import argparse
import importlib.util
import json
import pathlib
import sys

sys.dont_write_bytecode = True
ROOT = pathlib.Path(__file__).resolve().parent
BUNDLE = ROOT / "labs-bundle.json"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def find_lab(prefix):
    found = sorted(p for p in ROOT.iterdir() if p.is_dir() and p.name.startswith(prefix))
    if len(found) != 1:
        raise SystemExit(f"Лабораторная не найдена или имя неоднозначно: {prefix}")
    return found[0]


def run_lab(lab, target, quiet=False):
    """Return (passed, total). A crash in learner code counts as a failed check."""
    sys.path.insert(0, str(lab))
    # Labs reuse helper names such as sim.py, so drop the previous lab's copy.
    sys.modules.pop("sim", None)
    try:
        checks = load(lab / "checks.py", f"checks_{lab.name}")
        passed = 0
        for title, check in checks.CHECKS:
            try:
                check(load(lab / target, f"work_{lab.name}"))
                ok, note = True, ""
            except AssertionError as exc:
                ok, note = False, str(exc)
            except Exception as exc:  # noqa: BLE001 - report learner errors, keep going
                ok, note = False, f"исключение {type(exc).__name__}: {exc}"
            passed += ok
            if not quiet:
                print(f"[{'OK' if ok else '--'}] {title}" + (f"\n     {note}" if note else ""))
        return passed, len(checks.CHECKS)
    finally:
        sys.path.remove(str(lab))


def bundle_text():
    """All lab files as one JSON object: relative path -> text."""
    names = sorted(p for p in ROOT.rglob("*") if p.is_file() and p.suffix in {".py", ".jsonl", ".md"})
    files = {p.relative_to(ROOT).as_posix(): p.read_text(encoding="utf-8") for p in names}
    return json.dumps(files, ensure_ascii=False, indent=1) + "\n"


def self_test():
    failed = False
    for lab in sorted(p for p in ROOT.iterdir() if p.is_dir() and p.name.startswith("lab-")):
        good, total = run_lab(lab, "solution.py", quiet=True)
        start, _ = run_lab(lab, "task.py", quiet=True)
        ok = good == total and start < total
        failed |= not ok
        print(f"{'OK' if ok else 'FAIL'} {lab.name}: решение {good}/{total}, заготовка {start}/{total}")
    # An unpacked copy has no bundle, so there is nothing to compare.
    if BUNDLE.exists() and BUNDLE.read_text(encoding="utf-8") != bundle_text():
        failed = True
        print("FAIL labs-bundle.json устарел: python3 run.py --bundle")
    return 1 if failed else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("lab", nargs="?")
    parser.add_argument("--solution", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--bundle", action="store_true")
    args = parser.parse_args()
    if args.bundle:
        BUNDLE.write_text(bundle_text(), encoding="utf-8")
        return 0
    if args.self_test:
        return self_test()
    if not args.lab:
        parser.error("укажите лабораторную, например lab-01")
    passed, total = run_lab(find_lab(args.lab), "solution.py" if args.solution else "task.py")
    print(f"\nПройдено {passed} из {total}")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
