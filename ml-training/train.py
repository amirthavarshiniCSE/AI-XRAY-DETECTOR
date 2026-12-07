"""Trains one architecture and saves everything needed to use it later.

    python train.py --data-dir /content/nih --output-dir /content/outputs --arch densenet121
    python train.py --data-dir /content/nih --output-dir /content/outputs --arch cnn
"""
import argparse
import json
from pathlib import Path

import keras
import numpy as np

import config
from dataset_loader import describe, load_metadata, patient_split
from losses import build_loss
from model import build_model, unfreeze_densenet
from plots import plot_history
from preprocessing import make_dataset


def save_json(path: Path, content) -> None:
    path.write_text(json.dumps(content, indent=2))


def compile_model(model, loss, learning_rate: float) -> None:
    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate),
        loss=loss,
        metrics=[keras.metrics.BinaryAccuracy(name="accuracy"),
                 keras.metrics.AUC(multi_label=True, num_labels=len(config.LABELS), name="auc"),
                 keras.metrics.Recall(name="recall")],
    )


def callbacks(out: Path, patience: int, best: float | None) -> list:
    return [
        keras.callbacks.ModelCheckpoint(str(out / "model.keras"), monitor="val_auc", mode="max",
                                        save_best_only=True, initial_value_threshold=best, verbose=1),
        keras.callbacks.EarlyStopping(monitor="val_auc", mode="max", patience=patience,
                                      restore_best_weights=True),
        keras.callbacks.ReduceLROnPlateau(monitor="val_loss", factor=0.3, patience=2, min_lr=1e-7, verbose=1),
    ]


def fit(model, data, out, epochs, patience, history, best=None) -> None:
    train_data, val_data = data
    result = model.fit(train_data, validation_data=val_data, epochs=epochs,
                       callbacks=callbacks(out, patience, best))
    for key, values in result.history.items():
        history.setdefault(key, []).extend(float(v) for v in values)


def train(args) -> Path:
    keras.utils.set_random_seed(config.SEED)
    out = config.run_dir(args.output_dir, args.arch)
    out.mkdir(parents=True, exist_ok=True)

    frame = load_metadata(args.data_dir)
    train_set, val_set, test_set = patient_split(frame, test_list=args.test_list)
    print(describe({"train": train_set, "validation": val_set, "test": test_set}).to_string())
    # Save the exact split so evaluation uses images the model has never seen.
    for name, part in (("train", train_set), ("validation", val_set), ("test", test_set)):
        part[["image", "patient_id", *config.LABELS]].to_csv(out / f"split_{name}.csv", index=False)

    data = (make_dataset(train_set, args.arch, args.batch_size, training=True),
            make_dataset(val_set, args.arch, args.batch_size))
    loss = build_loss(args.loss, train_set[config.LABELS].to_numpy())
    model = build_model(args.arch, weights=None if args.weights == "none" else args.weights)

    history: dict = {}
    if args.arch == "densenet121":
        print("Stage 1: training the new head with DenseNet frozen")
        compile_model(model, loss, args.learning_rate)
        fit(model, data, out, args.head_epochs, args.patience, history)
        print("Stage 2: fine-tuning the last DenseNet layers")
        unfreeze_densenet(model)
        compile_model(model, loss, args.learning_rate / 10)
        fit(model, data, out, args.epochs, args.patience, history, best=max(history["val_auc"]))
    else:
        compile_model(model, loss, args.learning_rate)
        fit(model, data, out, args.epochs, args.patience, history)

    if not (out / "model.keras").is_file():
        raise RuntimeError("No checkpoint was saved: validation AUC never became a number.")

    save_json(out / "history.json", history)
    plot_history(history, out / "training_curves.png")
    save_json(out / "class_labels.json", config.LABELS)
    save_json(out / "preprocessing_config.json", config.preprocessing_config(args.arch))
    save_json(out / "training_summary.json", {
        "architecture": args.arch, "loss": args.loss, "epochs_run": len(history["loss"]),
        "best_val_auc": float(np.max(history["val_auc"])), "train_images": len(train_set),
        "seed": config.SEED, "data_dir_name": Path(args.data_dir).name,
    })
    print(f"Saved to {out}. Next: python evaluate.py --arch {args.arch}")
    return out


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Train a chest X-ray model.")
    parser.add_argument("--data-dir", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--arch", choices=config.ARCHITECTURES, default="densenet121")
    parser.add_argument("--test-list", help="NIH test_list.txt (recommended)")
    parser.add_argument("--epochs", type=int, default=20)
    parser.add_argument("--head-epochs", type=int, default=3, help="DenseNet stage 1")
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--learning-rate", type=float, default=1e-3)
    parser.add_argument("--patience", type=int, default=5)
    parser.add_argument("--loss", choices=("weighted_bce", "focal", "bce"), default="weighted_bce")
    parser.add_argument("--weights", choices=("imagenet", "none"), default="imagenet")
    return parser.parse_args(argv)


if __name__ == "__main__":
    train(parse_args())
