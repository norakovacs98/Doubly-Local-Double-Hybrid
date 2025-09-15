# local.py
#!/usr/bin/env python
#
# Evaluate density-derived quantities (EXX, MP2, …) on an arbitrary grid.
#
# ---------------------------------------------------------------------

import numpy as np
from pyscf import ao2mo

# ---------------------------------------------------------------------
# 0. Helper: MO-transformed <ov|ov> ERIs for restricted case
# ---------------------------------------------------------------------
def mo_eri(mol, mo_energy, mo_coeff, mo_occ):
    """
    Construct <ov|ov> tensor with shape (nocc, nvir, nocc, nvir).
    Used in the restricted MP2 density expression.
    """
    no = sum(mo_occ > 0)    # number of occupied orbitals
    nv = sum(mo_occ == 0)   # number of virtual orbitals
    o  = mo_coeff[:, :no]
    v  = mo_coeff[:,  no:]
    eri_ovov = ao2mo.general(mol, (o, v, o, v)).reshape(no, nv, no, nv)
    return eri_ovov

# ---------------------------------------------------------------------
# 1. Exact-exchange density (spin-resolved for UKS)
# ---------------------------------------------------------------------
def exx_den_spin(mol, mf, coords, spin=0):
    """
    Exact-exchange energy density for spin channel α (0) or β (1) on `coords`.
    Works for UKS/RKS; for RKS just call with spin=0.
    """
    rpq      = mol.intor('int1e_grids', grids=coords)
    ao       = mol.eval_gto('GTOval', coords)

    # pick correct spin block (RKS → 2D, UKS → list of 2D)
    mo_coeff = mf.mo_coeff if mf.mo_coeff.ndim == 2 else mf.mo_coeff[spin]
    mo_occ   = mf.mo_occ   if mf.mo_occ.ndim   == 1 else mf.mo_occ[spin]
    nocc     = np.count_nonzero(mo_occ)

    occ_orb  = mo_coeff[:, :nocc]
    mocc     = ao.dot(occ_orb)

    # exact exchange contraction (grid × orbitals)
    exx      = -np.einsum('rpq,ri,rj,pj,qi->r',
                          rpq, mocc, mocc, occ_orb, occ_orb,
                          optimize=True)
    return exx

