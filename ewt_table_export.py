import sys


def get_output_format(argv=None) -> str:
    args = sys.argv[1:] if argv is None else argv
    if "-tex" in args or "--tex" in args:
        return "tex"
    if "-md" in args or "--md" in args:
        return "md"
    return "txt"


def fmt_sci_tex(val: float, digits: int = 10) -> str:
    mantissa, exp = f"{val:.{digits}e}".split("e")
    return rf"\({mantissa} \times 10^{{{int(exp)}}}\)"


def fmt_sci_md(val: float, digits: int = 10) -> str:
    return f"`{val:.{digits}e}`"


def render_tabularx(
    caption: str,
    label: str,
    col_spec: str,
    headers: list[str],
    rows: list[list[str]],
    note: str = "",
    fmt: str = "tex",
) -> str:
    if fmt == "md":
        lines = []
        if caption:
            lines.append(f"**{caption}**\n")
        lines.append("| " + " | ".join(headers) + " |")
        lines.append("| " + " | ".join("---" for _ in headers) + " |")
        for row in rows:
            clean = [c.replace(r"\(", "").replace(r"\)", "").replace(r"\textbf{", "**").replace("}", "**") for c in row]
            lines.append("| " + " | ".join(clean) + " |")
        if note:
            lines.append(f"\n_{note}_")
        return "\n".join(lines)

    lines = [
        r"\begin{table}[h]",
        r"	\centering",
        rf"	\caption{{{caption}}}",
        rf"	\label{{{label}}}",
        rf"	\begin{{tabularx}}{{\textwidth}}{{{col_spec}}}",
        r"		\toprule",
        "		" + " & ".join(rf"\textbf{{{h}}}" for h in headers) + r" \\",
        r"		\midrule",
    ]
    for idx, row in enumerate(rows):
        lines.append("		" + " & ".join(row) + r" \\")
        lines.append(r"		\midrule" if idx < len(rows) - 1 else r"		\bottomrule")
    if note:
        lines.extend([
            r"		\addlinespace",
            rf"		\multicolumn{{{len(headers)}}}{{l}}{{\small \textit{{{note}}}}}",
        ])
    lines.extend([
        r"	\end{tabularx}",
        r"\end{table}",
    ])
    return "\n".join(lines)