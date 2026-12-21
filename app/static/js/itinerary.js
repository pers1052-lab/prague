// 추천일정: 코스 탭, 출발일을 고르면 날짜 표시와 그 기간에 열리는 행사 안내.
(() => {
  const tabs = document.querySelector('.course-tabs');
  const courses = [...document.querySelectorAll('.course')];
  const input = document.getElementById('trip-start');
  const box = document.querySelector('.trip-events');
  const events = JSON.parse(document.getElementById('events-data').textContent || '[]');
  let current = courses[0];

  const pad = (n) => String(n).padStart(2, '0');
  const iso = (d) => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
  const label = (d) => (window.LANG === 'ko' ? `${d.getMonth() + 1}/${d.getDate()}` : `${d.getDate()}/${d.getMonth() + 1}`);

  const update = () => {
    const days = current ? +current.dataset.days : 0;
    const startTxt = input.value;
    current.querySelectorAll('.day-date').forEach((el, i) => {
      if (!startTxt) { el.textContent = ''; return; }
      const d = new Date(startTxt + 'T00:00'); d.setDate(d.getDate() + i);
      el.textContent = label(d);
    });
    box.textContent = '';
    if (!startTxt) return;
    const start = new Date(startTxt + 'T00:00');
    const end = new Date(start); end.setDate(end.getDate() + days - 1);
    const s = iso(start), e = iso(end);
    const months = new Set(); for (const d = new Date(start); d <= end; d.setDate(d.getDate() + 1)) months.add(d.getMonth() + 1);
    const sure = events.filter((ev) => ev.start && ev.start <= e && ev.end >= s);
    const maybe = events.filter((ev) => !ev.start && ev.months.some((m) => months.has(m)));
    const p = document.createElement('p');
    p.className = 'small';
    p.textContent = window.T('{a} ~ {b} ({n}일)', { a: label(start), b: label(end), n: days });
    box.append(p);
    if (!sure.length && !maybe.length) {
      const q = document.createElement('p'); q.className = 'muted small';
      q.textContent = window.T('이 기간에는 등록된 행사가 없어요.'); box.append(q); return;
    }
    const list = document.createElement('ul'); list.className = 'trip-event-list';
    const add = (ev, note) => {
      const li = document.createElement('li'); const a = document.createElement('a');
      a.href = '/attractions#event-' + ev.id; a.textContent = ev.name; li.append(a);
      if (note) { const sm = document.createElement('span'); sm.className = 'muted small'; sm.textContent = ' · ' + note; li.append(sm); }
      list.append(li);
    };
    sure.forEach((ev) => add(ev, ''));
    maybe.forEach((ev) => add(ev, window.T('해마다 이맘때 열려요 (날짜 발표 전)')));
    box.append(list);
  };

  tabs.addEventListener('click', (ev) => {
    const chip = ev.target.closest('[data-course]');
    if (!chip) return;
    tabs.querySelectorAll('[data-course]').forEach((c) => c.setAttribute('aria-selected', String(c === chip)));
    courses.forEach((c) => { c.hidden = c.dataset.course !== chip.dataset.course; });
    current = courses.find((c) => !c.hidden);
    history.replaceState(null, '', '#' + chip.dataset.course);
    update();
  });
  input.addEventListener('change', update);
  const fromHash = tabs.querySelector(`[data-course="${CSS.escape(location.hash.slice(1))}"]`);
  if (fromHash) fromHash.click();
})();
