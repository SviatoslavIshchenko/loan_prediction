import pandas as pd
from django.shortcuts import render
from django.shortcuts import get_object_or_404

from .forms import LoanPredictionForm
from .models import LoanPrediction
from .ml_service import model, features, threshold

import csv
from django.http import HttpResponse

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment


def predict_loan(request):

    # Initial template values
    prediction = None
    probability = None
    error_message = None

    # Check whether the form was submitted
    if request.method == "POST":

        # Get form data
        form = LoanPredictionForm(request.POST)

        # Validate submitted data
        if form.is_valid():

            data = form.cleaned_data.copy()

            # Calculate total income
            total_income = (
                data["ApplicantIncome"]
                + data["CoapplicantIncome"]
            )

            # Calculate LoanIncomeRatio
            data["LoanIncomeRatio"] = (
                data["LoanAmount"] / total_income
            )

            # Convert numerical categories
            data["Credit_History"] = float(
                data["Credit_History"]
            )

            data["Loan_Amount_Term"] = float(
                data["Loan_Amount_Term"]
            )

            # Build the DataFrame
            input_df = pd.DataFrame(
                [data],
                columns=features
            )

            # Prediction
            probability = float(
                model.predict_proba(input_df)[0, 1]
            )

            # Apply classification threshold
            prediction = int(
                probability >= float(threshold)
            )

            # Save prediction result to the database
            LoanPrediction.objects.create(
                gender=data["Gender"],
                married=data["Married"],
                dependents=data["Dependents"],
                education=data["Education"],
                self_employed=data["Self_Employed"],

                applicant_income=data["ApplicantIncome"],
                coapplicant_income=data["CoapplicantIncome"],
                loan_amount=data["LoanAmount"],
                loan_amount_term=int(data["Loan_Amount_Term"]),

                credit_history=int(data["Credit_History"]),
                property_area=data["Property_Area"],

                probability=probability,
                prediction=prediction
            )

        else:
            error_message = (
                "Please check the information entered."
            )

    else:
        # When the page is opened initially
        form = LoanPredictionForm()

    # Data passed to the HTML template
    context = {
        "form": form,
        "prediction": prediction,
        "probability": (
            round(probability * 100, 2)
            if probability is not None
            else None
        ),
        "threshold": float(threshold),
        "error_message": error_message
    }

    return render(
        request,
        "predictor/predict.html",
        context
    )

# Prediction history page
def history(request):

    # Retrieve all predictions from the database
    predictions = LoanPrediction.objects.all().order_by("-created_at")

    # Total number of predictions
    total = predictions.count()

    # Number of predicted approvals
    approved = predictions.filter(prediction=1).count()

    # Number of predicted rejections
    rejected = predictions.filter(prediction=0).count()

    # Data for the HTML template
    context = {
        "predictions": predictions,
        "total": total,
        "approved": approved,
        "rejected": rejected
    }

    return render(
        request,
        "predictor/history.html",
        context
    )

# Logistic Regression coefficient page
def feature_importance(request):
    # Get preprocessed feature names
    preprocessor = model.named_steps["preprocessor"]
    feature_names = preprocessor.get_feature_names_out()

    # Get Logistic Regression coefficients
    classifier = model.named_steps["classifier"]
    coefficients = classifier.coef_[0]

    # Human-readable feature names
    factor_names = {
        "Gender": "Gender",
        "Married": "Marital Status",
        "Dependents": "Number of Dependents",
        "Education": "Education",
        "Self_Employed": "Self-Employed",
        "ApplicantIncome": "Applicant Income",
        "CoapplicantIncome": "Coapplicant Income",
        "LoanAmount": "Loan Amount",
        "Loan_Amount_Term": "Loan Term",
        "Credit_History": "Credit History",
        "Property_Area": "Property Area",
        "LoanIncomeRatio": "Loan-to-Income Ratio",
    }

    # Group coefficients by original features
    grouped = {name: [] for name in factor_names}

    for feature, coefficient in zip(feature_names, coefficients):
        # Remove num__ and cat__ prefixes
        feature = feature.split("__", 1)[-1]

        for name in factor_names:
            if feature == name or feature.startswith(name + "_"):
                grouped[name].append(abs(coefficient))
                break

    # Calculate mean absolute coefficients
    importance = []

    for name, values in grouped.items():
        if values:
            average = sum(values) / len(values)

            importance.append({
                "name": factor_names[name],
                "value": round(average, 6)
            })

    # Sort in descending order
    importance.sort(
        key=lambda item: item["value"],
        reverse=True
    )

    return render(
        request,
        "predictor/feature_importance.html",
        {"importance": importance}
    )

