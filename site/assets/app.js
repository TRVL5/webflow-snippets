(function () {
  // Кнопка копирования кода на страницах сниппетов
  document.querySelectorAll('[data-copy-target]').forEach((btn) => {
    const label = btn.textContent;
    btn.addEventListener('click', async () => {
      const target = document.getElementById(btn.getAttribute('data-copy-target'));
      if (!target) return;
      const text = target.textContent || '';
      try {
        await navigator.clipboard.writeText(text);
      } catch (_) {
        const ta = document.createElement('textarea');
        ta.value = text;
        ta.style.position = 'fixed';
        ta.style.opacity = '0';
        document.body.appendChild(ta);
        ta.select();
        document.execCommand('copy');
        ta.remove();
      }
      btn.textContent = 'Copied!';
      btn.classList.add('is-copied');
      setTimeout(() => {
        btn.textContent = label;
        btn.classList.remove('is-copied');
      }, 1800);
    });
  });

  // Поиск и фильтрация по категориям на главной
  const searchInput = document.getElementById('snippet-search');
  const cards = Array.from(document.querySelectorAll('[data-snippet-card]'));
  const chips = Array.from(document.querySelectorAll('[data-category-chip]'));
  const emptyBox = document.getElementById('empty-state');
  if (!cards.length) return;

  let activeCategory = 'all';

  function applyFilter() {
    const query = (searchInput ? searchInput.value : '').trim().toLowerCase();
    let visible = 0;
    cards.forEach((card) => {
      const cat = card.getAttribute('data-category') || '';
      const haystack = (card.getAttribute('data-search') || '').toLowerCase();
      const catMatch = activeCategory === 'all' || cat === activeCategory;
      const qMatch = !query || haystack.includes(query);
      const show = catMatch && qMatch;
      card.style.display = show ? '' : 'none';
      if (show) visible += 1;
    });
    if (emptyBox) {
      emptyBox.style.display = visible === 0 ? 'block' : 'none';
    }
  }

  chips.forEach((chip) => {
    chip.addEventListener('click', () => {
      activeCategory = chip.getAttribute('data-category-chip') || 'all';
      chips.forEach((c) => c.classList.toggle('is-active', c === chip));
      applyFilter();
    });
  });

  if (searchInput) {
    searchInput.addEventListener('input', applyFilter);
  }
})();
