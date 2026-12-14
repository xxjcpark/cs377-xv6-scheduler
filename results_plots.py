import pandas as pd
import matplotlib.pyplot as plt

SCHED = ["FIFO", "SJF", "ROUND"]
COLORS = {"FIFO": "tab:green", "SJF": "tab:blue", "ROUND": "tab:orange"}
FIELDS = ["wait_time", "run_time", "turnaround", "response", "slowdown"]

def load_results():
    results = pd.read_csv("sched-results.csv")
    results["slowdown"] = results["turnaround"] / results["run_time"]
    results["work_ticks"] = results["work"] * 5
    return results

def make_summary(results):
    trial_avgs = results.groupby(["workload", "sched", "trial"])[FIELDS].mean()
    return trial_avgs.groupby(["workload", "sched"]).agg(["mean", "std"])

def bar_chart(ax, groups, means, errs=None):
    width = 0.8 / 3
    for i, sched in enumerate(SCHED):
        x = [g + (i - 1) * width for g in range(len(groups))]
        yerr = None
        if errs:
            yerr = errs[sched]
        bars = ax.bar(x, means[sched], width, yerr=yerr,
                      capsize=3, color=COLORS[sched], label=sched)
        ax.bar_label(bars, fmt="%.0f", fontsize=10, fontweight="bold",
                     label_type="center", color="white")
    ax.margins(y=0.15)
    ax.set_xticks(range(len(groups)), groups)
    ax.set_ylabel("ticks")
    ax.legend()

def save_fig(fig, name):
    fig.savefig(name, dpi=200, bbox_inches="tight")
    plt.close(fig)

def plot_wait_turnaround(summary):
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    for ax, wname in zip(axes, ["batch", "stream"]):
        means = {}
        errs = {}
        for sched in SCHED:
            row = summary.loc[(wname, sched)]
            means[sched] = [row[("wait_time", "mean")], row[("turnaround", "mean")]]
            errs[sched] = [row[("wait_time", "std")], row[("turnaround", "std")]]
        bar_chart(ax, ["wait", "turnaround"], means, errs)
        ax.set_title(f"{wname.capitalize()} workload")
    fig.suptitle("Average Wait and Turnaround Time (mean ± std over 20 trials)")
    save_fig(fig, "fig_avg_wait_turnaround.png")

def plot_wait_vs_length(results):
    batch = results[results["workload"] == "batch"]
    fig, ax = plt.subplots()
    for sched in SCHED:
        sched_rows = batch[batch["sched"] == sched]
        wait = sched_rows.groupby("work_ticks")["wait_time"].mean()
        ax.plot(wait.index, wait.values, marker="o", color=COLORS[sched], label=sched)
    ax.set_xlabel("job length (ticks)")
    ax.set_ylabel("wait time (ticks)")
    ax.set_title("Batch Workload: Wait Time vs. Job Length")
    ax.legend()
    save_fig(fig, "fig_wait_vs_length.png")

def plot_response(summary):
    WORKLOADS = ["batch", "stream"]
    means = {}
    errs = {}
    for sched in SCHED:
        means[sched] = []
        errs[sched] = []
        for wname in WORKLOADS:
            means[sched].append(summary.loc[(wname, sched), ("response", "mean")])
            errs[sched].append(summary.loc[(wname, sched), ("response", "std")])
    fig, ax = plt.subplots()
    bar_chart(ax, WORKLOADS, means, errs)
    ax.set_title("Average Response Time (mean ± std over 20 trials)")
    save_fig(fig, "fig_response.png")

def plot_long_job(results):
    long_job = results[(results["workload"] == "stream") & (results["job_id"] == 1)]
    means = {}
    for sched in SCHED:
        job = long_job[long_job["sched"] == sched]
        means[sched] = [job["wait_time"].mean(), job["turnaround"].mean(),
                        job["response"].mean()]
    fig, ax = plt.subplots()
    bar_chart(ax, ["wait", "turnaround", "response"], means)
    ax.set_title("Stream Workload: Long Job (50 ticks)")
    save_fig(fig, "fig_stream_long_job.png")

results = load_results()
summary = make_summary(results)
print(summary.round(1))
summary.round(1).to_csv("summary_table.csv")

plot_wait_turnaround(summary)
plot_wait_vs_length(results)
plot_response(summary)
plot_long_job(results)
