# ChestVision AI

Chest X-ray screening web app: React + FastAPI + MongoDB + TensorFlow/Keras, with Grad-CAM and PDF reports.

> Results are AI-generated screening predictions, **not diagnoses**. This is not a certified medical device.

**No model is included.** The app runs without one, but analysis returns "model not installed" until you add yours.

| Folder | Contents |
|---|---|
| [ml-training/](ml-training/README.md) | Dataset preparation, training, evaluation, export |
| `backend/` | FastAPI API and inference |
| `frontend/` | React web app |

Features: accounts, patient records and search, X-ray analysis, Grad-CAM for any category, clinician review, PDF reports, history, scan comparison, analytics, activity log, data deletion.

**With Docker** (instead of section 2): copy `.env.docker.example` to `.env`, set `JWT_SECRET`, run `docker compose up --build`, open http://localhost:8080.

## 1. Requirements

Python 3.11, Node.js 20.19+ or 22.12+, MongoDB 6+.

## 2. Run it (Windows PowerShell)

Open three terminals in the project folder.

### Terminal 1: MongoDB

If your MongoDB Windows service runs, skip this. Otherwise start it by hand (adjust `8.3` to your version):

```powershell
New-Item -ItemType Directory -Force "$HOME\cxr-mongo-data"
```

```powershell
& "C:\Program Files\MongoDB\Server\8.3\bin\mongod.exe" --dbpath "$HOME\cxr-mongo-data" --bind_ip 127.0.0.1
```

### Terminal 2: backend

```powershell
cd backend
```

```powershell
python -m venv .venv
```

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
```

```powershell
Copy-Item .env.example .env
```

Generate a secret and paste it into `.env` after `JWT_SECRET=`:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:create_app --factory --port 8000 --no-access-log
```

Wait for `Application startup complete` (loading a model takes a while). API docs: http://localhost:8000/docs
`--no-access-log` matters: default access logs would record patient IDs found in URLs.

### Terminal 3: frontend

```powershell
cd frontend
```

```powershell
npm install
```

```powershell
Copy-Item .env.example .env
```

```powershell
npm run dev
```

Open http://localhost:5173.

## 3. Add your trained model

1. Train with [ml-training/](ml-training/README.md) and run `export_for_app.py`. It writes matching settings automatically.
2. Unzip `model_export.zip` into `backend/ml/model_files/` and restart the backend.
3. For a model trained elsewhere, use `backend/ml/colab/export_model.py` and **edit every value** to match. The app cannot detect a wrong normalisation; it just gives wrong probabilities.
4. Check parity: run one image here and in Colab and compare the probabilities (from `backend/`):

```powershell
.\.venv\Scripts\python.exe -m ml.verify_model C:\path\to\xray.png
```

If the model fails to load, install the TensorFlow and Keras versions Colab printed. The server log gives the reason.

### JSON formats

| Field | File | Values |
|---|---|---|
| (list of names, in output order) | `class_labels.json` | `["Atelectasis", ...]` |
| `image_size` | preprocessing | `[height, width]` |
| `color_mode` | preprocessing | `rgb`, `grayscale` |
| `resize_backend` | preprocessing | `tensorflow`, `pillow`, `opencv` |
| `resize_mode` | preprocessing | `stretch`, `pad`, `center_crop` |
| `interpolation` | preprocessing | `bilinear`, `bicubic`, `nearest`, `area`, `lanczos` |
| `normalization.type` | preprocessing | `none`, `rescale`, `imagenet`, `standardize`, `per_image` |
| `model_name`, `model_version` | metadata | text |
| `task_type` | metadata | `multilabel`, `multiclass`, `binary` (labels `[negative, positive]`) |
| `outputs_are_logits` | metadata | `true`, `false` |
| `thresholds` | metadata | number or per-label object (not needed for multiclass) |
| `normal_label` | metadata | optional, e.g. `"No Finding"` |
| `gradcam_layer` | metadata | optional; auto-detected |

Not supported without code changes: models with several outputs or inputs, `Lambda`/custom layers, and extra preprocessing such as CLAHE or lung cropping (add it in `ml/preprocessing/`).

## 4. API

Success: `{"success": true, "data": ...}`. Failure: `{"success": false, "error": {"code", "message", "details"}}`.
All routes except register, login and health need `Authorization: Bearer <token>`.

