/*
=====================================================================
 My Kitchen Baking - static/js/app.js
---------------------------------------------------------------------
 Client-side features shared by ALL pages:

 1. Dark / light mode  -> toggle button + localStorage persistence
 2. Clock & date       -> compact clock next to the language switcher,
                          updates every second, uses the calendar of
                          the ACTIVE language:
                            fa -> Persian (Jalali)  calendar
                            ar -> Islamic (Hijri, Umm al-Qura)
                            en/de -> Gregorian
                          Formatting (digits, month names, weekday)
                          is fully localized via Intl.
 3. Toast messages     -> auto-hide + manual close button
 4. Confirm dialogs    -> data-confirm attribute on <form>
 5. Language tabs      -> used by the recipe form in the panel
 6. Help buttons       -> "?" buttons in the panel open a dialog with
                          per-page instructions
=====================================================================
*/
(function () {
    'use strict';

    var root = document.documentElement;
    var LANG = root.getAttribute('lang') || 'en';

    /* ------------------------- 1. Theme ---------------------------- */
    var themeBtn = document.getElementById('theme-toggle');
    if (themeBtn) {
        themeBtn.addEventListener('click', function () {
            var current = root.getAttribute('data-theme') === 'dark' ? 'dark' : 'light';
            var next = current === 'dark' ? 'light' : 'dark';
            root.setAttribute('data-theme', next);
            try { localStorage.setItem('theme', next); } catch (e) { /* private mode */ }
        });
    }

    /* ------------------- 1b. Language dropdown --------------------- */
    var langMenu = document.getElementById('lang-menu');
    var langToggle = document.getElementById('lang-toggle');
    if (langMenu && langToggle) {
        var closeLang = function () {
            langMenu.classList.remove('open');
            langToggle.setAttribute('aria-expanded', 'false');
        };
        langToggle.addEventListener('click', function (e) {
            e.stopPropagation();
            var open = langMenu.classList.toggle('open');
            langToggle.setAttribute('aria-expanded', open ? 'true' : 'false');
        });
        document.addEventListener('click', function (e) {
            if (!langMenu.contains(e.target)) closeLang();
        });
        document.addEventListener('keydown', function (e) {
            if (e.key === 'Escape') closeLang();
        });
    }

    /* ---------------------- 2. Clock & date ------------------------ */
    var CAL_BY_LANG = {
        fa: 'persian',           // Jalali calendar
        ar: 'islamic-umalqura',  // Hijri calendar
        en: 'gregory',
        de: 'gregory'
    };
    var LOCALE_BY_LANG = { fa: 'fa-IR', ar: 'ar-SA', en: 'en-GB', de: 'de-DE' };

    var calendar = CAL_BY_LANG[LANG] || 'gregory';
    var locale = LOCALE_BY_LANG[LANG] || 'en-GB';

    var timeEl = document.getElementById('clock-time');
    var dateEl = document.getElementById('clock-date');

    function pad(n) { return n < 10 ? '0' + n : '' + n; }

    function updateClock() {
        var now = new Date();

        // Time: HH:MM:SS (digits localized per language by the browser)
        var timeStr = pad(now.getHours()) + ':' + pad(now.getMinutes()) + ':' + pad(now.getSeconds());

        // Date: calendar of the active language, with try/catch fallback
        var dateStr;
        try {
            dateStr = new Intl.DateTimeFormat(locale + '-u-ca-' + calendar, {
                weekday: 'long', year: 'numeric', month: 'long', day: 'numeric'
            }).format(now);
        } catch (e) {
            dateStr = new Intl.DateTimeFormat(locale, {
                weekday: 'long', year: 'numeric', month: 'long', day: 'numeric'
            }).format(now);
        }

        if (timeEl) timeEl.textContent = timeStr;
        if (dateEl) dateEl.textContent = dateStr;
    }

    updateClock();
    setInterval(updateClock, 1000);

    /* Localize every .card-date element (recipe dates) in same calendar */
    var isoDates = document.querySelectorAll('.card-date[data-iso]');
    if (isoDates.length) {
        isoDates.forEach(function (el) {
            var d = new Date(el.getAttribute('data-iso'));
            if (isNaN(d.getTime())) return;
            try {
                el.textContent = new Intl.DateTimeFormat(locale + '-u-ca-' + calendar, {
                    year: 'numeric', month: 'long', day: 'numeric'
                }).format(d);
            } catch (e) {
                el.textContent = new Intl.DateTimeFormat(locale, {
                    year: 'numeric', month: 'long', day: 'numeric'
                }).format(d);
            }
        });
    }

    /* ----------------------- 3. Toasts ----------------------------- */
    document.querySelectorAll('.toast').forEach(function (toast) {
        var timer = setTimeout(hide, 4000);
        var closeBtn = toast.querySelector('.toast-close');
        function hide() {
            clearTimeout(timer);
            toast.classList.add('toast--hiding');
            setTimeout(function () { toast.remove(); }, 350);
        }
        if (closeBtn) closeBtn.addEventListener('click', hide);
    });

    /* -------------------- 4. Confirm dialogs ----------------------- */
    document.querySelectorAll('form[data-confirm]').forEach(function (form) {
        form.addEventListener('submit', function (e) {
            if (!window.confirm(form.getAttribute('data-confirm'))) {
                e.preventDefault();
            }
        });
    });

    /* -------------------- 5. Language tabs ------------------------- */
    var tabsWrap = document.querySelector('[data-lang-tabs]');
    if (tabsWrap) {
        var buttons = tabsWrap.querySelectorAll('.tab-btn');
        var panels = tabsWrap.querySelectorAll('.tab-panel');
        buttons.forEach(function (btn) {
            btn.addEventListener('click', function () {
                var code = btn.getAttribute('data-tab');
                buttons.forEach(function (b) { b.classList.remove('tab-btn--active'); });
                panels.forEach(function (p) { p.classList.remove('tab-panel--active'); });
                btn.classList.add('tab-btn--active');
                var panel = tabsWrap.querySelector('[data-tab-panel="' + code + '"]');
                if (panel) panel.classList.add('tab-panel--active');
            });
        });
    }

    /* -------------------- 6. Help buttons -------------------------- */
    var helpDialog = document.getElementById('help-dialog');
    if (helpDialog && typeof helpDialog.showModal === 'function') {
        var helpTitle = document.getElementById('help-dialog-title');
        var helpBody = document.getElementById('help-dialog-body');
        var helpClose = document.getElementById('help-dialog-close');

        document.querySelectorAll('.help-btn[data-help-target]').forEach(function (btn) {
            btn.addEventListener('click', function () {
                var source = document.getElementById(btn.getAttribute('data-help-target'));
                if (!source) return;
                if (helpTitle) {
                    helpTitle.textContent = btn.getAttribute('title') || '?';
                }
                if (helpBody) {
                    helpBody.innerHTML = source.innerHTML;
                }
                helpDialog.showModal();
            });
        });

        if (helpClose) {
            helpClose.addEventListener('click', function () { helpDialog.close(); });
        }
        // Click on the backdrop closes the dialog too.
        helpDialog.addEventListener('click', function (e) {
            if (e.target === helpDialog) helpDialog.close();
        });
    }
})();
