#!/usr/bin/env python
# densities.py
#
# Main driver script for generating grid-based quantities:
#   - spin densities (ρ_α, ρ_β)
#   - density gradients (∇ρ terms, used in GGA functionals)
#   - kinetic energy densities (τ, used in MGGA functionals)
#   - exact-exchange (EXX) energy densities
#   - MP2 opposite-spin and same-spin energy densities
#
# Uses **batched UMP2** evaluation to avoid memory issues
# on large integration grids.
#
# Original author: Szymon Śmiga (szsmiga@fizyka.umk.pl)
# Modifications: Nora Kovacs (kovacs@tu-berlin.de)

import os, argparse
import basis_set_exchange as bse   # external lib for basis management
import numpy as np
import matplotlib.pyplot as plt
from pyscf import gto, dft, scf
from pyscf.dft import numint       # numerical integration utilities
from pyscf.mp import mp2
from pyscf.mp.ump2 import UMP2
# from pyscf.dft import gl2        # optional: GL2 reference for checks

# Import our **local helper functions** from local.py:
#   - exx_den_spin(): exchange density on grid
#   - mp2_den_batched(): MP2 densities in memory-friendly batches
from local import exx_den_spin, mp2_den_batched


# =====================================================================
# 0. Command-line arguments
# =====================================================================
# Allow user to set batch size for MP2 density evaluation at runtime.
# Example usage:
#   python3 densities.py --batch 2000
# This controls how many grid points are processed per loop.
parser = argparse.ArgumentParser(
        description="Compute densities with memory-frugal batched UMP2.")
parser.add_argument('--batch', type=int, default=10_000,
                    help='grid points per MP2 batch (default: 10000)')
args = parser.parse_args()
BATCH = args.batch


# =====================================================================
# 1. Build molecule (example system: B₂ dimer)
# =====================================================================
# The system can be swapped for any molecule of interest.
# Here: linear B₂ with 2 unpaired electrons (spin=2).
mol = gto.M(
    verbose = 0,   # quiet output
    charge = 0,
    spin   = 2,    # multiplicity = 2S+1 → triplet (S=1)
    atom   = '''
B 0.00000000 0.00000000  0.79377700
B 0.00000000 0.00000000 -0.79377700
    ''',
    basis  = 'def2-qzvp'  # large QZVP basis set
)


# =====================================================================
# 2. DFT mean-field calculation
# =====================================================================
# Perform a UKS calculation with custom XC functional:
#   60% exact exchange (HF) + 40% PBE exchange, plus PBE correlation.
mf = dft.UKS(mol)
mf.xc = '.60*HF + .40*PBE, PBE'
mf.grids.level = 1    # grid level (controls accuracy vs. cost)
mf.kernel()           # SCF run

# Store grid coordinates & weights
coords, weights = mf.grids.coords, mf.grids.weights

# AO values with first derivatives (needed for GGA)
ao1 = numint.eval_ao(mol, coords, deriv=1)


# =====================================================================
# 3. Spin densities, gradients, and kinetic-energy densities
# =====================================================================
# Build α and β one-particle density matrices
dm_a, dm_b = mf.make_rdm1()

# Compute spin densities + gradients (x, y, z) for GGA
rho_a_gga = numint.eval_rho(mol, ao1, dm_a, xctype='GGA')
rho_b_gga = numint.eval_rho(mol, ao1, dm_b, xctype='GGA')

rho_a, grad_a = rho_a_gga[0], rho_a_gga[1:4]   # density and gradient
rho_b, grad_b = rho_b_gga[0], rho_b_gga[1:4]

# Gradient contractions for use in GGA correlation terms
gaa = np.sum(grad_a * grad_a, axis=0)   # |∇ρ_α|²
gbb = np.sum(grad_b * grad_b, axis=0)   # |∇ρ_β|²
gab = np.sum(grad_a * grad_b, axis=0)   # ∇ρ_α · ∇ρ_β

# For MGGA: need second derivatives → kinetic energy density τ
ao2 = numint.eval_ao(mol, coords, deriv=2)
tau_a_mgga = numint.eval_rho(mol, ao2, dm_a, xctype='MGGA')[-1]
tau_b_mgga = numint.eval_rho(mol, ao2, dm_b, xctype='MGGA')[-1]

# Save spin-resolved densities to file
with open('density_spin.txt', 'w') as f:
    f.write('# rho_a  rho_b  g_aa  g_bb  g_ab  tau_a_mgga  tau_b_mgga\n')
    for ra, rb, g1, g2, g3, ta, tb in zip(
            rho_a, rho_b, gaa, gbb, gab, tau_a_mgga, tau_b_mgga):
        f.write(f"{ra:12.6e} {rb:12.6e} {g1:12.6e} {g2:12.6e} "
                f"{g3:12.6e} {ta:12.6e} {tb:12.6e}\n")
print("Written density_spin.txt")


# =====================================================================
# 4. Exact-exchange energy densities (spin-resolved)
# =====================================================================
# Use helper function exx_den_spin() from local.py
exx_a = exx_den_spin(mol, mf, coords, spin=0)   # α-channel
exx_b = exx_den_spin(mol, mf, coords, spin=1)   # β-channel


# =====================================================================
# 5. Batched MP2 energy densities
# =====================================================================
# Strategy: we use converged PBE0 orbitals as input for GL2@PBE0.
# This triggers the unrestricted branch of mp2_den_batched().
mf_gl2 = mf
mf_gl2.mo_coeff  = np.asarray(mf_gl2.mo_coeff)   # shape (2, nao, nmo)
mf_gl2.mo_energy = np.asarray(mf_gl2.mo_energy)  # shape (2, nmo)
mf_gl2.mo_occ    = np.asarray(mf_gl2.mo_occ)     # shape (2, nmo)

