import numpy as np
import matplotlib.pyplot as plt

# === PARAMETER MODEL-ASSUMED ===
VDD = 1.8
VTH = 0.5
KP = 200e-6      # A/V^2
LAM = 0.05       # 1/V
VOV = 0.15       # V

# 1. KONTRAK 1: CS Stage (ID=100uA, RD=10k)
ID_cs = 100e-6
RD_cs = 10e3
gm_cs = 2 * ID_cs / VOV          # 1.333 mS
ro_cs = 1 / (LAM * ID_cs)        # 200 kOhm
Rout_cs_unloaded = (RD_cs * ro_cs) / (RD_cs + ro_cs)

RL_sw = np.logspace(2.5, 5.5, 200)
Rout_eff_sw = 1 / (1/Rout_cs_unloaded + 1/RL_sw)
Av_cs_sw = gm_cs * Rout_eff_sw

# 2. KONTRAK 2: Source Follower (ID=200uA, RL=5k)
ID_sf = 200e-6
gm_sf = 2 * ID_sf / VOV          # 2.667 mS
gmRL_sw = np.logspace(-1, 2, 200)
Av_sf_sw = gmRL_sw / (1 + gmRL_sw)

# 3. KONTRAK 3: Common-Gate (ID=150uA, RD=6k)
gm_cg_sw = np.linspace(0.3e-3, 3.0e-3, 200)
Zin_cg_sw = 1 / gm_cg_sw
Vin_cg_10uA = 10e-6 * Zin_cg_sw  # Tegangan node input untuk i_in = 10 uA

# 4. FAILURE 3C: Degeneration Trade-off pada CS (ID tetap 100uA)
Rdeg_sw = np.linspace(0, 6000, 200)
gm_eff_sw = gm_cs / (1 + gm_cs * Rdeg_sw)
Av_deg_sw = gm_eff_sw * Rout_cs_unloaded
Vds_q_sw = (VDD - ID_cs * RD_cs) - ID_cs * Rdeg_sw
Headroom_margin_sw = Vds_q_sw - VOV

# === CETAK VERIFIKASI NUMERIK ===
print("=== VERIFIKASI NOMINAL & CONTROLLED FAILURES (CH03) ===")
print(f"[Kontrak 1 - CS] Unloaded |Av| = {gm_cs*Rout_cs_unloaded:.2f} V/V | Rout = {Rout_cs_unloaded/1e3:.2f} kOhm")
Av_3A = gm_cs * (1 / (1/Rout_cs_unloaded + 1/5e3))
print(f"  -> Failure 3A (RL=5k langsung): |Av| = {Av_3A:.2f} V/V (FAIL < 10)")

Av_sf_nom = (gm_sf * 5e3) / (1 + gm_sf * 5e3)
print(f"[Kontrak 2 - SF] gm = {gm_sf*1e3:.2f} mS | Zout = {1/gm_sf:.1f} Ohm | Av(5k) = +{Av_sf_nom:.3f} V/V")
print(f"  -> Repair 3A (CS + SF -> 5k): |Av_tot| = {gm_cs*Rout_cs_unloaded*Av_sf_nom:.2f} V/V (PASS)")

gm_cg_nom = 2.0e-3
Zin_cg_nom = 1 / gm_cg_nom
print(f"[Kontrak 3 - CG] gm = {gm_cg_nom*1e3:.1f} mS | Zin = {Zin_cg_nom:.0f} Ohm | Vin(10uA) = {10e-6*Zin_cg_nom*1e3:.1f} mV (PASS <= 10mV)")
att_3B = Zin_cg_nom / (20e3 + Zin_cg_nom)
print(f"  -> Failure 3B (Sensor 20k -> CG): Fraksi Vin = {att_3B*100:.2f}% | Gain Total = {att_3B*(gm_cg_nom*5.74e3):.3f} V/V (FAIL)")

# === PLOT 4 PANEL ===
fig, axs = plt.subplots(2, 2, figsize=(11, 8))

axs[0,0].semilogx(RL_sw/1e3, Av_cs_sw, 'b', lw=2)
axs[0,0].axhline(10, color='r', ls='--', label='Target |Av| >= 10')
axs[0,0].axvline(5, color='orange', ls=':', label='Fault 3A (RL=5k)')
axs[0,0].set(xlabel='RL (kOhm)', ylabel='|Av| (V/V)', title='1. CS Loaded Gain vs RL')
axs[0,0].grid(True, alpha=0.4); axs[0,0].legend()

axs[0,1].semilogx(gmRL_sw, Av_sf_sw, 'g', lw=2)
axs[0,1].scatter([gm_sf*5e3], [Av_sf_nom], color='k', zorder=5, label=f'Desain (Av={Av_sf_nom:.2f})')
axs[0,1].set(xlabel='gm * RL', ylabel='Av (V/V)', title='2. Source Follower Gain vs gm*RL')
axs[0,1].grid(True, alpha=0.4); axs[0,1].legend()

axs[1,0].plot(gm_cg_sw*1e3, Vin_cg_10uA*1e3, 'm', lw=2)
axs[1,0].axhline(10, color='r', ls='--', label='Batas 10 mV')
axs[1,0].scatter([2.0], [5.0], color='k', zorder=5, label='Desain (gm=2mS, 5mV)')
axs[1,0].set(xlabel='gm (mS)', ylabel='Vin_pk pada 10 uA (mV)', title='3. CG Input Motion vs gm')
axs[1,0].grid(True, alpha=0.4); axs[1,0].legend()

ax_r = axs[1,1].twinx()
l1 = axs[1,1].plot(Rdeg_sw/1e3, Av_deg_sw, 'b', lw=2, label='|Av| (V/V)')
l2 = ax_r.plot(Rdeg_sw/1e3, Headroom_margin_sw, 'r--', lw=2, label='Margin VDS-VOV (V)')
axs[1,1].axvline(5.0, color='k', ls=':', label='Fault 3C (Rdeg=5k)')
axs[1,1].set(xlabel='R_deg (kOhm)', ylabel='|Av| (V/V)', title='4. Degeneration: Gain vs Headroom')
ax_r.set_ylabel('Headroom Margin (V)', color='r')
axs[1,1].grid(True, alpha=0.4)
lines = l1 + l2
axs[1,1].legend(lines, [l.get_label() for l in lines], loc='upper right')

plt.tight_layout()
plt.savefig('ch03_three_topologies.png', dpi=150)
print("Plot tersimpan: ch03_three_topologies.png")