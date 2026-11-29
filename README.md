# Turkish Customer Review Classification Service

## Project Description

E-commerce platforms receive thousands of customer reviews, making it difficult to manually read, analyze, and categorize all feedback efficiently. Customer reviews contain valuable information about customer satisfaction, product quality, and potential problems. However, analyzing large volumes of unstructured text manually is time-consuming, inconsistent, and difficult to scale. This project develops an automated Natural Language Processing (NLP) system to analyze Turkish customer reviews and identify their sentiment.

## Objective

The objective of this project is to develop a functional and reproducible NLP service that classifies Turkish e-commerce customer reviews by sentiment. The system will compare a baseline machine learning model (TF-IDF with Logistic Regression) against a fine-tuned Turkish language encoder, evaluate both using standard classification metrics, and expose the selected model through a tested REST API with a simple user interface. The application will be containerized with Docker to ensure reproducibility.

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

The first version will not include user authentication or account management, multilingual support (only Turkish reviews are analyzed), or cloud deployment. These are planned as future work.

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

Planned:

- A simple web user interface

## Model Performance

Both models were evaluated on the same held-out test set (15,000 reviews), which was not used during training or model selection.

| Model                           | Accuracy | Negative F1 | Neutral F1 | Positive F1 | Macro-F1  |
| ------------------------------- | -------- | ----------- | ---------- | ----------- | --------- |
| TF-IDF + Logistic Regression    | 0.782    | 0.766       | 0.559      | 0.867       | 0.731     |
| Fine-tuned BERTurk (**active**) | 0.823    | 0.820       | 0.615      | 0.898       | **0.778** |

Macro-F1 is used as the metric of record because the dataset is imbalanced: a plain accuracy score would be dominated by the majority Positive class. The fine-tuned model meets the project target of 0.75 macro-F1; the baseline does not.

Neutral remains the weakest class for both models. Its precision is 0.529 for the fine-tuned model, so about half of the reviews predicted as Neutral belong to another class. The confusion matrix shows why: 1147 reviews that are actually Positive are predicted as Neutral, against only 414 in the opposite direction. Borderline Positive reviews are absorbed into the Neutral class rather than Neutral reviews being missed.

## Project Structure

```
docs/          Report draft and architecture design
evidence/      Screenshots documenting each development stage
notebooks/     baseline.ipynb, berturk_finetuning.ipynb
src/           api.py, model.py, database.py, config.py, explore_data.py
tests/         pytest suite: conftest.py, test_api.py, test_database.py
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

Open `http://127.0.0.1:8000` in a browser. The service root redirects to `http://127.0.0.1:8000/docs`, the interactive API documentation, where each endpoint can be tried directly.

## Usage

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

## Common Installation Problems

| Symptom | Cause | Fix |
| --- | --- | --- |
| `No matching distribution found for torch==2.15.0+cpu` | The PyTorch index line at the top of `requirements.txt` was removed, or pip is too old to read it. | Keep the `--extra-index-url` line, and upgrade pip with `python -m pip install --upgrade pip`. |
| `ModelLoadError: Fine-tuned model not found at ...` | The service started before a model was prepared. `models/` is not tracked in Git. | Follow **Preparing a Model** above, or set `ACTIVE_MODEL = "baseline"` in `src/config.py` and run `notebooks/baseline.ipynb`. |
| `Attribute "app" not found in module "api"` | `uvicorn` was run without `--app-dir src`. | Use the command given in **Running the Project**. |
| HTTP 404 at `http://127.0.0.1:8000` | A version earlier than Week 7, where the root path had no route. | Update to the current version, or go to `/docs` directly. |
| `pip` is not recognised, or packages install outside the project | The virtual environment is not active. | Re-run the activation command; the prompt should start with `(.venv)`. |
| `No matching distribution found for torch==2.15.0+cpu` on macOS | macOS has no separate CPU wheel, so the `+cpu` suffix does not exist for that platform. | Change the line to `torch==2.15.0` in `requirements.txt`. The macOS wheels on PyPI are CPU-only already. |

## Current Status

Week 7 — The system is integrated and reproducible. A clean clone of this repository installs, starts, serves predictions and passes all 22 tests using only the instructions above; the procedure was carried out and recorded in `evidence/week-07/`.

**Known limitations:** Neutral is the weakest class (test precision 0.529). There is no user interface; the API is used through its interactive documentation. The model's own prediction logic is covered by separate evaluation on the test set rather than by the automated suite. Response time (NFR-01) has not been measured systematically. Inference runs on CPU, which is adequate for single predictions but not for high request volumes. The trained models are not distributed with the repository, so a new installation must prepare a model before the service will start. The application is not containerised; reproducibility is provided through the pinned dependency list and the documented procedure instead.
