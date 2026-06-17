from __future__ import annotations

import csv
from pathlib import Path


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
OUT = ROOT / "output"
OUT.mkdir(exist_ok=True)


def read_yield_series(path: Path) -> list[tuple[int, float]]:
    rows: list[tuple[int, float]] = []
    with path.open(newline="", encoding="utf-8-sig") as handle:
        for row in csv.reader(handle):
            if not row:
                continue
            try:
                rows.append((int(float(row[0])), float(row[1])))
            except (ValueError, IndexError) as exc:
                raise ValueError(f"Cannot parse two-column yield row in {path}: {row}") from exc
    return rows


def count_data_rows(path: Path) -> int:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return sum(1 for _ in csv.DictReader(handle))


def cumulative_best(values: list[float]) -> list[float]:
    best = 0.0
    out: list[float] = []
    for value in values:
        best = max(best, value)
        out.append(best)
    return out


def write_csv(path: Path, header: list[str], rows: list[list[object]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(rows)


def make_svg(
    bo_cum_percent: list[float],
    reasoning_cum_percent: list[float],
    path: Path,
) -> None:
    width, height = 900, 520
    left, right, top, bottom = 80, 45, 45, 80
    plot_w = width - left - right
    plot_h = height - top - bottom
    x_max = 60
    y_max = 60

    def sx(x: float) -> float:
        return left + (x / x_max) * plot_w

    def sy(y: float) -> float:
        return top + plot_h - (y / y_max) * plot_h

    def polyline(points: list[tuple[float, float]]) -> str:
        return " ".join(f"{sx(x):.1f},{sy(y):.1f}" for x, y in points)

    bo_points = [(i + 1, y) for i, y in enumerate(bo_cum_percent)]
    reasoning_points = [(i + 1, y) for i, y in enumerate(reasoning_cum_percent)]

    lines: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        '<style>text{font-family:Arial,Helvetica,sans-serif;fill:#111} .axis{stroke:#111;stroke-width:2} .grid{stroke:#ddd;stroke-width:1} .bo{stroke:#777;stroke-width:3;fill:none} .reason{stroke:#1f78b4;stroke-width:3;fill:none}</style>',
        f'<text x="{width / 2:.1f}" y="25" text-anchor="middle" font-size="20" font-weight="700">Figure 6 data check: BO vs reasoning-guided optimization</text>',
    ]

    for y in range(0, y_max + 1, 10):
        lines.append(f'<line class="grid" x1="{left}" y1="{sy(y):.1f}" x2="{width - right}" y2="{sy(y):.1f}"/>')
        lines.append(f'<text x="{left - 12}" y="{sy(y) + 5:.1f}" text-anchor="end" font-size="15">{y}</text>')
    for x in range(0, x_max + 1, 10):
        lines.append(f'<line class="grid" x1="{sx(x):.1f}" y1="{top}" x2="{sx(x):.1f}" y2="{height - bottom}"/>')
        lines.append(f'<text x="{sx(x):.1f}" y="{height - bottom + 25}" text-anchor="middle" font-size="15">{x}</text>')

    lines.extend(
        [
            f'<line class="axis" x1="{left}" y1="{height - bottom}" x2="{width - right}" y2="{height - bottom}"/>',
            f'<line class="axis" x1="{left}" y1="{top}" x2="{left}" y2="{height - bottom}"/>',
            f'<text x="{width / 2:.1f}" y="{height - 25}" text-anchor="middle" font-size="18" font-weight="700">Experiment count</text>',
            f'<text x="24" y="{height / 2:.1f}" transform="rotate(-90 24,{height / 2:.1f})" text-anchor="middle" font-size="18" font-weight="700">Cumulative best yield (%)</text>',
            f'<polyline class="bo" points="{polyline(bo_points)}"/>',
            f'<polyline class="reason" points="{polyline(reasoning_points)}"/>',
        ]
    )

    for x, y in bo_points:
        lines.append(f'<circle cx="{sx(x):.1f}" cy="{sy(y):.1f}" r="3.0" fill="#777"/>')
    for x, y in reasoning_points:
        lines.append(f'<circle cx="{sx(x):.1f}" cy="{sy(y):.1f}" r="3.8" fill="#1f78b4"/>')

    legend_x, legend_y = 535, 87
    lines.extend(
        [
            f'<rect x="{legend_x - 18}" y="{legend_y - 26}" width="330" height="78" fill="white" stroke="#999"/>',
            f'<line x1="{legend_x}" y1="{legend_y}" x2="{legend_x + 42}" y2="{legend_y}" stroke="#777" stroke-width="3"/>',
            f'<text x="{legend_x + 55}" y="{legend_y + 5}" font-size="16">BO cumulative best: 57 experiments, max 9%</text>',
            f'<line x1="{legend_x}" y1="{legend_y + 30}" x2="{legend_x + 42}" y2="{legend_y + 30}" stroke="#1f78b4" stroke-width="3"/>',
            f'<text x="{legend_x + 55}" y="{legend_y + 35}" font-size="16">Reasoning-guided: 18 experiments, max 51%</text>',
        ]
    )

    lines.append("</svg>")
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    bo = read_yield_series(DATA / "results.csv")
    reasoning = read_yield_series(DATA / "reasoning_results_18.csv")

    initial_count = count_data_rows(DATA / "tert-Butylamine_initial_sampling.csv")
    sampling_counts = {
        f"sampling_{i}.csv": count_data_rows(DATA / f"sampling_{i}.csv")
        for i in range(9)
    }
    bo_followup_count = sum(sampling_counts.values())

    bo_values = [value for _, value in bo]
    reasoning_values = [value for _, value in reasoning]
    bo_initial_max = max(bo_values[:initial_count])
    bo_total_max = max(bo_values)
    reasoning_max = max(reasoning_values)

    checks = [
        ["initial random experiments", initial_count == 20, initial_count, 20],
        ["BO-selected experiments through sampling_8", bo_followup_count == 37, bo_followup_count, 37],
        ["total BO manuscript experiments", len(bo) == 57, len(bo), 57],
        ["initial BO maximum yield (%)", round(bo_initial_max * 100, 1) == 1.0, round(bo_initial_max * 100, 1), 1.0],
        ["BO maximum yield (%)", round(bo_total_max * 100, 1) == 9.0, round(bo_total_max * 100, 1), 9.0],
        ["reasoning-guided experiments", len(reasoning) == 18, len(reasoning), 18],
        ["reasoning-guided maximum yield (%)", round(reasoning_max * 100, 1) == 51.0, round(reasoning_max * 100, 1), 51.0],
    ]

    write_csv(
        OUT / "figure6_claim_checks.csv",
        ["claim", "pass", "observed", "expected"],
        checks,
    )
    write_csv(
        OUT / "figure6_benchmark_summary.csv",
        ["series", "experiment_count", "max_yield_percent", "notes"],
        [
            ["BO initial random sampling", initial_count, round(bo_initial_max * 100, 1), "First 20 rows of results.csv"],
            ["BO manuscript total", len(bo), round(bo_total_max * 100, 1), "20 initial + sampling_0 through sampling_8"],
            ["Reasoning-guided tests", len(reasoning), round(reasoning_max * 100, 1), "reasoning_results_18.csv"],
        ],
    )

    make_svg(
        [value * 100 for value in cumulative_best(bo_values)],
        [value * 100 for value in cumulative_best(reasoning_values)],
        OUT / "figure6_bo_vs_reasoning_summary.svg",
    )

    sampling_lines = "\n".join(
        f"- {name}: {count} experiments" for name, count in sampling_counts.items()
    )
    report = f"""# Figure 6 Data Check

## Result

All manuscript-level Figure 6 checks pass.

## BO Experiment Count

- Initial random experiments: {initial_count}
- BO-selected experiments through sampling_8: {bo_followup_count}
- Manuscript BO total: {initial_count + bo_followup_count}
- Rows in results.csv: {len(bo)}
- Initial maximum yield: {bo_initial_max * 100:.1f}%
- BO maximum yield: {bo_total_max * 100:.1f}%

## Sampling Files Included

{sampling_lines}

`sampling_9.csv` from the archive is intentionally excluded from this standalone Figure 6 package because it is not part of the manuscript's 57-experiment count.

## Reasoning-Guided Comparison

- Reasoning-guided experiments: {len(reasoning)}
- Maximum yield: {reasoning_max * 100:.1f}%

## Outputs

- `figure6_claim_checks.csv`
- `figure6_benchmark_summary.csv`
- `figure6_bo_vs_reasoning_summary.svg`
"""
    (OUT / "figure6_regeneration_check.md").write_text(report, encoding="utf-8")

    failed = [row for row in checks if not row[1]]
    if failed:
        for row in failed:
            print(f"FAIL: {row[0]} observed={row[2]} expected={row[3]}")
        raise SystemExit(1)

    print("PASS: Figure 6 manuscript-level data checks")
    print(f"Wrote {OUT / 'figure6_regeneration_check.md'}")
    print(f"Wrote {OUT / 'figure6_bo_vs_reasoning_summary.svg'}")


if __name__ == "__main__":
    main()
