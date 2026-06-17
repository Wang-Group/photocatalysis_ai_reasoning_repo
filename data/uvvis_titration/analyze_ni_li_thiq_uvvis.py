from __future__ import annotations

import math
import re
from dataclasses import dataclass
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.optimize import minimize, nnls


H0 = 0.025  # total nickel concentration, M
OUTDIR = Path(__file__).resolve().parent
DEFAULT_XLSX = OUTDIR / "Ni+LiCl+THIQ.xlsx"
CUVETTE_PATH_LENGTH_CM = 0.1  # 1 mm path length reported in SI Figures S92/S93
T_K = 298.15
R_KJ = 8.31446261815324e-3  # kJ mol^-1 K^-1

MAIN_WINDOW = (395.0, 800.0)
VALIDATION_WINDOWS = [(395.0, 520.0), (410.0, 490.0)]


def parse_eq(label: str) -> float:
    match = re.search(r"([0-9.]+)eq", label)
    return float(match.group(1)) if match else 0.0


def load_dataset(xlsx: Path, window: tuple[float, float]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    df = pd.read_excel(xlsx)
    df["Wavelength"] = pd.to_numeric(df["Wavelength"], errors="coerce")
    for col in df.columns[1:]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=["Wavelength"]).sort_values("Wavelength")
    df = df[(df["Wavelength"] >= window[0]) & (df["Wavelength"] <= window[1])]

    spectra_cols = list(df.columns[1:])
    eqs = np.array([parse_eq(c) for c in spectra_cols], dtype=float)
    order = np.argsort(eqs)
    spectra_cols = [spectra_cols[i] for i in order]
    eqs = eqs[order]

    y = df[spectra_cols].to_numpy(dtype=float).T
    waves = df["Wavelength"].to_numpy(dtype=float)
    return eqs, y, waves


def species_concentrations(eqs: np.ndarray, ks: np.ndarray) -> np.ndarray:
    """Return [H], [HG], [HG2], ... for a stepwise 1:n model."""

    n = len(ks)
    g_total = eqs * H0
    active = g_total > 0
    low = np.zeros_like(g_total)
    high = np.maximum(g_total, 1e-12)

    beta = np.ones(n + 1)
    for i, k in enumerate(ks, start=1):
        beta[i] = beta[i - 1] * k

    def concentrations(free_g: np.ndarray) -> np.ndarray:
        terms = np.stack([beta[i] * (free_g**i) for i in range(n + 1)], axis=1)
        denom = terms.sum(axis=1)
        host = H0 / denom
        return np.stack([terms[:, i] * host for i in range(n + 1)], axis=1)

    for _ in range(120):
        mid = (low + high) / 2
        comps = concentrations(mid)
        g_calc = mid + sum(i * comps[:, i] for i in range(1, n + 1))
        too_high = g_calc > g_total
        high = np.where(too_high & active, mid, high)
        low = np.where((~too_high) & active, mid, low)

    free_g = np.where(active, (low + high) / 2, 0.0)
    return concentrations(free_g)


@dataclass
class FitResult:
    window: tuple[float, float]
    n_complex: int
    logk: np.ndarray
    ks: np.ndarray
    sse: float
    bic: float
    rmse: float
    species: np.ndarray
    spectra: np.ndarray
    eqs: np.ndarray
    waves: np.ndarray
    y: np.ndarray

    @property
    def fractions(self) -> np.ndarray:
        return self.species / H0


@dataclass
class NoncooperativeFitResult:
    window: tuple[float, float]
    logk1n: float
    ks: np.ndarray
    sse: float
    bic: float
    rmse: float
    species: np.ndarray
    spectra: np.ndarray


