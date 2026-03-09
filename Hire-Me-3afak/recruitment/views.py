from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
import json
from .models import JobOffer, Candidate
from .forms import JobOfferForm, CandidateApplicationForm

def public_dashboard(request):
    """Public view showing all active job offers with company names only"""
    offers = JobOffer.objects.filter(is_active=True).select_related('hr_user__hr_profile')
    
    # Group offers by company
    companies = {}
    for offer in offers:
        company = offer.company
        if company not in companies:
            companies[company] = []
        companies[company].append(offer)
    
    context = {
        'companies': companies,
    }
    return render(request, 'recruitment/public_dashboard.html', context)

@login_required
def hr_dashboard(request):
    """HR dashboard showing their offers and applications"""
    if not hasattr(request.user, 'hr_profile'):
        messages.error(request, 'You are not authorized as HR.')
        return redirect('recruitment:public_dashboard')
    
    offers = JobOffer.objects.filter(hr_user=request.user)
    
    # Calculate total applications
    total_applications = 0
    for offer in offers:
        total_applications += offer.candidates.count()
    
    # Check if the logged-in user is Imane Boukhait for the flag
    is_imane = request.user.username == 'imane_boukhait'
    
    context = {
        'offers': offers,
        'company': request.user.hr_profile.company,
        'total_applications': total_applications,
        'is_imane': is_imane,
    }
    return render(request, 'recruitment/hr_dashboard.html', context)

@login_required
def upload_offer(request):
    """Upload a new job offer"""
    if not hasattr(request.user, 'hr_profile'):
        messages.error(request, 'You are not authorized as HR.')
        return redirect('recruitment:public_dashboard')
    
    if request.method == 'POST':
        form = JobOfferForm(request.POST)
        if form.is_valid():
            offer = form.save(commit=False)
            offer.hr_user = request.user
            if hasattr(request.user, 'hr_profile'):
                offer.company = request.user.hr_profile.company
            offer.save()
            messages.success(request, '✅ Job offer uploaded successfully!')
            return redirect('recruitment:hr_dashboard')
    else:
        form = JobOfferForm()
    
    return render(request, 'recruitment/upload_offer.html', {'form': form})

@login_required
def offer_applications(request, offer_id):
    """View applications for a specific offer"""
    if not hasattr(request.user, 'hr_profile'):
        messages.error(request, 'You are not authorized as HR.')
        return redirect('recruitment:public_dashboard')
    
    offer = get_object_or_404(JobOffer, id=offer_id, hr_user=request.user)
    candidates = offer.candidates.all()
    
    context = {
        'offer': offer,
        'candidates': candidates,
    }
    return render(request, 'recruitment/offer_applications.html', context)

def apply_to_offer(request, offer_id):
    """Public view for candidates to apply to an offer"""
    offer = get_object_or_404(JobOffer, id=offer_id, is_active=True)
    
    if request.method == 'POST':
        form = CandidateApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            candidate = form.save(commit=False)
            candidate.offer = offer
            candidate.save()
            messages.success(request, '✅ Your application has been submitted successfully!')
            return redirect('recruitment:public_dashboard')
    else:
        form = CandidateApplicationForm()
    
    return render(request, 'recruitment/apply_to_offer.html', {
        'form': form,
        'offer': offer
    })

@login_required
@require_POST
def update_candidate_status(request, candidate_id):
    """API endpoint to update candidate status"""
    if not hasattr(request.user, 'hr_profile'):
        return JsonResponse({'success': False, 'error': 'Unauthorized'}, status=403)
    
    try:
        data = json.loads(request.body)
        candidate = get_object_or_404(Candidate, id=candidate_id)
        
        # Verify that the candidate's offer belongs to this HR
        if candidate.offer.hr_user != request.user:
            return JsonResponse({'success': False, 'error': 'Unauthorized'}, status=403)
        
        candidate.status = data.get('status', candidate.status)
        candidate.save()
        
        return JsonResponse({'success': True})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)