import time
import random
import serial
import threading
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.utils import timezone

FORCE_MOCK = False

def run_serial_loop():
    global FORCE_MOCK
    from monitoring.models import ECGReading
    from patients.models import Patient
    
    port = '/dev/cu.usbmodem101'
    baudrate = 9600
    ser = None
    
    try:
        patient, created = Patient.objects.get_or_create(
            first_name="John",
            last_name="Doe",
            age=45,
            defaults={'medical_history': 'Mock patient for serial readings'}
        )
    except Exception as e:
        print(f"Error creating patient: {e}")
        return

    channel_layer = get_channel_layer()
    print("Starting background serial reader thread...")

    def connect_serial():
        nonlocal ser
        try:
            if ser is None or not ser.is_open:
                ser = serial.Serial(port, baudrate, timeout=1)
                print(f"Connected to {port} successfully")
            return True
        except serial.SerialException:
            return False

    connect_serial()

    while True:
        try:
            bpm = 0
            ecg_val = 0
            
            # If we need real data but are disconnected, try to connect periodically
            if not FORCE_MOCK and (ser is None or not ser.is_open):
                connected = connect_serial()
                if not connected:
                    # Sleep a bit and continue so we don't spam reconnects too fast
                    time.sleep(1)
                    continue

            if FORCE_MOCK:
                ecg_val = 500 + int(random.gauss(0, 50))
                bpm = 75 + random.randint(-5, 5)
                time.sleep(0.1) # 100ms
            else:
                try:
                    line = ser.readline().decode('utf-8').strip()
                    if line:
                        parts = line.split('|')
                        if len(parts) == 2:
                            ecg_str = parts[0].replace('ECG:', '').strip()
                            bpm_str = parts[1].replace('BPM:', '').strip()
                            ecg_val = int(ecg_str)
                            bpm = int(bpm_str)
                    else:
                        time.sleep(0.01)
                        continue
                except serial.SerialException:
                    print("Serial port lost connection.")
                    ser.close()
                    ser = None
                    time.sleep(1)
                    continue

            if random.randint(1, 10) == 1:
                ECGReading.objects.create(patient=patient, ecg_value=ecg_val, bpm=bpm)
            
            if bpm < 60 or bpm > 110:
                if patient.status != 'Critical':
                    patient.status = 'Critical'
                    patient.save()
            else:
                if patient.status != 'Normal':
                    patient.status = 'Normal'
                    patient.save()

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
            print(f"Error in background read loop: {e}")
            time.sleep(1)

def start_serial_reader():
    thread = threading.Thread(target=run_serial_loop, daemon=True)
    thread.start()
