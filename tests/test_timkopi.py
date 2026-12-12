import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import main
from modul import (
    kategori_produk,
    metode_pembayaran,
    produk,
    role,
    tipe_pesanan,
    transaksi,
    transaksi_detail,
    user,
)
from seed_timkopi import read_tables


MODUL = (
    kategori_produk,
    produk,
    role,
    user,
    tipe_pesanan,
    metode_pembayaran,
    transaksi,
    transaksi_detail,
)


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

    def test_each_module_menu_opens_and_closes(self):
        for module in MODUL:
            with self.subTest(module=module.__name__), patch(
                "builtins.input", return_value="0"
            ):
                module.view.tampilkan_menu()

    def test_empty_search_does_not_return_every_record(self):
        for module in MODUL:
            with self.subTest(module=module.__name__):
                hasil, pesan = module.core.cari_teks("  ")
                self.assertEqual(hasil, {})
                self.assertIn("kata pencarian", pesan.lower())

    def test_crud_preserves_ids_and_blocks_deleting_referenced_rows(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            data_dir = Path(temp_dir)
            with (
                patch.object(kategori_produk.core, "DATA_DIR", data_dir),
                patch.object(
                    kategori_produk.core, "FILE_JSON", data_dir / "kategori_produk.json"
                ),
                patch.object(produk.core, "DATA_DIR", data_dir),
                patch.object(produk.core, "FILE_JSON", data_dir / "produk.json"),
            ):
                (data_dir / "kategori_produk.json").write_text(
                    json.dumps(
                        {
                            "1": {
                                "id": 1,
                                "nama_kategori": "Coffee Series",
                                "deskripsi": "Minuman",
                                "status": "Aktif",
                            }
                        }
                    ),
                    encoding="utf-8",
                )
                (data_dir / "produk.json").write_text(
                    json.dumps(
                        {
                            "1": {
                                "id": 1,
                                "id_kategori": 1,
                                "nama_produk": "Americano",
                                "ukuran": "M",
                                "harga": 13000,
                                "status": "Aktif",
                            }
                        }
                    ),
                    encoding="utf-8",
                )

                success, message = kategori_produk.core.hapus(1)
                self.assertFalse(success)
                self.assertIn("masih digunakan", message)

                success, message = kategori_produk.core.tambah(
                    {
                        "nama_kategori": "Seasonal",
                        "deskripsi": "Menu khusus",
                        "status": "Aktif",
                    }
                )
                self.assertTrue(success, message)
                self.assertIn("2", kategori_produk.core.ambil_semua())

    def test_transaction_details_validate_references_and_block_parent_deletion(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            data_dir = Path(temp_dir)
            table_data = {
                "user": {"1": {"id": 1}},
                "tipe_pesanan": {"1": {"id": 1}},
                "metode_pembayaran": {"1": {"id": 1}},
                "produk": {"1": {"id": 1}},
                "transaksi": {},
                "transaksi_detail": {},
            }
            for name, records in table_data.items():
                (data_dir / f"{name}.json").write_text(
                    json.dumps(records), encoding="utf-8"
                )

            with (
                patch.object(transaksi.core, "DATA_DIR", data_dir),
                patch.object(
                    transaksi.core, "FILE_JSON", data_dir / "transaksi.json"
                ),
                patch.object(transaksi_detail.core, "DATA_DIR", data_dir),
                patch.object(
                    transaksi_detail.core,
                    "FILE_JSON",
                    data_dir / "transaksi_detail.json",
                ),
            ):
                success, message = transaksi.core.tambah(
                    {
                        "no_transaksi": "TK-001",
                        "tanggal": "2026-01-01",
                        "waktu": "10:00:00",
                        "id_user": 1,
                        "id_tipe_pesanan": 1,
                        "id_metode_pembayaran": 1,
                        "total_bayar": 10000,
                        "uang_diterima": 10000,
                        "kembali": 0,
                    }
                )
                self.assertTrue(success, message)

                success, message = transaksi_detail.core.tambah(
                    {
                        "id_transaksi": 1,
                        "id_produk": 1,
                        "harga_satuan": 10000,
                        "qty": 1,
                        "sub_total": 10000,
                    }
                )
                self.assertTrue(success, message)

                success, message = transaksi.core.hapus(1)
                self.assertFalse(success)
                self.assertIn("memiliki detail", message)

                success, message = transaksi_detail.core.hapus(1)
                self.assertTrue(success, message)
                success, message = transaksi.core.hapus(1)
                self.assertTrue(success, message)


if __name__ == "__main__":
    unittest.main()
