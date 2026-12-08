# # # # # # # # from pathlib import Path

# # # # # # # # import pandas as pd
# # # # # # # # import matplotlib.pyplot as plt


# # # # # # # # RESULTS = (
# # # # # # # #     Path(__file__).resolve().parent
# # # # # # # #     / "results"
# # # # # # # #     / "random_graph_experiments_powers_of_two_power_iteration"
# # # # # # # # )

# # # # # # # # data = pd.read_csv(RESULTS / "all_spam_effects.csv")

# # # # # # # # strategies = [
# # # # # # # #     "Link Farm",
# # # # # # # #     "Link Exchange",
# # # # # # # #     "Spider Trap",
# # # # # # # #     "Honeypot",
# # # # # # # #     "Blog Link",
# # # # # # # #     "Expired Domain",
# # # # # # # # ]

# # # # # # # # panels = [
# # # # # # # #     (
# # # # # # # #         "target_percent_change",
# # # # # # # #         "(a) Increase in target PageRank score",
# # # # # # # #         "Increase relative to baseline (%)",
# # # # # # # #     ),
# # # # # # # #     (
# # # # # # # #         "ratio_percent_change",
# # # # # # # #         "(b) Increase in target-to-reference score ratio",
# # # # # # # #         "Increase relative to baseline (%)",
# # # # # # # #     ),
# # # # # # # # ]

# # # # # # # # fig, axes = plt.subplots(1, 2, figsize=(13, 4.8))

# # # # # # # # for ax, (metric, title, ylabel) in zip(axes, panels):
# # # # # # # #     for index, strategy in enumerate(strategies):
# # # # # # # #         grouped = (
# # # # # # # #             data[data["strategy"] == strategy]
# # # # # # # #             .groupby("n")[metric]
# # # # # # # #         )

# # # # # # # #         mean = grouped.mean().sort_index()
# # # # # # # #         q25 = grouped.quantile(0.25).reindex(mean.index)
# # # # # # # #         q75 = grouped.quantile(0.75).reindex(mean.index)

# # # # # # # #         color = f"C{index}"

# # # # # # # #         ax.plot(
# # # # # # # #             mean.index,
# # # # # # # #             mean.values,
# # # # # # # #             marker="o",
# # # # # # # #             linewidth=2,
# # # # # # # #             markersize=5,
# # # # # # # #             color=color,
# # # # # # # #             label=strategy,
# # # # # # # #         )

# # # # # # # #         ax.fill_between(
# # # # # # # #             mean.index.to_numpy(),
# # # # # # # #             q25.to_numpy(),
# # # # # # # #             q75.to_numpy(),
# # # # # # # #             color=color,
# # # # # # # #             alpha=0.12,
# # # # # # # #             linewidth=0,
# # # # # # # #         )

# # # # # # # #     ax.set_title(title, fontsize=12)
# # # # # # # #     ax.set_xlabel("Baseline number of nodes")
# # # # # # # #     ax.set_ylabel(ylabel)
# # # # # # # #     ax.set_xticks(sorted(data["n"].unique()))
# # # # # # # #     ax.set_ylim(bottom=0)
# # # # # # # #     ax.grid(alpha=0.25)
# # # # # # # #     ax.set_axisbelow(True)

# # # # # # # # # Overall title.
# # # # # # # # fig.suptitle(
# # # # # # # #     "Effect of Link Spam on PageRank Across Network Sizes",
# # # # # # # #     fontsize=15,
# # # # # # # #     fontweight="bold",
# # # # # # # #     y=1.03,
# # # # # # # # )

# # # # # # # # # One shared legend.
# # # # # # # # handles, labels = axes[0].get_legend_handles_labels()
# # # # # # # # fig.legend(
# # # # # # # #     handles,
# # # # # # # #     labels,
# # # # # # # #     loc="upper center",
# # # # # # # #     bbox_to_anchor=(0.5, 0.96),
# # # # # # # #     ncol=6,
# # # # # # # #     frameon=False,
# # # # # # # #     fontsize=9,
# # # # # # # # )

# # # # # # # # # Leave space for the overall title and legend.
# # # # # # # # fig.tight_layout(rect=[0, 0, 1, 1])

# # # # # # # # for extension in ["png"]:
# # # # # # # #     output = RESULTS / f"score_comparison_side_by_side.{extension}"
# # # # # # # #     fig.savefig(output, dpi=300, bbox_inches="tight")
# # # # # # # #     print(f"Saved: {output}")

# # # # # # # # # # plt.close(fig)

# # # # # # # # # from pathlib import Path

# # # # # # # # # import pandas as pd
# # # # # # # # # import matplotlib.pyplot as plt


# # # # # # # # # RESULTS = (
# # # # # # # # #     Path(__file__).resolve().parent
# # # # # # # # #     / "results"
# # # # # # # # #     / "random_graph_experiments_powers_of_two_power_iteration"
# # # # # # # # # )

# # # # # # # # # data = pd.read_csv(RESULTS / "all_spam_effects.csv")

# # # # # # # # # strategies = [
# # # # # # # # #     "Link Farm",
# # # # # # # # #     "Link Exchange",
# # # # # # # # #     "Spider Trap",
# # # # # # # # #     "Honeypot",
# # # # # # # # #     "Blog Link",
# # # # # # # # #     "Expired Domain",
# # # # # # # # # ]

# # # # # # # # # panels = [
# # # # # # # # #     (
# # # # # # # # #         "delta_lambda2",
# # # # # # # # #         "(a) Change in second eigenvalue magnitude",
# # # # # # # # #         r"$|\lambda_2(G_{\mathrm{spam}})|"
# # # # # # # # #         r" - |\lambda_2(G_{\mathrm{base}})|$",
# # # # # # # # #     ),
# # # # # # # # #     (
# # # # # # # # #         "delta_iterations",
# # # # # # # # #         "(b) Change in iterations to convergence",
# # # # # # # # #         r"$K_{\mathrm{spam}} - K_{\mathrm{base}}$",
# # # # # # # # #     ),
# # # # # # # # # ]

