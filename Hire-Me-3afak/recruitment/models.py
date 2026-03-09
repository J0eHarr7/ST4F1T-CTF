from django.db import models
from django.contrib.auth.models import User
from accounts.models import HRProfile

class JobOffer(models.Model):
    hr_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='job_offers')
    company = models.CharField(max_length=100, blank=True)  # Make blank=True to auto-populate
    title = models.CharField(max_length=200)
    description = models.TextField()
    location = models.CharField(max_length=100)
    salary_range = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return f"{self.title} at {self.company}"
    
    def save(self, *args, **kwargs):
        # Auto-populate company from HR profile
        if not self.company and hasattr(self.hr_user, 'hr_profile'):
            self.company = self.hr_user.hr_profile.company
        super().save(*args, **kwargs)
    
    class Meta:
        ordering = ['-created_at']

class Candidate(models.Model):
    offer = models.ForeignKey(JobOffer, on_delete=models.CASCADE, related_name='candidates')
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    resume = models.FileField(upload_to='resumes/')
    cover_letter = models.TextField(blank=True)
    applied_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending Review'),
            ('reviewed', 'Reviewed'),
            ('interview', 'Interview Scheduled'),
            ('accepted', 'Accepted'),
            ('rejected', 'Rejected'),
        ],
        default='pending'
    )
    
    def __str__(self):
        return f"{self.first_name} {self.last_name} - {self.offer.title}"
    
    class Meta:
        ordering = ['-applied_at']