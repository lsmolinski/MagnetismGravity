#!/usr/bin/env python3
"""
ewt_zero_param_trace.py

Standalone audit script for Enhanced Energy Wave Theory (EWT).
Leaves existing scripts untouched and exposes three cleanly separated layers:
  1. zero_param_geom : Pure dimensionless ratios of the BCC vacuum lattice.
  2. anchor_scale    : Coupling to the empirical amplitude anchor (e_charge)
                       and structural length scales (r_nu, r_e, lambda_l).
  3. si_conversion   : Explicit multiplication by SI metric conversions
                       (c0, m_e, k_B) and external benchmark comparison.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import json
import math
import sys
from typing import Any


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

# SI metric unit conversions & empirical anchors (CODATA 2022 / COBE)
C0: float = 299_792_458.0                 # [m/s] space-time metric conversion
K_B: float = 1.380649e-23                 # [J/K] thermodynamic conversion
M_E: float = 9.1093837015e-31             # [kg] mass-scale conversion
E_CHARGE_ANCHOR: float = 1.602176634e-19  # [m] elementary charge wave amplitude
R_E_ANCHOR: float = 2.8179403262e-15      # [m] classical electron radius scale
T_CMB_ANCHOR: float = 2.7255              # [K] present CMB temperature (COBE/FIRAS)

# External reference benchmarks (never used as model inputs)
REF_ALPHA_INV: float = 137.035999084
REF_G: float = 6.674305e-11               # [m^3 kg^-1 s^-2]
REF_ALPHA_G: float = 1.75181e-45
REF_LAMBDA_L: float = 1.6162e-35          # [m]
REF_OMEGA_GAMMA: float = 5.402e-5
REF_R_INF: float = 10973731.568157        # [m^-1]
REF_A0: float = 5.29177210903e-11         # [m]
REF_LAMBDA_C: float = 2.42631023867e-12   # [m]

MPC_TO_M: float = 3.0856775814913673e22


@dataclass
class DerivationStep:
    step_id: str
    layer: str          # "zero_param_geom" | "anchor_scale" | "si_conversion"
    status: str         # "BCC_GEOMETRY" | "INPUT" | "DERIVED"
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


# =============================================================================
# 2. LAYER I: ZERO-PARAMETER DIMENSIONLESS BCC GEOMETRY
# =============================================================================

def run_zero_param_layer() -> tuple[list[DerivationStep], dict[str, float]]:
    steps: list[DerivationStep] = []

    def record(
        step_id: str,
        status: str,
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
        note="Purely geometric core of inverse fine-structure constant.",
    )

    # Step 2: BCC packing fraction, impedance, effective stiffness & magnetic deficit
    eta = record(
        "Z02",
        "BCC_GEOMETRY",
        "eta_BCC",
        "sqrt(3) * pi / 8",
        BCC_PACKING_FRACTION,
    )
    n_ideal = record(
        "Z03",
        "BCC_GEOMETRY",
        "N_ideal",
        "8 * pi^4",
        8.0 * (PI**4),
    )
    zeta = record(
        "Z04",
        "DERIVED",
        "zeta",
        "(1 - eta_BCC) / (eta_BCC * N_ideal)",
        (1.0 - eta) / (eta * n_ideal),
        intermediates={"1 - eta_BCC": 1.0 - eta, "eta_BCC * N_ideal": eta * n_ideal},
    )
    n_geom = record(
        "Z05",
        "DERIVED",
        "N_geom",
        "N_ideal * (1 - zeta)",
        n_ideal * (1.0 - zeta),
        intermediates={"N_ideal": n_ideal, "1 - zeta": 1.0 - zeta},
    )
    eps_m = record(
        "Z06",
        "DERIVED",
        "eps_M",
        "1 / (N_geom * pi^3)",
        1.0 / (n_geom * (PI**3)),
        intermediates={"N_geom": n_geom, "pi^3": PI**3},
    )

    # Step 3: Dimensionless fine-structure constant
    alpha_inv = record(
        "Z07",
        "DERIVED",
        "alpha_inv_geom",
        "A_pi - eps_M",
        a_pi - eps_m,
        intermediates={"A_pi": a_pi, "eps_M": eps_m},
        ref=REF_ALPHA_INV,
    )
    alpha_geom = record(
        "Z08",
        "DERIVED",
        "alpha_geom",
        "1 / (A_pi - eps_M)",
        1.0 / alpha_inv,
        intermediates={"alpha_inv_geom": alpha_inv},
        ref=1.0 / REF_ALPHA_INV,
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
    )
    delta_imp = (1.0 - g_v) * (SQRT2 - 1.0)
    s_tot = record(
        "Z10",
        "DERIVED",
        "S_tot",
        "S_proj + e + (1 - g_v)*(sqrt(2) - 1)",
        s_proj + s_exp + delta_imp,
        intermediates={"S_proj": s_proj, "S_exp": s_exp, "delta_imp": delta_imp},
    )

    # Step 5: Natural-unit charge amplitude ratio & unified dilution X_eff
    e_nat = record(
        "Z11",
        "DERIVED",
        "e_charge_natural",
        "sqrt(alpha_geom) / (100 * S_tot)",
        math.sqrt(alpha_geom) / (100.0 * s_tot),
        intermediates={"sqrt_alpha_geom": math.sqrt(alpha_geom), "100*S_tot": 100.0 * s_tot},
        note="Dimensionless amplitude ratio in natural units (r_e = 1, c = 1, m_e = 1).",
    )
    c_unif = record(
        "Z12",
        "DERIVED",
        "C_Unif",
        "1/K_WC + 1 + alpha_geom / (pi * L_p_geom)",
        (1.0 / BCC_WAVE_CENTRES) + 1.0 + (alpha_geom / (PI * BCC_IDEAL_PROJECTION_LP)),
        intermediates={
            "1/K_WC": 1.0 / BCC_WAVE_CENTRES,
            "alpha_geom/(pi*L_p)": alpha_geom / (PI * BCC_IDEAL_PROJECTION_LP),
            "L_p_geom": BCC_IDEAL_PROJECTION_LP,
        },
    )
    x_eff = record(
        "Z13",
        "DERIVED",
        "X_eff",
        "A_pi * 3 * K_WC * sqrt(2) / C_Unif",
        (a_pi * 3.0 * BCC_WAVE_CENTRES * SQRT2) / c_unif,
        intermediates={"numerator": a_pi * 3.0 * BCC_WAVE_CENTRES * SQRT2, "C_Unif": c_unif},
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
        "e_charge_natural": e_nat,
        "C_Unif": c_unif,
        "X_eff": x_eff,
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
    a_pi = geom["A_pi"]
    n_geom = geom["N_geom"]
    x_eff = geom["X_eff"]
    eps_m = geom["eps_M"]

    record(
        "S01",
        "INPUT",
        "e_charge",
        "empirical amplitude anchor",
        e_charge,
        "m",
        note="Sole empirical amplitude anchor setting absolute lattice length scale.",
    )
    q_p = record(
        "S02",
        "DERIVED",
        "q_P",
        "e_charge / sqrt(alpha_geom)",
        e_charge / math.sqrt(alpha_geom),
        "m",
        intermediates={"e_charge": e_charge, "sqrt_alpha_geom": math.sqrt(alpha_geom)},
    )
    r_nu = record(
        "S03",
        "DERIVED",
        "r_nu",
        "q_P * S_tot",
        q_p * s_tot,
        "m",
        intermediates={"q_P": q_p, "S_tot": s_tot},
    )
    r_e_struct = record(
        "S04",
        "DERIVED",
        "r_e_from_nu",
        "100 * r_nu",
        100.0 * r_nu,
        "m",
        intermediates={"r_nu": r_nu, "r_e_anchor": r_e_anchor},
        ref=r_e_anchor,
        note="Structural 100:1 scaling relation compared against CODATA r_e.",
    )

    # Analytic mass-cancelled fundamental EMC length lambda_l
    r_nu_factor = (r_nu / (2.0 * EULER)) ** 1.5
    bracket = (r_e_struct**2 * math.sqrt(x_eff)) / (
        alpha_geom * (a_pi**4) * (n_geom**3) * BCC_WAVE_CENTRES * r_nu_factor
    )
    lambda_l = record(
        "S05",
        "DERIVED",
        "lambda_l",
        "[r_e^2 * sqrt(X_eff) / (alpha_geom * A_pi^4 * N_geom^3 * K_WC * (r_nu/(2e))^(3/2))]^2",
        bracket**2,
        "m",
        intermediates={
            "r_e_anchor": r_e_anchor,
            "r_nu": r_nu,
            "r_nu_factor": r_nu_factor,
            "bracket": bracket,
        },
        ref=REF_LAMBDA_L,
        note="Electron mass m_e cancels identically in hbar * G.",
    )

    n_nu_stat = record(
        "S06",
        "DERIVED",
        "N_nu_statutory",
        "(r_nu / (2 * lambda_l * e))^3",
        (r_nu / (2.0 * lambda_l * EULER)) ** 3,
        "1",
        intermediates={"r_nu": r_nu, "2*lambda_l*e": 2.0 * lambda_l * EULER},
    )
    n_nu_eff = record(
        "S07",
        "DERIVED",
        "N_nu_eff",
        "N_nu_statutory / X_eff",
        n_nu_stat / x_eff,
        "1",
        intermediates={"N_nu_statutory": n_nu_stat, "X_eff": x_eff},
    )

    # Dimensionless gravitational coupling alpha_G
    denom_geom = (a_pi**4) * (n_geom**3) * BCC_WAVE_CENTRES * math.sqrt(n_nu_eff)
    alpha_g_geom = record(
        "S08",
        "DERIVED",
        "alpha_G_geom",
        "alpha_geom / (A_pi^4 * N_geom^3 * K_WC * sqrt(N_nu_eff))",
        alpha_geom / denom_geom,
        "1",
        intermediates={"alpha_geom": alpha_geom, "denom_geom": denom_geom},
        ref=REF_ALPHA_G,
        note="Dimensionless coupling; m_e and r_e cancel out.",
    )
    alpha_g_pure_bcc = record(
        "S09",
        "DERIVED",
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
        note="Pure BCC lattice expression without alpha_geom, m_e, or r_e.",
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
    }
    return steps, state


# =============================================================================
# 4. LAYER III: EXPLICIT SI METRIC CONVERSION LAYER
# =============================================================================

def run_si_conversion_layer(
    geom: dict[str, float],
    scales: dict[str, float],
    c0: float = C0,
    m_e: float = M_E,
    k_b: float = K_B,
    t_cmb: float = T_CMB_ANCHOR,
) -> tuple[list[DerivationStep], dict[str, float]]:
    steps: list[DerivationStep] = []

    def record(
        step_id: str,
        status: str,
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
    a_pi = geom["A_pi"]
    n_geom = geom["N_geom"]
    r_e = scales["r_e_from_nu"]
    n_nu_eff = scales["N_nu_eff"]

    record("SI01", "INPUT", "c0", "space-time metric conversion", c0, "m/s")
    record("SI02", "INPUT", "m_e", "mass-scale metric conversion", m_e, "kg")
    record("SI03", "INPUT", "k_B", "thermodynamic metric conversion", k_b, "J/K")

    hbar_geom = record(
        "SI04",
        "DERIVED",
        "hbar_geom",
        "(m_e * c0 * r_e) / alpha_geom",
        (m_e * c0 * r_e) / alpha_geom,
        "J s",
        intermediates={"m_e * c0 * r_e": m_e * c0 * r_e, "alpha_geom": alpha_geom},
        note="Converts structural length r_e and alpha_geom into SI action units; scales linearly with m_e.",
    )
    g_base = record(
        "SI05",
        "DERIVED",
        "G_Base",
        "(c0^2 * r_e) / m_e",
        (c0**2 * r_e) / m_e,
        "m^3 kg^-1 s^-2",
        intermediates={"c0^2": c0**2, "r_e": r_e, "m_e": m_e},
        note="Base soliton scale in SI units via metric conversions c0 and m_e (scales as 1/m_e).",
    )
    suppression = (1.0 / a_pi) * ((1.0 / (n_geom * a_pi)) ** 3) * (
        1.0 / (BCC_WAVE_CENTRES * math.sqrt(n_nu_eff))
    )
    g_ewt = record(
        "SI06",
        "DERIVED",
        "G_EWT",
        "G_Base * [A_pi^4 * N_geom^3 * K_WC * sqrt(N_nu_eff)]^-1",
        g_base * suppression,
        "m^3 kg^-1 s^-2",
        intermediates={"G_Base": g_base, "geometric_suppression": suppression},
        ref=REF_G,
        note="SI Newton constant obtained by scaling G_Base by geometric/L^(3/2) factor with X_eff^(-1/2) weight.",
    )
    alpha_g_si_check = record(
        "SI07",
        "DERIVED",
        "alpha_G_SI_check",
        "(G_EWT * m_e^2) / (hbar_geom * c0)",
        (g_ewt * (m_e**2)) / (hbar_geom * c0),
        "1",
        intermediates={"G_EWT * m_e^2": g_ewt * (m_e**2), "hbar_geom * c0": hbar_geom * c0},
        ref=REF_ALPHA_G,
        note="Cross-check: SI conversions c0, m_e, and r_e cancel back to alpha_G_geom.",
    )
    lambda_l_geom = record(
        "SI08",
        "DERIVED",
        "lambda_l_geom",
        "sqrt(hbar_geom * G_EWT / c0^3)",
        math.sqrt((hbar_geom * g_ewt) / (c0**3)),
        "m",
        intermediates={"hbar_geom * G_EWT": hbar_geom * g_ewt, "c0^3": c0**3},
        ref=REF_LAMBDA_L,
        note="SI-derived fundamental length scale computed directly from hbar_geom, G_EWT, and c0 (m_e cancels).",
    )

    r_inf = record(
        "SI09",
        "DERIVED",
        "R_inf",
        "alpha_geom^3 / (4 * pi * r_e)",
        (alpha_geom**3) / (4.0 * PI * r_e),
        "m^-1",
        intermediates={"alpha_geom^3": alpha_geom**3, "4*pi*r_e": 4.0 * PI * r_e},
        ref=REF_R_INF,
        note="Standard atomic/QED scaling relation evaluated with alpha_geom and r_e (consistency check vs CODATA).",
    )
    a0 = record(
        "SI10",
        "DERIVED",
        "a0",
        "r_e / alpha_geom^2",
        r_e / (alpha_geom**2),
        "m",
        intermediates={"r_e": r_e, "alpha_geom^2": alpha_geom**2},
        ref=REF_A0,
        note="Standard Bohr-radius scaling identity evaluated with r_e and alpha_geom (consistency check vs CODATA).",
    )
    lambda_c = record(
        "SI11",
        "DERIVED",
        "lambda_C",
        "(2 * pi * r_e) / alpha_geom",
        (2.0 * PI * r_e) / alpha_geom,
        "m",
        intermediates={"2*pi*r_e": 2.0 * PI * r_e, "alpha_geom": alpha_geom},
        ref=REF_LAMBDA_C,
        note="Standard Compton-wavelength identity evaluated with r_e and alpha_geom (consistency check vs CODATA).",
    )

    t_p_rest_k = (m_e * (c0**2)) / k_b
    t_p_geom_factor = (
        math.sqrt(a_pi / alpha_geom)
        * ((n_geom * a_pi) ** 1.5)
        * math.sqrt(BCC_WAVE_CENTRES * math.sqrt(n_nu_eff))
    )
    t_p = record(
        "SI12",
        "DERIVED",
        "T_P",
        "(1 / k_B) * sqrt(hbar_geom * c0^5 / G_EWT)",
        (1.0 / k_b) * math.sqrt((hbar_geom * (c0**5)) / g_ewt),
        "K",
        intermediates={
            "(m_e*c0^2)/k_B [K]": t_p_rest_k,
            "geom_factor_eq13": t_p_geom_factor,
            "T_P_from_eq13 [K]": t_p_rest_k * t_p_geom_factor,
        },
        note="Carries SI conversions (m_e, c0, k_B); matches explicit factored form in Eq. (Tp_geom).",
    )
    h_factor = 8.0 * ((2.0 * PI) ** 2)
    r_h = record(
        "SI13",
        "DERIVED",
        "R_H",
        "lambda_l_geom * (T_P / T_cmb)^2 / (32 * pi^2)",
        lambda_l_geom * ((t_p / t_cmb) ** 2) / h_factor,
        "m",
        intermediates={
            "lambda_l_geom": lambda_l_geom,
            "(T_P/T_cmb)^2": (t_p / t_cmb) ** 2,
            "32*pi^2": h_factor,
        },
        note="Conditional horizon scale estimate anchored to T_CMB_ANCHOR and (T_P / T_cmb)^2 scaling.",
    )
    h_0_si = c0 / r_h
    h_0 = record(
        "SI14",
        "DERIVED",
        "H_0",
        "(c0 / R_H) * Mpc_m / 1000",
        h_0_si * MPC_TO_M / 1000.0,
        "km s^-1 Mpc^-1",
        intermediates={"H_0_si [1/s]": h_0_si, "R_H": r_h},
        note="Derived directly from R_H and c0; inherits conditional status of SI13.",
    )
    s_horizon = record(
        "SI15",
        "DERIVED",
        "S_horizon",
        "pi * (R_H / lambda_l_geom)^2",
        PI * ((r_h / lambda_l_geom) ** 2),
        "1",
        intermediates={"R_H / lambda_l_geom": r_h / lambda_l_geom},
        note="Horizon area-to-Planck-area ratio using SI-derived lambda_l_geom; inherits conditional status of SI13.",
    )
    rho_gamma = ((PI**2) * (k_b**4) / (15.0 * (hbar_geom**3) * (c0**3))) * (t_cmb**4)
    rho_crit = (3.0 * (h_0_si**2) * (c0**2)) / (8.0 * PI * g_ewt)
    omega_gamma = record(
        "SI16",
        "DERIVED",
        "Omega_gamma",
        "rho_gamma / rho_crit",
        rho_gamma / rho_crit,
        "1",
        intermediates={"rho_gamma [J/m^3]": rho_gamma, "rho_crit [J/m^3]": rho_crit},
        ref=REF_OMEGA_GAMMA,
        note="Standard radiation density ratio evaluated with T_CMB_ANCHOR, H_0, and G_EWT.",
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
        "R_H": r_h,
        "H_0": h_0,
        "S_horizon": s_horizon,
        "Omega_gamma": omega_gamma,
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
            print(f"{'ID':<5} {'Status':<13} {'Quantity':<18} {'Value':>18} {'Unit':<16} {'Ref':>14} {'Err %':>9}")
            print("-" * 98)

        ref_str = f"{s.ref_value:.6e}" if s.ref_value is not None else "-"
        err_str = f"{s.rel_err_pct:.5f}" if s.rel_err_pct is not None else "-"
        print(
            f"{s.step_id:<5} {s.status:<13} {s.name:<18} {s.value:18.9e} "
            f"{s.unit:<16} {ref_str:>14} {err_str:>9}"
        )
        if show_intermediates:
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
        "| ID | Layer | Status | Quantity | Formula | Value | Unit | Reference | Rel. Error [%] |",
        "| :--- | :--- | :--- | :--- | :--- | ---: | :--- | ---: | ---: |",
    ]
    for s in steps:
        ref_str = f"`{s.ref_value:.6e}`" if s.ref_value is not None else "-"
        err_str = f"{s.rel_err_pct:.5f}%" if s.rel_err_pct is not None else "-"
        lines.append(
            f"| {s.step_id} | {s.layer} | {s.status} | `{s.name}` | `{s.formula}` | "
            f"`{s.value:.9e}` | {s.unit} | {ref_str} | {err_str} |"
        )
    return "\n".join(lines) + "\n"


def to_json(steps: list[DerivationStep]) -> str:
    payload = [
        {
            "step_id": s.step_id,
            "layer": s.layer,
            "status": s.status,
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