# nofian
from modul.transaksi_detail import core


FIELDS = [
    ("id_transaksi", "ID transaksi", "int"),
    ("id_produk", "ID produk", "int"),
    ("harga_satuan", "Harga satuan", "int"),
    ("qty", "Qty", "int"),
    ("sub_total", "Subtotal", "int"),
]


def _tampilkan_daftar(data):
    print("\nDAFTAR DETAIL TRANSAKSI:")
    if not data:
        print("Data detail transaksi masih kosong.")
        return
    for id_data, rincian in data.items():
        print(
            f"ID: {id_data} | Transaksi: {rincian['id_transaksi']} | "
            f"Produk: {rincian['id_produk']} | Qty: {rincian['qty']} | "
            f"Subtotal: Rp{rincian['sub_total']}"
        )


def _ambil_id(pesan):
    while True:
        try:
            return int(input(pesan))
        except ValueError:
            print("ID harus berupa angka.")


def _ambil_data(existing=None):
    data = {}
    for field, label, _ in FIELDS:
        old_value = existing.get(field) if existing else None
        prompt = f"{label} [{old_value}]: " if old_value is not None else f"{label}: "
        value = input(prompt).strip()
        if not value and old_value is not None:
            value = old_value
        try:
            data[field] = int(value)
        except ValueError:
            print(f"{label} harus berupa angka.")
            return None
    return data


def tampilkan_menu():
    while True:
        print("\n=== KELOLA DETAIL TRANSAKSI ===")
        print("1. Tampilkan semua")
        print("2. Cari berdasarkan ID")
        print("3. Cari berdasarkan kata")
        print("4. Tambah")
        print("5. Ubah")
        print("6. Hapus")
        print("0. Kembali")
        pilihan = input("Pilih menu (0-6): ").strip()
        if pilihan == "1":
            _tampilkan_daftar(core.ambil_semua())
        elif pilihan == "2":
            hasil, pesan = core.cari_id(_ambil_id("Masukkan ID: "))
            print(pesan)
            if hasil:
                _tampilkan_daftar({str(hasil["id"]): hasil})
        elif pilihan == "3":
            hasil, pesan = core.cari_teks(input("Kata yang dicari: "))
            print(pesan)
            _tampilkan_daftar(hasil)
        elif pilihan == "4":
            data = _ambil_data()
            if data is not None:
                _, pesan = core.tambah(data)
                print(pesan)
        elif pilihan == "5":
            id_data = _ambil_id("ID yang diubah: ")
            existing, pesan = core.cari_id(id_data)
            if existing is None:
                print(pesan)
                continue
            data = _ambil_data(existing)
            if data is not None:
                _, pesan = core.ubah(id_data, data)
                print(pesan)
        elif pilihan == "6":
            _, pesan = core.hapus(_ambil_id("ID yang dihapus: "))
            print(pesan)
        elif pilihan == "0":
            return
        else:
            print("Pilihan tidak valid.")
