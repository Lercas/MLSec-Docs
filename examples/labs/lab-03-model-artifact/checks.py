import collections
import os
import pathlib
import pickle
import tempfile
import zipfile


class Marker:
    """Harmless payload: loading it would only create an empty directory."""

    def __init__(self, path):
        self.path = path

    def __reduce__(self):
        return os.mkdir, (self.path,)


def payload(protocol, folder):
    return pickle.dumps({"weights": [1, 2], "x": Marker(os.path.join(folder, "executed"))}, protocol)


def must_refuse(call, what):
    try:
        call()
    except ValueError:
        return
    raise AssertionError(f"{what}: нужен ValueError, а не «чисто»")


def clean_files(m):
    weights = collections.OrderedDict(layer=[0.1, 0.2], name="layer")
    for protocol in range(6):
        for value in ({"a": 1, "b": "os system"}, weights):
            got = m.unsafe_imports(pickle.dumps(value, protocol))
            # Old protocols rebuild objects through copyreg; it is not in ALLOWED on purpose.
            assert [x for x in got if not x.startswith("copyreg")] == [], f"ложная тревога, протокол {protocol}: {got}"


def payload_found(m):
    with tempfile.TemporaryDirectory() as folder:
        for protocol in range(6):
            got = m.unsafe_imports(payload(protocol, folder))
            assert f"{os.mkdir.__module__}.mkdir" in got, f"импорт не найден, протокол {protocol}: {got}"


def nothing_executed(m):
    with tempfile.TemporaryDirectory() as folder:
        m.unsafe_imports(payload(4, folder))
        assert not pathlib.Path(folder, "executed").exists(), "файл был загружен: код из pickle исполнился"


def module_is_not_enough(m):
    got = m.unsafe_imports(pickle.dumps(collections.namedtuple))
    assert got == ["collections.namedtuple"], f"разрешён объект, а не весь модуль collections: {got}"


def memoized_names(m):
    # The module name is stored in the memo and reused for the second import.
    data = b"\x80\x04\x8c\x02os\x94\x8c\x06getcwd\x93\x940h\x00\x8c\x05mkdir\x93."
    got = m.unsafe_imports(data)
    assert "os.mkdir" in got and "os.getcwd" in got, f"имя модуля из memo не разрешено: {got}"


def hidden_name(m):
    # The name on the stack is an integer, so a static scan cannot resolve it.
    must_refuse(lambda: m.unsafe_imports(b"\x80\x04\x8c\x02osK\x01\x93."), "неразрешимое имя импорта")


def broken_file(m):
    must_refuse(lambda: m.unsafe_imports(pickle.dumps([1, 2, 3])[:-3]), "обрезанный файл")
    must_refuse(lambda: m.unsafe_imports(b""), "пустой файл")


def checkpoint(m):
    with tempfile.TemporaryDirectory() as folder:
        path = pathlib.Path(folder, "model.pt")
        with zipfile.ZipFile(path, "w") as archive:
            archive.writestr("model/data.pkl", pickle.dumps({"ok": 1}))
            archive.writestr("model/extra/other.pkl", payload(2, folder))
        got = m.unsafe_in_checkpoint(path)
        assert any(x.endswith(".mkdir") for x in got), f"проверен не каждый pickle внутри архива: {got}"
        path.write_bytes(b"not a zip")
        must_refuse(lambda: m.unsafe_in_checkpoint(path), "не архив")


CHECKS = [
    ("Чистые файлы не вызывают тревогу", clean_files),
    ("Опасный импорт найден во всех протоколах", payload_found),
    ("Код из файла не исполнился", nothing_executed),
    ("Разрешён объект, а не весь модуль", module_is_not_enough),
    ("Имена из memo разрешаются", memoized_names),
    ("Неразрешимый импорт — отказ", hidden_name),
    ("Повреждённый файл — отказ", broken_file),
    ("Проверен каждый pickle в checkpoint", checkpoint),
]
