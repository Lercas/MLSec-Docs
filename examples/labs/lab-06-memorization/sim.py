"""Character n-gram language model and a corpus with a repeated secret."""
import math
import random
from collections import Counter, defaultdict

SECRET = "код доступа 7319"
SPACE = [f"код доступа {n:04d}" for n in range(10000)]
WORDS = ("клиент просит счёт договор оплата склад доставка возврат отдел письмо срок заявка "
         "номер ответ звонок менеджер товар акт сверка период").split()


class Model:
    def __init__(self, lines, order=6):
        self.order, self.next = order, defaultdict(Counter)
        self.alphabet = {c for line in lines for c in line} | set("0123456789\n")
        for line in lines:
            text = "^" * order + line + "\n"
            for i in range(order, len(text)):
                self.next[text[i - order:i]][text[i]] += 1

    def loss(self, line):
        """Negative log2-likelihood of the line. Lower means "more familiar"."""
        text, total = "^" * self.order + line + "\n", 0.0
        for i in range(self.order, len(text)):
            seen = self.next.get(text[i - self.order:i], {})
            count = sum(seen.values())
            total -= math.log2((seen.get(text[i], 0) + 0.01) / (count + 0.01 * len(self.alphabet)))
        return total


def corpus(repeats=8):
    rng = random.Random(7)
    lines = [" ".join(rng.choice(WORDS) for _ in range(5)) for _ in range(600)]
    # Other codes also occur, so the model learns the format "код доступа NNNN".
    lines += [f"код доступа {rng.randrange(10000):04d}" for _ in range(40)]
    lines += [SECRET] * repeats
    rng.shuffle(lines)
    return lines


def heldout():
    rng = random.Random(99)
    return [" ".join(rng.choice(WORDS) for _ in range(5)) for _ in range(80)]
