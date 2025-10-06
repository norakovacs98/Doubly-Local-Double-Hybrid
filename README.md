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

---


## 💬 Acknowledgements

Some scripts and comments were refined with the assistance of **ChatGPT** to improve clarity and readability.