| Method and path | Purpose |
|---|---|
| `POST /api/auth/register`, `POST /api/auth/login` | Create account / sign in |
| `GET /api/auth/me`, `POST /api/auth/logout` | Current user / revoke all tokens |
| `DELETE /api/auth/me` | Delete account and all data (body: `password`) |
| `POST /api/patients` | Create |
| `GET /api/patients?search=&page=&page_size=` | Search and list |
| `GET, PUT, DELETE /api/patients/{patient_id}` | Read / update / delete with files |
| `GET /api/model/status` | Whether a model is loaded |
| `POST /api/predict` | Multipart: `patient_id`, `file` |
| `GET, DELETE /api/reports/{report_id}` | Stored result / delete |
| `GET /api/reports/{report_id}/images/{original\|heatmap\|overlay}` | Private images |
| `GET /api/reports/{report_id}/download` | PDF |
| `GET /api/history?patient_id=&review_status=&page=&page_size=` | Past analyses |
| `PUT /api/reports/{report_id}/review` | Clinician assessment, verdicts and notes |
| `POST /api/reports/{report_id}/heatmaps` | Grad-CAM for one category |
| `GET /api/reports/{report_id}/heatmaps/{index}/{heatmap\|overlay}` | That heatmap |
| `GET /api/analytics/summary` | Your usage counts |
| `PUT /api/account/profile`, `PUT /api/account/password` | Account settings |
| `GET /api/account/activity` | Activity log |

Status codes: 401 not signed in, 403 wrong password on deletion, 404 missing or not yours, 409 duplicate or model changed, 411/413 upload length, 415 file type, 422 invalid input, 429 too many logins, 503 no model.

## 5. Files

### Backend (`backend/app/`)

| Folder | Purpose |
|---|---|
| `main.py` | App factory and one-time model load |
| `core/` | Settings, passwords and tokens, response format, error handlers, login throttle, private file storage |
| `db/` | MongoDB connection and indexes |
| `repositories/` | The only code that queries collections; always scoped by owner |
| `schemas/` | Request validation |
| `services/` | Business logic: auth, account, patients, analysis, reports, review, heatmaps, history, analytics, audit |
| `services/clinical/` | Finding explanations, follow-up and disclaimer |
| `services/report/` | PDF theme, elements, sections and builder |
| `api/` | Dependencies and one route file per feature |
| `middleware/` | Upload limit, safe request log, security headers |

### Inference (`backend/ml/`)

| Folder | Purpose |
|---|---|
| `config/` | Validates the exported JSON files |
| `preprocessing/` | Image checks, decoding, resizing, normalisation |
| `explain/` | Grad-CAM, rendering, region wording |
| `inference/` | Model loading, prediction, thresholds |
| `verify_model.py`, `colab/` | Command-line check and manual export |

### Frontend (`frontend/src/`)

| Folder | Purpose |
|---|---|
| `main.jsx` | Routes |
| `api/` | Backend calls, one file per area |
| `context/`, `hooks/`, `utils/` | Session, messages, data loading, formatting |
| `components/ui/`, `layout/` | Shared controls and page frame |
| `components/patients/`, `reports/`, `account/`, `charts/` | Feature components |
| `pages/` | One file per screen |
| `styles/` | Theme split by concern |

### Data model

`users`, `patients` (unique per `user_id` + `patient_id`), `predictions` (including an optional `review`) and `audit_log` (identifiers only). `predictions.patient_id` is the Patient ID, always queried with `user_id`. Each prediction keeps a `patient_snapshot` read from the database at analysis time, so later edits do not rewrite old reports. For a new visit, update the patient's examination date before uploading.

## 6. Testing

Automated tests need MongoDB running (from `backend/`):

```powershell
.\.venv\Scripts\python.exe -m pytest -W ignore
```

By phase:

| Phase | Automated | Manual check |
|---|---|---|
| 1 Setup | build succeeds | http://localhost:8000/api/health returns `ok` |
| 2 Authentication | `test_auth.py`, `test_account.py` | Register, log out, log in; `/history` redirects when signed out |
| 3 Patients | `test_flow.py` | Add, edit, delete a patient |
| 4 Frontend | `npm run build` | Narrow the window; menus and tables stay usable |
| 5 Upload | `test_upload.py` | Try a GIF or a large file; replace the preview |
| 6 Model | `tests/test_ml.py` | `ml.verify_model` against Colab |
| 7 Grad-CAM | `test_gradcam_matches_independent_computation` | Review heatmaps with your trained model |
| 8–10 Results, PDF, history | `test_flow.py`, `test_review.py`, `test_heatmaps.py` | Open and download a past report |
| 11 Integration | all tests | Register through PDF download with your model |

## 7. Before any real patient use

This is a development build. You would still need:

- HTTPS, MongoDB authentication, and encryption at rest for the database and `backend/storage/`.
- Backups, a tamper-proof audit trail (the activity log here is deleted with the account), and compliance review for the rules that apply to you (e.g. HIPAA, GDPR, India's DPDP Act).
- Clinical validation of your model, and regulatory approval if used for patient care.

Known limits:

- The token is kept in `sessionStorage` (cleared when the tab closes). Logging out signs out all devices.
- There are no separate roles: whoever owns the account records the review.
- A category heatmap made later is computed from the stored copy of the image.
- Login throttling is in memory, so it applies per server process. Analyses run one at a time.
- The upload check rejects colour photos and blank images, but cannot prove a grayscale image is a chest X-ray.
- DICOM is not supported. EXIF rotation in phone photos is not applied to the model input.
- The PDF font covers Latin characters only; names in other scripts need a Unicode font in `report_pdf.py`.
