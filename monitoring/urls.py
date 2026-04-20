from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import api_views

router = DefaultRouter()
router.register(r'patient', api_views.PatientViewSet)

urlpatterns = [
    path('latest/', api_views.latest_readings, name='latest_readings'),
    path('history/', api_views.history_readings, name='history_readings'),
    path('', include(router.urls)),
]
