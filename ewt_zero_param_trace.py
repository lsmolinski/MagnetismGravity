#!/usr/bin/env python3
"""
From manuscript version: 5.5.3 or later
ewt_zero_param_trace.py

Standalone audit script for Enhanced Energy Wave Theory (EWT).
Leaves existing scripts untouched and exposes three cleanly separated layers:
1. zero_param_geom : Pure dimensionless ratios of the BCC vacuum lattice.
2. anchor_scale    : Coupling to the empirical amplitude anchor (e_charge)
                       and structural length scales (r_nu, r_e, lambda_l).
3. si_conversion   : Explicit multiplication by SI metric conversions
                       (c0, m_e, k_B) and external benchmark comparison.

Status dictionary:
- INPUT_ANCHOR                : Primary empirical anchor setting physical scale.
- INPUT_SI                    : Exact or definitional SI unit conversion factor.
- INPUT_TEST_REF              : External reference benchmark used for consistency checks.
- BCC_GEOMETRY                : Pure, parameter-free BCC vacuum lattice geometry.
- DERIVED                     : Deterministically derived quantity within the model chain.
- PARTIAL_DERIVED             : Partially derived or structurally identified quantity.
- DERIVED_WITH_IMPORT_INHERIT : Derived quantity inheriting an external anchor/relation.
- LEGACY_EWT_INPUT            : Baseline/legacy EWT or diagnostic reference quantity.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import json
import math
import sys
from typing import Any

from ewt_emergence_engine import derive_r_e_geometric


# =============================================================================
# 1. MATHEMATICAL CONSTANTS, BCC LATTICE GEOMETRY & SI CONVERSIONS
# =============================================================================

PI: float = math.pi
EULER: float = math.e
SQRT2: float = math.sqrt(2.0)
SQRT3: float = math.sqrt(3.0)

# Pure BCC crystallographic geometry (zero empirical inputs)
BCC_NEIGHBOURS: int = 8
BCC_WAVE_CENTRES: int = 10
BCC_PACKING_FRACTION: float = (SQRT3 * PI) / 8.0
BCC_IDEAL_PROJECTION_LP: float = 2.0 / SQRT3
NEUTRINO_TO_ELECTRON_EXPONENT: int = -2   # r_nu / r_e = 10^-2 (r_e / r_nu = 10^2)

# SI metric unit conversions & empirical anchors (CODATA 2022 / COBE)
C0: float = 299_792_458.0                 # [m/s] space-time metric conversion (INPUT_SI)
K_B: float = 1.380649e-23                 # [J/K] thermodynamic conversion (INPUT_SI)
M_E: float = 9.1093837015e-31             # [kg] mass-scale conversion (INPUT_SI)
E_CHARGE_ANCHOR: float = 1.602176634e-19  # [m] elementary charge wave amplitude (INPUT_ANCHOR)
R_E_ANCHOR: float = 2.8179403262e-15      # [m] classical electron radius scale
T_CMB_ANCHOR: float = 2.7255              # [K] present CMB temperature (COBE/FIRAS) (INPUT_ANCHOR)

C0_SI: float = C0                         # [m s^-1] exact SI 2019
KB_SI: float = K_B                        # [J K^-1] exact SI 2019
MPC_TO_M: float = 3.0856775814913673e22

# External reference benchmarks (INPUT_TEST_REF; never used as model inputs)
REF_M_E: float = M_E                      # [kg]
REF_HBAR: float = 1.054571817e-34         # [J s] CODATA 2022
REF_ALPHA_INV: float = 137.035999084
REF_G: float = 6.674305e-11               # [m^3 kg^-1 s^-2]
REF_ALPHA_G: float = 1.75181e-45
REF_LAMBDA_L: float = 1.6162e-35          # [m]
REF_OMEGA_GAMMA: float = 5.402e-5
REF_R_INF: float = 10973731.568157        # [m^-1]
REF_A0: float = 5.29177210903e-11         # [m]
REF_LAMBDA_C: float = 2.42631023867e-12           # [m] full Compton wavelength h / (m_e * c0)
REF_LAMBDA_C_REDUCED: float = 3.8615926796e-13    # [m] reduced Compton wavelength hbar / (m_e * c0)
REF_T_CMB: float = T_CMB_ANCHOR           # [K] (COBE/FIRAS)


@dataclass
class DerivationStep:
    step_id: str
    layer: str          # "zero_param_geom" | "anchor_scale" | "si_conversion"
    status: str         # "INPUT_ANCHOR" | "INPUT_SI" | "INPUT_TEST_REF" | "BCC_GEOMETRY" | "DERIVED" | "PARTIAL_DERIVED" | "DERIVED_WITH_IMPORT_INHERIT" | "LEGACY_EWT_INPUT"
    role: str           # epistemic / structural role in the trace
    name: str
    formula: str
    value: float
    unit: str
    intermediates: dict[str, Any] = field(default_factory=dict)
    ref_value: float | None = None
    rel_err_pct: float | None = None
    note: str = ""


def _rel_err_pct(value: float, ref: float | None) -> float | None:
    if ref is None or ref == 0.0:
        return None
    return abs(value - ref) / abs(ref) * 100.0


def compute_neutrino_electron_scale() -> float:
    """
    Returns the decadic scale ratio r_e / r_nu = 10^2 = 100.0 between the
    electron core scale and the neutrino baseline scale.

    Grounded in the decadic hierarchy of the manuscript, section
    'Discrete Resonance Labels of the BCC Lattice' (\ref{sec:discrete_resonance_labels}),
    where powers of ten govern the discrete shell-scale progression.
    """
    return 10.0**2


# =============================================================================
# 2. LAYER I: ZERO-PARAMETER DIMENSIONLESS BCC GEOMETRY
# =============================================================================

def run_zero_param_layer() -> tuple[list[DerivationStep], dict[str, float]]:
    steps: list[DerivationStep] = []

    def record(
        step_id: str,
        status: str,
        role: str,
        name: str,
        formula: str,
        value: float,
        intermediates: dict[str, Any] | None = None,
        ref: float | None = None,
        note: str = "",
    ) -> float:
        steps.append(
            DerivationStep(
                step_id=step_id,
                layer="zero_param_geom",
                status=status,
                role=role,
                name=name,
                formula=formula,
                value=value,
                unit="1",
                intermediates=intermediates or {},
                ref_value=ref,
                rel_err_pct=_rel_err_pct(value, ref),
                note=note,
            )
        )
        return value

    # Step 1: Emission surface (sphere + cone) for unit wave amplitude x = 1
    x_unit = 1.0
    r_unit = x_unit
    l_unit = PI * x_unit
    s_sphere = 4.0 * PI * (l_unit**2)
    s_cone = PI * r_unit * l_unit + PI * (r_unit**2)
    s_total = s_sphere + s_cone
    a_pi = record(
        "Z01",
        "DERIVED",
        "derived_geometry",
        "A_pi",
        "S_total / x^2 = 4*pi^3 + pi^2 + pi",
        s_total / (x_unit**2),
        intermediates={
            "x_unit": x_unit,
            "l_unit": l_unit,
            "S_sphere": s_sphere,
            "S_cone": s_cone,
            "S_total": s_total,
        },
        note="Purely geometric core of inverse fine-structure constant (DERIVED from unit geometry).",
    )

    # Step 2: BCC packing fraction, impedance, effective stiffness & magnetic deficit
    eta = record(
        "Z02",
        "BCC_GEOMETRY",
        "bcc_geometry",
        "eta_BCC",
        "sqrt(3) * pi / 8",
        BCC_PACKING_FRACTION,
        note="Pure BCC packing fraction without empirical inputs.",
    )
    n_ideal = record(
        "Z03",
        "BCC_GEOMETRY",
        "bcc_geometry",
        "N_ideal",
        "8 * pi^4",
        8.0 * (PI**4),
        note="Ideal BCC geometric shell count without empirical inputs.",
    )
    zeta = record(
        "Z04",
        "DERIVED",
        "derived_geometry",
        "zeta",
        "(1 - eta_BCC) / (eta_BCC * N_ideal)",
        (1.0 - eta) / (eta * n_ideal),
        intermediates={"1 - eta_BCC": 1.0 - eta, "eta_BCC * N_ideal": eta * n_ideal},
        note="Derived lattice impedance from eta_BCC and N_ideal.",
    )
    n_geom = record(
        "Z05",
        "DERIVED",
        "derived_geometry",
        "N_geom",
        "N_ideal * (1 - zeta)",
        n_ideal * (1.0 - zeta),
        intermediates={"N_ideal": n_ideal, "1 - zeta": 1.0 - zeta},
        note="Derived geometric effective count from N_ideal and zeta.",
    )
    eps_m = record(
        "Z06",
        "DERIVED",
        "derived_geometry",
        "eps_M",
        "1 / (N_geom * pi^3)",
        1.0 / (n_geom * (PI**3)),
        intermediates={"N_geom": n_geom, "pi^3": PI**3},
        note="Algebraically equivalent to 1 / (8 * pi^7 * (1 - zeta)).",
    )

    # Step 3: Dimensionless fine-structure constant
    alpha_inv = record(
        "Z07",
        "DERIVED",
        "derived_geometry",
        "alpha_inv_geom",
        "A_pi - eps_M",
        a_pi - eps_m,
        intermediates={"A_pi": a_pi, "eps_M": eps_m},
        ref=REF_ALPHA_INV,
        note="Derived inverse fine-structure constant compared against external reference benchmark.",
    )
    alpha_geom = record(
        "Z08",
        "DERIVED",
        "derived_geometry",
        "alpha_geom",
        "1 / (A_pi - eps_M)",
        1.0 / alpha_inv,
        intermediates={"alpha_inv_geom": alpha_inv},
        ref=1.0 / REF_ALPHA_INV,
        note="Derived fine-structure constant compared against external reference benchmark.",
    )

    # Step 4: Neutrino geometric fixed point g_v and scaling factor S_tot
    s_proj = alpha_inv / (BCC_NEIGHBOURS + PI)
    s_exp = EULER
    a_coef = SQRT2 - 1.0
    b_coef = -(s_proj + s_exp + SQRT2 - 1.0)
    c_coef = 2.0 * (EULER**2)
    disc = (b_coef**2) - 4.0 * a_coef * c_coef
    if disc < 0.0:
        raise ValueError("Negative discriminant in g_v fixed-point equation.")

    sqrt_disc = math.sqrt(disc)
    root_plus = (-b_coef + sqrt_disc) / (2.0 * a_coef)
    root_minus = (-b_coef - sqrt_disc) / (2.0 * a_coef)
    valid = [r for r in (root_plus, root_minus) if 0.0 < r < 1.0]
    if not valid:
        raise ValueError("No physical root for g_v in (0, 1).")

    g_v = record(
        "Z09",
        "DERIVED",
        "derived_geometry",
        "g_v",
        "root in (0, 1) of S_proj + e + (1 - g_v)*(sqrt(2)-1) = 2*e^2 / g_v",
        valid[0],
        intermediates={
            "S_proj": s_proj,
            "S_exp": s_exp,
            "discriminant": disc,
            "root_plus": root_plus,
            "root_minus": root_minus,
        },
        note="Derived fixed-point root in (0, 1) from the S_tot consistency equation.",
    )
    delta_imp = (1.0 - g_v) * (SQRT2 - 1.0)
    s_tot = record(
        "Z10",
        "DERIVED",
        "derived_geometry",
        "S_tot",
        "S_proj + e + (1 - g_v)*(sqrt(2) - 1)",
        s_proj + s_exp + delta_imp,
        intermediates={"S_proj": s_proj, "S_exp": s_exp, "delta_imp": delta_imp},
        note="Derived total scaling factor from S_proj, e, and g_v.",
    )

    # Step 4b: Decadic scale factor 10^2 between electron core and neutrino baseline
    r_e_over_r_nu = record(
        "Z10b",
        "PARTIAL_DERIVED",
        "identified",
        "r_e_over_r_nu",
        "10^2",
        compute_neutrino_electron_scale(),
        intermediates={"r_nu_over_r_e": 1.0 / compute_neutrino_electron_scale()},
        note=(
            "Partially derived / identified decadic scale ratio r_e / r_nu = 10^2 (r_nu / r_e = 10^-2); "
            "see manuscript section 'Discrete Resonance Labels of the BCC Lattice'."
        ),
    )
    r_nu_over_r_e = 1.0 / r_e_over_r_nu

    # Step 5: Natural-unit charge amplitude ratio & unified dilution X_eff
    e_nat = record(
        "Z11",
        "PARTIAL_DERIVED",
        "derived_geometry",
        "e_charge_natural",
        "sqrt(alpha_geom) * (r_nu / r_e) / S_tot",
        (math.sqrt(alpha_geom) * r_nu_over_r_e) / s_tot,
        intermediates={
            "sqrt_alpha_geom": math.sqrt(alpha_geom),
            "r_nu_over_r_e": r_nu_over_r_e,
            "S_tot": s_tot,
        },
        note="Partially derived dimensionless amplitude ratio in natural units (r_e = 1, c = 1, m_e = 1); inherits r_nu / r_e.",
    )
    c_unif = record(
        "Z12",
        "DERIVED",
        "derived_geometry",
        "C_Unif",
        "1/K_WC + 1 + alpha_geom / (pi * L_p_geom)",
        (1.0 / BCC_WAVE_CENTRES) + 1.0 + (alpha_geom / (PI * BCC_IDEAL_PROJECTION_LP)),
        intermediates={
            "1/K_WC": 1.0 / BCC_WAVE_CENTRES,
            "alpha_geom/(pi*L_p)": alpha_geom / (PI * BCC_IDEAL_PROJECTION_LP),
            "L_p_geom": BCC_IDEAL_PROJECTION_LP,
        },
        note="Derived unified coupling factor from BCC wave centres, ideal projection, and alpha_geom.",
    )
    x_eff = record(
        "Z13",
        "DERIVED",
        "derived_geometry",
        "X_eff",
        "A_pi * 3 * K_WC * sqrt(2) / C_Unif",
        (a_pi * 3.0 * BCC_WAVE_CENTRES * SQRT2) / c_unif,
        intermediates={"numerator": a_pi * 3.0 * BCC_WAVE_CENTRES * SQRT2, "C_Unif": c_unif},
        note="Derived effective dilution factor from A_pi, K_WC, and C_Unif.",
    )

    state = {
        "A_pi": a_pi,
        "eta": eta,
        "N_ideal": n_ideal,
        "zeta": zeta,
        "N_geom": n_geom,
        "eps_M": eps_m,
        "alpha_inv": alpha_inv,
        "alpha_geom": alpha_geom,
        "g_v": g_v,
        "S_tot": s_tot,
        "r_nu_over_r_e": r_nu_over_r_e,
        "r_e_over_r_nu": r_e_over_r_nu,
        "e_charge_natural": e_nat,
        "C_Unif": c_unif,
        "X_eff": x_eff,
        "K_WC": float(BCC_WAVE_CENTRES),
    }
    return steps, state


# =============================================================================
# 3. LAYER II: AMPLITUDE ANCHOR & STRUCTURAL LENGTH SCALES
# =============================================================================

def run_anchor_scale_layer(
    geom: dict[str, float],
    e_charge: float = E_CHARGE_ANCHOR,
    r_e_anchor: float = R_E_ANCHOR,
) -> tuple[list[DerivationStep], dict[str, float]]:
    steps: list[DerivationStep] = []

    def record(
        step_id: str,
        status: str,
        role: str,
        name: str,
        formula: str,
        value: float,
        unit: str,
        intermediates: dict[str, Any] | None = None,
        ref: float | None = None,
        note: str = "",
    ) -> float:
        steps.append(
            DerivationStep(
                step_id=step_id,
                layer="anchor_scale",
                status=status,
                role=role,
                name=name,
                formula=formula,
                value=value,
                unit=unit,
                intermediates=intermediates or {},
                ref_value=ref,
                rel_err_pct=_rel_err_pct(value, ref),
                note=note,
            )
        )
        return value

    alpha_geom = geom["alpha_geom"]
    s_tot = geom["S_tot"]
    r_nu_over_r_e = geom["r_nu_over_r_e"]
    r_e_over_r_nu = geom["r_e_over_r_nu"]
    a_pi = geom["A_pi"]
    n_geom = geom["N_geom"]
    x_eff = geom["X_eff"]
    eps_m = geom["eps_M"]

    record(
        "S01",
        "INPUT_ANCHOR",
        "anchor_input",
        "e_charge",
        "empirical amplitude anchor",
        e_charge,
        "m",
        note="Sole empirical amplitude anchor setting absolute lattice length scale (INPUT_ANCHOR).",
    )
    q_p = record(
        "S02",
        "DERIVED",
        "derived_from_anchor",
        "q_P",
        "e_charge / sqrt(alpha_geom)",
        e_charge / math.sqrt(alpha_geom),
        "m",
        intermediates={"e_charge": e_charge, "sqrt_alpha_geom": math.sqrt(alpha_geom)},
        note="Derived Planck charge amplitude from e_charge anchor and alpha_geom.",
    )
    r_nu = record(
        "S03",
        "DERIVED",
        "derived_from_anchor",
        "r_nu",
        "q_P * S_tot",
        q_p * s_tot,
        "m",
        intermediates={"q_P": q_p, "S_tot": s_tot},
        note="Derived neutrino radius scale from q_P and S_tot.",
    )
    r_e_geom_val = derive_r_e_geometric(e_charge=e_charge)
    r_e_struct = record(
        "S04",
        "PARTIAL_DERIVED",
        "derived_from_anchor",
        "r_e_from_nu",
        "derive_r_e_geometric(e_charge=e_charge)",
        r_e_geom_val,
        "m",
        intermediates={
            "r_nu": r_nu,
            "r_nu_over_r_e": r_nu_over_r_e,
            "r_e_over_r_nu": r_e_over_r_nu,
            "r_e_anchor": r_e_anchor,
        },
        ref=r_e_anchor,
        note="Partially derived via derive_r_e_geometric(e_charge=e_charge) (decadic scale step 10^-2); compared against reference benchmark.",
    )

    # Analytic mass-cancelled fundamental EMC length lambda_l
    r_nu_factor = (r_nu / (2.0 * EULER)) ** 1.5
    bracket = (r_e_struct**2 * math.sqrt(x_eff)) / (
        alpha_geom * (a_pi**4) * (n_geom**3) * BCC_WAVE_CENTRES * r_nu_factor
    )
    lambda_l = record(
        "S05",
        "DERIVED",
        "mass_cancelled_scale",
        "lambda_l",
        "[r_e^2 * sqrt(X_eff) / (alpha_geom * A_pi^4 * N_geom^3 * K_WC * (r_nu/(2e))^(3/2))]^2",
        bracket**2,
        "m",
        intermediates={
            "r_e_from_nu": r_e_struct,
            "r_e_anchor": r_e_anchor,
            "r_nu": r_nu,
            "r_nu_factor": r_nu_factor,
            "bracket": bracket,
        },
        ref=REF_LAMBDA_L,
        note="Electron mass m_e cancels identically in hbar * G; compared against reference benchmark.",
    )

    n_nu_stat = record(
        "S06",
        "DERIVED",
        "derived_from_anchor",
        "N_nu_statutory",
        "(r_nu / (2 * lambda_l * e))^3",
        (r_nu / (2.0 * lambda_l * EULER)) ** 3,
        "1",
        intermediates={"r_nu": r_nu, "2*lambda_l*e": 2.0 * lambda_l * EULER},
        note="Derived statutory count scaling as L^3 for length ratio L.",
    )
    n_nu_eff = record(
        "S07",
        "DERIVED",
        "l32_coupling",
        "N_nu_eff",
        "N_nu_statutory / X_eff",
        n_nu_stat / x_eff,
        "1",
        intermediates={"N_nu_statutory": n_nu_stat, "X_eff": x_eff},
        note="Derived effective count; square root gives L^(3/2) scaling with X_eff^(-1/2) weight (no N^(2/3) projection).",
    )
    geom["sqrt_N_nu_eff"] = math.sqrt(n_nu_eff)

    # Dimensionless gravitational coupling alpha_G
    denom_geom = (a_pi**4) * (n_geom**3) * BCC_WAVE_CENTRES * math.sqrt(n_nu_eff)
    alpha_g_geom = record(
        "S08",
        "DERIVED",
        "l32_coupling",
        "alpha_G_geom",
        "alpha_geom / (A_pi^4 * N_geom^3 * K_WC * sqrt(N_nu_eff))",
        alpha_geom / denom_geom,
        "1",
        intermediates={"alpha_geom": alpha_geom, "denom_geom": denom_geom},
        ref=REF_ALPHA_G,
        note="Derived dimensionless gravitational coupling; m_e and r_e cancel out.",
    )
    alpha_g_pure_bcc = record(
        "S09",
        "DERIVED",
        "l32_coupling",
        "alpha_G_pure_BCC",
        "1 / (A_pi^5 * (1 - eps_M/A_pi) * N_geom^3 * K_WC * sqrt(N_nu_eff))",
        1.0 / ((a_pi**5) * (1.0 - eps_m / a_pi) * (n_geom**3) * BCC_WAVE_CENTRES * math.sqrt(n_nu_eff)),
        "1",
        intermediates={
            "A_pi^5": a_pi**5,
            "1 - eps_M/A_pi": 1.0 - eps_m / a_pi,
            "N_geom^3": n_geom**3,
            "sqrt_N_nu_eff": math.sqrt(n_nu_eff),
        },
        ref=REF_ALPHA_G,
        note="Derived pure BCC lattice expression without alpha_geom, m_e, or r_e.",
    )

    state = {
        "e_charge": e_charge,
        "q_P": q_p,
        "r_nu": r_nu,
        "r_e_from_nu": r_e_struct,
        "r_e_anchor": r_e_anchor,
        "lambda_l": lambda_l,
        "N_nu_statutory": n_nu_stat,
        "N_nu_eff": n_nu_eff,
        "alpha_G_geom": alpha_g_geom,
        "alpha_G_pure_BCC": alpha_g_pure_bcc,
        "alpha_g_anchor": alpha_g_geom,
        "r_nu_over_lambda_l": r_nu / lambda_l,
    }
    return steps, state


# =============================================================================
# 4. LAYER III: EXPLICIT SI METRIC CONVERSION LAYER
# =============================================================================

def run_si_conversion_layer(
    geom: dict[str, float],
    anchor: dict[str, float],
    t_cmb: float = REF_T_CMB,
) -> tuple[list[DerivationStep], dict[str, float]]:
    """
    Layer III: SI conversion and cosmological chain.
    - Explicit SI conversions are marked as INPUT_SI; T_CMB_ANCHOR is marked as INPUT_ANCHOR.
    - Derived scales and cosmological predictions using T_CMB_ANCHOR are separated
      from partially derived / identified constructs (e.g. H_horizon_factor, Omega_vac)
      and quantities inheriting external imports/anchors (DERIVED_WITH_IMPORT_INHERIT).
    """
    steps: list[DerivationStep] = []

    def record(
        step_id: str,
        status: str,
        role: str,
        name: str,
        formula: str,
        value: float,
        unit: str,
        intermediates: dict[str, Any] | None = None,
        ref: float | None = None,
        note: str = "",
    ) -> float:
        steps.append(
            DerivationStep(
                step_id=step_id,
                layer="si_conversion",
                status=status,
                role=role,
                name=name,
                formula=formula,
                value=value,
                unit=unit,
                intermediates=intermediates or {},
                ref_value=ref,
                rel_err_pct=_rel_err_pct(value, ref),
                note=note,
            )
        )
        return value

    c0 = record(
        "SI01",
        "INPUT_SI",
        "si_conversion_input",
        "c0_SI",
        "exact SI speed of light in vacuum",
        C0_SI,
        "m s^-1",
        note="Exact SI metric conversion (2019).",
    )
    m_e = record(
        "SI02",
        "INPUT_SI",
        "si_conversion_input",
        "m_e_SI",
        "CODATA electron mass",
        REF_M_E,
        "kg",
        note="SI mass conversion scale for expressing geometric ratios in SI kilograms.",
    )
    k_b = record(
        "SI03",
        "INPUT_SI",
        "si_conversion_input",
        "k_B_SI",
        "exact SI Boltzmann constant",
        KB_SI,
        "J K^-1",
        note="Exact SI thermodynamic conversion (2019).",
    )
    record(
        "SI03b",
        "INPUT_ANCHOR",
        "anchor_input",
        "T_CMB_ANCHOR",
        "empirical CMB temperature anchor (COBE/FIRAS)",
        t_cmb,
        "K",
        note="Single empirical anchor in the cosmological sector (INPUT_ANCHOR).",
    )

    alpha_geom = geom["alpha_geom"]
    r_nu_over_r_e = geom["r_nu_over_r_e"]
    r_e = anchor["r_e_from_nu"]
    n_geom = geom["N_geom"]
    a_pi = geom["A_pi"]
    k_wc = geom["K_WC"]
    sqrt_n_nu = geom["sqrt_N_nu_eff"]

    hbar_geom = record(
        "SI04",
        "DERIVED",
        "si_derived_scale",
        "hbar_geom",
        "(m_e * c0 * r_e) / alpha_geom",
        (m_e * c0 * r_e) / alpha_geom,
        "J s",
        intermediates={
            "m_e * c0 * r_e [J*s]": m_e * c0 * r_e,
            "alpha_geom": alpha_geom,
        },
        ref=REF_HBAR,
        note="Derived using r_e from the anchor layer and alpha_geom from Layer I.",
    )
    g_base_full = (c0**2) * r_e / m_e
    omega_push = (1.0 / a_pi) * ((1.0 / (n_geom * a_pi)) ** 3)
    g_base = record(
        "SI05",
        "DERIVED",
        "si_derived_scale",
        "G_Base_prefactor",
        "(c0^2 * r_e / m_e) * (1 / A_pi) * (1 / (N_geom * A_pi))^3 = G_Base * Omega_Push",
        g_base_full * omega_push,
        "m^3 kg^-1 s^-2",
        intermediates={
            "c0^2 * r_e / m_e [m^3 kg^-1 s^-2] (= G_Base of engine)": g_base_full,
            "Omega_Push = 1/A_pi * (1/(N_geom A_pi))^3": omega_push,
            "G_Base_prefactor [m^3 kg^-1 s^-2]": g_base_full * omega_push,
        },
        note="Geometry-prefactor part of the gravitational chain: G_Base * Omega_Push. G_Base itself (c^2 r_e / m_e = 2.780247e32 m^3 kg^-1 s^-2) is the base soliton identity of sec:geometric_identity; the trace uses G_Base_prefactor = G_Base * Omega_Push in the chain G_EWT = G_Base_prefactor / (K_WC sqrt(N_nu,eff)).",
    )
    g_ewt = record(
        "SI06",
        "DERIVED",
        "si_derived_scale",
        "G_EWT",
        "G_Base_prefactor / (K_WC * sqrt_N_nu_eff)",
        g_base / (k_wc * sqrt_n_nu),
        "m^3 kg^-1 s^-2",
        intermediates={
            "G_Base_prefactor": g_base,
            "K_WC * sqrt_N_nu_eff": k_wc * sqrt_n_nu,
        },
        ref=REF_G,
        note="Derived composite gravitational constant from BCC lattice and SI conversions/anchors.",
    )
    alpha_g_si_check = record(
        "SI07",
        "DERIVED",
        "si_derived_scale",
        "alpha_G_SI_check",
        "G_EWT * m_e^2 / (hbar_geom * c0)",
        g_ewt * (m_e**2) / (hbar_geom * c0),
        "1",
        intermediates={
            "G_EWT * m_e^2": g_ewt * (m_e**2),
            "hbar_geom * c0": hbar_geom * c0,
        },
        note="Derived dimensionless gravitational coupling check in SI units.",
    )
    lambda_l_geom = record(
        "SI08",
        "DERIVED",
        "si_derived_scale",
        "lambda_l_geom",
        "sqrt(hbar_geom * G_EWT / c0^3)",
        math.sqrt((hbar_geom * g_ewt) / (c0**3)),
        "m",
        intermediates={
            "hbar_geom * G_EWT": hbar_geom * g_ewt,
            "c0^3": c0**3,
        },
        ref=REF_LAMBDA_L,
        note="Derived Planck length scale from closed Planck condition (m_e cancels identically).",
    )
    h_geom = 2.0 * PI * hbar_geom
    r_inf = record(
        "SI09",
        "DERIVED",
        "si_derived_scale",
        "R_inf",
        "(alpha_geom^2 * m_e * c0) / (2 * h_geom)",
        ((alpha_geom**2) * m_e * c0) / (2.0 * h_geom),
        "m^-1",
        intermediates={
            "h_geom [J*s]": h_geom,
            "alpha_geom^2": alpha_geom**2,
            "m_e * c0 / (2 * h_geom)": (m_e * c0) / (2.0 * h_geom),
        },
        ref=REF_R_INF,
        note="Derived Rydberg constant in inverse meters using h_geom = 2 * pi * hbar_geom.",
    )
    a0 = record(
        "SI10",
        "DERIVED",
        "si_derived_scale",
        "a0",
        "hbar_geom / (m_e * c0 * alpha_geom)",
        hbar_geom / (m_e * c0 * alpha_geom),
        "m",
        intermediates={
            "hbar_geom": hbar_geom,
            "m_e * c0 * alpha_geom": m_e * c0 * alpha_geom,
        },
        ref=REF_A0,
        note="Derived Bohr radius from hbar_geom, m_e, c0, and alpha_geom.",
    )
    lambda_c = record(
        "SI11",
        "DERIVED",
        "si_derived_scale",
        "lambda_C_reduced",
        "hbar_geom / (m_e * c0)",
        hbar_geom / (m_e * c0),
        "m",
        intermediates={
            "hbar_geom": hbar_geom,
            "m_e * c0": m_e * c0,
        },
        ref=REF_LAMBDA_C_REDUCED,
        note="Derived reduced Compton wavelength of the electron in SI units (hbar / (m_e * c0)).",
    )
    t_p_rest_k = (m_e * (c0**2)) / k_b
    t_p_geom_factor = 1.0 / math.sqrt(anchor["alpha_g_anchor"])
    t_p = record(
        "SI12",
        "DERIVED",
        "si_derived_scale",
        "T_P",
        "(1 / k_B) * sqrt(hbar_geom * c0^5 / G_EWT) = (m_e c^2 / k_B) / sqrt(alpha_G)",
        (1.0 / k_b) * math.sqrt((hbar_geom * (c0**5)) / g_ewt),
        "K",
        intermediates={
            "(m_e*c0^2)/k_B [K]": t_p_rest_k,
            "1/sqrt(alpha_G)": t_p_geom_factor,
            "T_P_from_eq13 [K]": t_p_rest_k * t_p_geom_factor,
        },
        note="Derived Planck temperature from closed trinity and SI Boltzmann conversion k_B. The algebraic identity (m_e c^2/k_B)/sqrt(alpha_G) reproduces the value from the direct formula.",
    )

    h_horizon = record(
        "SI12b",
        "PARTIAL_DERIVED",
        "identified",
        "H_horizon_factor",
        "8 * (2 * pi)^2 = 32 * pi^2",
        8.0 * ((2.0 * PI) ** 2),
        "1",
        intermediates={"2*pi": 2.0 * PI, "N_bcc": BCC_NEIGHBOURS},
        note="Partially derived / identified horizon factor from 8 BCC directions x (2*pi)^2 phase unit (phase-unit ansatz).",
    )
    r_h_naive = lambda_l_geom * ((t_p / t_cmb) ** 2)
    r_h = record(
        "SI13",
        "DERIVED_WITH_IMPORT_INHERIT",
        "derived_from_anchor",
        "R_H",
        "lambda_l_geom * (T_P / T_cmb)^2 / H_horizon_factor",
        r_h_naive / h_horizon,
        "m",
        intermediates={
            "R_H_naive [m]": r_h_naive,
            "lambda_l_geom": lambda_l_geom,
            "(T_P/T_cmb)^2": (t_p / t_cmb) ** 2,
            "H_horizon_factor": h_horizon,
        },
        note="Derived while inheriting T_CMB_ANCHOR and partially derived H_horizon_factor.",
    )
    t_cmb_haug_check = record(
        "SI12c",
        "DERIVED_WITH_IMPORT_INHERIT",
        "imported_haug_tatum",
        "T_cmb_Haug_Tatum_identity",
        "(T_P / (8 * pi)) * sqrt(2 * lambda_l_geom / R_H)",
        (t_p / (8.0 * PI)) * math.sqrt((2.0 * lambda_l_geom) / r_h),
        "K",
        intermediates={"T_P": t_p, "R_H": r_h, "T_CMB_ANCHOR": t_cmb},
        ref=t_cmb,
        note="Inherits imported Haug & Tatum relation with 32*pi^2 = 8*(2*pi)^2; algebraically an identity for T_CMB_ANCHOR.",
    )
    h_0_si = c0 / r_h
    h_0 = record(
        "SI14",
        "DERIVED_WITH_IMPORT_INHERIT",
        "derived_from_anchor",
        "H_0",
        "(c0 / R_H) * Mpc_m / 1000",
        h_0_si * MPC_TO_M / 1000.0,
        "km s^-1 Mpc^-1",
        intermediates={"H_0_si [1/s]": h_0_si, "R_H": r_h},
        note="Derived from R_H and c0; inherits T_CMB_ANCHOR dependency through R_H.",
    )
    s_horizon = record(
        "SI15",
        "DERIVED_WITH_IMPORT_INHERIT",
        "derived_from_anchor",
        "S_horizon",
        "pi * (R_H / lambda_l_geom)^2",
        PI * ((r_h / lambda_l_geom) ** 2),
        "1",
        intermediates={"R_H / lambda_l_geom": r_h / lambda_l_geom},
        note="Bekenstein-Hawking horizon entropy ratio derived from R_H and lambda_l_geom; inherits T_CMB_ANCHOR through R_H.",
    )
    rho_gamma = ((PI**2) * (k_b**4) / (15.0 * (hbar_geom**3) * (c0**3))) * (t_cmb**4)
    rho_crit = (3.0 * (h_0_si**2) * (c0**2)) / (8.0 * PI * g_ewt)
    omega_gamma_algebraic = 1.0 / (5760.0 * PI)
    omega_gamma = record(
        "SI16",
        "PARTIAL_DERIVED",
        "identified",
        "Omega_gamma",
        "rho_gamma / rho_crit = 8*pi^3/(45*H^2) = 1/(5760*pi)",
        rho_gamma / rho_crit,
        "1",
        intermediates={
            "rho_gamma [J/m^3]": rho_gamma,
            "rho_crit [J/m^3]": rho_crit,
            "Omega_gamma_algebraic [1/(5760*pi)]": omega_gamma_algebraic,
            "relative_difference": abs(rho_gamma / rho_crit - omega_gamma_algebraic) / omega_gamma_algebraic,
        },
        ref=REF_OMEGA_GAMMA,
        note=(
            "Algebraic consequence of the horizon factor H = 32*pi^2 (PARTIAL_DERIVED, "
            "phase-unit ansatz): all dimensional constants (hbar, G, c, k_B, T_cmb) "
            "cancel identically in the ratio, and the result 1/(5760*pi) depends only on H. "
            "The status is PARTIAL_DERIVED because H itself is an ansatz; the derivation "
            "from H is complete. Not a prediction of the trinity."
        ),
    )

    c_local = geom["eps_M"] / (2.0 * SQRT2)
    c_gap = 1.0 + ((PI**6) * c_local)
    omega_vac = record(
        "SI17",
        "PARTIAL_DERIVED",
        "identified",
        "Omega_vac",
        "eta_BCC * (1 + pi^6 * (eps_M / (2*sqrt(2))))",
        geom["eta"] * c_gap,
        "1",
        intermediates={
            "eta_BCC": geom["eta"],
            "C_local": c_local,
            "C_gap": c_gap,
        },
        note="Partially derived / identified vacuum fraction: product composition rule and neutral pi^6 gap operator are model identifications.",
    )
    lambda_ds = (3.0 * (h_0_si**2)) / (c0**2)
    lambda_vac = record(
        "SI18",
        "DERIVED_WITH_IMPORT_INHERIT",
        "derived_from_anchor",
        "Lambda_vac",
        "Omega_vac * (3 * H_0_si^2 / c0^2)",
        omega_vac * lambda_ds,
        "m^-2",
        intermediates={
            "Omega_vac": omega_vac,
            "Lambda_dS [m^-2]": lambda_ds,
        },
        note="Derived from Omega_vac and H_0 (which inherits T_CMB_ANCHOR) via Lambda_vac = Omega_vac * Lambda_dS.",
    )

    state = {
        "hbar_geom": hbar_geom,
        "G_Base": g_base,
        "G_EWT": g_ewt,
        "alpha_G_SI_check": alpha_g_si_check,
        "lambda_l_geom": lambda_l_geom,
        "R_inf": r_inf,
        "a0": a0,
        "lambda_C": lambda_c,
        "T_P": t_p,
        "H_horizon_factor": h_horizon,
        "T_cmb_Haug_Tatum_identity": t_cmb_haug_check,
        "R_H": r_h,
        "H_0": h_0,
        "S_horizon": s_horizon,
        "Omega_gamma": omega_gamma,
        "Omega_vac": omega_vac,
        "Lambda_vac": lambda_vac,
    }
    return steps, state


# =============================================================================
# 5. EXECUTION, CONSOLE REPORT & OPTIONAL EXPORTS
# =============================================================================

def run_full_trace() -> list[DerivationStep]:
    z_steps, geom = run_zero_param_layer()
    s_steps, scales = run_anchor_scale_layer(geom)
    si_steps, _ = run_si_conversion_layer(geom, scales)
    return z_steps + s_steps + si_steps


def print_trace(steps: list[DerivationStep], show_intermediates: bool = True) -> None:
    layer_titles = {
        "zero_param_geom": "LAYER I: ZERO-PARAMETER DIMENSIONLESS BCC GEOMETRY",
        "anchor_scale": "LAYER II: AMPLITUDE ANCHOR & STRUCTURAL SCALES",
        "si_conversion": "LAYER III: EXPLICIT SI METRIC CONVERSIONS & BENCHMARKS",
    }
    current_layer = None
    for s in steps:
        if s.layer != current_layer:
            current_layer = s.layer
            print("\n" + "=" * 98)
            print(layer_titles[current_layer])
            print("=" * 98)
            print(f"{'ID':<5} {'Status':<30} {'Quantity':<18} {'Value':>18} {'Unit':<16} {'Ref':>14} {'Err %':>9}")
            print("-" * 98)

        ref_str = f"{s.ref_value:.6e}" if s.ref_value is not None else "-"
        err_str = f"{s.rel_err_pct:.5f}" if s.rel_err_pct is not None else "-"
        print(
            f"{s.step_id:<5} {s.status:<30} {s.name:<18} {s.value:18.9e} "
            f"{s.unit:<16} {ref_str:>14} {err_str:>9}"
        )
        if show_intermediates:
            print(f"      role          : {s.role}")
            print(f"      formula       : {s.formula}")
            if s.intermediates:
                parts = ", ".join(
                    f"{k}={v:.8e}" if isinstance(v, float) else f"{k}={v}"
                    for k, v in s.intermediates.items()
                )
                print(f"      intermediates : {parts}")
            if s.note:
                print(f"      note          : {s.note}")


def to_markdown(steps: list[DerivationStep]) -> str:
    lines = [
        "# EWT Zero-Parameter Derivation & SI Conversion Trace",
        "",
        "| ID | Layer | Status | Role | Quantity | Formula | Value | Unit | Reference | Rel. Error [%] |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | ---: | :--- | ---: | ---: |",
    ]
    for s in steps:
        ref_str = f"`{s.ref_value:.6e}`" if s.ref_value is not None else "-"
        err_str = f"{s.rel_err_pct:.5f}%" if s.rel_err_pct is not None else "-"
        lines.append(
            f"| {s.step_id} | {s.layer} | {s.status} | `{s.role}` | `{s.name}` | `{s.formula}` | "
            f"`{s.value:.9e}` | {s.unit} | {ref_str} | {err_str} |"
        )
    return "\n".join(lines) + "\n"


def to_json(steps: list[DerivationStep]) -> str:
    payload = [
        {
            "step_id": s.step_id,
            "layer": s.layer,
            "status": s.status,
            "role": s.role,
            "name": s.name,
            "formula": s.formula,
            "value": s.value,
            "unit": s.unit,
            "intermediates": s.intermediates,
            "ref_value": s.ref_value,
            "rel_err_pct": s.rel_err_pct,
            "note": s.note,
        }
        for s in steps
    ]
    return json.dumps(payload, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    trace = run_full_trace()
    compact = "--compact" in sys.argv
    print_trace(trace, show_intermediates=not compact)

    if "--md" in sys.argv:
        idx = sys.argv.index("--md")
        out_md = sys.argv[idx + 1] if idx + 1 < len(sys.argv) else "ewt_zero_param_trace.md"
        with open(out_md, "w", encoding="utf-8") as f:
            f.write(to_markdown(trace))
        print(f"\nSaved Markdown trace to: {out_md}")

    if "--json" in sys.argv:
        idx = sys.argv.index("--json")
        out_json = sys.argv[idx + 1] if idx + 1 < len(sys.argv) else "ewt_zero_param_trace.json"
        with open(out_json, "w", encoding="utf-8") as f:
            f.write(to_json(trace))
        print(f"\nSaved JSON trace to: {out_json}")
