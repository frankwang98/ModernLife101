// Read preference before stylesheet paint, then keep every page in sync.
(() => {
  const key = 'modernlife-theme';
  const legacyKey = 'modernlife-topic-theme';
  const modes = ['system', 'light', 'dark'];
  const root = document.documentElement;
  const media = matchMedia('(prefers-color-scheme: dark)');
  const en = root.lang === 'en';
  const labels = en ? {system:'◐ System',light:'☀ Light',dark:'☾ Dark'}
    : {system:'◐ 系统',light:'☀ 白天',dark:'☾ 黑夜'};
  let selected = 'system';
  let button;
  const valid = value => modes.includes(value);
  function read() {
    try {
      const current = localStorage.getItem(key);
      const legacy = localStorage.getItem(legacyKey);
      selected = valid(current) ? current : valid(legacy) ? legacy : 'system';
      // Migrate previous topic-only settings without changing their value.
      if (!valid(current) && valid(legacy)) localStorage.setItem(key, legacy);
    } catch {}
  }
  function render() {
    root.dataset.theme = selected;
    const dark = selected === 'dark' || (selected === 'system' && media.matches);
    document.querySelector('meta[name="theme-color"]')?.setAttribute('content', dark ? '#151d19' : '#f5f3eb');
    if (!button) return;
    const next = modes[(modes.indexOf(selected) + 1) % modes.length];
    button.textContent = labels[selected];
    button.setAttribute('aria-label', en ? `Theme: ${labels[selected].slice(2)}. Switch to ${labels[next].slice(2)}` :
      `主题：${labels[selected].slice(2)}。切换至${labels[next].slice(2)}`);
    button.title = en ? 'Switch appearance (system, light, dark)' : '切换外观（系统、白天、黑夜）';
  }
  read();
  render();
  document.addEventListener('DOMContentLoaded', () => {
    button = document.getElementById('theme-toggle');
    if (!button) return;
    button.hidden = false;
    render();
    button.addEventListener('click', () => {
      selected = modes[(modes.indexOf(selected) + 1) % modes.length];
      try { localStorage.setItem(key, selected); } catch {}
      render();
    });
  });
  media.addEventListener('change', render);
  addEventListener('pageshow', () => { read(); render(); });
  addEventListener('storage', event => {
    if (event.key === key || event.key === legacyKey || event.key === null) { read(); render(); }
  });
})();
