from django.db.models.signals import post_save
from django.contrib.auth.models import User
from django.dispatch import receiver
from .models import HRProfile

@receiver(post_save, sender=User)
def create_hr_profile(sender, instance, created, **kwargs):
    if created:
        HRProfile.objects.get_or_create(user=instance)

@receiver(post_save, sender=User)
def save_hr_profile(sender, instance, **kwargs):
    if hasattr(instance, 'hr_profile'):
        instance.hr_profile.save()