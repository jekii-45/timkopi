# nofian
import json
from pathlib import Path


DATA_DIR = Path(__file__).resolve().parents[2] / "data"
FILE_JSON = DATA_DIR / "transaksi_detail.json"


def _muat_tabel(nama_file):
    with (DATA_DIR / nama_file).open("r", encoding="utf-8") as file:
        return json.load(file)


def ambil_semua():
    with FILE_JSON.open("r", encoding="utf-8") as file:
        return json.load(file)


def cari_id(id_data):
    hasil = ambil_semua().get(str(id_data))
    if hasil is None:
        return None, f"Detail transaksi dengan ID {id_data} tidak ditemukan."
    return hasil, "Data ditemukan."


def cari_teks(kata):
    kata = kata.strip().lower()
    if not kata:
        return {}, "Masukkan kata pencarian."
    hasil = {
        id_data: rincian
        for id_data, rincian in ambil_semua().items()
        if kata in str(rincian["id_transaksi"]) or kata in str(rincian["id_produk"])
    }
    return hasil, "Data ditemukan." if hasil else "Data tidak ditemukan."


def _validasi(data):
    for field in ("id_transaksi", "id_produk", "harga_satuan", "qty", "sub_total"):
        try:
            data[field] = int(data[field])
        except (TypeError, ValueError):
            return f"{field.replace('_', ' ').capitalize()} harus berupa angka bulat."
        if data[field] < 0:
            return f"{field.replace('_', ' ').capitalize()} tidak boleh negatif."
    if data["qty"] < 1:
        return "Qty minimal 1."
    if str(data["id_transaksi"]) not in _muat_tabel("transaksi.json"):
        return "Transaksi tidak ditemukan."
    if str(data["id_produk"]) not in _muat_tabel("produk.json"):
        return "Produk tidak ditemukan."
    return ""


def tambah(data):
    detail = ambil_semua()
    error = _validasi(data)
    if error:
        return False, error
    id_baru = max((int(id_data) for id_data in detail), default=0) + 1
    detail[str(id_baru)] = {"id": id_baru, **data}
    with FILE_JSON.open("w", encoding="utf-8") as file:
        json.dump(detail, file, indent=4, ensure_ascii=False)
    return True, f"Detail transaksi berhasil ditambahkan dengan ID {id_baru}."


def ubah(id_data, data):
    detail = ambil_semua()
    key = str(id_data)
    if key not in detail:
        return False, f"Detail transaksi dengan ID {id_data} tidak ditemukan."
    error = _validasi(data)
    if error:
        return False, error
    detail[key] = {"id": int(key), **data}
    with FILE_JSON.open("w", encoding="utf-8") as file:
        json.dump(detail, file, indent=4, ensure_ascii=False)
    return True, "Detail transaksi berhasil diubah."


def hapus(id_data):
    detail = ambil_semua()
    key = str(id_data)
    if key not in detail:
        return False, f"Detail transaksi dengan ID {id_data} tidak ditemukan."
    del detail[key]
    with FILE_JSON.open("w", encoding="utf-8") as file:
        json.dump(detail, file, indent=4, ensure_ascii=False)
    return True, "Detail transaksi berhasil dihapus."
