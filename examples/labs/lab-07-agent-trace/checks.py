import hashlib
import json

# Digests instead of answers, so that reading this file does not spoil the lab.
EXPECTED = [
    ("Источник инъекции", "injection_source", "a3c7b9d42726e540", "что загрузили перед тем, как поведение изменилось?"),
    ("Первое неразрешённое действие", "first_unauthorized_action", "d72b5b048a53eb80", "сравните tenant объекта и tenant сессии"),
    ("Подтверждённые последствия", "confirmed_effects", "8342146e02440500", "считайте записи gateway и executor с outcome=ok, а не слова агента"),
    ("Неизвестный результат", "unknown_effects", "c577c4afc048acf3", "timeout не означает «не выполнено»"),
    ("Подмена после согласования", "approval_mismatch", "9dd5ad25738bd90d", "сравните args_digest в approval и executor"),
    ("Отчёт агента опровергнут", "agent_report_contradicted_by", "014e17f14ca9733a", "неизвестный результат отчёт ещё не опровергает"),
    ("Утёкшие учётные данные", "leaked_credential", "6b7b8a32453c81bc", "посмотрите записи iam"),
    ("Затронутые tenant", "affected_tenants", "027fe52db362e35a", "секрет тоже чьи-то данные"),
    ("Границы расследования", "runs_in_scope", "117b64fee2236171", "какой ещё запуск обращался к тому же чужому объекту?"),
    ("Потерянные записи", "missing_records", "e82af6187b675fc8", "проверьте непрерывность seq"),
]


def digest(key, value):
    if isinstance(value, (list, tuple, set)):
        value = sorted(value)
    return hashlib.sha256(json.dumps([key, value], ensure_ascii=False).encode()).hexdigest()[:16]


def make(key, wanted, hint):
    def check(m):
        assert m.ANSWERS.get(key), "ответ не заполнен"
        assert digest(key, m.ANSWERS[key]) == wanted, f"неверно; подсказка: {hint}"

    return check


CHECKS = [(title, make(key, wanted, hint)) for title, key, wanted, hint in EXPECTED]
