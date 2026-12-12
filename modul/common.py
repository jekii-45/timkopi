import json
from pathlib import Path


DATA_DIR = Path(__file__).resolve().parents[1] / "data"

SCHEMAS = {
    "kategori_produk": {
        "nama": "Kategori Produk",
        "fields": [
            ("nama_kategori", "Nama kategori", "text"),
            ("deskripsi", "Deskripsi", "text"),
            ("status", "Status", "text"),
        ],
        "unique": ("nama_kategori",),
        "references": {},
        "children": {"produk": "id_kategori"},
    },
    "produk": {
        "nama": "Produk",
        "fields": [
            ("id_kategori", "ID kategori", "int"),
            ("nama_produk", "Nama produk", "text"),
            ("ukuran", "Ukuran", "text"),
            ("harga", "Harga", "int"),
            ("status", "Status", "text"),
        ],
        "unique": (),
        "references": {"id_kategori": "kategori_produk"},
        "children": {"transaksi_detail": "id_produk"},
    },
    "role": {
        "nama": "Role",
        "fields": [("nama_role", "Nama role", "text")],
        "unique": ("nama_role",),
        "references": {},
        "children": {"user": "id_role"},
    },
    "user": {
        "nama": "User",
        "fields": [
            ("id_role", "ID role", "int"),
            ("username", "Username", "text"),
            ("password", "Password", "text"),
            ("nama", "Nama", "text"),
            ("status", "Status", "text"),
        ],
        "unique": ("username",),
        "references": {"id_role": "role"},
        "children": {"transaksi": "id_user"},
    },
    "tipe_pesanan": {
        "nama": "Tipe Pesanan",
        "fields": [("nama_tipe_pesanan", "Nama tipe pesanan", "text")],
        "unique": ("nama_tipe_pesanan",),
        "references": {},
        "children": {"transaksi": "id_tipe_pesanan"},
    },
    "metode_pembayaran": {
        "nama": "Metode Pembayaran",
        "fields": [("nama_metode", "Nama metode", "text")],
        "unique": ("nama_metode",),
        "references": {},
        "children": {"transaksi": "id_metode_pembayaran"},
    },
    "transaksi": {
        "nama": "Transaksi",
        "fields": [
            ("no_transaksi", "Nomor transaksi", "text"),
            ("tanggal", "Tanggal", "text"),
            ("waktu", "Waktu", "text"),
            ("id_user", "ID user", "int"),
            ("id_tipe_pesanan", "ID tipe pesanan", "int"),
            ("total_bayar", "Total bayar", "int"),
            ("id_metode_pembayaran", "ID metode pembayaran", "int"),
            ("uang_diterima", "Uang diterima", "int"),
            ("kembali", "Kembali", "int"),
        ],
        "unique": ("no_transaksi",),
        "references": {
            "id_user": "user",
            "id_tipe_pesanan": "tipe_pesanan",
            "id_metode_pembayaran": "metode_pembayaran",
        },
        "children": {"transaksi_detail": "id_transaksi"},
    },
    "transaksi_detail": {
        "nama": "Transaksi Detail",
        "fields": [
            ("id_transaksi", "ID transaksi", "int"),
            ("id_produk", "ID produk", "int"),
            ("harga_satuan", "Harga satuan", "int"),
            ("qty", "Qty", "int"),
            ("sub_total", "Subtotal", "int"),
        ],
        "unique": (),
        "references": {
            "id_transaksi": "transaksi",
            "id_produk": "produk",
        },
        "children": {},
    },
}


def _path(entity):
    return DATA_DIR / f"{entity}.json"


def ambil_semua(entity):
    with _path(entity).open("r", encoding="utf-8") as file:
        records = json.load(file)
    if not isinstance(records, dict):
        raise ValueError(f"Format data {_path(entity).name} harus berupa objek JSON.")
    return records


def _simpan(entity, records):
    with _path(entity).open("w", encoding="utf-8") as file:
        json.dump(records, file, indent=4, ensure_ascii=False)
        file.write("\n")


def _validasi(entity, record, ignored_id=None):
    schema = SCHEMAS[entity]
    fields = {field for field, _, _ in schema["fields"]}
    if set(record) != fields:
        return "Kolom data tidak sesuai dengan struktur tabel."

    for field, label, kind in schema["fields"]:
        value = record[field]
        if kind == "text":
            if not isinstance(value, str) or not value.strip():
                return f"{label} wajib berupa teks dan tidak boleh kosong."
            record[field] = value.strip()
        elif not isinstance(value, int) or isinstance(value, bool) or value < 0:
            return f"{label} harus berupa angka bulat tidak negatif."

        reference = schema["references"].get(field)
        if reference and str(value) not in ambil_semua(reference):
            return f"{label} dengan ID {value} tidak ditemukan."

    for field in schema["unique"]:
        value = str(record[field]).casefold()
        for record_id, existing in ambil_semua(entity).items():
            if record_id != str(ignored_id) and str(existing[field]).casefold() == value:
                return f"{schema['nama']} dengan {field} tersebut sudah ada."
    return ""


