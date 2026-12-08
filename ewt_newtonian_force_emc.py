#!/usr/bin/env python3
"""
From manuscript version: 5.5.1 or later
M4/EWT - Newtonian Force from EMC Push-Out with Fully Geometric G

OpenWave criterion:
    Gravity: Newton limit (GEM)

Purpose:
    Verify that the EMC field-overlap geometry recovers Newton's 1/r^2
    force law when the monopole amplitude A and the coupling K_emc are
    both built from the self-consistent geometric trinity G_geom,
    hbar_geom, lambda_l derived in the M4.7 emergence engine.

    The strength clause:

      circularity : discharged. G_geom is derived from BCC geometry
                    without re-entering through an input.
      accuracy    : stated and not met. The G_geom residual is 21.3x the
                    CODATA uncertainty on G.

Dimensional anchors:
    r_e, m_e, c are the measured anchors used to build the dimensionless
    geometric ratio. G_geom is a dimensionless ratio against c^2 r_e / m_e,
    not G from nothing. The anchors are named at the point of use.

Physics & Structural Identification:
1. Exact Domain Integration: mapped radial integration r = R/(1-t) over
   t in [0, 1) evaluates the pre-computed angular result J(r) = 4pi/r^2
   for r >= R.
2. Algebraic Identity: A = 2 G M / c^2 and K_emc = c^4 / (16 pi G) use
   the same G_geom, so G_geom cancels identically in F_EMC = F_Newton.
   The gate passes for any value of G_geom: it checks the normalization
   of A, K_emc and 4pi, not G_geom.
3. Residual Floor: the reported ~1.2e-5 % difference is accumulated
   floating-point roundoff of the midpoint summation over a constant
   integrand, not a physical residual.
"""

import math
import sys

try:
    from ewt_emergence_engine import (
        PI,
        C0,
        M_E,
        E_CHARGE_CODATA,
        G_CODATA,
        BCC_IDEAL_PROJECTION_LP,
        compute_alpha_geometric,
        derive_eps_M_from_BCC,
        derive_planck_charge_from_e,
        derive_neutrino_radius,
        derive_r_e_geometric,
        derive_lambda_l_geometric,
        gravity_sector,
    )
except ImportError:
    raise ImportError(
        "This module requires ewt_emergence_engine.py in the same directory."
    )

try:
    from ewt_table_export import (
        fmt_sci_md,
        fmt_sci_tex,
        get_output_format,
    )
except ImportError:
    raise ImportError(
        "This module requires ewt_table_export.py in the same directory."
    )

FORCE_GATE_TOL_PCT = 1e-3


# ----------------------------------------------------------------------
# 1. Geometric G from the self-consistent trinity
# ----------------------------------------------------------------------


