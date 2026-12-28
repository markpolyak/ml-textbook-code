"""Корпус новостей на русском языке, гл. 6–8 книги 3: 8000 статей, по 2000 в каждой
из четырёх рубрик. Источник и лицензия (CC BY 4.0) — data/NEWS.md."""
from importlib.resources import files

import pandas as pd

RUBRICS = ["спорт", "экономика", "культура", "технологии"]


def load():
    """Таблица со столбцами «рубрика», «заголовок», «текст», «страница» и «версия»
    (номера страницы и её версии в Викиновостях)."""
    with (files("mlbook") / "data" / "news.csv.gz").open("rb") as f:
        return pd.read_csv(f, compression="gzip")


def url(row):
    """Ссылка на статью в Викиновостях в той версии, из которой взят текст."""
    return f"https://ru.wikinews.org/w/index.php?oldid={row['версия']}"
