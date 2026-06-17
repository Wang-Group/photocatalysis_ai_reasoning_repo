from __future__ import annotations

import argparse
from copy import copy
from pathlib import Path

import numpy as np
import pandas as pd


P_TYPES = ["P0", "P2", "P3", "P4", "P5", "P6", "P10", "P12"]
HEADERS = ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J"]
BATCH_SIZE = 26


def crossover(parent1: np.ndarray, parent2: np.ndarray) -> np.ndarray:
    parent1_temp = copy(parent1)
    parent2_temp = copy(parent2)

    if parent1_temp.shape != parent2_temp.shape:
        raise ValueError("Parent arrays must have the same shape.")

    offspring = []
    for i in range(parent1_temp.shape[0]):
        if np.random.randint(2) == 0:
            offspring.append(parent1_temp[i])
        else:
            offspring.append(parent2_temp[i])
    return np.array(offspring).reshape(parent1_temp.shape)


def mutation(offspring: np.ndarray, mutate_rate: float = 0.2, possible_pool: list[list[str]] | None = None) -> np.ndarray:
    if possible_pool is None:
        raise ValueError("possible_pool must be provided.")

    mutated = copy(offspring)
    for i in range(len(mutated)):
        if np.random.uniform() < mutate_rate:
            mutated[i] = np.random.choice(possible_pool[i], size=1).item()
    return mutated


def generate_candidates(data: pd.DataFrame, seed: int) -> pd.DataFrame:
    np.random.seed(seed)

    performed_exp = [list(values) for values in data.iloc[:, 1:11].values]
    good_results: list[tuple[np.ndarray, np.ndarray]] = []

    for p_type in P_TYPES:
        positive_results = data[data[p_type].fillna(0) > 0].iloc[:, 1:11]
        positive_results_no = data[data[p_type].fillna(0) > 0]["NO"]
        good_results.append((positive_results.iloc[0:10].values, positive_results_no.iloc[0:10].values))

    candidates: list[list[str]] = []
    while len(candidates) < BATCH_SIZE:
        elite_type_index = np.random.randint(len(good_results))
        current_good_results, _ = good_results[elite_type_index]

        sampling_pool = [list(np.unique(column)) for column in current_good_results.T]
        elite_index = np.random.randint(len(current_good_results))
        elite_to_add = list(mutation(current_good_results[elite_index], possible_pool=sampling_pool))

        if (elite_to_add not in candidates) and (elite_to_add not in performed_exp):
            candidates.append(elite_to_add)

    output = {}
    candidates_array = np.array(candidates)
    for i, header in enumerate(HEADERS):
        output[header] = candidates_array.T[i]
    return pd.DataFrame(output)


def parse_args() -> argparse.Namespace:
    root = Path(__file__).resolve().parents[2]
    example_dir = Path(__file__).resolve().parent
    default_input = root / "Phase1-Initial" / "Tetrahydroisoquinoline(MAP_Elites_1).xlsx"
    default_output = example_dir / "MAP_Elites_1_reproduced.csv"
    default_expected = example_dir / "MAP_Elites_1.csv"

    parser = argparse.ArgumentParser(description="Reproduce the QD batch-1 candidate list from the phase-1 table.")
    parser.add_argument("--input", type=Path, default=default_input, help="Path to the phase-1 input table.")
    parser.add_argument("--output", type=Path, default=default_output, help="Path to write the reproduced batch-1 CSV.")
    parser.add_argument("--expected", type=Path, default=default_expected, help="Archived batch-1 CSV for comparison.")
    parser.add_argument("--seed", type=int, default=42, help="Random seed used by the original notebook.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    data = pd.read_excel(args.input)
    reproduced = generate_candidates(data, seed=args.seed)
    reproduced.to_csv(args.output, index=False)

    print(f"Wrote {len(reproduced)} rows to {args.output}")
    if args.expected.exists():
        expected = pd.read_csv(args.expected)
        matches = expected.equals(reproduced)
        print(f"Matches archived output: {matches}")


if __name__ == "__main__":
    main()
