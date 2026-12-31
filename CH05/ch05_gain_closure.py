import numpy as np
import matplotlib.pyplot as plt

# === PARAMETER TEACHING MODEL (MODEL-ASSUMED, Level-1) ===
VDD = 3.3
KP_n, VTH_n, LAM_n = 200e-6, 0.6, 0.05
KP_p, VTH_p, LAM_p = 100e-6, 0.6, 0.05
WL_n, WL_p = 50.0, 25.0
ID_nom = 50e-6
RL_nom, CL_nom = 400e3, 2e-12

# 1. Design Check 5.2: Sweep ID -> gm, ro, gm*ro, Vov
ID_sw = np.logspace(-5, -3.3, 200)  # 10uA - 500uA
Vov_sw = np.sqrt(2 * ID_sw / (KP_n * WL_n))
gm_sw = 2 * ID_sw / Vov_sw
ro_sw = 1.0 / (LAM_n * ID_sw)
gmro_sw = gm_sw * ro_sw

# 2. Gain & Pole vs RL (Mirror-Loaded Nominal vs Cascode)
gm_nom = 2 * ID_nom / np.sqrt(2 * ID_nom / (KP_n * WL_n))
ro_n = 1.0 / (LAM_n * ID_nom)
ro_p = 1.0 / (LAM_p * ID_nom)
Rout_nom = (ro_n * ro_p) / (ro_n + ro_p)        # 200 kOhm
Rout_cas = 45.7e6                                # ~45.7 MOhm (telescopic cascode)

RL_sw = np.logspace(4, 7, 300)                   # 10k - 10M
Reff_nom = (Rout_nom * RL_sw) / (Rout_nom + RL_sw)
Reff_cas = (Rout_cas * RL_sw) / (Rout_cas + RL_sw)
Av_nom = gm_nom * Reff_nom
Av_cas = gm_nom * Reff_cas
fp_nom = 1.0 / (2 * np.pi * Reff_nom * CL_nom)

# 3. Headroom vs Cascode Bias (Failure 5B sweep)
Vcas_n = np.linspace(0.6, 2.4, 200)
Vs_tail = 0.95
Vov_n, Vov_cas = 0.10, 0.15
Vx_node = Vcas_n - (VTH_n + Vov_cas)             # Drain M2 / Source Mc2
Vds_M2 = Vx_node - Vs_tail
Vds_Mc2 = 2.50 - Vx_node

# 4. Mismatch Sensitivity (Evidence Check 5.4 / Failure 5C)
dW_pct = np.linspace(-5, 5, 101)                 # % mismatch PMOS mirror
dI_err = ID_nom * (dW_pct / 100.0)
Vos_in_mV = (dI_err / gm_nom) * 1e3              # Input-referred offset (mV)

print(f"Nominal: gm={gm_nom*1e3:.3f} mS, Rout={Rout_nom/1e3:.1f} kOhm, Av0={gm_nom*Rout_nom:.1f}")
print(f"Loaded (RL=400k): Reff={200*400/600:.2f} kOhm, Av_L={gm_nom*(200e3*400e3/600e3):.2f}, fp={1/(2*np.pi*(133.33e3)*CL_nom)/1e3:.1f} kHz")
print(f"Min RL for Av>=100: RL_min = {(100/gm_nom)*Rout_nom/(Rout_nom - 100/gm_nom)/1e3:.1f} kOhm")

# === PLOTTING (4-Panel Evidence) ===
fig, axs = plt.subplots(2, 2, figsize=(11, 8))

axs[0,0].loglog(ID_sw*1e6, gmro_sw, 'b-', label='gm*ro (V/V)')
axs[0,0].set_title('Design Check 5.2: Intrinsic Gain vs ID')
axs[0,0].set_xlabel('ID (uA)'); axs[0,0].set_ylabel('gm*ro (V/V)')
axs[0,0].grid(True, which='both'); axs[0,0].legend()

axs[0,1].semilogx(RL_sw/1e3, 20*np.log10(Av_nom), 'b-', label='Mirror-Loaded (No Cascode)')
axs[0,1].semilogx(RL_sw/1e3, 20*np.log10(Av_cas), 'r--', label='With Cascode')
axs[0,1].axhline(40, color='k', ls=':', label='Spec 40 dB (100 V/V)')
axs[0,1].axvline(400, color='g', ls='-.', label='Nominal RL=400k')
axs[0,1].set_title('Gain vs Next-Stage Load RL (Failure 5A)')
axs[0,1].set_xlabel('RL (kOhm)'); axs[0,1].set_ylabel('|Av| (dB)')
axs[0,1].grid(True, which='both'); axs[0,1].legend(fontsize=8)

axs[1,0].plot(Vcas_n, Vds_M2, 'b-', label='Vds(M2) [min 0.10V]')
axs[1,0].plot(Vcas_n, Vds_Mc2, 'r-', label='Vds(Mc2) [min 0.15V]')
axs[1,0].axhline(0.10, color='b', ls=':'); axs[1,0].axhline(0.15, color='r', ls=':')
axs[1,0].set_title('Cascode Headroom Ledger vs Vcas_n (Failure 5B)')
axs[1,0].set_xlabel('Vcas_n (V)'); axs[1,0].set_ylabel('Vds (V)')
axs[1,0].set_ylim(-0.2, 2.0); axs[1,0].grid(True); axs[1,0].legend(fontsize=8)

axs[1,1].plot(dW_pct, Vos_in_mV, 'm-')
axs[1,1].set_title('Mirror Mismatch vs Input-Referred Offset (5C)')
axs[1,1].set_xlabel('PMOS Mirror W/L Mismatch (%)'); axs[1,1].set_ylabel('Vos_in (mV)')
axs[1,1].grid(True)

plt.tight_layout()
plt.savefig('ch05_sweeps.png', dpi=150)
plt.show()
