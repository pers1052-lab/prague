// 추천관광지: 유적지·촬영지·명소·쇼핑 탭. #heritage 같은 주소로 바로 열 수 있어요.
(() => {
  const bar = document.querySelector('.product-filter');
  if (!bar) return;
  const show = (f) => {
    bar.querySelectorAll('[data-filter]').forEach((c) => c.setAttribute('aria-selected', String(c.dataset.filter === f)));
    document.querySelectorAll('.attraction-group').forEach((sec) => { sec.hidden = f !== 'all' && sec.dataset.category !== f; });
  };
  bar.addEventListener('click', (e) => {
    const chip = e.target.closest('[data-filter]');
    if (!chip) return;
    show(chip.dataset.filter);
    history.replaceState(null, '', chip.dataset.filter === 'all' ? location.pathname : '#' + chip.dataset.filter);
  });
  const fromHash = location.hash.slice(1);
  if (bar.querySelector(`[data-filter="${CSS.escape(fromHash)}"]`)) show(fromHash);
})();
