from django.db import models


class Patient(models.Model):
    """Invented patients only."""
    sex = models.CharField(max_length=1)
    age_group = models.CharField(max_length=5)
    hospital = models.CharField(max_length=20)
    diagnosis = models.CharField(max_length=30)

    class Meta:
        indexes = [models.Index(fields=["diagnosis", "hospital", "sex", "age_group"])]


class Answer(models.Model):
    """Every question answered with a number, so that the next one can be compared with it."""
    asker = models.CharField(max_length=60, db_index=True)
    filters = models.JSONField()
    asked_at = models.DateTimeField(auto_now_add=True)
