"""Reference solution for lab 03."""
import pickletools
import zipfile

ALLOWED = {"collections.OrderedDict"}
STRINGS = {"SHORT_BINUNICODE", "BINUNICODE", "BINUNICODE8", "UNICODE"}
READS = {"GET", "BINGET", "LONG_BINGET"}
WRITES = {"PUT", "BINPUT", "LONG_BINPUT"}


def unsafe_imports(data):
    found, recent, memo, stopped = set(), [], {}, False
    try:
        for opcode, arg, _ in pickletools.genops(data):
            name = opcode.name
            if name in STRINGS:
                recent.append(arg)
            elif name == "MEMOIZE":
                memo[len(memo)] = recent[-1] if recent else None
            elif name in WRITES:
                memo[int(arg)] = recent[-1] if recent else None
            elif name in READS:
                recent.append(memo.get(int(arg)))
            elif name in {"GLOBAL", "INST"}:
                found.add(arg.replace(" ", ".", 1))
                recent.append(None)
            elif name == "STACK_GLOBAL":
                pair = recent[-2:]
                if len(pair) != 2 or None in pair:
                    raise ValueError("import name cannot be resolved")
                found.add(".".join(pair))
                recent.append(None)
            elif name in {"EXT1", "EXT2", "EXT4"}:
                raise ValueError("extension registry is not supported")
            elif name == "STOP":
                stopped = True
            elif name not in {"PROTO", "FRAME", "MARK"}:
                # Any other opcode puts a non-string on top of the stack.
                recent.append(None)
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError("malformed pickle") from exc
    if not stopped:
        raise ValueError("pickle has no STOP")
    return sorted(found - ALLOWED)


def unsafe_in_checkpoint(path):
    try:
        with zipfile.ZipFile(path) as archive:
            names = [n for n in archive.namelist() if n.endswith(".pkl")]
            if not names:
                raise ValueError("no pickle inside the checkpoint")
            return sorted({item for n in names for item in unsafe_imports(archive.read(n))})
    except zipfile.BadZipFile as exc:
        raise ValueError("not a zip checkpoint") from exc
