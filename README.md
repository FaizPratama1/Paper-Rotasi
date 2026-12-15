# SIMULASI TROLI EMPAT RODA

## Analisis Percepatan dan Kecepatan Sudut Roda Menggunakan Python

### 1. Deskripsi Proyek

Proyek ini merupakan simulasi numerik untuk menganalisis pengaruh massa beban dan gaya dorong terhadap percepatan sudut serta kecepatan sudut roda troli barang empat roda.

Simulasi dibuat menggunakan Python untuk menghitung gerak troli. Data hasil perhitungan disimpan dalam folder `data/`, kemudian diolah menjadi grafik menggunakan Gnuplot. Grafik digunakan sebagai bahan analisis dalam laporan tugas besar Fisika Terapan.

### 2. Model Fisika

Troli dimodelkan bergerak pada bidang datar dengan empat roda yang menggelinding tanpa slip. Setiap roda dianggap berbentuk silinder pejal dengan momen inersia:

\[
I_w=\frac{1}{2}m_wr^2
\]

Persamaan gerak translasi troli adalah:

\[
\left(M+\frac{4I*w}{r^2}\right)\frac{dv}{dt}
=
F(t)-C*{rr}Mg-\frac{1}{2}\rho C_dA_fv^2
\]

Dengan hubungan gerak rotasi:

\[
\omega=\frac{v}{r}
\]

\[
\alpha=\frac{1}{r}\frac{dv}{dt}
\]

Keterangan:

- \(M\): massa total troli dan beban (kg).
- \(m_t\): massa troli kosong (kg).
- \(m_b\): massa beban (kg).
- \(m_w\): massa satu roda (kg).
- \(r\): jari-jari roda (m).
- \(F(t)\): gaya dorong (N).
- \(C\_{rr}\): koefisien hambatan gelinding.
- \(\rho\): massa jenis udara (kg/m³).
- \(C_dA_f\): hasil kali koefisien hambatan udara dan luas frontal (m²).
- \(v\): kecepatan translasi (m/s).
- \(\omega\): kecepatan sudut (rad/s).
- \(\alpha\): percepatan sudut (rad/s²).

Model menggunakan asumsi bidang datar, distribusi beban merata, dan roda menggelinding tanpa slip. Model tidak mencakup gerakan berbelok maupun kondisi lantai tidak rata.

### 3. Kebutuhan Program

Perangkat lunak yang diperlukan:

1. Python versi 3.8 atau lebih baru.
2. Gnuplot versi 5 atau lebih baru.
3. Visual Studio Code atau editor teks lainnya.

Program Python hanya menggunakan pustaka standar sehingga tidak memerlukan instalasi pustaka tambahan.

### 4. Struktur Folder Proyek

Struktur folder proyek adalah sebagai berikut:

```text
kode_simulasi_troli/
│
├── data/
│
├── gambar/
│
├── plot/
│   ├── semua.gp
│   └── sensitivitas.gp
│
├── troli/
│   ├── __init__.py
│   └── model.py
│
├── jalankan.py
├── sensitivitas.py
├── jalankan_semua.sh
├── parameter.json
└── README.md
```

Keterangan:

- `parameter.json`: menyimpan nilai parameter simulasi.
- `troli/model.py`: berisi persamaan model, metode numerik, dan perhitungan analitik.
- `jalankan.py`: menjalankan simulasi utama dan verifikasi numerik.
- `sensitivitas.py`: melakukan analisis sensitivitas parameter.
- `plot/semua.gp`: berisi perintah Gnuplot untuk membuat grafik utama.
- `plot/sensitivitas.gp`: berisi perintah Gnuplot untuk membuat grafik sensitivitas.
- `data/`: menyimpan data hasil perhitungan Python.
- `gambar/`: menyimpan grafik hasil Gnuplot dalam format PDF.

### 5. Cara Menjalankan Simulasi

Jalankan perintah berikut melalui terminal Visual Studio Code.

**Langkah pertama: menjalankan simulasi Python**

```powershell
python jalankan.py
```

Program akan melakukan perhitungan variasi massa beban dan gaya dorong, verifikasi numerik, serta menyimpan hasilnya ke folder `data/`.

**Langkah kedua: membuat grafik menggunakan Gnuplot**

Jika Gnuplot terpasang pada lokasi berikut:

```powershell
C:\Program Files\gnuplot\bin\gnuplot.exe
```

