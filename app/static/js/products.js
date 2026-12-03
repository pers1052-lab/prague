// 대표상품: 종류 필터, 가게 목록 클릭 → 지도에서 가게 위치 표시.
(() => {
  const mapEl = document.getElementById('shop-map');
  if (!mapEl) return;
  const detail = document.getElementById('shop-detail');
  const buttons = [...document.querySelectorAll('.shop-item')];
  const sections = [...document.querySelectorAll('.product-category')];
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

  // One marker per shop, even when several products list the same shop
  const shops = new Map();
  buttons.forEach((b) => { if (!shops.has(b.dataset.shop)) shops.set(b.dataset.shop, { ...b.dataset }); });

  let map, markers = new Map(), selected = null;
  // CSS pins (no image files to load); the selected shop's pin is drawn larger
  const pin = (on) => L.divIcon({ className: 'shop-pin' + (on ? ' is-selected' : ''), iconSize: on ? [26, 26] : [18, 18], popupAnchor: [0, -10] });
  if (window.L) {
    map = L.map(mapEl, { scrollWheelZoom: false });
    L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
      maxZoom: 19, attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
    }).addTo(map);
    shops.forEach((s, id) => {
      const m = L.marker([+s.lat, +s.lng], { title: s.name, icon: pin(false), keyboard: true })
        .bindPopup(`<strong>${esc(s.name)}</strong><br>${esc(s.address)}<br><a href="${esc(s.maps)}" target="_blank" rel="noopener">구글 지도에서 열기 ↗</a>`)
        .on('click', () => select(id, false));
      markers.set(id, m);
    });
    showMarkers('all');
  } else {
    mapEl.hidden = true;
  }

  function visibleShopIds(filter) {
    return new Set(buttons.filter((b) => filter === 'all' || b.closest('.product-category').dataset.category === filter).map((b) => b.dataset.shop));
  }

  function showMarkers(filter) {
    if (!map) return;
    const ids = visibleShopIds(filter);
    const shown = [];
    markers.forEach((m, id) => {
      if (ids.has(id)) { m.addTo(map); shown.push(m.getLatLng()); } else m.remove();
    });
    if (shown.length) map.fitBounds(L.latLngBounds(shown), { padding: [32, 32], maxZoom: 16 });
  }

  function select(id, scrollToMap) {
    selected = id;
    const s = shops.get(id);
    buttons.forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.shop === id)));
    detail.innerHTML = `<strong>${esc(s.name)}</strong>
      <div class="small">${esc(s.address)}</div>
      ${s.note ? `<p class="small muted">${esc(s.note)}</p>` : ''}
      <a class="small" href="${esc(s.maps)}" target="_blank" rel="noopener">구글 지도에서 열기 ↗</a>`;
    if (map) {
      markers.forEach((mk, mid) => mk.setIcon(pin(mid === id)));
      const m = markers.get(id);
      if (!map.hasLayer(m)) m.addTo(map);
      map.setView(m.getLatLng(), 17);
      m.openPopup();
    }
    // On phones the map sits above the list; bring it into view
    if (scrollToMap && window.matchMedia('(max-width: 860px)').matches) {
      document.querySelector('.products-map-wrap').scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  }

  document.querySelector('.product-list').addEventListener('click', (e) => {
    const b = e.target.closest('.shop-item');
    if (b) select(b.dataset.shop, true);
  });

  document.querySelector('.product-filter').addEventListener('click', (e) => {
    const chip = e.target.closest('[data-filter]');
    if (!chip) return;
    const f = chip.dataset.filter;
    document.querySelectorAll('.product-filter [data-filter]').forEach((c) => c.setAttribute('aria-pressed', String(c === chip)));
    sections.forEach((sec) => { sec.hidden = f !== 'all' && sec.dataset.category !== f; });
    if (map) map.closePopup();
    showMarkers(f);
  });
})();