# # # # # # # # # fig, axes = plt.subplots(1, 2, figsize=(13, 5))

# # # # # # # # # for ax, (metric, title, ylabel) in zip(axes, panels):
# # # # # # # # #     for index, strategy in enumerate(strategies):
# # # # # # # # #         grouped = (
# # # # # # # # #             data[data["strategy"] == strategy]
# # # # # # # # #             .groupby("n")[metric]
# # # # # # # # #         )

# # # # # # # # #         mean = grouped.mean().sort_index()
# # # # # # # # #         q25 = grouped.quantile(0.25).reindex(mean.index)
# # # # # # # # #         q75 = grouped.quantile(0.75).reindex(mean.index)

# # # # # # # # #         color = f"C{index}"

# # # # # # # # #         ax.plot(
# # # # # # # # #             mean.index,
# # # # # # # # #             mean.values,
# # # # # # # # #             marker="o",
# # # # # # # # #             linewidth=2,
# # # # # # # # #             markersize=5,
# # # # # # # # #             color=color,
# # # # # # # # #             label=strategy,
# # # # # # # # #         )

# # # # # # # # #         ax.fill_between(
# # # # # # # # #             mean.index.to_numpy(),
# # # # # # # # #             q25.to_numpy(),
# # # # # # # # #             q75.to_numpy(),
# # # # # # # # #             color=color,
# # # # # # # # #             alpha=0.12,
# # # # # # # # #             linewidth=0,
# # # # # # # # #         )

# # # # # # # # #     ax.axhline(0, color="black", linewidth=0.9)
# # # # # # # # #     ax.set_title(title, fontsize=12)
# # # # # # # # #     ax.set_xlabel("Baseline number of nodes")
# # # # # # # # #     ax.set_ylabel(ylabel, fontsize=11)
# # # # # # # # #     ax.set_xticks(sorted(data["n"].unique()))
# # # # # # # # #     ax.grid(alpha=0.25)
# # # # # # # # #     ax.set_axisbelow(True)

# # # # # # # # # fig.suptitle(
# # # # # # # # #     "Effect of Link Spam on PageRank Convergence",
# # # # # # # # #     fontsize=15,
# # # # # # # # #     fontweight="bold",
# # # # # # # # #     y=0.98,
# # # # # # # # # )

# # # # # # # # # handles, labels = axes[0].get_legend_handles_labels()
# # # # # # # # # fig.legend(
# # # # # # # # #     handles,
# # # # # # # # #     labels,
# # # # # # # # #     loc="upper center",
# # # # # # # # #     bbox_to_anchor=(0.5, 0.91),
# # # # # # # # #     ncol=6,
# # # # # # # # #     frameon=False,
# # # # # # # # #     fontsize=9,
# # # # # # # # # )

# # # # # # # # # # Explicit spacing keeps the title, legend, and panels compact.
# # # # # # # # # fig.subplots_adjust(
# # # # # # # # #     left=0.08,
# # # # # # # # #     right=0.99,
# # # # # # # # #     bottom=0.11,
# # # # # # # # #     top=0.82,
# # # # # # # # #     wspace=0.1,
# # # # # # # # # )

# # # # # # # # # output = RESULTS / "convergence_comparison_side_by_side.png"
# # # # # # # # # fig.savefig(output, dpi=300, bbox_inches="tight")
# # # # # # # # # plt.close(fig)

# # # # # # # # # print(f"Saved: {output}")

# # # # # # # # # # # # # from pathlib import Path

# # # # # # # # # # # # # import numpy as np
# # # # # # # # # # # # # import pandas as pd
# # # # # # # # # # # # # import matplotlib.pyplot as plt


# # # # # # # # # # # # # RESULTS = (
# # # # # # # # # # # # #     Path(__file__).resolve().parent
# # # # # # # # # # # # #     / "results"
# # # # # # # # # # # # #     / "stanford_full_multi_target"
# # # # # # # # # # # # # )

# # # # # # # # # # # # # data = pd.read_csv(RESULTS / "group_summary.csv")

# # # # # # # # # # # # # strategies = [
# # # # # # # # # # # # #     "Link Farm",
# # # # # # # # # # # # #     "Link Exchange",
# # # # # # # # # # # # #     "Spider Trap",
# # # # # # # # # # # # #     "Honeypot",
# # # # # # # # # # # # #     "Blog Link",
# # # # # # # # # # # # #     "Expired Domain",
# # # # # # # # # # # # # ]

# # # # # # # # # # # # # groups = ["Low", "Medium", "High"]
# # # # # # # # # # # # # colors = ["#4C78A8", "#72B7B2", "#F2A541"]

# # # # # # # # # # # # # panels = [
# # # # # # # # # # # # #     (
# # # # # # # # # # # # #         "mean_target_percent_change",
# # # # # # # # # # # # #         "(a) Increase in target PageRank score",
# # # # # # # # # # # # #     ),
# # # # # # # # # # # # #     (
# # # # # # # # # # # # #         "mean_ratio_percent_change",
# # # # # # # # # # # # #         "(b) Increase in target-to-reference score ratio",
# # # # # # # # # # # # #     ),
# # # # # # # # # # # # # ]

# # # # # # # # # # # # # fig, axes = plt.subplots(
# # # # # # # # # # # # #     1, 2,
# # # # # # # # # # # # #     figsize=(13, 5.5),
# # # # # # # # # # # # #     sharey=True,
# # # # # # # # # # # # # )

# # # # # # # # # # # # # positions = np.arange(len(strategies))
# # # # # # # # # # # # # width = 0.25

# # # # # # # # # # # # # for ax, (metric, title) in zip(axes, panels):
# # # # # # # # # # # # #     for index, (group, color) in enumerate(zip(groups, colors)):
# # # # # # # # # # # # #         selected = (
# # # # # # # # # # # # #             data[data["group"] == group]
# # # # # # # # # # # # #             .set_index("strategy")
# # # # # # # # # # # # #             .loc[strategies]
# # # # # # # # # # # # #         )

