#!/usr/bin/env python
# local.py
#
# Evaluate density-derived quantities (EXX, MP2, …) on an arbitrary grid.
#
# Original author: Szymon Śmiga (szsmiga@fizyka.umk.pl)
# Modifications:Nora Kovacs (kovacs@tu-berlin.de)

import numpy as np
from pyscf import ao2mo

# =====================================================================
# 0. Helper: build <ov|ov> ERIs (restricted case only)
# =====================================================================
def mo_eri(mol, mo_energy, mo_coeff, mo_occ):
    """
    Compute the <ov|ov> tensor with shape (nocc, nvir, nocc, nvir).
    Here:
      - o = occupied orbitals
      - v = virtual orbitals
    Only used in restricted MP2 implementation.
    """
    no = sum(mo_occ > 0)     # number of occupied orbitals
    nv = sum(mo_occ == 0)    # number of virtual orbitals
    o  = mo_coeff[:, :no]
    v  = mo_coeff[:,  no:]
    eri_ovov = ao2mo.general(mol, (o, v, o, v)).reshape(no, nv, no, nv)
    return eri_ovov


# =====================================================================
# 1. Exact-exchange energy density (spin-resolved for UKS/UKHF)
# =====================================================================
def exx_den_spin(mol, mf, coords, spin=0):
    """
    Evaluate exact-exchange energy density on `coords`.

    Parameters
    ----------
    mol : pyscf.gto.Mole
        Molecule object
    mf : pyscf.scf.SCF
        Mean-field object (RKS or UKS)
    coords : (N,3) ndarray
        Grid coordinates
    spin : int
        Spin channel (0 = α, 1 = β). For RKS, use spin=0 only.

    Returns
    -------
    exx : (N,) ndarray
        Exact exchange energy density at each grid point.
    """
    rpq      = mol.intor('int1e_grids', grids=coords)
    ao       = mol.eval_gto('GTOval', coords)

    # For RKS: mf.mo_coeff is 2D, for UKS: pick spin component
    mo_coeff = mf.mo_coeff if mf.mo_coeff.ndim == 2 else mf.mo_coeff[spin]
    mo_occ   = mf.mo_occ   if mf.mo_occ.ndim   == 1 else mf.mo_occ[spin]
    nocc     = np.count_nonzero(mo_occ)

    occ_orb  = mo_coeff[:, :nocc]
    mocc     = ao.dot(occ_orb)

    # Exchange density via contraction over orbitals
    exx = -np.einsum('rpq,ri,rj,pj,qi->r',
                     rpq, mocc, mocc, occ_orb, occ_orb,
                     optimize=True)
    return exx


