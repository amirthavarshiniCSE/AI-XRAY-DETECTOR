"""Training curves, ROC curves and confusion matrices."""
import matplotlib

matplotlib.use("Agg")  # save to files; works in Colab, Jupyter and servers

import matplotlib.pyplot as plt  # noqa: E402
from sklearn.metrics import roc_curve  # noqa: E402


def plot_history(history: dict, path) -> None:
    names = [n for n in ("loss", "accuracy", "auc") if n in history]
    figure, axes = plt.subplots(1, len(names), figsize=(5 * len(names), 4))
    for axis, name in zip(axes, names):
        axis.plot(history[name], label="training")
        axis.plot(history[f"val_{name}"], label="validation")
        axis.set_title(name)
        axis.set_xlabel("epoch")
        axis.legend()
    figure.tight_layout()
    figure.savefig(path, dpi=120)
    plt.close(figure)


def plot_roc(targets, scores, labels, path) -> None:
    figure, axis = plt.subplots(figsize=(8, 7))
    for i, label in enumerate(labels):
        if 0 < targets[:, i].sum() < len(targets):
            false_positive, true_positive, _ = roc_curve(targets[:, i], scores[:, i])
            axis.plot(false_positive, true_positive, label=label)
    axis.plot([0, 1], [0, 1], "k--", linewidth=0.8)
    axis.set(xlabel="False positive rate", ylabel="True positive rate (sensitivity)", title="ROC curves (test set)")
    axis.legend(fontsize=7)
    figure.tight_layout()
    figure.savefig(path, dpi=120)
    plt.close(figure)


def plot_confusion_matrices(rows: list[dict], path) -> None:
    columns = 4
    figure, axes = plt.subplots((len(rows) + columns - 1) // columns, columns, figsize=(12, 12), squeeze=False)
    for axis in axes.flat:
        axis.axis("off")
    for axis, row in zip(axes.flat, rows):
        m = row["confusion_matrix"]
        matrix = [[m["tn"], m["fp"]], [m["fn"], m["tp"]]]
        axis.axis("on")
        axis.imshow(matrix, cmap="Blues")
        for y in range(2):
            for x in range(2):
                dark = matrix[y][x] > max(map(max, matrix)) / 2
                axis.text(x, y, matrix[y][x], ha="center", va="center", color="white" if dark else "black")
        axis.set_title(row["label"], fontsize=10)
        axis.set_xticks([0, 1], ["pred no", "pred yes"])
        axis.set_yticks([0, 1], ["no", "yes"])
    figure.tight_layout()
    figure.savefig(path, dpi=120)
    plt.close(figure)
