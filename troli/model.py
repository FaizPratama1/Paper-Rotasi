"""Model dinamika troli empat roda: translasi + rotasi roda (menggelinding tanpa slip).

Persamaan gerak (lihat Bab Model Fisika):
    (M + 4 I_w / r^2) dv/dt = F(t) - C_rr M g - 0,5 rho CdA v^2
dengan I_w = 1/2 m_w r^2, v = omega r, a = alpha r.
Semua satuan SI.
"""
import json
import math


def muat_parameter(path="parameter.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


# ---------- besaran turunan ----------
def momen_inersia_roda(p):
    return 0.5 * p["m_w"] * p["r"] ** 2          # silinder pejal [kg m^2]


def massa_efektif(M, p):
    """M + 4 I_w / r^2 [kg]  (= M + 2 m_w untuk silinder pejal)."""
    return M + 4.0 * momen_inersia_roda(p) / p["r"] ** 2


def koef_hambat_udara(p):
    return 0.5 * p["rho_udara"] * p["CdA"] if p["use_drag"] else 0.0   # [kg/m]


def gaya_hambat_gelinding(M, p):
    return p["C_rr"] * M * p["g"]                # [N]


def gaya_dorong(t, F0, p):
    tr = p["t_ramp"]
    return F0 if tr <= 0.0 else F0 * min(t / tr, 1.0)


def percepatan(t, v, M, F0, p):
    """dv/dt [m/s^2]. Troli diam tetap diam bila gaya dorong belum melebihi hambatan gelinding."""
    F = gaya_dorong(t, F0, p)
    F_rr = gaya_hambat_gelinding(M, p)
    if v <= 0.0 and F <= F_rr:
        return 0.0
    F_d = koef_hambat_udara(p) * v * v
    return (F - F_rr - F_d) / massa_efektif(M, p)


def bisa_bergerak(M, F0, p):
    """Domain keberlakuan model: F > C_rr M g."""
    return F0 > gaya_hambat_gelinding(M, p)


# ---------- integrator ----------
def _langkah_euler(t, v, x, dt, M, F0, p):
    a = percepatan(t, v, M, F0, p)
    return v + dt * a, x + dt * v


def _langkah_rk4(t, v, x, dt, M, F0, p):
    def f(tt, vv):
        return percepatan(tt, vv, M, F0, p), vv      # (dv/dt, dx/dt)

    k1v, k1x = f(t, v)
    k2v, k2x = f(t + dt / 2, v + dt / 2 * k1v)
    k3v, k3x = f(t + dt / 2, v + dt / 2 * k2v)
    k4v, k4x = f(t + dt, v + dt * k3v)
    return (v + dt / 6 * (k1v + 2 * k2v + 2 * k3v + k4v),
            x + dt / 6 * (k1x + 2 * k2x + 2 * k3x + k4x))


LANGKAH = {"euler": _langkah_euler, "rk4": _langkah_rk4}


def simulasi(M, F0, p, dt, t_end, metode="rk4"):
    """Mengembalikan dict berisi daftar t, v, x, omega, alpha, theta."""
    langkah = LANGKAH[metode]
    n = int(round(t_end / dt))
    t, v, x = 0.0, 0.0, 0.0
    hasil = {k: [] for k in ("t", "v", "x", "omega", "alpha", "theta")}
    r = p["r"]
    for i in range(n + 1):
        a = percepatan(t, v, M, F0, p)
        hasil["t"].append(t)
        hasil["v"].append(v)
        hasil["x"].append(x)
        hasil["omega"].append(v / r)
        hasil["alpha"].append(a / r)
        hasil["theta"].append(x / r)
        if i < n:
            v, x = langkah(t, v, x, dt, M, F0, p)
            t = (i + 1) * dt
    return hasil


# ---------- solusi analitik (pembanding) ----------
def analitik_konstan(t, M, F0, p):
    """F konstan, tanpa hambatan udara: a konstan. Mengembalikan (v, x)."""
    a0 = (F0 - gaya_hambat_gelinding(M, p)) / massa_efektif(M, p)
    return a0 * t, 0.5 * a0 * t * t


def analitik_hambat_kuadrat(t, M, F0, p):
    """F konstan dengan hambatan udara kuadratik: v = v_t tanh(t/tau). Mengembalikan (v, x)."""
    Fn = F0 - gaya_hambat_gelinding(M, p)
    k = koef_hambat_udara(p)
    Me = massa_efektif(M, p)
    v_t = math.sqrt(Fn / k)
    tau = Me / (k * v_t)
    return v_t * math.tanh(t / tau), v_t * tau * math.log(math.cosh(t / tau))


# ---------- neraca energi ----------
def neraca_energi(hasil, M, F0, p):
    """Mengembalikan daftar (t, W_F, E_kin, W_rr, W_udara, residu_relatif).

    E_kin = 1/2 M v^2 + 4 (1/2 I_w omega^2) = 1/2 (M + 4 I_w/r^2) v^2.
    W_F dan W_udara diintegralkan dengan aturan trapesium dari hasil simulasi.
    """
    t, v, x = hasil["t"], hasil["v"], hasil["x"]
    k = koef_hambat_udara(p)
    F_rr = gaya_hambat_gelinding(M, p)
    Me = massa_efektif(M, p)
    W_F = 0.0
    W_u = 0.0
    keluaran = []
    for i in range(len(t)):
        if i > 0:
            dt = t[i] - t[i - 1]
            F_a = gaya_dorong(t[i - 1], F0, p) * v[i - 1]
            F_b = gaya_dorong(t[i], F0, p) * v[i]
            W_F += 0.5 * dt * (F_a + F_b)
            W_u += 0.5 * dt * (k * v[i - 1] ** 3 + k * v[i] ** 3)
        E_kin = 0.5 * Me * v[i] ** 2
        W_rr = F_rr * x[i] if (x[i] > 0.0) else 0.0
        sisa = W_F - (E_kin + W_rr + W_u)
        rel = sisa / W_F if W_F > 1e-12 else 0.0
        keluaran.append((t[i], W_F, E_kin, W_rr, W_u, rel))
    return keluaran
