# GERALDO-D01 — Analog Signal Chain (Bab 0–6)

Repository bukti pengerjaan individual **WBS ID: `GERALDO-D01`** (Hari 01) untuk track *Analog Designer — From Analog Gate to Silicon* (CH00–CH06).

- **Owner:** Geraldo (`gvalentino99`)
- **Repository:** https://github.com/gvalentino99/GERALDO-D01
- **Manifest WBS:** [`evidence/geraldo/day-01/manifest.json`](evidence/geraldo/day-01/manifest.json)

---

## Indeks Latihan CH00–CH06

| Bab | Topik Utama | Python (View B) | SPICE Netlist (View C) | Raw Log (`ngspice`) | Plot Sweep (`.png`) | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **CH00** | Port, Loading, Thevenin/Norton, Settling, Edge Ringing | *(di folder `CH00/`)* | `CH00/ch00_012_verify.cir` | `CH00/ch00_012_ngspice.log` | `CH00/ch00_08_sweep_rs.png` | `PARTIAL` (cek `.docx`) |
| **CH01** | Gain Primitive (CS NMOS), gm, ro, Headroom, 3 Faults | `CH01/ch01_challenge_sweeps.py` | `CH01/ch01_design_challenge.cir` | `CH01/ch01_ngspice.log` | `CH01/ch01_challenge_sweeps.png` | `PARTIAL` (log `FAIL` & `.docx` OPEN) |
| **CH02** | Bias Backbone, Beta-Multiplier, Mirror Compliance, Startup | `CH02/ch02_bias_sweeps.py` | `CH02/ch02_beta_multiplier.cir` | `CH02/ch02_ngspice_interactive.log`, `CH02/ch02_run.log` | `CH02/ch02_bias_sweeps.png` | `PARTIAL` (cek `.docx`) |
| **CH03** | Three Topologies (CS, SF, CG), Degeneration, Port Selection | `CH03/ch03_three_topologies.py` | `OPEN` (`.cir` belum terindeks) | `CH03/ch03_run.log`, `CH03/ch03_output_preview.log` | `CH03/ch03_three_topologies.png` | `OPEN` (`.cir` & `.docx`) |
| **CH04** | Differential Pair, Current Steering, ICMR, CMRR, Offset | `CH04/ch04_design_challenge.py` | `CH04/ch04_verify.cir` | `CH04/ch04_ngspice.log` | `CH04/ch04_design_challenge.png` | `PARTIAL` (cek `.docx`) |
| **CH05** | Active Loads, Mirror-Loaded Diff Pair, Cascode, `GAIN_READY` | `CH05/ch05_gain_closure.py` | `CH05/ch05_mirror_diff.cir` | `CH05/ch05_run_part1.log`, `CH05/ch05_run_part2.log` | `CH05/ch05_sweeps.png` | `PARTIAL` (cek `.docx`) |
| **CH06** | Sensor-to-ADC AFE Chain, Error Budget, Interstage Loading | `CH06/ch06_afe_chain.py` | `OPEN` | `OPEN` | `OPEN` | `OPEN` (SPICE/log/plot & `.docx`) |

---

## Panduan Replay (Ubuntu / Linux)

Pastikan `python3` (`numpy`, `matplotlib`) dan `ngspice` sudah terpasang.

```bash
# 1. Replay skrip Python (View B)
python3 CH01/ch01_challenge_sweeps.py
python3 CH02/ch02_bias_sweeps.py
python3 CH03/ch03_three_topologies.py
python3 CH04/ch04_design_challenge.py
python3 CH05/ch05_gain_closure.py
python3 CH06/ch06_afe_chain.py

# 2. Replay simulasi SPICE (View C)
ngspice -b CH00/ch00_012_verify.cir -o CH00/ch00_012_ngspice.log
ngspice -b CH01/ch01_design_challenge.cir -o CH01/ch01_ngspice.log
ngspice -b CH02/ch02_beta_multiplier.cir -o CH02/ch02_run.log
ngspice -b CH04/ch04_verify.cir -o CH04/ch04_ngspice.log
ngspice -b CH05/ch05_mirror_diff.cir -o CH05/ch05_run_part1.log
```

## Item Berstatus `OPEN`

Sesuai aturan WBS R4, item yang belum selesai atau belum masuk repo dicatat eksplisit sebagai `OPEN` di `evidence/geraldo/day-01/manifest.json`:
1. Netlist SPICE (`.cir`), raw log `ngspice`, dan plot `.png` untuk `CH06`.
2. File netlist SPICE (`.cir`) untuk `CH03`.
3. Raw log simulasi kondisi `FAIL` sebelum perbaikan untuk beberapa skenario fault.
4. Dokumen laporan Word (`.docx`) per bab (`CH00`–`CH06`) jika belum diunggah ke masing-masing folder.
