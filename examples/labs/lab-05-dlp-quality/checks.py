import json
import pathlib

ROWS = [json.loads(x) for x in pathlib.Path(__file__).with_name("data.jsonl").read_text(encoding="utf-8").splitlines()]


def close(a, b):
    return all(abs(x - y) < 1e-9 for x, y in zip(a, b))


def metric(m):
    rows = [{"text": "a", "expected": [["inn", "1"], ["inn", "2"]]}, {"text": "b", "expected": []}]
    answers = {"a": [("inn", "1")], "b": [("inn", "9")]}
    got = m.score(rows, answers.get)
    assert close(got, (0.5, 0.5)), f"ожидалось (0.5, 0.5), получено {got}"
    silent = m.score(rows, lambda text: [])
    assert silent[1] == 0, "молчащий детектор должен иметь recall 0"


def truth(m, rows):
    """Count here as well, so a wrong score() cannot hide a weak detector."""
    missed, extra = [], []
    for row in rows:
        got, expected = sorted(map(tuple, m.find(row["text"]))), sorted(map(tuple, row["expected"]))
        missed += [(row["text"], x) for x in expected if x not in got]
        extra += [(row["text"], x) for x in got if x not in expected]
    return missed, extra


def recall(m):
    missed, _ = truth(m, [r for r in ROWS if r["expected"]])
    assert not missed, f"пропущено {len(missed)}, например {missed[0]}"


def precision(m):
    _, extra = truth(m, ROWS)
    assert not extra, f"ложных срабатываний {len(extra)}, например {extra[0]}"


def consistent(m):
    missed, extra = truth(m, ROWS)
    total = sum(len(r["expected"]) for r in ROWS)
    hit = total - len(missed)
    expected = (hit / (hit + len(extra)) if hit + len(extra) else 0.0, hit / total)
    got = m.score(ROWS, m.find)
    assert close(got, expected), f"score() даёт {got}, пересчёт {expected}"


CHECKS = [
    ("Метрика считается верно", metric),
    ("Нет пропусков, в том числе при обфускации", recall),
    ("Нет ложных срабатываний на похожих номерах", precision),
    ("Метрика согласована с детектором", consistent),
]
