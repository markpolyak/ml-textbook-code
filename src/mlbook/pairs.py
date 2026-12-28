"""Пары предложений «русский — английский», гл. 7 книги 3: 80 000 коротких предложений
с переводом. Источник и лицензия (CC BY 2.0 FR) — data/PAIRS.md."""
from importlib.resources import files

import pandas as pd


def load():
    """Таблица со столбцами «русский», «английский», «номер_ru», «номер_en» (номера предложений
    в Tatoeba), «автор_ru» и «автор_en». Каждое предложение встречается в таблице один раз."""
    with (files("mlbook") / "data" / "pairs.csv.gz").open("rb") as f:
        return pd.read_csv(f, compression="gzip", keep_default_na=False)


def url(number):
    """Ссылка на предложение в Tatoeba по его номеру."""
    return f"https://tatoeba.org/ru/sentences/show/{number}"
