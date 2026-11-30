# Graph Signal Processing & Closed-Loop Feedback Control for Multi-Agent LLM Debates

## Project Overview
This repository contains the implementation, simulation suite, experimental metrics, and presentation slides for our **Signal Processing for AI/ML** project.

Building on the foundational Ising / mean-field formulation of biased consensus in multi-agent Large Language Model (LLM) debates (*vaccaro2026llm* / `"Research Paper/2603.22284v1.pdf"`), this project reformulates multi-agent LLM interaction as a **Spatio-Temporal Graph Signal Processing (GSP)** and **Closed-Loop Non-Linear Feedback Control** system.

### Key Contributions
1. **Closed-Loop IIR Transfer Function & Jury Stability Analysis**: Maps mean-field peer conformity ($\lambda$), graph density ($\rho$), and sampling temperature ($T$) to a discrete-time closed-loop pole $z_p = \frac{\lambda \rho N}{T}$, demonstrating how consensus lock-in occurs when $|z_p| \ge 1$ crosses the unit circle.
2. **1-Bit Quantizer Dithering & NL-ARX System Identification**: Models stochastic LLM token generation as a dithering signal applied to a 1-bit saturating quantizer ($\tanh$), and estimates intrinsic DC bias ($h_0$), peer conformity ($\lambda$), and noise variance ($\sigma^2$) across 11 major LLMs via Non-Linear AutoRegressive with Exogenous input (NL-ARX) identification.
3. **Graph Fourier Transform (GFT) & Spectral Topology Design**: Evaluates consensus across Complete, Erdős–Rényi, Ring, Small-World, Scale-Free, and Modular Stochastic Block Model (SBM) topologies by analyzing energy concentration in the DC graph Laplacian mode ($\hat{x}_0$) vs. high-pass AC diversity modes.
4. **Temporal IIR Memory & High-Pass PID Feedback Control**: Introduces exponential moving average (EMA) temporal filtering ($\alpha$) combined with derivative damping ($K_d$) to suppress fast DC cascade lock-in and maintain multi-modal deliberation.
5. **Dynamic Dithering Schedules & Stochastic Resonance**: Optimizes time-varying temperature schedules (cosine annealing, cyclic pulse dithering) to maximize Signal-to-Bias-plus-Noise Ratio (SBNR).
6. **Closed-Loop Wiener Bias Equalizer**: Combines active pre-emphasis DC bias subtraction with minimum-variance Wiener optimal agent weighting ($w_i^*$) to significantly reduce portfolio and evaluator biases while improving benchmark accuracy.

---

## Repository Structure
```text
.
├── Research Paper/
│   └── 2603.22284v1.pdf                                      # Reference baseline paper
├── src/
│   ├── sp_debate_engine.py                                   # Core GSP, Fokker-Planck, NL-ARX, PID & Wiener engine
│   ├── sp_plotting.py                                        # Custom high-resolution visualization & canvas engine
│   └── run_experiments.py                                    # Main driver script running all 6 experiments
├── results/
│   ├── experiment_metrics.json                               # Quantitative outputs & summary metrics from all experiments
│   └── figures/
│       ├── fig1_baseline_phase_and_poles.png                 # Exp 1: Fokker-Planck vs. Empirical Phase & IIR Pole z_p
│       ├── fig2_dithering_and_nlarx.png                      # Exp 2: 1-Bit Quantizer Dithering & NL-ARX Parameter Fit
│       ├── fig3_gsp_spectral_topologies.png                  # Exp 3: GFT Energy Spectrum across Graph Topologies
│       ├── fig4_temporal_iir_pid_control.png                 # Exp 4: Temporal IIR Memory & High-Pass PID Damping
│       ├── fig5_dithering_schedules_sbnr.png                 # Exp 5: Dynamic Dithering Schedules & SBNR Curve
│       └── fig6_wiener_realworld_benchmarks.png              # Exp 6: Closed-Loop Wiener Equalizer & Benchmark Gains
├── Signal_Processing_LLM_Biased_Consensus_Presentation.pptx  # Final project presentation slides
└── README.md
```

---

## Prerequisites

- **Python**: 3.9+ (tested with Python 3.11+)
- **Required Python Libraries**:
  - `numpy` (numerical linear algebra, GFT eigendecomposition, Fokker-Planck integration)
  - `networkx` (graph topology generation: Complete, Erdős–Rényi, Watts-Strogatz, Barabási-Albert, SBM)
  - `Pillow` (`PIL` — used by `src/sp_plotting.py` to render publication-grade figures)

---

## How to Run the Project

### 1. Set Up a Virtual Environment (Recommended)
From the project root directory:
```bash
python3 -m venv venv
source venv/bin/activate        # On macOS / Linux
# .\venv\Scripts\activate       # On Windows
```

### 2. Install Dependencies
```bash
pip install numpy networkx Pillow
```

### 3. Run the Full Experimental Suite
Execute the main experiment runner from the root directory:
```bash
python3 src/run_experiments.py
```

Running this command sequentially executes all 6 signal processing experiments:
1. **`[1/6] Baseline Phase Diagrams & IIR Pole Trajectory`** → Generates `results/figures/fig1_baseline_phase_and_poles.png`
2. **`[2/6] 1-Bit Quantizer Dithering & NL-ARX System ID`** → Generates `results/figures/fig2_dithering_and_nlarx.png`
3. **`[3/6] GSP Spectral Topologies & GFT Energy Analysis`** → Generates `results/figures/fig3_gsp_spectral_topologies.png`
4. **`[4/6] Temporal IIR & High-Pass PID Feedback Control`** → Generates `results/figures/fig4_temporal_iir_pid_control.png`
5. **`[5/6] Dynamic Dithering Schedules & Stochastic Resonance SBNR`** → Generates `results/figures/fig5_dithering_schedules_sbnr.png`
6. **`[6/6] Closed-Loop Wiener Equalizer & Real-World Benchmarks`** → Generates `results/figures/fig6_wiener_realworld_benchmarks.png`

All quantitative metrics (critical temperatures, NL-ARX $R^2$ scores, GFT DC energy ratios, SBNR peaks, and Wiener benchmark accuracies) are automatically exported to [`results/experiment_metrics.json`](file:///Users/aaronjasonbaptist/Documents/IIT%20Kharagpur/Academic/Semester%205/Signal%20Processing%20for%20AI:ML/Project/results/experiment_metrics.json).

---

## Authors
- **Katta Srishwan** (24AI10030)
- **Konchada Harshith Subudhi** (24AI10032)
- **Aaron Jason Baptist** (24AI10015)