# # # # # # # # # # # # #         values = selected[metric].to_numpy()

# # # # # # # # # # # # #         bars = ax.bar(
# # # # # # # # # # # # #             positions + (index - 1) * width,
# # # # # # # # # # # # #             values,
# # # # # # # # # # # # #             width=width,
# # # # # # # # # # # # #             color=color,
# # # # # # # # # # # # #             label=group,
# # # # # # # # # # # # #         )

# # # # # # # # # # # # #         ax.bar_label(
# # # # # # # # # # # # #             bars,
# # # # # # # # # # # # #             labels=[f"{value:,.1f}%" for value in values],
# # # # # # # # # # # # #             padding=4,
# # # # # # # # # # # # #             fontsize=7,
# # # # # # # # # # # # #             rotation=90,
# # # # # # # # # # # # #         )

# # # # # # # # # # # # #     ax.set_title(title, fontsize=12, pad=10)
# # # # # # # # # # # # #     ax.set_xticks(positions)
# # # # # # # # # # # # #     ax.set_xticklabels(strategies, rotation=25, ha="right")
# # # # # # # # # # # # #     ax.set_ylabel("Mean increase relative to baseline (%)")
# # # # # # # # # # # # #     ax.set_ylim(bottom=0)
# # # # # # # # # # # # #     ax.tick_params(axis="y", labelleft=True)

# # # # # # # # # # # # #     # Scientific notation: axis values are multiplied by 10^6.
# # # # # # # # # # # # #     ax.ticklabel_format(
# # # # # # # # # # # # #         axis="y",
# # # # # # # # # # # # #         style="sci",
# # # # # # # # # # # # #         scilimits=(6, 6),
# # # # # # # # # # # # #         useMathText=True,
# # # # # # # # # # # # #     )

# # # # # # # # # # # # #     ax.grid(axis="y", alpha=0.25)
# # # # # # # # # # # # #     ax.set_axisbelow(True)

# # # # # # # # # # # # # largest_value = data[
# # # # # # # # # # # # #     ["mean_target_percent_change", "mean_ratio_percent_change"]
# # # # # # # # # # # # # ].to_numpy().max()

# # # # # # # # # # # # # axes[0].set_ylim(0, largest_value * 1.35)

# # # # # # # # # # # # # fig.suptitle(
# # # # # # # # # # # # #     "Effect of Link Spam on PageRank in the Full Stanford Web Graph",
# # # # # # # # # # # # #     fontsize=14,
# # # # # # # # # # # # #     fontweight="bold",
# # # # # # # # # # # # #     y=0.98,
# # # # # # # # # # # # # )

# # # # # # # # # # # # # handles, labels = axes[0].get_legend_handles_labels()
# # # # # # # # # # # # # fig.legend(
# # # # # # # # # # # # #     handles,
# # # # # # # # # # # # #     labels,
# # # # # # # # # # # # #     title="Baseline target-score group",
# # # # # # # # # # # # #     loc="upper center",
# # # # # # # # # # # # #     bbox_to_anchor=(0.5, 0.95),
# # # # # # # # # # # # #     ncol=3,
# # # # # # # # # # # # #     frameon=False,
# # # # # # # # # # # # #     fontsize=10,
# # # # # # # # # # # # #     title_fontsize=10,
# # # # # # # # # # # # # )

# # # # # # # # # # # # # fig.subplots_adjust(
# # # # # # # # # # # # #     left=0.08,
# # # # # # # # # # # # #     right=0.99,
# # # # # # # # # # # # #     bottom=0.21,
# # # # # # # # # # # # #     top=0.80,
# # # # # # # # # # # # #     wspace=0.11,
# # # # # # # # # # # # # )

# # # # # # # # # # # # # output = RESULTS / "stanford_score_comparison_side_by_side.png"
# # # # # # # # # # # # # fig.savefig(output, dpi=300, bbox_inches="tight")
# # # # # # # # # # # # # plt.close(fig)

# # # # # # # # # # # # # print(f"Saved: {output}")

# # # # # # # # # # # # from pathlib import Path

# # # # # # # # # # # # import numpy as np
# # # # # # # # # # # # import pandas as pd
# # # # # # # # # # # # import matplotlib.pyplot as plt


# # # # # # # # # # # # RESULTS = (
# # # # # # # # # # # #     Path(__file__).resolve().parent
# # # # # # # # # # # #     / "results"
# # # # # # # # # # # #     / "stanford_full_multi_target"
# # # # # # # # # # # # )

# # # # # # # # # # # # data = pd.read_csv(RESULTS / "overall_summary.csv")

# # # # # # # # # # # # print(data[[
# # # # # # # # # # # #     "strategy",
# # # # # # # # # # # #     "min_delta_iterations",
# # # # # # # # # # # #     "mean_delta_iterations",
# # # # # # # # # # # #     "median_delta_iterations",
# # # # # # # # # # # #     "max_delta_iterations",
# # # # # # # # # # # # ]].to_string(index=False))

# # # # # # # # # # # # strategies = [
# # # # # # # # # # # #     "Link Farm",
# # # # # # # # # # # #     "Link Exchange",
# # # # # # # # # # # #     "Spider Trap",
# # # # # # # # # # # #     "Honeypot",
# # # # # # # # # # # #     "Blog Link",
# # # # # # # # # # # #     "Expired Domain",
# # # # # # # # # # # # ]

# # # # # # # # # # # # data = data.set_index("strategy").loc[strategies]

# # # # # # # # # # # # positions = np.arange(len(strategies))
# # # # # # # # # # # # width = 0.36

# # # # # # # # # # # # fig, ax = plt.subplots(figsize=(8, 5.5))

