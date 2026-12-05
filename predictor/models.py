from django.db import models

class LoanPrediction(models.Model):

    # Applicant characteristics
    gender = models.CharField(max_length=10)
    married = models.CharField(max_length=5)
    dependents = models.CharField(max_length=5)
    education = models.CharField(max_length=20)
    self_employed = models.CharField(max_length=5)

    # Financial characteristics
    applicant_income = models.FloatField()
    coapplicant_income = models.FloatField()
    loan_amount = models.FloatField()
    loan_amount_term = models.IntegerField()

    # Credit history and property area
    credit_history = models.IntegerField()
    property_area = models.CharField(max_length=20)

    # Prediction results
    probability = models.FloatField()
    prediction = models.IntegerField()

    # Prediction creation timestamp
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def loan_income_ratio(self):
        total_income = (
                self.applicant_income + self.coapplicant_income
        )

        if total_income > 0:
            return round(self.loan_amount / total_income, 4)

        return None

    @property
    def probability_percent(self):
        return round(self.probability * 100, 2)

    def __str__(self):
        return f"Application #{self.id}"

