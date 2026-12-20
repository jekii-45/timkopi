# nofiann
import json
from pathlib import Path


DATA_DIR = Path(__file__).resolve().parents[2] / "data"
FILE_JSON = DATA_DIR / "metode_pembayaran.json"


def _muat_tabel(nama_file):
    with (DATA_DIR / nama_file).open("r", encoding="utf-8") as file:
        return json.load(file)


def ambil_semua():
    with FILE_JSON.open("r", encoding="utf-8") as file:
        return json.load(file)


def cari_id(id_data):
    hasil = ambil_semua().get(str(id_data))
    if hasil is None:
        return None, f"Metode pembayaran dengan ID {id_data} tidak ditemukan."
    return hasil, "Data ditemukan."


def cari_teks(kata):
    kata = kata.strip().lower()
    if not kata:
        return {}, "Masukkan kata pencarian."
    hasil = {
        id_data: rincian
        for id_data, rincian in ambil_semua().items()
        if kata in rincian["nama_metode"].lower()
    }
    return hasil, "Data ditemukan." if hasil else "Data tidak ditemukan."


def _validasi(data, metode, id_lama=None):
    data["nama_metode"] = data["nama_metode"].strip()
    if not data["nama_metode"]:
        return "Nama metode pembayaran wajib diisi."
    for id_metode, rincian in metode.items():
        if id_metode != str(id_lama) and rincian["nama_metode"].lower() == data["nama_metode"].lower():
            return "Nama metode pembayaran sudah digunakan."
    return ""


def tambah(data):
    metode = ambil_semua()
    error = _validasi(data, metode)
    if error:
        return False, error
    id_baru = max((int(id_data) for id_data in metode), default=0) + 1
    metode[str(id_baru)] = {"id": id_baru, **data}
    with FILE_JSON.open("w", encoding="utf-8") as file:
        json.dump(metode, file, indent=4, ensure_ascii=False)
    return True, f"Metode pembayaran berhasil ditambahkan dengan ID {id_baru}."


def ubah(id_data, data):
    metode = ambil_semua()
    key = str(id_data)
    if key not in metode:
        return False, f"Metode pembayaran dengan ID {id_data} tidak ditemukan."
    error = _validasi(data, metode, id_lama=key)
    if error:
        return False, error
    metode[key] = {"id": int(key), **data}
    with FILE_JSON.open("w", encoding="utf-8") as file:
        json.dump(metode, file, indent=4, ensure_ascii=False)
    return True, "Metode pembayaran berhasil diubah."


def hapus(id_data):
    metode = ambil_semua()
    key = str(id_data)
    if key not in metode:
        return False, f"Metode pembayaran dengan ID {id_data} tidak ditemukan."
    transaksi = _muat_tabel("transaksi.json")
    if any(str(item["id_metode_pembayaran"]) == key for item in transaksi.values()):
        return False, "Metode pembayaran masih digunakan di transaksi."
    del metode[key]
    with FILE_JSON.open("w", encoding="utf-8") as file:
        json.dump(metode, file, indent=4, ensure_ascii=False)
    return True, "Metode pembayaran berhasil dihapus."
