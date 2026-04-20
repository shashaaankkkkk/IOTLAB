from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Patient

@login_required
def dashboard(request):
    if request.user.is_doctor:
        patients = Patient.objects.all()
        critical_patients = patients.filter(status='Critical').count()
        context = {
            'total_patients': patients.count(),
            'critical_patients': critical_patients,
            'recent_patients': patients.order_by('-created_at')[:5]
        }
        return render(request, 'patients/doctor_dashboard.html', context)
    else:
        patient = Patient.objects.filter(assigned_doctor=None).first() # Fallback for now to show patient UI
        context = {'patient': patient}
        return render(request, 'patients/patient_dashboard.html', context)

@login_required
def patient_list(request):
    patients = Patient.objects.all()
    return render(request, 'patients/patient_list.html', {'patients': patients})

@login_required
def patient_detail(request, id):
    patient = get_object_or_404(Patient, id=id)
    return render(request, 'patients/patient_detail.html', {'patient': patient})
