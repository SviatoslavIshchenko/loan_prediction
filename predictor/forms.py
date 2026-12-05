from django import forms

class LoanPredictionForm(forms.Form):

    Gender = forms.ChoiceField(
        label="Gender",
        choices=[
            ("Male", "Male"),
            ("Female", "Female")
        ]
    )

    Married = forms.ChoiceField(
        label="Marital Status",
        choices=[
            ("Yes", "Married"),
            ("No", "Not Married")
        ]
    )

    Dependents = forms.ChoiceField(
        label="Number of Dependents",
        choices=[
            ("0", "0"),
            ("1", "1"),
            ("2", "2"),
            ("3+", "3 or more")
        ]
    )

    Education = forms.ChoiceField(
        label="Education",
        choices=[
            ("Graduate", "Graduate"),
            ("Not Graduate", "Not Graduate")
        ]
    )

    Self_Employed = forms.ChoiceField(
        label="Self-Employed",
        choices=[
            ("Yes", "Yes"),
            ("No", "No")
        ]
    )

    ApplicantIncome = forms.FloatField(
        label="Applicant Income",
        min_value=0
    )

    CoapplicantIncome = forms.FloatField(
        label="Coapplicant Income",
        min_value=0,
        initial=0
    )

    LoanAmount = forms.FloatField(
        label="Loan Amount",
        min_value=0.01
    )

    Loan_Amount_Term = forms.ChoiceField(
        label="Loan Term (months)",
        choices=[
            (str(months), f"{months} months")
            for months in [
                12, 36, 60, 84, 120, 180,
                240, 300, 360, 480
            ]
        ],
        initial="360"
    )

    Credit_History = forms.ChoiceField(
        label="Credit History",
        choices=[
            ("1", "Positive"),
            ("0", "Negative")
        ]
    )

    Property_Area = forms.ChoiceField(
        label="Property Area",
        choices=[
            ("Urban", "Urban"),
            ("Semiurban", "Semiurban"),
            ("Rural", "Rural")
        ]
    )

    def clean(self):
        cleaned_data = super().clean()

        applicant_income = cleaned_data.get("ApplicantIncome")
        coapplicant_income = cleaned_data.get("CoapplicantIncome")

        if (
            applicant_income is not None
            and coapplicant_income is not None
            and applicant_income + coapplicant_income <= 0
        ):
            raise forms.ValidationError(
                "Total income must be greater than zero."
            )

        return cleaned_data
