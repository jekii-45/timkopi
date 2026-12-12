from modul import (
    kategori_produk,
    metode_pembayaran,
    produk,
    role,
    tipe_pesanan,
    transaksi,
    transaksi_detail,
    user,
)


MODUL = {
    "1": ("Kategori Produk", kategori_produk.view),
    "2": ("Produk", produk.view),
    "3": ("Role", role.view),
    "4": ("User", user.view),
    "5": ("Tipe Pesanan", tipe_pesanan.view),
    "6": ("Metode Pembayaran", metode_pembayaran.view),
    "7": ("Transaksi", transaksi.view),
    "8": ("Transaksi Detail", transaksi_detail.view),
}


def jalankan_program():
    while True:
        print("\n===================================")
        print("       PROGRAM KASIR TIM KOPI")
        print("===================================")
        for pilihan, (nama, _) in MODUL.items():
            print(f"{pilihan}. Kelola {nama}")
        print("0. Keluar")

        pilihan = input("Masukkan pilihan Anda: ").strip()
        if pilihan == "0":
            print("Program selesai.")
            return
        if pilihan not in MODUL:
            print("Pilihan tidak valid.")
            continue
        MODUL[pilihan][1].tampilkan_menu()


if __name__ == "__main__":
    try:
        jalankan_program()
    except (EOFError, KeyboardInterrupt):
        print("\nProgram dihentikan.")
