from pathlib import Path
import csv

import networkx as nx
import numpy as np
import matplotlib.pyplot as plt

from scipy.sparse import csr_matrix, eye
from scipy.sparse.linalg import spsolve

import spam_experiments_n6 as experiment


SIZES = [12, 30, 60, 120]
SEED = 42

ROOT = (
    Path(__file__).resolve().parent
    / "results"
    / "results_larger_n"
)

# Keep references to the existing six-node graph constructor.
make_six_node_baselines = experiment.make_baselines

# Cache each graph's transition matrix and spectrum.
# These do not need to be recomputed for each alpha.
CACHE = {}


# ---------- Expand each six-node graph ----------

def expand_graph(base, n, seed):
    if n % 6 != 0:
        raise ValueError("n must be a multiple of 6.")

    copies = n // 6
    rng = np.random.default_rng(seed)

    for attempt in range(1000):
        graph = nx.DiGraph()
        graph.add_nodes_from(range(n))

        for source, target in sorted(base.edges()):
            matching = rng.permutation(copies)

            for copy in range(copies):
                graph.add_edge(
                    6 * copy + source,
                    6 * int(matching[copy]) + target,
                )

        if not nx.is_strongly_connected(graph):
            continue

        assert graph.number_of_edges() == 10 * copies
        assert not graph.has_edge(0, experiment.TARGET)

        for node in graph:
            original_node = node % 6
            assert (
                graph.out_degree(node)
                == base.out_degree(original_node)
            )
            assert (
                graph.in_degree(node)
                == base.in_degree(original_node)
            )

        return graph

    raise RuntimeError(
        f"Could not generate a strongly connected graph for n={n}."
    )


def make_larger_baselines(n):
    return {
        name: expand_graph(base, n, SEED + index)
        for index, (name, base) in enumerate(
            make_six_node_baselines().items()
        )
    }


# ---------- Same metrics, more efficient computation ----------

def prepare_graph(graph):
    if graph in CACHE:
        return CACHE[graph]

    nodes = sorted(graph.nodes())

    adjacency = nx.to_scipy_sparse_array(
        graph,
        nodelist=nodes,
        dtype=float,
        format="csr",
    )

    degrees = np.asarray(adjacency.sum(axis=1)).ravel()

    # All current baselines and attack variants have outgoing links.
    if np.any(degrees == 0):
        raise ValueError("This implementation expects no dangling nodes.")

    S = csr_matrix(
        adjacency.multiply((1.0 / degrees)[:, None])
    )
    ST = S.T.tocsr()

    # Moderate-size validation: compute the spectrum once per graph.
    eigenvalues = np.linalg.eigvals(S.toarray())

    # Remove one stationary eigenvalue, retaining any additional ones.
    stationary_index = np.argmin(np.abs(eigenvalues - 1))
    other_eigenvalues = np.delete(eigenvalues, stationary_index)
    mu = float(np.max(np.abs(other_eigenvalues)))

    CACHE[graph] = (nodes, ST, mu)
    return CACHE[graph]


def measure_sparse(graph, alpha):
    nodes, ST, mu = prepare_graph(graph)
    n = len(nodes)
    teleport = np.full(n, (1 - alpha) / n)

    # Numerical reference PageRank.
    reference = spsolve(
        eye(n, format="csc") - alpha * ST.tocsc(),
        teleport,
    )

    x = np.full(n, 1.0 / n)
    differences = []
    converged = False

    for _ in range(experiment.MAX_ITER):
        x_new = alpha * (ST @ x) + teleport
        x_new /= x_new.sum()

        difference = float(np.linalg.norm(x_new - x, 1))
        differences.append(difference)
        x = x_new

        if difference < experiment.TOL:
            converged = True
            break

    target_index = nodes.index(experiment.TARGET)
    target_score = float(reference[target_index])

    return {
        # Nonprincipal Google eigenvalues are alpha times those of S.
        "lambda2": alpha * mu,
        "n_iters": len(differences),
        "residuals": differences,
        "converged": converged,
        "target_score": target_score,
        "target_rank": 1 + int(
            np.sum(reference > target_score + 1e-12)
        ),
        "reference_error": float(
            np.linalg.norm(x - reference, 1)
        ),
        "nodes": nodes,
        "scores": reference,
    }


