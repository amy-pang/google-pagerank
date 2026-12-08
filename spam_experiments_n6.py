from pathlib import Path
import csv

import networkx as nx
import numpy as np
import matplotlib.pyplot as plt

from spam_strategies import (
    build_spam_link_farm,
    build_spam_link_exchange,
    build_spam_spider_trap,
    build_spam_honeypot,
    build_spam_highrank_link,
    build_spam_expired_domain,
)

from spam_experiments import (
    build_base_graph,
    plot_iterations_bar,
    plot_iterations_vs_alpha,
    plot_lambda2_vs_alpha,
    save_summary_csv,
    save_residuals_csv,
)


# ---------- Settings ----------

# TARGET = 3
ROLES = {
    "Centralized": {
        "target": 3,
        "reference": 0,
        "domain": 2,
        "helper": 1,
    },
    "Dangling": {
        "target": 0,
        "reference": 5,
        "domain": 1,
        "helper": 3,
    },
    "Community": {
        "target": 1,
        "reference": 3,
        "domain": 0,
        "helper": 4,
    },
    "Distributed": {
        "target": 3,
        "reference": 0,
        "domain": 2,
        "helper": 5,
    },
}

ALPHA = 0.85
ALPHAS = np.linspace(0.01, 0.99, 60)
TOL = 1e-10

# Larger than the original 500 to allow high-alpha runs to converge.
MAX_ITER = 5000

# OUTDIR = (
#     Path(__file__).resolve().parent
#     / "results"
#     / "results_structure_n6"
# )

# OUTDIR = (
#     Path(__file__).resolve().parent
#     / "results"
#     / "results_structure_n6_power_iteration"
# )

OUTDIR = (
    Path(__file__).resolve().parent
    / "results"
    / "results_structure_n6_low_targets"
)

# ---------- Baseline graphs ----------

def make_baselines():
    edge_sets = {
        "Centralized": [
            (0, 1), (0, 2), (0, 5),
            (1, 0), (1, 2),
            (2, 3), (2, 4),
            (3, 0),
            (4, 0),
            (5, 0),
        ],

        "Dangling": [
            (0, 1), (0, 2), (0, 4),
            (1, 2), (1, 3), (1, 5),
            (2, 3), (2, 5),
            (3, 0), (3, 1),
        ],

        "Community": [
            (0, 1), (0, 2),
            (1, 2),
            (2, 0), (2, 3),
            (3, 4),
            (4, 3), (4, 5),
            (5, 0), (5, 3),
        ],

        "Distributed": [
            (0, 1), (0, 2),
            (1, 2), (1, 4),
            (2, 3), (2, 5),
            (3, 4),
            (4, 0), (4, 5),
            (5, 0),
        ],
    }

    baselines = {}

    for name, edges in edge_sets.items():
        graph = nx.DiGraph()
        graph.add_nodes_from(range(6))
        graph.add_edges_from(edges)

        assert graph.number_of_nodes() == 6
        assert graph.number_of_edges() == 10
        assert nx.number_of_selfloops(graph) == 0

        dangling_nodes = {
            node for node in graph
            if graph.out_degree(node) == 0
        }

        if name == "Dangling":
            assert dangling_nodes == {4, 5}
        else:
            assert not dangling_nodes
            assert nx.is_strongly_connected(graph)

        roles = ROLES[name]

        assert len(set(roles.values())) == 4
        assert graph.out_degree(roles["target"]) > 0

        assert not graph.has_edge(
            roles["reference"],
            roles["target"],
        )

        assert graph.out_degree(roles["domain"]) >= 2

        baselines[name] = graph

    return baselines


# ---------- Apply the original six spam strategies ----------

