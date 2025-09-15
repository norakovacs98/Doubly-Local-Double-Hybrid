# Driver script: combines NN-based local mixing functions (LMF) with
# semilocal B95 correlation on PySCF real-space grids, producing
# total NN-local-hybrid energies for a given molecule.
# ------------------------------------------------------------------------

import argparse, pathlib, csv
import numpy as np
from pyscf import gto, dft
from pyscf.dft import numint
from local import exx_den_spin, mp2_den_batched
from nn_lmf import build as build_net, load_turbomole
import dft as b95  # Local TensorFlow implementation of B95 correlation

# ---------- CLI ----------------------------------------------------------
# Parse command line arguments (batch size for MP2 grid integration)
ap = argparse.ArgumentParser(description="NN-local-hybrid + B95 correlation on PySCF grid")
ap.add_argument('--batch', type=int, default=10_000,
                help='grid points per MP2 batch (default 10000)')
args = ap.parse_args()
BATCH = args.batch

# ---------- 1. Build the molecule ---------------------------------------
# Example system: open-shell B2 dimer in a large basis
mol = gto.M(
    verbose = 0,
    charge  = 0,
    spin    = 2,
    atom    = '''
B 0.00000000 0.00000000  0.79377700
B 0.00000000 0.00000000 -0.79377700
''',
    basis   = 'def2-qzvp',
)

# ---------- 2. Reference SCF (PBE60) ------------------------------------
# Run unrestricted Kohn–Sham calculation with 60% HF exchange
mf = dft.UKS(mol)
mf.xc = '.60*HF + .40*PBE, PBE'
mf.grids.level = 1   # low-level grid (coarse, for testing)
mf.kernel()
coords, weights = mf.grids.coords, mf.grids.weights

# ---------- 3. Compute real-space ingredients ---------------------------
# Evaluate AO basis on the grid, build spin densities & derivatives
ni = numint.NumInt()
ao1 = numint.eval_ao(mol, coords, deriv=1)
ao2 = numint.eval_ao(mol, coords, deriv=2)
dm_a, dm_b = mf.make_rdm1()

# Spin densities and gradients
rho_a_gga = numint.eval_rho(mol, ao1, dm_a, xctype='GGA')
rho_b_gga = numint.eval_rho(mol, ao1, dm_b, xctype='GGA')
rho_a, grad_a = rho_a_gga[0], rho_a_gga[1:4]
rho_b, grad_b = rho_b_gga[0], rho_b_gga[1:4]

# Gradient invariants
gaa = np.sum(grad_a * grad_a, axis=0)
gbb = np.sum(grad_b * grad_b, axis=0)
gab = np.sum(grad_a * grad_b, axis=0)

# Kinetic energy densities (τ)
tau_a = numint.eval_rho(mol, ao2, dm_a, xctype='MGGA')[-1]
tau_b = numint.eval_rho(mol, ao2, dm_b, xctype='MGGA')[-1]

# Exact-exchange densities (spin-resolved)
exx_a = 0.5 * exx_den_spin(mol, mf, coords, spin=0)
exx_b = 0.5 * exx_den_spin(mol, mf, coords, spin=1)

# MP2 densities (opposite-spin + same-spin)
mf_mp2 = mf
mf_mp2.mo_coeff  = np.asarray(mf_mp2.mo_coeff)
mf_mp2.mo_energy = np.asarray(mf_mp2.mo_energy)
mf_mp2.mo_occ    = np.asarray(mf_mp2.mo_occ)
mp2_os, mp2_ss   = mp2_den_batched(mol, mf_mp2, coords, batch_size=BATCH)
E_mp2_int        = np.dot(mp2_os + mp2_ss, weights)  # integrated MP2 diagnostic

# ---------- 4. Build & load NN local-mixing functions -------------------
# Construct NN model, load Turbomole-formatted weights
lmf_net = build_net()
load_turbomole(lmf_net, base="weights_epoch", suffix='800')

# Prepare 7 input features for the NN
features = np.vstack([rho_a, rho_b, gaa, gbb, gab, tau_a, tau_b]).T
signed_log = lambda x: np.sign(x) * np.log1p(np.abs(x))  # log-scaling trick
inp = signed_log(features)

