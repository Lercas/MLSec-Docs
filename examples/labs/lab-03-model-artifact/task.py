"""Lab 03. Find out what a pickle imports without loading it.

Never call pickle.load here: loading is what runs the attacker's code.
Useful: pickletools.genops(data) yields (opcode, argument, position).
"""
import pickletools  # noqa: F401

ALLOWED = {"collections.OrderedDict"}


def unsafe_imports(data):
    """Return a sorted list of imports ("module.name") that are not in ALLOWED.

    If the data cannot be parsed or an import cannot be resolved, raise ValueError.
    """
    return []


def unsafe_in_checkpoint(path):
    """The same for a zip checkpoint (.pt): check every *.pkl member."""
    return []
