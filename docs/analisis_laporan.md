# Analisis Kinerja Bisnis & Operasional E-Commerce Olist

Periode analisis: Januari 2017 – Agustus 2018. Seluruh angka berasal dari dashboard
(star schema hasil ETL) dengan definisi pada [kpi_definition.md](kpi_definition.md):
pesanan = pesanan berstatus *delivered*. Rujukan halaman dashboard ditulis dalam kurung siku.

## 1. Ringkasan eksekutif

Olist tumbuh pesat sepanjang 2017, tetapi sejak awal 2018 pertumbuhannya mendatar.
Pengiriman secara keseluruhan baik, namun keterlambatan terkonsentrasi pada koridor tertentu
dan sangat merusak kepuasan pelanggan. Hampir seluruh pelanggan hanya membeli satu kali.

| Temuan utama | Bukti |
|---|---|
| Pertumbuhan mendatar sejak Jan 2018 | GMV Mar–Agu 2018 bergerak di R$ 0,99–1,13 jt per bulan tanpa tren naik |
| Seller bertambah, tetapi GMV per seller turun | GMV per seller aktif R$ 1.231 (Nov 2017) → R$ 782 (Agu 2018) |
| Keterlambatan memukul kepuasan | CSAT tepat waktu 4,29 vs terlambat 2,27; pesanan terlambat hanya 6,7% tetapi menyumbang 32,6% ulasan buruk |
| Masalah logistik terkonsentrasi | Nordeste (12,8% terlambat) dan rute SP → RJ (14,0%); lonjakan RJ 24–35% pada Nov 2017, Des 2017, Feb–Mar 2018 |
| Loyalitas sangat rendah | Hanya 3,0% pelanggan melakukan lebih dari satu pesanan |

## 2. Balanced Scorecard (7 KPI utama) [Halaman 1]

| Perspektif | KPI | Aktual | Target | Status |
|---|---|---|---|---|
| Finansial | GMV Growth MoM (Agu 2018) | -4,1% | ≥ 10% | Merah |
| Finansial | Average Order Value | R$ 159,81 | ≥ R$ 160 | Kuning (selisih R$ 0,19) |
| Pelanggan | CSAT | 4,16 | ≥ 4,2 | Kuning (selisih 0,04) |
| Pelanggan | Repeat Order Rate | 3,00% | ≥ 5% | Merah* |
| Proses internal | On-Time Delivery | 93,2% | ≥ 92% | Hijau |
| Proses internal | Lead time rata-rata | 12,5 hari | ≤ 10 hari | Kuning |
| Pembelajaran & pertumbuhan | Active Seller Growth MoM | +1,9% | ≥ 5% | Kuning |

\* *Ambang Repeat Rate (kuning ≥ 3%) menunggu konfirmasi terhadap panduan. Nilai 3,00% berada tepat di batas,
sehingga statusnya sensitif terhadap definisi.*

Hanya satu dari tujuh KPI yang hijau (OTD). GMV Growth MoM sebaiknya dibaca bersama tren
beberapa bulan, karena satu bulan saja sangat fluktuatif (kisaran -27% sampai +113%).

## 3. Kinerja penjualan [Halaman 1]

**Pertumbuhan tahunan kuat, tetapi mendatar sejak 2018.**
GMV Januari–Agustus 2018 sebesar R$ 8,45 jt, naik 143% dari periode yang sama 2017 (R$ 3,47 jt);
jumlah pesanan naik 140%. Namun dalam 2018 GMV bulanan hanya berkisar R$ 0,97–1,13 jt.
Puncak R$ 1,15 jt pada November 2017 hanya 9% di atas rata-rata bulanan 2018, sehingga
level GMV 2018 pada dasarnya adalah "level baru" setelah Black Friday.

**Black Friday November 2017.** GMV naik 53,5% dari Oktober (pesanan +62,8%), lalu turun 26,9% pada
Desember. Efek musiman ini menjelaskan mengapa pertumbuhan MoM sangat tidak stabil.

**Seller bertambah, produktivitas per seller menurun.** Seller aktif tumbuh dari 219 (Jan 2017)
menjadi 1.261 (Agu 2018), dan masih naik 35% sejak Nov 2017. GMV tidak mengikuti: GMV per seller aktif turun
sekitar 36% (R$ 1.231 → R$ 782). Artinya tambahan seller belum menambah penjualan total; kemungkinan
seller baru berskala kecil atau permintaan terbagi lebih tipis. Penyebabnya tidak dapat dipastikan dari data ini.

**Konsentrasi kategori.** Tiga kategori teratas (health_beauty, watches_gifts, bed_bath_table)
menyumbang 25,9% revenue; sepuluh teratas 62,5%. Ketergantungan pada beberapa kategori cukup moderat.

