// 추천관광지·음식·맛집: "지도로 보기"를 누르면 지금 보이는 장소 카드를 Leaflet 지도에 핀으로 보여줍니다.
// 카드의 data-lat/data-lng/data-cat/data-name 을 읽고, 위쪽 종류 탭을 바꾸면 핀도 함께 바뀝니다.
(() => {
  const toggle = document.querySelector('.spot-map-toggle');
  const box = document.getElementById('spot-map');
  if (!toggle || !box) return;
  const note = document.querySelector('.spot-map-note');
  const T = (s) => (window.I18N && window.I18N[s]) || s;
  const COLORS = ['#C0182B', '#1D3140', '#B08A2E', '#2F6B4F', '#7A4BA0', '#D2691E', '#00838F'];
  const cats = [...new Set([...document.querySelectorAll('.attraction-card[data-cat]')].map((c) => c.dataset.cat))];
  const color = (cat) => COLORS[Math.max(0, cats.indexOf(cat)) % COLORS.length];
  let map = null;
  let layer = null;

  const visibleCards = () => [...document.querySelectorAll('.attraction-card[data-lat]')]
    .filter((c) => !c.hidden && !(c.closest('.attraction-group') || {}).hidden);

  const draw = () => {
    if (!map) return;
    layer.clearLayers();
    const points = [];
    visibleCards().forEach((card) => {
      const pos = [+card.dataset.lat, +card.dataset.lng];
      const link = document.createElement('a');
      link.href = '#' + card.id;
      link.textContent = card.dataset.name;
      const marker = L.circleMarker(pos, { radius: 8, weight: 2, color: '#fff', fillColor: color(card.dataset.cat), fillOpacity: 0.95 })
        .bindTooltip(card.dataset.name).bindPopup(link);
      layer.addLayer(marker);
      points.push(pos);
    });
    if (!points.length) { map.setView([50.0875, 14.4213], 13); return; }
    // Prague first: day-trip places far away would otherwise shrink the city to a dot
    const city = points.filter(([lat, lng]) => Math.abs(lat - 50.08) < 0.12 && Math.abs(lng - 14.43) < 0.2);
    map.fitBounds(L.latLngBounds(city.length ? city : points).pad(0.15), { maxZoom: 16 });
  };

  toggle.addEventListener('click', () => {
    const open = box.hidden;
    box.hidden = !open;
    if (note) note.hidden = !open;
    toggle.setAttribute('aria-expanded', String(open));
    toggle.textContent = open ? T('🗺️ 지도 닫기') : T('🗺️ 지도로 보기');
    if (!open || !window.L) return;
    if (!map) {
      map = L.map(box, { scrollWheelZoom: false });
      L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
        maxZoom: 19,
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
      }).addTo(map);
      layer = L.layerGroup().addTo(map);
    }
    map.invalidateSize();
    draw();
  });

  // redraw after the category tabs (or month chips) change what is shown
  document.addEventListener('click', (e) => {
    if (e.target.closest('[data-filter], [data-month]')) setTimeout(draw, 0);
  });
})();
