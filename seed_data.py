"""Jalankan sekali untuk mengisi data awal: python seed_data.py"""
from app import app
from database import db
from models import Wilayah

DATA = [
    ("Kab. Cilacap",     10.90, 651135.71, 15.9, 53.00),
    ("Kab. Banyumas",     7.98, 238181.19, 19.6, 48.00),
    ("Kab. Purbalingga",  8.63, 138435.98, 22.3, 53.00),
    ("Kab. Banjarnegara",11.79, 103082.48, 20.6, 54.00),
    ("Kab. Kebumen",      9.20, 374547.12, 18.0, 50.00),
    ("Kab. Purworejo",   11.51, 279478.00, 14.9, 45.00),
    ("Kab. Wonosobo",    13.39,  59488.44, 23.9, 54.00),
    ("Kab. Magelang",    11.24, 151779.30, 19.3, 49.00),
    ("Kab. Boyolali",     9.10, 279953.51, 24.5, 46.00),
    ("Kab. Klaten",      10.11, 304870.91, 20.8, 40.00),
    ("Kab. Sukoharjo",    8.05, 319661.43, 16.8, 45.00),
    ("Kab. Wonogiri",    10.25, 289707.98, 15.1, 42.00),
    ("Kab. Karanganyar",  7.09, 259568.75, 17.4, 49.00),
    ("Kab. Sragen",       8.12, 732281.33, 15.8, 51.00),
    ("Kab. Grobogan",     9.91, 735187.08, 25.6, 56.00),
    ("Kab. Blora",       11.19, 424410.81, 21.7, 50.00),
    ("Kab. Rembang",      9.17, 137256.42, 15.8, 55.00),
    ("Kab. Pati",         8.40, 527355.20, 16.5, 51.00),
    ("Kab. Kudus",        5.41, 177192.04, 13.2, 52.00),
    ("Kab. Jepara",       7.86, 202255.93, 15.6, 54.00),
    ("Kab. Demak",        7.59, 595405.86, 10.0, 50.00),
    ("Kab. Semarang",     7.71, 154736.31, 14.5, 46.00),
    ("Kab. Temanggung",  11.72,  50813.53, 27.3, 51.00),
    ("Kab. Kendal",      10.03, 175081.41, 19.2, 51.00),
    ("Kab. Batang",       6.53, 139924.97, 20.7, 54.00),
    ("Kab. Pekalongan",   5.54, 205076.95, 19.5, 56.00),
    ("Kab. Pemalang",     6.31, 421329.41, 19.1, 57.00),
    ("Kab. Tegal",        9.39, 312720.22, 15.9, 51.00),
    ("Kab. Brebes",       7.90, 419117.47, 23.1, 53.00),
    ("Kota Magelang",     8.68,    528.77, 15.3, 41.00),
    ("Kota Surakarta",    6.22,    163.78, 16.2, 45.00),
    ("Kota Salatiga",     4.04,   4012.62, 14.0, 38.00),
    ("Kota Semarang",     4.15,  14209.65, 11.2, 41.00),
    ("Kota Pekalongan",   5.05,   8803.80, 19.3, 50.00),
    ("Kota Tegal",        5.02,   3542.69, 18.0, 50.31),
]

with app.app_context():
    if Wilayah.query.count() == 0:
        for row in DATA:
            w = Wilayah(
                nama_kabupaten=row[0],
                pou=row[1],
                produksi_padi=row[2],
                stunting=row[3],
                pengeluaran_makanan=row[4]
            )
            db.session.add(w)
        db.session.commit()
        print(f"✅ {len(DATA)} wilayah berhasil diinsert.")
    else:
        print("⚠️  Data sudah ada, seed dilewati.")
