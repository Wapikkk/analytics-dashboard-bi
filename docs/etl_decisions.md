# Keputusan ETL (untuk Bab 3)

Implementasi: `src/olist_bi/etl/transform.py`.

1. Kode pos dikembalikan ke 5 digit teks (`zfill(5)`). Di data mentah nol di depan hilang (±24% baris).
2. Geolocation: 1.000.163 baris diringkas menjadi 1 titik median per kode pos (19.010 kode pos). 42 titik di luar Brasil dibuang.
3. Ulasan: 551 ulasan duplikat per pesanan. Diambil ulasan yang terakhir dijawab.
4. Produk: 610 produk tanpa kategori diisi `unknown`. Dua kategori yang tidak ada di tabel translasi (`pc_gamer`, `portateis_cozinha_e_preparadores_de_alimentos`) diterjemahkan manual. Typo kolom `_lenght` diperbaiki.
5. Logistik: 8 pesanan `delivered` tanpa tanggal terima dikeluarkan dari KPI logistik. Pesanan terlambat jika tanggal terima > tanggal estimasi (dibandingkan per tanggal).
6. Jarak seller → pelanggan dihitung dengan rumus haversine dari koordinat kode pos.
7. Periode analisis default: Jan 2017 – Agu 2018. Sep–Des 2016 dan Sep–Okt 2018 hanya berisi segelintir pesanan dan membuat MoM growth tidak bermakna.
8. Pembayaran bertipe `not_defined` dibuang dari `dim_payments`.
