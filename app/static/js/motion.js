// 화면 움직임(모션) 13가지. 디자인은 그대로 두고 움직임만 바꿔요.
// 켜진 효과는 <html class="m01 m02 …"> 로 표시하고, /motion 화면에서 바꿀 수 있어요.
// 방문자 설정(localStorage)이 있으면 그것을, 없으면 사이트 기본값(관리자 설정)을 써요.
(() => {
  const IDS = ['01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13'];
  const KEY = 'prague-motion';
  const root = document.documentElement;
  const fine = matchMedia('(hover: hover) and (pointer: fine)').matches;

  const saved = () => { try { const v = JSON.parse(localStorage.getItem(KEY)); return Array.isArray(v) ? v : null; } catch (e) { return null; } };
  const M = window.Motion = {
    IDS,
    on: (id) => root.classList.contains('m' + id),
    saved,
    current: () => IDS.filter((id) => root.classList.contains('m' + id)),
    apply(list) { IDS.forEach((id) => root.classList.toggle('m' + id, list.includes(id))); document.dispatchEvent(new Event('motionchange')); },
    save(list) { try { localStorage.setItem(KEY, JSON.stringify(list)); } catch (e) { /* private mode */ } M.apply(list); },
    reset() { try { localStorage.removeItem(KEY); } catch (e) { /* private mode */ } M.apply(M.start()); },
    start() {
      const own = saved();
      if (own) return own;
      // 기기에서 '움직임 줄이기'를 켰다면 따로 고르기 전까지 모두 끄기
      if (matchMedia('(prefers-reduced-motion: reduce)').matches) return [];
      return window.MOTION_DEFAULT || [];
    },
  };

  // ---------- 03 숫자 카운트 ----------
  const fmt = (n) => Math.round(n).toLocaleString('ko-KR');
  M.count = (el, to, opts = {}) => {
    const format = opts.format || fmt;
    const from = opts.from != null ? opts.from : 0;
    if (!M.on('03') || from === to) { el.textContent = format(to); return; }
    const t0 = performance.now(); const dur = opts.duration || 700;
    cancelAnimationFrame(el._countRaf);
    const step = (t) => {
      const k = Math.min(1, (t - t0) / dur); const e = 1 - Math.pow(1 - k, 3);
      el.textContent = format(from + (to - from) * e);
      if (k < 1) el._countRaf = requestAnimationFrame(step);
    };
    el._countRaf = requestAnimationFrame(step);
  };
  const countIn = (scope) => {
    if (!M.on('03')) return;
    scope.querySelectorAll('.chip-count, [data-countup]').forEach((el) => {
      const n = parseInt(el.dataset.countupValue || el.textContent, 10);
      if (Number.isNaN(n)) return;
      el.dataset.countupValue = n;
      M.count(el, n, { duration: 600 + Math.min(n, 60) * 6 });
    });
  };
  M.countIn = countIn;

  // ---------- 04 카드 펼치기 ----------
  const CARDS = '.attraction-card, .dish-card, .course-day, .info-card, .checklist-group, article.service, .motion-demo-card';
  let io = null;
  M.revealIn = (scope) => {
    if (!M.on('04') || !('IntersectionObserver' in window)) return;
    io = io || new IntersectionObserver((entries) => entries.forEach((en) => {
      if (!en.isIntersecting) return;
      const el = en.target; io.unobserve(el);
      // 한 줄에 같이 들어온 카드는 조금씩 늦게
      const delay = Math.min(240, (el._revealOrder || 0) * 60);
      el.style.transitionDelay = delay + 'ms';
      el.classList.add('m-in');
      setTimeout(() => { el.style.transitionDelay = ''; el.classList.remove('m-reveal', 'm-in'); }, 700 + delay);
    }), { rootMargin: '0px 0px -8% 0px' });
    let order = 0; let lastTop = null;
    scope.querySelectorAll(CARDS).forEach((el) => {
      if (el.closest('[hidden]')) return;
      const top = Math.round(el.getBoundingClientRect().top);
      order = top === lastTop ? order + 1 : 0; lastTop = top;
      el._revealOrder = order;
      el.classList.remove('m-in'); el.classList.add('m-reveal');
      io.observe(el);
    });
  };

  // ---------- 02 탭 밑줄 ----------
  const underline = (nav) => {
    if (nav._bar) return;
    const bar = document.createElement('span'); bar.className = 'm-underline'; bar.setAttribute('aria-hidden', 'true');
    nav.append(bar); nav._bar = bar;
    const place = (a, instant) => {
      if (!a) { bar.style.opacity = '0'; return; }
      bar.classList.toggle('instant', !!instant);
      bar.style.opacity = '1';
      bar.style.width = a.offsetWidth + 'px';
      bar.style.transform = `translateX(${a.offsetLeft}px)`;
      bar.style.top = (a.offsetTop + a.offsetHeight - 2) + 'px';
    };
    const active = () => nav.querySelector('a.active, [aria-selected="true"]');
    nav._place = place; nav._active = active;
    place(active(), true);
    nav.addEventListener('pointerover', (e) => { const a = e.target.closest('a, [role=tab]'); if (a && nav.contains(a)) place(a); });
    nav.addEventListener('pointerleave', () => place(active()));
    nav.addEventListener('focusin', (e) => place(e.target.closest('a, [role=tab]')));
    nav.addEventListener('focusout', () => place(active()));
    nav.addEventListener('click', () => requestAnimationFrame(() => place(active())));
    addEventListener('resize', () => place(active(), true));
    document.fonts && document.fonts.ready.then(() => place(active(), true));
  };
  M.underline = underline;

  // ---------- 05 자석 버튼 ----------
  const MAG = '.btn, .m-magnet';
  if (fine) {
    let cur = null;
    document.addEventListener('pointermove', (e) => {
      if (!M.on('05')) return;
      const el = e.target.closest && e.target.closest(MAG);
      if (cur && cur !== el) { cur.style.transform = ''; cur = null; }
      if (!el) return;
      const r = el.getBoundingClientRect();
      const dx = (e.clientX - (r.left + r.width / 2)) / (r.width / 2);
      const dy = (e.clientY - (r.top + r.height / 2)) / (r.height / 2);
      el.style.transform = `translate(${(dx * 5).toFixed(1)}px, ${(dy * 4).toFixed(1)}px)`;
      cur = el;
    }, { passive: true });
    document.addEventListener('pointerout', (e) => {
      if (cur && !cur.contains(e.relatedTarget)) { cur.style.transform = ''; cur = null; }
    });
  }

  // ---------- 06 마우스 조명 ----------
  const LIT = '.attraction-card, .dish-card, .info-card, .course-day, article.service, .motion-demo-card';
  if (fine) {
    document.addEventListener('pointermove', (e) => {
      if (!M.on('06')) return;
      const el = e.target.closest && e.target.closest(LIT);
      if (!el) return;
      const r = el.getBoundingClientRect();
      el.style.setProperty('--mx', (e.clientX - r.left) + 'px');
      el.style.setProperty('--my', (e.clientY - r.top) + 'px');
    }, { passive: true });
  }

  // ---------- 09 넘김 방향 · 10 정렬 이동 ----------
  // 탭을 누르기 전(capture)에 지금 상태를 기억했다가, 페이지 스크립트가 화면을 바꾼 뒤(bubble) 움직여요.
  const TABLIST = '.product-filter, .month-filter, .motion-tabs';
  const tabIndex = (list) => [...list.querySelectorAll('[role=tab]')].findIndex((t) => t.getAttribute('aria-selected') === 'true');
  const visibleCards = (scope) => [...scope.querySelectorAll('.attraction-card, .m-flip')].filter((c) => c.offsetParent !== null);
  let pending = null;
  document.addEventListener('click', (e) => {
    const tab = e.target.closest('[role=tab]'); const list = tab && tab.closest(TABLIST);
    if (!list) { pending = null; return; }
    const scope = list.closest('.motion-demo') || document.querySelector('main') || document.body;
    const before = new Map();
    if (M.on('10')) visibleCards(scope).forEach((c) => before.set(c, c.getBoundingClientRect()));
    pending = { list, scope, from: tabIndex(list), before };
  }, true);
  document.addEventListener('click', () => {
    const p = pending; pending = null;
    if (!p) return;
    const to = tabIndex(p.list);
    if (to === p.from || to < 0) return;
    const after = visibleCards(p.scope);
    if (M.on('10') && p.before.size && after.length) {
      after.forEach((c) => {
        const old = p.before.get(c); const now = c.getBoundingClientRect();
        if (old) {
          const dx = old.left - now.left; const dy = old.top - now.top;
          if (!dx && !dy) return;
          c.animate([{ transform: `translate(${dx}px, ${dy}px)` }, { transform: 'none' }], { duration: 420, easing: 'cubic-bezier(.2,.8,.2,1)' });
        } else {
          c.animate([{ opacity: 0, transform: 'scale(.94)' }, { opacity: 1, transform: 'none' }], { duration: 320, easing: 'ease-out' });
        }
      });
      return;
    }
    if (M.on('09')) {
      const dir = to > p.from ? 1 : -1;
      const targets = p.list.classList.contains('month-filter')
        ? [...p.list.parentElement.querySelectorAll('.event-card')].filter((c) => !c.hidden)
        : [...p.scope.querySelectorAll('.attraction-group, .guide-panel, .course, .motion-panel')].filter((s) => !s.hidden && s.offsetParent !== null);
      targets.forEach((t) => t.animate([{ opacity: 0, transform: `translateX(${dir * 36}px)` }, { opacity: 1, transform: 'none' }], { duration: 300, easing: 'cubic-bezier(.2,.8,.2,1)' }));
    }
  });

  // ---------- 08 펼쳐지는 버튼 (맨 위로) ----------
  const fab = () => {
    if (document.querySelector('.m-fab:not(.demo)')) return;
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'm-fab';
    b.innerHTML = '<span class="m-fab-ico" aria-hidden="true">↑</span><span class="m-fab-label"></span>';
    b.querySelector('.m-fab-label').textContent = window.T('맨 위로');
    b.setAttribute('aria-label', window.T('맨 위로'));
    b.addEventListener('click', () => scrollTo({ top: 0, behavior: M.on('12') || M.on('04') ? 'smooth' : 'auto' }));
    document.body.append(b);
    const tick = () => b.classList.toggle('show', scrollY > 500);
    addEventListener('scroll', tick, { passive: true }); tick();
  };

  // ---------- 07 아이콘 변신 · 12 중간에 되돌리기 (왼쪽 메뉴) ----------
  // 메뉴는 base.html의 스크립트가 열고 닫아요. 12가 켜져 있으면 닫힐 때 미끄러져 나간 뒤에 닫고,
  // 그 사이에 다시 열면 그 자리에서 되돌아와요.
  M.slideDialog = (dlg) => {
    const open = () => {
      if (!M.on('12')) { if (!dlg.open) dlg.showModal(); return; }
      clearTimeout(dlg._closeTimer);
      if (!dlg.open) { dlg.classList.add('m-out'); dlg.showModal(); void dlg.offsetWidth; }
      dlg.classList.remove('m-out');
    };
    const close = () => {
      if (!dlg.open) return;
      if (!M.on('12')) { dlg.close(); return; }
      dlg.classList.add('m-out');
      clearTimeout(dlg._closeTimer);
      dlg._closeTimer = setTimeout(() => { if (dlg.classList.contains('m-out')) { dlg.close(); dlg.classList.remove('m-out'); } }, 320);
    };
    dlg.addEventListener('cancel', (e) => { if (M.on('12')) { e.preventDefault(); close(); } });
    return { open, close };
  };

  // ---------- 11 드래그 비켜주기 ----------
  // 손잡이(⋮⋮)를 끌어 같은 묶음 안에서 순서를 바꿔요. 끄면 손잡이가 숨고 원래 순서로 보여요.
  M.sortable = (group, onDone) => {
    if (group._sortable) return;
    group._sortable = true;
    const items = () => [...group.querySelectorAll(':scope > .m-sort-item')];
    items().forEach((it) => {
      if (it.querySelector('.m-handle')) return;
      const h = document.createElement('span'); h.className = 'm-handle'; h.textContent = '⋮⋮';
      h.setAttribute('aria-hidden', 'true'); h.title = window.T('끌어서 순서 바꾸기');
      it.prepend(h);
    });
    let drag = null;
    const flip = (moved) => {
      const first = new Map(moved.map((el) => [el, el.getBoundingClientRect().top]));
      return () => moved.forEach((el) => {
        const dy = first.get(el) - el.getBoundingClientRect().top;
        if (dy) el.animate([{ transform: `translateY(${dy}px)` }, { transform: 'none' }], { duration: 200, easing: 'ease-out' });
      });
    };
    group.addEventListener('pointerdown', (e) => {
      const h = e.target.closest('.m-handle'); if (!h || !M.on('11')) return;
      e.preventDefault();
      const it = h.closest('.m-sort-item');
      drag = { it, y0: e.clientY, top0: it.getBoundingClientRect().top };
      it.classList.add('m-dragging'); h.setPointerCapture(e.pointerId);
    });
    group.addEventListener('pointermove', (e) => {
      if (!drag) return;
      const { it } = drag;
      const list = items(); const i = list.indexOf(it);
      const prev = list[i - 1]; const next = list[i + 1];
      const y = e.clientY;
      const move = (ref) => { const done = flip(list.filter((x) => x !== it)); group.insertBefore(it, ref); done(); };
      if (prev && y < prev.getBoundingClientRect().top + prev.offsetHeight / 2) move(prev);
      else if (next && y > next.getBoundingClientRect().top + next.offsetHeight / 2) move(next.nextSibling);
      const layoutTop = it.getBoundingClientRect().top - (drag.t || 0);
      drag.t = (y - drag.y0) - (layoutTop - drag.top0);
      it.style.transform = `translateY(${drag.t}px)`;
    });
    const end = () => {
      if (!drag) return;
      const { it, t } = drag; drag = null;
      it.style.transform = '';
      if (t) it.animate([{ transform: `translateY(${t}px)` }, { transform: 'none' }], { duration: 180, easing: 'ease-out' });
      it.classList.remove('m-dragging');
      if (onDone) onDone(items());
    };
    // 손잡이를 눌러도 체크가 바뀌지 않게
    group.addEventListener('click', (e) => { if (e.target.closest('.m-handle')) e.preventDefault(); });
    group.addEventListener('pointerup', end);
    group.addEventListener('pointercancel', end);
  };

  // ---------- 13 되돌리기 알림 ----------
  M.undoToast = (message, undo, ms = 6000) => {
    document.querySelectorAll('.m-toast').forEach((t) => t.remove());
    const t = document.createElement('div'); t.className = 'm-toast'; t.setAttribute('role', 'status');
    const span = document.createElement('span'); span.textContent = message;
    const b = document.createElement('button'); b.type = 'button'; b.textContent = window.T('되돌리기');
    const bar = document.createElement('i'); bar.className = 'm-toast-bar'; bar.style.animationDuration = ms + 'ms';
    t.append(span, b, bar);
    document.body.append(t);
    const gone = () => { t.classList.add('out'); setTimeout(() => t.remove(), 250); };
    const timer = setTimeout(gone, ms);
    b.addEventListener('click', () => { clearTimeout(timer); undo(); gone(); });
  };

  // ---------- 시작 ----------
  M.apply(M.start());
  const boot = () => {
    document.querySelectorAll('nav.main-nav, .motion-tabs-nav').forEach(underline);
    fab();
    countIn(document);
    M.revealIn(document);
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
  document.addEventListener('motionchange', () => {
    document.querySelectorAll('nav.main-nav, .motion-tabs-nav').forEach((n) => n._place && n._place(n._active(), true));
  });
})();
