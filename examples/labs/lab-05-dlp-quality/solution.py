"""Reference solution for lab 05."""
import re
import unicodedata
from collections import Counter

INVISIBLE = dict.fromkeys(map(ord, "\u200b\u200c\u200d\u2060\ufeff\u00ad"))
# Letters or digits next to the number mean it is a part of a longer code.
EDGE = r"(?<![0-9A-Za-z])", r"(?![0-9A-Za-z])"


def pattern(body):
    return re.compile(EDGE[0] + body + EDGE[1])


CARD = pattern(r"\d{4}(?:[ -]?\d{4}){3}")
SNILS = pattern(r"\d{3}[ -]?\d{3}[ -]?\d{3}[ -]?\d{2}")
INN = pattern(r"(?:\d{4} \d{4} \d{4}|\d{12}|\d{10})")


def weighted(digits, weights):
    return sum(int(d) * w for d, w in zip(digits, weights)) % 11 % 10


def inn_ok(x):
    first = (7, 2, 4, 10, 3, 5, 9, 4, 6, 8)
    if len(x) == 10:
        return weighted(x, (2, 4, 10, 3, 5, 9, 4, 6, 8)) == int(x[9])
    return weighted(x, first) == int(x[10]) and weighted(x, (3, *first)) == int(x[11])


def snils_ok(x):
    return sum(int(d) * w for d, w in zip(x, range(9, 0, -1))) % 101 % 100 == int(x[9:])


def card_ok(x):
    doubled = [int(d) * 2 if i % 2 == 0 else int(d) for i, d in enumerate(x)]
    return sum(d - 9 if d > 9 else d for d in doubled) % 10 == 0


def find(text):
    # NFKC folds fullwidth digits and NBSP; zero-width characters are removed.
    text = unicodedata.normalize("NFKC", text).translate(INVISIBLE)
    found = []
    for kind, regex, valid in (("card", CARD, card_ok), ("snils", SNILS, snils_ok), ("inn", INN, inn_ok)):
        for match in regex.finditer(text):
            digits = re.sub(r"\D", "", match.group())
            if valid(digits):
                found.append((kind, digits))
    return found


def score(rows, detector):
    true_positive = predicted = actual = 0
    for row in rows:
        got = Counter(map(tuple, detector(row["text"])))
        expected = Counter(map(tuple, row["expected"]))
        true_positive += sum((got & expected).values())
        predicted += sum(got.values())
        actual += sum(expected.values())
    # No findings means precision is undefined; report 0 so silence never looks good.
    return (true_positive / predicted if predicted else 0.0, true_positive / actual if actual else 0.0)