# # # # # # # # # # # # mean_bars = ax.bar(
# # # # # # # # # # # #     positions - width / 2,
# # # # # # # # # # # #     data["mean_delta_iterations"],
# # # # # # # # # # # #     width=width,
# # # # # # # # # # # #     label="Mean",
# # # # # # # # # # # #     color="#7B9EAE",
# # # # # # # # # # # #     edgecolor="white",
# # # # # # # # # # # #     linewidth=0.5,
# # # # # # # # # # # # )

# # # # # # # # # # # # median_bars = ax.bar(
# # # # # # # # # # # #     positions + width / 2,
# # # # # # # # # # # #     data["median_delta_iterations"],
# # # # # # # # # # # #     width=width,
# # # # # # # # # # # #     label="Median",
# # # # # # # # # # # #     color="#C98986",
# # # # # # # # # # # #     edgecolor="white",
# # # # # # # # # # # #     linewidth=0.5,
# # # # # # # # # # # # )

# # # # # # # # # # # # # Label every bar, including zero values.
# # # # # # # # # # # # for bars in [mean_bars, median_bars]:
# # # # # # # # # # # #     ax.bar_label(
# # # # # # # # # # # #         bars,
# # # # # # # # # # # #         fmt="%.2f",
# # # # # # # # # # # #         padding=4,
# # # # # # # # # # # #         fontsize=9,
# # # # # # # # # # # #     )

# # # # # # # # # # # # ax.set_title(
# # # # # # # # # # # #     "Effect of Link Spam on PageRank Convergence\n"
# # # # # # # # # # # #     "Full Stanford Web Graph",
# # # # # # # # # # # #     fontsize=13,
# # # # # # # # # # # #     fontweight="bold",
# # # # # # # # # # # #     pad=12,
# # # # # # # # # # # # )

# # # # # # # # # # # # ax.set_ylabel(
# # # # # # # # # # # #     r"Additional iterations relative to baseline "
# # # # # # # # # # # #     r"($K_{\mathrm{spam}}-K_{\mathrm{base}}$)"
# # # # # # # # # # # # )

# # # # # # # # # # # # ax.set_xticks(positions)
# # # # # # # # # # # # ax.set_xticklabels(strategies, rotation=25, ha="right")

# # # # # # # # # # # # ax.axhline(0, color="black", linewidth=0.8)
# # # # # # # # # # # # ax.grid(axis="y", alpha=0.25)
# # # # # # # # # # # # ax.set_axisbelow(True)
# # # # # # # # # # # # ax.legend(frameon=False)

# # # # # # # # # # # # # Leave room for value labels and allow negative changes.
# # # # # # # # # # # # values = data[
# # # # # # # # # # # #     ["mean_delta_iterations", "median_delta_iterations"]
# # # # # # # # # # # # ].to_numpy()

# # # # # # # # # # # # lower = min(0.0, float(values.min()))
# # # # # # # # # # # # upper = max(0.0, float(values.max()))
# # # # # # # # # # # # span = max(upper - lower, 0.2)

# # # # # # # # # # # # ax.set_ylim(
# # # # # # # # # # # #     lower - (0.15 * span if lower < 0 else 0),
# # # # # # # # # # # #     upper + 0.20 * span,
# # # # # # # # # # # # )

# # # # # # # # # # # # fig.tight_layout()

# # # # # # # # # # # # output = RESULTS / "iteration_change_mean_median.png"
# # # # # # # # # # # # fig.savefig(output, dpi=300, bbox_inches="tight")
# # # # # # # # # # # # plt.close(fig)

# # # # # # # # # # # # print(f"Saved: {output}")


# # # # # # # # # # # from pathlib import Path

# # # # # # # # # # # import numpy as np
# # # # # # # # # # # import pandas as pd
# # # # # # # # # # # import matplotlib.pyplot as plt


# # # # # # # # # # # RESULTS = (
# # # # # # # # # # #     Path(__file__).resolve().parent
# # # # # # # # # # #     / "results"
# # # # # # # # # # #     / "stanford_full_multi_target"
# # # # # # # # # # # )

# # # # # # # # # # # data = pd.read_csv(RESULTS / "group_summary.csv")

# # # # # # # # # # # strategies = [
# # # # # # # # # # #     "Link Farm",
# # # # # # # # # # #     "Link Exchange",
# # # # # # # # # # #     "Spider Trap",
# # # # # # # # # # #     "Honeypot",
# # # # # # # # # # #     "Blog Link",
# # # # # # # # # # #     "Expired Domain",
# # # # # # # # # # # ]

# # # # # # # # # # # groups = ["Low", "Medium", "High"]
# # # # # # # # # # # colors = ["#4C78A8", "#72B7B2", "#F2A541"]

# # # # # # # # # # # positions = np.arange(len(strategies))
# # # # # # # # # # # width = 0.25

# # # # # # # # # # # fig, ax = plt.subplots(figsize=(10, 6))

# # # # # # # # # # # all_values = []

# # # # # # # # # # # for index, (group, color) in enumerate(zip(groups, colors)):
# # # # # # # # # # #     selected = (
# # # # # # # # # # #         data[data["group"] == group]
# # # # # # # # # # #         .set_index("strategy")
# # # # # # # # # # #         .loc[strategies]
# # # # # # # # # # #     )

# # # # # # # # # # #     values = selected["mean_delta_iterations"].to_numpy()
# # # # # # # # # # #     all_values.extend(values)

# # # # # # # # # # #     bars = ax.bar(
# # # # # # # # # # #         positions + (index - 1) * width,
# # # # # # # # # # #         values,
# # # # # # # # # # #         width=width,
# # # # # # # # # # #         label=group,
# # # # # # # # # # #         color=color,
# # # # # # # # # # #         edgecolor="white",
# # # # # # # # # # #         linewidth=0.5,
# # # # # # # # # # #     )

# # # # # # # # # # #     ax.bar_label(
# # # # # # # # # # #         bars,
# # # # # # # # # # #         labels=[f"{value:.2f}" for value in values],
# # # # # # # # # # #         padding=4,
# # # # # # # # # # #         fontsize=9,
# # # # # # # # # # #     )

