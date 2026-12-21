// Общая библиотека анимации для сцен шоурила.
// Всё детерминировано: кадр — чистая функция от времени t (сек). Никаких CSS-анимаций, setTimeout, Math.random.
(function () {
  const FPS = 30;
  const W = 1080, H = 1920;

  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const lerp = (a, b, p) => a + (b - a) * p;
  // Прогресс отрезка [t0, t1] → 0..1 с зажимом
  const prog = (t, t0, t1) => clamp((t - t0) / (t1 - t0));
  const mapRange = (v, a0, a1, b0, b1) => lerp(b0, b1, clamp((v - a0) / (a1 - a0)));

  // Изинги (p: 0..1)
  const ease = {
    linear: p => p,
    inQuad: p => p * p,
    outQuad: p => 1 - (1 - p) * (1 - p),
    inOutQuad: p => p < .5 ? 2 * p * p : 1 - Math.pow(-2 * p + 2, 2) / 2,
    inCubic: p => p * p * p,
    outCubic: p => 1 - Math.pow(1 - p, 3),
    inOutCubic: p => p < .5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2,
    inQuart: p => p * p * p * p,
    outQuart: p => 1 - Math.pow(1 - p, 4),
    inOutQuart: p => p < .5 ? 8 * p ** 4 : 1 - Math.pow(-2 * p + 2, 4) / 2,
    outQuint: p => 1 - Math.pow(1 - p, 5),
    inExpo: p => p === 0 ? 0 : Math.pow(2, 10 * p - 10),
    outExpo: p => p === 1 ? 1 : 1 - Math.pow(2, -10 * p),
    inOutExpo: p => p === 0 ? 0 : p === 1 ? 1 : p < .5 ? Math.pow(2, 20 * p - 10) / 2 : (2 - Math.pow(2, -20 * p + 10)) / 2,
    outBack: (p, s = 1.70158) => 1 + (s + 1) * Math.pow(p - 1, 3) + s * Math.pow(p - 1, 2),
    inBack: (p, s = 1.70158) => (s + 1) * p * p * p - s * p * p,
    outElastic: p => p === 0 ? 0 : p === 1 ? 1 : Math.pow(2, -10 * p) * Math.sin((p * 10 - .75) * (2 * Math.PI) / 3) + 1,
    outBounce: p => {
      const n1 = 7.5625, d1 = 2.75;
      if (p < 1 / d1) return n1 * p * p;
      if (p < 2 / d1) return n1 * (p -= 1.5 / d1) * p + .75;
      if (p < 2.5 / d1) return n1 * (p -= 2.25 / d1) * p + .9375;
      return n1 * (p -= 2.625 / d1) * p + .984375;
    },
  };

  // Твин: значение от a к b на отрезке [t0, t1] с изингом
  const tween = (t, t0, t1, a, b, e = ease.outCubic) => lerp(a, b, e(prog(t, t0, t1)));

  // Затухающая пружина (аналитическая): 0 → 1 с перелётом. k — жёсткость, d — затухание.
  const spring = (t, t0, { freq = 2.2, damping = 6 } = {}) => {
    const x = t - t0;
    if (x <= 0) return 0;
    return 1 - Math.exp(-damping * x) * Math.cos(2 * Math.PI * freq * x);
  };

  // Стаггер: старт i-го элемента
  const stagger = (i, start, step) => start + i * step;

  // Детерминированный псевдослучайный генератор (mulberry32)
  const rng = seed => {
    let a = seed >>> 0;
    return () => {
      a |= 0; a = a + 0x6D2B79F5 | 0;
      let t = Math.imul(a ^ a >>> 15, 1 | a);
      t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
      return ((t ^ t >>> 14) >>> 0) / 4294967296;
    };
  };

  // Детерминированный шум 1D (сглаженный)
  const noise1 = (x, seed = 1) => {
    const h = n => { const r = rng(Math.floor(n) * 7919 + seed * 104729); return r(); };
    const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f);
    return lerp(h(i), h(i + 1), u) * 2 - 1;
  };

  // Форматирование числа с пробелом-разделителем тысяч: 4980 → «4 980»
  const fmt = n => String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, ' ');

  // Знак тенге ₸ как inline-SVG (в шрифтах Gilroy/Bebas его нет).
  // weight: толщина линий в долях высоты (0.16 ≈ Black, 0.12 ≈ Bold)
  const tenge = (color = 'currentColor', weight = 0.15) => {
    const s = weight * 100;
    return `<svg class="tenge" viewBox="0 0 80 100" xmlns="http://www.w3.org/2000/svg" fill="${color}">` +
      `<rect x="0" y="0" width="80" height="${s}"/>` +
      `<rect x="0" y="${s + 11}" width="80" height="${s}"/>` +
      `<rect x="${40 - s / 2}" y="${s + 11}" width="${s}" height="${100 - s - 11}"/></svg>`;
  };

  // Удобный доступ к элементу и установка стилей
  const $ = sel => document.querySelector(sel);
  const $$ = sel => Array.from(document.querySelectorAll(sel));
  const css = (el, styles) => { if (el) Object.assign(el.style, styles); return el; };

  // Разбить текст элемента на span-буквы или span-слова (один раз)
  const splitText = (el, mode = 'chars') => {
    if (el.dataset.split) return Array.from(el.querySelectorAll('.u'));
    const text = el.textContent;
    el.textContent = '';
    const parts = mode === 'words' ? text.split(/(\s+)/) : Array.from(text);
    parts.forEach(p => {
      if (/^\s+$/.test(p)) { el.appendChild(document.createTextNode(p)); return; }
      const s = document.createElement('span');
      s.className = 'u';
      s.style.display = 'inline-block';
      s.style.whiteSpace = 'pre';
      s.textContent = p;
      el.appendChild(s);
    });
    el.dataset.split = '1';
    return Array.from(el.querySelectorAll('.u'));
  };

  window.M = {
    FPS, W, H, clamp, lerp, prog, mapRange, ease, tween, spring, stagger,
    rng, noise1, fmt, tenge, $, $$, css, splitText,
  };
})();
