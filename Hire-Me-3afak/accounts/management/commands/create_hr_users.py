from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from accounts.models import HRProfile

class Command(BaseCommand):
    help = 'Create HR users with specified credentials'
    
    def handle(self, *args, **kwargs):
        hr_users = [
            {'username': 'imane_boukhait', 'password': '08my11space', 'company': 'Capgemini'},
            {'username': 'meriem_bendaoud', 'password': '1hatespace', 'company': 'Atos'},
            {'username': 'salma_hmoucha', 'password': 'zineb2008', 'company': 'Formind'},
            {'username': 'rajae_elabbadi', 'password': '!luvjoe', 'company': 'Ineos'},
            {'username': 'meryem_fouzair', 'password': 'iheatnour4ever582007', 'company': 'HPS'},
            {'username': 'joe_harry', 'password': 'joe_harry', 'company': 'ST4F1T'},
        ]
        
        for hr in hr_users:
            # Create or get user
            user, created = User.objects.get_or_create(
                username=hr['username'],
                defaults={
                    'email': f"{hr['username']}@example.com",
                    'is_staff': True,
                }
            )
            
            # Set password
            user.set_password(hr['password'])
            user.save()
            
            # Create or update HR profile
            profile, profile_created = HRProfile.objects.get_or_create(
                user=user,
                defaults={'company': hr['company']}
            )
            
            if not profile_created:
                profile.company = hr['company']
                profile.save()
            
            if created:
                self.stdout.write(
                    self.style.SUCCESS(f'✅ Created HR user: {hr["username"]} ({hr["company"]})')
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f'🔄 Updated HR user: {hr["username"]} ({hr["company"]})')
                )
        
        self.stdout.write(self.style.SUCCESS('\n🎉 All HR users have been created/updated successfully!'))