def make_variants(base, roles):
    # Existing attack functions expect:
    # 0 = reference, 1 = helper, 2 = domain, 3 = target.
    role_order = [
        roles["reference"],
        roles["helper"],
        roles["domain"],
        roles["target"],
    ]

    remaining = [
        node for node in sorted(base.nodes())
        if node not in role_order
    ]

    order = role_order + remaining

    forward = {
        original: temporary
        for temporary, original in enumerate(order)
    }
    backward = {
        temporary: original
        for original, temporary in forward.items()
    }

    temporary_base = nx.relabel_nodes(
        base, forward, copy=True
    )

    temporary_variants = {
        "Base": temporary_base,
        "Link Farm": build_spam_link_farm(
            temporary_base, target=3
        ),
        "Link Exchange": build_spam_link_exchange(
            temporary_base, target=3
        ),
        "Spider Trap": build_spam_spider_trap(
            temporary_base, entry_node=1, target=3
        ),
        "Honeypot": build_spam_honeypot(
            temporary_base, target=3
        ),
        "Blog Link": build_spam_highrank_link(
            temporary_base, source=0, target=3
        ),
        "Expired Domain": build_spam_expired_domain(
            temporary_base, domain_node=2, target=3
        ),
    }

    # New nodes have IDs >= 6 and retain their IDs.
    return {
        label: nx.relabel_nodes(graph, backward, copy=True)
        for label, graph in temporary_variants.items()
    }


# ---------- Numerical experiment ----------

def measure(graph, alpha, target):
    nodes = sorted(graph.nodes())
    n = len(nodes)
    target_index = nodes.index(target)

    # Adjacency matrix: A[i, j] = 1 means i links to j.
    A = nx.to_numpy_array(
        graph,
        nodelist=nodes,
        dtype=float,
        weight=None,
    )

    out_degree = A.sum(axis=1)
    dangling = out_degree == 0

    # Normalize non-dangling rows.
    # Dangling rows remain zero in H.
    H = np.zeros_like(A)
    np.divide(
        A,
        out_degree[:, None],
        out=H,
        where=out_degree[:, None] > 0,
    )

    def pagerank_step(x):
        dangling_mass = x[dangling].sum()
        return (
            alpha * (H.T @ x)
            + (alpha * dangling_mass + 1.0 - alpha) / n
        )

    # Power iteration: uniform initialization.
    x = np.full(n, 1.0 / n)
    differences = []
    converged = False

    for _ in range(MAX_ITER):
        updated = pagerank_step(x)
        updated /= updated.sum()

        difference = float(
            np.linalg.norm(updated - x, ord=1)
        )
        differences.append(difference)
        x = updated

        if difference < TOL:
            converged = True
            break

    if not converged:
        raise RuntimeError(
            f"Power iteration did not converge: "
            f"n={n}, alpha={alpha}, "
            f"last difference={differences[-1]:.3e}"
        )

    # Every reported PageRank score comes from power iteration.
    target_score = float(x[target_index])

    target_rank = 1 + int(
        np.sum(x > target_score + 1e-12)
    )

    # Fixed-point residual, not error against a direct solution.
    fixed_point_residual = float(
        np.linalg.norm(pagerank_step(x) - x, ord=1)
    )

    # Separate eigenvalue diagnostic.
    # Dense matrices are small here: only 6–9 nodes.
    S = H.copy()
    S[dangling, :] = 1.0 / n

    G = alpha * S + (1.0 - alpha) / n

    eigenvalues = np.linalg.eigvals(G)
    lambda2 = float(
        np.sort(np.abs(eigenvalues))[-2]
    )

    return {
        "lambda2": lambda2,
        "n_iters": len(differences),
        "residuals": differences,
        "converged": converged,
        "target_score": target_score,
        "target_rank": target_rank,
        "fixed_point_residual": fixed_point_residual,
        "nodes": nodes,
        "scores": x,
    }

def save_csv(path, rows):
    with path.open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def save_figure(fig, path):
    fig.tight_layout()
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)


# ---------- Figures matching the original experiments ----------

