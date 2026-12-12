# Aplikasi Kasir TimKopi

Proyek CLI dengan struktur data dan modul sesuai rancangan laporan Tugas Besar.
Folder `data` berisi delapan tabel yang diambil dari workbook `Studi Kasus - Timkopi.xlsx`.

## Menjalankan

```powershell
python main.py
```

Jalankan perintah dari folder `timkopi`.

## Struktur

```text
timkopi/
├── main.py
├── seed_timkopi.py
├── data/
│   ├── kategori_produk.json
│   ├── produk.json
│   ├── role.json
│   ├── user.json
│   ├── tipe_pesanan.json
│   ├── metode_pembayaran.json
│   ├── transaksi.json
│   └── transaksi_detail.json
└── modul/
    ├── kategori_produk/
    ├── produk/
    ├── role/
    ├── user/
    ├── tipe_pesanan/
    ├── metode_pembayaran/
    ├── transaksi/
    └── transaksi_detail/
```

Setiap folder modul berisi `core.py` untuk akses data dan `view.py` untuk menu CLI.
Setiap `core.py` menangani operasi data untuk tabelnya sendiri, sedangkan `view.py`
menyediakan menu CLI modul tersebut. Tidak ada helper CRUD atau tampilan bersama.

## Data awal

JSON awal menyimpan nilai kolom dan ID sebagaimana workbook. Nilai tanggal dan
waktu disimpan sebagai teks ISO. Harga menu pada workbook sudah termasuk pajak;
data transaksi tidak menambahkan pajak atau biaya lain.

Untuk membuat ulang JSON dari workbook, pasang dependensi lalu jalankan:

```powershell
python -m pip install -r requirements.txt
python seed_timkopi.py
```

Seeder tidak menimpa file JSON yang sudah ada. Gunakan `python seed_timkopi.py --force`
hanya jika ingin mengganti semua data JSON dengan isi workbook awal.

## Pengujian

```powershell
python -m unittest discover -s tests -v
```
