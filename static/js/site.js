// Keep upload feedback local; all validation and data changes happen in Django.
document.querySelectorAll('input[type="file"]').forEach(input => {
  if (input.closest('.create-layout')) return;
  input.addEventListener('change', () => {
    let note = input.parentElement.querySelector('.upload-feedback');
    if (!note) { note = document.createElement('p'); note.className = 'help upload-feedback'; note.setAttribute('aria-live', 'polite'); input.after(note); }
    note.textContent = input.files.length ? `Selected: ${input.files[0].name}` : '';
  });
});
