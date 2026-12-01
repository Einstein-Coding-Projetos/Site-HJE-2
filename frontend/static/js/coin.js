/* CognitoIn — movimento da página.
   Um único requestAnimationFrame. Só anima transform/opacity e o "d" das ondas,
   pausa o que está fora da tela e desliga com prefers-reduced-motion.

   Interações:
   - scroll: as ondas correm mais rápido e ganham amplitude com a velocidade da
     rolagem; a esteira de patrocinadores e o brilho dos cartões andam junto.
   - cursor: a crista das ondas da seção segue o cursor na horizontal (mola).
   - clique: anel que se espalha a partir do ponto + "puxão" nas ondas da seção. */
(function () {
    'use strict';

    var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var $ = function (s, r) { return (r || document).querySelector(s); };
    var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
    var clamp = function (v, a, b) { return v < a ? a : v > b ? b : v; };
    var ease = function (p) { return 1 - Math.pow(1 - p, 3); };

    /* ---------- Menu ---------- */
    var nav = $('#coin-nav');
    var toggle = $('.coin-nav__toggle', nav);
    toggle.addEventListener('click', function () {
        var open = nav.classList.toggle('is-open');
        toggle.setAttribute('aria-expanded', String(open));
    });
    $$('.coin-nav__links a', nav).forEach(function (a) {
        a.addEventListener('click', function (e) {
            nav.classList.remove('is-open');
            toggle.setAttribute('aria-expanded', 'false');
            // no computador, escolheu a seção: o menu volta a se recolher
            if (e.detail > 0) a.blur();
            navPeek = false;
            clearTimeout(peekTimer);
        });
    });

    /* No computador (mouse, tela larga) o menu se recolhe ao rolar e volta
       quando o cursor passa na aba com a setinha, encosta no topo da tela ou
       quando alguém navega pelo teclado até ele. */
    var deskNav = window.matchMedia('(hover: hover) and (pointer: fine) and (min-width: 961px)');
    var navTab = $('.coin-navtab');
    var navPeek = false;
    var peekTimer = 0;
    function peek(on) {
        clearTimeout(peekTimer);
        if (on) navPeek = true;
        else peekTimer = setTimeout(function () { navPeek = false; }, 450);
    }
    nav.addEventListener('pointerenter', function () { peek(true); });
    nav.addEventListener('pointerleave', function () { peek(false); });
    nav.addEventListener('focusin', function (e) {
        if (e.target.matches(':focus-visible')) peek(true);
    });
    nav.addEventListener('focusout', function (e) {
        if (!nav.contains(e.relatedTarget)) peek(false);
    });
    if (navTab) {
        navTab.addEventListener('pointerenter', function () { peek(true); });
        navTab.addEventListener('pointerleave', function () { peek(false); });
        navTab.addEventListener('click', function () {
            peek(true);
            var first = $('.coin-nav__links a', nav);
            if (first) first.focus();
        });
    }
    document.addEventListener('pointermove', function (e) {
        if (e.pointerType !== 'mouse' || !deskNav.matches) return;
        if (e.clientY < 14) peek(true);
        else if (navPeek && e.clientY > nav.offsetHeight + 60) peek(false);
    }, { passive: true });

    /* ---------- Ondas ---------- */
    var WAVES = {
        // painel de boas-vindas (do design)
        sb: { lines: 12, from: 'bottom', center: 0.3, peak: 0.5, spread: 0.14, gap: 0.04, sway: 0.06, ripple: 0.01, speed: 0.7 },
        st: { lines: 10, from: 'top', center: 0.72, peak: 0.45, spread: 0.14, gap: 0.045, sway: 0.06, ripple: 0.01, speed: 0.5 },
        // campos atrás de cada seção
        'f-about': { lines: 14, from: 'bottom', center: 0.78, peak: 0.42, spread: 0.2, gap: 0.022, sway: 0.08, ripple: 0.01, speed: 0.55 },
        'f-obj': { lines: 16, from: 'top', center: 0.2, peak: 0.45, spread: 0.18, gap: 0.02, sway: 0.08, ripple: 0.012, speed: 0.6 },
        'f-prog': { lines: 18, from: 'bottom', center: 0.82, peak: 0.3, spread: 0.22, gap: 0.014, sway: 0.07, ripple: 0.006, speed: 0.45 },
        'f-spk': { lines: 16, from: 'bottom', center: 0.25, peak: 0.35, spread: 0.2, gap: 0.018, sway: 0.08, ripple: 0.008, speed: 0.5 },
        'f-thx': { lines: 14, from: 'top', center: 0.7, peak: 0.5, spread: 0.18, gap: 0.03, sway: 0.08, ripple: 0.01, speed: 0.55 },
        'f-hack': { lines: 16, from: 'bottom', center: 0.5, peak: 0.55, spread: 0.2, gap: 0.03, sway: 0.1, ripple: 0.012, speed: 0.65 },
        'f-close': { lines: 14, from: 'top', center: 0.4, peak: 0.4, spread: 0.22, gap: 0.03, sway: 0.08, ripple: 0.01, speed: 0.5 },
        'f-quote': { lines: 20, from: 'bottom', center: 0.5, peak: 0.55, spread: 0.24, gap: 0.022, sway: 0.12, ripple: 0.014, speed: 0.6 },
        'f-num': { lines: 14, from: 'top', center: 0.5, peak: 0.4, spread: 0.3, gap: 0.03, sway: 0.1, ripple: 0.01, speed: 0.5 }
    };

    // movimento contínuo das ondas, só com o tempo (a rolagem não mexe nelas):
    // mais balanço lateral e mais ondulação do que o desenho original
    var SWAY = 1.9, RIPPLE = 2.1;

    function wavePath(o, i, s, amp, off) {
        var k = o.lines > 1 ? i / (o.lines - 1) : 0;
        var base = 0.96 - i * o.gap;
        var h = o.peak * (1 - 0.55 * k) * amp;
        var w = o.spread * (1 + 1.6 * k);
        var cx = o.center + off + o.sway * SWAY * (Math.sin(s * 0.35 + k * 1.3) * 0.75 + Math.sin(s * 0.21 - k * 0.8) * 0.25);
        var rp = o.ripple * RIPPLE * (0.6 + 0.4 * amp);
        var d = '';
        for (var j = 0; j <= 64; j++) {
            var x = j / 64;
            var g = Math.exp(-Math.pow((x - cx) / w, 2));
            var y = base - h * g + rp * Math.sin(x * 9 + s * 0.9 + k * 2.4) + rp * 0.6 * Math.sin(x * 4.3 - s * 0.6 + k * 4);
            if (o.from === 'top') y = 1 - y;
            d += (j ? 'L' : 'M') + (x * 1000).toFixed(1) + ' ' + (y * 1000).toFixed(1);
        }
        return d;
    }

    var NS = 'http://www.w3.org/2000/svg';
    var waves = $$('[data-wave]').map(function (svg) {
        var cfg = WAVES[svg.getAttribute('data-wave')];
        var paths = [];
        for (var i = 0; i < cfg.lines; i++) {
            var p = document.createElementNS(NS, 'path');
            p.setAttribute('d', wavePath(cfg, i, 0, 1, 0));
            svg.appendChild(p);
            paths.push(p);
        }
        return {
            svg: svg, cfg: cfg, paths: paths, visible: true,
            sec: svg.closest('[data-field]'),
            energy: 0, off: 0, offT: 0, seed: Math.random() * 6.28
        };
    });

    function wavesOf(sec) {
        return waves.filter(function (w) { return w.sec === sec; });
    }

    /* ---------- Cursor e clique nas seções ---------- */
    var NO_RIPPLE = 'a, button, input, select, textarea, label, [role="tab"], [role="tablist"], .coin-agenda-scroll, ' +
        '.coin-day, .coin-track, .coin-speaker, .coin-sponsor, .coin-hack, .coin-about__panel';
    var mouse = { x: 0, y: 0 };
    document.addEventListener('pointermove', function (e) {
        mouse.x = e.clientX / window.innerWidth - 0.5;
        mouse.y = e.clientY / window.innerHeight - 0.5;
    }, { passive: true });

    $$('[data-field]').forEach(function (sec) {
        var own = wavesOf(sec);

        sec.addEventListener('pointermove', function (e) {
            if (e.pointerType !== 'mouse') return;
            own.forEach(function (w) {
                var r = w.svg.getBoundingClientRect();
                var px = (e.clientX - r.left) / r.width;
                w.offT = clamp((px - w.cfg.center) * 0.35, -0.3, 0.3);
            });
        });
        sec.addEventListener('pointerleave', function () {
            own.forEach(function (w) { w.offT = 0; });
        });

        // clique: anel + puxão nas ondas em direção ao ponto. Só no fundo: em
        // botões, links, abas, cartões e na agenda o toque é para usar a coisa,
        // não para disparar a animação (no celular isso confundia)
        sec.addEventListener('pointerdown', function (e) {
            if (reduce || e.button > 0) return;
            if (e.target.closest(NO_RIPPLE)) return;
            var r = sec.getBoundingClientRect();
            for (var n = 0; n < 2; n++) {
                var ring = document.createElement('span');
                ring.className = 'coin-ripple';
                ring.style.left = (e.clientX - r.left) + 'px';
                ring.style.top = (e.clientY - r.top) + 'px';
                if (n) ring.style.animationDelay = '140ms';
                sec.appendChild(ring);
                ring.addEventListener('animationend', function () { this.remove(); });
            }
            own.forEach(function (w) {
                var rr = w.svg.getBoundingClientRect();
                var px = (e.clientX - rr.left) / rr.width;
                w.offT = clamp(px - w.cfg.center, -0.45, 0.45);
                w.energy = Math.min(w.energy + 0.9, 2.2);
            });
        });
    });

    /* ---------- Entrada de conteúdo + visibilidade ---------- */
    var reveals = $$('.coin-reveal');
    var canIO = 'IntersectionObserver' in window;
    if (reduce || !canIO) {
        reveals.forEach(function (el) { el.classList.add('is-in'); });
    } else {
        var io = new IntersectionObserver(function (entries) {
            entries.forEach(function (e) {
                if (!e.isIntersecting) return;
                var el = e.target;
                el.style.setProperty('--reveal-delay', (Number(el.getAttribute('data-delay')) || 0) + 'ms');
                el.classList.add('is-in');
                io.unobserve(el);
            });
        }, { threshold: 0.12, rootMargin: '0px 0px -6% 0px' });
        reveals.forEach(function (el) { io.observe(el); });
    }

    /* ---------- Frase do tema: cada palavra acende com a rolagem ---------- */
    var quotes = $$('[data-scrollquote]').map(function (el) {
        var words = el.textContent.trim().split(/\s+/);
        el.setAttribute('aria-label', words.join(' '));
        el.textContent = '';
        var spans = words.map(function (w, i) {
            var sp = document.createElement('span');
            sp.className = 'w';
            sp.setAttribute('aria-hidden', 'true');
            sp.textContent = w;
            el.appendChild(sp);
            if (i < words.length - 1) el.appendChild(document.createTextNode(' '));
            return sp;
        });
        return { el: el, sec: el.closest('.coin-interlude') || el, spans: spans, last: -1 };
    });

    /* ---------- Números do evento: contam conforme a rolagem ---------- */
    var counters = $$('[data-count]').map(function (el) {
        return { el: el, to: Number(el.getAttribute('data-count')) || 0, suffix: el.getAttribute('data-suffix') || '', last: -1 };
    });
    var numbersBox = $('[data-numbers]');

    var marquee = $('.coin-marquee');
    var mq = marquee ? { el: marquee, track: $('.coin-marquee__track', marquee), x: 0, hover: false, visible: true } : null;
    if (mq) {
        mq.el.addEventListener('pointerenter', function () { mq.hover = true; });
        mq.el.addEventListener('pointerleave', function () { mq.hover = false; });
        mq.el.addEventListener('focusin', function () { mq.hover = true; });
        mq.el.addEventListener('focusout', function () { mq.hover = false; });
    }

    if (canIO) {
        var vio = new IntersectionObserver(function (entries) {
            entries.forEach(function (e) {
                waves.forEach(function (w) { if (w.svg === e.target) w.visible = e.isIntersecting; });
                if (mq && mq.el === e.target) mq.visible = e.isIntersecting;
            });
        }, { rootMargin: '100px 0px' });
        waves.forEach(function (w) { vio.observe(w.svg); });
        if (mq) vio.observe(mq.el);
    }

    /* ---------- Abas da agenda ---------- */
    var tabs = $$('.coin-tabs__tab');
    var ind = $('.coin-tabs__ind');
    var tabsBox = $('.coin-tabs');
    var current = 0;
    // o indicador segue a aba pela posição real dela (a faixa pode rolar para o lado
    // quando há muitos dias) e a aba escolhida é trazida para a vista
    function placeInd(smooth) {
        var t = tabs[current];
        if (!ind || !t) return;
        ind.style.width = t.offsetWidth + 'px';
        ind.style.transform = 'translateX(' + (t.offsetLeft - ind.offsetLeft) + 'px)';
        if (tabsBox.scrollWidth > tabsBox.clientWidth + 1) {
            var left = t.offsetLeft - (tabsBox.clientWidth - t.offsetWidth) / 2;
            if (tabsBox.scrollTo) tabsBox.scrollTo({ left: left, behavior: smooth && !reduce ? 'smooth' : 'auto' });
            else tabsBox.scrollLeft = left;
        }
    }
    function pick(i, focus) {
        current = i;
        tabs.forEach(function (t, j) {
            var on = i === j;
            t.setAttribute('aria-selected', String(on));
            t.tabIndex = on ? 0 : -1;
            var panel = document.getElementById(t.getAttribute('aria-controls'));
            panel.hidden = !on;
            if (on) {
                panel.classList.remove('is-swapping');
                void panel.offsetWidth;
                panel.classList.add('is-swapping');
            }
        });
        placeInd(true);
        if (focus) tabs[i].focus({ preventScroll: true });
    }
    if (tabs.length) {
        placeInd(false);
        window.addEventListener('resize', function () { placeInd(false); });
        // as fontes podem mudar a largura das abas depois de carregar
        if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { placeInd(false); });
    }
    tabs.forEach(function (t, i) {
        t.addEventListener('click', function () { pick(i); });
        t.addEventListener('keydown', function (e) {
            var n = tabs.length;
            if (e.key === 'ArrowRight') { e.preventDefault(); pick((i + 1) % n, true); }
            if (e.key === 'ArrowLeft') { e.preventDefault(); pick((i - 1 + n) % n, true); }
        });
    });
    tabs.slice(1).forEach(function (t) { document.getElementById(t.getAttribute('aria-controls')).hidden = true; });

    // cartão do dia: abre a agenda daquele dia e rola até ela
    $$('[data-dia-link]').forEach(function (a) {
        a.addEventListener('click', function (e) {
            var i = Number(a.getAttribute('data-dia-link'));
            if (!tabs[i]) return;                       // um dia só: o link âncora já resolve
            e.preventDefault();
            pick(i);
            (tabsBox || tabs[i]).scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' });
        });
    });

    /* ---------- Link ativo na navegação ---------- */
    if (canIO) {
        var links = {};
        $$('.coin-nav__links a[href^="#"]:not(.coin-btn)', nav).forEach(function (a) { links[a.getAttribute('href').slice(1)] = a; });
        var sio = new IntersectionObserver(function (entries) {
            entries.forEach(function (e) {
                var a = links[e.target.id];
                if (a) a.classList.toggle('is-active', e.isIntersecting);
            });
        }, { rootMargin: '-45% 0px -50% 0px' });
        Object.keys(links).forEach(function (id) { var s = document.getElementById(id); if (s) sio.observe(s); });
    }

    /* ---------- Esc fecha o modal ---------- */
    document.addEventListener('keydown', function (e) {
        if (e.key !== 'Escape') return;
        var m = $('.coin-modal:target');
        if (m) location.hash = $('.coin-modal__backdrop', m).getAttribute('href');
    });

    /* ---------- Laço de animação ---------- */
    var bar = $('.coin-progress');
    var hero = $('[data-fx="hero"]');
    var heroContent = $('[data-fx="heroContent"]');
    var orb = $('[data-fx="orb"]');
    var orb2 = $('[data-fx="orb2"]');
    var cue = $('[data-fx="cue"]');

    /* ---------- Hero: grãos que se soltam do globo ----------
       Alguns pontinhos amarelos se desprendem da borda do globo e sobem
       devagar até sumir. Cada um nasce num ponto do arco e se afasta para
       fora e para cima; a animação em si é CSS (coin-dust). */
    var dust = $('[data-fx="dust"]');
    // ângulos (a partir do topo, em radianos) em que a borda do globo aparece na tela:
    // no computador o topo fica escondido e só as laterais do arco são visíveis
    function visibleArc() {
        var ob = dust.parentElement.getBoundingClientRect();
        var st = (hero || document.body).getBoundingClientRect();
        var R = ob.width / 2, cx = ob.left + R, cy = ob.top + ob.height / 2;
        var top = st.top + nav.offsetHeight + 24, bottom = st.top + st.height * 0.7, vw = window.innerWidth;
        var ok = [];
        for (var a = -1.55; a <= 1.55; a += 0.01) {
            var x = cx + R * Math.sin(a), y = cy - R * Math.cos(a);
            if (y > top && y < bottom && x > 8 && x < vw - 8) ok.push(a);
        }
        return ok.length ? ok : null;
    }
    if (dust && !reduce) {
        var nDust = window.innerWidth < 640 ? 14 : 28;
        var arc = visibleArc();
        for (var di = 0; di < nDust; di++) {
            var ang = arc ? arc[Math.floor(Math.random() * arc.length)] : (Math.random() * 2 - 1) * 0.62;
            var sp = document.createElement('span');
            var dist = 90 + Math.random() * 170;
            sp.style.setProperty('--x', (50 + 50 * Math.sin(ang)).toFixed(2) + '%');
            sp.style.setProperty('--y', (50 - 50 * Math.cos(ang) + Math.random() * 1.2).toFixed(2) + '%');
            sp.style.setProperty('--dx', (Math.sin(ang) * dist).toFixed(1) + 'px');
            sp.style.setProperty('--dy', (-Math.cos(ang) * dist - 40 - Math.random() * 60).toFixed(1) + 'px');
            sp.style.setProperty('--s', (3 + Math.random() * 3.5).toFixed(1) + 'px');
            sp.style.setProperty('--o', (0.7 + Math.random() * 0.3).toFixed(2));
            var dur = 8 + Math.random() * 7;
            sp.style.setProperty('--d', dur.toFixed(2) + 's');
            sp.style.setProperty('--delay', (-Math.random() * dur).toFixed(2) + 's');
            dust.appendChild(sp);
        }
    }

    /* ---------- Hero: paralaxe leve na rolagem ----------
       O globo desce mais devagar que a página e cresce um pouco; o texto
       sobe de leve e esmaece. Com mouse, os dois seguem o cursor de leve. */
    function heroMotion(sy, vh) {
        var p = clamp(sy / Math.max(1, hero.offsetHeight), 0, 1);
        var e = ease(p);
        if (heroContent) {
            heroContent.style.transform = 'translate3d(' + (cur.x * -10).toFixed(2) + 'px,' + (-e * 48).toFixed(1) + 'px,0)';
            heroContent.style.opacity = (1 - e * 0.85).toFixed(3);
        }
        if (cue) cue.style.opacity = (1 - clamp(p * 5, 0, 1)).toFixed(3);
        if (orb) orb.style.transform = 'translate3d(' + (cur.x * 36).toFixed(2) + 'px,' + (cur.y * 24 + sy * 0.28).toFixed(2) + 'px,0) scale(' + (1 + e * 0.06).toFixed(4) + ')';
    }

    /* ---------- Cor da página conforme a rolagem ----------
       Cada seção declara data-theme. O fundo e as cores de texto, títulos,
       linhas e ondas são misturados entre a seção atual e a próxima à medida
       que a próxima sobe pela tela, então não há corte seco entre elas. */
    var THEMES = {
        cobalt: { bg: [29, 39, 180], fg: [255, 255, 255], heading: [246, 223, 120], line: [246, 223, 120], wave: [255, 255, 255], waveO: 0.22, focus: [246, 223, 120], aurora: 0.45 },
        paper: { bg: [251, 250, 246], fg: [12, 12, 20], heading: [29, 39, 180], line: [12, 12, 20], wave: [29, 39, 180], waveO: 0.16, focus: [12, 12, 20], aurora: 0 },
        sun: { bg: [246, 223, 120], fg: [12, 12, 20], heading: [12, 12, 20], line: [12, 12, 20], wave: [29, 39, 180], waveO: 0.22, focus: [12, 12, 20], aurora: 0 },
        ink: { bg: [12, 12, 20], fg: [255, 255, 255], heading: [246, 223, 120], line: [246, 223, 120], wave: [246, 223, 120], waveO: 0.3, focus: [246, 223, 120], aurora: 0.12 },
        // interlúdio dos números; também serve de cor intermediária (ver VIA)
        violet: { bg: [77, 40, 255], fg: [255, 255, 255], heading: [246, 223, 120], line: [246, 223, 120], wave: [255, 255, 255], waveO: 0.22, focus: [246, 223, 120], aurora: 0.3 }
    };
    /* Misturar cores opostas em linha reta passa por cinza/oliva (amarelo + azul,
       preto + amarelo, branco + preto). Nesses pares a troca passa por cores da
       marca no meio do caminho, então o fundo nunca fica "sujo". */
    var VIA = {
        'cobalt|sun': ['paper'],
        'ink|sun': ['violet', 'paper'],
        'ink|paper': ['cobalt']
    };
    function themePath(an, bn) {
        var key = [an, bn].sort().join('|');
        var via = (VIA[key] || []).slice();
        if (an > bn) via.reverse();
        return [an].concat(via, [bn]).map(function (n) { return THEMES[n]; });
    }
    var themed = $$('[data-theme]').filter(function (el) {
        if (reduce && el.hasAttribute('data-theme-motion')) return false;
        return THEMES[el.getAttribute('data-theme')];
    });
    var rootStyle = document.documentElement.style;
    var themeMeta = $('meta[name="theme-color"]');
    var lastThemeKey = '';

    // frase e números seguem a rolagem (para frente e para trás); sem movimento, ficam prontos
    function scrollText(vh) {
        quotes.forEach(function (q) {
            // a frase fica fixa (sticky) enquanto a seção passa: o progresso é o
            // quanto da seção já rolou, do topo a 40% da tela até o fim do trecho fixo
            var r = q.sec.getBoundingClientRect();
            if (r.bottom < -vh || r.top > vh * 2) return;
            var p = reduce ? 1 : clamp((vh * 0.4 - r.top) / Math.max(r.height - vh * 0.6, 1), 0, 1);
            var key = Math.round(p * 400);
            if (key === q.last) return;
            q.last = key;
            var n = q.spans.length;
            q.spans.forEach(function (sp, i) {
                sp.style.setProperty('--lit', clamp(p * (n + 1.5) - i, 0, 1).toFixed(3));
            });
        });
        if (numbersBox && counters.length) {
            var rb = numbersBox.getBoundingClientRect();
            if (rb.bottom < -vh || rb.top > vh * 2) return;
            var pc = reduce ? 1 : ease(clamp((vh * 0.95 - rb.top) / (vh * 0.55), 0, 1));
            counters.forEach(function (c) {
                var v = Math.round(c.to * pc);
                if (v === c.last) return;
                c.last = v;
                c.el.textContent = v + c.suffix;
            });
        }
    }

    function lerpC(a, b, t) {
        return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
    }
    function mixC(a, b, t) {
        var c = lerpC(a, b, t);
        return 'rgb(' + Math.round(c[0]) + ',' + Math.round(c[1]) + ',' + Math.round(c[2]) + ')';
    }
    function lum(c) {
        return (0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]) / 255;
    }

    function paintTheme(vh) {
        if (!themed.length) return;
        var probe = vh * 0.55;      // linha de leitura um pouco abaixo do meio da tela
        var zone = vh * 0.45;       // distância em que a troca acontece
        var i = 0;
        for (var k = 0; k < themed.length; k++) {
            if (themed[k].getBoundingClientRect().top <= probe) i = k;
        }
        var an = themed[i].getAttribute('data-theme');
        var nextEl = themed[i + 1];
        var bn = nextEl ? nextEl.getAttribute('data-theme') : an;
        var t = 0;
        if (nextEl) {
            var nt = nextEl.getBoundingClientRect().top;   // a próxima seção subindo
            // uma seção pode pedir uma troca mais curta (a marca do hero troca por baixo da explosão)
            var zAttr = nextEl.getAttribute('data-theme-zone');
            var zn = zAttr ? vh * Number(zAttr) : zone;
            t = clamp((probe + zn - nt) / zn, 0, 1);
            t = t * t * (3 - 2 * t);                        // smoothstep
        }
        var key = i + ':' + t.toFixed(3);
        if (key === lastThemeKey) return;
        lastThemeKey = key;
        // trecho do caminho (com as cores intermediárias) em que estamos
        var path = themePath(an, bn);
        var segs = path.length - 1;
        var f = t * segs;
        var sIdx = Math.min(Math.floor(f), segs - 1);
        var a = path[sIdx];
        var b = path[sIdx + 1] || a;
        t = segs ? f - sIdx : 0;
        // o fundo muda devagar; o texto só vira quando o fundo cruza de escuro
        // para claro (ou o contrário), numa janela curta: assim ele nunca fica
        // num tom intermediário apagado em cima de um fundo intermediário
        var tt = t;
        if (Math.abs(lum(a.bg) - lum(b.bg)) > 0.3) {
            tt = clamp((t - 0.4) / 0.2, 0, 1);
            tt = tt * tt * (3 - 2 * tt);
        }
        rootStyle.setProperty('--bg', mixC(a.bg, b.bg, t));
        // fundo claro: logo e botão do menu trocam para a versão azul
        nav.classList.toggle('is-light', lum(lerpC(a.bg, b.bg, t)) > 0.6);
        rootStyle.setProperty('--fg', mixC(a.fg, b.fg, tt));
        rootStyle.setProperty('--heading', mixC(a.heading, b.heading, tt));
        rootStyle.setProperty('--line', mixC(a.line, b.line, tt));
        rootStyle.setProperty('--wave', mixC(a.wave, b.wave, tt));
        rootStyle.setProperty('--ripple', mixC(a.line, b.line, tt));
        rootStyle.setProperty('--focus', mixC(a.focus, b.focus, tt));
        rootStyle.setProperty('--wave-o', (a.waveO + (b.waveO - a.waveO) * t).toFixed(3));
        rootStyle.setProperty('--aurora', (a.aurora + (b.aurora - a.aurora) * t).toFixed(3));
        if (themeMeta) themeMeta.setAttribute('content', mixC(a.bg, b.bg, t));
    }
    var cur = { x: 0, y: 0 };
    var last = performance.now();
    var lastY = window.scrollY || 0;
    var phase = 0;   // relógio das ondas (só o tempo: a rolagem não mexe nelas)
    var WAVE_SPEED = 1.5;

    function frame(now) {
        var dt = Math.min((now - last) / 1000, 0.05);
        last = now;
        var vh = window.innerHeight || 800;
        var sy = window.scrollY || 0;
        var docH = Math.max(1, document.documentElement.scrollHeight - vh);
        var vy = sy - lastY;
        lastY = sy;

        bar.style.transform = 'scaleX(' + (sy / docH).toFixed(4) + ')';
        nav.classList.toggle('is-scrolled', sy > 24);
        nav.classList.toggle('is-tucked', deskNav.matches && sy > 24 && !navPeek && !nav.classList.contains('is-open'));
        paintTheme(vh);
        scrollText(vh);
        if (reduce) return;

        phase += dt * WAVE_SPEED;

        // ondas de todas as seções
        waves.forEach(function (w) {
            w.off += (w.offT - w.off) * 0.06;
            w.energy *= 0.965;
            if (!w.visible) return;
            // a altura respira devagar, cada campo no seu ritmo
            var amp = (1 + w.energy) * (1 + 0.16 * Math.sin(phase * 0.42 + w.seed));
            for (var i = 0; i < w.paths.length; i++) {
                w.paths[i].setAttribute('d', wavePath(w.cfg, i, phase * w.cfg.speed, amp, w.off));
            }
        });


        // esteira de patrocinadores: para no hover, acelera com a rolagem
        if (mq && mq.visible) {
            var half = mq.track.scrollWidth / 2;
            if (!mq.hover) mq.x += dt * 50 + Math.abs(vy) * 0.6;
            if (half > 0) mq.track.style.transform = 'translate3d(' + (-(mq.x % half)).toFixed(1) + 'px,0,0)';
        }

        cur.x += (mouse.x - cur.x) * 0.05;
        cur.y += (mouse.y - cur.y) * 0.05;

        if (hero && !reduce && sy < hero.offsetHeight * 1.2) heroMotion(sy, vh);

        if (orb2) {
            var r2 = orb2.getBoundingClientRect();
            if (r2.top < vh && r2.bottom > 0) {
                var p2 = clamp((vh - r2.top) / (vh + r2.height), 0, 1);
                orb2.style.transform = 'translate3d(' + (cur.x * 30).toFixed(2) + 'px,' + ((0.5 - p2) * 120).toFixed(1) + 'px,0)';
            }
        }
    }

    function loop(now) {
        if (!document.hidden) frame(now);
        else last = now;
        requestAnimationFrame(loop);
    }
    requestAnimationFrame(loop);
})();
