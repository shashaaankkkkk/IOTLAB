from django.db import models
from patients.models import Patient

class ECGReading(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='readings')
    ecg_value = models.IntegerField()
    bpm = models.IntegerField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Reading for {self.patient} at {self.timestamp}: BPM {self.bpm}"
