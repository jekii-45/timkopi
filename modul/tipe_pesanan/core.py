# jaki
import json
from pathlib import Path


DATA_DIR = Path(__file__).resolve().parents[2] / "data"
FILE_JSON = DATA_DIR / "tipe_pesanan.json"


def _muat_tabel(nama_file):
    with (DATA_DIR / nama_file).open("r", encoding="utf-8") as file:
        return json.load(file)


def ambil_semua():
    with FILE_JSON.open("r", encoding="utf-8") as file:
        return json.load(file)


def cari_id(id_data):
    hasil = ambil_semua().get(str(id_data))
    if hasil is None:
        return None, f"Tipe pesanan dengan ID {id_data} tidak ditemukan."
    return hasil, "Data ditemukan."


def cari_teks(kata):
    kata = kata.strip().lower()
    if not kata:
        return {}, "Masukkan kata pencarian."
    hasil = {
        id_data: rincian
        for id_data, rincian in ambil_semua().items()
        if kata in rincian["nama_tipe_pesanan"].lower()
    }
    return hasil, "Data ditemukan." if hasil else "Data tidak ditemukan."


def _validasi(data, tipe_pesanan, id_lama=None):
    data["nama_tipe_pesanan"] = data["nama_tipe_pesanan"].strip()
    if not data["nama_tipe_pesanan"]:
        return "Nama tipe pesanan wajib diisi."
    for id_tipe, rincian in tipe_pesanan.items():
        if id_tipe != str(id_lama) and rincian["nama_tipe_pesanan"].lower() == data["nama_tipe_pesanan"].lower():
            return "Nama tipe pesanan sudah digunakan."
    return ""


def tambah(data):
    tipe_pesanan = ambil_semua()
    error = _validasi(data, tipe_pesanan)
    if error:
        return False, error
    id_baru = max((int(id_data) for id_data in tipe_pesanan), default=0) + 1
    tipe_pesanan[str(id_baru)] = {"id": id_baru, **data}
    with FILE_JSON.open("w", encoding="utf-8") as file:
        json.dump(tipe_pesanan, file, indent=4, ensure_ascii=False)
    return True, f"Tipe pesanan berhasil ditambahkan dengan ID {id_baru}."


def ubah(id_data, data):
    tipe_pesanan = ambil_semua()
    key = str(id_data)
    if key not in tipe_pesanan:
        return False, f"Tipe pesanan dengan ID {id_data} tidak ditemukan."
    error = _validasi(data, tipe_pesanan, id_lama=key)
    if error:
        return False, error
    tipe_pesanan[key] = {"id": int(key), **data}
    with FILE_JSON.open("w", encoding="utf-8") as file:
        json.dump(tipe_pesanan, file, indent=4, ensure_ascii=False)
    return True, "Tipe pesanan berhasil diubah."


def hapus(id_data):
    tipe_pesanan = ambil_semua()
    key = str(id_data)
    if key not in tipe_pesanan:
        return False, f"Tipe pesanan dengan ID {id_data} tidak ditemukan."
    transaksi = _muat_tabel("transaksi.json")
    if any(str(item["id_tipe_pesanan"]) == key for item in transaksi.values()):
        return False, "Tipe pesanan masih digunakan di transaksi."
    del tipe_pesanan[key]
    with FILE_JSON.open("w", encoding="utf-8") as file:
        json.dump(tipe_pesanan, file, indent=4, ensure_ascii=False)
    return True, "Tipe pesanan berhasil dihapus."