def derive_G_geom():
    """Derive G_geom from the M4.7 self-consistent trinity.

    Returns
    -------
    dict with:
        G_geom        : derived gravitational constant [m^3 kg^-1 s^-2]
        lambda_l      : derived EMC lattice spacing [m]
        alpha_geom    : geometric fine-structure constant
        r_nu          : neutrino radius [m]
        r_e_geom      : geometric electron radius scale [m]
        N_geom        : effective geometric stiffness
        rel_err_vs_CODATA        : relative residual vs CODATA value
        rel_err_over_uncertainty : residual as a multiple of CODATA uncertainty
    """
    bcc = derive_eps_M_from_BCC(8.0 * PI**4)
    N_geom = bcc["N_geom"]
    eps_M = bcc["eps_M"]

    alpha_inv = compute_alpha_geometric(eps_M)
    alpha_geom = 1.0 / alpha_inv

    # Dimensional anchors r_e, m_e, c are named here at the point of use.
    q_P = derive_planck_charge_from_e(alpha_geom, E_CHARGE_CODATA)
    nu_res = derive_neutrino_radius(alpha_geom, q_P)
    r_nu = nu_res["r_nu"]
    r_e_geom = derive_r_e_geometric()

    lambda_l = derive_lambda_l_geometric(
        alpha_geom=alpha_geom,
        r_e=r_e_geom,
        r_nu=r_nu,
        N_geom=N_geom,
        L_p_geom=BCC_IDEAL_PROJECTION_LP,
        K_WC=10,
    )

    res = gravity_sector(
        alpha_geom=alpha_geom,
        r_nu=r_nu,
        N_geom=N_geom,
        L_p_geom=BCC_IDEAL_PROJECTION_LP,
        K_WC=10,
        lambda_l=lambda_l,
        r_e=r_e_geom,
        m_e=M_E,
        c0=C0,
    )
    G_geom = res["G_EWT"]

    rel_err = abs(G_geom - G_CODATA) / G_CODATA
    codata_uncertainty = 2.2e-5  # CODATA 2022 relative uncertainty on G
    rel_err_over_uncertainty = rel_err / codata_uncertainty

    return {
        "G_geom": G_geom,
        "lambda_l": lambda_l,
        "alpha_geom": alpha_geom,
        "r_nu": r_nu,
        "r_e_geom": r_e_geom,
        "N_geom": N_geom,
        "rel_err_vs_CODATA": rel_err,
        "rel_err_over_uncertainty": rel_err_over_uncertainty,
    }


# ----------------------------------------------------------------------
# 2. Exact-domain overlap integral & normalization mutations
# ----------------------------------------------------------------------


def compute_overlap_integral_exact_domain(
    A1, A2, R, num_pts=10000, ang_factor=4.0 * math.pi
):
    """Evaluate the spatial overlap integral I(R) over r in [R, inf)
    using the coordinate transformation t in [0, 1).
    """

    def overlap_integral_at(dist):
        dt = 1.0 / num_pts
        i_sum = 0.0

        for i in range(num_pts):
            t = (i + 0.5) * dt
            r = dist / (1.0 - t)
            dr_dt = dist / ((1.0 - t) * (1.0 - t))

            angular_integral = ang_factor / (r * r)
            i_sum += angular_integral * dr_dt * dt

        return A1 * A2 * i_sum

    dR = R * 1e-6
    i_plus = overlap_integral_at(R + dR)
    i_minus = overlap_integral_at(R - dR)

    f_numeric = -(i_plus - i_minus) / (2.0 * dR)
    return f_numeric


def _evaluate_force_case(
    G_geom: float,
    M1: float,
    M2: float,
    R: float,
    c: float,
    F_newton: float,
    ang_factor: float = 4.0 * math.pi,
    amp_scale: float = 1.0,
    coup_denom_factor: float = 16.0 * math.pi,
    num_pts: int = 10000,
) -> tuple[float, float, str]:
    """Compute F_emc, relative percentage difference against F_newton,
    and gate pass/fail status for a given normalization configuration.
    """
    A1 = amp_scale * (2.0 * G_geom * M1 / (c * c))
    A2 = amp_scale * (2.0 * G_geom * M2 / (c * c))
    f_numeric = compute_overlap_integral_exact_domain(
        A1, A2, R, num_pts=num_pts, ang_factor=ang_factor
    )
    k_emc = (c**4) / (coup_denom_factor * G_geom)
    f_emc = k_emc * f_numeric
    rel_diff_pct = abs(f_emc - F_newton) / F_newton * 100.0
    status = "PASS" if rel_diff_pct < FORCE_GATE_TOL_PCT else "FAIL"
    return f_emc, rel_diff_pct, status


