# jaki
import json
from pathlib import Path


DATA_DIR = Path(__file__).resolve().parents[2] / "data"
FILE_JSON = DATA_DIR / "produk.json"


def _muat_tabel(nama_file):
    with (DATA_DIR / nama_file).open("r", encoding="utf-8") as file:
        return json.load(file)


def ambil_semua():
    with FILE_JSON.open("r", encoding="utf-8") as file:
        return json.load(file)


def cari_id(id_data):
    data = ambil_semua()
    hasil = data.get(str(id_data))
    if hasil is None:
        return None, f"Produk dengan ID {id_data} tidak ditemukan."
    return hasil, "Data ditemukan."


def cari_teks(kata):
    kata = kata.strip().lower()
    if not kata:
        return {}, "Masukkan kata pencarian."
    hasil = {
        id_data: rincian
        for id_data, rincian in ambil_semua().items()
        if kata in rincian["nama_produk"].lower()
    }
    return hasil, "Data ditemukan." if hasil else "Data tidak ditemukan."


def _validasi(data):
    if not data["nama_produk"].strip() or not data["ukuran"].strip() or not data["status"].strip():
        return "Nama produk, ukuran, dan status wajib diisi."
    try:
        data["id_kategori"] = int(data["id_kategori"])
        data["harga"] = int(data["harga"])
    except (TypeError, ValueError):
        return "ID kategori dan harga harus berupa angka bulat."
    if data["harga"] < 0:
        return "Harga tidak boleh negatif."
    kategori = _muat_tabel("kategori_produk.json")
    if str(data["id_kategori"]) not in kategori:
        return "Kategori produk tidak ditemukan."
    return ""


def tambah(data):
    error = _validasi(data)
    if error:
        return False, error
    produk = ambil_semua()
    id_baru = max((int(id_data) for id_data in produk), default=0) + 1
    produk[str(id_baru)] = {"id": id_baru, **data}
    with FILE_JSON.open("w", encoding="utf-8") as file:
        json.dump(produk, file, indent=4, ensure_ascii=False)
    return True, f"Produk berhasil ditambahkan dengan ID {id_baru}."


def ubah(id_data, data):
    produk = ambil_semua()
    key = str(id_data)
    if key not in produk:
        return False, f"Produk dengan ID {id_data} tidak ditemukan."
    error = _validasi(data)
    if error:
        return False, error
    produk[key] = {"id": int(key), **data}
    with FILE_JSON.open("w", encoding="utf-8") as file:
        json.dump(produk, file, indent=4, ensure_ascii=False)
    return True, "Produk berhasil diubah."


def hapus(id_data):
    produk = ambil_semua()
    key = str(id_data)
    if key not in produk:
        return False, f"Produk dengan ID {id_data} tidak ditemukan."
    detail = _muat_tabel("transaksi_detail.json")
    if any(str(item["id_produk"]) == key for item in detail.values()):
        return False, "Produk masih digunakan di detail transaksi."
    del produk[key]
    with FILE_JSON.open("w", encoding="utf-8") as file:
        json.dump(produk, file, indent=4, ensure_ascii=False)
    return True, "Produk berhasil dihapus."