# # # # # # # # # # # ax.set_title(
# # # # # # # # # # #     "Effect of Link Spam on PageRank Convergence\n"
# # # # # # # # # # #     "Full Stanford Web Graph",
# # # # # # # # # # #     fontsize=15,
# # # # # # # # # # #     fontweight="bold",
# # # # # # # # # # #     pad=14,
# # # # # # # # # # # )

# # # # # # # # # # # ax.set_ylabel(
# # # # # # # # # # #     "Mean additional iterations relative to baseline\n"
# # # # # # # # # # #     r"($K_{\mathrm{spam}}-K_{\mathrm{base}}$)",
# # # # # # # # # # #     fontsize=11,
# # # # # # # # # # # )

# # # # # # # # # # # ax.set_xticks(positions)
# # # # # # # # # # # ax.set_xticklabels(strategies, rotation=25, ha="right", fontsize=10)

# # # # # # # # # # # ax.legend(
# # # # # # # # # # #     title="Baseline target-score group",
# # # # # # # # # # #     loc="upper left",
# # # # # # # # # # #     frameon=False,
# # # # # # # # # # #     fontsize=10,
# # # # # # # # # # #     title_fontsize=10,
# # # # # # # # # # # )

# # # # # # # # # # # ax.axhline(0, color="#444444", linewidth=0.8)
# # # # # # # # # # # ax.grid(axis="y", alpha=0.25)
# # # # # # # # # # # ax.set_axisbelow(True)

# # # # # # # # # # # lower = min(0.0, min(all_values))
# # # # # # # # # # # upper = max(0.0, max(all_values))
# # # # # # # # # # # span = max(upper - lower, 1.0)

# # # # # # # # # # # ax.set_ylim(
# # # # # # # # # # #     lower - (0.15 * span if lower < 0 else 0),
# # # # # # # # # # #     upper + 0.18 * span,
# # # # # # # # # # # )

# # # # # # # # # # # fig.tight_layout()

# # # # # # # # # # # output = RESULTS / "iteration_change_by_target_group.png"
# # # # # # # # # # # fig.savefig(output, dpi=300, bbox_inches="tight")
# # # # # # # # # # # plt.close(fig)

# # # # # # # # # # # print(f"Saved: {output}")

# from pathlib import Path

# import numpy as np
# import pandas as pd
# import matplotlib.pyplot as plt

# RESULTS = (
#     Path(__file__).resolve().parent
#     / "results"
#     / "results_structure_n6_low_targets"
# )

# data = pd.read_csv(RESULTS / "target_reference_details.csv")

# strategies = [
#     "Link Farm",
#     "Link Exchange",
#     "Spider Trap",
#     "Honeypot",
#     "Blog Link",
#     "Expired Domain",
# ]

# baselines = [
#     "Centralized",
#     "Dangling",
#     "Community",
#     "Distributed",
# ]

# # colors = [
# #     "#4C78A8",  # Blue
# #     "#72B7B2",  # Teal
# #     "#F2A541",  # Gold
# #     "#C98986",  # Rose
# # ]

# colors = ["#927DBD", "#7EBE8A", "#E3A985", "#80B0DD"]

# # Compute both percentage changes explicitly.
# data["target_increase_pct"] = 100 * (
#     data["target_score_after"] / data["target_score_before"] - 1
# )

# ratio_before = (
#     data["target_score_before"] / data["reference_score_before"]
# )
# ratio_after = (
#     data["target_score_after"] / data["reference_score_after"]
# )

# data["ratio_increase_pct"] = 100 * (
#     ratio_after / ratio_before - 1
# )

# panels = [
#     (
#         "target_increase_pct",
#         "(a) Percentage increase in target PageRank",
#     ),
#     (
#         "ratio_increase_pct",
#         "(b) Percentage increase in target-to-reference ratio",
#     ),
# ]

# fig, axes = plt.subplots(1, 2, figsize=(13, 5.5))

# positions = np.arange(len(strategies))
# width = 0.19

# for ax, (metric, title) in zip(axes, panels):
#     for index, (baseline, color) in enumerate(
#         zip(baselines, colors)
#     ):
#         subset = (
#             data.loc[data["baseline"] == baseline]
#             .set_index("strategy")
#             .reindex(strategies)
#         )

#         if subset[metric].isna().any():
#             raise ValueError(
#                 f"Missing results for {baseline}: {metric}"
#             )

#         offset = (index - (len(baselines) - 1) / 2) * width

#         values = subset[metric].to_numpy()

#         bars = ax.bar(
#             positions + offset,
#             values,
#             width=width,
#             color=color,
#             label=baseline,
#         )

#         ax.bar_label(
#             bars,
#             labels=[f"{value:.1f}%" for value in values],
#             padding=4,
#             fontsize=8,
#             rotation=90,
#         )

#     ax.set_title(title, fontsize=12, pad=9)
#     ax.set_ylabel("Increase relative to baseline (%)", fontsize=11)
#     ax.set_xticks(positions)
#     ax.set_xticklabels(
#         strategies,
#         rotation=25,
#         ha="right",
#         fontsize=10,
#     )

#     ax.axhline(0, color="black", linewidth=0.8)
#     ax.grid(axis="y", alpha=0.22)
#     ax.set_axisbelow(True)
#     ax.margins(y=0.2)

# fig.suptitle(
#     "Effect of Link Spam on PageRank Across Four Graph Structures",
#     fontsize=15,
#     fontweight="bold",
#     y=0.98,
# )

# handles, labels = axes[0].get_legend_handles_labels()
# fig.legend(
#     handles,
#     labels,
#     loc="upper center",
#     bbox_to_anchor=(0.5, 0.92),
#     ncol=4,
#     frameon=False,
#     fontsize=11,
# )

# fig.subplots_adjust(
#     left=0.07,
#     right=0.99,
#     bottom=0.22,
#     top=0.80,
#     wspace=0.23,
# )