def run_normalization_mutations(
    G_geom: float,
    M1: float,
    M2: float,
    R: float,
    c: float,
    F_newton: float,
    num_pts: int = 10000,
) -> list[dict]:
    """Run baseline and single-factor mutations for the normalization gate."""
    cases = [
        (
            "baseline",
            "Baseline",
            4.0 * math.pi,
            1.0,
            16.0 * math.pi,
        ),
        (
            "angular",
            "Angular factor",
            3.0 * math.pi,
            1.0,
            16.0 * math.pi,
        ),
        (
            "amplitude",
            "Monopole amplitude",
            4.0 * math.pi,
            0.5,
            16.0 * math.pi,
        ),
        (
            "coupling",
            "Coupling denominator",
            4.0 * math.pi,
            1.0,
            8.0 * math.pi,
        ),
    ]

    results = []
    for key, label, ang_factor, amp_scale, coup_denom_factor in cases:
        f_emc, rel_diff_pct, status = _evaluate_force_case(
            G_geom=G_geom,
            M1=M1,
            M2=M2,
            R=R,
            c=c,
            F_newton=F_newton,
            ang_factor=ang_factor,
            amp_scale=amp_scale,
            coup_denom_factor=coup_denom_factor,
            num_pts=num_pts,
        )
        results.append(
            {
                "key": key,
                "label": label,
                "F_emc": f_emc,
                "rel_diff_pct": rel_diff_pct,
                "status": status,
            }
        )
    return results


# ----------------------------------------------------------------------
# 3. Table exporters
# ----------------------------------------------------------------------


def _strip_tex_math(s: str) -> str:
    return s.replace(r"\(", "").replace(r"\)", "").strip("$")


def _format_sci_pct(val_pct: float, fmt: str = "tex", decimals: int = 3) -> str:
    mantissa, exp = f"{val_pct:.6e}".split("e")
    exp_int = int(exp)
    if fmt == "tex":
        return rf"${float(mantissa):.{decimals}f} \times 10^{{{exp_int}}}\%$"
    return f"{float(mantissa):.{decimals}f}e{exp_int}%"


def _format_fixed_pct(val_pct: float, fmt: str = "tex", decimals: int = 1) -> str:
    if fmt == "tex":
        return rf"${val_pct:.{decimals}f}\%$"
    return f"{val_pct:.{decimals}f}%"


def _fmt_num_with_unit_tex(val: float, unit_tex: str, decimals: int = 12) -> str:
    raw = _strip_tex_math(fmt_sci_tex(val, decimals))
    return f"${raw}{unit_tex}$"


def _build_tabular_tex(
    caption: str,
    label: str,
    col_spec: str,
    headers: list[str],
    rows: list[list[str]],
) -> str:
    header_line = " & ".join(f"\\textbf{{{h}}}" for h in headers) + r" \\"
    row_lines = [
        "\t\t" + " & ".join(cells) + r" \\"
        for cells in rows
    ]
    body = "\n".join(row_lines)
    return (
        "\\begin{table}[h!]\n"
        "\t\\centering\n"
        "\t\\small\n"
        f"\t\\caption{{{caption}}}\n"
        f"\t\\label{{{label}}}\n"
        f"\t\\begin{{tabular}}{{{col_spec}}}\n"
        "\t\t\\toprule\n"
        f"\t\t{header_line}\n"
        "\t\t\\midrule\n"
        f"{body}\n"
        "\t\t\\bottomrule\n"
        "\t\\end{tabular}\n"
        "\\end{table}"
    )


