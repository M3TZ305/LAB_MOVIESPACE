// Browsers also hide a document during ordinary navigation. Give the next
// MovieSpace page ten seconds to claim the session before honoring a close.
(() => {
  const prefix = 'moviespace.tab.';
  const key = prefix + crypto.randomUUID();
  const staleAfter = 30 * 60 * 1000;
  let timer;
  const cookie = (name, value, age = '') => {
    document.cookie = name + '=' + value + '; Path=/; SameSite=Lax' + age +
      (location.protocol === 'https:' ? '; Secure' : '');
  };
  const touch = () => localStorage.setItem(key, String(Date.now()));

  function enter() {
    touch();
    cookie('moviespace_closed', '', '; Max-Age=0');
    cookie('moviespace_navigating', '', '; Max-Age=0');
    clearInterval(timer);
    timer = setInterval(touch, 60000);
  }

  addEventListener('pageshow', event => { if (event.persisted) location.reload(); });
  try { enter(); } catch { return; } // Server-side expiry still applies if storage is disabled.
  addEventListener('pagehide', () => {
    clearInterval(timer);
    localStorage.removeItem(key);
    const now = Date.now();
    let otherTabOpen = false;
    for (const tab of Object.keys(localStorage).filter(id => id.startsWith(prefix))) {
      if (now - Number(localStorage.getItem(tab)) < staleAfter) otherTabOpen = true;
      else localStorage.removeItem(tab);
    }
    if (!otherTabOpen) {
      cookie('moviespace_closed', '1');
      cookie('moviespace_navigating', '1', '; Max-Age=10');
    }
  });
})();