def plot_boost(results, outdir, baseline_name):
    base_score = results[0]["target_score"]
    attacks = results[1:]

    labels = [r["label"] for r in attacks]
    boosts = [r["target_score"] - base_score for r in attacks]

    fig, ax = plt.subplots(figsize=(9, 4))
    ax.bar(
        labels,
        boosts,
        color=["tab:green" if b >= 0 else "tab:red" for b in boosts],
    )
    ax.axhline(0, color="black", linewidth=0.8)
    ax.set_ylabel("Target PageRank increase")
    ax.set_title(f"{baseline_name}: spam effectiveness, alpha={ALPHA}")
    ax.tick_params(axis="x", rotation=20)

    save_figure(fig, outdir / "fig1_spam_boost_alpha085.png")


def plot_convergence(results, outdir, baseline_name):
    fig, ax = plt.subplots(figsize=(10, 5))

    for result in results:
        differences = np.asarray(result["residuals"])
        k = np.arange(1, len(differences) + 1)

        line, = ax.semilogy(
            k,
            np.maximum(differences, 1e-18),
            label=(
                f"{result['label']} "
                f"(|lambda2|={result['lambda2']:.3f})"
            ),
        )

        # Spectral-rate reference, not a guaranteed upper bound.
        reference = differences[0] * result["lambda2"] ** (k - 1)

        ax.semilogy(
            k,
            np.maximum(reference, 1e-18),
            "--",
            color=line.get_color(),
            alpha=0.5,
        )

    ax.axhline(TOL, color="black", linestyle=":", linewidth=1)
    ax.set_xlabel("Iteration k")
    ax.set_ylabel(r"$\|r^{(k)}-r^{(k-1)}\|_1$")
    ax.set_title(
        f"{baseline_name}: power-method convergence\n"
        "Solid: measured; dashed: spectral-rate reference"
    )
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)

    save_figure(
        fig, outdir / "fig2_convergence_residuals_alpha085.png"
    )


# ---------- Cross-baseline comparison ----------

def plot_cross_baseline(rows, baselines, outdir):
    attacks = [
        "Link Farm", "Link Exchange", "Spider Trap",
        "Honeypot", "Blog Link", "Expired Domain",
    ]

    metrics = [
        ("score_boost", "Target PageRank increase"),
        ("relative_boost", "Relative PageRank increase"),
        ("delta_lambda2", "Change in |lambda2|"),
        ("delta_iterations", "Change in iteration count"),
    ]

    fig, axes = plt.subplots(2, 2, figsize=(14, 9))
    positions = np.arange(len(attacks))
    width = 0.8 / len(baselines)

    for ax, (metric, ylabel) in zip(axes.flat, metrics):
        for index, baseline_name in enumerate(baselines):
            values = [
                next(
                    row[metric]
                    for row in rows
                    if row["baseline"] == baseline_name
                    and row["strategy"] == attack
                )
                for attack in attacks
            ]

            ax.bar(
                positions + (index - (len(baselines) - 1) / 2) * width,
                values,
                width,
                label=baseline_name,
            )

        ax.axhline(0, color="black", linewidth=0.8)
        ax.set_xticks(positions)
        ax.set_xticklabels(attacks, rotation=25, ha="right")
        ax.set_ylabel(ylabel)
        ax.legend(fontsize=8)

    save_figure(fig, outdir / "cross_baseline_comparison.png")


def plot_baselines(baselines, outdir):
    fig, axes = plt.subplots(
        1, len(baselines),
        figsize=(4 * len(baselines), 4),
        squeeze=False,
    )
    axes = axes.ravel()

    # Use the same layout so link differences are easy to compare.
    position = nx.circular_layout(range(6))

    for ax, (name, graph) in zip(axes, baselines.items()):
        nx.draw_networkx(
            graph,
            pos=position,
            ax=ax,
            node_color=[
                "orange"
                if node == ROLES[name]["target"]
                else "lightblue"
                for node in graph.nodes()
            ],
            node_size=650,
            arrowsize=18,
            connectionstyle="arc3,rad=0.08",
        )
        ax.set_title(name)
        ax.axis("off")

    save_figure(fig, outdir / "baseline_graphs.png")