Gunakan perintah:

```powershell
& "C:\Program Files\gnuplot\bin\gnuplot.exe" "plot/semua.gp"
```

Grafik akan disimpan ke folder `gambar/`.

**Catatan:** Kedua perintah dijalankan secara terpisah dari folder utama proyek.

### 6. Pengaturan Parameter

Seluruh parameter simulasi dapat diubah melalui file `parameter.json`, tanpa perlu mengubah kode Python.

Parameter utama meliputi:

| Parameter                    |     Nilai | Keterangan              |
| ---------------------------- | --------: | ----------------------- |
| Massa troli kosong           |   13,7 kg | Data spesifikasi produk |
| Jari-jari roda               |    0,05 m | Data spesifikasi produk |
| Massa satu roda              |   0,26 kg | Asumsi awal             |
| Koefisien hambatan gelinding |      0,02 | Asumsi awal             |
| Massa jenis udara            | 1,2 kg/m³ | Nilai asumsi            |
| CdA                          |    0,5 m² | Asumsi awal             |
| Langkah waktu                |   0,001 s | Pengaturan simulasi     |
| Waktu simulasi               |       3 s | Pengaturan simulasi     |

Nilai yang berstatus asumsi bukan hasil pengukuran langsung. Nilai tersebut digunakan sebagai parameter awal untuk simulasi numerik dan perlu dijelaskan dalam laporan.

### 7. Verifikasi Numerik

Verifikasi dilakukan untuk memeriksa konsistensi hasil perhitungan program.

Pengujian yang dilakukan meliputi:

1. **Kasus percepatan konstan**

   Hasil numerik dibandingkan dengan solusi analitik:

   \[
   v(t)=at
   \]

   \[
   x(t)=\frac{1}{2}at^2
   \]

2. **Kasus hambatan udara kuadratik**

   Hasil numerik dibandingkan dengan solusi analitik:

   \[
   v(t)=v_t\tanh\left(\frac{t}{\tau}\right)
   \]

3. **Uji konvergensi**

   Pengujian dilakukan dengan mengubah ukuran langkah waktu untuk mengamati perubahan galat numerik. Metode Euler diharapkan memiliki orde konvergensi satu, sedangkan metode RK4 diharapkan memiliki orde konvergensi empat ketika galat masih dapat diamati di atas batas pembulatan.

4. **Neraca energi**

   Pemeriksaan dilakukan dengan membandingkan kerja gaya dorong terhadap perubahan energi kinetik translasi dan rotasi serta kerja akibat hambatan gelinding dan hambatan udara.

### 8. Analisis Sensitivitas

Analisis sensitivitas digunakan untuk mengetahui pengaruh perubahan parameter terhadap hasil simulasi.

Parameter yang diuji meliputi:

- Massa roda.
- Koefisien hambatan gelinding.
- Hambatan udara.

Perubahan parameter dilakukan untuk membandingkan respons kecepatan sudut dan percepatan sudut. Hasilnya digunakan untuk mengetahui parameter yang memberikan pengaruh lebih besar terhadap gerak troli.

### 9. Batasan Model

Model simulasi memiliki beberapa batasan:

1. Troli bergerak pada bidang datar.
2. Keempat roda dianggap identik.
3. Roda dimodelkan sebagai silinder pejal.
4. Gerak roda diasumsikan menggelinding tanpa slip.
5. Beban diasumsikan terbagi rata pada keempat roda.
6. Kastor dianggap selalu mengarah lurus.
7. Gaya dorong dianggap konstan atau meningkat secara linear sesuai pengaturan parameter.
8. Tidak dilakukan pengujian eksperimen langsung pada troli.

Oleh karena itu, verifikasi model dibatasi pada perbandingan dengan solusi analitik, pengujian konvergensi numerik, dan pemeriksaan neraca energi. Hasil simulasi tidak diklaim sebagai hasil pengukuran eksperimen.

### 10. Kesimpulan Penggunaan Program

Program ini digunakan untuk mempelajari hubungan antara massa beban, gaya dorong, percepatan sudut, dan kecepatan sudut roda troli empat roda. Python digunakan untuk perhitungan numerik, sedangkan Gnuplot digunakan untuk menghasilkan grafik.

Seluruh parameter dapat diatur melalui `parameter.json`, sehingga simulasi dapat dijalankan kembali dengan variasi kondisi yang berbeda.