**Pembayaran.** Kartu kredit mendominasi (75,2% pesanan), diikuti boleto (19,5%), voucher (3,8%),
dan kartu debit (1,5%). Sebanyak 66,8% transaksi kartu kredit dicicil dan 37,0% dari seluruh transaksi kartu kredit
dicicil 4× atau lebih. Ini mengindikasikan cicilan berperan penting dalam keputusan membeli
(dugaan; data tidak memuat alasan pembeli).

**AOV** R$ 159,81 nyaris mencapai target R$ 160. Rasio ongkir terhadap nilai barang 16,6%
(target ≤ 15%): ongkir cukup memberatkan, terutama bagi pembeli di luar Sudeste.

## 4. Logistik & pengiriman [Halaman 2]

**Ringkasan.** OTD 93,2% (6.531 pesanan terlambat) memenuhi target, tetapi lead time 12,5 hari
masih di atas target 10 hari.

**Jarak memperlambat pengiriman, tetapi bukan satu-satunya faktor.**

| Jarak seller → pelanggan | Lead time | % terlambat |
|---|---|---|
| < 100 km | 6,5 hari | 4,4% |
| 100–500 km | 11,4 hari | 6,0% |
| 500–1.000 km | 14,2 hari | 7,0% |
| 1.000–2.000 km | 17,9 hari | 9,4% |
| > 2.000 km | 21,1 hari | 12,0% |

Pesanan > 2.000 km butuh 3,3 kali lebih lama daripada pesanan lokal. Korelasi jarak dengan lead time
r = 0,39 (sedang), jadi jarak hanya menjelaskan sebagian variasi. Pengiriman dalam satu negara bagian
rata-rata 7,9 hari (4,5% terlambat) vs 15,1 hari (8,0% terlambat) lintas negara bagian.
Sebanyak 71% pengiriman berasal dari seller di São Paulo (SP), sehingga jarak ke wilayah lain pasti jauh.

**Nordeste paling rawan.** Terlambat: Nordeste 12,8%, Norte 8,6%, Centro-Oeste 6,5%, Sudeste 6,1%, Sul 5,9%.
Negara bagian terburuk dengan volume berarti: AL 21,5%, MA 17,5%, SE 15,4%, PI 13,9%, CE 13,8%, BA 12,2%.
Norte punya lead time terpanjang (22,6 hari) tetapi hanya 8,6% terlambat, sedangkan Nordeste 20,0 hari
dengan 12,8% terlambat. Ini mengindikasikan estimasi pengiriman ke Nordeste terlalu optimistis.

**Masalah Rio de Janeiro (RJ).** RJ adalah pasar terbesar kedua (≈ 12,8 ribu pesanan) dan berada di Sudeste,
tetapi 12,1% pesanannya terlambat. Rute SP → RJ (8.257 pesanan, jarak hanya 384 km) terlambat 14,0%.
Jadi keterlambatan di sini bukan soal jarak. Data bulanan menunjukkan polanya episodik:

| Bulan | % terlambat RJ |
|---|---|
| Normal (Jan–Okt 2017, Apr–Agu 2018) | 1–7% |
| Nov 2017 / Des 2017 | 26,0% / 24,0% |
| Jan 2018 | 13,1% |
| Feb 2018 / Mar 2018 | 34,0% / 34,5% |

Pola ini yang menurunkan OTD nasional ke titik terendah **81,0% pada Maret 2018** (Feb 2018: 85,9%,
Nov 2017: 87,6%). Pada Maret 2018, MG juga terlambat 20,4%. Penyebab (kapasitas kurir, cuaca,
atau lainnya) tidak tersedia di data dan perlu ditelusuri secara operasional.

**Seller.** Dari 424 seller dengan ≥ 50 pesanan, lima seller terburuk memiliki 19–30% pesanan terlambat,
dan tiga di antaranya ber-CSAT ≤ 3,4. Seller dengan volume besar dan keterlambatan tinggi
(mis. satu seller di São Luís, MA: 389 pesanan, 19,0% terlambat) layak diprioritaskan karena
dampaknya lebih besar.

## 5. Pengalaman pelanggan [Halaman 3]

**CSAT 4,16** (dari 95.560 ulasan pesanan delivered), sedikit di bawah target 4,2. Bintang 5 sebesar 59,2%
(target 60%), detractors (bintang 1–2) 12,8% (target ≤ 10%), dan 40,5% ulasan berisi komentar (target 50%).
Semuanya berstatus kuning.

**Keterlambatan adalah pendorong utama ketidakpuasan.**

