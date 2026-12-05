# Turkish Customer Review Classification Service

## Project Description

E-commerce platforms receive thousands of customer reviews, making it difficult to manually read, analyze, and categorize all feedback efficiently. Customer reviews contain valuable information about customer satisfaction, product quality, and potential problems. However, analyzing large volumes of unstructured text manually is time-consuming, inconsistent, and difficult to scale. This project develops an automated Natural Language Processing (NLP) system to analyze Turkish customer reviews and identify their sentiment.

## Objective

The objective of this project is to develop a functional and reproducible NLP service that classifies Turkish e-commerce customer reviews by sentiment. The system compares a baseline machine learning model (TF-IDF with Logistic Regression) against a fine-tuned Turkish language encoder, BERTurk, evaluating both on the same held-out test set, and exposes the selected model through a tested REST API with a simple web interface. Reproducibility is addressed through pinned dependencies and an installation procedure verified from a clean clone. The Week 1 plan proposed Docker containerization; it was not used, and Section 13 of the report records why.

## Why Is This Problem Important?

Customer reviews influence purchasing decisions and provide businesses with direct feedback about their products and services. When companies cannot analyze this feedback efficiently, important complaints and recurring problems may go unnoticed. This can delay improvements, reduce customer satisfaction, and lead to business decisions based on incomplete information. An automated sentiment analysis system can help businesses process customer feedback more efficiently and identify general patterns in customer opinions.

## Target Users

The target users are e-commerce businesses, online retailers, customer experience teams, and product managers who need to analyze customer feedback efficiently. The service can help them identify positive and negative customer experiences, monitor customer satisfaction, and extract useful insights from large volumes of Turkish customer reviews. Developers may also use the API to integrate sentiment analysis capabilities into existing e-commerce applications.

## Technologies

| Technology                | Status  | Role                                                  |
| ------------------------- | ------- | ----------------------------------------------------- |
| Python 3.11               | In use  | Main development language                             |
| scikit-learn              | In use  | TF-IDF + Logistic Regression baseline                 |
| Hugging Face Transformers | In use  | BERTurk tokenizer and fine-tuned classification model |
| PyTorch                   | In use  | Fine-tuning and inference for the transformer model   |
| FastAPI + uvicorn         | In use  | REST API and interactive documentation                |
| SQLite                    | In use  | Local storage of analysis results                     |
| pytest                    | In use  | Automated test suite (22 tests)                       |

## Scope Limitations

This version does not include user authentication or account management, multilingual support (only Turkish reviews are analyzed), or cloud deployment. These are planned as future work.

## Dataset

The project uses the MüşteriYorumları dataset (103K Turkish e-commerce
customer reviews from Hepsiburada and Trendyol, labeled 1-5 stars).
Star ratings are mapped to three sentiment classes: 1-2 as Negative,
3 as Neutral, and 4-5 as Positive.

## Features

Implemented:

- Sentiment classification of Turkish customer reviews into Positive, Neutral, and Negative
- REST API for submitting reviews and receiving predictions
- Input validation for empty, whitespace-only, and over-length reviews
- Storage of analysis results in SQLite, with a `/history` endpoint for retrieval
- Two interchangeable models behind a common `predict(text)` interface, selected through configuration
- Automated test suite: 22 pytest tests covering the endpoints, validation, boundary values and storage
- Verified installation from a clean clone on a second machine environment
- Web interface served at the service root: submit a review, read the result, browse recent analyses

## Model Performance

Both models were evaluated on the same held-out test set (15,000 reviews), which was not used during training or model selection.

| Model                           | Accuracy | Negative F1 | Neutral F1 | Positive F1 | Macro-F1  |
| ------------------------------- | -------- | ----------- | ---------- | ----------- | --------- |
| TF-IDF + Logistic Regression    | 0.782    | 0.766       | 0.559      | 0.867       | 0.731     |
| Fine-tuned BERTurk (**active**) | 0.823    | 0.820       | 0.615      | 0.898       | **0.778** |

Macro-F1 is used as the metric of record because the dataset is imbalanced: a plain accuracy score would be dominated by the majority Positive class. The fine-tuned model meets the project target of 0.75 macro-F1; the baseline does not.