# ---------------------------------------------------------------------
# 2. **Batched** MP2 energy densities (memory-safe, RMP2 & UMP2)
# ---------------------------------------------------------------------
def mp2_den_batched(mol, mf, coords, *, batch_size=10_000):
    """
    Compute MP2 opposite-spin and same-spin densities on `coords`,
    evaluating in chunks of `batch_size` grid points.
    
    Dispatches to:
      - UMP2 (spin-orbital) if `mf` is UHF
      - RMP2 if `mf` is RHF/ROHF
    Returns:
      (MP2_OS_density, MP2_SS_density) arrays of length ngrids
    """
    ngrids = coords.shape[0]
    mp2_OS = np.zeros(ngrids)
    mp2_SS = np.zeros(ngrids)

    # -----------------------------------------------------------------
    # UHF case (mf.mo_coeff is list-of-arrays for α, β)
    # -----------------------------------------------------------------
    mo_coeff = mf.mo_coeff
    if getattr(mo_coeff, 'ndim', 2) > 2:
        # --- unpack spin blocks ---
        coeff_a, coeff_b = mo_coeff
        occ_a_idx = mf.mo_occ[0] > 0
        occ_b_idx = mf.mo_occ[1] > 0
        vir_a_idx = ~occ_a_idx
        vir_b_idx = ~occ_b_idx

        occ_a = coeff_a[:, occ_a_idx]
        vir_a = coeff_a[:, vir_a_idx]
        occ_b = coeff_b[:, occ_b_idx]
        vir_b = coeff_b[:, vir_b_idx]

        # MO energies (for denominators)
        e_a, e_b = mf.mo_energy
        Eocc_a, Evir_a = e_a[occ_a_idx], e_a[vir_a_idx]
        Eocc_b, Evir_b = e_b[occ_b_idx], e_b[vir_b_idx]

        # --- Opposite-spin integrals ---
        eri_abab = ao2mo.general(mol, (occ_a, vir_a, occ_b, vir_b)
                      ).reshape(len(Eocc_a), len(Evir_a),
                                len(Eocc_b), len(Evir_b))
        denom_os = 1.0 / (Eocc_a[:, None, None, None]
                          - Evir_a[None, :, None, None]
                          + Eocc_b[None, None, :, None]
                          - Evir_b[None, None, None, :])
        F_OS = eri_abab * denom_os

        # --- Same-spin integrals (αα and ββ, antisymmetrized) ---
        eri_aaaa = ao2mo.general(mol, (occ_a, vir_a, occ_a, vir_a)
                       ).reshape(len(Eocc_a), len(Evir_a),
                                 len(Eocc_a), len(Evir_a))
        denom_aa = 1.0 / (Eocc_a[:, None, None, None]
                          - Evir_a[None, :, None, None]
                          + Eocc_a[None, None, :, None]
                          - Evir_a[None, None, None, :])
        F_SS_a = 0.5 * (eri_aaaa - eri_aaaa.swapaxes(1, 3)) * denom_aa

        eri_bbbb = ao2mo.general(mol, (occ_b, vir_b, occ_b, vir_b)
                       ).reshape(len(Eocc_b), len(Evir_b),
                                 len(Eocc_b), len(Evir_b))
        denom_bb = 1.0 / (Eocc_b[:, None, None, None]
                          - Evir_b[None, :, None, None]
                          + Eocc_b[None, None, :, None]
                          - Evir_b[None, None, None, :])
        F_SS_b = 0.5 * (eri_bbbb - eri_bbbb.swapaxes(1, 3)) * denom_bb

        # --- Loop over grid chunks ---
        for start in range(0, ngrids, batch_size):
            end = min(start + batch_size, ngrids)
            pts = coords[start:end]

            rpq  = mol.intor('int1e_grids', grids=pts)
            ao   = mol.eval_gto('GTOval', pts)

            # AO→MO values
            mo_a_occ = ao.dot(occ_a)
            mo_a_vir = ao.dot(vir_a)
            mo_b_occ = ao.dot(occ_b)
            mo_b_vir = ao.dot(vir_b)

            # Opposite-spin density chunk
            A_os = np.einsum('rpq,pj,qb->rjb', rpq, occ_b, vir_b, optimize=True)
            mp2_OS[start:end] = np.einsum(
                'rjb,ri,ra,iajb->r',
                A_os, mo_a_occ, mo_a_vir, F_OS,
                optimize=True)

            # Same-spin chunks (αα + ββ)
            A_aa = np.einsum('rpq,pj,qb->rjb', rpq, occ_a, vir_a, optimize=True)
            chunk_aa = np.einsum(
                'rjb,ri,ra,iajb->r',
                A_aa, mo_a_occ, mo_a_vir, F_SS_a,
                optimize=True)

            A_bb = A_os  # re-use structure with β orbitals
            chunk_bb = np.einsum(
                'rjb,ri,ra,iajb->r',
                A_bb, mo_b_occ, mo_b_vir, F_SS_b,
                optimize=True)

            mp2_SS[start:end] = chunk_aa + chunk_bb

        return mp2_OS, mp2_SS

    # -----------------------------------------------------------------
    # Restricted case (RHF/ROHF)
    # -----------------------------------------------------------------
    nocc     = np.count_nonzero(mf.mo_occ)
    occ_orb  = mf.mo_coeff[:, :nocc]
    vir_orb  = mf.mo_coeff[:,  nocc:]

    # <ov|ov> tensor
    eri_ovov = mo_eri(mol, mf.mo_energy, mf.mo_coeff, mf.mo_occ)
    Eocc   = mf.mo_energy[:nocc]
    Evir   = mf.mo_energy[nocc:]
    denom  = 1.0 / (Eocc[:, None, None, None]
                    - Evir[None, :, None, None]
                    + Eocc[None, None, :, None]
                    - Evir[None, None, None, :])
    F_OS = eri_ovov * denom
    F_SS = (eri_ovov - eri_ovov.swapaxes(1, 3)) * denom

    # --- Loop over grid chunks ---
    for start in range(0, ngrids, batch_size):
        end = min(start + batch_size, ngrids)
        pts = coords[start:end]

        rpq  = mol.intor('int1e_grids', grids=pts)
        ao   = mol.eval_gto('GTOval', pts)

        mocc = ao.dot(occ_orb)
        mvir = ao.dot(vir_orb)
        Ajb  = np.einsum('rpq,pj,qb->rjb',
                         rpq, occ_orb, vir_orb, optimize=True)

        mp2_OS[start:end] = np.einsum('rjb,ri,ra,iajb->r',
                                      Ajb, mocc, mvir, F_OS,
                                      optimize=True)
        mp2_SS[start:end] = np.einsum('rjb,ri,ra,iajb->r',
                                      Ajb, mocc, mvir, F_SS,
                                      optimize=True)

    return mp2_OS, mp2_SS
