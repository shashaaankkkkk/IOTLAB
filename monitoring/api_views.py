from rest_framework import viewsets
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import ECGReading
from patients.models import Patient
from .serializers import ECGReadingSerializer, PatientSerializer

class PatientViewSet(viewsets.ModelViewSet):
    queryset = Patient.objects.all()
    serializer_class = PatientSerializer

@api_view(['GET'])
def latest_readings(request):
    # Get the latest reading for each patient
    patients = Patient.objects.all()
    latest_readings = []
    for p in patients:
        latest = ECGReading.objects.filter(patient=p).order_by('-timestamp').first()
        if latest:
            latest_readings.append(latest)
    
    serializer = ECGReadingSerializer(latest_readings, many=True)
    return Response(serializer.data)

@api_view(['GET'])
def history_readings(request):
    patient_id = request.query_params.get('patient_id')
    if patient_id:
        readings = ECGReading.objects.filter(patient_id=patient_id).order_by('-timestamp')[:100]
    else:
        readings = ECGReading.objects.all().order_by('-timestamp')[:100]
    serializer = ECGReadingSerializer(readings, many=True)
    return Response(serializer.data)