Neutral remains the weakest class for both models. Its precision is 0.529 for the fine-tuned model, so about half of the reviews predicted as Neutral belong to another class. The confusion matrix shows why: 1147 reviews that are actually Positive are predicted as Neutral, against only 414 in the opposite direction. Borderline Positive reviews are absorbed into the Neutral class rather than Neutral reviews being missed.

## Architecture

![System architecture](docs/design/architecture-final.png)

A review submitted to `POST /predict` is validated by the API layer, which rejects empty, whitespace-only or over-length text with HTTP 422 before any model is called. Valid text is passed to the model layer through a common `predict(text)` interface that both the baseline and the fine-tuned model implement, so the active model can be changed without touching the API. The predicted class is written to SQLite with the review text and a timestamp, then returned as JSON; `GET /history` reads those records back. A storage failure returns a status flag rather than raising, so it cannot prevent a prediction from being returned.

The model is loaded once when the service starts and supplied to the endpoints as a dependency. That is what lets the test suite substitute a lightweight stand-in and run without the 423 MB fine-tuned model.


## Project Structure

```
docs/          Report draft and architecture design
evidence/      Screenshots documenting each development stage
notebooks/     baseline.ipynb, berturk_finetuning.ipynb
src/           api.py, model.py, database.py, config.py, explore_data.py
web/           index.html — the web interface served at the service root
tests/         pytest suite: conftest.py, test_api.py, test_database.py
scripts/       measure_response_time.py — NFR-01 measurement
models/        Trained models (not tracked in Git)
data/          Dataset and SQLite database (not tracked in Git)
```

## Prerequisites

| Requirement | Version used | Notes |
| --- | --- | --- |
| Python | 3.11.7 | 3.11 or later. `python --version` must report it before you begin. |
| Git | any recent version | Needed to clone the repository. |
| Disk space | about 2.5 GB | Dependencies take roughly 2 GB; the fine-tuned model adds 423 MB. |
| Hardware | any CPU | No GPU is required to run the service. A GPU is only needed to retrain the fine-tuned model. |
| Operating system | Windows 11 | Verified on Windows 11. The commands below include the Linux and macOS equivalents. |

The service runs entirely on the local machine. No API keys, accounts or environment variables are required, and the repository contains no credentials.

## Installation

**1. Clone the repository.**

```bash
git clone https://github.com/silasea/turkish-review-classifier.git
cd turkish-review-classifier
```

**2. Create a virtual environment.**

```bash
python -m venv .venv
```

**3. Activate it.**

```bash
# Windows (Command Prompt)
.venv\Scripts\activate

# Linux / macOS
source .venv/bin/activate
```

**4. Install the dependencies.**

```bash
python -m pip install -r requirements.txt
```

`requirements.txt` lists only the packages this project uses directly, with the versions it was verified against. PyTorch is pinned to the CPU build, which is served from the PyTorch index declared at the top of the file rather than from PyPI: inference processes one review at a time and does not need a GPU, and the CPU wheel is far smaller than the CUDA build.

Installation takes a few minutes, mostly downloading PyTorch. It finishes with a line beginning `Successfully installed`.

## Configuration

All configuration lives in `src/config.py`. No environment variables, API keys or accounts are used.

| Setting | Default | Purpose |
| --- | --- | --- |
| `ACTIVE_MODEL` | `"berturk"` | Which model the service loads: `"berturk"` or `"baseline"`. |
| `MAX_REVIEW_LENGTH` | `5000` | Longest review the API accepts; longer input returns HTTP 422. |
| `MODEL_PATH` | `models/baseline.joblib` | Saved baseline pipeline. |
| `BERTURK_PATH` | `models/berturk-sentiment` | Exported fine-tuned model directory. |
| `DATABASE_PATH` | `data/analysis_results.db` | SQLite file; created on first run. |
| `SENTIMENT_CLASSES` | `("Negative", "Neutral", "Positive")` | The three classes the models produce. |


## Preparing a Model

Trained models are not stored in the repository because of their size. At least one of the two must be produced before the API will start.

