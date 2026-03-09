// Main JavaScript file for Recruitment Platform

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function(tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    
    // Initialize popovers
    var popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    var popoverList = popoverTriggerList.map(function(popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });
    
    // Auto-hide alerts after 5 seconds
    setTimeout(function() {
        var alerts = document.querySelectorAll('.alert:not(.alert-permanent)');
        alerts.forEach(function(alert) {
            var bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        });
    }, 5000);
    
    // Add fade-in animation to cards
    var cards = document.querySelectorAll('.card');
    cards.forEach(function(card, index) {
        card.style.animationDelay = (index * 0.1) + 's';
        card.classList.add('fade-in');
    });
    
    // File input enhancement
    var fileInputs = document.querySelectorAll('input[type="file"]');
    fileInputs.forEach(function(input) {
        input.addEventListener('change', function(e) {
            var fileName = e.target.files[0]?.name;
            var label = this.nextElementSibling;
            if (label && label.classList.contains('custom-file-label')) {
                label.textContent = fileName || 'Choose file';
            }
        });
    });
    
    // Character counter for textareas
    var textareas = document.querySelectorAll('textarea[maxlength]');
    textareas.forEach(function(textarea) {
        var counter = document.createElement('small');
        counter.classList.add('text-muted', 'float-end');
        textarea.parentNode.appendChild(counter);
        
        function updateCounter() {
            var remaining = textarea.maxLength - textarea.value.length;
            counter.textContent = remaining + ' characters remaining';
            if (remaining < 50) {
                counter.classList.add('text-warning');
            } else {
                counter.classList.remove('text-warning');
            }
            if (remaining < 10) {
                counter.classList.remove('text-warning');
                counter.classList.add('text-danger');
            } else {
                counter.classList.remove('text-danger');
            }
        }
        
        textarea.addEventListener('input', updateCounter);
        updateCounter();
    });
    
    // Smooth scroll for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            document.querySelector(this.getAttribute('href')).scrollIntoView({
                behavior: 'smooth'
            });
        });
    });
});

// Form validation enhancement
(function() {
    'use strict';
    
    window.addEventListener('load', function() {
        var forms = document.getElementsByClassName('needs-validation');
        Array.prototype.filter.call(forms, function(form) {
            form.addEventListener('submit', function(event) {
                if (form.checkValidity() === false) {
                    event.preventDefault();
                    event.stopPropagation();
                }
                form.classList.add('was-validated');
            }, false);
        });
    }, false);
})();

// AJAX function for updating candidate status
function updateCandidateStatus(candidateId, status) {
    fetch(`/api/candidates/${candidateId}/status/`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken')
        },
        body: JSON.stringify({ status: status })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showNotification('Status updated successfully!', 'success');
        } else {
            showNotification('Error updating status', 'error');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        showNotification('An error occurred', 'error');
    });
}

// Get CSRF token from cookies
function getCookie(name) {
    var cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        var cookies = document.cookie.split(';');
        for (var i = 0; i < cookies.length; i++) {
            var cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

// Show notification
function showNotification(message, type) {
    // You can replace this with a toast notification system
    console.log(message, type);
}

// Export functionality for applications
function exportApplications(offerId) {
    window.location.href = `/recruitment/offers/${offerId}/export/`;
}

// Preview resume in modal
function previewResume(resumeUrl) {
    var modal = new bootstrap.Modal(document.getElementById('resumeModal'));
    var iframe = document.getElementById('resumeFrame');
    iframe.src = resumeUrl;
    modal.show();
}

// Search functionality
function searchJobs() {
    var input = document.getElementById('searchInput');
    var filter = input.value.toLowerCase();
    var cards = document.querySelectorAll('.job-card');
    
    cards.forEach(function(card) {
        var title = card.querySelector('.card-title')?.textContent.toLowerCase() || '';
        var company = card.querySelector('.company-name')?.textContent.toLowerCase() || '';
        var description = card.querySelector('.card-text')?.textContent.toLowerCase() || '';
        
        if (title.includes(filter) || company.includes(filter) || description.includes(filter)) {
            card.style.display = '';
        } else {
            card.style.display = 'none';
        }
    });
}

// Filter jobs by company
function filterByCompany(company) {
    var cards = document.querySelectorAll('.job-card');
    
    cards.forEach(function(card) {
        var cardCompany = card.querySelector('.company-name')?.textContent || '';
        if (company === 'all' || cardCompany.includes(company)) {
            card.style.display = '';
        } else {
            card.style.display = 'none';
        }
    });
}