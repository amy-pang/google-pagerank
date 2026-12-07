from pathlib import Path
from time import perf_counter
import json

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.sparse import csr_matrix


# ==================== Settings ====================

PROJECT_DIR = Path(__file__).resolve().parent
DATA_PATH = PROJECT_DIR / "Data" / "web-Stanford.txt.gz"
OUTDIR = PROJECT_DIR / "results" / "stanford_full_multi_target"

ALPHA = 0.85
TOL = 1e-10
REFERENCE_TOL = 1e-13
MAX_ITER = 5000

TARGETS_PER_GROUP = 10
SEED = 2026

GROUPS = ["Low", "Medium", "High"]

ATTACKS = [
    "Link Farm",
    "Link Exchange",
    "Spider Trap",
    "Honeypot",
    "Blog Link",
    "Expired Domain",
]

SUMMARY_METRICS = [
    "target_score_before",
    "target_score_after",
    "target_score_change",
    "target_percent_change",
    "reference_score_change",
    "ratio_before",
    "ratio_after",
    "ratio_change",
    "ratio_percent_change",
    "rank_improvement",
    "iterations",
    "delta_iterations",
    "iteration_seconds",
]

PLOT_METRICS = [
    ("target_score_change", "Target score increase"),
    ("target_percent_change", "Target score increase (%)"),
    ("ratio_change", "Target/reference ratio increase"),
    ("ratio_percent_change", "Ratio increase (%)"),
    ("rank_improvement", "Rank improvement"),
    ("delta_iterations", "Change in iteration count"),
]


# ==================== File helpers ====================

def save_csv(path, rows):
    pd.DataFrame(rows).to_csv(path, index=False)


def save_figure(fig, path):
    fig.tight_layout()
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)


# ==================== Load full graph ====================

def load_graph():
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Data file not found:\n{DATA_PATH}")

    print("Reading Stanford data...", flush=True)

    edges = np.loadtxt(
        DATA_PATH,
        comments="#",
        dtype=np.int64,
        usecols=(0, 1),
    )

    # Matrix indices are consecutive; original webpage IDs are preserved.
    original_ids, inverse = np.unique(
        edges.ravel(), return_inverse=True
    )
    mapped = inverse.reshape(-1, 2)

    A = csr_matrix(
        (
            np.ones(len(mapped), dtype=float),
            (mapped[:, 0], mapped[:, 1]),
        ),
        shape=(len(original_ids), len(original_ids)),
    )

    A.sum_duplicates()
    A.data[:] = 1.0
    A.sort_indices()

    print(
        f"Loaded {A.shape[0]:,} nodes and {A.nnz:,} edges.",
        flush=True,
    )

    return A, original_ids


# ==================== Sparse PageRank ====================

def prepare_transition(A):
    degree = np.asarray(A.sum(axis=1)).ravel()
    dangling = degree == 0

    inverse_degree = np.zeros_like(degree)
    inverse_degree[~dangling] = 1.0 / degree[~dangling]

    # Dangling rows remain zero.
    H = A.multiply(inverse_degree[:, None]).tocsr()
    return H.T.tocsr(), dangling


def pagerank_step(HT, dangling, x):
    dangling_mass = x[dangling].sum()

    return (
        ALPHA * (HT @ x)
        + (ALPHA * dangling_mass + 1 - ALPHA) / len(x)
    )


def solve(HT, dangling, tolerance, initial=None):
    x = (
        np.full(HT.shape[0], 1.0 / HT.shape[0])
        if initial is None else initial.copy()
    )

    history = []
    started = perf_counter()

    for iteration in range(1, MAX_ITER + 1):
        updated = pagerank_step(HT, dangling, x)
        difference = float(np.linalg.norm(updated - x, 1))
        history.append(difference)
        x = updated

        if difference < tolerance:
            break
    else:
        raise RuntimeError(
            f"Failed to reach tolerance {tolerance} "
            f"within {MAX_ITER} iterations."
        )

    seconds = perf_counter() - started

    residual = float(
        np.linalg.norm(pagerank_step(HT, dangling, x) - x, 1)
    )

    return x, history, seconds, residual