# Run batched MP2 density evaluation
mp2_os, mp2_ss = mp2_den_batched(mol, mf_gl2, coords, batch_size=BATCH)

# --- DEBUG block: integrate each batch to monitor stability ---
total_pts    = len(weights)
sum_w        = weights.sum()
E_batches_os = []
E_batches_ss = []
print(f"[DEBUG] total grid points = {total_pts}, sum(weights) = {sum_w:.6f}")

for start in range(0, total_pts, BATCH):
    end = min(start + BATCH, total_pts)
    w = weights[start:end]
    e_os = np.dot(mp2_os[start:end], w)
    e_ss = np.dot(mp2_ss[start:end], w)
    E_batches_os.append(e_os)
    E_batches_ss.append(e_ss)
    print(f"[DEBUG] batch {start:5d}:{end:5d} → "
          f"E_os = {e_os:+.8e}  E_ss = {e_ss:+.8e}")

sum_os = sum(E_batches_os)
sum_ss = sum(E_batches_ss)
print(f"[DEBUG] sum(E_os) = {sum_os:.12f}  sum(E_ss) = {sum_ss:.12f}")
print(f"[DEBUG] total integrated E = {(sum_os+sum_ss):.12f}")

# Integrated MP2 energy from density
E_mp2_int = sum_os + sum_ss
print(f"Integrated MP2 energy density: {E_mp2_int:.12f}")

# Save EXX and MP2 densities to file
with open('density_exx_mp2.txt', 'w') as f:
    f.write('# exx_a  exx_b  mp2_opp  mp2_par\n')
    for xa, xb, mo, mp in zip(exx_a, exx_b, mp2_os, mp2_ss):
        f.write(f"{xa:12.6e} {xb:12.6e} {mo:12.6e} {mp:12.6e}\n")
print("Written density_exx_mp2.txt")


# =====================================================================
# 6. Save grid weights (needed for post-processing integrations)
# =====================================================================
with open('grid_weights.txt', 'w') as f:
    for w in weights:
        f.write(f"{w:12.6e}\n")
print("Written grid_weights.txt")


# =====================================================================
# 7. XC energy decomposition (check consistency with SCF total energy)
# =====================================================================
# HF exchange energy (from EXX density)
E_x_HF = 0.5 * np.dot(exx_a + exx_b, weights)

# Build full spin densities for XC evaluation
ngrids = coords.shape[0]
rho_xc = np.zeros((2, 4, ngrids))
rho_xc[0, 0], rho_xc[0, 1:4] = rho_a, grad_a
rho_xc[1, 0], rho_xc[1, 1:4] = rho_b, grad_b

ni = numint.NumInt()
eps_x = ni.eval_xc('GGA_X_PBE', rho_xc, spin=1, deriv=0)[0]
eps_c = ni.eval_xc('GGA_C_PBE', rho_xc, spin=1, deriv=0)[0]
rho_tot = rho_a + rho_b

E_x_PBE = np.dot(eps_x * rho_tot, weights)
E_c_PBE = np.dot(eps_c * rho_tot, weights)

# Rebuild total XC energy consistent with PBE0 definition
E_xc_total = 0.60 * E_x_HF + 0.40 * E_x_PBE + E_c_PBE

# Compare with SCF total energy
E_tot  = mf.e_tot
E_rest = E_tot - E_xc_total

# Write to file
with open('energies.txt', 'w') as f:
    f.write('#  E_tot              E_xc(PBE0)         E_tot_minus_E_xc\n')
    f.write(f'{E_tot:20.12f}  {E_xc_total:20.12f}  {E_rest:20.12f}\n')
print("Written energies.txt")


# =====================================================================
# 8. 1-D line profiles (visualization along z-axis)
# =====================================================================
# Generate points along z-axis for plotting
coords_plot = np.array([(0., 0., z) for z in np.linspace(-10, 10, 1501)])

# Evaluate EXX densities
exx_a_p = exx_den_spin(mol, mf, coords_plot, spin=0)
exx_b_p = exx_den_spin(mol, mf, coords_plot, spin=1)
exx_p   = 0.5 * (exx_a_p + exx_b_p)

# Evaluate MP2 densities
mp2_os_p, mp2_ss_p = mp2_den_batched(mol, mf_gl2, coords_plot, batch_size=BATCH)
mp2_tot_p = mp2_os_p + mp2_ss_p

# Normalize by total density along the line
ao_ld = numint.eval_ao(mol, coords_plot, deriv=0)
if ao_ld.ndim == 3:   # PySCF >= 2.0 returns (deriv+1, nao, ngrids)
    ao_ld = ao_ld[0]
rho_ld = numint.eval_rho(mol, ao_ld, dm_a + dm_b, xctype='LDA')[0]

# --- Save EXX profile ---
plt.figure(figsize=(4, 3))
plt.plot(coords_plot[:, 2], exx_p / rho_ld, label='EXX')
plt.xlabel('z [Bohr]'); plt.ylabel('exx(z)')
plt.xlim(-10, 10); plt.legend(); plt.tight_layout()
plt.savefig('exx.pdf')
print("Saved exx.pdf")

# --- Save MP2 profile ---
plt.figure(figsize=(4, 3))
plt.plot(coords_plot[:, 2], mp2_os_p / rho_ld, label='MP2 OS')
plt.plot(coords_plot[:, 2], mp2_ss_p / rho_ld, label='MP2 SS')
plt.plot(coords_plot[:, 2], mp2_tot_p / rho_ld, label='MP2 total')
plt.xlabel('z [Bohr]'); plt.ylabel('mp2(z)')
plt.xlim(-10, 10); plt.legend(); plt.tight_layout()
plt.savefig('mp2.pdf')
print("Saved mp2.pdf")
