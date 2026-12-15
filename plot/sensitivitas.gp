
set terminal pdfcairo enhanced color font "Arial,11" size 10cm,7cm
set border linewidth 1
set grid
set key off
set xlabel "Nilai Parameter"
set ylabel "Kecepatan Sudut (rad/s)"
set pointsize 1.5
set style line 1 linewidth 2 pointtype 7

# Grafik 1: Massa roda
set output "gambar/sensitivitas_massa_roda.pdf"
set title "Pengaruh Massa Roda"
plot "data/sensitivitas_massa_roda.dat" using 1:2 \
     with linespoints linestyle 1

# Grafik 2: Hambatan gelinding
set output "gambar/sensitivitas_hambatan_gelinding.pdf"
set title "Pengaruh Koefisien Hambatan Gelinding"
plot "data/sensitivitas_hambatan_gelinding.dat" using 1:2 \
     with linespoints linestyle 1

# Grafik 3: Hambatan udara
set output "gambar/sensitivitas_hambatan_udara.pdf"
set title "Pengaruh Luas Hambat Aerodinamis Efektif"
plot "data/sensitivitas_hambatan_udara.dat" using 1:2 \
     with linespoints linestyle 1

unset output
print "Tiga grafik sensitivitas berhasil dibuat."
