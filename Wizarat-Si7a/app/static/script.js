// Set current date in topbar
const dateEl = document.getElementById('current-date');
if (dateEl) {
  const now = new Date();
  const opts = { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' };
  dateEl.textContent = now.toLocaleDateString('fr-MA', opts);
}

// Highlight active nav link
document.querySelectorAll('nav a').forEach(link => {
  if (link.href === window.location.href) link.classList.add('active');
});

// Drop zone upload behavior
const dropZone = document.getElementById('drop-zone');
const fileInput = document.getElementById('file-input');
const selectedFile = document.getElementById('selected-file');
const selectedFileName = document.getElementById('selected-file-name');

if (dropZone && fileInput) {
  dropZone.addEventListener('click', () => fileInput.click());

  dropZone.addEventListener('dragover', e => {
    e.preventDefault();
    dropZone.classList.add('dragover');
  });

  dropZone.addEventListener('dragleave', () => dropZone.classList.remove('dragover'));

  dropZone.addEventListener('drop', e => {
    e.preventDefault();
    dropZone.classList.remove('dragover');
    const file = e.dataTransfer.files[0];
    if (file) handleFile(file);
  });

  fileInput.addEventListener('change', () => {
    if (fileInput.files[0]) handleFile(fileInput.files[0]);
  });
}

function handleFile(file) {
  if (selectedFile && selectedFileName) {
    selectedFileName.textContent = file.name + ' (' + (file.size / 1024).toFixed(1) + ' KB)';
    selectedFile.style.display = 'flex';
  }
}

// Animate progress bars on campaigns page
document.querySelectorAll('.progress-fill').forEach(bar => {
  const target = bar.getAttribute('data-width');
  setTimeout(() => { bar.style.width = target + '%'; }, 300);
});

// Appointment form submission feedback
const appointmentForm = document.getElementById('appointment-form');
if (appointmentForm) {
  appointmentForm.addEventListener('submit', function(e) {
    const btn = this.querySelector('.btn-submit');
    btn.textContent = '⏳ Envoi en cours...';
    btn.disabled = true;
  });
}