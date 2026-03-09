from django.urls import path
from . import views

app_name = 'recruitment'

urlpatterns = [
    path('', views.public_dashboard, name='public_dashboard'),
    path('hr/dashboard/', views.hr_dashboard, name='hr_dashboard'),
    path('hr/upload/', views.upload_offer, name='upload_offer'),
    path('hr/offers/<int:offer_id>/applications/', views.offer_applications, name='offer_applications'),
    path('offers/<int:offer_id>/apply/', views.apply_to_offer, name='apply_to_offer'),
    path('api/candidates/<int:candidate_id>/status/', views.update_candidate_status, name='update_candidate_status'),
]