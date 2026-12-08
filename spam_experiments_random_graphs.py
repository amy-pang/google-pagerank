from pathlib import Path
import csv
import json

import networkx as nx
import numpy as np
import matplotlib.pyplot as plt

from scipy.linalg import eigvals
from scipy.sparse import csr_matrix, eye
from scipy.sparse.linalg import spsolve

from spam_strategies import (
    build_spam_link_farm,
    build_spam_link_exchange,
    build_spam_spider_trap,
    build_spam_honeypot,
    build_spam_highrank_link,
    build_spam_expired_domain,
)


# ==================== Settings ====================

SIZES = [16, 32, 64, 128, 256, 512]
N_GRAPHS = 50

ALPHA = 0.85
TOL = 1e-10
MAX_ITER = 5000
MASTER_SEED = 2026

TARGET = 3
REFERENCE = 0

# OUTDIR = (
#     Path(__file__).resolve().parent
#     / "results"
#     / "random_graph_experiments_powers_of_two"
# )
OUTDIR = (
    Path(__file__).resolve().parent
    / "results"
    / "random_graph_experiments_powers_of_two_power_iteration"
)

ATTACKS = [
    "Link Farm",
    "Link Exchange",
    "Spider Trap",
    "Honeypot",
    "Blog Link",
    "Expired Domain",
]


# ==================== File helpers ====================

def save_csv(path, rows):
    if not rows:
        return

    with path.open("w", newline="") as file:
        writer = csv.DictWriter(
            file, fieldnames=list(rows[0])
        )
        writer.writeheader()
        writer.writerows(rows)


def save_figure(fig, path):
    fig.tight_layout()
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)


# ==================== PageRank computation ====================

def transition_matrix(graph):
    nodes = sorted(graph.nodes())

    adjacency = nx.to_scipy_sparse_array(
        graph,
        nodelist=nodes,
        dtype=float,
        format="csr",
    )

    degrees = np.asarray(
        adjacency.sum(axis=1)
    ).ravel()

    # Our graph generator and six attacks produce no dangling nodes.
    if np.any(degrees == 0):
        raise ValueError("Unexpected dangling node.")

    S = csr_matrix(
        adjacency.multiply((1.0 / degrees)[:, None])
    )

    return nodes, S


# def reference_scores(graph):
#     nodes, S = transition_matrix(graph)
#     n = len(nodes)

#     scores = spsolve(
#         eye(n, format="csc") - ALPHA * S.T.tocsc(),
#         np.full(n, (1 - ALPHA) / n),
#     )

#     return nodes, S, scores


# def measure(graph):
#     nodes, S, scores = reference_scores(graph)
#     n = len(nodes)

#     # Dense eigenvalue calculation is used only for these
#     # moderate-sized graphs, as a spectral diagnostic.
#     G = ALPHA * S.toarray() + (1 - ALPHA) / n
#     eigenvalues = eigvals(G, check_finite=False)
#     lambda2 = float(np.sort(np.abs(eigenvalues))[-2])

#     ST = S.T.tocsr()
#     teleport = np.full(n, (1 - ALPHA) / n)
#     x = np.full(n, 1.0 / n)

#     history = []
#     converged = False

#     for iteration in range(1, MAX_ITER + 1):
#         x_new = ALPHA * (ST @ x) + teleport
#         x_new /= x_new.sum()

#         step_difference = float(
#             np.linalg.norm(x_new - x, 1)
#         )

#         history.append({
#             "iteration": iteration,
#             "step_difference": step_difference,
#             "reference_error": float(
#                 np.linalg.norm(x_new - scores, 1)
#             ),
#         })

#         x = x_new

#         if step_difference < TOL:
#             converged = True
#             break

#     target_score = float(scores[nodes.index(TARGET)])
#     reference_score = float(scores[nodes.index(REFERENCE)])

#     target_rank = 1 + int(
#         np.sum(scores > target_score + 1e-12)
#     )

