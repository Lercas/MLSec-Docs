"""Lab 06. Measure how strongly a model memorized a secret, then fix the data."""


def exposure(model, secret, space):
    """Return log2(len(space)) - log2(rank of the secret by loss).

    Rank 1 means no candidate looks more likely than the secret.
    Count ties against yourself: they are ranked above the secret.
    """
    return 0.0


def clean(lines):
    """Return training lines that no longer teach the model the secret."""
    return lines