def prediction_detail(request, prediction_id):
    prediction = get_object_or_404(
        LoanPrediction,
        id=prediction_id
    )

    return render(
        request,
        "predictor/prediction_detail.html",
        {"prediction": prediction}
    )

def export_csv(request):
    predictions = LoanPrediction.objects.all().order_by("-created_at")

    response = HttpResponse(
        content_type="text/csv; charset=utf-8"
    )

    response["Content-Disposition"] = (
        'attachment; filename="loan_predictions.csv"'
    )

    # Ensure UTF-8 compatibility in Excel
    response.write("\ufeff")

    writer = csv.writer(response, delimiter=";")

    writer.writerow([
        "ID",
        "Date",
        "Gender",
        "Marital Status",
        "Number of Dependents",
        "Education",
        "Self-Employed",
        "Applicant Income",
        "Coapplicant Income",
        "Loan Amount",
        "Loan Term",
        "Credit History",
        "Property Area",
        "Loan-to-Income Ratio",
        "Probability",
        "Result"
    ])

    for item in predictions:
        writer.writerow([
            item.id,
            item.created_at.strftime("%d.%m.%Y %H:%M"),
            item.gender,
            item.married,
            item.dependents,
            item.education,
            item.self_employed,
            item.applicant_income,
            item.coapplicant_income,
            item.loan_amount,
            item.loan_amount_term,
            item.credit_history,
            item.property_area,
            round(
                item.loan_amount / (
                        item.applicant_income + item.coapplicant_income
                ), 4
            ) if (item.applicant_income + item.coapplicant_income) > 0 else "",
            round(item.probability * 100, 2),
            "Approved" if item.prediction == 1 else "Rejected"
        ])

    return response

def export_excel(request):
    predictions = LoanPrediction.objects.all().order_by("-created_at")

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Prediction History"

    headers = [
        "ID", "Date", "Gender", "Marital Status",
        "Number of Dependents", "Education", "Self-Employed",
        "Applicant Income", "Coapplicant Income",
        "Loan Amount", "Loan Term",
        "Credit History", "Property Area",
        "Loan-to-Income Ratio", "Probability (%)", "Result"
    ]

    sheet.append(headers)

    for item in predictions:
        total_income = item.applicant_income + item.coapplicant_income

        ratio = (
            round(item.loan_amount / total_income, 4)
            if total_income > 0 else None
        )

        sheet.append([
            item.id,
            item.created_at.strftime("%d.%m.%Y %H:%M"),
            item.gender,
            item.married,
            item.dependents,
            item.education,
            item.self_employed,
            item.applicant_income,
            item.coapplicant_income,
            item.loan_amount,
            item.loan_amount_term,
            item.credit_history,
            item.property_area,
            ratio,
            round(item.probability * 100, 2),
            "Approved" if item.prediction == 1 else "Rejected"
        ])

    # Format headers
    for cell in sheet[1]:
        cell.font = Font(color="FFFFFF", bold=True)
        cell.fill = PatternFill(
            start_color="2864A8",
            end_color="2864A8",
            fill_type="solid"
        )
        cell.alignment = Alignment(horizontal="center")

    # Column widths
    for column in sheet.columns:
        letter = column[0].column_letter
        sheet.column_dimensions[letter].width = 22

    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = (
        'attachment; filename="loan_predictions.xlsx"'
    )

    workbook.save(response)

    return response