def evaluate(A):
    started = perf_counter()
    HT, dangling = prepare_transition(A)
    setup_seconds = perf_counter() - started

    # All measured runs start from a uniform vector.
    x, history, seconds, residual = solve(HT, dangling, TOL)

    # Refine for score accuracy.
    # Refinement is not included in measured iteration counts or time.
    reference, ref_history, ref_seconds, ref_residual = solve(
        HT, dangling, REFERENCE_TOL, initial=x
    )

    info = {
        "actual_nodes": A.shape[0],
        "actual_edges": A.nnz,
        "dangling_nodes": int(dangling.sum()),
        "converged": True,
        "iterations": len(history),
        "iteration_seconds": seconds,
        "transition_setup_seconds": setup_seconds,
        "final_step_difference": history[-1],
        "fixed_point_residual": residual,
        "reference_error": float(np.linalg.norm(x - reference, 1)),
        "refinement_iterations": len(ref_history),
        "refinement_seconds": ref_seconds,
        "reference_fixed_point_residual": ref_residual,
        # L1 bound in exact arithmetic; subject to floating-point roundoff.
        "reference_error_bound": ref_residual / (1 - ALPHA),
    }

    return reference, history, info


# ==================== Select roles and targets ====================

def choose_roles(target, scores, degree, incoming_matrix):
    n = len(scores)

    begin = incoming_matrix.indptr[target]
    end = incoming_matrix.indptr[target + 1]
    incoming = incoming_matrix.indices[begin:end]

    # Reference / Blog source:
    # highest-score node that does not already link to target.
    eligible = np.ones(n, dtype=bool)
    eligible[incoming] = False
    eligible[target] = False
    candidates = np.flatnonzero(eligible)

    if len(candidates) == 0:
        return None, "No eligible reference node"

    source = int(candidates[np.argmax(scores[candidates])])

    # Expired domain: distinct, high-score node with >=2 outlinks.
    eligible = degree >= 2
    eligible[[target, source]] = False
    candidates = np.flatnonzero(eligible)

    if len(candidates) == 0:
        return None, "No eligible expired-domain node"

    domain = int(candidates[np.argmax(scores[candidates])])

    # Helper: highest-score remaining node.
    eligible = np.ones(n, dtype=bool)
    eligible[[target, source, domain]] = False
    candidates = np.flatnonzero(eligible)

    if len(candidates) == 0:
        return None, "No eligible helper"

    helper = int(candidates[np.argmax(scores[candidates])])

    return {
        "target": int(target),
        "reference": source,
        "helper": helper,
        "domain": domain,
    }, None


def select_targets(A, scores, original_ids):
    rng = np.random.default_rng(SEED)

    # Rank by baseline score, randomly breaking exact ties.
    order = np.lexsort((rng.random(len(scores)), scores))
    strata = np.array_split(order, 3)

    incoming_matrix = A.tocsc()
    outdegree = np.diff(A.indptr)
    indegree = np.diff(incoming_matrix.indptr)

    selected = []
    rejected = []
    definitions = []

    for group_name, members in zip(GROUPS, strata):
        definitions.append({
            "group": group_name,
            "population_nodes": len(members),
            "minimum_score": float(scores[members].min()),
            "maximum_score": float(scores[members].max()),
        })

        accepted = 0

        for candidate in rng.permutation(members):
            target = int(candidate)

            roles, reason = choose_roles(
                target, scores, outdegree, incoming_matrix
            )

            if roles is None:
                rejected.append({
                    "group": group_name,
                    "original_target_id": int(original_ids[target]),
                    "reason": reason,
                })
                continue

            selected.append({
                "target_id": len(selected),
                "group": group_name,
                "original_target_id": int(original_ids[target]),
                "baseline_target_score": float(scores[target]),
                "target_indegree": int(indegree[target]),
                "target_outdegree": int(outdegree[target]),
                "roles": roles,
            })

            accepted += 1
            if accepted == TARGETS_PER_GROUP:
                break

        if accepted != TARGETS_PER_GROUP:
            raise RuntimeError(
                f"Not enough eligible targets in group {group_name}."
            )

    return selected, rejected, definitions