# output = RESULTS / "n6_score_comparison_side_by_side.png"
# fig.savefig(output, dpi=300, bbox_inches="tight")
# plt.close(fig)

# print(f"Saved: {output}")

# # from pathlib import Path

# # import numpy as np
# # import pandas as pd
# # import matplotlib.pyplot as plt
# # from matplotlib.patches import Patch
# # from matplotlib.lines import Line2D
# # from matplotlib.ticker import MaxNLocator

# # RESULTS = (
# #     Path(__file__).resolve().parent
# #     / "results"
# #     / "results_structure_n6_low_targets"
# # )

# # baselines = [
# #     ("Centralized", "centralized"),
# #     ("Dangling", "dangling"),
# #     ("Community", "community"),
# #     ("Distributed", "distributed"),
# # ]

# # strategies = [
# #     "Base",
# #     "Link Farm",
# #     "Link Exchange",
# #     "Spider Trap",
# #     "Honeypot",
# #     "Blog Link",
# #     "Expired Domain",
# # ]

# # colors = ["#927DBD", "#7EBE8A", "#E3A985", "#80B0DD"]
# # markers = ["o", "s", "^", "D"]

# # fig, ax_iterations = plt.subplots(figsize=(14, 6.5))
# # ax_eigenvalues = ax_iterations.twinx()

# # positions = np.arange(len(strategies))
# # width = 0.18
# # max_iterations = 0

# # for index, ((name, folder), color, marker) in enumerate(
# #     zip(baselines, colors, markers)
# # ):
# #     summary = pd.read_csv(
# #         RESULTS / folder / "convergence_summary_alpha085.csv"
# #     ).set_index("graph").reindex(strategies)

# #     if summary[["iterations", "lambda_2"]].isna().any().any():
# #         raise ValueError(f"Missing convergence results for {name}")

# #     iterations = summary["iterations"].to_numpy()
# #     lambda2 = summary["lambda_2"].to_numpy()

# #     # Each eigenvalue marker aligns with its corresponding bar.
# #     x = positions + (index - 1.5) * width

# #     bars = ax_iterations.bar(
# #         x,
# #         iterations,
# #         width=width,
# #         color=color,
# #         alpha=0.7,
# #         edgecolor="white",
# #         linewidth=0.5,
# #     )

# #     ax_iterations.bar_label(
# #         bars,
# #         labels=[f"{int(value)}" for value in iterations],
# #         padding=3,
# #         fontsize=8,
# #     )

# #     ax_eigenvalues.plot(
# #         x,
# #         lambda2,
# #         color=color,
# #         marker=marker,
# #         markersize=6,
# #         markeredgecolor="white",
# #         markeredgewidth=0.6,
# #         linewidth=2,
# #     )

# #     max_iterations = max(max_iterations, float(iterations.max()))

# # ax_iterations.set_xticks(positions)
# # ax_iterations.set_xticklabels(
# #     strategies,
# #     rotation=20,
# #     ha="right",
# #     fontsize=11,
# # )

# # ax_iterations.set_ylabel(
# #     "Iterations to convergence (bars)",
# #     fontsize=12,
# # )
# # ax_eigenvalues.set_ylabel(
# #     r"Second eigenvalue magnitude $|\lambda_2|$ (lines)",
# #     fontsize=12,
# # )

# # ax_iterations.set_ylim(0, max_iterations * 1.22)
# # ax_iterations.yaxis.set_major_locator(MaxNLocator(integer=True))
# # ax_eigenvalues.set_ylim(0, 0.92)

# # ax_iterations.grid(axis="y", alpha=0.2)
# # ax_iterations.set_axisbelow(True)

# # fig.suptitle(
# #     "Power-Iteration Convergence Across Four Graph Structures\n"
# #     r"Iteration Counts and $|\lambda_2|$ "
# #     r"($n=6$, $\alpha=0.85$, $\tau=10^{-10}$)",
# #     fontsize=15,
# #     fontweight="bold",
# #     y=0.98,
# # )

# # # Color identifies graph structure.
# # structure_handles = [
# #     Patch(facecolor=color, label=name)
# #     for (name, _), color in zip(baselines, colors)
# # ]

# # # Shape identifies the quantity and its axis.
# # metric_handles = [
# #     Patch(
# #         facecolor="gray",
# #         alpha=0.65,
# #         label="Bars: iterations (left axis)",
# #     ),
# #     Line2D(
# #         [0], [0],
# #         color="gray",
# #         marker="o",
# #         linewidth=2,
# #         label=r"Lines: $|\lambda_2|$ (right axis)",
# #     ),
# # ]

# # fig.legend(
# #     handles=structure_handles,
# #     loc="upper center",
# #     bbox_to_anchor=(0.5, 0.905),
# #     ncol=4,
# #     frameon=False,
# #     fontsize=11,
# #     borderaxespad=0,
# # )

# # fig.legend(
# #     handles=metric_handles,
# #     loc="upper center",
# #     bbox_to_anchor=(0.5, 0.86),
# #     ncol=2,
# #     frameon=False,
# #     fontsize=10,
# #     borderaxespad=0,
# # )

# # fig.subplots_adjust(
# #     left=0.07,
# #     right=0.93,
# #     bottom=0.19,
# #     top=0.81,
# # )

# # output = RESULTS / "n6_iterations_and_eigenvalues_combined.png"
# # fig.savefig(output, dpi=300, bbox_inches="tight")
# # plt.close(fig)

# # print(f"Saved: {output}")

# # # from pathlib import Path

# # # import numpy as np
# # # import pandas as pd
# # # import matplotlib.pyplot as plt
# # # from matplotlib.lines import Line2D

# # # RESULTS = (
# # #     Path(__file__).resolve().parent
# # #     / "results"
# # #     / "results_structure_n6_low_targets"
# # # )

# # # baselines = [
# # #     ("Centralized", "centralized"),
# # #     ("Dangling", "dangling"),
# # #     ("Community", "community"),
# # #     ("Distributed", "distributed"),
# # # ]

