# UV-Vis titration analysis for Ni + LiCl + THIQ

## Model and data handling

The UV-vis data were analyzed by global fitting of the full spectra collected at fixed nickel concentration (`[Ni]_0 = 0.025 M`) and variable THIQ loading (`0-36 equiv`, i.e. `0-0.90 M` THIQ). The measurements used a 1 mm path-length cuvette, so fitted absorbance-per-molar coefficients were divided by `0.1 cm` to report molar absorptivities.

The following stepwise binding scheme was tested:

`H + G <=> HG`  (`K1`)

`HG + G <=> HG2`  (`K2`)

`HG2 + G <=> HG3`  (`K3`)

where `H` denotes the initial Ni/LiCl-containing host species and `G` is free THIQ. For a given `K1-K3` set, the species concentrations were obtained from the coupled mass-balance equations and the absorbance at each wavelength was fitted by non-negative least squares:

`A(lambda) = [H] eps_H(lambda) + [HG] eps_HG(lambda) + [HG2] eps_HG2(lambda) + [HG3] eps_HG3(lambda)`

The fit window used for the primary analysis was `395-800 nm`.

## Model comparison

| model | SSE / SSE(1:3) | Delta BIC vs 1:3 |
| --- | --- | --- |
| 1:1 | 42.33 | 14218.6 |
| 1:2 | 2.77 | 2267.8 |
| 1:3 | 1.00 | 0.0 |
| 1:3 non-coop | 6.18 | 10307.4 |

The full 1:3 model gives the lowest SSE and the lowest BIC, so it is the best-supported stoichiometric model for this dataset. The non-cooperative 1:3 variant follows the reference-paper constraint `K1 = 3K2 = 9K3`; it is substantially worse than the full stepwise model.

## Best-fit constants (primary window)

- `K1` = 2878 M^-1
- `K2` = 24.84 M^-1
- `K3` = 0.4265 M^-1
- overall `beta13 = K1*K2*K3` = 3.05e+04 M^-3

`K1-K3` are stepwise binding constants. The overall 1:3 association term is `beta13`; therefore `K3` should not be described as the overall formation constant of the tris-THIQ nickel species.

## Fitted molar absorptivities

| species | lambda_max (nm) | epsilon_max (M^-1 cm^-1) | epsilon at 444.0 nm (M^-1 cm^-1) |
| --- | --- | --- | --- |
| H | 703.0 | 187.6 | 0.6 |
| HG | 601.0 | 148.6 | 6.6 |
| HG2 | 446.0 | 188.3 | 187.4 |
| HG3 | 439.0 | 326.6 | 321.3 |

At 298.15 K, the statistical-factor-corrected free energies are:

- `DeltaG1 = -RT ln(K1/3)` = -17.02 kJ mol^-1
- `DeltaG2 = -RT ln(K2)` = -7.96 kJ mol^-1
- `DeltaG3 = -RT ln(3*K3)` = -0.61 kJ mol^-1
- `DeltaG13 = -RT ln(beta13)` = -25.60 kJ mol^-1

## Speciation at 36 equiv THIQ

- `H` = 0.00%
- `HG` = 3.39%
- `HG2` = 71.03%
- `HG3` = 25.58%

In concentration units, this corresponds to:

- `[H]` = 3.483e-07 M
- `[HG]` = 0.0008465 M
- `[HG2]` = 0.01776 M
- `[HG3]` = 0.006396 M

## Interpretation

The data support stepwise binding of up to three THIQ ligands per nickel center, with the bis-THIQ species dominating at high THIQ loading and the tris-THIQ species present as a significant minority. The third binding step is weak (`K3 < 1 M^-1`), consistent with negative cooperativity.

Because UV-vis alone cannot distinguish the exact halide makeup, the species are best described generically as Ni(II)-THIQ complexes derived from the initial Ni/LiCl host.

## Comparison to the reference SI fitting method

The fitting follows the key features of the Kudisch/Miyake SI method for Ni-amine UV-vis titrations: fixed total Ni concentration, variable amine loading, full-spectrum global fitting, a full stepwise 1:3 model, non-negative fitted molar absorptivities, and BIC-based model comparison. The same reference SI treats `K1`, `K2`, and `K3` as stepwise constants and reports the overall 1:3 association as `beta13 = K1*K2*K3`.

Important limitations relative to that reference are: this dataset is a single titration rather than three independent repeats; the available spectrum only covers the 395-800 nm region rather than extending to 1200 nm; and UV-vis fitting alone does not establish the exact halide/DMA/LiCl constitution of each Ni species. Therefore, the fit supports Ni-THIQ coordination and 440 nm-region Ni-species absorption, but it should not be used by itself as structural proof of a specific `[Ni(II)(THIQ)3Cl2]` complex.

## Window-sensitivity check

| fit window (nm) | K1 (M^-1) | K2 (M^-1) | K3 (M^-1) | HG2 at 36 eq | HG3 at 36 eq |
| --- | --- | --- | --- | --- | --- |
| 395-520 | 1.69e+04 | 23.7 | 0.227 | 0.805 | 0.155 |
| 410-490 | 1.34e+04 | 25.7 | 0.485 | 0.687 | 0.281 |

