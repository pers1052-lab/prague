// 여행준비: 탭, 준비물 체크리스트(로그인 시 계정에, 아니면 이 브라우저에 저장), 경비 계산기.
(() => {
  const tabs = document.querySelector('.guide-tabs');
  const panels = [...document.querySelectorAll('.guide-panel')];
  const show = (id) => {
    if (!panels.some((p) => p.dataset.tab === id)) return;
    tabs.querySelectorAll('[data-tab]').forEach((c) => c.setAttribute('aria-selected', String(c.dataset.tab === id)));
    panels.forEach((p) => { p.hidden = p.dataset.tab !== id; });
  };
  tabs.addEventListener('click', (e) => {
    const chip = e.target.closest('[data-tab]');
    if (!chip) return;
    show(chip.dataset.tab);
    history.replaceState(null, '', '#' + chip.dataset.tab);
  });
  show(location.hash.slice(1) || 'info');

  // ---------- 체크리스트 ----------
  const status = document.querySelector('.checklist-status');
  const loggedIn = status && status.dataset.user === '1';
  const boxes = [...document.querySelectorAll('#checklist input[type=checkbox]')];
  const KEY = 'prague-checklist';
  const store = {
    get() { try { return JSON.parse(localStorage.getItem(KEY) || '[]'); } catch (e) { return []; } },
    set(v) { try { localStorage.setItem(KEY, JSON.stringify(v)); } catch (e) { /* private mode */ } },
  };
  const count = () => {
    const el = document.querySelector('.checklist-count');
    if (el) el.textContent = ' ' + window.T('{a} / {b} 준비 완료', { a: boxes.filter((b) => b.checked).length, b: boxes.length });
  };
  if (!loggedIn) { const saved = new Set(store.get()); boxes.forEach((b) => { b.checked = saved.has(b.value); }); }
  const save = (box) => {
    if (!loggedIn) { store.set(boxes.filter((b) => b.checked).map((b) => b.value)); return; }
    fetch('/guide/checklist', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ item: box.value, checked: box.checked }),
    }).then((r) => { if (!r.ok) throw new Error(r.status); })
      .catch(() => { box.checked = !box.checked; count(); alert(window.T('저장하지 못했어요. 잠시 후 다시 시도해주세요.')); });
  };
  boxes.forEach((b) => b.addEventListener('change', () => { save(b); count(); }));
  const reset = document.querySelector('.checklist-reset');
  if (reset) reset.addEventListener('click', () => {
    const was = boxes.filter((b) => b.checked);
    if (!was.length) return;
    was.forEach((b) => { b.checked = false; save(b); });
    count();
    // 13 삭제 되돌리기: 잠깐 동안 '되돌리기'로 바로 살리기
    const M = window.Motion;
    if (M && M.on('13')) {
      M.undoToast(window.T('{n}개 항목을 해제했어요.', { n: was.length }), () => { was.forEach((b) => { b.checked = true; save(b); }); count(); });
    }
  });
  count();

  // 11 드래그 비켜주기: 묶음 안에서 순서 바꾸기 (순서는 이 브라우저에 저장)
  const ORDER = 'prague-checklist-order';
  const groups = [...document.querySelectorAll('#checklist .checklist-group')];
  const setup = () => {
    const M = window.Motion;
    if (!M || !M.on('11')) return;
    let order = {};
    try { order = JSON.parse(localStorage.getItem(ORDER) || '{}'); } catch (e) { order = {}; }
    groups.forEach((g, gi) => {
      const items = [...g.querySelectorAll('.check-item')];
      items.forEach((it) => it.classList.add('m-sort-item'));
      const want = order[gi];
      if (Array.isArray(want)) {
        const byId = new Map(items.map((it) => [it.querySelector('input').value, it]));
        want.forEach((id) => { const it = byId.get(id); if (it) g.append(it); });
        items.filter((it) => !want.includes(it.querySelector('input').value)).forEach((it) => g.append(it));
      }
      M.sortable(g, (list) => {
        order[gi] = list.map((it) => it.querySelector('input').value);
        try { localStorage.setItem(ORDER, JSON.stringify(order)); } catch (e) { /* private mode */ }
      });
    });
  };
  if (window.Motion) setup(); else addEventListener('DOMContentLoaded', setup);
  document.addEventListener('motionchange', setup);

  // ---------- 경비 계산기 ----------
  const form = document.querySelector('.budget-form');
  const out = document.querySelector('.budget-result');
  const C = JSON.parse(document.getElementById('cost-data').textContent);
  const kc = (n) => Math.round(n).toLocaleString('ko-KR') + ' Kč';
  const won = (n) => (Math.round((n * C.krw_per_czk) / 10000) * 10000).toLocaleString('ko-KR') + window.T('원');
  let prev = [];
  const calc = () => {
    const v = (n) => Math.max(0, parseInt(form.elements[n].value, 10) || 0);
    const adults = Math.max(1, v('adults')), kids = v('kids'), little = v('little'), days = Math.max(1, v('days'));
    const level = form.elements.level.value;
    const nights = Math.max(0, days - 1);
    const rows = [];
    rows.push([window.T('숙소 ({n}박)', { n: nights }), C.hotel[level] * nights]);
    rows.push([window.T('식비'), C.meal[level] * days * (adults + (kids + little) * C.kid_meal_ratio)]);
    const transit = adults * (Math.floor(days / 3) * C.transit_72h + (days % 3) * C.transit_24h);
    rows.push([window.T('대중교통 (어른만, 아이 무료)'), transit]);
    let entry = 0; let entryAdult = 0;
    const add = (key, littlePays) => {
      if (!form.elements[key].checked) return;
      entry += adults * C[key].adult + kids * C[key].kid + (littlePays ? little * C[key].kid : 0);
      entryAdult += C[key].adult;
    };
    add('castle', false); add('zoo', true); add('cruise', true); add('aquapalace', true);
    rows.push([window.T('입장료'), entry]);
    const total = rows.reduce((s, r) => s + r[1], 0);
    out.textContent = '';
    const table = document.createElement('table'); table.className = 'budget-table';
    // 03 숫자 카운트: 바뀐 금액은 이전 값에서 새 값으로 굴러가요
    const M = window.Motion;
    const cell = (tr, n, i, f) => {
      const td = tr.insertCell();
      if (M && M.on('03') && prev[i] != null) M.count(td, n, { from: prev[i], format: f, duration: 500 });
      else td.textContent = f(n);
    };
    const now = [];
    rows.forEach(([label, n], i) => {
      const tr = table.insertRow(); tr.insertCell().textContent = label;
      cell(tr, n, i, kc); cell(tr, n, i, (x) => '≈ ' + won(x)); now[i] = n;
    });
    const tr = table.insertRow(); tr.className = 'total';
    tr.insertCell().textContent = window.T('합계 (항공권 제외)');
    cell(tr, total, rows.length, kc); cell(tr, total, rows.length, (x) => '≈ ' + won(x)); now[rows.length] = total;
    prev = now;
    out.append(table);
    // Visitor pass vs. paying separately, per adult
    const passDays = days >= 3 ? 72 : 48;
    const pass = passDays === 72 ? C.pass72 : C.pass48;
    const separate = entryAdult + (passDays === 72 ? C.transit_72h : 2 * C.transit_24h);
    const p = document.createElement('p'); p.className = 'budget-pass';
    p.textContent = window.T('🎫 비지터 패스 {h}시간권은 어른 1명 {pass}예요. 고른 곳 입장료와 교통권을 따로 사면 {sep}라서, ', { h: passDays, pass: kc(pass), sep: kc(separate) })
      + (pass < separate ? window.T('패스가 더 이득이에요.') : window.T('따로 사는 편이 더 싸요. 박물관을 많이 갈 때만 패스를 고려해 보세요.'));
    out.append(p);
  };
  form.addEventListener('input', calc);
  form.addEventListener('change', calc);
  calc();
})();
