import numpy as np
import matplotlib.pyplot as plt

# ==========================================================
# 0.8: Evidence Triangulation - Sweep RS (100 Ohm - 20 kOhm)
# ==========================================================
C_tot_08 = 300e-12
t_acq = 1e-6
RS_sweep = np.logspace(2, np.log10(20e3), 400)
err_08 = np.exp(-t_acq / (RS_sweep * C_tot_08)) * 100
RS_max_08 = t_acq / (np.log(1000) * C_tot_08)

print(f"[0.8] RS=1k, C=300pF -> tau=300ns, err={np.exp(-t_acq/(1e3*C_tot_08))*100:.3f}%")
print(f"[0.8] PASS/FAIL boundary (0.1%): RS_max = {RS_max_08:.2f} Ohm")

plt.figure(figsize=(7, 4))
plt.loglog(RS_sweep, err_08, label='Settling Error (%) at 1 us')
plt.axhline(0.1, color='r', linestyle='--', label='0.1% Limit')
plt.axvline(RS_max_08, color='g', linestyle=':', label=f'RS_max = {RS_max_08:.1f} Ohm')
plt.xlabel('Source Resistance RS (Ohm)')
plt.ylabel('Settling Error (%)')
plt.title('CH00 0.8: Settling Error vs RS (CTOTAL = 300 pF, tACQ = 1 us)')
plt.grid(True, which='both', alpha=0.4)
plt.legend()
plt.tight_layout()
plt.savefig('ch00_08_sweep_rs.png', dpi=150)

# ==========================================================
# 0.9: Filter Design Window Verification (CF = 1.5 nF)
# ==========================================================
RS_09, RL_09, CF_09 = 2e3, 100e3, 1.5e-9
H0_09 = RL_09 / (RS_09 + RL_09)
Rth_09 = (RS_09 * RL_09) / (RS_09 + RL_09)
fc_09 = 1 / (2 * np.pi * Rth_09 * CF_09)
H_10k = H0_09 / np.sqrt(1 + (10e3 / fc_09)**2)
H_1M = H0_09 / np.sqrt(1 + (1e6 / fc_09)**2)
rej_dB = 20 * np.log10(H_10k / H_1M)
print(f"[0.9] CF=1.5nF -> fc={fc_09/1e3:.2f} kHz, |H(10k)|={H_10k:.4f}, Rej(1M/10k)={rej_dB:.2f} dB")

# ==========================================================
# 0.12: Integrative Challenge - Nominal, Fault (RSx10), Repair
# ==========================================================
RIN_12, CIN_12, LP_12 = 100e3, 200e-12, 100e-9
V_init, V_final_src = 0.2, 1.2

def eval_interface(RS, Rin_stage=RIN_12, Rout_buf=None):
    if Rout_buf is None:
        H0 = Rin_stage / (RS + Rin_stage)
        Rth = (RS * Rin_stage) / (RS + Rin_stage)
        R_damp = RS
    else:
        # Unity-gain buffer: Rin_buf = 10 MOhm, Rout_buf drives LP + CIN || RIN
        H_in = 10e6 / (RS + 10e6)
        H_out = Rin_stage / (Rout_buf + Rin_stage)
        H0 = H_in * H_out
        Rth = (Rout_buf * Rin_stage) / (Rout_buf + Rin_stage)
        R_damp = Rout_buf
    tau = Rth * CIN_12
    err_dc_pct = (1 - H0) * 100
    err_set_pct = np.exp(-t_acq / tau) * 100
    v_1us = H0 * (V_init + (V_final_src - V_init) * (1 - np.exp(-t_acq / tau)))
    zeta = R_damp / (2 * np.sqrt(LP_12 / CIN_12))
    return H0, tau, err_dc_pct, err_set_pct, v_1us, zeta

cases = [
    ("Nominal (RS=5k, Direct)", 5e3, None),
    ("Fault (RS=50k, Direct)", 50e3, None),
    ("Repaired Nominal (Buf 50 Ohm)", 5e3, 50.0),
    ("Repaired Fault (RS=50k, Buf 50 Ohm)", 50e3, 50.0),
]
print("\n[0.12] Summary Table:")
for name, rs_val, rbuf in cases:
    H0, tau, edc, eset, v1u, zeta = eval_interface(rs_val, Rout_buf=rbuf)
    status = "PASS" if (edc <= 1.0 and eset <= 0.1) else "FAIL"
    print(f"{name:36s} | tau={tau*1e9:7.2f}ns | DC_err={edc:5.2f}% | Set_err={eset:6.2f}% | V(1us)={v1u:.4f}V | zeta={zeta:5.2f} | {status}")