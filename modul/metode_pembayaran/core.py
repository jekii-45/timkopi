from modul import common


ENTITAS = "metode_pembayaran"


def ambil_semua():
    return common.ambil_semua(ENTITAS)


def cari_id(record_id):
    return common.cari_id(ENTITAS, record_id)


def cari_teks(query):
    return common.cari_teks(ENTITAS, query)


def tambah(record):
    return common.tambah(ENTITAS, record)


def ubah(record_id, record):
    return common.ubah(ENTITAS, record_id, record)


def hapus(record_id):
    return common.hapus(ENTITAS, record_id)