# ---------- Draw larger graphs ----------

def plot_larger_baselines(baselines, outdir):
    fig, axes = plt.subplots(2, 2, figsize=(12, 10))

    for ax, (name, graph) in zip(axes.flat, baselines.items()):
        positions = nx.spring_layout(graph, seed=SEED)

        nx.draw_networkx(
            graph,
            pos=positions,
            ax=ax,
            with_labels=False,
            node_size=45,
            node_color=[
                "orange" if node == experiment.TARGET
                else "lightblue"
                for node in graph
            ],
            arrowsize=6,
            width=0.5,
            alpha=0.7,
        )

        nx.draw_networkx_labels(
            graph,
            positions,
            labels={0: "0", experiment.TARGET: "3"},
            ax=ax,
            font_size=9,
        )

        ax.set_title(
            f"{name}: n={len(graph)}, m={graph.number_of_edges()}"
        )
        ax.axis("off")

    experiment.save_figure(fig, outdir / "baseline_graphs.png")


# ---------- Collect averages across sizes ----------

def collect_averages():
    rows = []

    sources = [
        (
            6,
            Path(__file__).resolve().parent
            / "results"
            / "results_structure_n6",
        )
    ] + [
        (n, ROOT / f"n{n}") for n in SIZES
    ]

    for n, folder in sources:
        path = folder / "target_reference_averages.csv"

        if not path.exists():
            print(f"Skipping unavailable average file: {path}")
            continue

        with path.open(newline="") as file:
            for row in csv.DictReader(file):
                rows.append({"baseline_n": n, **row})

    experiment.save_csv(
        ROOT / "average_spam_effects_by_n.csv",
        rows,
    )

    metrics = [
        ("mean_target_score_change", "Mean target score increase"),
        ("mean_ratio_after", "Mean target / node 0 ratio"),
        ("mean_ratio_change", "Mean ratio increase"),
        ("mean_ratio_percent_change", "Mean ratio increase (%)"),
    ]

    strategies = list(dict.fromkeys(
        row["strategy"] for row in rows
    ))

    fig, axes = plt.subplots(2, 2, figsize=(14, 10))

    for ax, (metric, ylabel) in zip(axes.flat, metrics):
        for strategy in strategies:
            selected = sorted(
                [
                    row for row in rows
                    if row["strategy"] == strategy
                ],
                key=lambda row: int(row["baseline_n"]),
            )

            ax.plot(
                [int(row["baseline_n"]) for row in selected],
                [float(row[metric]) for row in selected],
                marker="o",
                label=strategy,
            )

        ax.axhline(0, color="black", linewidth=0.6)
        ax.set_xlabel("Number of nodes before spam")
        ax.set_ylabel(ylabel)
        ax.grid(alpha=0.3)
        ax.legend(fontsize=8)

    experiment.save_figure(
        fig,
        ROOT / "average_spam_effects_vs_n.png",
    )


def main():
    ROOT.mkdir(parents=True, exist_ok=True)

    # Reuse the original experiment workflow in memory.
    # No source files are edited.
    experiment.measure = measure_sparse
    experiment.plot_baselines = plot_larger_baselines

    for n in SIZES:
        print(f"\nStarting experiments for n={n}", flush=True)

        CACHE.clear()

        experiment.OUTDIR = ROOT / f"n{n}"
        experiment.make_baselines = (
            lambda size=n: make_larger_baselines(size)
        )

        # Includes all six attacks, alpha sweep, CSVs,
        # individual plots, and averages over four graph types.
        experiment.main()

    collect_averages()
    print(f"\nAll larger-n results saved to:\n{ROOT}")


if __name__ == "__main__":
    main()