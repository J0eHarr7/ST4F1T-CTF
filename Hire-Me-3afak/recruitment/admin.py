from django.contrib import admin
from .models import JobOffer, Candidate

@admin.register(JobOffer)
class JobOfferAdmin(admin.ModelAdmin):
    list_display = ['title', 'company', 'hr_user', 'created_at', 'is_active']
    list_filter = ['company', 'is_active', 'created_at']
    search_fields = ['title', 'company', 'description']

@admin.register(Candidate)
class CandidateAdmin(admin.ModelAdmin):
    list_display = ['first_name', 'last_name', 'email', 'offer', 'status', 'applied_at']
    list_filter = ['status', 'applied_at', 'offer__company']
    search_fields = ['first_name', 'last_name', 'email']