**Baseline (CPU, a few minutes):** run all cells in `notebooks/baseline.ipynb`. This saves the trained pipeline to `models/baseline.joblib`.

**Fine-tuned BERTurk (requires a GPU):** run `notebooks/berturk_finetuning.ipynb` in a GPU environment such as Kaggle Notebooks. Download the exported model and extract it to `models/berturk-sentiment/`.

Select which model the API should use by setting `ACTIVE_MODEL` in `src/config.py`:

```python
ACTIVE_MODEL = "berturk"   # or "baseline"
```

Both models expose the same `predict(text)` interface, so switching between them requires no change to the API code.

## Running the Project

```bash
uvicorn api:app --reload --app-dir src
```

Startup is complete when the terminal shows:

```
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

Open `http://127.0.0.1:8000` in a browser. The service root serves the web interface. The interactive API documentation remains available at `http://127.0.0.1:8000/docs`, where each endpoint can be tried directly.

## Usage

### Web interface

Open `http://127.0.0.1:8000`, paste a Turkish review and press **Analiz et**. The predicted class is shown as Olumlu, Nötr or Olumsuz, together with the model that produced it and whether the result was stored. The ten most recent analyses are listed below the form.

The page is a single static file, `web/index.html`, with no build step and no JavaScript dependencies. It calls the same endpoints documented below.

### Classify a review

`POST /predict`

```json
{
  "text": "Ürün çok kaliteli ve hızlı teslim edildi."
}
```

Response:

```json
{
  "sentiment": "Positive",
  "model_name": "berturk-finetuned",
  "stored": true
}
```

The `stored` field reports whether the result was written to the database. A storage failure does not prevent a prediction from being returned.

Empty, whitespace-only, or over-length input returns HTTP 422 and the model is not called:

```json
{
  "detail": "Review text cannot be empty."
}
```

### Retrieve stored results

`GET /history?limit=10`

```json
{
  "results": [
    {
      "id": 3,
      "review_text": "Ürün çok kaliteli ve hızlı teslim edildi.",
      "predicted_class": "Positive",
      "timestamp": "2026-11-23T14:12:05.441233"
    }
  ]
}
```

`limit` accepts values between 1 and 100 and defaults to 10.

## Running the Tests

```bash
pytest -v
```

Expected output ends with:

```
======================== 22 passed in 1.19s ========================
```

The suite covers the database layer, both endpoints, input validation and boundary conditions. It does not load the fine-tuned model: the API tests supply a lightweight stand-in through dependency injection, so the 21 tests complete in under a second. Model quality is measured separately, as reported above.

## Screenshots and Evidence

Development evidence is kept in `evidence/`, one folder per week, and is referenced from the project report.

| Evidence | Shows |
| --- | --- |
| `evidence/week-04/` | Dataset exploration, baseline evaluation, first working API responses |
| `evidence/week-05/` | Fine-tuning progress, validation and test results, the API serving the fine-tuned model |
| `evidence/week-06/` | Full `pytest -v` output and the baseline's test-set metrics and confusion matrix |
| `evidence/week-07/` | Clean-environment installation, tests on a fresh clone, the missing-model error, and a prediction served from the clean environment |
| `evidence/week-08/` | Response-time measurement for NFR-01 |


## Common Installation Problems

| Symptom | Cause | Fix |
| --- | --- | --- |
| `No matching distribution found for torch==2.15.0+cpu` | The PyTorch index line at the top of `requirements.txt` was removed, or pip is too old to read it. | Keep the `--extra-index-url` line, and upgrade pip with `python -m pip install --upgrade pip`. |
| `ModelLoadError: Fine-tuned model not found at ...` | The service started before a model was prepared. `models/` is not tracked in Git. | Follow **Preparing a Model** above, or set `ACTIVE_MODEL = "baseline"` in `src/config.py` and run `notebooks/baseline.ipynb`. |
| `Attribute "app" not found in module "api"` | `uvicorn` was run without `--app-dir src`. | Use the command given in **Running the Project**. |
| HTTP 404 at `http://127.0.0.1:8000` | A version earlier than Week 7, where the root path had no route. | Update to the current version, or go to `/docs` directly. |
| `pip` is not recognised, or packages install outside the project | The virtual environment is not active. | Re-run the activation command; the prompt should start with `(.venv)`. |
| `No matching distribution found for torch==2.15.0+cpu` on macOS | macOS has no separate CPU wheel, so the `+cpu` suffix does not exist for that platform. | Change the line to `torch==2.15.0` in `requirements.txt`. The macOS wheels on PyPI are CPU-only already. |

