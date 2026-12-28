"""Сборка pairs.csv.gz из выгрузки Tatoeba.

    python tools/pairs/build.py <папка с файлами Tatoeba>

Нужны файлы со страницы https://tatoeba.org/ru/downloads (папки per_language/rus и per_language/eng):
rus_sentences_detailed.tsv.bz2, eng_sentences_detailed.tsv.bz2, rus-eng_links.tsv.bz2.
Выгрузка обновляется каждую неделю, поэтому повторная сборка даст другой набор пар.
"""
import bz2
import random
import re
import sys
from pathlib import Path

import pandas as pd

SIZE = 80_000
BAD = re.compile(
    r"порн|проститу|секс|эроти|\bгол(?:ый|ая|ые|ым|ой|ую|ого|ых)\b|изнасил|насил|самоуб|суицид|нарко|героин|кокаин|уби[йлтв]|убь[юеё]|"
    r"застрел|зареза|труп|террор|бомб|фаши|наци[сз]|гитлер|еврей|евре|мусульм|негр|\bге[йяюи]\b|лесби|шлюх|сук[аиу]\b|дерьм|"
    r"\bжоп|говн|\bхер|\bху[йяеёи]|пизд|\bеб|\bбля|трах|пьян|умри|сдохн|"
    r"porn|prostitut|\bsex|naked|nude|rape|suicid|drug|heroin|cocaine|\bkill|murder|corpse|terror|bomb|nazi|hitler|"
    r"\bjew|muslim|nigg|\bgay|lesbian|whore|bitch|shit|fuck|\bass\b|asshole|\bdamn|drunk|\bdick\b", re.I)
RU = re.compile(r"[А-ЯЁ][А-Яа-яЁё ,\-—0-9]*[.!?]")
EN = re.compile(r"[A-Z][A-Za-z ,'\-0-9]*[.!?]")


def read(path):
    out = {}
    for line in bz2.open(path, "rt", encoding="utf-8"):
        number, _, text, author = line.rstrip("\n").split("\t")[:4]
        if author and author != "\\N":                    # лицензия требует указать автора
            out[int(number)] = (text.replace("’", "'").strip(), author)
    return out


def main(folder):
    rus, eng = (read(folder / f"{lang}_sentences_detailed.tsv.bz2") for lang in ("rus", "eng"))
    links = [tuple(map(int, s.split())) for s in bz2.open(folder / "rus-eng_links.tsv.bz2", "rt")]
    links = sorted((r, e) for r, e in links if r in rus and e in eng)
    random.Random(0).shuffle(links)
    rows, seen_rus, seen_eng = [], set(), set()
    for r, e in links:
        (ru, author_ru), (en, author_en) = rus[r], eng[e]
        key_ru, key_en = (re.sub(r"\W+", " ", s.lower()).strip() for s in (ru, en))
        if not (RU.fullmatch(ru) and EN.fullmatch(en)) or BAD.search(ru + " " + en):
            continue
        if not (2 <= len(key_ru.split()) <= 12 and 2 <= len(key_en.split()) <= 15):
            continue
        if key_ru in seen_rus or key_en in seen_eng:      # каждое предложение — только в одной паре
            continue
        seen_rus.add(key_ru)
        seen_eng.add(key_en)
        rows.append((ru, en, r, e, author_ru, author_en))
    print("подходящих пар:", len(rows))
    df = pd.DataFrame(rows[:SIZE], columns=["русский", "английский", "номер_ru", "номер_en", "автор_ru", "автор_en"])
    df.to_csv("pairs.csv.gz", index=False, compression={"method": "gzip", "compresslevel": 9, "mtime": 0})


if __name__ == "__main__":
    main(Path(sys.argv[1]))
