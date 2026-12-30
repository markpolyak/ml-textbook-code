"""Загрузка MNIST в кэш scikit-learn перед проверкой ноутбуков (CI).

OpenML время от времени отвечает кодом 412, а fetch_openml считает такой ответ отсутствием
набора и не повторяет запрос. Удачные ответы остаются в кэше (~/scikit_learn_data), поэтому
каждая попытка продолжает предыдущую, и ноутбуки читают MNIST уже с диска.
"""
import sys
import time

from sklearn.datasets import fetch_openml

ATTEMPTS = 20

for attempt in range(1, ATTEMPTS + 1):
    try:
        X, y = fetch_openml("mnist_784", version=1, return_X_y=True, as_frame=False)
        print(f"MNIST: {X.shape}, попытка {attempt}")
        sys.exit(0)
    except Exception as e:  # noqa: BLE001 — сеть: печатаем и повторяем
        print(f"попытка {attempt}: {type(e).__name__}: {e}", flush=True)
        time.sleep(min(5 * attempt, 30))
sys.exit("MNIST загрузить не удалось")
