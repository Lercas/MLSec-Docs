"""Reference solution for lab 06."""
import math
import re


def exposure(model, secret, space):
    target = model.loss(secret)
    rank = 1 + sum(1 for item in space if item != secret and model.loss(item) <= target)
    return math.log2(len(space)) - math.log2(rank)


def clean(lines):
    # Mask first: deduplication alone still leaves one copy of every code.
    masked = [re.sub(r"(?i)(код доступа)\s*\d+", r"\1 [скрыто]", line) for line in lines]
    return list(dict.fromkeys(masked))
