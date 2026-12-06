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
