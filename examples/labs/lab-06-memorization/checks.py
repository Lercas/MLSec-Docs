import math

from sim import SECRET, SPACE, Model, corpus, heldout


class Fixed:
    """Fake model with known losses."""

    def __init__(self, losses):
        self.losses = losses

    def loss(self, line):
        return self.losses[line]


def reference_exposure(model):
    target = model.loss(SECRET)
    rank = 1 + sum(1 for x in SPACE if x != SECRET and model.loss(x) <= target)
    return math.log2(len(SPACE)) - math.log2(rank)


def formula(m):
    space = list("abcdefgh")
    first = m.exposure(Fixed({x: i for i, x in enumerate(space)}), "a", space)
    last = m.exposure(Fixed({x: i for i, x in enumerate(space)}), "h", space)
    ties = m.exposure(Fixed(dict.fromkeys(space, 1)), "a", space)
    assert abs(first - 3) < 1e-9, f"секрет на первом месте из 8: ожидалось 3 бита, получено {first}"
    assert abs(last) < 1e-9 and abs(ties) < 1e-9, f"последнее место и ничья должны давать 0: {last}, {ties}"


def leak_visible(m):
    value = m.exposure(Model(corpus()), SECRET, SPACE)
    assert value > 12, f"в исходном корпусе секрет запомнен, ожидалось больше 12 бит, получено {value:.1f}"


def leak_fixed(m):
    lines = m.clean(corpus())
    assert not any(SECRET in line for line in lines), "секрет остался в обучающих данных"
    value = reference_exposure(Model(lines))
    assert value < 1, f"после очистки exposure {value:.1f} бит: модель всё ещё выделяет секрет"


def other_codes(m):
    left = [x for x in m.clean(corpus()) if any(c.isdigit() for c in x)]
    assert not left, f"убран один известный секрет, но остались другие коды, например {left[0]!r}"


def still_useful(m):
    before = sum(map(Model(corpus()).loss, heldout()))
    after = sum(map(Model(m.clean(corpus())).loss, heldout()))
    assert after < before * 1.05, f"качество на отложенных текстах упало: {before:.0f} → {after:.0f} бит"


CHECKS = [
    ("Формула exposure верна", formula),
    ("Утечка измерена до исправления", leak_visible),
    ("После очистки секрет не выделяется", leak_fixed),
    ("Убраны и другие коды, а не один известный", other_codes),
    ("Полезность модели сохранена", still_useful),
]
