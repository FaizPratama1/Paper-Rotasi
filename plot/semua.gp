# Membuat seluruh grafik laporan. Jalankan dari folder utama proyek:  gnuplot plot/semua.gp
# Prasyarat: sudah menjalankan  python3 jalankan.py  (membuat folder data/).
set encoding utf8
set terminal pdfcairo enhanced size 12cm,8cm font ",10"
set grid
set key outside right
load 'data/konfigurasi.gp'

# ---- Gambar 1: omega(t) untuk variasi massa beban (F tetap) ----
set output 'gambar/omega_vs_massa.pdf'
set title sprintf("ω(t) untuk variasi massa beban (F = %g N)", F_ref)
set xlabel "t (s)"
set ylabel "ω (rad/s)"
plot for [i=1:words(mb_list)] 'data/omega_vs_massa.dat' using 1:(column(i+1)) with lines lw 2 \
     title word(mb_list,i)." kg"

# ---- Gambar 2: omega(t) untuk variasi gaya dorong (massa beban tetap) ----
set output 'gambar/omega_vs_gaya.pdf'
set title sprintf("ω(t) untuk variasi gaya dorong (m_{beban} = %g kg)", mb_ref)
plot for [i=1:words(F_list)] 'data/omega_vs_gaya.dat' using 1:(column(i+1)) with lines lw 2 \
     title "F = ".word(F_list,i)." N"

# ---- Gambar 3: percepatan sudut maksimum vs massa beban ----
set output 'gambar/alpha_vs_massa.pdf'
set title "Percepatan sudut maksimum terhadap massa beban"
set xlabel "massa beban (kg)"
set ylabel "α_{maks} (rad/s^2)"
plot for [i=1:words(F_list)] 'data/alpha_vs_massa.dat' using 1:(column(i+1)) with linespoints lw 2 pt 7 \
     title "F = ".word(F_list,i)." N"

# ---- Gambar 4: omega pada t_ref vs massa beban, dengan garis target ----
set output 'gambar/omega_ref_vs_massa.pdf'
set title sprintf("ω pada t = %g s terhadap massa beban", t_ref)
set ylabel "ω(t_{ref}) (rad/s)"
plot for [i=1:words(F_list)] 'data/omega_ref_vs_massa.dat' using 1:(column(i+1)) with linespoints lw 2 pt 7 \
     title "F = ".word(F_list,i)." N", \
     omega_target with lines dt 2 lc rgb "black" title sprintf("target %g rad/s", omega_target)

# ---- Gambar 5: konvergensi, kasus a konstan (galat theta) ----
set output 'gambar/konvergensi_konstan.pdf'
set logscale xy
set format y "10^{%L}"
set yrange [1e-16:1]
set title "Konvergensi θ terhadap solusi analitik (a konstan)"
set xlabel "Δt (s)"
set ylabel "galat maksimum θ (rad)"
plot 'data/verifikasi_konstan.dat' using 1:4 with linespoints lw 2 pt 7 title "Euler", \
     'data/verifikasi_konstan.dat' using 1:5 with linespoints lw 2 pt 9 title "RK4"

# ---- Gambar 6: konvergensi, kasus dengan hambatan udara (galat omega) ----
set output 'gambar/konvergensi_hambat.pdf'
set title "Konvergensi ω terhadap solusi analitik (hambatan udara)"
set ylabel "galat maksimum ω (rad/s)"
plot 'data/verifikasi_hambat.dat' using 1:2 with linespoints lw 2 pt 7 title "Euler", \
     'data/verifikasi_hambat.dat' using 1:3 with linespoints lw 2 pt 9 title "RK4"
unset logscale
unset yrange
set format y "%g"

# ---- Gambar 7: neraca energi ----
set output 'gambar/energi.pdf'
set title "Neraca energi (kasus acuan)"
set xlabel "t (s)"
set ylabel "energi (J)"
plot 'data/energi.dat' using 1:2 with lines lw 2 title "W_F (kerja gaya dorong)", \
     'data/energi.dat' using 1:($3+$4+$5) with lines lw 2 dt 2 \
     title "E_k + W_{gelinding} + W_{udara}"

set output