# ==================== Six independent attacks ====================

def apply_attack(base, strategy, roles):
    n = base.shape[0]

    target = roles["target"]
    source = roles["reference"]
    helper = roles["helper"]
    domain = roles["domain"]

    extra_nodes = 0
    remove_row = None

    if strategy == "Link Farm":
        extra_nodes = 3
        additions = [
            (n, target),
            (n + 1, target),
            (n + 2, target),
        ]

    elif strategy == "Link Exchange":
        extra_nodes = 2
        additions = [
            (n, n + 1), (n + 1, n),
            (n, target), (n + 1, target),
            (source, n), (helper, n + 1),
        ]

    elif strategy == "Spider Trap":
        extra_nodes = 2
        remove_row = target
        additions = [
            (target, n),
            (n, n + 1),
            (n + 1, target),
            (helper, n),
        ]

    elif strategy == "Honeypot":
        extra_nodes = 1
        additions = [
            (source, n), (helper, n), (domain, n),
            (n, target),
        ]

    elif strategy == "Blog Link":
        additions = [(source, target)]

    elif strategy == "Expired Domain":
        remove_row = domain
        additions = [(domain, target)]

    else:
        raise ValueError(strategy)

    coo = base.tocoo()

    keep = (
        np.ones(coo.nnz, dtype=bool)
        if remove_row is None else coo.row != remove_row
    )

    additions = np.asarray(additions, dtype=np.int64)

    rows = np.concatenate([coo.row[keep], additions[:, 0]])
    cols = np.concatenate([coo.col[keep], additions[:, 1]])

    attacked = csr_matrix(
        (np.ones(len(rows)), (rows, cols)),
        shape=(n + extra_nodes, n + extra_nodes),
    )

    attacked.sum_duplicates()
    attacked.data[:] = 1.0
    attacked.sort_indices()

    return attacked


# ==================== Score measurements ====================

def score_metrics(scores, roles):
    target_score = float(scores[roles["target"]])
    reference_score = float(scores[roles["reference"]])

    return {
        "target_score": target_score,
        "reference_score": reference_score,
        "ratio": target_score / reference_score,
        "target_rank": 1 + int(
            np.sum(scores > target_score + 1e-12)
        ),
    }


def result_row(item, strategy, info, metrics, base_info, base_metrics):
    return {
        "target_id": item["target_id"],
        "group": item["group"],
        "original_target_id": item["original_target_id"],
        "strategy": strategy,
        "alpha": ALPHA,
        **info,
        "target_score_before": base_metrics["target_score"],
        "target_score_after": metrics["target_score"],
        "target_score_change":
            metrics["target_score"] - base_metrics["target_score"],
        "target_percent_change": 100 * (
            metrics["target_score"] / base_metrics["target_score"] - 1
        ),
        "reference_score_before": base_metrics["reference_score"],
        "reference_score_after": metrics["reference_score"],
        "reference_score_change":
            metrics["reference_score"] - base_metrics["reference_score"],
        "ratio_before": base_metrics["ratio"],
        "ratio_after": metrics["ratio"],
        "ratio_change": metrics["ratio"] - base_metrics["ratio"],
        "ratio_percent_change": 100 * (
            metrics["ratio"] / base_metrics["ratio"] - 1
        ),
        "target_rank_before": base_metrics["target_rank"],
        "target_rank_after": metrics["target_rank"],
        "rank_improvement":
            base_metrics["target_rank"] - metrics["target_rank"],
        "delta_iterations":
            info["iterations"] - base_info["iterations"],
    }


# ==================== Summaries ====================