def compare_target_reference_scores(score_rows, outdir):
    # target = 3
    # reference_node = 0

    baselines = list(dict.fromkeys(
        row["baseline"] for row in score_rows
    ))

    attacks = [
        "Link Farm",
        "Link Exchange",
        "Spider Trap",
        "Honeypot",
        "Blog Link",
        "Expired Domain",
    ]

    # Lookup: (baseline, strategy, node) -> PageRank score
    scores = {
        (row["baseline"], row["strategy"], row["node"]):
            row["pagerank"]
        for row in score_rows
    }

    detailed = []

    for baseline in baselines:
        target = ROLES[baseline]["target"]
        reference_node = ROLES[baseline]["reference"]

        base_target = scores[(baseline, "Base", target)]
        base_reference = scores[
            (baseline, "Base", reference_node)
        ]
        base_ratio = base_target / base_reference

        for attack in attacks:
            spam_target = scores[(baseline, attack, target)]
            spam_reference = scores[
                (baseline, attack, reference_node)
            ]
            spam_ratio = spam_target / spam_reference

            detailed.append({
                "baseline": baseline,
                "strategy": attack,
                "alpha": ALPHA,
                "target_score_before": base_target,
                "target_score_after": spam_target,
                "target_score_change":
                    spam_target - base_target,
                "reference_score_before": base_reference,
                "reference_score_after": spam_reference,
                "reference_score_change":
                    spam_reference - base_reference,
                "ratio_before": base_ratio,
                "ratio_after": spam_ratio,
                "ratio_change": spam_ratio - base_ratio,
                "ratio_percent_change":
                    100 * (spam_ratio / base_ratio - 1),
            })

    save_csv(outdir / "target_reference_details.csv", detailed)

    # Equal-weight averages across baseline graphs.
    metrics = [
        "target_score_before",
        "target_score_after",
        "target_score_change",
        "reference_score_before",
        "reference_score_after",
        "reference_score_change",
        "ratio_before",
        "ratio_after",
        "ratio_change",
        "ratio_percent_change",
    ]

    average_rows = []

    for attack in attacks:
        selected = [
            row for row in detailed
            if row["strategy"] == attack
        ]

        average = {
            "strategy": attack,
            "alpha": ALPHA,
            "number_of_baselines": len(selected),
        }

        for metric in metrics:
            values = np.array([
                row[metric] for row in selected
            ])

            average[f"mean_{metric}"] = float(values.mean())
            average[f"min_{metric}"] = float(values.min())
            average[f"max_{metric}"] = float(values.max())

        average_rows.append(average)

    save_csv(
        outdir / "target_reference_averages.csv",
        average_rows,
    )

    # ---------- Figure 1: Same comparison as your screenshot ----------
    # One panel per baseline, with its own baseline reference line.

    ncols = 2
    nrows = (len(baselines) + ncols - 1) // ncols

    fig, axes = plt.subplots(
        nrows, ncols,
        figsize=(14, 4.5 * nrows),
        squeeze=False,
        sharey=True,
    )

    positions = np.arange(len(attacks))

    for ax, baseline in zip(axes.flat, baselines):
        selected = [
            next(
                row for row in detailed
                if row["baseline"] == baseline
                and row["strategy"] == attack
            )
            for attack in attacks
        ]

        ratios = [row["ratio_after"] for row in selected]
        base_ratio = selected[0]["ratio_before"]

        bars = ax.bar(
            positions,
            ratios,
            color=[
                "tab:green" if value >= base_ratio else "tab:red"
                for value in ratios
            ],
        )

        ax.axhline(
            base_ratio,
            color="black",
            linestyle="--",
            label=f"Base ratio = {base_ratio:.3f}",
        )

        ax.bar_label(bars, fmt="%.3f", fontsize=8, padding=3)
        ax.set_xticks(positions)
        ax.set_xticklabels(attacks, rotation=25, ha="right")
        ax.set_ylabel("PR(target) / PR(reference)")
        ax.set_title(f"{baseline}, alpha={ALPHA}")
        ax.legend(fontsize=8)
        ax.margins(y=0.15)

    for ax in list(axes.flat)[len(baselines):]:
        ax.set_visible(False)

    save_figure(
        fig,
        outdir / "target_reference_ratio_by_baseline.png",
    )

    # ---------- Figure 2: Changes for each individual baseline ----------

    fig, axes = plt.subplots(1, 2, figsize=(15, 5))
    width = 0.8 / len(baselines)

    for ax, metric, ylabel in [
        (axes[0], "ratio_change", "Ratio change"),
        (
            axes[1],
            "ratio_percent_change",
            "Ratio change (%)",
        ),
    ]:
        for index, baseline in enumerate(baselines):
            values = [
                next(
                    row[metric] for row in detailed
                    if row["baseline"] == baseline
                    and row["strategy"] == attack
                )
                for attack in attacks
            ]

            offset = (
                index - (len(baselines) - 1) / 2
            ) * width

            ax.bar(
                positions + offset,
                values,
                width,
                label=baseline,
            )

        ax.axhline(0, color="black", linewidth=0.8)
        ax.set_xticks(positions)
        ax.set_xticklabels(attacks, rotation=25, ha="right")
        ax.set_ylabel(ylabel)
        ax.legend(fontsize=8)

    fig.suptitle(
        f"Change in target/reference PageRank ratio, alpha={ALPHA}"
    )

    save_figure(
        fig,
        outdir / "target_reference_changes_by_baseline.png",
    )

    # ---------- Figure 3: Average effects across baseline graphs ----------
    # Error bars show min/max across graphs, not confidence intervals.

    fig, axes = plt.subplots(2, 2, figsize=(14, 9))

    average_metrics = [
        ("target_score_change", "Target PageRank change"),
        ("reference_score_change", "Reference PageRank change"),
        ("ratio_change", "Target/reference ratio change"),
        ("ratio_percent_change", "Target/reference ratio change (%)"),
    ]

    for ax, (metric, ylabel) in zip(
        axes.flat, average_metrics
    ):
        means = np.array([
            row[f"mean_{metric}"] for row in average_rows
        ])
        minima = np.array([
            row[f"min_{metric}"] for row in average_rows
        ])
        maxima = np.array([
            row[f"max_{metric}"] for row in average_rows
        ])

        bars = ax.bar(
            positions,
            means,
            yerr=np.vstack([
                means - minima,
                maxima - means,
            ]),
            capsize=4,
            color="steelblue",
            alpha=0.85,
        )

        ax.axhline(0, color="black", linewidth=0.8)
        ax.set_xticks(positions)
        ax.set_xticklabels(attacks, rotation=25, ha="right")
        ax.set_ylabel(ylabel)

    fig.suptitle(
        "Mean effects across baseline graphs\n"
        "Error bars show the minimum–maximum range"
    )

    save_figure(
        fig,
        outdir / "target_reference_average_changes.png",
    )

    print("Saved individual and average target/reference comparisons.")


