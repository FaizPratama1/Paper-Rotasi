"""Menjalankan seluruh simulasi: verifikasi, neraca energi, dan variasi massa-gaya.

Pemakaian:  python3 jalankan.py [parameter.json]
Keluaran ditulis ke folder data/ (dibaca oleh skrip Gnuplot di folder plot/).
"""
import math
import os
import sys

from troli import model as m

DATA = "data"


def tulis(nama, baris, header):
    os.makedirs(DATA, exist_ok=True)
    with open(os.path.join(DATA, nama), "w", encoding="utf-8") as f:
        f.write("# " + header + "\n")
        for b in baris:
            f.write(" ".join(f"{x:.9e}" if isinstance(x, float) else str(x) for x in b) + "\n")


def galat_maks(num, ref):
    return max(abs(a - b) for a, b in zip(num, ref))


def verifikasi(nama, fungsi_analitik, p, M, F0, t_end):
    """Galat maksimum omega dan theta terhadap solusi analitik untuk berbagai dt."""
    r = p["r"]
    baris = []
    for dt in p["dt_verifikasi"]:
        g = []
        for metode in ("euler", "rk4"):
            h = m.simulasi(M, F0, p, dt, t_end, metode)
            ref = [fungsi_analitik(t, M, F0, p) for t in h["t"]]
            g.append(galat_maks(h["omega"], [v / r for v, _ in ref]))
            g.append(galat_maks(h["theta"], [x / r for _, x in ref]))
        # urutan g: euler_omega, euler_theta, rk4_omega, rk4_theta
        baris.append([dt, max(g[0], 1e-16), max(g[2], 1e-16), max(g[1], 1e-16), max(g[3], 1e-16)])
    tulis(nama, baris, "dt  galat_omega_euler  galat_omega_rk4  galat_theta_euler  galat_theta_rk4")
    # orde konvergensi teramati; galat di bawah ~1e-9 dianggap batas pembulatan dan tidak dipakai
    print(f"  {nama}: orde konvergensi teramati")
    for kol, label in ((1, "omega Euler"), (2, "omega RK4"), (3, "theta Euler"), (4, "theta RK4")):
        ords = []
        for i in range(len(baris) - 1):
            e1, e2 = baris[i][kol], baris[i + 1][kol]
            if e1 > 1e-9 and e2 > 1e-9:
                ords.append(math.log(e1 / e2) / math.log(baris[i][0] / baris[i + 1][0]))
        hasil_o = (", ".join(f"{o:.2f}" for o in ords)) if ords else "galat sudah di batas pembulatan (solusi numerik praktis eksak)"
        print(f"    {label}: {hasil_o}")


