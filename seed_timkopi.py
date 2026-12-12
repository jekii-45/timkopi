import argparse
import json
from datetime import date, datetime, time
from pathlib import Path

from openpyxl import load_workbook


ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
WORKBOOK_PATH = ROOT / "Studi Kasus - Timkopi.xlsx"


def _json_value(value):
    if isinstance(value, datetime):
        return value.date().isoformat()
    if isinstance(value, (date, time)):
        return value.isoformat()
    return value


def read_tables():
    if not WORKBOOK_PATH.exists():
        raise FileNotFoundError(f"Workbook tidak ditemukan: {WORKBOOK_PATH}")

    workbook = load_workbook(WORKBOOK_PATH, data_only=True, read_only=True)
    try:
        rows = list(workbook.active.iter_rows(values_only=True))
    finally:
        workbook.close()

    labels = {
        str(value).strip(): index
        for index, value in enumerate(rows[0], start=1)
        if value is not None
    }

    tables = {}
    for table_name, start_column in labels.items():
        headers = []
        column = start_column
        while column <= len(rows[1]):
            header = rows[1][column - 1]
            if header is None:
                break
            headers.append(str(header).strip())
            column += 1

        if not headers or headers[0] != "id":
            continue

        records = {}
        for row in rows[2:]:
            values = row[start_column - 1 : start_column - 1 + len(headers)]
            record_id = values[0]
            if record_id is None:
                continue
            record = {
                header: _json_value(value)
                for header, value in zip(headers, values)
            }
            records[str(record_id)] = record
        tables[table_name] = records

    expected_tables = {
        "kategori_produk",
        "produk",
        "role",
        "user",
        "tipe_pesanan",
        "metode_pembayaran",
        "transaksi",
        "transaksi_detail",
    }
    missing = expected_tables.difference(tables)
    if missing:
        raise ValueError(f"Tabel tidak ditemukan di workbook: {', '.join(sorted(missing))}")
    return tables


def seed(force=False):
    tables = read_tables()
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    created = []
    skipped = []

    for table_name, records in tables.items():
        path = DATA_DIR / f"{table_name}.json"
        if path.exists() and not force:
            skipped.append(path.name)
            continue
        with path.open("w", encoding="utf-8") as file:
            json.dump(records, file, indent=4, ensure_ascii=False)
            file.write("\n")
        created.append(path.name)

    return tables, created, skipped


def main():
    parser = argparse.ArgumentParser(
        description="Inisialisasi tabel JSON TimKopi dari workbook sumber."
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Timpa semua JSON yang sudah ada dengan data workbook.",
    )
    args = parser.parse_args()
    tables, created, skipped = seed(force=args.force)

    for table_name, records in tables.items():
        print(f"{table_name}: {len(records)} data")
    if created:
        print(f"File dibuat: {', '.join(created)}")
    if skipped:
        print(f"File dilewati (sudah ada): {', '.join(skipped)}")


if __name__ == "__main__":
    main()