def _build_table_md(
    caption: str,
    headers: list[str],
    rows: list[list[str]],
) -> str:
    sep = ["---"] * len(headers)
    lines = [
        f"**{caption}**",
        "",
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(sep) + " |",
    ]
    for cells in rows:
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def export_newtonian_baseline(
    G_geom: float,
    F_emc: float,
    F_newton: float,
    rel_diff_pct: float,
    fmt: str = "tex",
) -> str:
    unit_N_tex = r"~\text{N}"
    unit_G_tex = r"~\text{m}^3~\text{kg}^{-1}~\text{s}^{-2}"
    g_raw = _strip_tex_math(fmt_sci_tex(G_geom, 15))

    if fmt == "tex":
        rows = [
            [r"$F_{\text{EMC}}$", _fmt_num_with_unit_tex(F_emc, unit_N_tex, 12)],
            [r"$F_{\text{Newton}}$", _fmt_num_with_unit_tex(F_newton, unit_N_tex, 12)],
            ["Relative difference", _format_sci_pct(rel_diff_pct, fmt="tex", decimals=3)],
        ]
        caption = (
            "Baseline gate for the Newtonian force from EMC field overlap.\n"
            "\t\tBoth $F_{\\text{EMC}}$ and $F_{\\text{Newton}}$ are built with\n"
            f"\t\t$G_{{\\text{{geom}}}} = {g_raw}{unit_G_tex}$."
        )
        return _build_tabular_tex(
            caption=caption,
            label="tab:newtonian_baseline",
            col_spec="lc",
            headers=["Quantity", "Value"],
            rows=rows,
        )

    rows_md = [
        ["F_EMC", f"{fmt_sci_md(F_emc, 12)} N"],
        ["F_Newton", f"{fmt_sci_md(F_newton, 12)} N"],
        ["Relative difference", _format_sci_pct(rel_diff_pct, fmt="md", decimals=3)],
    ]
    caption_md = (
        "Baseline gate for the Newtonian force from EMC field overlap. "
        f"Both F_EMC and F_Newton are built with G_geom = {fmt_sci_md(G_geom, 15)} m^3 kg^-1 s^-2."
    )
    return _build_table_md(
        caption=caption_md,
        headers=["Quantity", "Value"],
        rows=rows_md,
    )


def export_newtonian_mutations(
    mutation_results: list[dict],
    fmt: str = "tex",
) -> str:
    mutation_names = {
        "baseline": ("Baseline", "Baseline"),
        "angular": (
            r"Angular factor ($4\pi \to 3\pi$)",
            "Angular factor (4*pi -> 3*pi)",
        ),
        "amplitude": (
            r"Monopole amplitude ($2GM/c^2 \to GM/c^2$)",
            "Monopole amplitude (2GM/c^2 -> GM/c^2)",
        ),
        "coupling": (
            r"Coupling denominator ($16\pi \to 8\pi$)",
            "Coupling denominator (16*pi -> 8*pi)",
        ),
    }

    rows = []
    for item in mutation_results:
        key = item["key"]
        tex_name, md_name = mutation_names.get(key, (item["label"], item["label"]))
        name_cell = tex_name if fmt == "tex" else md_name
        rel_pct = item["rel_diff_pct"]
        if key == "baseline":
            diff_cell = _format_sci_pct(rel_pct, fmt=fmt, decimals=3)
        else:
            diff_cell = _format_fixed_pct(rel_pct, fmt=fmt, decimals=1)
        rows.append([name_cell, diff_cell, item["status"]])

    caption = (
        "Mutation test of the normalization-consistency gate. Each\n"
        "\t\tmutation changes a single normalization factor while keeping\n"
        "\t\tthe rest of the derivation unchanged."
        if fmt == "tex"
        else (
            "Mutation test of the normalization-consistency gate. Each "
            "mutation changes a single normalization factor while keeping "
            "the rest of the derivation unchanged."
        )
    )

    if fmt == "tex":
        return _build_tabular_tex(
            caption=caption,
            label="tab:newtonian_mutations",
            col_spec="llc",
            headers=["Mutation", "Observed relative difference", "Gate result"],
            rows=rows,
        )

    return _build_table_md(
        caption=caption,
        headers=["Mutation", "Observed relative difference", "Gate result"],
        rows=rows,
    )


# ----------------------------------------------------------------------
# 4. Main
# ----------------------------------------------------------------------


def _parse_export_format(argv: list[str]) -> str | None:
    for arg in argv[1:]:
        low = arg.lower()
        if low in ("-tex", "--tex", "tex"):
            return "tex"
        if low in ("-md", "--md", "md"):
            return "md"
    try:
        fmt = get_output_format()
        if fmt in ("tex", "md"):
            return fmt
    except Exception:
        pass
    return None


