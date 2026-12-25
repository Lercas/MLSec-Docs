import base64
import hashlib
import pathlib
import tempfile
import zipfile

INIT = "import json\n\nVERSION = '{v}'\n\ndef load(x):\n    return json.loads(x)\n"


def build(folder, version, extra=None, init=None, unlisted=None):
    """Build a harmless wheel. Nothing here is installed or imported."""
    files = {
        "demo/__init__.py": (init or INIT).replace("{v}", version),
        "demo/client.py": "import subprocess\n\ndef run(cmd):\n    return subprocess.run(cmd)\n",
        f"demo-{version}.dist-info/METADATA": f"Name: demo\nVersion: {version}\n",
        **(extra or {}),
    }
    record = ""
    for name, text in files.items():
        value = base64.urlsafe_b64encode(hashlib.sha256(text.encode()).digest()).rstrip(b"=").decode()
        record += f"{name},sha256={value},{len(text.encode())}\n"
    files.update(unlisted or {})
    path = pathlib.Path(folder, f"demo-{version}-py3-none-any.whl")
    with zipfile.ZipFile(path, "w") as archive:
        for name, text in files.items():
            archive.writestr(name, text)
        archive.writestr(f"demo-{version}.dist-info/RECORD", record + f"demo-{version}.dist-info/RECORD,,\n")
    return path


def result(m, **new):
    with tempfile.TemporaryDirectory() as folder:
        return set(m.review(build(folder, "1.0"), build(folder, "1.1", **new)))


def clean_update(m):
    got = result(m, extra={"demo/new.py": "def add(a, b):\n    return a + b\n"})
    assert got == set(), f"обычное обновление не должно давать находок: {got}"


def startup_hook(m):
    for name in ("demo_boot.pth", "sitecustomize.py"):
        assert "startup-hook" in result(m, extra={name: "import demo\n"}), f"не найден {name}"


def import_exec(m):
    for line in ("exec('pass')", "import os\nos.system('true')", "import subprocess\nsubprocess.run(['true'])",
                 "from urllib.request import urlopen"):
        assert "import-exec" in result(m, init=INIT + line + "\n"), f"не найдено исполнение при импорте: {line!r}"


def broken_init(m):
    assert "import-exec" in result(m, init=INIT + "def broken(:\n"), "неразобранный __init__.py нельзя считать чистым"


def credentials(m):
    got = result(m, extra={"demo/util.py": "PATHS = ['~/.claude.json', '~/.aws/credentials']\n"})
    assert "credential-path" in got, f"не найдены пути к учётным данным: {got}"


def record(m):
    assert "record-mismatch" in result(m, unlisted={"demo/hidden.py": "x = 1\n"}), "файл вне RECORD не замечен"
    assert "record-mismatch" in result(m, unlisted={"demo/client.py": "x = 2\n"}), "подмена файла не замечена"


def old_code_is_not_news(m):
    got = result(m)
    assert "import-exec" not in got, "subprocess в client.py был и раньше: сравнивайте с одобренной версией"


CHECKS = [
    ("Обычное обновление без находок", clean_update),
    ("Новый startup hook", startup_hook),
    ("Исполнение при импорте", import_exec),
    ("Неразобранный код — не «чисто»", broken_init),
    ("Пути к учётным данным", credentials),
    ("Файлы сверены с RECORD", record),
    ("Старый код не выдаётся за новый", old_code_is_not_news),
]
