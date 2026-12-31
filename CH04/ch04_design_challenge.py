import numpy as np
import matplotlib.pyplot as plt

# === PARAMETER (GANTI SESUAI SOAL ASLI BAB 4) ===
VDD = 1.8
VTH = 0.5
KP = 200e-6          # A/V^2
W_L = 50.0
beta = KP * W_L      # 10 mA/V^2
lam = 0.05           # 1/V
ISS = 100e-6         # A
RSS = 200e3          # Ohm (output resistance tail)
Vov_tail = 0.20      # V (compliance minimum tail)
RD = 12e3            # Ohm
Vicm_nom = 1.10      # V

# 1. Parameter Titik Kerja Nominal
ID_nom = ISS / 2
Vov = np.sqrt(2 * ID_nom / beta)
Vgs = VTH + Vov
gm = 2 * ID_nom / Vov
ro = 1 / (lam * ID_nom)
Reff = (RD * ro) / (RD + ro)
Adm = -gm * Reff
Acm_se = -RD / (1/gm + 2 * RSS)
CMRR_se_db = 20 * np.log10(abs((Adm / 2) / Acm_se))

# ICMR
Vicm_min = Vov_tail + Vgs
Vicm_max = (VDD - ID_nom * RD) + VTH

print("=== VIEW B: NOMINAL DIFFERENTIAL PAIR ===")
print(f"Vov = {Vov*1e3:.2f} mV | Vgs = {Vgs:.3f} V | gm = {gm*1e3:.3f} mS | ro = {ro/1e3:.1f} kOhm")
print(f"Full steering |vid_max| = {np.sqrt(2)*Vov*1e3:.2f} mV")
print(f"Adm (diff) = {Adm:.3f} V/V ({20*np.log10(abs(Adm)):.2f} dB)")
print(f"Acm (SE)   = {Acm_se:.5f} V/V ({20*np.log10(abs(Acm_se)):.2f} dB) | CMRR_SE = {CMRR_se_db:.2f} dB")
print(f"ICMR       = [{Vicm_min:.3f} V, {Vicm_max:.3f} V] (Width = {Vicm_max-Vicm_min:.3f} V)")

# 2. Sweep Differential: Kurva Current Steering & Offset (dVTH = 10 mV)
def diff_steering(vid, dVth=0.0, dRD_frac=0.0):
    vid_eff = vid - dVth
    vid_max = np.sqrt(2) * Vov
    dId = np.where(
        np.abs(vid_eff) < vid_max,
        0.5 * beta * vid_eff * np.sqrt(np.maximum(0, 4*ISS/beta - vid_eff**2)),
        np.sign(vid_eff) * ISS
    )
    Id1 = 0.5 * (ISS + dId)
    Id2 = 0.5 * (ISS - dId)
    RD1 = RD * (1 + dRD_frac / 2)
    RD2 = RD * (1 - dRD_frac / 2)
    Vo1 = VDD - Id1 * RD1
    Vo2 = VDD - Id2 * RD2
    return Id1, Id2, Vo1 - Vo2

vid_sw = np.linspace(-0.25, 0.25, 1001)
Id1_nom, Id2_nom, Vod_nom = diff_steering(vid_sw)
Id1_mis, Id2_mis, Vod_mis = diff_steering(vid_sw, dVth=10e-3, dRD_frac=0.02)

# Ekstraksi Input-Referred Offset (titik saat Vod = 0)
Vos_ext = np.interp(0.0, Vod_mis[::-1], vid_sw[::-1])
print(f"\n=== MISMATCH (dVTH=10mV, dRD=2%) ===")
print(f"Input-referred offset Vos = {Vos_ext*1e3:.2f} mV (Prediksi tangan: 11.00 mV)")
Acm_dm = (RD * 0.02) / (1/gm + 2 * RSS)
print(f"CMRR_diff (dRD=2%)        = {20*np.log10(abs(Adm / Acm_dm)):.2f} dB")

# 3. Sweep Common-Mode (ICMR & Tail Compliance)
vicm_sw = np.linspace(0.4, 1.8, 701)
# Model sederhana efek batas ICMR pada gm_eff & tail current
Vs_sw = np.maximum(0, vicm_sw - Vgs)
# Tail masuk trioda jika Vs < Vov_tail
Iss_eff = np.where(Vs_sw >= Vov_tail,
                   ISS * (1 + (Vs_sw - Vov_tail) / (RSS * ISS)),
                   ISS * (2*(Vs_sw/Vov_tail) - (Vs_sw/Vov_tail)**2))
Vd_sw = VDD - 0.5 * Iss_eff * RD
Vds_sw = Vd_sw - Vs_sw
# Gain turun jika tail mati (bawah) atau M1/M2 masuk trioda (Vds < Vov)
gm_eff = np.sqrt(beta * np.maximum(Iss_eff, 0))
gm_eff = np.where(Vds_sw < Vov, gm_eff * np.maximum(Vds_sw / Vov, 0), gm_eff)
Adm_icmr = gm_eff * Reff

# Plot 3 Panel Wajib
fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(14, 4))

ax1.plot(vid_sw*1e3, Id1_nom*1e6, 'b', lw=2, label='ID1 (Nom)')
ax1.plot(vid_sw*1e3, Id2_nom*1e6, 'r', lw=2, label='ID2 (Nom)')
ax1.axvline(np.sqrt(2)*Vov*1e3, color='k', ls=':', label='±√2·Vov (±141 mV)')
ax1.axvline(-np.sqrt(2)*Vov*1e3, color='k', ls=':')
ax1.set(xlabel='vid (mV)', ylabel='Current (uA)', title='Kurva Current Steering')
ax1.grid(True, alpha=0.4); ax1.legend()

ax2.plot(vid_sw*1e3, Vod_nom, 'b', lw=2, label='Nominal (Vos=0)')
ax2.plot(vid_sw*1e3, Vod_mis, 'm--', lw=2, label=f'Mismatch (Vos={Vos_ext*1e3:.1f} mV)')
ax2.axhline(0, color='k', lw=0.8); ax2.axvline(0, color='k', lw=0.8)
ax2.set(xlabel='vid (mV)', ylabel='Vod = Vo1 - Vo2 (V)', title='Transfer Diferensial & Offset')
ax2.grid(True, alpha=0.4); ax2.legend()

ax3.plot(vicm_sw, Adm_icmr, 'g', lw=2, label='|Adm| vs Vicm')
ax3.axvline(Vicm_min, color='r', ls='--', label=f'ICMR_min={Vicm_min:.2f}V')
ax3.axvline(Vicm_max, color='r', ls='--', label=f'ICMR_max={Vicm_max:.2f}V')
ax3.set(xlabel='Vicm (V)', ylabel='|Adm| (V/V)', title='Sweep Common-Mode (ICMR)')
ax3.grid(True, alpha=0.4); ax3.legend()

plt.tight_layout()
plt.savefig('ch04_diff_pair_sweeps.png', dpi=150)