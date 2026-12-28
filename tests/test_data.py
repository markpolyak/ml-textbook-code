import numpy as np

from mlbook import examples, flats, latency, modules, news, pairs


def test_reproducible():
    for f in (flats.load, modules.load, latency.load):
        assert f().equals(f())


def test_flats():
    df = flats.load()
    assert list(df.columns) == ["площадь", "район", "этаж", "год", "метро", "цена"]
    assert set(df["район"]) == set(flats.DISTRICTS)
    assert 0 < df["год"].isna().mean() < 0.15          # пропуски есть, но их мало
    assert (df["этаж"] >= 1).all() and (df["цена"] > 0).all()


def test_flats_figures_unchanged():
    # рисунки 2.1, 2.2, 2.3, 6.2 книги построены по этим числам
    d = flats.make()
    assert np.isclose(d["area"][:3], [54.388, 38.918, 61.917], atol=1e-3).all()
    assert np.isclose(d["price"].mean(), 8.661, atol=1e-3)


def test_modules():
    df = modules.load()
    assert list(df.columns) == modules.FEATURES + ["ошибка"]
    assert set(df["ошибка"]) == {0, 1}
    assert 0.15 < df["ошибка"].mean() < 0.35


def test_examples():
    assert examples.modules5().shape == (5, 5)
    assert examples.flats6()["год"].median() == 2005
    assert examples.scores10()["y"].eq(1).sum() == 4
    texts, y = examples.spam6()
    assert len(texts) == len(y) == 6


def test_modules_defect_rate():
    base = modules.make(500, 0)
    rare = modules.make(500, 0, defect_rate=0.05)
    assert abs(rare["p"].mean() - 0.05) < 1e-6
    assert (rare["lines"] == base["lines"]).all()      # признаки те же, меняется только доля ошибок
    assert modules.load(500, 0, 0.05)["ошибка"].mean() < modules.load(500, 0)["ошибка"].mean()


def test_news():
    df = news.load()
    assert list(df.columns) == ["рубрика", "заголовок", "текст", "страница", "версия"]
    assert df["рубрика"].value_counts().to_dict() == {r: 2000 for r in news.RUBRICS}
    assert df["страница"].is_unique and df.notna().all().all()
    assert news.url(df.iloc[0]).startswith("https://ru.wikinews.org/")


def test_pairs():
    df = pairs.load()
    assert list(df.columns) == ["русский", "английский", "номер_ru", "номер_en", "автор_ru", "автор_en"]
    assert len(df) == 80_000 and (df != "").all().all()
    assert df["русский"].is_unique and df["английский"].is_unique
