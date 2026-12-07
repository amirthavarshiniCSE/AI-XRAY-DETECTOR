# Chest X-ray model training

> **Experimental decision support only.** Outputs are *potential findings* that need radiologist review. This is not a diagnostic system.

No trained model or results are included. All numbers come from running these scripts on real data yourself.

## 1. The dataset: NIH ChestX-ray14

112,120 frontal X-rays from 30,805 patients. Labels were extracted automatically from radiology reports, so **some are wrong**.

| Label | Meaning |
|---|---|
| Atelectasis | Part of a lung is collapsed or under-inflated |
| Cardiomegaly | Heart shadow looks enlarged |
| Effusion | Fluid around the lung |
| Infiltration | Vague area of increased density |
| Mass | Larger focal opacity (about 3 cm or more) |
| Nodule | Small rounded opacity (under about 3 cm) |
| Pneumonia | Appearance compatible with lung infection |
| Pneumothorax | Air around the lung |
| Consolidation | Air spaces filled with fluid or other material |
| Edema | Fluid within the lungs |
| Emphysema | Over-inflation from damaged air sacs |
| Fibrosis | Scarring of lung tissue |
| Pleural_Thickening | Thickened lung lining |
| Hernia | Abdominal contents above the diaphragm |
| No Finding | None of the above was extracted. Not proof of a healthy chest |

The model has **14 sigmoid outputs**. "No Finding" is not a 15th output; it means all 14 targets are 0.

### Download

From Kaggle (needs a free account and an API token, `kaggle.json`):

| Version | Command | Use it for |
|---|---|---|
| Sample (5,606 images, a few GB) | `kaggle datasets download -d nih-chest-xrays/sample -p nih --unzip` | Checking the code runs. Too small for rare findings |
| Full (about 45 GB) | `kaggle datasets download -d nih-chest-xrays/data -p nih --unzip` | The real model |

Official source: https://nihcc.app.box.com/v/ChestXray-NIHCC

### Folder layout

Subfolder names do not matter; the loader searches the whole data folder.

```
nih/
├── Data_Entry_2017.csv        (sample version: sample_labels.csv)
├── test_list.txt              (official test images, full version)
├── images_001/images/*.png
├── ...
└── images_012/images/*.png
```

## 2. Install

In Colab or Jupyter:

```
!pip install -r requirements.txt
```

Or open [train_in_colab.ipynb](train_in_colab.ipynb), which runs every step. A GPU is needed in practice; full-dataset training takes many hours and can exceed a free Colab session.

## 3. Run

```
python dataset_loader.py --data-dir nih --test-list nih/test_list.txt
python train.py    --data-dir nih --output-dir outputs --arch cnn         --test-list nih/test_list.txt
python train.py    --data-dir nih --output-dir outputs --arch densenet121 --test-list nih/test_list.txt
python evaluate.py --data-dir nih --output-dir outputs --arch cnn
python evaluate.py --data-dir nih --output-dir outputs --arch densenet121
python predict.py  --model-dir outputs/densenet121 --image some_xray.png
python export_for_app.py --model-dir outputs/densenet121
```

Then copy the four files from `model_export/` into `../backend/ml/model_files/` and restart the web app.

## 4. How it works, in plain words

**Splitting by patient.** One person often has several X-rays. All of them go into the same split, otherwise the model recognises the person and the test score looks better than it is.

**Preprocessing.** Each image is read as 3 channels, resized to 224×224 and normalised: 0–1 for the CNN, ImageNet statistics for DenseNet121.

**Augmentation (training only).** Small rotations, shifts, zoom, brightness and contrast. No left-right flip, because the heart sits on one side.

**Class imbalance.** `--loss weighted_bce` (default) makes a missed positive cost more for rare findings, with the weight capped at 20. `focal` and `bce` are alternatives.

**The two models.** The CNN is five blocks of convolution → batch normalisation → ReLU → max pooling, then dropout and dense layers. DenseNet121 starts from ImageNet weights: first only the new output layer is trained, then the last layers are fine-tuned.

**Training.** Adam optimiser. The best model by validation AUC is saved; training stops early when it stops improving; the learning rate drops when validation loss plateaus. Curves are saved to `training_curves.png`.

**Thresholds.** For each finding, the threshold is set on the *validation* set to catch 80% of positives (`--target-sensitivity`). Raising it misses fewer cases and gives more false alarms.

## 5. Reading the evaluation

| Metric | Question it answers |
|---|---|
| Recall (sensitivity) | Of the real cases, how many were caught? Watch this: a miss matters most |
| Specificity | Of the cases without it, how many were correctly left alone? |
| Precision | Of the flags raised, how many were right? |
| F1 | Balance of precision and recall |
| ROC-AUC | How well scores rank positives above negatives (0.5 is guessing) |
| Confusion matrix | Counts of true/false positives and negatives, per finding |
| Label accuracy | Share of all yes/no answers that are right. **Misleading**: compare with the "always negative" baseline printed beside it |
| Exact-match accuracy | Share of images with all 14 answers right |

Files written to `outputs/<arch>/`: `model.keras`, `class_labels.json`, `preprocessing_config.json`, `model_metadata.json`, `evaluation_results.json`, `per_class_metrics.csv`, `calibration.json`, `roc_curves.png`, `confusion_matrices.png`, `training_curves.png`, `history.json`, and the three split lists.

## 6. Probability is not confidence

`model_probability` is a raw score, inflated by the weighted loss. `validation_calibrated_probability` is corrected to match frequencies in the NIH validation data (omitted when a finding has too few examples). **Neither is clinically calibrated.** A different hospital, scanner or population needs its own validation.

## 7. Files

| File | Purpose |
|---|---|
| `config.py` | Labels, image size, normalisation per model |
| `dataset_loader.py` | Read labels, find images, split by patient |
| `preprocessing.py` | Load, resize, normalise, augment, build data pipelines |
| `model.py` | CNN and DenseNet121 |
| `losses.py` | Class-imbalance losses |
| `train.py` | Training with checkpoints and early stopping |
| `metrics.py`, `calibration.py`, `plots.py` | Evaluation helpers |
| `evaluate.py` | Test-set report |
| `gradcam.py`, `hooks.py` | Heatmaps |
| `predict.py` | Single-image prediction |
| `export_for_app.py` | Package a model for the web app |
| `tests/` | Pipeline tests on a tiny synthetic dataset |

## 8. Limitations

- **Label noise** from automatic text extraction, especially for overlapping terms (Infiltration, Consolidation, Pneumonia).
- **Bias:** one US research hospital. Performance can differ by age, sex, ethnicity, scanner and projection (PA vs AP).
- **Shortcuts:** models can learn text markers, tubes or portable-X-ray appearance instead of disease. For example, treated pneumothorax with a chest drain.
- **Resolution:** 224×224 can erase small nodules.
- **Grad-CAM** shows what moved the score, not where disease is. A plausible heatmap does not prove a correct prediction.
- **No clinical validation.** Use in patient care needs prospective study and regulatory approval.
- Training cannot resume mid-run. In Colab, write `--output-dir` to Google Drive so a saved checkpoint survives disconnects.
