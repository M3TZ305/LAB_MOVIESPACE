// Keep upload feedback local; all validation and data changes happen in Django.
document.querySelectorAll('input[type="file"]').forEach(input => {
  if (input.closest('.create-layout')) return;
  input.addEventListener('change', () => {
    let note = input.parentElement.querySelector('.upload-feedback');
    if (!note) { note = document.createElement('p'); note.className = 'help upload-feedback'; note.setAttribute('aria-live', 'polite'); input.after(note); }
    note.textContent = input.files.length ? `Selected: ${input.files[0].name}` : '';
  });
});

document.querySelector('.error-summary')?.focus();

const filterToggle = document.querySelector('.filter-toggle');
if (filterToggle) {
  const form = filterToggle.form;
  const options = Array.from(form.querySelectorAll('.filter-option'));
  const mobile = window.matchMedia('(max-width: 720px)');
  const applied = options.map(option => option.querySelector('option[selected]'))
                         .filter(choice => choice?.value)
                         .map(choice => choice.label);
  const summary = form.querySelector('.filter-summary');
  const reset = form.querySelector('.archive-reset');
  const search = form.querySelector('input[type=search]');
  const hasApplied = Boolean(search.defaultValue || applied.length);
  summary.textContent = applied.join(' · ');
  let expanded = false;

  const render = () => {
    filterToggle.hidden = !mobile.matches;
    filterToggle.setAttribute('aria-expanded', String(expanded));
    summary.hidden = !mobile.matches || !applied.length || expanded;
    options.forEach(option => { option.hidden = mobile.matches && !expanded; });
    const hasDraft = search.value || options.some(option => option.querySelector('select').value);
    reset.hidden = mobile.matches && !hasApplied && !hasDraft;
  };
  filterToggle.addEventListener('click', () => { expanded = !expanded; render(); });
  form.addEventListener('input', render);
  form.addEventListener('change', render);
  mobile.addEventListener('change', render);
  window.addEventListener('pageshow', render);
  render();
}
