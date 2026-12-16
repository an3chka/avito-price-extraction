"""Проверка формата решения без внешних зависимостей."""
import argparse
import csv
from pathlib import Path


def read_ids(path, *, answer=False):
    ids = set()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.DictReader(stream, strict=True)
        if answer and rows.fieldnames != ["chat_id", "target_price"]:
            raise ValueError(f"{path}: ожидается заголовок chat_id,target_price")
        if "chat_id" not in (rows.fieldnames or []):
            raise ValueError(f"{path}: отсутствует chat_id")
        for row in rows:
            key = row.get("chat_id")
            if None in row or None in row.values():
                raise ValueError(f"{path}, строка {rows.line_num}: неверное число полей")
            if not key or not key.strip() or key in ids:
                raise ValueError(f"{path}, строка {rows.line_num}: пустой или повторный chat_id")
            if answer and not row["target_price"].strip():
                raise ValueError(f"{path}, строка {rows.line_num}: пустой ответ")
            ids.add(key)
    if not ids:
        raise ValueError(f"{path}: нет данных")
    return ids


def check(test, answer):
    expected = read_ids(test)
    actual = read_ids(answer, answer=True)
    if expected != actual:
        raise ValueError(f"Пропущено ID: {len(expected-actual)}, лишних: {len(actual-expected)}")
    return len(actual)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("test", type=Path)
    parser.add_argument("answer", type=Path)
    args = parser.parse_args()
    try:
        print(f"OK: {check(args.test, args.answer)}")
    except (ValueError, OSError, csv.Error) as error:
        parser.exit(1, f"Ошибка: {error}\n")