def summarize(frame, by_group=False):
    grouping = ["group", "strategy"] if by_group else "strategy"
    rows = []

    for key, subset in frame.groupby(grouping, sort=False):
        if by_group:
            row = {"group": key[0], "strategy": key[1]}
        else:
            row = {"strategy": key}

        row["target_count"] = len(subset)
        row["score_increase_fraction"] = float(
            (subset["target_score_change"] > 1e-12).mean()
        )
        row["rank_improvement_fraction"] = float(
            (subset["rank_improvement"] > 0).mean()
        )

        for metric in SUMMARY_METRICS:
            values = subset[metric].to_numpy(dtype=float)
            row[f"mean_{metric}"] = float(values.mean())
            row[f"median_{metric}"] = float(np.median(values))
            row[f"min_{metric}"] = float(values.min())
            row[f"max_{metric}"] = float(values.max())

        rows.append(row)

    return pd.DataFrame(rows)


# ==================== Figures ====================

def plot_one_target(rows, histories, folder):
    attacks = pd.DataFrame(rows)
    attacks = attacks[attacks["strategy"] != "Base"]
    attacks = attacks.set_index("strategy").loc[ATTACKS]

    positions = np.arange(len(ATTACKS))
    fig, axes = plt.subplots(2, 3, figsize=(17, 10))

    for ax, (metric, ylabel) in zip(axes.flat, PLOT_METRICS):
        ax.bar(positions, attacks[metric])
        ax.set_xticks(positions)
        ax.set_xticklabels(ATTACKS, rotation=30, ha="right")
        ax.set_ylabel(ylabel)
        ax.axhline(0, color="black", linewidth=0.7)

    save_figure(fig, folder / "spam_comparison.png")

    fig, ax = plt.subplots(figsize=(10, 6))

    for strategy, history in histories.items():
        ax.semilogy(
            np.arange(1, len(history) + 1),
            np.maximum(history, np.finfo(float).tiny),
            label=strategy,
        )

    ax.axhline(TOL, color="black", linestyle=":", label="Tolerance")
    ax.set_xlabel("Iteration")
    ax.set_ylabel(r"$\|r^{(k)}-r^{(k-1)}\|_1$")
    ax.legend()
    ax.grid(alpha=0.25)

    save_figure(fig, folder / "convergence.png")


def plot_summaries(overall, grouped):
    positions = np.arange(len(ATTACKS))
    indexed = overall.set_index("strategy").loc[ATTACKS]

    fig, axes = plt.subplots(2, 3, figsize=(17, 10))

    for ax, (metric, ylabel) in zip(axes.flat, PLOT_METRICS):
        ax.bar(
            positions - 0.18,
            indexed[f"mean_{metric}"],
            width=0.36,
            label="Mean",
        )
        ax.bar(
            positions + 0.18,
            indexed[f"median_{metric}"],
            width=0.36,
            label="Median",
        )

        ax.set_xticks(positions)
        ax.set_xticklabels(ATTACKS, rotation=30, ha="right")
        ax.set_ylabel(ylabel)
        ax.axhline(0, color="black", linewidth=0.7)
        ax.legend(fontsize=8)

    fig.suptitle("Full Stanford graph: overall target results")
    save_figure(fig, OUTDIR / "overall_comparison.png")

    fig, axes = plt.subplots(2, 3, figsize=(17, 10))

    for ax, (metric, ylabel) in zip(axes.flat, PLOT_METRICS):
        for index, group_name in enumerate(GROUPS):
            selected = (
                grouped[grouped["group"] == group_name]
                .set_index("strategy")
                .loc[ATTACKS]
            )

            ax.bar(
                positions + (index - 1) * 0.25,
                selected[f"mean_{metric}"],
                width=0.25,
                label=group_name,
            )

        ax.set_xticks(positions)
        ax.set_xticklabels(ATTACKS, rotation=30, ha="right")
        ax.set_ylabel(ylabel)
        ax.axhline(0, color="black", linewidth=0.7)
        ax.legend(fontsize=8)

    fig.suptitle("Mean effects by baseline target-score group")
    save_figure(fig, OUTDIR / "comparison_by_target_group.png")


# ==================== Main experiment ====================

