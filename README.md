# Loan Approval Prediction | Machine Learning & Django

**End-to-end data analysis, predictive modeling, and Python web application development**

Python 3.13 · Pandas · NumPy · Scikit-learn · XGBoost · Django · SQLite · Jupyter Notebook

## Table of Contents

- [Project Overview](#project-overview)
- [Business Problem](#business-problem)
- [Project Objectives](#project-objectives)
- [Dataset Description](#dataset-description)
- [Exploratory Data Analysis](#exploratory-data-analysis)
- [Data Preprocessing & Feature Engineering](#data-preprocessing--feature-engineering)
- [Machine Learning & Model Evaluation](#machine-learning--model-evaluation)
- [Django Web Application](#django-web-application)
- [Model Coefficient Analysis](#model-coefficient-analysis)
- [Project Architecture](#project-architecture)
- [Repository Structure](#repository-structure)
- [Technology Stack](#technology-stack)
- [Installation & Usage](#installation--usage)
- [Key Findings & Business Implications](#key-findings--business-implications)
- [Research Limitations](#research-limitations)
- [Future Improvements](#future-improvements)
- [Intended Use](#intended-use)
- [Author](#author)

## Project Overview

This educational project investigates the factors associated with loan approval and develops a binary classification model to estimate the probability of approval based on applicant characteristics. It combines exploratory data analysis (EDA), statistical testing, feature engineering, machine learning, model evaluation, and integration of a trained model into an interactive Django web application.

| Key indicator | Result |
|---|---:|
| Loan applications | 381 |
| Final input features | 12 |
| Models compared | 4 |
| Logistic Regression test accuracy | 85.71% |
| Logistic Regression test ROC-AUC | 0.8405 |
| Application classification threshold | 0.60 |

## Business Problem

Loan application assessment involves financial, credit-related, and demographic information. Predictive analytics can help explore historical approval patterns and illustrate the trade-off between identifying approved and rejected applications. This project models historical approval outcomes, not repayment behavior or default risk. It is an educational prototype, not a lending decision system.

## Project Objectives

- Assess data quality, distributions, missing values, and potential outliers.
- Investigate statistical associations between applicant characteristics and loan approval.
- Engineer financial features and construct a reusable preprocessing pipeline.
- Train, tune, and compare four classification algorithms.
- Evaluate class-specific performance and classification thresholds.
- Integrate the selected model into a Django application with prediction history, coefficient analysis, and data export.

## Dataset Description

The dataset was provided by an instructor as a training sample for educational purposes. Its original collection methodology, licensing, and population representativeness have not been independently established.

| File | Description |
|---|---|
| [loan_data.csv](data/loan_data.csv) | Original dataset: 381 observations and 13 columns |
| [loan_data_eda.csv](data/loan_data_eda.csv) | EDA-prepared dataset: 12 predictors and binary target |

The original columns include an application identifier, demographic and financial characteristics, credit history, property area, and loan approval status. `Loan_ID` is excluded from modeling.

| Target class | Count | Share |
|---|---:|---:|
| Approved (1) | 271 | 71.13% |
| Rejected (0) | 110 | 28.87% |
| Total | 381 | 100% |

## Exploratory Data Analysis

Notebook: [01_EDA.ipynb](notebooks/01_EDA.ipynb)

The EDA includes descriptive statistics, missing-value assessment, distribution plots, IQR-based outlier detection, correlation analysis, categorical approval rates, Shapiro–Wilk normality tests, Mann–Whitney U tests, Pearson chi-square tests, and Cramér's V effect sizes.

### Target Distribution

![Target Distribution](images/loan_status_distribution.png)

*Historical approval outcomes and class imbalance.*

### Numerical Distributions

![Numerical Distributions](images/numerical_distributions.png)

*Distributions of original numerical predictors.*

### Categorical Analysis

![Categorical Analysis](images/approval_by_category.png)

*Observed approval rates across categorical predictors.*

### Correlation Analysis

![Correlation Analysis](images/correlation_matrix.png)

*Correlation analysis of numerical features.*

### Key analytical findings

- Credit history shows the strongest association with approval (Cramér's V = 0.6102). Approval rates are 82.31% for credit history value 1 and 5.26% for value 0, excluding missing credit history values.
- Approval rates differ by property area: semiurban 79.87%, urban 69.05%, and rural 61.32%.
- Coapplicant income is strongly right-skewed and shows a group difference at the nominal 5% significance level (Mann–Whitney U p = 0.01499).
- Most original numerical features show limited standalone separation between approved and rejected applications.
- These exploratory associations are not causal effects; nominal significance tests are not adjusted for multiple comparisons.

## Data Preprocessing & Feature Engineering

Two financial features were investigated:

- `TotalIncome = ApplicantIncome + CoapplicantIncome`
- `LoanIncomeRatio = LoanAmount / TotalIncome` (zero denominators handled as missing values)

`TotalIncome` was excluded after examining correlations; `LoanIncomeRatio` was retained. The ratio uses the dataset's recorded units and is not a validated debt-service ratio.

The final preprocessing pipeline uses a `ColumnTransformer` with five numerical and seven categorical predictors:

- Numerical features: median imputation and standardization (`StandardScaler`).
- Categorical features: most-frequent imputation and one-hot encoding with unknown-category handling.
- Preprocessing and classification are combined in a Scikit-learn `Pipeline` for consistent training and inference.

## Machine Learning & Model Evaluation

Notebook: [02_Machine_Learning.ipynb](notebooks/02_Machine_Learning.ipynb)

The dataset was stratified into 304 training observations and 77 held-out test observations. Four classifiers were evaluated using cross-validation and hyperparameter optimization with `GridSearchCV`:

1. Logistic Regression
2. Decision Tree
3. Random Forest
4. XGBoost

Evaluation includes accuracy, precision, recall, F1-score, confusion matrices, ROC curves, ROC-AUC, and balanced accuracy for threshold comparison.

### Held-out test results

| Optimized model | Accuracy |
|---|---:|
| Logistic Regression | 85.71% |
| Random Forest | 85.71% |
| XGBoost | 85.71% |
| Decision Tree | 83.12% |

### Model Comparison

![Model Comparison](images/model_comparison.png)

*Comparison of classification model performance.*

### ROC Analysis

![ROC Analysis](images/roc_curves.png)

*Receiver operating characteristic curves for the evaluated classifiers.*

### Final Model Selection

Logistic Regression was selected for application integration based on the overall comparison, including the highest test ROC-AUC (0.8405) and its coefficient-based interpretability. Its optimized parameters are `C=0.1` and `solver='lbfgs'`.

At the evaluated default threshold, Logistic Regression correctly classified all 55 approved applications but only 11 of 22 rejected applications. The 50% recall for rejected applications is an important limitation despite the high overall accuracy.

### Confusion Matrix

![Confusion Matrix](images/confusion_matrix.png)

*Classification errors and correct predictions.*

### Classification Threshold Optimization

A threshold of 0.60 was selected using cross-validated training predictions and balanced accuracy. It did not improve performance over 0.50 on the held-out test set. The application uses 0.60 as its configured threshold.

![Classification threshold comparison](images/threshold_comparison.png)

*Performance comparison across classification thresholds.*

## Django Web Application

The application integrates the serialized Logistic Regression pipeline and provides the following features:

| Feature | Description |
|---|---|
| Interactive prediction | Enter applicant characteristics and obtain an estimated approval probability and predicted class |
| Prediction history | Store and display previous predictions using SQLite |
| Prediction details | Inspect applicant inputs, financial characteristics, and prediction results |
| Feature coefficient analysis | Display grouped mean absolute Logistic Regression coefficients |
| Data export | Export prediction history to CSV and Excel (.xlsx) |

### Applicant Input Form

![Applicant Input Form](images/prediction_form.png)

*English-language Django interface for entering applicant information.*

### Prediction Results

![Prediction Results](images/prediction_result.png)

*Illustrative prediction with an estimated approval probability of 90.4% and a classification threshold of 0.60.*

### Prediction History

![Prediction History](images/prediction_history.png)

*Saved predictions, summary counts, detail links, and CSV/Excel export controls.*

## Model Coefficient Analysis

![Grouped mean absolute logistic regression coefficients](images/feature_importance.png)

*Coefficient analysis for the 12 original model predictors.*

Coefficient magnitudes depend on preprocessing and encoding. They are not percentages of influence, causal effects, or explanations of an individual lending decision.

## Project Architecture

```mermaid
flowchart TD
    A[Original CSV dataset] --> B[Exploratory data analysis]
    B --> C[Prepared dataset and engineered features]
    C --> D[Preprocessing and model training]
    D --> E[Cross-validation and test evaluation]
    E --> F[Serialized Logistic Regression pipeline]
    G[Applicant input form] --> H[Django prediction service]
    F --> H
    H --> I[Probability and predicted class]
    I --> J[SQLite prediction history]
    J --> K[History, details and CSV / Excel export]
    F --> L[Coefficient analysis]
```

## Repository Structure

```text
loan_prediction/
├── config/                         # Django configuration
├── data/
│   ├── loan_data.csv               # Original training sample
│   └── loan_data_eda.csv           # EDA-prepared dataset
├── images/                       # Analytical charts and application screenshots
├── notebooks/
│   ├── 01_EDA.ipynb                # Exploratory data analysis
│   └── 02_Machine_Learning.ipynb    # Model training and evaluation
├── predictor/
│   ├── migrations/                 # Database migrations
│   ├── ml_models/                  # Serialized model artifacts
│   ├── static/predictor/css/        # Application styles
│   ├── templates/predictor/        # HTML templates
│   ├── forms.py                    # Applicant input forms
│   ├── ml_service.py               # Model inference service
│   ├── models.py                   # Database models
│   ├── views.py                    # Application views and exports
│   └── urls.py                     # URL routing
├── feature_importance.py           # Coefficient analysis script
├── test_model.py                   # Model loading and inspection
├── main.py
├── manage.py
├── requirements.txt               # Core application dependencies
├── requirements-analysis.txt      # Core and analytical dependencies
├── .gitignore
└── README.md
```

## Technology Stack

| Area | Technologies |
|---|---|
| Programming | Python 3.13 |
| Data analysis | Pandas, NumPy, SciPy |
| Visualization | Matplotlib, Seaborn |
| Machine learning | Scikit-learn, XGBoost |
| Model serialization | Joblib |
| Analytical environment | Jupyter Notebook, IPykernel |
| Web development | Django, HTML, CSS |
| Database | SQLite |
| Excel export | OpenPyXL |
| Version control | Git, GitHub |

## Installation & Usage

The local environment was checked with Python 3.13.9 on Windows. The following instructions use PowerShell.

### 1. Clone the repository

```powershell
git clone https://github.com/SviatoslavIshchenko/loan_prediction.git
cd loan_prediction
```

### 2. Create and activate a virtual environment

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

For the web application only:

```powershell
python -m pip install -r requirements.txt
```

For the complete analytical environment (includes the core requirements):

```powershell
python -m pip install -r requirements-analysis.txt
```

If pip attempts to compile scientific packages from source on Windows, try the available binary wheels:

```powershell
python -m pip install --only-binary=:all: -r requirements-analysis.txt --index-url https://pypi.org/simple
```

### 4. Initialize the database and check the application

```powershell
python manage.py migrate
python -m pip check
python manage.py check
python test_model.py
```

### 5. Start the development server

```powershell
python manage.py runserver
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) in your browser.

### 6. Explore the analytical notebooks (optional)

After installing the analytical dependencies, launch Jupyter:

```powershell
python -m notebook
```

Open the EDA notebook first, followed by the machine learning notebook. Review the data and model export paths before running all cells. The model export section contains a Google Colab-specific download cell; skip that cell when running locally. To use a newly trained model in Django, verify compatibility and place the corresponding exported artifacts in `predictor/ml_models/`.

Only load trusted serialized model files. Joblib/pickle artifacts can execute code during deserialization.

## Key Findings & Business Implications

Credit history is the strongest observed indicator of historical approval in this sample. The model comparison demonstrates why overall accuracy alone is insufficient for assessing an imbalanced classification problem. Class-specific recall and threshold trade-offs are essential when the consequences of different errors are unequal.

The project illustrates a workflow for turning analytical research into an interactive software prototype, while preserving the distinction between a model prediction and a real financial decision.

## Research Limitations

- Small educational dataset and limited held-out test sample.
- Moderate class imbalance and limited recall for rejected applications.
- Unknown original sampling methodology, data provenance, and external representativeness.
- Historical approval is not a measure of repayment ability, creditworthiness, or default probability.
- No independent external validation or established probability calibration.
- Demographic features may introduce fairness and legal concerns; no production fairness audit has been established.
- The held-out test set was used in model comparison, so independent validation is needed for an unbiased final performance assessment.

## Future Improvements

- Obtain a larger, documented dataset and conduct external validation.
- Evaluate probability calibration and cost-sensitive classification.
- Assess subgroup performance and fairness, including models without sensitive demographic inputs.
- Add automated unit and integration tests, continuous integration, and reproducible environment checks.
- Improve application security and configuration before any deployment beyond local development.

## Intended Use

This project is intended solely for education and portfolio demonstration. It must not be used to approve or reject real loan applications or to assess an individual's creditworthiness. Verify permission to redistribute the instructor-provided dataset before sharing it publicly.

## Author

**Sviatoslav Ishchenko**

Data Analysis · Statistical Modeling · Python · Machine Learning

[GitHub profile](https://github.com/SviatoslavIshchenko)
