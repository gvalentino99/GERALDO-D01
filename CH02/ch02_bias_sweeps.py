import numpy as np
import matplotlib.pyplot as plt

# === PARAMETER TEACHING MODEL (BAB 2) ===
VDD = 3.3
IREF = 20e-6
VTH, KP, LAM = 0.6, 200e-6, 0.04
WL_unit = 5.0                  # W=10u, L=2u
VOV = np.sqrt(2 * IREF / (KP * WL_unit))  # 0.20 V
VGS_ref = VTH + VOV            # 0.80 V
VDS_ref = VGS_ref              # Diode-connected reference

def nmos_id(vgs, vds, m=1):
    """Model Level-1 NMOS: Cutoff, Triode, Saturation."""
    if vgs <= VTH:
        return 0.0
    vov = vgs - VTH
    beta = KP * WL_unit * m
    if vds < vov:  # Triode (Compliance Failure!)
        return beta * (vov * vds - 0.5 * vds**2) * (1 + LAM * vds)
    return 0.5 * beta * vov**2 * (1 + LAM * vds)

# 1. Sweep Output Voltage (VO) vs Branch Current Error (Cabang A, m=1)
vo_sw = np.linspace(0.0, 3.0, 301)
ia_ref_exact = nmos_id(VGS_ref, VDS_ref, m=1)
ia_sw = np.array([nmos_id(VGS_ref, v, m=1) for v in vo_sw])
err_pct = (ia_sw - ia_ref_exact) / ia_ref_exact * 100

# 2. Sweep Divider Stiffness vs Power (Subbab 2.1, IL = 2 uA)
R_div = np.logspace(3, 6, 200)       # R1 = R2 = 1 kOhm .. 1 MOhm
Rth_div = R_div / 2.0
dV_bias = 2e-6 * Rth_div * 1e3       # mV shift for 2 uA load
P_div = (VDD**2 / (2 * R_div)) * 1e3 # mW static power

# 3. Ringkasan Anggaran Arus & Daya
I_core = 2 * IREF
I_branches = (1 + 2 + 5) * IREF
I_startup = 6.6e-6
I_tot = I_core + I_branches + I_startup
print(f"VOV = {VOV*1e3:.1f} mV (Compliance Margin @0.25V = {(0.25-VOV)*1e3:.1f} mV)")
print(f"ro (Cabang A) = {1/(LAM*IREF)/1e6:.2f} MOhm")
print(f"Error arus @VO=0.25V: {err_pct[np.argmin(abs(vo_sw-0.25))]:.2f}% | @VO=1.80V: {err_pct[np.argmin(abs(vo_sw-1.80))]:.2f}%")
print(f"Total I_VDD = {I_tot*1e6:.1f} uA | P_Q = {VDD*I_tot*1e3:.3f} mW (Budget <= 0.700 mW)")

# Plot 2 Panel
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4))
ax1.plot(vo_sw, ia_sw*1e6, 'b', lw=2, label='I_A (uA)')
ax1.axvline(VOV, color='r', ls='--', label=f'Batas Trioda (VOV={VOV:.2f}V)')
ax1.axvline(0.25, color='g', ls=':', label='Kontrak VCOMP=0.25V')
ax1.set(xlabel='VO (V)', ylabel='I_A (uA)', title='Mirror Compliance & Channel-Length Modulation')
ax1.grid(True, alpha=0.4); ax1.legend()

ax2.loglog(P_div, dV_bias, 'm', lw=2)
ax2.axhline(10, color='r', ls='--', label='Batas Pergeseran 10 mV')
ax2.set(xlabel='Daya Statis Divider (mW)', ylabel='Shift VBIAS @ IL=2uA (mV)', title='Stiffness vs Power Trade-off')
ax2.grid(True, which='both', alpha=0.4); ax2.legend()
plt.tight_layout()
plt.savefig('ch02_bias_sweeps.png', dpi=150)