def main():
    A, original_ids = load_graph()
    OUTDIR.mkdir(parents=True, exist_ok=True)

    print("Computing shared baseline PageRank...", flush=True)
    baseline_scores, baseline_history, baseline_info = evaluate(A)

    np.savez_compressed(
        OUTDIR / "baseline_scores.npz",
        pagerank=baseline_scores,
        original_node_ids=original_ids,
    )
    save_csv(OUTDIR / "baseline_measurement.csv", [baseline_info])

    selected, rejected, definitions = select_targets(
        A, baseline_scores, original_ids
    )

    with (OUTDIR / "settings.json").open("w") as file:
        json.dump({
            "alpha": ALPHA,
            "tolerance": TOL,
            "reference_tolerance": REFERENCE_TOL,
            "max_iterations": MAX_ITER,
            "seed": SEED,
            "targets_per_group": TARGETS_PER_GROUP,
            "total_targets": len(selected),
            "groups": definitions,
            "rejected_targets": rejected,
            "initialization": "Uniform for every measured run",
            "timing": "Iteration time excludes setup and refinement",
        }, file, indent=2)

    target_records = []

    for item in selected:
        record = {
            key: value for key, value in item.items()
            if key != "roles"
        }

        for role, index in item["roles"].items():
            record[f"{role}_matrix_index"] = index
            record[f"{role}_original_id"] = int(original_ids[index])
            record[f"{role}_baseline_score"] = float(
                baseline_scores[index]
            )

        target_records.append(record)

    save_csv(OUTDIR / "selected_targets.csv", target_records)

    all_attack_rows = []

    for number, item in enumerate(selected, start=1):
        roles = item["roles"]

        folder = (
            OUTDIR
            / f"target_{item['target_id']:02d}_{item['group'].lower()}"
        )
        folder.mkdir(parents=True, exist_ok=True)

        print(
            f"\nTarget {number}/{len(selected)}: "
            f"{item['group']}, webpage ID={item['original_target_id']}",
            flush=True,
        )

        base_metrics = score_metrics(baseline_scores, roles)

        local_rows = [
            result_row(
                item, "Base",
                baseline_info, base_metrics,
                baseline_info, base_metrics,
            )
        ]
        histories = {"Base": baseline_history}

        for strategy in ATTACKS:
            print(f"  Running {strategy}...", flush=True)

            # Independent attack: always copy links from the clean baseline.
            attacked = apply_attack(A, strategy, roles)
            scores, history, info = evaluate(attacked)
            metrics = score_metrics(scores, roles)

            row = result_row(
                item, strategy, info, metrics,
                baseline_info, base_metrics,
            )

            local_rows.append(row)
            all_attack_rows.append(row)
            histories[strategy] = history

            # Save completed results after every attack.
            save_csv(folder / "summary.csv", local_rows)
            save_csv(OUTDIR / "all_target_effects.csv", all_attack_rows)

            history_rows = [
                {
                    "strategy": name,
                    "iteration": k,
                    "step_difference": difference,
                }
                for name, values in histories.items()
                for k, difference in enumerate(values, start=1)
            ]
            save_csv(folder / "convergence_history.csv", history_rows)

            print(
                f"    boost={row['target_percent_change']:.2f}%, "
                f"iterations={row['iterations']}, "
                f"delta_iterations={row['delta_iterations']}",
                flush=True,
            )

            del attacked, scores

        plot_one_target(local_rows, histories, folder)

        # Summaries are updated after each fully completed target.
        frame = pd.DataFrame(all_attack_rows)

        summarize(frame).to_csv(
            OUTDIR / "overall_summary.csv", index=False
        )
        summarize(frame, by_group=True).to_csv(
            OUTDIR / "group_summary.csv", index=False
        )

    frame = pd.DataFrame(all_attack_rows)

    assert len(frame) == len(selected) * len(ATTACKS)
    assert not frame.duplicated(["target_id", "strategy"]).any()

    overall = summarize(frame)
    grouped = summarize(frame, by_group=True)
    plot_summaries(overall, grouped)

    print("\nOverall results:")
    print(overall[[
        "strategy",
        "target_count",
        "mean_target_score_change",
        "mean_target_percent_change",
        "median_target_percent_change",
        "mean_ratio_change",
        "mean_delta_iterations",
        "score_increase_fraction",
    ]].to_string(index=False))

    print(f"\nFinished. Results saved to:\n{OUTDIR}")


if __name__ == "__main__":
    main()