/* RentIt — optional progressive-enhancement script.
   Every workflow works without this file; it only adds conveniences:
   1. Live booking duration/total preview (the server still recalculates on submit).
   2. Listing image preview and client-side type/size hint on the owner form.
   3. Show/Hide password toggles on the auth forms.
   4. Auto-submit for the browse-listing <select> filters.
   5. Close header menus on outside click or Escape.
   6. Light/dark theme toggle; the choice is remembered in this browser and
      first-time visitors follow their device setting (CSS also does this alone).
*/
(function () {
  'use strict';

  const DAY_MS = 86400000;
  const THEME_KEY = 'rentit-theme';

  function initTheme() {
    const root = document.documentElement;
    const buttons = document.querySelectorAll('[data-theme-toggle]');
    if (!buttons.length) return;

    const media = window.matchMedia ? window.matchMedia('(prefers-color-scheme: dark)') : null;
    const stored = () => {
      try {
        const value = window.localStorage.getItem(THEME_KEY);
        return value === 'light' || value === 'dark' ? value : null;
      } catch (error) {
        return null;
      }
    };
    const effective = () => root.dataset.theme || (media && media.matches ? 'dark' : 'light');
    const sync = () => {
      const dark = effective() === 'dark';
      const label = dark ? 'Switch to light theme' : 'Switch to dark theme';
      buttons.forEach((button) => {
        button.hidden = false;
        button.setAttribute('aria-label', label);
        button.setAttribute('title', label);
      });
    };

    const initial = stored();
    if (initial) root.dataset.theme = initial;
    sync();

    buttons.forEach((button) => {
      button.addEventListener('click', () => {
        const next = effective() === 'dark' ? 'light' : 'dark';
        root.dataset.theme = next;
        try {
          window.localStorage.setItem(THEME_KEY, next);
        } catch (error) {
          /* Storage can be blocked (private mode); the choice still applies to this page. */
        }
        sync();
      });
    });

    if (media) {
      const onChange = () => {
        if (!root.dataset.theme) sync();
      };
      if (typeof media.addEventListener === 'function') media.addEventListener('change', onChange);
      else if (typeof media.addListener === 'function') media.addListener(onChange);
    }
  }

  function initMenus() {
    const menus = document.querySelectorAll('details.menu');
    if (!menus.length) return;

    document.addEventListener('click', (event) => {
      menus.forEach((menu) => {
        if (menu.open && !menu.contains(event.target)) menu.open = false;
      });
    });

    document.addEventListener('keydown', (event) => {
      if (event.key !== 'Escape') return;
      menus.forEach((menu) => {
        if (!menu.open) return;
        menu.open = false;
        const summary = menu.querySelector('summary');
        if (summary) summary.focus();
      });
    });
  }

  function initJsHints() {
    document.querySelectorAll('[data-js-only]').forEach((el) => {
      el.hidden = false;
    });
  }

  function initPasswordToggles() {
    document.querySelectorAll('[data-password-toggle]').forEach((button) => {
      const input = document.getElementById(button.dataset.target);
      if (!input) return;
      button.hidden = false;
      button.addEventListener('click', () => {
        const reveal = input.type === 'password';
        input.type = reveal ? 'text' : 'password';
        button.textContent = reveal ? 'Hide' : 'Show';
        button.setAttribute('aria-label', reveal ? 'Hide password' : 'Show password');
        button.setAttribute('aria-pressed', String(reveal));
      });
    });
  }

  function initAutoSubmitFilters() {
    document.querySelectorAll('form[data-auto-submit]').forEach((form) => {
      form.querySelectorAll('select').forEach((select) => {
        select.addEventListener('change', () => {
          if (typeof form.requestSubmit === 'function') form.requestSubmit();
          else form.submit();
        });
      });
    });
  }

  function initBookingEstimate() {
    const form = document.querySelector('[data-book-form]');
    if (!form) return;

    const startInput = form.querySelector('input[name="start_date"]');
    const endInput = form.querySelector('input[name="end_date"]');
    const daysEl = form.querySelector('[data-est-days]');
    const totalEl = form.querySelector('[data-est-total]');
    const breakdownEl = form.querySelector('[data-est-breakdown]');
    const warningEl = form.querySelector('[data-est-warning]');
    const rate = Number(form.dataset.dailyRate || '0');
    if (!startInput || !endInput || !daysEl || !totalEl || !breakdownEl || !warningEl || !(rate > 0)) return;

    const money = new Intl.NumberFormat('en-IN', { maximumFractionDigits: 0 });

    function parseDate(value) {
      const parts = (value || '').split('-').map(Number);
      if (parts.length !== 3 || parts.some((part) => Number.isNaN(part))) return null;
      return Date.UTC(parts[0], parts[1] - 1, parts[2]);
    }

    function isoDate(utcMs) {
      return new Date(utcMs).toISOString().slice(0, 10);
    }

    function dayLabel(days) {
      return `${days} day${days === 1 ? '' : 's'}`;
    }

    function showWarning(message) {
      warningEl.textContent = message;
      warningEl.hidden = false;
      daysEl.textContent = '—';
      totalEl.textContent = '—';
      breakdownEl.textContent = '(pick a valid date range)';
    }

    function updateEstimate() {
      const start = parseDate(startInput.value);
      const end = parseDate(endInput.value);
      if (start !== null) endInput.min = isoDate(start + DAY_MS);
      if (start === null || end === null) {
        showWarning('Choose both a start date and an end date.');
        return;
      }
      if (end <= start) {
        showWarning('End date must be after the start date. The end date is exclusive.');
        return;
      }
      warningEl.hidden = true;
      warningEl.textContent = '';
      const days = Math.round((end - start) / DAY_MS);
      daysEl.textContent = dayLabel(days);
      totalEl.textContent = `₹${money.format(rate * days)}`;
      breakdownEl.textContent = `(₹${money.format(rate)} × ${dayLabel(days)})`;
    }

    startInput.addEventListener('input', updateEstimate);
    startInput.addEventListener('change', updateEstimate);
    endInput.addEventListener('input', updateEstimate);
    endInput.addEventListener('change', updateEstimate);
    updateEstimate();
  }

  function initUploadPreview() {
    const form = document.querySelector('form[data-upload-form]');
    if (!form) return;

    const input = form.querySelector('input[type="file"][name="image"]');
    const preview = form.querySelector('[data-upload-preview]');
    const image = form.querySelector('[data-upload-image]');
    const nameEl = form.querySelector('[data-upload-name]');
    const metaEl = form.querySelector('[data-upload-meta]');
    const errorEl = form.querySelector('[data-upload-error]');
    if (!input || !preview || !image || !nameEl || !metaEl || !errorEl) return;

    const allowedTypes = new Set(['image/jpeg', 'image/png', 'image/webp']);
    const maxBytes = Number(form.dataset.maxUpload || '0');
    const maxLabel = maxBytes > 0 ? `${(maxBytes / (1024 * 1024)).toFixed(maxBytes % (1024 * 1024) === 0 ? 0 : 1)} MB` : '';
    let previewUrl = null;

    function formatSize(bytes) {
      if (bytes >= 1024 * 1024) return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
      return `${Math.max(1, Math.round(bytes / 1024))} KB`;
    }

    function clearPreview() {
      if (previewUrl) {
        URL.revokeObjectURL(previewUrl);
        previewUrl = null;
      }
      preview.hidden = true;
      image.removeAttribute('src');
      nameEl.textContent = '';
      metaEl.textContent = '';
    }

    function setError(message) {
      input.setCustomValidity(message);
      if (message) {
        errorEl.textContent = message;
        errorEl.hidden = false;
      } else {
        errorEl.textContent = '';
        errorEl.hidden = true;
      }
    }

    input.addEventListener('change', () => {
      const file = input.files && input.files[0];
      clearPreview();
      if (!file) {
        setError('');
        return;
      }
      if (!allowedTypes.has(file.type)) {
        setError('Use a JPG, PNG or WebP image. Other file types are rejected by the server.');
        return;
      }
      if (maxBytes > 0 && file.size > maxBytes) {
        setError(`That image is ${formatSize(file.size)}. Choose a file under ${maxLabel}.`);
        return;
      }
      setError('');
      previewUrl = URL.createObjectURL(file);
      image.src = previewUrl;
      image.alt = `Preview of ${file.name}`;
      nameEl.textContent = file.name;
      metaEl.textContent = `${formatSize(file.size)} · ready to upload`;
      preview.hidden = false;
    });
  }

  function initHelpWidget() {
    const launcher = document.querySelector('[data-help-launcher]');
    const dialog = document.getElementById('help-widget');
    if (!launcher || !dialog || typeof dialog.showModal !== 'function') return;

    const frame = dialog.querySelector('[data-help-frame]');
    const closeButton = dialog.querySelector('[data-help-close]');

    launcher.addEventListener('click', (event) => {
      if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      if (frame && !frame.getAttribute('src')) {
        frame.setAttribute('src', frame.dataset.src || '/help?embed=1');
      }
      dialog.showModal();
      launcher.setAttribute('aria-expanded', 'true');
    });

    if (closeButton) closeButton.addEventListener('click', () => dialog.close());

    dialog.addEventListener('click', (event) => {
      if (event.target === dialog) dialog.close();
    });

    dialog.addEventListener('close', () => {
      launcher.setAttribute('aria-expanded', 'false');
      launcher.focus();
    });
  }

  initTheme();
  initMenus();
  initJsHints();
  initPasswordToggles();
  initAutoSubmitFilters();
  initBookingEstimate();
  initUploadPreview();
  initHelpWidget();
})();
