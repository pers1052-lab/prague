// 대표상품: 종류 필터 + 상품마다 '파는 곳' 아래의 작은 지도(그 상품을 파는 가게만 표시).
// 지도는 화면에 가까워질 때 그리고, 가게를 누르면 같은 카드의 지도에서 그 가게를 강조합니다.
(() => {
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const pin = (on) => L.divIcon({ className: 'shop-pin' + (on ? ' is-selected' : ''), iconSize: on ? [26, 26] : [18, 18], popupAnchor: [0, -10] });
  const cards = [...document.querySelectorAll('.product-card')].filter((c) => c.querySelector('.product-map'));
  const state = new Map();  // card -> { map, markers: Map(shopId -> marker) }

  function draw(card) {
    if (state.has(card) || !window.L) return state.get(card);
    const el = card.querySelector('.product-map');
    // Zoom buttons at the bottom so they never sit under a popup on these small maps
    const map = L.map(el, { scrollWheelZoom: false, zoomControl: false });
    L.control.zoom({ position: 'bottomleft' }).addTo(map);
    L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
      maxZoom: 19, attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
    }).addTo(map);
    const markers = new Map();
    card.querySelectorAll('.shop-item').forEach((b) => {
      const s = b.dataset;
      const m = L.marker([+s.lat, +s.lng], { title: s.name, icon: pin(false), keyboard: true })
        .bindPopup(`<strong>${esc(s.name)}</strong><br>${esc(s.address)}${s.note ? `<br><span class="popup-note">${esc(s.note)}</span>` : ''}`
          + `<br><a href="${esc(s.maps)}" target="_blank" rel="noopener">${T('구글 지도에서 열기 ↗')}</a>`,
          { maxWidth: 240, autoPanPaddingTopLeft: [10, 10], autoPanPaddingBottomRight: [10, 10] })
        .on('click', () => select(card, s.shop, false))
        .addTo(map);
      markers.set(s.shop, m);
    });
    const pts = [...markers.values()].map((m) => m.getLatLng());
    if (pts.length === 1) map.setView(pts[0], 16);
    else map.fitBounds(L.latLngBounds(pts), { padding: [28, 28], maxZoom: 16 });
    const st = { map, markers };
    state.set(card, st);
    return st;
  }

  function select(card, shopId, fromList) {
    card.querySelectorAll('.shop-item').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.shop === shopId)));
    const st = draw(card);
    if (!st) return;
    st.markers.forEach((m, id) => m.setIcon(pin(id === shopId)));
    const m = st.markers.get(shopId);
    // No animation, so the popup's auto-pan can move the map until the whole popup is visible
    st.map.setView(m.getLatLng(), 17, { animate: false });
    m.openPopup();
    if (fromList) card.querySelector('.product-map').scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }

  if (window.L) {
    const io = new IntersectionObserver((entries) => entries.forEach((e) => {
      if (e.isIntersecting) { io.unobserve(e.target); draw(e.target.closest('.product-card')); }
    }), { rootMargin: '300px' });
    cards.forEach((c) => io.observe(c.querySelector('.product-map')));
  } else {
    document.querySelectorAll('.product-map').forEach((el) => { el.hidden = true; });
  }

  document.querySelector('.product-list').addEventListener('click', (e) => {
    const b = e.target.closest('.shop-item');
    if (b) select(b.closest('.product-card'), b.dataset.shop, true);
  });

  const filter = document.querySelector('.product-filter');
  if (filter) filter.addEventListener('click', (e) => {
    const chip = e.target.closest('[data-filter]');
    if (!chip) return;
    const f = chip.dataset.filter;
    filter.querySelectorAll('[data-filter]').forEach((c) => c.setAttribute('aria-pressed', String(c === chip)));
    document.querySelectorAll('.product-category').forEach((sec) => { sec.hidden = f !== 'all' && sec.dataset.category !== f; });
    // Maps that were drawn while hidden need their size recomputed once shown
    state.forEach((st) => st.map.invalidateSize());
  });

  // Links to a product (from the shipping summary or site list) show every category first if it is filtered out
  document.addEventListener('click', (e) => {
    const a = e.target.closest('a[href^="#prod-"]');
    const card = a && document.getElementById(a.getAttribute('href').slice(1));
    if (card && card.closest('.product-category[hidden]')) {
      const all = filter && filter.querySelector('[data-filter="all"]');
      if (all) all.click();
    }
  });
})();
