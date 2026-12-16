# Mesin Pon / Manual Die Cut Press Machine (50 × 40 cm)

Desain 3D parametrik berbasis **OpenSCAD** untuk mesin pon manual (*manual die cut press machine*) ukuran besar dengan plat alas **500 × 400 mm**, plat penekan tengah **400 × 300 mm**, dan balok penahan atas **500 × 100 mm**.

Cocok digunakan untuk pemotongan (*die cutting*) material seperti kulit, kain, kertas/karton kemasan (*inner box* & *die-line*), stiker, busa, karet silikon, hingga gasket dengan pisau pon (*steel rule die*).

---

## Preview Desain 3D

| Tampak Isometrik (35% Langkah) | Tampak Menekan Penuh (100% BDC) |
| :---: | :---: |
| ![Isometric View](renders/isometric_view.png) | ![Pressed View](renders/pressed_view.png) |

| Tampak Depan (Front) | Tampak Samping (Side) | Tampak Atas (Top) |
| :---: | :---: | :---: |
| ![Front View](renders/front_view.png) | ![Side View](renders/side_view.png) | ![Top View](renders/top_view.png) |

---

## Spesifikasi Dimensi & Kinematika

Semua dimensi di dalam file `mesin_pon_die_cut.scad` menggunakan satuan **milimeter (mm)** dan dapat disesuaikan melalui panel **Customizer** OpenSCAD:

| Komponen | Dimensi (`X × Y × Z`) | Keterangan |
| :--- | :--- | :--- |
| **Plat Alas Bawah** (*Base Plate*) | `500 × 400 × 20 mm` | Baja S45C / plat tebal, radius sudut `12 mm`, 4 kaki anti-getar (`H = 32 mm`) |
| **Plat Penekan Tengah** (*Press Platen*) | `400 × 300 × 18 mm` | Margin simetris `50 mm` keliling terhadap alas, radius sudut `10 mm` |
| **Plat Penahan Atas** (*Top Reaction Beam*) | `500 × 100 × 28 mm` | Balok pendek (`10 cm`) & ekstra tebal (`28 mm`) untuk menahan gaya lentur saat tekan |
| **4 Tiang Ulir Vertikal** (*Tie-Rods*) | `M20 (Ø20 mm)` | 2 pasang di sisi kiri & kanan (`X = ±226 mm, Y = ±28 mm`), bebas benturan dengan platen |
| **2 Poros Guide & Pegas Balik** | `Ø25 mm` / `OD 40 mm` | Berada di `X = ±85 mm`, dilengkapi rumah linear bearing berflensa & bushing |
| **2 Rod-End Bearing** (*Heim Joint*) | `M20`, bore `Ø24 mm` | Penumpu poros pivot konsentris di `X = ±135 mm` |
| **2 Bearing Cam Eksentrik** | `OD 88 mm × 24 mm` | Eksentrisitas `11.5 mm`, total langkah tekan (*stroke*) **14.48 mm** |
| **Tuas Penekan** (*Lever Handle*) | `Ø24 mm × 460 mm` | Baja chrome + grip karet bergaris `140 mm`, ayunan `+75°` hingga `-30°` |
| **Celah Kerja** (*Work Gap*) | `45.0 mm` (terbuka) | Menyusut ke `30.5 mm` saat langkah penuh (`stroke = 14.48 mm`) |
| **Estimasi Bobot Total** | **~73.8 kg** | Dihitung dari massa baja (`7.85 g/cm³`) + komponen poros & bearing |

### Verifikasi Clearance Tiang (Anti-Tabrakan)
- Clearance sisi dalam washer tiang ke tepi plat penekan (`X`): **`8 mm`**
- Clearance sisi luar washer tiang ke tepi plat alas (`X`): **`6 mm`**
- Clearance sisi depan/belakang washer tiang ke tepi plat penahan atas (`Y`): **`4 mm`**

---

## Ringkasan Bill of Materials (BOM)

| No | Item | Jumlah | Spesifikasi Disarankan |
| :---: | :--- | :---: | :--- |
| 1 | Plat Alas Bawah | 1 | Plat baja S45C / mild steel `500 × 400 × 20 mm` (surface ground) |
| 2 | Plat Penekan Tengah | 1 | Plat baja S45C / mild steel `400 × 300 × 18 mm` (surface ground) |
| 3 | Plat Penahan Atas | 1 | Plat baja S45C `500 × 100 × 28 mm` |
| 4 | Batang Ulir / Tie-Rod | 4 | As ulir penuh `M20 × ~285 mm` grade 8.8 + mur & washer M20 (16 set) + tutup karet |
| 5 | Kaki Karet + Rumah Baja | 4 | Diameter `54 mm`, tinggi `32 mm` + baut socket M10 |
| 6 | Poros Guide Chrome | 2 | Hardened chrome shaft `Ø25 mm` + 2 rumah linear bearing berflensa `Ø56 mm` |
| 7 | Pegas Tekan Balik | 2 | `OD 40 mm`, kawat `4.5 mm`, panjang bebas `68 mm` |
| 8 | Rod-End Bearing (Heim Joint) | 2 | Male `M20`, inner bore `Ø24 mm` |
| 9 | Bearing Cam Eksentrik | 2 | Heavy-duty radial bearing `OD 88 mm × W 24 mm` + hub eksentrik `e = 11.5 mm` |
| 10 | Poros Pivot, Drum & Tuas | 1 set | As pivot `Ø24 mm`, drum cam `Ø46 mm`, tuas `Ø24 × 460 mm` + grip karet |

---

## Cara Menggunakan File OpenSCAD

1. Unduh dan buka `mesin_pon_die_cut.scad` menggunakan **OpenSCAD** (`2021.01` atau lebih baru).
2. Buka panel **Customizer** (*Window -> Customizer*) untuk mengubah:
   - Dimensi plat (`base_w`, `base_d`, `press_w`, `press_d`, `top_w`, `top_d`, dll.).
   - Posisi tuas & langkah tekan melalui slider `stroke_ratio` (`0.0` = terbuka penuh, `1.0` = menekan penuh).
   - `show_cutting_pad = true` untuk menampilkan simulasi alas potong PP di ruang kerja.
   - `exploded = true` untuk melihat susunan komponen secara terurai.
   - `use_animation = true` + menu *View -> Animate* (`FPS: 24`, `Steps: 60`) untuk melihat simulasi gerak tekan naik-turun.
3. Matikan `show_threads = false` sebelum melakukan render CGAL penuh (`F6`) untuk ekspor `.stl` yang lebih cepat.

### Render Ulang via CLI
```bash
openscad --imgsize=1600,1200 --viewall --autocenter \
  --camera=0,0,0,62,0,38,1100 -D 'stroke_ratio=0.35' \
  -o renders/isometric_view.png mesin_pon_die_cut.scad
```