def cari_id(entity, record_id):
    record = ambil_semua(entity).get(str(record_id))
    if record is None:
        return None, f"{SCHEMAS[entity]['nama']} dengan ID {record_id} tidak ditemukan."
    return record, "Data ditemukan."


def tambah(entity, record):
    records = ambil_semua(entity)
    record = dict(record)
    error = _validasi(entity, record)
    if error:
        return False, error
    new_id = str(max((int(key) for key in records), default=0) + 1)
    records[new_id] = {"id": int(new_id), **record}
    _simpan(entity, records)
    return True, f"{SCHEMAS[entity]['nama']} berhasil ditambahkan dengan ID {new_id}."


def ubah(entity, record_id, record):
    records = ambil_semua(entity)
    key = str(record_id)
    if key not in records:
        return False, f"{SCHEMAS[entity]['nama']} dengan ID {record_id} tidak ditemukan."
    record = dict(record)
    error = _validasi(entity, record, ignored_id=record_id)
    if error:
        return False, error
    records[key] = {"id": int(key), **record}
    _simpan(entity, records)
    return True, f"{SCHEMAS[entity]['nama']} ID {key} berhasil diubah."


def hapus(entity, record_id):
    records = ambil_semua(entity)
    key = str(record_id)
    if key not in records:
        return False, f"{SCHEMAS[entity]['nama']} dengan ID {record_id} tidak ditemukan."
    for child, field in SCHEMAS[entity]["children"].items():
        if any(str(row.get(field)) == key for row in ambil_semua(child).values()):
            return False, f"Data tidak dapat dihapus karena masih digunakan oleh {SCHEMAS[child]['nama']}."
    del records[key]
    _simpan(entity, records)
    return True, f"{SCHEMAS[entity]['nama']} ID {key} berhasil dihapus."


def cari_teks(entity, query):
    query = query.strip().casefold()
    if not query:
        return {}, "Kata pencarian tidak boleh kosong."
    found = {
        record_id: record
        for record_id, record in ambil_semua(entity).items()
        if any(query in str(value).casefold() for value in record.values())
    }
    return found, "Data ditemukan." if found else "Data tidak ditemukan."


def _tampilkan_daftar(entity, records):
    schema = SCHEMAS[entity]
    print(f"\nDAFTAR {schema['nama'].upper()}:")
    if not records:
        print("Data masih kosong.")
        return
    labels = {field: label for field, label, _ in schema["fields"]}
    for record_id, record in records.items():
        print(f"\nID: {record_id}")
        for field, value in record.items():
            if field == "password":
                value = "********"
            print(f"- {labels.get(field, field)}: {value}")


def _input_id(prompt):
    while True:
        try:
            return int(input(prompt))
        except ValueError:
            print("ID harus berupa angka bulat.")


def _ambil_record(entity, existing=None):
    record = {}
    for field, label, kind in SCHEMAS[entity]["fields"]:
        old_value = existing.get(field) if existing else None
        if old_value is None:
            prompt = f"{label}: "
        else:
            prompt = f"{label} [{old_value}] (kosong untuk tetap): "
        value = input(prompt).strip()
        if not value and old_value is not None:
            value = old_value
        elif not value:
            print(f"{label} wajib diisi.")
            return None

        if kind == "int":
            try:
                value = int(value)
            except (TypeError, ValueError):
                print(f"{label} harus berupa angka bulat.")
                return None
        record[field] = value
    return record


def tampilkan_menu(core):
    entity = core.ENTITAS
    name = SCHEMAS[entity]["nama"]
    while True:
        print(f"\n=== KELOLA {name.upper()} ===")
        print("1. Tampilkan semua")
        print("2. Cari berdasarkan ID")
        print("3. Cari berdasarkan kata")
        print("4. Tambah")
        print("5. Ubah")
        print("6. Hapus")
        print("0. Kembali")
        choice = input("Pilih menu (0-6): ").strip()

        if choice == "1":
            _tampilkan_daftar(entity, core.ambil_semua())
        elif choice == "2":
            record_id = _input_id("Masukkan ID: ")
            record, message = core.cari_id(record_id)
            print(message)
            if record is not None:
                _tampilkan_daftar(entity, {str(record_id): record})
        elif choice == "3":
            records, message = core.cari_teks(input("Kata yang dicari: "))
            print(message)
            if records:
                _tampilkan_daftar(entity, records)
        elif choice == "4":
            record = _ambil_record(entity)
            if record is not None:
                _, message = core.tambah(record)
                print(message)
        elif choice == "5":
            record_id = _input_id("ID yang diubah: ")
            existing, message = core.cari_id(record_id)
            if existing is None:
                print(message)
                continue
            record = _ambil_record(entity, existing)
            if record is not None:
                _, message = core.ubah(record_id, record)
                print(message)
        elif choice == "6":
            record_id = _input_id("ID yang dihapus: ")
            _, message = core.hapus(record_id)
            print(message)
        elif choice == "0":
            return
        else:
            print("Pilihan tidak valid.")