| Kelompok | CSAT |
|---|---|
| Tepat waktu | 4,29 |
| Telat 1–3 hari | 3,29 |
| Telat 4–7 hari | 2,10 |
| Telat 8–14 hari | 1,67 |
| Telat > 14 hari | 1,72 |

- Selisih CSAT tepat waktu vs terlambat 2,0 poin (4,29 vs 2,27).
- Pada pesanan terlambat, 53,8% ulasan berbintang 1 (vs 6,6% pada tepat waktu); detractors 62,4% vs 9,2%.
- Pesanan terlambat hanya 6,7% dari pesanan berulasan, tetapi menyumbang 32,6% dari seluruh detractors.
- Kerusakan terbesar terjadi pada hari-hari pertama keterlambatan; setelah 8 hari CSAT sudah mendatar di
  sekitar 1,7, sehingga memangkas keterlambatan dari ≥ 4 hari ke 1–3 hari pun sudah memberi perbaikan.

Hubungan ini bersifat korelasional; pelanggan yang menunggu lama juga bisa lebih cenderung menulis ulasan.

**Kategori dengan skor rendah.** Skor terendah: office_furniture 3,65 (1.239 ulasan; 21,7% detractors),
audio 3,83 (343 ulasan), fashion_male_clothing 3,85 (104 ulasan, sampel kecil). Dari kategori besar,
bed_bath_table (3,92) dan furniture_decor (3,96) berada di bawah rata-rata CSAT 4,16 meskipun termasuk
kategori berpendapatan tinggi, sehingga perbaikan di sini berdampak ke banyak pelanggan.

## 6. Loyalitas pelanggan

Repeat Order Rate hanya 3,0%: sekitar 97 dari 100 pelanggan hanya bertransaksi sekali. Tanpa
retensi, pertumbuhan bergantung sepenuhnya pada akuisisi pelanggan baru, yang sejalan dengan GMV
yang mendatar ketika dorongan musiman (Black Friday) berakhir. Pengalaman terlambat kemungkinan memperburuk
hal ini, karena pelanggan yang kecewa kecil kemungkinannya kembali (hubungan ini belum diuji langsung di data).
*[Ambang dan definisi repeat menunggu konfirmasi panduan.]*

## 7. Rekomendasi

| Prioritas | Rekomendasi | KPI yang dituju |
|---|---|---|
| 1 | Telusuri dan tangani lonjakan keterlambatan di koridor SP → RJ dan MG pada periode puncak (Nov–Des, Feb–Mar): tambah kapasitas kurir dan pantau mingguan | OTD, CSAT |
| 2 | Kalibrasi ulang estimasi pengiriman Nordeste (AL, MA, SE, PI, CE, BA) atau buka gudang/titik konsolidasi regional | OTD, lead time |
| 3 | Terapkan scorecard seller (OTD, CSAT) dengan peringatan dan pendampingan untuk seller bervolume besar yang sering terlambat | OTD, CSAT |
| 4 | Program retensi pasca-pembelian (voucher order ulang, email), diprioritaskan untuk pelanggan dengan pengalaman baik | Repeat Order Rate |
| 5 | Tingkatkan produktivitas seller baru (onboarding, promosi katalog) agar penambahan seller berdampak ke GMV | GMV Growth, Active Seller |
| 6 | Tinjau kualitas dan pengemasan kategori office_furniture, bed_bath_table, furniture_decor | CSAT |
| 7 | Evaluasi subsidi ongkir untuk pengiriman jarak jauh, terutama Nordeste | Rasio ongkir, AOV |

## 8. Keterbatasan data

- Data hanya sampai Oktober 2018. Agustus 2018 masih memuat pesanan yang belum berstatus *delivered*,
  sehingga angka MoM bulan terakhir (-4,1%) berpotensi bias ke bawah.
- Penyebab keterlambatan dan keluhan tidak tersedia sebagai variabel; kesimpulan sebab-akibat bersifat dugaan.
- Ulasan bersifat sukarela (40,5% berkomentar), sehingga CSAT bisa bias terhadap pelanggan yang
  sangat puas atau sangat kecewa.
- Jarak dihitung dari titik median kode pos (haversine), bukan rute sebenarnya; 555 item tidak memiliki
  koordinat dan tidak masuk analisis jarak.
- Ambang KPI bertanda `asumsi` (enam KPI pendukung) ditetapkan penulis, bukan dari panduan.
- **Catatan definisi CSAT:** seluruh KPI ulasan dihitung dari pesanan delivered (95.560 ulasan), sejalan dengan
  KPI lain. Jika semua status dipakai (98.330 ulasan), CSAT 4,09; statusnya kuning pada kedua definisi.
