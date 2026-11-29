document.querySelectorAll('[data-ic]').forEach(el => { el.innerHTML = ICONS[el.dataset.ic] || ''; });
document.querySelectorAll('svg').forEach(s => { if (!s.getAttribute('width') || s.getAttribute('width') === '24') { s.setAttribute('width', '100%'); s.setAttribute('height', '100%'); } });
function words(sel) {
  document.querySelectorAll(sel).forEach(el => {
    const walk = node => [...node.childNodes].forEach(c => {
      if (c.nodeType === 3) {
        const frag = document.createDocumentFragment();
        c.textContent.split(/(\s+)/).forEach(p => { if (!p) return; if (/^\s+$/.test(p)) frag.append(p); else { const s = document.createElement('span'); s.className = 'w'; s.textContent = p; frag.append(s); } });
        c.replaceWith(frag);
      } else if (c.nodeType === 1 && !c.classList.contains('mark') && !['I', 'BR', 'B'].includes(c.tagName)) walk(c);
    });
    walk(el);
  });
}
words('.cap,#s9t1,#s9t2');
gsap.defaults({ ease: 'power3.out', duration: 0.5 });
const tl = gsap.timeline({ paused: true });
const END = 46.32;
const E = { pop: 'back.out(1.8)', snap: 'expo.out', inq: 'power2.in' };
function scene(id, a, b) { tl.set('#' + id, { autoAlpha: 1 }, a); tl.to('#' + id, { autoAlpha: 0, duration: 0.25, ease: E.inq }, b - 0.25); }
function wordsIn(sel, t, st = 0.07) { tl.from(sel + ' .w', { y: 70, opacity: 0, rotate: 4, duration: 0.55, stagger: st, ease: E.snap }, t); }
function markIn(sel, t) { tl.to(sel + ' > i', { scaleX: 1, duration: 0.45, ease: 'power4.out' }, t); tl.from(sel + ' > b', { opacity: 0, y: 30, duration: 0.4, ease: E.snap }, t + 0.08); }
function capIn(sel, t, markT) { tl.to(sel, { opacity: 1, duration: 0.01 }, t); wordsIn(sel, t); if (markT) markIn(sel + ' .mark', markT); }
function capOut(sel, t) { tl.to(sel, { opacity: 0, y: -50, duration: 0.25, ease: E.inq }, t); }

tl.to('#bg .b1', { x: 150, y: 120, duration: END / 2, yoyo: true, repeat: 1, ease: 'sine.inOut' }, 0);
tl.to('#bg .b2', { x: -160, y: -100, duration: END / 2, yoyo: true, repeat: 1, ease: 'sine.inOut' }, 0);
tl.from('#brand', { y: -40, opacity: 0, duration: 0.5 }, 0.1);

/* S1 0-4.6 */
scene('s1', 0, 4.6);
capIn('#s1a', 0.05, null);
tl.from('#s1p', { y: 500, rotate: -8, duration: 0.6, ease: E.snap }, 1.0);
tl.to('#s1p', { x: 14, duration: 0.07, yoyo: true, repeat: 5 }, 1.7);
capIn('#s1b', 2.2, 2.6);
tl.to('#s1x', { opacity: 1, duration: 0.01 }, 3.2);
tl.from('#s1x', { scale: 0, rotate: -90, duration: 0.45, ease: 'back.out(2.4)' }, 3.2);

/* S2 4.6-9.5 */
scene('s2', 4.6, 9.5);
capIn('#s2a', 4.7, 5.2);
tl.from('#m1', { x: -700, duration: 0.5, ease: E.snap }, 5.4);
tl.from('#m2', { x: 700, duration: 0.5, ease: E.snap }, 5.7);
tl.from('#m3', { x: -700, duration: 0.5, ease: E.snap }, 6.0);
tl.to('#m1,#m2,#m3', { y: -40, opacity: 0, duration: 0.6, ease: 'power2.in', stagger: 0.1 }, 7.6);
capIn('#s2b', 7.0, 8.0);
capOut('#s2a', 8.9);

/* S3 9.5-11.3 */
scene('s3', 9.5, 11.3);
tl.from('#s3logo', { scale: 0, rotate: -40, duration: 0.6, ease: 'back.out(2)' }, 9.55);
capIn('#s3a', 9.9, null);

/* S4 11.36-15.3 */
scene('s4', 11.36, 15.3);
capIn('#s4a', 11.4, 12.2);
tl.from('#h1', { y: 300, opacity: 0, duration: 0.6, ease: E.pop }, 12.6);
tl.from('#h1 .row', { x: 80, opacity: 0, stagger: 0.25, duration: 0.45 }, 13.2);
capIn('#s4b', 13.9, 14.3);

/* S5 15.35-19.5 */
scene('s5', 15.35, 19.5);
capIn('#s5a', 15.4, null);
tl.from('#s5b', { scale: 0.4, opacity: 0, duration: 0.6, ease: E.pop }, 16.0);
tl.to('#s5b', { rotate: -2, duration: 0.2, yoyo: true, repeat: 3, ease: 'sine.inOut' }, 16.6);
capIn('#s5c', 17.4, 18.0);

/* S6 19.5-25.9 */
scene('s6', 19.5, 25.9);
capIn('#s6a', 19.55, 20.2);
tl.from('#o1', { x: -800, duration: 0.55, ease: E.snap }, 21.0);
tl.from('#o2', { x: 800, duration: 0.55, ease: E.snap }, 22.8);
capIn('#s6b', 24.0, null);

/* S7 26.3-30.6 */
scene('s7', 26.3, 30.6);
capIn('#s7a', 26.35, null);
tl.from('#o3', { x: -800, duration: 0.55, ease: E.snap }, 27.0);
tl.from('#o4', { x: 800, duration: 0.55, ease: E.snap }, 28.2);
capIn('#s7b', 29.2, 29.8);

/* S8 30.6-39.3 */
scene('s8', 30.6, 43.2);
capIn('#s8a', 31.0, null);
capIn('#s8b', 32.6, null);
capIn('#s8c', 34.5, 35.0);
tl.from('#s8rib', { scale: 0, rotate: -12, duration: 0.5, ease: E.pop }, 36.9);
tl.from('#s8btn', { scale: 0, duration: 0.55, ease: 'back.out(2)' }, 37.6);
tl.to('#s8btn', { scale: 0.94, duration: 0.1, yoyo: true, repeat: 1 }, 40.6);

/* S9 39.3-END */
tl.to('#endbg', { opacity: 1, duration: 0.45 }, 43.0);
tl.to('#brand', { autoAlpha: 0, duration: 0.3 }, 43.0);
scene('s9', 43.2, END + 1);
tl.from('#s9logo', { scale: 0, rotate: -40, duration: 0.6, ease: 'back.out(2)' }, 43.25);
tl.fromTo('#s9ring', { scale: 0.5, opacity: 1 }, { scale: 1.7, opacity: 0, duration: 1.2, ease: 'power2.out', immediateRender: false }, 43.4);
tl.from('#s9name span', { y: 70, opacity: 0, stagger: 0.12, duration: 0.55, ease: E.snap }, 43.45);
wordsIn('#s9t1', 43.4, 0.12);
wordsIn('#s9t2', 45.38, 0.14);
tl.set({}, {}, END);

window.DURATION = END;
window.seek = t => { tl.seek(t, false); };
window.ready = document.fonts.ready.then(() => true);