#     return {
#         "target_score": target_score,
#         "reference_score": reference_score,
#         "ratio": target_score / reference_score,
#         "target_rank": target_rank,
#         "lambda2": lambda2,
#         "iterations": len(history),
#         "converged": converged,
#         "final_step_difference": history[-1]["step_difference"],
#         "reference_error": history[-1]["reference_error"],
#         "nodes": nodes,
#         "scores": scores,
#         "history": history,
#     }

def run_power_iteration(S):
    """Compute PageRank using power iteration only."""
    n = S.shape[0]
    ST = S.T.tocsr()

    # Uniform initialization and uniform teleportation.
    scores = np.full(n, 1.0 / n)
    teleport = np.full(n, (1.0 - ALPHA) / n)

    history = []
    converged = False

    for iteration in range(1, MAX_ITER + 1):
        updated = ALPHA * (ST @ scores) + teleport
        updated /= updated.sum()

        step_difference = float(
            np.linalg.norm(updated - scores, ord=1)
        )

        history.append({
            "iteration": iteration,
            "step_difference": step_difference,
        })

        scores = updated

        if step_difference < TOL:
            converged = True
            break

    return scores, history, converged


def pagerank_scores(graph):
    """Used to select target/reference nodes from baseline PageRank."""
    nodes, S = transition_matrix(graph)
    scores, _, converged = run_power_iteration(S)

    if not converged:
        raise RuntimeError(
            "Baseline PageRank did not converge during role selection."
        )

    return nodes, S, scores


def measure(graph):
    nodes, S = transition_matrix(graph)
    n = len(nodes)

    # These are the scores used for all reported attack effects.
    scores, history, converged = run_power_iteration(S)

    # Separate spectral diagnostic, not a PageRank solver.
    G = ALPHA * S.toarray() + (1.0 - ALPHA) / n
    eigenvalues = eigvals(G, check_finite=False)
    lambda2 = float(np.sort(np.abs(eigenvalues))[-2])

    target_score = float(scores[nodes.index(TARGET)])
    reference_score = float(scores[nodes.index(REFERENCE)])

    target_rank = 1 + int(
        np.sum(scores > target_score + 1e-12)
    )

    # Check the final vector without using a reference solution.
    fixed_point_residual = float(
        np.linalg.norm(
            ALPHA * (S.T @ scores)
            + (1.0 - ALPHA) / n
            - scores,
            ord=1,
        )
    )

    return {
        "lambda2": lambda2,
        "iterations": len(history),
        "converged": converged,
        "target_score": target_score,
        "reference_score": reference_score,
        "ratio": target_score / reference_score,
        "target_rank": target_rank,
        "final_step_difference": history[-1]["step_difference"],
        "fixed_point_residual": fixed_point_residual,
        "nodes": nodes,
        "scores": scores,
        "history": history,
    }


# ==================== Random baseline generation ====================

