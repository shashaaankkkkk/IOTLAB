import time
import random
import serial
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.core.management.base import BaseCommand
from django.utils import timezone
from monitoring.models import ECGReading
from patients.models import Patient

class Command(BaseCommand):
    help = 'Runs the serial reader service to capture ECG/BPM from Arduino or mocks it'

    def handle(self, *args, **options):
        port = '/dev/cu.usbmodem101'
        baudrate = 9600
        
        # We ensure there's at least one patient to attach data to
        patient, created = Patient.objects.get_or_create(
            first_name="John",
            last_name="Doe",
            age=45,
            defaults={'medical_history': 'Mock patient for serial readings'}
        )

        channel_layer = get_channel_layer()
        self.stdout.write(self.style.SUCCESS(f"Starting serial reader service..."))

        try:
            ser = serial.Serial(port, baudrate, timeout=1)
            self.stdout.write(self.style.SUCCESS(f"Connected to {port}"))
            use_mock = False
        except serial.SerialException:
            self.stdout.write(self.style.WARNING(f"Could not connect to {port}. Using MOCK data."))
            use_mock = True

        while True:
            try:
                bpm = 0
                ecg_val = 0
                
                if use_mock:
                    ecg_val = 500 + int(random.gauss(0, 50))  # Simulated ECG value
                    bpm = 75 + random.randint(-5, 5)          # Simulated BPM
                    time.sleep(0.1) # 100ms
                else:
                    line = ser.readline().decode('utf-8').strip()
                    if line:
                        # Format expected: ECG:530 | BPM:74
                        parts = line.split('|')
                        if len(parts) == 2:
                            ecg_str = parts[0].replace('ECG:', '').strip()
                            bpm_str = parts[1].replace('BPM:', '').strip()
                            ecg_val = int(ecg_str)
                            bpm = int(bpm_str)
                    else:
                        continue

                # Save reading occasionally or batch it? Storing 10/sec is too much, 
                # we'll stream all to WS, but save to DB only 1/sec
                if random.randint(1, 10) == 1:
                    ECGReading.objects.create(patient=patient, ecg_value=ecg_val, bpm=bpm)
                
                # Check critical alerts
                if bpm < 60 or bpm > 110:
                    if patient.status != 'Critical':
                        patient.status = 'Critical'
                        patient.save()
                else:
                    if patient.status != 'Normal':
                        patient.status = 'Normal'
                        patient.save()

                # Push to channel layer
                async_to_sync(channel_layer.group_send)(
                    'ecg_group',
                    {
                        'type': 'ecg_update',
                        'data': {
                            'ecg_value': ecg_val,
                            'bpm': bpm,
                            'patient_id': patient.id,
                            'timestamp': str(timezone.now())
                        }
                    }
                )

            except Exception as e:
                self.stdout.write(self.style.ERROR(f"Error in read loop: {e}"))
                time.sleep(1)
