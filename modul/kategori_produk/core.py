# jaki
import json
from pathlib import Path


DATA_DIR = Path(__file__).resolve().parents[2] / "data"
FILE_JSON = DATA_DIR / "kategori_produk.json"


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
        return None, f"Kategori dengan ID {id_data} tidak ditemukan."
    return hasil, "Data ditemukan."


def cari_teks(kata):
    kata = kata.strip().lower()
    if not kata:
        return {}, "Masukkan kata pencarian."
    hasil = {
        id_data: rincian
        for id_data, rincian in ambil_semua().items()
        if kata in rincian["nama_kategori"].lower()
    }
    return hasil, "Data ditemukan." if hasil else "Data tidak ditemukan."


def tambah(data):
    data["nama_kategori"] = data["nama_kategori"].strip()
    data["deskripsi"] = data["deskripsi"].strip()
    data["status"] = data["status"].strip()
    if not all(data.values()):
        return False, "Semua data kategori harus diisi."

    kategori = ambil_semua()
    for rincian in kategori.values():
        if rincian["nama_kategori"].lower() == data["nama_kategori"].lower():
            return False, "Nama kategori sudah digunakan."

    id_baru = max((int(id_data) for id_data in kategori), default=0) + 1
    kategori[str(id_baru)] = {"id": id_baru, **data}
    with FILE_JSON.open("w", encoding="utf-8") as file:
        json.dump(kategori, file, indent=4, ensure_ascii=False)
    return True, f"Kategori berhasil ditambahkan dengan ID {id_baru}."


def ubah(id_data, data):
    kategori = ambil_semua()
    key = str(id_data)
    if key not in kategori:
        return False, f"Kategori dengan ID {id_data} tidak ditemukan."
    data["nama_kategori"] = data["nama_kategori"].strip()
    data["deskripsi"] = data["deskripsi"].strip()
    data["status"] = data["status"].strip()
    if not all(data.values()):
        return False, "Semua data kategori harus diisi."
    for id_lain, rincian in kategori.items():
        if id_lain != key and rincian["nama_kategori"].lower() == data["nama_kategori"].lower():
            return False, "Nama kategori sudah digunakan."

    kategori[key] = {"id": int(key), **data}
    with FILE_JSON.open("w", encoding="utf-8") as file:
        json.dump(kategori, file, indent=4, ensure_ascii=False)
    return True, "Kategori berhasil diubah."


def hapus(id_data):
    kategori = ambil_semua()
    key = str(id_data)
    if key not in kategori:
        return False, f"Kategori dengan ID {id_data} tidak ditemukan."
    produk = _muat_tabel("produk.json")
    if any(str(item["id_kategori"]) == key for item in produk.values()):
        return False, "Kategori masih digunakan oleh produk."

    del kategori[key]
    with FILE_JSON.open("w", encoding="utf-8") as file:
        json.dump(kategori, file, indent=4, ensure_ascii=False)
    return True, "Kategori berhasil dihapus."
