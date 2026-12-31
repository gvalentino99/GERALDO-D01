import numpy as np

# === PARAMETER KONTRAK AFE SMART-METER LV (ALOKASI B) ===
vd_pk = 20e-3
Rs, Rin1, Rout1, A1 = 2e3, 1e6, 5e3, 5.0
Rin2, Rout2, A2     = 500e3, 10e3, 5.0
Rin3, Rout3, A3     = 1e6, 300.0, 1.0
Ron, Csamp, t_acq   = 200.0, 20e-12, 500e-9

# 1. Cascaded Loading & Delivered Signal
L1 = Rin1 / (Rs + Rin1)
L2 = Rin2 / (Rout1 + Rin2)
L3 = Rin3 / (Rout2 + Rin3)
Av_tot = L1 * A1 * L2 * A2 * L3 * A3
v_adc_pk = vd_pk * Av_tot
load_err_pct = (1 - Av_tot / (A1 * A2 * A3)) * 100

# 2. Dynamic ADC Acquisition
tau_nom = (Rout3 + Ron) * Csamp
eps_nom = np.exp(-t_acq / tau_nom) * 100  # dalam %

print(f"Av_total (loaded) : {Av_tot:.4f} V/V (Loading error: {load_err_pct:.2f}%)")
print(f"v_ADC_pk          : {v_adc_pk:.4f} V")
print(f"tau_nom           : {tau_nom*1e9:.2f} ns | Settling err @500ns: {eps_nom:.3e}%")

# 3. Sweep Failure 6C: Rout3 dari 100 Ohm s.d. 10 kOhm
Rout_sweep = np.array([300, 1000, 3419, 5000, 10000])
for r in Rout_sweep:
    tau = (r + Ron) * Csamp
    err = np.exp(-t_acq / tau) * 100
    status = "PASS" if err <= 0.1 else "FAIL"
    print(f"Rout={r:5.0f} Ohm -> tau={tau*1e9:6.1f} ns | eps={err:7.3f}% [{status}]")