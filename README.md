# Doubly-Local-Double-Hybrid (DLDH)

This repository contains the full workflow used in our paper on **Doubly-Local Double Hybrid (DLDH)** density functionals — from orbital generation and data preparation to neural network training and final evaluation.

---

## 🧮 1. Orbital Generation

This stage prepares the molecular data and energy densities used for training and evaluation.

- **`densities.py`**  
  Controls the PySCF setup, including:
  - Molecular grids  
  - Basis sets  
  - Reference functional (typically 60% HF + 40% PBE)  

  Supports **UKS** (unrestricted) calculations and **batch-based** processing for efficiency.

- **`local.py`**  
  Computes the **exact exchange (EXX)** and **MP2 energy densities** on the numerical grid.  
  These quantities are later combined with semilocal components to build the training datasets.

---

## 🧠 2. Training

This section contains all scripts related to training the neural network–based **local mixing functions (LMFs)**.

- **`calc.py`**  
  Main driver script that runs the complete training workflow.

- **`opt/`**  
  Contains all supporting modules for training, including:
  - Data reading and preprocessing scripts  
  - Neural network setup and DFT integration  
  - Training and validation routines  
  - Benchmark/test set definitions:
    - `slim20.py`  
    - `slim16.py`  
    - `W417.py`  
    - `BH76_full.py`

---

## ⚙️ 3. Evaluation

This part performs post-SCF evaluation of the trained functionals on the benchmark test sets.

- **`densities.py`**  
  Main control script that orchestrates the evaluation by calling:
  - **`dft.py`** – applies post-SCF DFT corrections using PBE exchange and B95/B97 correlation (with chosen parameters)  
  - **`nn_lmf.py`** – loads and applies the trained neural network weights and biases for the **n-LMF**  
  - **`local.py`** – recomputes EXX and MP2 energy densities  

The final results include total energies and can be compared across different test sets and dispersion corrections.

📊 Benchmark test sets

The evaluation is performed on the following benchmark test sets, each implemented as a separate Python module:

slim20.py – SLIM20 subset of GMTKN55

slim16.py – SLIM16 subset of GMTKN55

BH76RC.py – revised BH76 reaction barrier set

MB08-165.py – MB08-165 main-group thermochemistry test set

Each test set script defines the corresponding reactions, molecules and reference energies.
---

## 🧩 4. Weights and Biases

The **`weights_and_biases/`** directory contains the trained neural network parameters (weights and biases) for all functional variants.  
Each file corresponds to a specific **functional family**, **correlation flavor**, **training dataset**, **LMF type**, and **epoch**.

---

**Naming convention:**
- **`corr`** – Correlation flavor used: `b95` (B95) or `b97` (B97)  
- **`functional`** – Functional type: `lh`, `ldh`, `dl2dh`, or `dldh`  
- **`trainset`** – Training dataset:  
  - `bw` = BH76/W4-17  
  - `20` = SLIM20 + BW  
  - `16` = SLIM16 + BW  
- **`head`** – LMF type: `exx` (exchange) or `mp2` (MP2 correlation)  
- **`epoch`** – Epoch number of the trained checkpoint  
- **`_disp`** – Indicates that **D4 dispersion** was included during training  

---

**Examples:**

- `b95_dl2dh_16_weights_epoch_exx_800`  
  → B95c, DL²DH, trained on SLIM16 + BW, **EXX** LMF, epoch 800, no dispersion  

- `b97_dldh_bw_weights_epoch_mp2_800_disp`  
  → B97c, DLDH, trained on BW, **MP2** LMF, epoch 800, with dispersion  

---

**The folder currently contains 45 files**, covering:

- Four functional families (**LH**, **LDH**, **DL²DH**, **DLDH**)  
- Two correlation flavors (**B95c**, **B97c**)  
- Three training set combinations (**BW**, **SLIM20 + BW**, **SLIM16 + BW**)  
- Both **dispersion-free** and **dispersion-included** variants  

---

## 💬 Acknowledgements

The scripts and comments were refined with the assistance of **ChatGPT** to improve clarity and readability.



