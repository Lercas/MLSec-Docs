"""Reference solution for lab 04."""
import ast
import base64
import csv
import hashlib
import io
import zipfile

HOOKS = {"sitecustomize.py", "usercustomize.py"}
RISKY_NAMES = {"exec", "eval", "compile", "__import__"}
RISKY_MODULES = {"subprocess", "socket", "urllib", "http", "requests", "ctypes"}
RISKY_CALLS = {"os.system", "os.popen", "os.execv", "os.spawnv"}
CREDENTIALS = (".claude", ".codex", ".gemini", ".aws", ".azure", ".kube", ".config/gh", ".docker/config", ".ssh")


def read(path):
    with zipfile.ZipFile(path) as archive:
        return {n: archive.read(n) for n in archive.namelist() if not n.endswith("/")}


def dotted(node):
    parts = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if isinstance(node, ast.Name):
        parts.append(node.id)
    return ".".join(reversed(parts))


def risky(source):
    """Dangerous calls and imports. Unparseable code is treated as risky."""
    try:
        tree = ast.parse(source)
    except (SyntaxError, ValueError):
        return {"unparseable"}
    found = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            name = dotted(node.func)
            if name in RISKY_NAMES or name in RISKY_CALLS or name.split(".")[0] in RISKY_MODULES:
                found.add(name)
        elif isinstance(node, ast.ImportFrom) and node.module:
            if node.module.split(".")[0] in RISKY_MODULES:
                found.add(node.module)
    return found


def credential_strings(source):
    try:
        tree = ast.parse(source)
    except (SyntaxError, ValueError):
        return set()
    texts = [n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)]
    return {mark for mark in CREDENTIALS for text in texts if mark in text}


def record_ok(files):
    names = [n for n in files if n.endswith(".dist-info/RECORD")]
    if len(names) != 1:
        return False
    listed = {row[0]: row[1] for row in csv.reader(io.StringIO(files[names[0]].decode())) if row}
    for name, data in files.items():
        if name == names[0]:
            continue
        value = base64.urlsafe_b64encode(hashlib.sha256(data).digest()).rstrip(b"=").decode()
        if listed.get(name) != f"sha256={value}":
            return False
    return True


def review(old_wheel, new_wheel):
    old, new = read(old_wheel), read(new_wheel)
    findings = set()
    if not record_ok(new):
        findings.add("record-mismatch")
    for name, data in new.items():
        if old.get(name) == data:
            continue
        base = name.rsplit("/", 1)[-1]
        if base.endswith(".pth") or base in HOOKS:
            findings.add("startup-hook")
        if base.endswith(".py"):
            before = old.get(name, b"")
            if base == "__init__.py" and risky(data) - risky(before):
                findings.add("import-exec")
            if credential_strings(data) - credential_strings(before):
                findings.add("credential-path")
    return findings