def main():
    p = m.muat_parameter(sys.argv[1] if len(sys.argv) > 1 else "parameter.json")
    r = p["r"]
    t_end, dt = p["t_end"], p["dt"]
    M_ref = p["m_t"] + p["mb_ref"]
    F_ref = p["F_ref"]

    print("== Parameter ==")
    print(f"  m_t={p['m_t']} kg  r={r} m  m_w={p['m_w']} kg  C_rr={p['C_rr']}  hambatan udara={p['use_drag']}")
    print(f"  massa efektif tambahan 4I_w/r^2 = {m.massa_efektif(0, p):.3f} kg "
          f"(= {100 * m.massa_efektif(0, p) / M_ref:.2f}% dari M acuan {M_ref:.1f} kg)")

    # 1. Verifikasi terhadap solusi analitik --------------------------------
    print("== Verifikasi ==")
    p_a = dict(p, use_drag=False, t_ramp=0.0)         # kasus A: a konstan
    verifikasi("verifikasi_konstan.dat", m.analitik_konstan, p_a, M_ref, F_ref, t_end)
    p_b = dict(p, use_drag=True, t_ramp=0.0)          # kasus B: hambatan udara kuadratik
    verifikasi("verifikasi_hambat.dat", m.analitik_hambat_kuadrat, p_b, M_ref, F_ref, t_end)

    # 2. Neraca energi (kasus acuan, konfigurasi dari parameter.json) --------
    h = m.simulasi(M_ref, F_ref, p, dt, t_end, "rk4")
    en = m.neraca_energi(h, M_ref, F_ref, p)
    tulis("energi.dat", [list(e) for e in en], "t  W_F  E_kin  W_gelinding  W_udara  residu_relatif")
    resid = max(abs(e[5]) for e in en[1:])
    print(f"  neraca energi (RK4, dt={dt}): residu relatif maks = {resid:.3e}")

    # 3. Variasi massa beban x gaya dorong -----------------------------------
    print("== Variasi parameter ==")
    mbs, Fs = p["massa_beban"], p["gaya_dorong"]
    hasil = {}
    ringkas = []
    for mb in mbs:
        M = p["m_t"] + mb
        for F in Fs:
            if not m.bisa_bergerak(M, F, p):
                hasil[(mb, F)] = None
                ringkas.append([mb, F, 0.0, 0.0, "diam"])
                continue
            s = m.simulasi(M, F, p, dt, t_end, "rk4")
            hasil[(mb, F)] = s
            i_ref = min(range(len(s["t"])), key=lambda i: abs(s["t"][i] - p["t_ref"]))
            ringkas.append([mb, F, max(s["alpha"]), s["omega"][i_ref], "bergerak"])
    tulis("ringkasan.dat", ringkas, "m_beban[kg]  F[N]  alpha_maks[rad/s^2]  omega(t_ref)[rad/s]  status")

    def seri_waktu(nama, kunci, daftar, tetap):
        s0 = next(v for v in hasil.values() if v is not None)
        baris = []
        for i in range(0, len(s0["t"]), 10):             # tiap 0,01 s agar berkas ringkas
            baris_i = [s0["t"][i]]
            for nilai in daftar:
                s = hasil[kunci(nilai, tetap)]
                baris_i.append(s["omega"][i] if s else 0.0)
            baris.append(baris_i)
        return baris

    tulis("omega_vs_massa.dat", seri_waktu("", lambda mb, F: (mb, F), mbs, F_ref),
          "t  " + "  ".join(f"omega(mb={mb})" for mb in mbs) + f"   (F={F_ref} N)")
    tulis("omega_vs_gaya.dat", seri_waktu("", lambda F, mb: (mb, F), Fs, p["mb_ref"]),
          "t  " + "  ".join(f"omega(F={F})" for F in Fs) + f"   (m_beban={p['mb_ref']} kg)")

    def tabel_massa(indeks, nama, header):
        baris = []
        for mb in mbs:
            baris.append([mb] + [next(r_[indeks] for r_ in ringkas if r_[0] == mb and r_[1] == F) for F in Fs])
        tulis(nama, baris, header)

    tabel_massa(2, "alpha_vs_massa.dat", "m_beban  " + "  ".join(f"alpha_maks(F={F})" for F in Fs))
    tabel_massa(3, "omega_ref_vs_massa.dat", "m_beban  " + "  ".join(f"omega(t_ref)(F={F})" for F in Fs))

    # 4. Rekomendasi terukur: kombinasi yang mencapai omega target -----------
    tgt, tref = p["omega_target"], p["t_ref"]
    print(f"== Kombinasi yang mencapai omega >= {tgt} rad/s pada t = {tref} s ==")
    for mb, F, a_maks, om, status in ringkas:
        tanda = "YA " if om >= tgt else "tidak"
        print(f"  m_beban={mb:>4} kg  F={F:>4} N  alpha_maks={a_maks:8.2f} rad/s^2  omega(t_ref)={om:7.2f} rad/s  {tanda} [{status}]")

    # 5. Konfigurasi untuk Gnuplot (agar grafik selalu sinkron dengan parameter.json) ----
    with open(os.path.join(DATA, "konfigurasi.gp"), "w", encoding="utf-8") as f:
        f.write("# dibuat otomatis oleh jalankan.py - jangan diedit tangan\n")
        f.write('mb_list = "' + " ".join(str(x) for x in mbs) + '"\n')
        f.write('F_list = "' + " ".join(str(x) for x in Fs) + '"\n')
        f.write(f"F_ref = {F_ref}\nmb_ref = {p['mb_ref']}\nt_ref = {tref}\nomega_target = {tgt}\n")


if __name__ == "__main__":
    main()
