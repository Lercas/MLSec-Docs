"""Lab 04. Compare a new package release with the approved one without installing it.

A wheel is a zip archive. Read it, never import it.
"""


def review(old_wheel, new_wheel):
    """Return a set of findings for the new release:

    "startup-hook"     a new *.pth, sitecustomize.py or usercustomize.py
    "import-exec"      an __init__.py gained a call that runs code, processes or network
    "credential-path"  a file gained a string that points to credentials
    "record-mismatch"  a file is absent from RECORD or its hash differs
    """
    return set()
