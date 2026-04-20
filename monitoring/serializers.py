from rest_framework import serializers
from .models import ECGReading
from patients.models import Patient

class PatientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Patient
        fields = '__all__'

class ECGReadingSerializer(serializers.ModelSerializer):
    class Meta:
        model = ECGReading
        fields = '__all__'
