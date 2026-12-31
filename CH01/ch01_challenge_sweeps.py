import numpy as np
import matplotlib.pyplot as plt

# Parameter Model-Assumed (Selaras Subbab 1.9 & 1.11)
VDD, ID, VOV = 1.8, 50e-6, 0.10
gm = 2 * ID / VOV          # 1.0 mS
ro = 100e3                 # 100 kOhm
RD_nom, CL_nom = 20e3, 2e-12

# Sweep 1: Variasi RL/RD (5 kOhm - 50 kOhm) -> Gain vs Headroom vs Bandwidth
RD_sw = np.linspace(5e3, 35e3, 300)
Reff_sw = (RD_sw * ro) / (RD_sw + ro)
Av_sw = gm * Reff_sw
Vds_sw = VDD - ID * RD_sw
fp_rd_sw = 1 / (2 * np.pi * Reff_sw * CL_nom)

# Sweep 2: Variasi CL (0.5 pF - 20 pF) pada RD nominal -> Bandwidth
CL_sw = np.logspace(np.log10(0.5e-12), np.log10(20e-12), 300)
Reff_nom = (RD_nom * ro) / (RD_nom + ro)
fp_cl_sw = 1 / (2 * np.pi * Reff_nom * CL_sw)

print(f"Nominal: |Av|={gm*Reff_nom:.2f} (>=10), fp={1/(2*np.pi*Reff_nom*CL_nom)/1e6:.2f} MHz (>=1), Pdc={VDD*ID*1e3:.3f} mW (<=0.5)")
print(f"Batas bawah RD untuk |Av|>=10: {10e3 / (1 - 10e3/ro)/1e3:.2f} kOhm")
print(f"Batas atas RD untuk Vds>=Vov+0.2V margin: {(VDD-0.3)/ID/1e3:.1f} kOhm")
print(f"Batas atas CL untuk fp>=1 MHz: {1/(2*np.pi*Reff_nom*1e6)*1e12:.2f} pF")

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))
ax1.plot(RD_sw/1e3, Av_sw, 'b', lw=2, label='|Av| (V/V)')
ax1.axhline(10, color='r', ls='--', label='Target |Av| >= 10')
ax1.axvline(RD_nom/1e3, color='k', ls=':', label='Nominal RD=20k')
ax1.set(xlabel='RD (kOhm)', ylabel='|Av| (V/V)', title='Sweep 1: Gain vs RD (ro=100k)')
ax1.grid(True, alpha=0.4); ax1.legend()

ax2.semilogx(CL_sw*1e12, fp_cl_sw/1e6, 'g', lw=2, label='f_-3dB (MHz)')
ax2.axhline(1.0, color='r', ls='--', label='Target f_-3dB >= 1 MHz')
ax2.axvline(CL_nom*1e12, color='k', ls=':', label='Nominal CL=2pF')
ax2.set(xlabel='CL (pF)', ylabel='f_-3dB (MHz)', title='Sweep 2: Bandwidth vs CL')
ax2.grid(True, which='both', alpha=0.4); ax2.legend()
plt.tight_layout()
plt.savefig('ch01_challenge_sweeps.png', dpi=150)