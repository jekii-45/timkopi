import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import main
from modul import common
from seed_timkopi import read_tables


class TestTimKopiData(unittest.TestCase):
    def test_workbook_contains_all_eight_tables_and_expected_rows(self):
        tables = read_tables()

        self.assertEqual(
            {name: len(records) for name, records in tables.items()},
            {
                "kategori_produk": 8,
                "produk": 101,
                "role": 2,
                "user": 2,
                "tipe_pesanan": 2,
                "metode_pembayaran": 2,
                "transaksi": 2,
                "transaksi_detail": 3,
            },
        )
        self.assertEqual(tables["produk"]["86"]["nama_produk"], "Orange Mint Black")
        self.assertEqual(tables["transaksi"]["1"]["no_transaksi"], "TK-20261211-001")
        self.assertEqual(tables["transaksi"]["1"]["tanggal"], "2026-12-11")

    def test_seeded_json_matches_workbook_and_cli_exits(self):
        tables = read_tables()
        data_dir = Path(__file__).resolve().parents[1] / "data"
        for table_name, expected_records in tables.items():
            with (data_dir / f"{table_name}.json").open(encoding="utf-8") as file:
                self.assertEqual(json.load(file), expected_records)

        with patch("builtins.input", return_value="0"):
            main.jalankan_program()

    def test_crud_preserves_ids_and_blocks_deleting_referenced_rows(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            data_dir = Path(temp_dir)
            with patch.object(common, "DATA_DIR", data_dir):
                (data_dir / "kategori_produk.json").write_text(
                    json.dumps({"1": {"id": 1, "nama_kategori": "Coffee Series",
                                      "deskripsi": "Minuman", "status": "Aktif"}}),
                    encoding="utf-8",
                )
                (data_dir / "produk.json").write_text(
                    json.dumps({"1": {"id": 1, "id_kategori": 1,
                                      "nama_produk": "Americano", "ukuran": "M",
                                      "harga": 13000, "status": "Aktif"}}),
                    encoding="utf-8",
                )

                success, message = common.hapus("kategori_produk", 1)

                self.assertFalse(success)
                self.assertIn("masih digunakan", message)
                success, message = common.tambah(
                    "kategori_produk",
                    {"nama_kategori": "Seasonal", "deskripsi": "Menu khusus",
                     "status": "Aktif"},
                )
                self.assertTrue(success, message)
                self.assertIn("2", common.ambil_semua("kategori_produk"))


if __name__ == "__main__":
    unittest.main()
