// サイト共通の小さなスクリプト
// スクリーンショットの拡大表示（キーボード・前後移動対応）
(() => {
  const buttons = [...document.querySelectorAll('.shot button[data-full]')];
  if (!buttons.length) return;
  const box = document.createElement('div');
  box.className = 'lightbox';
  box.setAttribute('role', 'dialog');
  box.setAttribute('aria-modal', 'true');
  box.setAttribute('aria-label', 'スクリーンショットの拡大表示');
  box.innerHTML =
    '<button class="lb-close" type="button" aria-label="閉じる">✕ 閉じる</button>' +
    '<button class="lb-nav lb-prev" type="button" aria-label="前の画面">←</button>' +
    '<button class="lb-nav lb-next" type="button" aria-label="次の画面">→</button>' +
    '<div class="lb-body"><img alt=""><p></p></div>';
  document.body.appendChild(box);
  const img = box.querySelector('img');
  const cap = box.querySelector('p');
  const body = box.querySelector('.lb-body');
  let index = -1;
  let opener = null;

  const show = (i) => {
    index = (i + buttons.length) % buttons.length;
    const b = buttons[index];
    img.src = b.dataset.full;
    img.alt = b.querySelector('img').alt;
    cap.textContent = b.dataset.caption || '';
    body.classList.toggle('lb-mobile', b.dataset.device === 'sp');
    box.scrollTop = 0;
  };
  const open = (i, from) => {
    opener = from;
    show(i);
    box.setAttribute('open', '');
    document.body.style.overflow = 'hidden';
    box.querySelector('.lb-close').focus();
  };
  const close = () => {
    box.removeAttribute('open');
    document.body.style.overflow = '';
    img.removeAttribute('src');
    if (opener) opener.focus();
  };

  buttons.forEach((b, i) => b.addEventListener('click', () => open(i, b)));
  box.querySelector('.lb-close').addEventListener('click', close);
  box.querySelector('.lb-prev').addEventListener('click', () => show(index - 1));
  box.querySelector('.lb-next').addEventListener('click', () => show(index + 1));
  box.addEventListener('click', (e) => { if (e.target === box || e.target === body) close(); });
  document.addEventListener('keydown', (e) => {
    if (!box.hasAttribute('open')) return;
    if (e.key === 'Escape') close();
    if (e.key === 'ArrowLeft') show(index - 1);
    if (e.key === 'ArrowRight') show(index + 1);
  });
})();

// 作品ページの目次：いま読んでいる節を強調する
(() => {
  const links = [...document.querySelectorAll('.case-toc a[href^="#"]')];
  if (!links.length || !('IntersectionObserver' in window)) return;
  const byId = new Map(links.map((a) => [a.getAttribute('href').slice(1), a]));
  const visible = new Set();
  const update = () => {
    const first = [...byId.keys()].find((id) => visible.has(id));
    links.forEach((a) => a.removeAttribute('aria-current'));
    if (first) byId.get(first).setAttribute('aria-current', 'true');
  };
  const io = new IntersectionObserver((entries) => {
    entries.forEach((en) => (en.isIntersecting ? visible.add(en.target.id) : visible.delete(en.target.id)));
    update();
  }, { rootMargin: '-20% 0px -60% 0px' });
  byId.forEach((_, id) => { const el = document.getElementById(id); if (el) io.observe(el); });
})();

// 日めくりカード：閲覧した日の月・日・曜日にする（HTML にはビルド日が入っている）
(() => {
  const card = document.querySelector('[data-daycard]');
  if (!card) return;
  const d = new Date();
  // 日めくりと、はがきの消印の両方を書き換える
  const set = (k, v) => document.querySelectorAll(`[data-dc="${k}"]`).forEach((el) => { el.textContent = v; });
  set('mon', ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'][d.getMonth()]);
  set('day', String(d.getDate()).padStart(2, '0'));
  set('wd', '日月火水木金土'[d.getDay()] + '曜日');
  set('year', String(d.getFullYear()));
})();

// 手描きの下線・丸囲みと案内役のイラスト：画面に入ったら描く／登場させる（動きを減らす設定では CSS 側が最初から描かれた状態にする）
(() => {
  const lines = [...document.querySelectorAll('.scribble, .guide')];
  if (!lines.length) return;
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduce || !('IntersectionObserver' in window)) {
    lines.forEach((el) => el.classList.add('is-drawn'));
    return;
  }
  const io = new IntersectionObserver((entries) => {
    entries.forEach((en) => {
      if (!en.isIntersecting) return;
      en.target.classList.add('is-drawn');
      io.unobserve(en.target);
    });
  }, { threshold: 0.6 });
  lines.forEach((el) => io.observe(el));
})();
