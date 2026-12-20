# jaki
import json
from pathlib import Path


DATA_DIR = Path(__file__).resolve().parents[2] / "data"
FILE_JSON = DATA_DIR / "transaksi.json"


def _muat_tabel(nama_file):
    with (DATA_DIR / nama_file).open("r", encoding="utf-8") as file:
        return json.load(file)


def ambil_semua():
    with FILE_JSON.open("r", encoding="utf-8") as file:
        return json.load(file)


def cari_id(id_data):
    hasil = ambil_semua().get(str(id_data))
    if hasil is None:
        return None, f"Transaksi dengan ID {id_data} tidak ditemukan."
    return hasil, "Data ditemukan."


def cari_teks(kata):
    kata = kata.strip().lower()
    if not kata:
        return {}, "Masukkan kata pencarian."
    hasil = {
        id_data: rincian
        for id_data, rincian in ambil_semua().items()
        if kata in rincian["no_transaksi"].lower()
    }
    return hasil, "Data ditemukan." if hasil else "Data tidak ditemukan."


def _validasi(data, transaksi, id_lama=None):
    for field in ("no_transaksi", "tanggal", "waktu"):
        data[field] = data[field].strip()
        if not data[field]:
            return f"{field.replace('_', ' ').capitalize()} wajib diisi."

    for field in (
        "id_user",
        "id_tipe_pesanan",
        "id_metode_pembayaran",
        "total_bayar",
        "uang_diterima",
        "kembali",
    ):
        try:
            data[field] = int(data[field])
        except (TypeError, ValueError):
            return f"{field.replace('_', ' ').capitalize()} harus berupa angka bulat."
        if data[field] < 0:
            return f"{field.replace('_', ' ').capitalize()} tidak boleh negatif."

    for field, nama_file in (
        ("id_user", "user.json"),
        ("id_tipe_pesanan", "tipe_pesanan.json"),
        ("id_metode_pembayaran", "metode_pembayaran.json"),
    ):
        if str(data[field]) not in _muat_tabel(nama_file):
            return f"{field.replace('_', ' ').capitalize()} tidak ditemukan."

    for id_transaksi, rincian in transaksi.items():
        if (
            id_transaksi != str(id_lama)
            and rincian["no_transaksi"].lower() == data["no_transaksi"].lower()
        ):
            return "Nomor transaksi sudah digunakan."
    return ""


def tambah(data):
    transaksi = ambil_semua()
    error = _validasi(data, transaksi)
    if error:
        return False, error
    id_baru = max((int(id_data) for id_data in transaksi), default=0) + 1
    transaksi[str(id_baru)] = {"id": id_baru, **data}
    with FILE_JSON.open("w", encoding="utf-8") as file:
        json.dump(transaksi, file, indent=4, ensure_ascii=False)
    return True, f"Transaksi berhasil ditambahkan dengan ID {id_baru}."


def ubah(id_data, data):
    transaksi = ambil_semua()
    key = str(id_data)
    if key not in transaksi:
        return False, f"Transaksi dengan ID {id_data} tidak ditemukan."
    error = _validasi(data, transaksi, id_lama=key)
    if error:
        return False, error
    transaksi[key] = {"id": int(key), **data}
    with FILE_JSON.open("w", encoding="utf-8") as file:
        json.dump(transaksi, file, indent=4, ensure_ascii=False)
    return True, "Transaksi berhasil diubah."


def hapus(id_data):
    transaksi = ambil_semua()
    key = str(id_data)
    if key not in transaksi:
        return False, f"Transaksi dengan ID {id_data} tidak ditemukan."
    detail = _muat_tabel("transaksi_detail.json")
    if any(str(item["id_transaksi"]) == key for item in detail.values()):
        return False, "Transaksi masih memiliki detail."
    del transaksi[key]
    with FILE_JSON.open("w", encoding="utf-8") as file:
        json.dump(transaksi, file, indent=4, ensure_ascii=False)
    return True, "Transaksi berhasil dihapus."
