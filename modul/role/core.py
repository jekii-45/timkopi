# nofian
import json
from pathlib import Path


DATA_DIR = Path(__file__).resolve().parents[2] / "data"
FILE_JSON = DATA_DIR / "role.json"


def _muat_tabel(nama_file):
    with (DATA_DIR / nama_file).open("r", encoding="utf-8") as file:
        return json.load(file)


def ambil_semua():
    with FILE_JSON.open("r", encoding="utf-8") as file:
        return json.load(file)


def cari_id(id_data):
    hasil = ambil_semua().get(str(id_data))
    if hasil is None:
        return None, f"Role dengan ID {id_data} tidak ditemukan."
    return hasil, "Data ditemukan."


def cari_teks(kata):
    kata = kata.strip().lower()
    if not kata:
        return {}, "Masukkan kata pencarian."
    hasil = {
        id_data: rincian
        for id_data, rincian in ambil_semua().items()
        if kata in rincian["nama_role"].lower()
    }
    return hasil, "Data ditemukan." if hasil else "Data tidak ditemukan."


def _validasi(data, role, id_lama=None):
    data["nama_role"] = data["nama_role"].strip()
    if not data["nama_role"]:
        return "Nama role wajib diisi."
    for id_role, rincian in role.items():
        if id_role != str(id_lama) and rincian["nama_role"].lower() == data["nama_role"].lower():
            return "Nama role sudah digunakan."
    return ""


def tambah(data):
    role = ambil_semua()
    error = _validasi(data, role)
    if error:
        return False, error
    id_baru = max((int(id_data) for id_data in role), default=0) + 1
    role[str(id_baru)] = {"id": id_baru, **data}
    with FILE_JSON.open("w", encoding="utf-8") as file:
        json.dump(role, file, indent=4, ensure_ascii=False)
    return True, f"Role berhasil ditambahkan dengan ID {id_baru}."


def ubah(id_data, data):
    role = ambil_semua()
    key = str(id_data)
    if key not in role:
        return False, f"Role dengan ID {id_data} tidak ditemukan."
    error = _validasi(data, role, id_lama=key)
    if error:
        return False, error
    role[key] = {"id": int(key), **data}
    with FILE_JSON.open("w", encoding="utf-8") as file:
        json.dump(role, file, indent=4, ensure_ascii=False)
    return True, "Role berhasil diubah."


def hapus(id_data):
    role = ambil_semua()
    key = str(id_data)
    if key not in role:
        return False, f"Role dengan ID {id_data} tidak ditemukan."
    user = _muat_tabel("user.json")
    if any(str(item["id_role"]) == key for item in user.values()):
        return False, "Role masih digunakan oleh user."
    del role[key]
    with FILE_JSON.open("w", encoding="utf-8") as file:
        json.dump(role, file, indent=4, ensure_ascii=False)
    return True, "Role berhasil dihapus."
