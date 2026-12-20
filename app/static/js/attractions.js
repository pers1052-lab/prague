// 추천관광지: 유적지·촬영지·명소·쇼핑·행사·축제 탭과 행사 월 선택.
// #heritage 같은 주소로 탭을, #event-… / #place-… 주소로 카드를 바로 열 수 있어요.
(() => {
  const bar = document.querySelector('.product-filter');
  if (!bar) return;
  const show = (f) => {
    bar.querySelectorAll('[data-filter]').forEach((c) => c.setAttribute('aria-selected', String(c.dataset.filter === f)));
    document.querySelectorAll('.attraction-group').forEach((sec) => { sec.hidden = f !== 'all' && sec.dataset.category !== f; });
  };

  // 행사 월 선택: 처음에는 이번 달(행사가 없으면 전체)
  const months = document.querySelector('.month-filter');
  const cards = [...document.querySelectorAll('.event-card')];
  const empty = document.querySelector('.month-empty');
  const setMonth = (m) => {
    if (!months) return;
    months.querySelectorAll('[data-month]').forEach((c) => c.setAttribute('aria-selected', String(c.dataset.month === String(m))));
    let shown = 0;
    cards.forEach((card) => {
      const on = m === 'all' || card.dataset.months.split(' ').includes(String(m));
      card.hidden = !on;
      if (on) shown += 1;
    });
    if (empty) empty.hidden = shown > 0;
    // keep the chosen month visible in the (sideways-scrolling) strip on phones, without moving the page
    const chip = months.querySelector(`[data-month="${m}"]`);
    if (chip && months.scrollWidth > months.clientWidth) {
      months.scrollLeft = chip.offsetLeft - months.offsetLeft - (months.clientWidth - chip.offsetWidth) / 2;
    }
  };
  if (months) {
    const now = months.dataset.current;
    setMonth(cards.some((c) => c.dataset.months.split(' ').includes(now)) ? now : 'all');
    months.addEventListener('click', (e) => {
      const chip = e.target.closest('[data-month]');
      if (chip) setMonth(chip.dataset.month);
    });
  }

  bar.addEventListener('click', (e) => {
    const chip = e.target.closest('[data-filter]');
    if (!chip) return;
    show(chip.dataset.filter);
    history.replaceState(null, '', chip.dataset.filter === 'all' ? location.pathname : '#' + chip.dataset.filter);
  });

  // 배너·배지·장소 링크: 숨은 탭이나 다른 달에 있는 카드면 먼저 보이게 한 뒤 이동
  const reveal = (id) => {
    const target = document.getElementById(id);
    if (!target || !target.matches('.attraction-card')) return false;
    const sec = target.closest('.attraction-group');
    if (sec && sec.hidden) show(sec.dataset.category);
    if (target.hidden) setMonth('all');
    target.scrollIntoView({ behavior: 'smooth', block: 'start' });
    target.classList.remove('flash');
    void target.offsetWidth; // restart the highlight animation
    target.classList.add('flash');
    return true;
  };
  document.addEventListener('click', (e) => {
    const link = e.target.closest('a[href^="#event-"], a[href^="#place-"]');
    if (link && reveal(link.getAttribute('href').slice(1))) {
      e.preventDefault();
      history.replaceState(null, '', link.getAttribute('href'));
    }
  });

  const fromHash = location.hash.slice(1);
  if (bar.querySelector(`[data-filter="${CSS.escape(fromHash)}"]`)) show(fromHash);
  else if (fromHash) reveal(fromHash);
})();