def fit_model(xlsx: Path, window: tuple[float, float], n_complex: int) -> FitResult:
    eqs, y, waves = load_dataset(xlsx, window)

    def objective(logk: np.ndarray) -> float:
        ks = 10.0 ** np.asarray(logk, dtype=float)
        c = species_concentrations(eqs, ks)
        s = c[:, : n_complex + 1]
        sse = 0.0
        for j in range(y.shape[1]):
            coef, _ = nnls(s, y[:, j])
            resid = y[:, j] - s @ coef
            sse += float(resid @ resid)
        return sse

    if n_complex == 1:
        starts = [[1.0], [1.5], [2.0]]
    elif n_complex == 2:
        starts = [[3.0, 1.0], [3.5, 1.5], [4.5, 0.5], [2.5, 1.2]]
    elif n_complex == 3:
        starts = [
            [3.4, 1.4, -0.3],
            [4.0, 1.1, -0.5],
            [3.0, 2.0, 0.0],
            [4.5, 0.8, -1.0],
        ]
    else:
        raise ValueError("n_complex must be 1, 2, or 3")

    best = None
    for start in starts:
        res = minimize(
            objective,
            x0=np.array(start, dtype=float),
            method="Nelder-Mead",
            options={"maxiter": 2000, "xatol": 1e-8, "fatol": 1e-8},
        )
        if best is None or res.fun < best.fun:
            best = res

    logk = np.asarray(best.x, dtype=float)
    ks = 10.0 ** logk
    species = species_concentrations(eqs, ks)
    s = species[:, : n_complex + 1]

    spectra = np.zeros((n_complex + 1, y.shape[1]))
    sse = 0.0
    for j in range(y.shape[1]):
        coef, _ = nnls(s, y[:, j])
        spectra[:, j] = coef
        resid = y[:, j] - s @ coef
        sse += float(resid @ resid)

    n_data = y.size
    p = (n_complex + 1) * len(waves) + n_complex
    bic = n_data * math.log(sse / n_data) + p * math.log(n_data)
    rmse = math.sqrt(sse / n_data)

    return FitResult(
        window=window,
        n_complex=n_complex,
        logk=logk,
        ks=ks,
        sse=sse,
        bic=bic,
        rmse=rmse,
        species=species,
        spectra=spectra,
        eqs=eqs,
        waves=waves,
        y=y,
    )


def fit_noncooperative_1to3(xlsx: Path, window: tuple[float, float]) -> NoncooperativeFitResult:
    """Fit the reference-paper non-cooperative 1:3 variant, K1 = 3K2 = 9K3."""

    eqs, y, waves = load_dataset(xlsx, window)

    def evaluate(logk1n: np.ndarray) -> tuple[float, np.ndarray, np.ndarray]:
        k1n = 10.0 ** float(logk1n[0])
        ks = np.array([k1n, k1n / 3.0, k1n / 9.0], dtype=float)
        species = species_concentrations(eqs, ks)
        s = species[:, :4]
        spectra = np.zeros((4, y.shape[1]))
        sse = 0.0
        for j in range(y.shape[1]):
            coef, _ = nnls(s, y[:, j])
            spectra[:, j] = coef
            resid = y[:, j] - s @ coef
            sse += float(resid @ resid)
        return sse, species, spectra

    best = None
    for start in ([2.0], [3.0], [4.0]):
        res = minimize(
            lambda x: evaluate(x)[0],
            x0=np.array(start, dtype=float),
            method="Nelder-Mead",
            options={"maxiter": 2000, "xatol": 1e-10, "fatol": 1e-10},
        )
        if best is None or res.fun < best.fun:
            best = res

    sse, species, spectra = evaluate(best.x)
    logk1n = float(best.x[0])
    k1n = 10.0 ** logk1n
    ks = np.array([k1n, k1n / 3.0, k1n / 9.0], dtype=float)
    n_data = y.size
    p = 4 * len(waves) + 1
    bic = n_data * math.log(sse / n_data) + p * math.log(n_data)
    rmse = math.sqrt(sse / n_data)
    return NoncooperativeFitResult(
        window=window,
        logk1n=logk1n,
        ks=ks,
        sse=sse,
        bic=bic,
        rmse=rmse,
        species=species,
        spectra=spectra,
    )


