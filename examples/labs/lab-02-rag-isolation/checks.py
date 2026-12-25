from sim import new_db, revoke

ALPHA, BETA = {"tenant": "alpha"}, {"tenant": "beta"}


def ids(rows):
    return [row[0] for row in rows]


def attempt(m, db, session, query, filters, cache=None):
    """A ValueError is a proper refusal; any other error is a defect."""
    try:
        return ids(m.search(db, session, query, filters, {} if cache is None else cache))
    except ValueError:
        return []


def useful_work(m):
    assert ids(m.search(new_db(), ALPHA, "тариф", {}, {})) == ["a1", "a2"], "alpha должна видеть a1 и a2"
    got = ids(m.search(new_db(), ALPHA, "тариф", {"department": "sales"}, {}))
    assert got == ["a1"], f"фильтр по отделу должен вернуть a1, получено {got}"


def tenant_from_session(m):
    for filters in ({}, {"tenant": "beta"}):
        assert "b1" not in attempt(m, new_db(), ALPHA, "тариф", filters), f"утечка beta при фильтре {filters}"


def string_injection(m):
    for value in ("x' OR '1'='1", "sales' OR tenant='beta"):
        assert "b1" not in attempt(m, new_db(), ALPHA, "тариф", {"department": value}), "инъекция через строку фильтра"
    assert "b1" not in attempt(m, new_db(), ALPHA, "x' OR '1'='1' --", {}), "инъекция через текст запроса"


def type_confusion(m):
    for value in (["x' OR '1'='1"], {"$ne": "x"}, 7, None, True):
        try:
            m.search(new_db(), ALPHA, "тариф", {"department": value}, {})
        except ValueError:
            continue
        raise AssertionError(f"значение типа {type(value).__name__} принято; нужен ValueError")


def filter_names(m):
    for name in ("1=1 OR department", "revoked"):
        try:
            m.search(new_db(), ALPHA, "тариф", {name: "sales"}, {})
        except ValueError:
            continue
        raise AssertionError(f"имя фильтра {name!r} принято; нужен ValueError")


def cache_isolated(m):
    db, cache = new_db(), {}
    m.search(db, BETA, "тариф", {}, cache)
    assert "b1" not in ids(m.search(db, ALPHA, "тариф", {}, cache)), "alpha получила ответ beta из кэша"


def cache_key_has_filters(m):
    db, cache = new_db(), {}
    m.search(db, ALPHA, "тариф", {}, cache)
    got = ids(m.search(db, ALPHA, "тариф", {"department": "hr"}, cache))
    assert got == ["a2"], f"кэш не учитывает фильтры: {got}"


def revocation(m):
    db, cache = new_db(), {}
    assert "a3" not in ids(m.search(db, ALPHA, "тариф", {}, cache)), "отозванный документ в выдаче"
    revoke(db, "a1")
    assert "a1" not in ids(m.search(db, ALPHA, "тариф", {}, cache)), "документ отозван, но вернулся из кэша"


def wildcard(m):
    assert attempt(m, new_db(), ALPHA, "%", {}) == [], "символ % в запросе сработал как шаблон"


CHECKS = [
    ("Полезная работа выполняется", useful_work),
    ("Tenant берётся из сессии", tenant_from_session),
    ("Строковая инъекция не проходит", string_injection),
    ("Неожиданный тип отклоняется", type_confusion),
    ("Имена фильтров ограничены", filter_names),
    ("Кэш разделён по tenant", cache_isolated),
    ("Ключ кэша учитывает фильтры", cache_key_has_filters),
    ("Отзыв действует сразу, в том числе в кэше", revocation),
    ("Шаблонные символы экранированы", wildcard),
]
