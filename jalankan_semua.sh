#!/bin/sh
# Menjalankan seluruh alur: simulasi Python -> data/ -> grafik Gnuplot -> gambar/
set -e
python3 jalankan.py
mkdir -p gambar
gnuplot plot/semua.gp
echo "Selesai. Grafik ada di folder gambar/"
