const castField = document.querySelector('.create-layout .field-cast');
if (castField) {
  const count = document.createElement('span');
  count.className = 'cast-selection-count';
  count.setAttribute('aria-live', 'polite');
  castField.querySelector('legend').append(count);
  const updateCount = () => {
    count.textContent = castField.querySelectorAll('input:checked').length + ' selected';
  };
  castField.addEventListener('change', updateCount);
  window.addEventListener('pageshow', updateCount);
  updateCount();
}