# =====================================================================
# 2. Batched MP2 energy densities
#    - Memory-safe
#    - Supports both restricted and unrestricted references
# =====================================================================
def mp2_den_batched(mol, mf, coords, *, batch_size=10_000):
    """
    Return (MP2_OS_density, MP2_SS_density) on `coords`.

    The computation is performed in chunks of size `batch_size`
    to avoid memory blowup on large grids.

    Automatically detects whether the mean-field `mf` is
    restricted (RHF/ROHF) or unrestricted (UHF).

    Returns
    -------
    mp2_OS : (N,) ndarray
        Opposite-spin MP2 energy density
    mp2_SS : (N,) ndarray
        Same-spin MP2 energy density
    """
    ngrids = coords.shape[0]
    mp2_OS = np.zeros(ngrids)
    mp2_SS = np.zeros(ngrids)

    # ================================================================
    # Unrestricted MP2 branch (UHF/UMP2)
    # ================================================================
    mo_coeff = mf.mo_coeff
    if getattr(mo_coeff, 'ndim', 2) > 2:
        # Unpack spin components
        coeff_a, coeff_b = mo_coeff
        occ_a_idx = mf.mo_occ[0] > 0
        occ_b_idx = mf.mo_occ[1] > 0
        vir_a_idx = ~occ_a_idx
        vir_b_idx = ~occ_b_idx

        occ_a, vir_a = coeff_a[:, occ_a_idx], coeff_a[:, vir_a_idx]
        occ_b, vir_b = coeff_b[:, occ_b_idx], coeff_b[:, vir_b_idx]

        e_a, e_b = mf.mo_energy[0], mf.mo_energy[1]
        Eocc_a, Evir_a = e_a[occ_a_idx], e_a[vir_a_idx]
        Eocc_b, Evir_b = e_b[occ_b_idx], e_b[vir_b_idx]

        # Opposite-spin integrals
        eri_abab = ao2mo.general(mol, (occ_a, vir_a, occ_b, vir_b)
                      ).reshape(len(Eocc_a), len(Evir_a),
                                len(Eocc_b), len(Evir_b))
        denom_os = 1.0 / (Eocc_a[:, None, None, None]
                          - Evir_a[None, :, None, None]
                          + Eocc_b[None, None, :, None]
                          - Evir_b[None, None, None, :])
        F_OS = eri_abab * denom_os

        # Same-spin (αα and ββ), antisymmetrized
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

        # Process in batches
        for start in range(0, ngrids, batch_size):
            end = min(start + batch_size, ngrids)
            pts = coords[start:end]

            rpq = mol.intor('int1e_grids', grids=pts)
            ao  = mol.eval_gto('GTOval', pts)

            mo_a_occ, mo_a_vir = ao.dot(occ_a), ao.dot(vir_a)
            mo_b_occ, mo_b_vir = ao.dot(occ_b), ao.dot(vir_b)

            # OS density: α-occ × α-vir contracted with β block
            A_os = np.einsum('rpq,pj,qb->rjb', rpq, occ_b, vir_b, optimize=True)
            mp2_OS[start:end] = np.einsum(
                'rjb,ri,ra,iajb->r',
                A_os, mo_a_occ, mo_a_vir, F_OS,
                optimize=True)

            # SS density: αα and ββ contributions
            A_aa = np.einsum('rpq,pj,qb->rjb', rpq, occ_a, vir_a, optimize=True)
            chunk_aa = np.einsum('rjb,ri,ra,iajb->r',
                                 A_aa, mo_a_occ, mo_a_vir, F_SS_a,
                                 optimize=True)

            A_bb = A_os  # re-use same contraction structure
            chunk_bb = np.einsum('rjb,ri,ra,iajb->r',
                                 A_bb, mo_b_occ, mo_b_vir, F_SS_b,
                                 optimize=True)

            mp2_SS[start:end] = chunk_aa + chunk_bb

        return mp2_OS, mp2_SS

    # ================================================================
    # Restricted MP2 branch (RHF/ROHF)
    # ================================================================
    nocc     = np.count_nonzero(mf.mo_occ)
    occ_orb  = mf.mo_coeff[:, :nocc]
    vir_orb  = mf.mo_coeff[:,  nocc:]
    eri_ovov = mo_eri(mol, mf.mo_energy, mf.mo_coeff, mf.mo_occ)

    Eocc   = mf.mo_energy[:nocc]
    Evir   = mf.mo_energy[nocc:]
    denom  = 1.0 / (Eocc[:, None, None, None]
                    - Evir[None, :, None, None]
                    + Eocc[None, None, :, None]
                    - Evir[None, None, None, :])
    F_OS = eri_ovov * denom
    F_SS = (eri_ovov - eri_ovov.swapaxes(1, 3)) * denom

    for start in range(0, ngrids, batch_size):
        end = min(start + batch_size, ngrids)
        pts = coords[start:end]

        rpq = mol.intor('int1e_grids', grids=pts)
        ao  = mol.eval_gto('GTOval', pts)

        mocc = ao.dot(occ_orb)
        mvir = ao.dot(vir_orb)

        Ajb = np.einsum('rpq,pj,qb->rjb',
                        rpq, occ_orb, vir_orb, optimize=True)

        mp2_OS[start:end] = np.einsum('rjb,ri,ra,iajb->r',
                                      Ajb, mocc, mvir, F_OS,
                                      optimize=True)
        mp2_SS[start:end] = np.einsum('rjb,ri,ra,iajb->r',
                                      Ajb, mocc, mvir, F_SS,
                                      optimize=True)

    return mp2_OS, mp2_SS