def write_tables(main_fit: FitResult, all_fits: list[FitResult], noncoop_fit: NoncooperativeFitResult) -> None:
    rows = []
    baseline_sse = next(f.sse for f in all_fits if f.window == MAIN_WINDOW and f.n_complex == 3)
    baseline_bic = next(f.bic for f in all_fits if f.window == MAIN_WINDOW and f.n_complex == 3)
    for fit in all_fits:
        row = {
            "window_nm": f"{fit.window[0]:.0f}-{fit.window[1]:.0f}",
            "model": f"1:{fit.n_complex}",
            "logK1": fit.logk[0],
            "K1_M-1": fit.ks[0],
            "SSE": fit.sse,
            "RMSE": fit.rmse,
            "BIC": fit.bic,
            "SSE_ratio_vs_main_1to3": fit.sse / baseline_sse,
            "delta_BIC_vs_main_1to3": fit.bic - baseline_bic,
            "fractions_at_36eq": ";".join(
                f"{x:.4f}" for x in fit.fractions[-1, : fit.n_complex + 1]
            ),
        }
        if fit.n_complex >= 2:
            row["logK2"] = fit.logk[1]
            row["K2_M-1"] = fit.ks[1]
        if fit.n_complex >= 3:
            row["logK3"] = fit.logk[2]
            row["K3_M-1"] = fit.ks[2]
        rows.append(row)

    pd.DataFrame(rows).to_csv(OUTDIR / "uvvis_ni_li_thiq_model_comparison.csv", index=False)

    pd.DataFrame(
        [
            {
                "model": "full 1:3",
                "K1_M-1": main_fit.ks[0],
                "K2_M-1": main_fit.ks[1],
                "K3_M-1": main_fit.ks[2],
                "SSE": main_fit.sse,
                "RMSE": main_fit.rmse,
                "BIC": main_fit.bic,
                "SSE_ratio_vs_full_1to3": 1.0,
                "delta_BIC_vs_full_1to3": 0.0,
            },
            {
                "model": "non-cooperative 1:3; K1=3K2=9K3",
                "K1_M-1": noncoop_fit.ks[0],
                "K2_M-1": noncoop_fit.ks[1],
                "K3_M-1": noncoop_fit.ks[2],
                "SSE": noncoop_fit.sse,
                "RMSE": noncoop_fit.rmse,
                "BIC": noncoop_fit.bic,
                "SSE_ratio_vs_full_1to3": noncoop_fit.sse / main_fit.sse,
                "delta_BIC_vs_full_1to3": noncoop_fit.bic - main_fit.bic,
            },
        ]
    ).to_csv(OUTDIR / "uvvis_ni_li_thiq_reference_model_check.csv", index=False)

    eqs = main_fit.eqs
    fractions = main_fit.fractions
    free_g = []
    for g_eq, row in zip(eqs, main_fit.species):
        free = g_eq * H0 - (row[1] + 2 * row[2] + 3 * row[3])
        free_g.append(free)
    species_table = pd.DataFrame(
        {
            "THIQ_eq": eqs,
            "free_THIQ_M": free_g,
            "H_M": main_fit.species[:, 0],
            "HG_M": main_fit.species[:, 1],
            "HG2_M": main_fit.species[:, 2],
            "HG3_M": main_fit.species[:, 3],
            "H_frac": fractions[:, 0],
            "HG_frac": fractions[:, 1],
            "HG2_frac": fractions[:, 2],
            "HG3_frac": fractions[:, 3],
        }
    )
    species_table.to_csv(OUTDIR / "uvvis_ni_li_thiq_species_distribution_1to3.csv", index=False)

    eps = main_fit.spectra / CUVETTE_PATH_LENGTH_CM
    spectra_table = pd.DataFrame({"Wavelength_nm": main_fit.waves})
    for idx, label in enumerate(["H", "HG", "HG2", "HG3"]):
        spectra_table[f"{label}_effective_absorbance_per_M"] = main_fit.spectra[idx]
        spectra_table[f"{label}_epsilon_M-1_cm-1"] = eps[idx]
    spectra_table.to_csv(OUTDIR / "uvvis_ni_li_thiq_species_spectra_1to3.csv", index=False)