## Known Limitations

- **Neutral is the weakest class.** Test-set precision is 0.529: roughly half of the reviews predicted Neutral belong to another class. The errors are asymmetric — borderline Positive reviews are pulled into Neutral rather than the reverse.
- **Sensitive to spelling and abbreviation.** The abbreviated *blmdm* and the full *bilemedim* receive different classes. Reviews containing abbreviations or typing errors are a known weak point; robustness to spelling variation has not been measured.
- **Trained models are not distributed.** A fresh clone passes all tests but cannot predict until a model is trained or supplied.
- **Performance is measured for single requests only.** The slowest of 60 measured responses took 0.212 s against a 2 s target, but behaviour under concurrent load is unknown. Inference runs on CPU in a single process.
- **Reproducibility was verified by the author on Windows only.** The Linux and macOS commands are documented but untested.
- **Evaluation is confined to one domain.** The models were trained and evaluated on Hepsiburada and Trendyol product reviews.

## Future Improvements

- Investigate the Neutral boundary by reading the Positive reviews the model labels Neutral, to establish whether the limit is the model or the star-rating-to-sentiment mapping.
- Measure throughput under concurrent requests and address it if the single-process CPU deployment proves inadequate.
- Measure robustness to abbreviations and typing errors, and add text normalisation if the measurement shows it is needed.
- Have a second person run the installation from the README without assistance.
- Publish the fine-tuned model to the Hugging Face Hub, removing the manual model-preparation step.
- Evaluate on Turkish text from outside the product-review domain.


## Current Status

Complete. Every requirement defined at the start of the project is traced to the code that implements it and the evidence that checks it, and all nine are satisfied. The delivered system was audited again before release rather than assumed to still work.

- Fine-tuned BERTurk active, macro-F1 **0.778** on a held-out test set (target 0.75)
- **22** automated tests, all passing
- Slowest of 60 measured responses: **0.212 s** against a 2 s target
- Web interface at the service root; API documentation at `/docs`
- Installs and runs from a clean clone using the instructions above, verified in `evidence/week-07/`
- Final technical audit carried out on 05.12.2026; record in Section 57 of the report, screenshots in `evidence/week-09/`

Limitations are listed above and discussed in full in the project report.

## Authors

**Sıla Yılan** — Altınbaş University, Software Engineering, student number 220513357. Sole developer: dataset preparation, model training and evaluation, API, storage layer, test suite, documentation and reproducibility testing.

**Supervisor:** Dr. Öğr. Üye. Fatma Kuzey Edeş Huyal.

## References

- Schweter, S. (2020). *BERTurk — BERT models for Turkish* (Version 1.0.0) [Software]. Zenodo. https://doi.org/10.5281/zenodo.3770924
- Altinok, D. (n.d.). *MüşteriYorumları* [Data set]. Hugging Face. https://huggingface.co/datasets/turkish-nlp-suite/MusteriYorumlari — CC BY-SA 4.0
- İncidelen, M., & Aydoğan, M. (2025). Sentiment Analysis in Turkish Using Language Models: A Comparative Study. *European Journal of Technique*, 15(1), 68–74. https://doi.org/10.36222/ejt.1592448
- Arzu, M., & Aydoğan, M. (2023). Comparative Analysis of Transformers Based Architectures for Turkish Sentiment Classification. *Journal of Computer Science*, IDAP-2023, 1–6. https://doi.org/10.53070/bbd.1350405
- Hugging Face Transformers, FastAPI, scikit-learn, PyTorch, pytest and SQLite documentation.

Full reference list with annotations: `docs/report-draft.md`, Section 20.