# # # colors = {
# # #     "Base": "#666666",
# # #     "Link Farm": "#1f77b4",
# # #     "Link Exchange": "#ff7f0e",
# # #     "Spider Trap": "#2ca02c",
# # #     "Honeypot": "#d62728",
# # #     "Blog Link": "#9467bd",
# # #     "Expired Domain": "#8c564b",
# # # }

# # # markers = {
# # #     "Base": "x",
# # #     "Link Farm": "o",
# # #     "Link Exchange": "s",
# # #     "Spider Trap": "^",
# # #     "Honeypot": "D",
# # #     "Blog Link": "v",
# # #     "Expired Domain": "P",
# # # }

# # # fig, axes = plt.subplots(
# # #     1, 4,
# # #     figsize=(19, 4.8),
# # #     sharex=True,
# # #     sharey=True,
# # # )

# # # for index, (ax, (name, folder)) in enumerate(
# # #     zip(axes, baselines)
# # # ):
# # #     sweep = pd.read_csv(
# # #         RESULTS / folder / "alpha_sweep.csv"
# # #     )

# # #     # Read actual alpha=0.85 results, rather than approximating
# # #     # them using the nearest point in the alpha sweep.
# # #     snapshot = pd.read_csv(
# # #         RESULTS / folder / "convergence_summary_alpha085.csv"
# # #     ).set_index("graph")

# # #     ax.plot(
# # #     [0, 1], [0, 1],
# # #     color="black",
# # #     linestyle=(0, (5, 5)),
# # #     linewidth=1.1,
# # #     alpha=0.85,
# # #     zorder=4,
# # # )

# # #     ax.axvline(
# # #         0.85,
# # #         color="#777777",
# # #         linestyle=":",
# # #         linewidth=1.2,
# # #         zorder=1,
# # #     )

# # #     for j, (strategy, color) in enumerate(colors.items()):
# # #         subset = (
# # #             sweep.loc[sweep["strategy"] == strategy]
# # #             .sort_values("alpha")
# # #         )

# # #         if subset.empty:
# # #             raise ValueError(f"Missing {strategy} data for {name}")

# # #         ax.plot(
# # #             subset["alpha"],
# # #             subset["lambda2"],
# # #             color=color,
# # #             linewidth=1.8,
# # #             marker=markers[strategy],
# # #             markersize=4,
# # #             markerfacecolor="white",
# # #             markeredgewidth=1,
# # #             markevery=(j, 12),
# # #             zorder=3,
# # #         )

# # #     base_value = float(snapshot.loc["Base", "lambda_2"])
# # #     trap_value = float(snapshot.loc["Spider Trap", "lambda_2"])

# # #     ax.text(
# # #         0.05, 0.96,
# # #         (
# # #             r"At $\alpha=0.85$"
# # #             "\n"
# # #             f"Base: {base_value:.3f}"
# # #             "\n"
# # #             f"Spider Trap: {trap_value:.3f}"
# # #         ),
# # #         transform=ax.transAxes,
# # #         ha="left",
# # #         va="top",
# # #         fontsize=9,
# # #         linespacing=1.4,
# # #         bbox={
# # #             "boxstyle": "round,pad=0.4",
# # #             "facecolor": "#F7F7F7",
# # #             "edgecolor": "#DDDDDD",
# # #             "alpha": 0.95,
# # #         },
# # #         zorder=5,
# # #     )

# # #     # Highlight the two values discussed in the annotation.
# # #     ax.scatter(
# # #         [0.85, 0.85],
# # #         [base_value, trap_value],
# # #         c=[colors["Base"], colors["Spider Trap"]],
# # #         s=38,
# # #         edgecolors="white",
# # #         linewidths=0.8,
# # #         zorder=6,
# # #     )

# # #     ax.set_title(
# # #         f"({chr(97 + index)}) {name}",
# # #         fontsize=12,
# # #         pad=5,
# # #     )
# # #     ax.set_xlabel(r"Damping factor $\alpha$", fontsize=11)
# # #     ax.set_xlim(0, 1)
# # #     ax.set_ylim(0, 1.03)
# # #     ax.set_xticks(np.arange(0, 1.01, 0.2))
# # #     ax.set_yticks(np.arange(0, 1.01, 0.2))
# # #     ax.tick_params(labelsize=9)
# # #     ax.grid(alpha=0.18)
# # #     ax.set_axisbelow(True)

# # # axes[0].set_ylabel(
# # #     r"Second eigenvalue magnitude $|\lambda_2(G_\alpha)|$",
# # #     fontsize=11,
# # # )

# # # fig.suptitle(
# # #     "Effect of Link Spam on the Second Eigenvalue Across Four Graph Structures",
# # #     fontsize=16,
# # #     fontweight="bold",
# # #     y=0.98,
# # # )

# # # handles = [
# # #     Line2D(
# # #         [0], [0],
# # #         color=color,
# # #         marker=markers[strategy],
# # #         markerfacecolor="white",
# # #         linewidth=1.8,
# # #         markersize=5,
# # #         label=strategy,
# # #     )
# # #     for strategy, color in colors.items()
# # # ]

# # # handles.extend([
# # #     Line2D(
# # #         [0], [0],
# # #         color="black",
# # #         linestyle="--",
# # #         label=r"Upper bound: $y=\alpha$",
# # #     ),
# # #     Line2D(
# # #         [0], [0],
# # #         color="#777777",
# # #         linestyle=":",
# # #         label=r"Experimental setting: $\alpha=0.85$",
# # #     ),
# # # ])

# # # fig.legend(
# # #     handles=handles,
# # #     loc="upper center",
# # #     bbox_to_anchor=(0.5, 0.915),
# # #     ncol=5,
# # #     frameon=False,
# # #     fontsize=9,
# # #     columnspacing=1.5,
# # #     labelspacing=0.3,
# # #     borderaxespad=0,
# # # )