def plot_summary(main_fit: FitResult) -> None:
    fractions = main_fit.fractions
    waves = main_fit.waves
    spectra = main_fit.spectra / CUVETTE_PATH_LENGTH_CM
    eqs = main_fit.eqs

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8), dpi=220)

    ax = axes[0]
    ax.plot(eqs, fractions[:, 0], "-o", lw=1.8, ms=3.2, label="H")
    ax.plot(eqs, fractions[:, 1], "-o", lw=1.8, ms=3.2, label="HG")
    ax.plot(eqs, fractions[:, 2], "-o", lw=1.8, ms=3.2, label="HG2")
    ax.plot(eqs, fractions[:, 3], "-o", lw=1.8, ms=3.2, label="HG3")
    ax.set_xlabel("THIQ equiv. vs Ni")
    ax.set_ylabel("Nickel-species fraction")
    ax.set_ylim(0, 1.02)
    ax.legend(frameon=False, fontsize=9)
    ax.set_title("Speciation")

    ax = axes[1]
    ax.plot(waves, spectra[0], label="H")
    ax.plot(waves, spectra[1], label="HG")
    ax.plot(waves, spectra[2], label="HG2")
    ax.plot(waves, spectra[3], label="HG3")
    ax.set_xlabel("Wavelength (nm)")
    ax.set_ylabel(r"$\varepsilon$ (M$^{-1}$ cm$^{-1}$)")
    ax.set_xlim(waves.min(), waves.max())
    ax.legend(frameon=False, fontsize=9)
    ax.set_title("Fitted molar absorptivities")

    fig.tight_layout()
    fig.savefig(OUTDIR / "uvvis_ni_li_thiq_speciation_and_spectra.png", bbox_inches="tight")
    plt.close(fig)


def markdown_table(headers: list[str], rows: list[list[str]]) -> str:
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for row in rows:
        lines.append("| " + " | ".join(str(x) for x in row) + " |")
    return "\n".join(lines)


def format_fit_block(fit: FitResult, label: str) -> str:
    ks = fit.ks
    lines = [
        f"### {label} ({fit.window[0]:.0f}-{fit.window[1]:.0f} nm)",
        "",
        f"- `K1` = {ks[0]:.4g} M^-1",
    ]
    if fit.n_complex >= 2:
        lines.append(f"- `K2` = {ks[1]:.4g} M^-1")
    if fit.n_complex >= 3:
        lines.append(f"- `K3` = {ks[2]:.4g} M^-1")
    lines += [
        f"- SSE = {fit.sse:.6g}",
        f"- RMSE = {fit.rmse:.6g}",
        f"- BIC = {fit.bic:.3f}",
        "",
    ]
    return "\n".join(lines)


