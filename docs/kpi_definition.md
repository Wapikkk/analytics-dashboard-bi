# KPI Definition Sheet & fitur dashboard

Sumber kebenaran target/ambang RAG: `src/olist_bi/kpi/definitions.py`.
Formula: `src/olist_bi/kpi/metrics.py`.

KPI pendukung yang ambangnya tidak ada di panduan (rasio ongkir, % bintang 5, detractors,
response rate, late rate, pertumbuhan pesanan) ditandai `asumsi` di `definitions.py`.
Jelaskan alasannya di laporan.

## Definisi dasar (satu definisi untuk semua KPI)

| Istilah | Definisi |
|---|---|
| Pesanan | Pesanan berstatus `delivered` dengan tanggal terima terisi (`is_delivered = 1`) |
| GMV | Σ (`price` + `freight_value`) item dari pesanan delivered |
| AOV | Σ `payment_value` pesanan delivered / jumlah pesanan delivered (nilai yang benar-benar dibayar pelanggan) |
| Seller aktif | Seller unik yang punya item pada pesanan delivered di bulan tsb |
| CSAT & KPI ulasan | Rata-rata skor, % bintang 5, % detractors, dan response rate dari ulasan pesanan delivered |
| Repeat Order Rate | % `customer_unique_id` dengan > 1 pesanan delivered pada periode terfilter |
| MoM | Perubahan bulan terakhir pada periode terfilter terhadap bulan sebelumnya |

Dampak: pesanan canceled, unavailable, atau masih diproses tidak dihitung di KPI di atas.
Memfilter status ke selain `delivered` otomatis menghasilkan GMV/pesanan nol.

Perubahan dari definisi awal (periode Jan 2017 – Agu 2018):

| KPI | Sebelum (semua status pesanan) | Sesudah (hanya delivered) |
|---|---|---|
| Total pesanan | 99.092 | 96.203 |
| Pertumbuhan pesanan MoM (Agu 2018) | +3,50% | +3,17% |
| Active Seller Growth MoM | +1,35% | +1,86% |
| Repeat Order Rate | 3,11% (kuning) | 3,00% (**merah**, batas kuning ≥ 3) |
| CSAT | 4,09 | 4,16 (tetap kuning) |
| % ulasan bintang 5 | 57,8% | 59,2% (tetap kuning) |
| % detractors | 14,6% | 12,8% (tetap kuning) |
| Review response rate | 41,2% | 40,5% (tetap kuning) |

GMV, AOV, OTD, dan lead time tidak berubah.

## Fitur dashboard vs panduan

| Panduan | Implementasi |
|---|---|
| KPI cards + target + RAG | Kartu di atas tiap halaman: nilai aktual, target, status (ikon + label + warna) |
| Line chart + hierarki waktu + anotasi | Radio Tahun/Kuartal/Bulan + "Drill ke tahun". Anotasi Black Friday dan titik OTD terendah. GMV dan pesanan dibuat sebagai 2 grafik terpisah (menghindari dual-axis) |
| Top 10 kategori, payment, cicilan | Horizontal bar (klik = cross-filter), donut, bar cicilan |
| Choropleth per state | GeoJSON Brasil (online). Fallback: peta gelembung jika offline. Tooltip: pesanan, % terlambat, lead time, ongkir, CSAT |
| Jarak vs waktu tempuh | Bar lead time + garis % terlambat per pita jarak, ditambah korelasi r |
| Tabel seller & rute | Tab seller (pilih baris = drill-through) & rute terburuk |
| CSAT tepat waktu vs terlambat | Bar CSAT per lama keterlambatan + clustered bar distribusi bintang |
| Kategori skor terendah | Horizontal bar + % detractors di tooltip |
| Global slicers + reset + info periode | Sidebar: periode, state, kategori, status. Tombol reset. Header periode & filter aktif |
| Cross-filter | Klik batang kategori / wilayah peta → filter global |
| Drill-through | Halaman 4: profil state/kategori/seller (produk terlaris, daftar seller, riwayat ulasan) |
| Action titles | Judul grafik dihitung dari data terfilter (berubah mengikuti filter) |
