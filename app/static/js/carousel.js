// 좌우로 넘기는 사진 슬라이드: [data-carousel] 안의 .carousel-track(가로 스크롤 + scroll-snap).
// 손가락으로 밀거나, ‹ › 버튼·점·키보드 화살표로 넘깁니다.
(() => {
  document.querySelectorAll('[data-carousel]').forEach((root) => {
    const track = root.querySelector('.carousel-track');
    const slides = track.children;
    const dots = [...root.querySelectorAll('.carousel-dots button')];
    const count = root.querySelector('.carousel-count');
    const prev = root.querySelector('.prev'), next = root.querySelector('.next');
    if (slides.length < 2) return;
    const index = () => Math.round(track.scrollLeft / track.clientWidth);
    const go = (i) => track.scrollTo({ left: Math.max(0, Math.min(slides.length - 1, i)) * track.clientWidth, behavior: 'smooth' });
    const sync = () => {
      const i = index();
      dots.forEach((d, j) => d.toggleAttribute('aria-current', i === j));
      if (count) count.textContent = `${i + 1} / ${slides.length}`;
      prev.disabled = i === 0;
      next.disabled = i === slides.length - 1;
    };
    prev.addEventListener('click', () => go(index() - 1));
    next.addEventListener('click', () => go(index() + 1));
    dots.forEach((d, j) => d.addEventListener('click', () => go(j)));
    track.addEventListener('keydown', (e) => {
      if (e.key === 'ArrowLeft') { e.preventDefault(); go(index() - 1); }
      if (e.key === 'ArrowRight') { e.preventDefault(); go(index() + 1); }
    });
    // Update while scrolling (smooth scrolls from the dots take a moment), batched per frame
    let pending = false;
    track.addEventListener('scroll', () => {
      if (pending) return;
      pending = true;
      requestAnimationFrame(() => { pending = false; sync(); });
    }, { passive: true });
    sync();
  });
})();
