"""Проверка ноутбуков.

    python tools/notebooks.py run   [файлы]   — выполнить ноутбуки, ошибка в ячейке — ошибка проверки
    python tools/notebooks.py run --fast [файлы] — то же, но долгое обучение сокращено (таблица FAST);
                                                 проверяется, что код работает, а не числа
    python tools/notebooks.py check [файлы]   — в репозитории ноутбуки хранятся без выходных данных
    python tools/notebooks.py strip [файлы]   — удалить выходные данные (перед коммитом)

Без списка файлов — все book*/*.ipynb. Пакет mlbook берётся из src/ (устанавливать не нужно).
"""
import os
import sys
import time
from pathlib import Path

import nbformat

ROOT = Path(__file__).resolve().parent.parent
KEEP_META = {"kernelspec", "language_info", "colab"}

# Сокращённый режим: замены в коде перед выполнением, сам файл ноутбука не меняется.
# Каждая строка должна встретиться в ноутбуке один раз, иначе — ошибка: ноутбук изменился, таблицу нужно поправить.
FAST = {
    "ch07_rnn.ipynb": [
        ("seed, steps=600)", "seed, steps=20)"),
        ("memory(kind, T, seed) for seed in range(5)", "memory(kind, T, seed) for seed in range(1)"),
        ('stream(d["текст"]) for d in', 'stream(d["текст"][:400]) for d in'),
        ("def fit_lm(layer, epochs=6,", "def fit_lm(layer, epochs=1,"),
        ("def fit_rubrics(mean, seed, epochs=8)", "def fit_rubrics(mean, seed, epochs=1)"),
        ("    for seed in range(3):\n        acc_valid", "    for seed in range(1):\n        acc_valid"),
        ("corpus[:76000], corpus[76000:78000], corpus[78000:]",
         "corpus[:20000], corpus[76000:76500], corpus[78000:78200]"),
        ("def fit_mt(epochs=15,", "def fit_mt(epochs=1,"),
    ],
    "ch08_attention.ipynb": [
        ("corpus[:76000], corpus[76000:78000], corpus[78000:]",
         "corpus[:20000], corpus[76000:76500], corpus[78000:78200]"),
        ("def fit_mt(model, epochs=15,", "def fit_mt(model, epochs=1,"),
        ("for _ in range(1000):\n            w, y = order_data(64)", "for _ in range(20):\n            w, y = order_data(64)"),
        ('stream(d["текст"]) for d in', 'stream(d["текст"][:400]) for d in'),
        ("lr=0.006, epochs=6)", "lr=0.006, epochs=1)"),
        ("seed, steps=600)", "seed, steps=20)"),
        ("test.data[:2000], np.array(test.targets[:2000])", "test.data[:100], np.array(test.targets[:100])"),
    ],
}


def notebooks(args):
    return [Path(a) for a in args] or sorted(ROOT.glob("book*/*.ipynb"))


def is_clean(nb):
    return all(not c.get("outputs") and c.get("execution_count") is None
               for c in nb.cells if c.cell_type == "code")


def strip(path):
    nb = nbformat.read(path, as_version=4)
    for c in nb.cells:
        if c.cell_type == "code":
            c.outputs, c.execution_count = [], None
        c.metadata = {}
    nb.metadata = {k: v for k, v in nb.metadata.items() if k in KEEP_META}
    nbformat.write(nb, path)


def shorten(nb, name):
    for old, new in FAST.get(name, []):
        found = [c for c in nb.cells if c.cell_type == "code" and old in c.source]
        if len(found) != 1 or found[0].source.count(old) != 1:
            raise ValueError(f"сокращённый режим: строка должна встретиться один раз: {old!r}")
        found[0].source = found[0].source.replace(old, new)


def run(path, fast=False):
    from nbclient import NotebookClient

    nb = nbformat.read(path, as_version=4)
    if fast:
        shorten(nb, path.name)
    paths = os.environ.get("PYTHONPATH", "").split(os.pathsep)
    if str(ROOT / "src") not in paths:
        os.environ["PYTHONPATH"] = os.pathsep.join(p for p in [str(ROOT / "src"), *paths] if p)
    NotebookClient(nb, timeout=7200, kernel_name="python3",
                   resources={"metadata": {"path": str(path.parent)}}).execute()


def main():
    fast = "--fast" in sys.argv
    cmd, files = sys.argv[1], notebooks([a for a in sys.argv[2:] if a != "--fast"])
    failed = []
    for p in files:
        if cmd == "strip":
            strip(p)
        elif cmd == "check":
            if not is_clean(nbformat.read(p, as_version=4)):
                failed.append(p)
                print(f"{p.name}: есть выходные данные — python tools/notebooks.py strip")
        elif cmd == "run":
            t = time.time()
            try:
                run(p, fast)
                mode = " (сокращённый режим)" if fast and p.name in FAST else ""
                print(f"{p.name}: ок{mode}, {time.time() - t:.0f} с")
            except Exception as e:  # noqa: BLE001 — печатаем и идём дальше
                failed.append(p)
                print(f"{p.name}: ОШИБКА\n{e}")
        else:
            sys.exit(__doc__)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
