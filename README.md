# Doubly-Local-Double-Hybrid
Local Doubly Hybrid Functionals

This repository contains the full workflow for developing and testing local hybrid and doubly local double hybrid density functionals, combining physics-based densities with machine learning.

The project is structured into three main stages:

📂 Directory Structure
1. orbital_generation/

This stage uses PySCF to generate all density-derived input features needed for training:

Spin densities (ρ_α, ρ_β)

Density gradients (∇ρ terms, used in GGA functionals)

Kinetic energy densities (τ, required for MGGA-type ingredients)

Exact-exchange (EXX) densities (spin-resolved)

MP2 energy densities (opposite-spin and same-spin, via batched UMP2)

The key scripts include:

local.py – helper routines for computing EXX and MP2 densities on arbitrary grids (supports unrestricted references, batching for memory efficiency).

densities.py – driver script that runs PySCF calculations, evaluates densities, writes grid files (density_spin.txt, density_exx_mp2.txt, grid_weights.txt, energies.txt), and generates diagnostic plots (exx.pdf, mp2.pdf).

Outputs are stored per-molecule and serve as input features for training.

2. training/

Here we train local mixing functions (LMFs) that control:

The fraction of exact exchange (lmf_x)

The scaling of MP2 contributions (lmf_mp2)

We use TensorFlow to build and optimize neural networks:

Two-output networks for independent exchange and MP2 scaling

Or simplified one-output networks when the MP2 scaling is tied to the square of the exchange mixing

Training performed on subsets of GMTKN55, such as:

SLIM20 (balanced, reduced benchmark set)

W4-17, BH76, etc.

Custom callbacks save weights in formats readable by PySCF. Training logs include MAE values for each test set and diagnostic metrics per epoch.

3. evaluation/

The trained local hybrids are implemented in PySCF and benchmarked:

Functionals are tested on standard benchmark sets, e.g.:

GMTKN55

SLIM20

BH76, W4-11, S66, WATER27, etc.

Evaluation pipeline:

Modify control files for each test set

Run PySCF with trained neural network models (local hybrids, local doubly hybrids, range-separated versions, etc.)

Compute reaction energies and compare against reference data

Extract MAEs and WTMAD-2 values for comparison
