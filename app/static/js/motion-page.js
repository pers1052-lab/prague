// 화면 움직임 설정 화면: 켜고 끄기, 묶음 설정, 관리자 기본값 저장, 그리고 13가지 예시.
(() => {
  const M = window.Motion;
  if (!M) return;
  const toggles = [...document.querySelectorAll('[data-toggle]')];
  const status = document.querySelector('.motion-status');

  const render = () => {
    const on = M.current();
    toggles.forEach((t) => {
      t.checked = on.includes(t.dataset.toggle);
      t.closest('.motion-item').classList.toggle('off', !t.checked);
    });
    const own = M.saved();
    const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
    status.textContent = own ? status.dataset.msgOwn : reduce ? status.dataset.msgReduce : status.dataset.msgSite;
  };
  toggles.forEach((t) => t.addEventListener('change', () => {
    M.save(toggles.filter((x) => x.checked).map((x) => x.dataset.toggle));
    render();
    if (t.checked) replay(t.closest('.motion-item').querySelector('.motion-demo'));
  }));
  document.querySelectorAll('[data-preset]').forEach((b) => b.addEventListener('click', () => {
    const p = b.dataset.preset;
    if (p === 'default') M.reset(); else M.save(p === 'all' ? M.IDS.slice() : []);
    render();
  }));
  const saveDefault = document.querySelector('[data-save-default]');
  if (saveDefault) saveDefault.addEventListener('click', () => {
    fetch('/motion/default', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ on: M.current() }) })
      .then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then((d) => { window.MOTION_DEFAULT = d.on; alert(window.T('사이트 기본값으로 저장했어요. 따로 고르지 않은 방문자에게 이 설정이 적용돼요.')); })
      .catch(() => alert(window.T('저장하지 못했어요. 잠시 후 다시 시도해주세요.')));
  });

  // ---------- 예시 ----------
  const kc = (n) => Math.round(n).toLocaleString('ko-KR');
  const replay = (demo) => {
    if (!demo) return;
    const kind = demo.dataset.demo;
    if (kind === 'count') demo.querySelectorAll('[data-demo-count]').forEach((el) => M.count(el, +el.dataset.demoCount, { from: 0, format: kc, duration: 900 }));
    if (kind === 'reveal') {
      demo.querySelectorAll('.motion-demo-card').forEach((c, i) => {
        if (!M.on('04')) return;
        c.animate([{ opacity: 0, transform: 'translateY(18px)' }, { opacity: 1, transform: 'none' }], { duration: 500, delay: i * 80, easing: 'cubic-bezier(.2,.8,.2,1)', fill: 'backwards' });
      });
    }
  };
  document.querySelectorAll('[data-replay]').forEach((b) => b.addEventListener('click', () => replay(b.closest('.motion-demo'))));

  // 02 탭 밑줄: 예시 메뉴 누르면 선택 바뀜
  document.querySelectorAll('.motion-tabs-nav').forEach((nav) => nav.addEventListener('click', (e) => {
    const a = e.target.closest('a'); if (!a) return;
    nav.querySelectorAll('a').forEach((x) => x.classList.toggle('active', x === a));
  }));

  // 07 아이콘 변신
  document.querySelectorAll('.m-burger').forEach((b) => b.addEventListener('click', () => b.setAttribute('aria-expanded', String(b.getAttribute('aria-expanded') !== 'true'))));

  // 09 넘김 방향 · 10 정렬 이동: 탭 (움직임은 motion.js가 붙여요)
  document.querySelectorAll('.motion-demo .motion-tabs').forEach((tabs) => tabs.addEventListener('click', (e) => {
    const tab = e.target.closest('[role=tab]'); if (!tab) return;
    tabs.querySelectorAll('[role=tab]').forEach((t) => t.setAttribute('aria-selected', String(t === tab)));
    const demo = tabs.closest('.motion-demo');
    if (tab.dataset.panel != null) demo.querySelectorAll('.motion-panel').forEach((p) => { p.hidden = p.dataset.panel !== tab.dataset.panel; });
    if (tab.dataset.filter) demo.querySelectorAll('.m-flip').forEach((c) => { c.hidden = tab.dataset.filter !== 'all' && !c.classList.contains(tab.dataset.filter); });
  }));

  // 11 드래그 비켜주기
  document.querySelectorAll('.motion-sort').forEach((g) => M.sortable(g));

  // 12 중간에 되돌리기
  document.querySelectorAll('[data-slide]').forEach((b) => b.addEventListener('click', () => {
    b.closest('.motion-demo').querySelector('.motion-slide-panel').classList.toggle('open');
  }));

  // 13 삭제 되돌리기
  document.querySelectorAll('.motion-undo-list').forEach((list) => { const all = [...list.children]; list.addEventListener('click', (e) => {
    const b = e.target.closest('button'); if (!b) return;
    const li = b.closest('li'); const next = li.nextSibling;
    li.remove();
    if (M.on('13')) M.undoToast(window.T('항목 1개를 삭제했어요.'), () => list.insertBefore(li, next && next.parentNode === list ? next : null));
    // 효과가 꺼져 있으면 지운 항목은 그대로 사라져요. 예시가 다 비면 다시 채워 둬요.
    if (!list.children.length) setTimeout(() => list.append(...all), 1200);
  }); });

  render();
  document.addEventListener('motionchange', render);
})();
