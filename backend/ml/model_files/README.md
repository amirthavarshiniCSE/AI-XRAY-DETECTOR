# Put your exported model here

| File | Contents |
|---|---|
| `chest_xray_model.keras` | Trained Keras model (`model.save(...)`) |
| `class_labels.json` | Label names in the model's output order |
| `preprocessing_config.json` | Image size, colour mode, resize and normalisation used in training |
| `model_metadata.json` | Name, version, task type, thresholds |

`../colab/export_model.py` writes all four. Restart the backend after copying them.
Until then the app runs, but analysis returns "model not installed" instead of a result.

To swap models later, replace the four files and restart. Avoid `Lambda` layers in the
model: Keras refuses to load them in safe mode. Express normalisation in the JSON instead.
