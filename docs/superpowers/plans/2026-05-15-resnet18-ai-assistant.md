# ResNet18 AI Assistant Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a本科难度可控的 ResNet18 胸部 X 光辅助识别系统，同时补齐答辩演示所需的工作台交互。

**Architecture:** Keep the existing FastAPI + Vue3 workflow stable. Add a configurable AI service layer so `/api/images/analyze` can use either the existing mock service or a real ResNet18 service without changing the frontend response shape. Add standalone model scripts under `model/` for training, prediction, and basic Grad-CAM output.

**Tech Stack:** FastAPI, Vue3, Element Plus, Pytest, Vitest, PyTorch, torchvision, Pillow, Matplotlib.

---

## File Structure

- Modify `frontend/src/App.vue`: add login state, patient edit dialog, clinical info field, report/save actions, clearer UI state.
- Modify `frontend/src/styles.css`: add login page and dialog-related layout styles, keep existing medical workstation style.
- Modify `frontend/src/api/imageAnalysis.test.js`: cover edited patient payload and asset URL behavior.
- Modify `backend/app/core/config.py`: add `ai_mode` and `model_weights_path` settings.
- Modify `backend/app/api/images.py`: choose mock or real AI service based on config.
- Create `backend/app/services/real_ai_service.py`: load ResNet18 predictor and produce compatible analysis result.
- Create `backend/tests/test_ai_mode.py`: verify real mode returns a clear error when weights are missing.
- Create `model/requirements.txt`: add model runtime dependencies without slowing the default mock-mode backend startup.
- Create `model/train.py`: train ResNet18 on an ImageFolder-style dataset and save weights.
- Create `model/prepare_dataset.py`: split raw `normal` and `pneumonia` folders into train and validation folders.
- Create `model/predict.py`: load saved weights and classify one image.
- Create `model/gradcam.py`: generate a basic Grad-CAM heatmap image.
- Create `model/README.md`: document expected dataset layout and commands.
- Create `deploy/start_backend_real.ps1`: start backend in ResNet18 real-model mode.

## Task 1: Frontend Demo Workflow

**Files:**
- Modify: `frontend/src/App.vue`
- Modify: `frontend/src/styles.css`
- Modify: `frontend/src/api/imageAnalysis.test.js`

- [ ] Add a simple login screen before the workstation. Use local state only: default account `doctor`, password `123456`. On success, show the workstation and doctor name.
- [ ] Add patient edit dialog state in `App.vue`: `patientDialogVisible`, `patientDraft`, `openPatientDialog()`, `savePatientDialog()`.
- [ ] Extend `patientForm` with `clinicalInfo`.
- [ ] Update the patient card edit button to open the dialog.
- [ ] Add report action handlers: `generateReport()` and `saveCurrentRecord()`. If no analysis result exists, show a Chinese warning.
- [ ] Update frontend tests so `analyzeImage` submits `clinicalInfo` only if available.
- [ ] Run `npm test` in `frontend`; expected result: all tests pass.

## Task 2: Backend AI Mode Switch

**Files:**
- Modify: `backend/app/core/config.py`
- Modify: `backend/app/api/images.py`
- Create: `backend/app/services/real_ai_service.py`
- Create: `backend/tests/test_ai_mode.py`

- [ ] Add settings: `ai_mode: str = "mock"` and `model_weights_path: Path = base_dir.parent / "model" / "weights" / "resnet18_chest_xray.pth"`.
- [ ] Create `RealAIService` with an `analyze(file, patient_id)` method that saves the uploaded image and raises `RuntimeError("真实模型权重文件不存在，请先训练 ResNet18 模型")` if weights are missing.
- [ ] Update `/api/images/analyze` to call mock service when `settings.ai_mode == "mock"` and real service when `settings.ai_mode == "real"`.
- [ ] Convert real service runtime errors into HTTP 503 responses with Chinese detail text.
- [ ] Add a backend test that monkeypatches `settings.ai_mode = "real"` and a missing weights path, then verifies status 503 and the Chinese error message.
- [ ] Run `python -m pytest` in `backend`; expected result: all tests pass.

## Task 3: ResNet18 Model Scripts

**Files:**
- Create: `model/train.py`
- Create: `model/predict.py`
- Create: `model/gradcam.py`
- Create: `model/README.md`
- Create: `model/requirements.txt`

- [ ] Add PyTorch-related dependencies to `model/requirements.txt`: `torch`, `torchvision`, `Pillow`, `matplotlib`, `numpy`.
- [ ] Add `model/prepare_dataset.py` so raw `normal` and `pneumonia` folders can be split into `train` and `val`.
- [ ] Implement `model/train.py` with ImageFolder dataset layout: `train/normal`, `train/pneumonia`, `val/normal`, `val/pneumonia`.
- [ ] Train ResNet18 by replacing `model.fc` with a 2-class linear layer.
- [ ] Print per-epoch train loss and validation accuracy.
- [ ] Save weights to `model/weights/resnet18_chest_xray.pth`.
- [ ] Implement `model/predict.py` to print JSON containing `label` and `confidence`.
- [ ] Implement `model/gradcam.py` to save a heatmap image for one input image.
- [ ] Document dataset layout and example commands in `model/README.md`.
- [ ] Add a real-model backend startup script and document `MEDICAL_AI_AI_MODE=real`.

## Task 4: Verification

**Files:**
- No new files unless fixes are needed.

- [ ] Run backend tests: `python -m pytest` from `backend`.
- [ ] Run frontend tests: `npm test` from `frontend`.
- [ ] Run frontend build: `npm run build` from `frontend`.
- [ ] Start the app with `deploy/start_all.ps1` if quick manual verification is needed.
- [ ] Confirm mock mode still works without trained weights.

## Self-Review Notes

- Spec coverage: frontend demo workflow, ResNet18 model scripts, backend mode switch, tests, and docs are covered.
- Scope control: no MySQL activation, no model comparison, no confusion matrix.
- Type consistency: existing frontend fields `patientId`, `patientNo`, `name`, `gender`, and `age` remain unchanged; `clinicalInfo` is additive.