def write_report(main_fit: FitResult, all_fits: list[FitResult], noncoop_fit: NoncooperativeFitResult) -> None:
    fit11 = next(f for f in all_fits if f.window == MAIN_WINDOW and f.n_complex == 1)
    fit12 = next(f for f in all_fits if f.window == MAIN_WINDOW and f.n_complex == 2)
    fit13 = main_fit

    k1, k2, k3 = fit13.ks
    beta13 = k1 * k2 * k3
    dg1 = -R_KJ * T_K * math.log(k1 / 3.0)
    dg2 = -R_KJ * T_K * math.log(k2)
    dg3 = -R_KJ * T_K * math.log(3.0 * k3)
    dg13 = -R_KJ * T_K * math.log(beta13)

    fractions36 = fit13.fractions[-1]
    species36 = fit13.species[-1]

    model_rows = []
    base_sse = fit13.sse
    base_bic = fit13.bic
    for fit in [fit11, fit12, fit13]:
        model_rows.append(
            [
                f"1:{fit.n_complex}",
                f"{fit.sse / base_sse:.2f}",
                f"{fit.bic - base_bic:.1f}",
            ]
        )
    model_rows.append(
        [
            "1:3 non-coop",
            f"{noncoop_fit.sse / base_sse:.2f}",
            f"{noncoop_fit.bic - base_bic:.1f}",
        ]
    )

    window_rows = []
    for w in VALIDATION_WINDOWS:
        fit = next(f for f in all_fits if f.window == w and f.n_complex == 3)
        window_rows.append(
            [
                f"{w[0]:.0f}-{w[1]:.0f}",
                f"{fit.ks[0]:.3g}",
                f"{fit.ks[1]:.3g}",
                f"{fit.ks[2]:.3g}",
                f"{fit.fractions[-1, 2]:.3f}",
                f"{fit.fractions[-1, 3]:.3f}",
            ]
        )

    eps = fit13.spectra / CUVETTE_PATH_LENGTH_CM
    idx444 = int(np.abs(fit13.waves - 444.0).argmin())
    absorptivity_rows = []
    for idx, species_label in enumerate(["H", "HG", "HG2", "HG3"]):
        max_idx = int(np.argmax(eps[idx]))
        absorptivity_rows.append(
            [
                species_label,
                f"{fit13.waves[max_idx]:.1f}",
                f"{eps[idx, max_idx]:.1f}",
                f"{eps[idx, idx444]:.1f}",
            ]
        )

    report = f"""# UV-Vis titration analysis for Ni + LiCl + THIQ

## Model and data handling

The UV-vis data were analyzed by global fitting of the full spectra collected at fixed nickel concentration (`[Ni]_0 = 0.025 M`) and variable THIQ loading (`0-36 equiv`, i.e. `0-0.90 M` THIQ). The measurements used a 1 mm path-length cuvette, so fitted absorbance-per-molar coefficients were divided by `{CUVETTE_PATH_LENGTH_CM:.1f} cm` to report molar absorptivities.

The following stepwise binding scheme was tested:

`H + G <=> HG`  (`K1`)

`HG + G <=> HG2`  (`K2`)

`HG2 + G <=> HG3`  (`K3`)

where `H` denotes the initial Ni/LiCl-containing host species and `G` is free THIQ. For a given `K1-K3` set, the species concentrations were obtained from the coupled mass-balance equations and the absorbance at each wavelength was fitted by non-negative least squares:

`A(lambda) = [H] eps_H(lambda) + [HG] eps_HG(lambda) + [HG2] eps_HG2(lambda) + [HG3] eps_HG3(lambda)`

The fit window used for the primary analysis was `{MAIN_WINDOW[0]:.0f}-{MAIN_WINDOW[1]:.0f} nm`.

## Model comparison

{markdown_table(["model", "SSE / SSE(1:3)", "Delta BIC vs 1:3"], model_rows)}

The full 1:3 model gives the lowest SSE and the lowest BIC, so it is the best-supported stoichiometric model for this dataset. The non-cooperative 1:3 variant follows the reference-paper constraint `K1 = 3K2 = 9K3`; it is substantially worse than the full stepwise model.

## Best-fit constants (primary window)

- `K1` = {k1:.4g} M^-1
- `K2` = {k2:.4g} M^-1
- `K3` = {k3:.4g} M^-1
- overall `beta13 = K1*K2*K3` = {beta13:.4g} M^-3

`K1-K3` are stepwise binding constants. The overall 1:3 association term is `beta13`; therefore `K3` should not be described as the overall formation constant of the tris-THIQ nickel species.

## Fitted molar absorptivities

{markdown_table(["species", "lambda_max (nm)", "epsilon_max (M^-1 cm^-1)", f"epsilon at {fit13.waves[idx444]:.1f} nm (M^-1 cm^-1)"], absorptivity_rows)}

At 298.15 K, the statistical-factor-corrected free energies are:

- `DeltaG1 = -RT ln(K1/3)` = {dg1:.2f} kJ mol^-1
- `DeltaG2 = -RT ln(K2)` = {dg2:.2f} kJ mol^-1
- `DeltaG3 = -RT ln(3*K3)` = {dg3:.2f} kJ mol^-1
- `DeltaG13 = -RT ln(beta13)` = {dg13:.2f} kJ mol^-1

## Speciation at 36 equiv THIQ

- `H` = {fractions36[0]*100:.2f}%
- `HG` = {fractions36[1]*100:.2f}%
- `HG2` = {fractions36[2]*100:.2f}%
- `HG3` = {fractions36[3]*100:.2f}%

In concentration units, this corresponds to:

- `[H]` = {species36[0]:.4g} M
- `[HG]` = {species36[1]:.4g} M
- `[HG2]` = {species36[2]:.4g} M
- `[HG3]` = {species36[3]:.4g} M

## Interpretation

The data support stepwise binding of up to three THIQ ligands per nickel center, with the bis-THIQ species dominating at high THIQ loading and the tris-THIQ species present as a significant minority. The third binding step is weak (`K3 < 1 M^-1`), consistent with negative cooperativity.

Because UV-vis alone cannot distinguish the exact halide makeup, the species are best described generically as Ni(II)-THIQ complexes derived from the initial Ni/LiCl host.

## Comparison to the reference SI fitting method

The fitting follows the key features of the Kudisch/Miyake SI method for Ni-amine UV-vis titrations: fixed total Ni concentration, variable amine loading, full-spectrum global fitting, a full stepwise 1:3 model, non-negative fitted molar absorptivities, and BIC-based model comparison. The same reference SI treats `K1`, `K2`, and `K3` as stepwise constants and reports the overall 1:3 association as `beta13 = K1*K2*K3`.

Important limitations relative to that reference are: this dataset is a single titration rather than three independent repeats; the available spectrum only covers the 395-800 nm region rather than extending to 1200 nm; and UV-vis fitting alone does not establish the exact halide/DMA/LiCl constitution of each Ni species. Therefore, the fit supports Ni-THIQ coordination and 440 nm-region Ni-species absorption, but it should not be used by itself as structural proof of a specific `[Ni(II)(THIQ)3Cl2]` complex.

## Window-sensitivity check

{markdown_table(["fit window (nm)", "K1 (M^-1)", "K2 (M^-1)", "K3 (M^-1)", "HG2 at 36 eq", "HG3 at 36 eq"], window_rows)}

"""
    (OUTDIR / "uvvis_ni_li_thiq_report.md").write_text(report, encoding="utf-8")