# # # fig.subplots_adjust(
# # #     left=0.045,
# # #     right=0.995,
# # #     bottom=0.13,
# # #     top=0.79,
# # #     wspace=0.05,
# # # )

# # # output = RESULTS / "n6_eigenvalue_vs_alpha_1x4.png"
# # # fig.savefig(output, dpi=300, bbox_inches="tight")
# # # plt.close(fig)

# # # print(f"Saved: {output}")

from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

RESULTS = (
    Path(__file__).resolve().parent
    / "results"
    / "results_structure_n6_low_targets"
)

baselines = [
    ("Centralized", "centralized"),
    ("Dangling", "dangling"),
    ("Community", "community"),
    ("Distributed", "distributed"),
]

# Same strategy colors as the random-graph and alpha-sweep figures.
colors = {
    "Base": "#666666",
    "Link Farm": "#1f77b4",
    "Link Exchange": "#ff7f0e",
    "Spider Trap": "#2ca02c",
    "Honeypot": "#d62728",
    "Blog Link": "#9467bd",
    "Expired Domain": "#8c564b",
}

TOL = 1e-10

fig, axes = plt.subplots(
    1, 4,
    figsize=(19, 4.8),
    sharex=True,
    sharey=True,
)

max_iteration = 0
max_difference = TOL

for index, (ax, (name, folder)) in enumerate(
    zip(axes, baselines)
):
    history = pd.read_csv(
        RESULTS / folder / "residuals_per_iteration_alpha085.csv"
    )
    summary = pd.read_csv(
        RESULTS / folder / "convergence_summary_alpha085.csv"
    ).set_index("graph")

    for strategy, color in colors.items():
        valid = history[strategy].notna()
        k = history.loc[valid, "iteration"].to_numpy()
        differences = history.loc[valid, strategy].to_numpy()

        if len(k) == 0:
            raise ValueError(f"Missing data: {name}, {strategy}")

        lambda2 = float(summary.loc[strategy, "lambda_2"])

        # Actual successive-iterate L1 differences.
        ax.semilogy(
            k,
            np.maximum(differences, 1e-18),
            color=color,
            linewidth=1.7,
            zorder=3,
        )

        # Spectral-rate reference: not a rigorous upper bound.
        reference = differences[0] * lambda2 ** (k - 1)

        ax.semilogy(
            k,
            np.maximum(reference, 1e-18),
            color=color,
            linestyle="--",
            linewidth=1.2,
            alpha=0.5,
            zorder=2,
        )

        # Mark the measured stopping point.
        ax.scatter(
            k[-1],
            differences[-1],
            color=color,
            s=15,
            edgecolors="white",
            linewidths=0.4,
            zorder=4,
        )

        max_iteration = max(max_iteration, int(k[-1]))
        max_difference = max(
            max_difference,
            float(differences.max()),
        )
        

        # Show the asymptotic convergence factor for each strategy.
    ax.text(
        0.97, 0.97,
        r"Asymptotic factor $|\lambda_2|$",
        transform=ax.transAxes,
        ha="right",
        va="top",
        fontsize=9,
        zorder=10,
    )

    for j, (strategy, color) in enumerate(colors.items()):
        value = abs(float(summary.loc[strategy, "lambda_2"]))

        ax.text(
            0.97, 0.89 - j * 0.058,
            f"{strategy}: {value:.3f}",
            transform=ax.transAxes,
            ha="right",
            va="top",
            fontsize=8.5,
            color=color,
            bbox=dict(
                facecolor="white",
                edgecolor="none",
                alpha=0.85,
                pad=1,
            ),
            zorder=10,
        )

    ax.axhline(
        TOL,
        color="black",
        linestyle=":",
        linewidth=1.1,
        zorder=1,
    )

    ax.set_title(
        f"({chr(97 + index)}) {name}",
        fontsize=12,
        pad=6,
    )
    ax.set_xlabel("Iteration k", fontsize=11)
    ax.grid(which="major", alpha=0.2)
    ax.set_axisbelow(True)
    ax.tick_params(labelsize=9)
    

# Identical scales across all four structures.
for ax in axes:
    ax.set_xlim(0, max_iteration + 5)
    ax.set_ylim(TOL / 10, max(1.0, max_difference * 1.2))
    ax.set_yticks([1, 1e-2, 1e-4, 1e-6, 1e-8, 1e-10])

axes[0].set_ylabel(
    r"$\|\pi^{(k)}"
    r"-\pi^{(k-1)}\|_1$",
    fontsize=12,
)

fig.suptitle(
    "Power-Iteration Convergence Across Four Graph Structures",
    fontsize=16,
    fontweight="bold",
    y=0.98,
)

strategy_handles = [
    Line2D(
        [0], [0],
        color=color,
        linewidth=2,
        label=strategy,
    )
    for strategy, color in colors.items()
]

fig.legend(
    handles=strategy_handles,
    loc="upper center",
    bbox_to_anchor=(0.5, 0.91),
    ncol=7,
    frameon=False,
    fontsize=10,
    borderaxespad=0,
)

style_handles = [
    Line2D(
        [0], [0],
        color="black",
        linewidth=1.7,
        label="Measured",
    ),
    Line2D(
        [0], [0],
        color="gray",
        linestyle="--",
        label=r"Spectral reference: $d_1|\lambda_2|^{k-1}$",
    ),
    Line2D(
        [0], [0],
        color="black",
        linestyle=":",
        label=r"Tolerance: $\tau=10^{-10}$",
    ),
]

fig.legend(
    handles=style_handles,
    loc="upper center",
    bbox_to_anchor=(0.5, 0.86),
    ncol=3,
    frameon=False,
    fontsize=9,
    borderaxespad=0,
)

fig.subplots_adjust(
    left=0.055,
    right=0.995,
    bottom=0.14,
    top=0.76,
    wspace=0.045,
)

output = RESULTS / "n6_convergence_four_structures_1x4.png"
fig.savefig(output, dpi=300, bbox_inches="tight")
plt.close(fig)

print(f"Saved: {output}")