# NN prediction → two outputs: f_x (exchange), f_mp2 (MP2)
f_x, f_mp2 = np.split(lmf_net.predict(inp, batch_size=500), 2, axis=1)
f_x   = f_x.ravel()
f_mp2 = f_mp2.ravel()

# ---------- 5. Semilocal PBE60 baseline components ----------------------
rho_tot = rho_a + rho_b

# Build spin-density object for PySCF XC evaluation
rho_xc = np.zeros((2,4,len(coords)))
rho_xc[0,0], rho_xc[0,1:4] = rho_a, grad_a
rho_xc[1,0], rho_xc[1,1:4] = rho_b, grad_b

# PBE exchange per electron
eps_x = ni.eval_xc('GGA_X_PBE', rho_xc, spin=1, deriv=0)[0]
# exact exchange per electron
eps_exx = (exx_a + exx_b) / rho_tot
# mixed 60% HF + 40% PBE
eps_x_pbe60 = 0.60 * eps_exx + 0.40 * eps_x

# PBE correlation per electron
eps_c_pbe = ni.eval_xc('GGA_C_PBE', rho_xc, spin=1, deriv=0)[0]
# baseline XC energy
eps_xc_pbe60 = eps_x_pbe60 + eps_c_pbe
E_xc_pbe60   = np.dot(eps_xc_pbe60 * rho_tot, weights)

# Energy remainder = SCF total – baseline XC
E_rest = mf.e_tot - E_xc_pbe60

# ---------- 6. B95 correlation per electron -----------------------------
# Retrieve B95 scaling parameters (defaults if missing)
scal_opp = np.array(getattr(b95, 'SCAL_OPP', [1.2291]), dtype=np.float32)
scal_ss  = np.array(getattr(b95, 'SCAL_SS',  [0.8178]), dtype=np.float32)
c_ss     = np.float32(getattr(b95, 'C_SS',     0.09544))
c_opp    = np.float32(getattr(b95, 'C_OPP',    0.004987))

# Cast inputs to float32 for TensorFlow compatibility
r_a  = rho_a.astype(np.float32)
r_b  = rho_b.astype(np.float32)
g_aa = gaa.astype(np.float32)
g_bb = gbb.astype(np.float32)
t_a  = tau_a.astype(np.float32)
t_b  = tau_b.astype(np.float32)

# Evaluate B95 correlation per volume element
eps_c_vol = b95._b95(scal_opp, scal_ss, c_ss, c_opp,
                     r_a, g_aa, r_b, g_bb,
                     t_a, t_b)

# Convert volume density → per-electron correlation energy
eps_c_b95 = np.where(rho_tot>0, eps_c_vol.numpy() / rho_tot, 0.0)

# ---------- 7. Local-hybrid blending ------------------------------------
# Exchange: blend semilocal PBE with exact exchange using NN f_x
eps_x_loc = (1 - f_x) * eps_x + f_x * eps_exx

# Correlation: blend semilocal B95 with MP2 densities using NN f_mp2
eps_c_loc = (1 - f_mp2) * eps_c_b95 + f_mp2 * (mp2_os + mp2_ss)

# Assemble full XC contribution per electron
eps_xc_loc = eps_x_loc + eps_c_loc
E_xc_loc   = np.dot(eps_xc_loc * rho_tot, weights)

# Total energy = remainder + new XC
E_tot_NN   = E_rest + E_xc_loc

# ---------- 8. Output results -------------------------------------------
print("┌── NN+B95 local-hybrid results ──────────────────")
print(f"  E_xc(NN-LH) : {E_xc_loc:20.12f}")
print(f"  E_tot(NN)   : {E_tot_NN:20.12f}")
print("└──────────────────────────────────────────────────")

# Append results to CSV (create header if not present)
out = pathlib.Path("energies_nn.csv")
if not out.exists():
    out.write_text("E_xc_NN,E_tot_NN,E_MP2_int\n")
with out.open("a", newline="") as f:
    csv.writer(f).writerow([E_xc_loc, E_tot_NN, E_mp2_int])