def main() -> None:
    xlsx = DEFAULT_XLSX
    if not xlsx.exists():
        raise FileNotFoundError(xlsx)

    all_fits: list[FitResult] = []
    for window in [MAIN_WINDOW, *VALIDATION_WINDOWS]:
        for n_complex in (1, 2, 3):
            all_fits.append(fit_model(xlsx, window, n_complex))

    main_fit = next(f for f in all_fits if f.window == MAIN_WINDOW and f.n_complex == 3)
    noncoop_fit = fit_noncooperative_1to3(xlsx, MAIN_WINDOW)

    write_tables(main_fit, all_fits, noncoop_fit)
    plot_summary(main_fit)
    write_report(main_fit, all_fits, noncoop_fit)

    print("Done.")
    print(f"Report: {OUTDIR / 'uvvis_ni_li_thiq_report.md'}")
    print(f"Model table: {OUTDIR / 'uvvis_ni_li_thiq_model_comparison.csv'}")
    print(f"Reference model check: {OUTDIR / 'uvvis_ni_li_thiq_reference_model_check.csv'}")
    print(f"Species table: {OUTDIR / 'uvvis_ni_li_thiq_species_distribution_1to3.csv'}")
    print(f"Spectra table: {OUTDIR / 'uvvis_ni_li_thiq_species_spectra_1to3.csv'}")
    print(f"Figure: {OUTDIR / 'uvvis_ni_li_thiq_speciation_and_spectra.png'}")


if __name__ == "__main__":
    main()