# ---------- Run everything ----------

def main():
    OUTDIR.mkdir(parents=True, exist_ok=True)
    baselines = make_baselines()
    save_csv(
        OUTDIR / "selected_roles.csv",
        [
            {"baseline": name, **ROLES[name]}
            for name in baselines
        ],
    )

    all_summary = []
    all_sweep = []
    all_scores = []
    all_edges = []
    failures = []

    plot_baselines(baselines, OUTDIR)

    for baseline_name, base in baselines.items():
        outdir = OUTDIR / baseline_name.lower()
        outdir.mkdir(parents=True, exist_ok=True)

        roles = ROLES[baseline_name]
        variants = make_variants(base, roles)
        results = []

        # Fixed-alpha experiment.
        for label, graph in variants.items():
            result = measure(graph, ALPHA, roles["target"])
            result["label"] = label
            results.append(result)

            if not result["converged"]:
                failures.append((baseline_name, label, ALPHA))

            for node, score in zip(result["nodes"], result["scores"]):
                all_scores.append({
                    "baseline": baseline_name,
                    "strategy": label,
                    "node": node,
                    "pagerank": float(score),
                })

            for source, target in sorted(graph.edges()):
                all_edges.append({
                    "baseline": baseline_name,
                    "strategy": label,
                    "source": source,
                    "target": target,
                })

        base_result = results[0]
        local_summary = []

        for result in results:
            graph = variants[result["label"]]
            boost = (
                result["target_score"]
                - base_result["target_score"]
            )

            row = {
                "baseline": baseline_name,
                "strategy": result["label"],
                "alpha": ALPHA,
                "nodes": graph.number_of_nodes(),
                "edges": graph.number_of_edges(),
                "target_score": result["target_score"],
                "target_rank": result["target_rank"],
                "score_boost": boost,
                "relative_boost":
                    boost / base_result["target_score"],
                "rank_improvement":
                    base_result["target_rank"] - result["target_rank"],
                "lambda2": result["lambda2"],
                "delta_lambda2":
                    result["lambda2"] - base_result["lambda2"],
                "iterations": result["n_iters"],
                "delta_iterations":
                    result["n_iters"] - base_result["n_iters"],
                "converged": result["converged"],
                "final_step_difference": result["residuals"][-1],
                "fixed_point_residual": result["fixed_point_residual"],
            }

            local_summary.append(row)
            all_summary.append(row)

        save_csv(outdir / "spam_summary_alpha085.csv", local_summary)

        # Preserve the original convergence CSV formats.
        save_summary_csv(results, str(outdir), ALPHA)
        save_residuals_csv(results, str(outdir), ALPHA)

        plot_boost(results, outdir, baseline_name)
        plot_convergence(results, outdir, baseline_name)
        plot_iterations_bar(results, str(outdir), ALPHA)
        plt.close("all")

        # Repeat the original alpha sweep.
        sweep_results = {
            label: {
                "alphas": ALPHAS,
                "n_iters": [],
                "lambda2": [],
            }
            for label in variants
        }

        local_sweep = []

        for alpha in ALPHAS:
            measurements = {
                label: measure(graph, float(alpha), roles["target"])
                for label, graph in variants.items()
            }

            base_measurement = measurements["Base"]

            for label, result in measurements.items():
                if not result["converged"]:
                    failures.append((baseline_name, label, float(alpha)))

                # Do not present a capped run as convergence.
                plotted_iterations = (
                    result["n_iters"]
                    if result["converged"] else np.nan
                )

                sweep_results[label]["n_iters"].append(
                    plotted_iterations
                )
                sweep_results[label]["lambda2"].append(
                    result["lambda2"]
                )

                row = {
                    "baseline": baseline_name,
                    "strategy": label,
                    "alpha": float(alpha),
                    "target_score": result["target_score"],
                    "score_boost":
                        result["target_score"]
                        - base_measurement["target_score"],
                    "lambda2": result["lambda2"],
                    "iterations": result["n_iters"],
                    "converged": result["converged"],
                    "final_step_difference":
                        result["residuals"][-1],
                }

                local_sweep.append(row)
                all_sweep.append(row)

        save_csv(outdir / "alpha_sweep.csv", local_sweep)

        plot_iterations_vs_alpha(sweep_results, str(outdir))
        plot_lambda2_vs_alpha(sweep_results, str(outdir))
        plt.close("all")

        print(f"Finished: {baseline_name}")

    save_csv(OUTDIR / "all_baselines_summary.csv", all_summary)
    save_csv(OUTDIR / "all_baselines_alpha_sweep.csv", all_sweep)
    save_csv(OUTDIR / "all_pagerank_scores.csv", all_scores)
    save_csv(OUTDIR / "all_graph_edges.csv", all_edges)

    plot_cross_baseline(all_summary, baselines, OUTDIR)

    compare_target_reference_scores(all_scores, OUTDIR)

    print(f"\nResults saved to:\n{OUTDIR}")
    print(f"Runs that did not converge: {len(failures)}")

    for failure in failures:
        print("Not converged:", failure)


if __name__ == "__main__":
    main()