# nofian
import json
from pathlib import Path


DATA_DIR = Path(__file__).resolve().parents[2] / "data"
FILE_JSON = DATA_DIR / "user.json"


def _muat_tabel(nama_file):
    with (DATA_DIR / nama_file).open("r", encoding="utf-8") as file:
        return json.load(file)


def ambil_semua():
    with FILE_JSON.open("r", encoding="utf-8") as file:
        return json.load(file)


def cari_id(id_data):
    hasil = ambil_semua().get(str(id_data))
    if hasil is None:
        return None, f"User dengan ID {id_data} tidak ditemukan."
    return hasil, "Data ditemukan."


def cari_teks(kata):
    kata = kata.strip().lower()
    if not kata:
        return {}, "Masukkan kata pencarian."
    hasil = {
        id_data: rincian
        for id_data, rincian in ambil_semua().items()
        if kata in rincian["username"].lower() or kata in rincian["nama"].lower()
    }
    return hasil, "Data ditemukan." if hasil else "Data tidak ditemukan."


def _validasi(data, user, id_lama=None):
    for field in ("username", "password", "nama", "status"):
        data[field] = data[field].strip()
        if not data[field]:
            return f"{field.capitalize()} wajib diisi."
    try:
        data["id_role"] = int(data["id_role"])
    except (TypeError, ValueError):
        return "ID role harus berupa angka bulat."
    role = _muat_tabel("role.json")
    if str(data["id_role"]) not in role:
        return "Role tidak ditemukan."
    for id_user, rincian in user.items():
        if id_user != str(id_lama) and rincian["username"].lower() == data["username"].lower():
            return "Username sudah digunakan."
    return ""


def tambah(data):
    user = ambil_semua()
    error = _validasi(data, user)
    if error:
        return False, error
    id_baru = max((int(id_data) for id_data in user), default=0) + 1
    user[str(id_baru)] = {"id": id_baru, **data}
    with FILE_JSON.open("w", encoding="utf-8") as file:
        json.dump(user, file, indent=4, ensure_ascii=False)
    return True, f"User berhasil ditambahkan dengan ID {id_baru}."


def ubah(id_data, data):
    user = ambil_semua()
    key = str(id_data)
    if key not in user:
        return False, f"User dengan ID {id_data} tidak ditemukan."
    error = _validasi(data, user, id_lama=key)
    if error:
        return False, error
    user[key] = {"id": int(key), **data}
    with FILE_JSON.open("w", encoding="utf-8") as file:
        json.dump(user, file, indent=4, ensure_ascii=False)
    return True, "User berhasil diubah."


def hapus(id_data):
    user = ambil_semua()
    key = str(id_data)
    if key not in user:
        return False, f"User dengan ID {id_data} tidak ditemukan."
    transaksi = _muat_tabel("transaksi.json")
    if any(str(item["id_user"]) == key for item in transaksi.values()):
        return False, "User masih digunakan di transaksi."
    del user[key]
    with FILE_JSON.open("w", encoding="utf-8") as file:
        json.dump(user, file, indent=4, ensure_ascii=False)
    return True, "User berhasil dihapus."