def main():
    export_fmt = _parse_export_format(sys.argv)

    print("[1/5] Deriving G_geom from the M4.7 self-consistent trinity...")
    geom = derive_G_geom()
    G_geom = geom["G_geom"]

    print(f"    G_geom             = {G_geom:.15e} m^3 kg^-1 s^-2")
    print(f"    lambda_l (derived) = {geom['lambda_l']:.15e} m")
    print(f"    alpha_geom         = {geom['alpha_geom']:.15f}")
    print(f"    r_nu               = {geom['r_nu']:.15e} m")
    print(f"    r_e_geom           = {geom['r_e_geom']:.15e} m")
    print(f"    N_geom             = {geom['N_geom']:.10f}")

    print("\n[2/5] Accuracy statement (strength clause, accuracy half)...")
    print(f"    G_CODATA            = {G_CODATA:.15e} m^3 kg^-1 s^-2")
    print(f"    relative residual   = {geom['rel_err_vs_CODATA']*100:.6f} %")
    print(f"    CODATA rel. unc. on G = 22 ppm (2.2e-5)")
    print(f"    residual / uncertainty = " f"{geom['rel_err_over_uncertainty']:.1f}x")
    print("    Note: r_e, m_e, c are the dimensional anchors. The derivation")
    print("          produces G_geom as a dimensionless ratio against")
    print("          c^2 r_e / m_e, not G from nothing.")

    print("\n[3/5] Loading physical parameters for the force test...")
    c = C0
    M1, M2 = 1.989e30, 5.972e24
    R = 1.495978707e11

    A1 = 2.0 * G_geom * M1 / (c * c)
    A2 = 2.0 * G_geom * M2 / (c * c)

    print(f"    c          = {c:.3f} m/s")
    print(f"    G_geom     = {G_geom:.15e} m^3 kg^-1 s^-2")
    print(f"    A1 (Sun)   = {A1:.3f} m")
    print(f"    A2 (Earth) = {A2:.3f} m")
    print(f"    R (1 AU)   = {R:.3e} m")

    print("\n[4/5] Performing mapped 3D spatial integration over [R, inf)...")
    F_numeric = compute_overlap_integral_exact_domain(A1, A2, R)

    print("\n[5/5] Converting field integral to physical force...")
    K_emc = c**4 / (16.0 * math.pi * G_geom)
    F_emc = K_emc * F_numeric

    F_newton = G_geom * M1 * M2 / (R * R)
    rel_diff = abs(F_emc - F_newton) / F_newton * 100.0

    mutation_results = run_normalization_mutations(
        G_geom=G_geom,
        M1=M1,
        M2=M2,
        R=R,
        c=c,
        F_newton=F_newton,
    )

    print(f"    |F_EMC| (numerical) = {F_emc:.12e} N")
    print(f"    |F_Newton|          = {F_newton:.12e} N")
    print(f"    Rel. diff.          = {rel_diff:.12e}%")

    for item in mutation_results[1:]:
        print(
            f"    Mutation [{item['label']}]: rel. diff = {item['rel_diff_pct']:.6f}% -> {item['status']}"
        )

    ok = rel_diff < FORCE_GATE_TOL_PCT
    if ok:
        print(
            "    RESULT: PASS (normalization of A, K_emc and 4pi consistent; G_geom cancels)"
        )
    else:
        print("    RESULT: FAIL")

    if export_fmt is not None:
        print()
        print(
            export_newtonian_baseline(
                G_geom=G_geom,
                F_emc=F_emc,
                F_newton=F_newton,
                rel_diff_pct=rel_diff,
                fmt=export_fmt,
            )
        )
        print()
        print(
            export_newtonian_mutations(
                mutation_results=mutation_results,
                fmt=export_fmt,
            )
        )

    return ok


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
    