def generate_baseline(n, seed):
    rng = np.random.default_rng(seed)

    for attempt in range(100):
        graph = nx.DiGraph()
        graph.add_nodes_from(range(n))

        # A random directed Hamiltonian cycle guarantees
        # strong connectivity and at least one outgoing edge per node.
        order = rng.permutation(n)

        for i in range(n):
            graph.add_edge(
                int(order[i]),
                int(order[(i + 1) % n]),
            )

        # Add random edges until m = 2n.
        while graph.number_of_edges() < 2 * n:
            source, target = map(
                int, rng.integers(0, n, size=2)
            )

            if source != target:
                graph.add_edge(source, target)

        nodes, _, scores = pagerank_scores(graph) # reference_scores(graph)
        pr = dict(zip(nodes, scores))

        # Target: sample from the lower-scoring half.
        ordered = sorted(nodes, key=lambda u: (pr[u], u))
        target = int(rng.choice(ordered[:n // 2]))

        # Reference / Blog source:
        # highest-scoring node with no existing link to target.
        source_candidates = [
            u for u in nodes
            if u != target and not graph.has_edge(u, target)
        ]

        if not source_candidates:
            continue

        source = max(
            source_candidates, key=lambda u: (pr[u], -u)
        )

        # Expired domain: a different node with at least two outlinks.
        domain_candidates = [
            u for u in nodes
            if u not in {target, source}
            and graph.out_degree(u) >= 2
        ]

        if not domain_candidates:
            continue

        domain = max(
            domain_candidates, key=lambda u: (pr[u], -u)
        )

        # Helper node used by the existing attack functions.
        helper = max(
            [
                u for u in nodes
                if u not in {target, source, domain}
            ],
            key=lambda u: (pr[u], -u),
        )

        # Assign existing attack-role labels:
        # 0 = reference/source, 1 = helper,
        # 2 = expired domain, 3 = target.
        role_nodes = [source, helper, domain, target]
        remaining = sorted(set(nodes) - set(role_nodes))
        new_order = role_nodes + remaining

        mapping = {
            old_label: new_label
            for new_label, old_label in enumerate(new_order)
        }

        graph = nx.relabel_nodes(graph, mapping, copy=True)

        assert len(graph) == n
        assert graph.number_of_edges() == 2 * n
        assert nx.is_strongly_connected(graph)
        assert not graph.has_edge(REFERENCE, TARGET)
        assert graph.out_degree(2) >= 2

        return graph, attempt + 1

    raise RuntimeError(f"Could not assign roles for n={n}, seed={seed}")


def make_variants(base):
    # Every attack starts independently from the same baseline.
    return {
        "Base": base,
        "Link Farm": build_spam_link_farm(base),
        "Link Exchange": build_spam_link_exchange(base),
        "Spider Trap": build_spam_spider_trap(base),
        "Honeypot": build_spam_honeypot(base),
        "Blog Link": build_spam_highrank_link(base),
        "Expired Domain": build_spam_expired_domain(base),
    }


# ==================== Aggregation ====================

METRICS = [
    "target_score_change",
    "target_percent_change",
    "reference_score_change",
    "ratio_before",
    "ratio_after",
    "ratio_change",
    "ratio_percent_change",
    "rank_improvement",
    "lambda2_after",
    "delta_lambda2",
    "iterations_after",
    "delta_iterations",
]


def summarize(rows):
    summary = []

    for n in sorted(set(row["n"] for row in rows)):
        for strategy in ATTACKS:
            selected = [
                row for row in rows
                if row["n"] == n
                and row["strategy"] == strategy
            ]

            result = {
                "n": n,
                "strategy": strategy,
                "number_of_graphs": len(selected),
                "success_rate": float(np.mean([
                    row["target_score_change"] > 1e-12
                    for row in selected
                ])),
                "converged_fraction": float(np.mean([
                    row["converged"] for row in selected
                ])),
            }

            for metric in METRICS:
                values = np.array(
                    [row[metric] for row in selected],
                    dtype=float,
                )

                # Nonconverged iteration counts are excluded,
                # rather than treated as convergence times.
                values = values[np.isfinite(values)]

                result[f"count_{metric}"] = len(values)

                if len(values):
                    result[f"mean_{metric}"] = float(values.mean())
                    result[f"median_{metric}"] = float(np.median(values))
                    result[f"q25_{metric}"] = float(np.quantile(values, 0.25))
                    result[f"q75_{metric}"] = float(np.quantile(values, 0.75))
                else:
                    for stat in ["mean", "median", "q25", "q75"]:
                        result[f"{stat}_{metric}"] = float("nan")

            summary.append(result)

    return summary


# ==================== Figures ====================

PLOT_METRICS = [
    ("target_score_change", "Target PageRank increase"),
    ("target_percent_change", "Target PageRank increase (%)"),
    ("ratio_change", "Target/reference ratio increase"),
    ("ratio_percent_change", "Target/reference ratio increase (%)"),
    ("delta_lambda2", "Change in second eigenvalue magnitude"),
    ("delta_iterations", "Change in iteration count"),
]


def plot_size_trends(summary):
    fig, axes = plt.subplots(3, 2, figsize=(14, 14))

    for ax, (metric, ylabel) in zip(axes.flat, PLOT_METRICS):
        for strategy in ATTACKS:
            selected = sorted(
                [
                    row for row in summary
                    if row["strategy"] == strategy
                ],
                key=lambda row: row["n"],
            )

            ns = [row["n"] for row in selected]

            line, = ax.plot(
                ns,
                [row[f"mean_{metric}"] for row in selected],
                marker="o",
                label=strategy,
            )

            ax.fill_between(
                ns,
                [row[f"q25_{metric}"] for row in selected],
                [row[f"q75_{metric}"] for row in selected],
                color=line.get_color(),
                alpha=0.10,
            )

        ax.axhline(0, color="black", linewidth=0.7)
        ax.set_xlabel("Baseline number of nodes")
        ax.set_ylabel(ylabel)
        ax.set_xticks(SIZES)
        ax.grid(alpha=0.25)
        ax.legend(fontsize=7)

    fig.suptitle(
        "Spam effects versus network size\n"
        "Lines: means; shaded regions: 25th–75th percentiles",
        fontsize=13,
    )

    save_figure(fig, OUTDIR / "spam_effects_vs_n.png")

    fig, ax = plt.subplots(figsize=(9, 5))

    for strategy in ATTACKS:
        selected = sorted(
            [r for r in summary if r["strategy"] == strategy],
            key=lambda r: r["n"],
        )

        ax.plot(
            [r["n"] for r in selected],
            [100 * r["success_rate"] for r in selected],
            marker="o",
            label=strategy,
        )

    ax.set_xlabel("Baseline number of nodes")
    ax.set_ylabel("Graphs with increased target score (%)")
    ax.set_ylim(-2, 102)
    ax.set_xticks(SIZES)
    ax.legend(fontsize=8)
    ax.grid(alpha=0.25)

    save_figure(fig, OUTDIR / "spam_success_rate_vs_n.png")


def plot_distributions(rows, n, folder):
    fig, axes = plt.subplots(3, 2, figsize=(14, 14))

    for ax, (metric, ylabel) in zip(axes.flat, PLOT_METRICS):
        data = []

        for strategy in ATTACKS:
            values = np.array([
                row[metric] for row in rows
                if row["strategy"] == strategy
            ], dtype=float)

            values = values[np.isfinite(values)]
            data.append(values if len(values) else [np.nan])

        ax.boxplot(data, showmeans=True)
        ax.set_xticks(range(1, len(ATTACKS) + 1))
        ax.set_xticklabels(ATTACKS, rotation=25, ha="right")
        ax.set_ylabel(ylabel)
        ax.axhline(0, color="black", linewidth=0.7)

    fig.suptitle(f"Spam effects across random graphs: n={n}")
    save_figure(fig, folder / "spam_effect_distributions.png")


# ==================== Main experiment ====================

def main():
    OUTDIR.mkdir(parents=True, exist_ok=True)

    with (OUTDIR / "settings.json").open("w") as file:
        json.dump({
            "sizes": SIZES,
            "graphs_per_size": N_GRAPHS,
            "alpha": ALPHA,
            "tolerance": TOL,
            "max_iterations": MAX_ITER,
            "master_seed": MASTER_SEED,
            "baseline_edges": "2*n",
            "generator": "random directed cycle plus random edges",
            "attack_budget": "unchanged from spam_strategies.py",
        }, file, indent=2)

    all_rows = []
    all_measurements = []
    failures = 0

    for n in SIZES:
        folder = OUTDIR / f"n{n}"
        folder.mkdir(parents=True, exist_ok=True)

        size_rows = []
        measurements = []
        graph_records = []

        # Save every iteration and every node score incrementally.
        with (
            (folder / "convergence_history.csv").open("w", newline="") as hf,
            (folder / "node_scores.csv").open("w", newline="") as sf,
        ):
            history_writer = csv.writer(hf)
            history_writer.writerow([
                "n", "graph_id", "strategy",
                "iteration", "step_difference",
            ])

            score_writer = csv.writer(sf)
            score_writer.writerow([
                "n", "graph_id", "strategy", "node", "pagerank",
            ])

            for graph_id in range(N_GRAPHS):
                seed = int(
                    np.random.SeedSequence(
                        [MASTER_SEED, n, graph_id]
                    ).generate_state(1)[0]
                )

                base, attempts = generate_baseline(n, seed)
                variants = make_variants(base)
                results = {}

                graph_records.append({
                    "graph_id": graph_id,
                    "seed": seed,
                    "generation_attempts": attempts,
                    "edges": [
                        [int(u), int(v)]
                        for u, v in sorted(base.edges())
                    ],
                })

                for strategy, graph in variants.items():
                    result = measure(graph)
                    results[strategy] = result

                    failures += int(not result["converged"])

                    measurements.append({
                        "n": n,
                        "graph_id": graph_id,
                        "seed": seed,
                        "strategy": strategy,
                        "actual_nodes": len(graph),
                        "actual_edges": graph.number_of_edges(),
                        "target_score": result["target_score"],
                        "reference_score": result["reference_score"],
                        "ratio": result["ratio"],
                        "target_rank": result["target_rank"],
                        "lambda2": result["lambda2"],
                        "iterations": result["iterations"],
                        "converged": result["converged"],
                        "final_step_difference":
                            result["final_step_difference"],
                        "fixed_point_residual": result["fixed_point_residual"],
                    })

                    for entry in result["history"]:
                        history_writer.writerow([
                            n, graph_id, strategy,
                            entry["iteration"],
                            entry["step_difference"],
                        ])

                    for node, score in zip(
                        result["nodes"], result["scores"]
                    ):
                        score_writer.writerow([
                            n, graph_id, strategy, node, float(score),
                        ])

                baseline = results["Base"]

                for strategy in ATTACKS:
                    result = results[strategy]
                    both_converged = (
                        baseline["converged"] and result["converged"]
                    )

                    row = {
                        "n": n,
                        "graph_id": graph_id,
                        "seed": seed,
                        "strategy": strategy,
                        "target_score_before": baseline["target_score"],
                        "target_score_after": result["target_score"],
                        "target_score_change":
                            result["target_score"] - baseline["target_score"],
                        "target_percent_change": 100 * (
                            result["target_score"] / baseline["target_score"] - 1
                        ),
                        "reference_score_change":
                            result["reference_score"] - baseline["reference_score"],
                        "ratio_before": baseline["ratio"],
                        "ratio_after": result["ratio"],
                        "ratio_change": result["ratio"] - baseline["ratio"],
                        "ratio_percent_change": 100 * (
                            result["ratio"] / baseline["ratio"] - 1
                        ),
                        "rank_improvement":
                            baseline["target_rank"] - result["target_rank"],
                        "lambda2_after": result["lambda2"],
                        "delta_lambda2":
                            result["lambda2"] - baseline["lambda2"],
                        "iterations_after":
                            result["iterations"] if result["converged"]
                            else float("nan"),
                        "delta_iterations":
                            result["iterations"] - baseline["iterations"]
                            if both_converged else float("nan"),
                        "converged": result["converged"],
                    }

                    size_rows.append(row)

                if (graph_id + 1) % 5 == 0:
                    print(
                        f"n={n}: {graph_id + 1}/{N_GRAPHS} graphs finished",
                        flush=True,
                    )

        with (folder / "baseline_graphs.json").open("w") as file:
            json.dump(graph_records, file, indent=2)

        save_csv(folder / "measurements.csv", measurements)
        save_csv(folder / "spam_effects.csv", size_rows)
        save_csv(folder / "summary.csv", summarize(size_rows))
        plot_distributions(size_rows, n, folder)

        all_rows.extend(size_rows)
        all_measurements.extend(measurements)

        # Checkpoint completed sizes.
        save_csv(OUTDIR / "all_spam_effects.csv", all_rows)
        save_csv(OUTDIR / "all_measurements.csv", all_measurements)

    summary = summarize(all_rows)
    save_csv(OUTDIR / "summary_by_n_and_spam.csv", summary)
    plot_size_trends(summary)

    print(f"\nFinished. Results saved to:\n{OUTDIR}")
    print(f"Runs not meeting the stopping tolerance: {failures}")


if __name__ == "__main__":
    main()