(() => {
  // Webflow scripts are omitted from the local snapshot. Restore only the
  // navigation and FAQ interactions needed to browse the archived pages.
  document.querySelectorAll('.w-dropdown').forEach((dropdown) => {
    const toggle = dropdown.querySelector(':scope > .w-dropdown-toggle');
    const menu = dropdown.querySelector(':scope > .w-dropdown-list');
    if (!toggle || !menu) return;
    toggle.setAttribute('role', 'button');
    toggle.setAttribute('tabindex', '0');
    toggle.setAttribute('aria-expanded', 'false');
    const activate = () => {
      const open = !menu.classList.contains('w--open');
      menu.classList.toggle('w--open', open);
      toggle.setAttribute('aria-expanded', String(open));
    };
    toggle.addEventListener('click', activate);
    toggle.addEventListener('keydown', (event) => {
      if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); activate(); }
      if (event.key === 'Escape') { menu.classList.remove('w--open'); toggle.setAttribute('aria-expanded', 'false'); }
    });
  });

  document.querySelectorAll('[data-accordion-toggle]').forEach((toggle) => {
    const item = toggle.parentElement;
    const bottom = item?.querySelector('.accordion-css__item-bottom');
    if (!bottom) return;
    const setOpen = (open) => {
      item.dataset.accordionStatus = open ? 'active' : 'not-active';
      toggle.setAttribute('aria-expanded', String(open));
      bottom.style.display = open ? 'block' : 'none';
    };
    toggle.setAttribute('role', 'button');
    toggle.setAttribute('tabindex', '0');
    setOpen(item.dataset.accordionStatus === 'active');
    const activate = () => setOpen(toggle.getAttribute('aria-expanded') !== 'true');
    toggle.addEventListener('click', activate);
    toggle.addEventListener('keydown', (event) => {
      if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); activate(); }
    });
  });

  document.querySelectorAll('form[data-snapshot-disabled]').forEach((form) => {
    form.addEventListener('submit', (event) => event.preventDefault());
  });

  const burger = document.querySelector('.nav-new_burger');
  const nav = document.querySelector('.nav-new_menu');
  if (!burger || !nav) return;
  const mobile = document.createElement('div');
  mobile.className = 'snapshot-mobile-nav';
  mobile.hidden = true;
  mobile.setAttribute('role', 'dialog');
  mobile.setAttribute('aria-label', 'Navigation');
  const header = document.createElement('div');
  header.className = 'snapshot-mobile-header';
  const title = document.createElement('strong');
  title.textContent = 'Menu';
  const close = document.createElement('button');
  close.type = 'button'; close.textContent = '×'; close.setAttribute('aria-label', 'Close menu');
  header.append(title, close); mobile.append(header);
  nav.querySelectorAll(':scope > .w-dropdown').forEach((dropdown) => {
    const heading = dropdown.querySelector(':scope > .w-dropdown-toggle');
    const menu = dropdown.querySelector(':scope > .w-dropdown-list');
    if (!heading || !menu) return;
    const details = document.createElement('details');
    const summary = document.createElement('summary');
    summary.textContent = heading.textContent.trim();
    details.append(summary);
    const seen = new Set();
    menu.querySelectorAll('a[href]').forEach((original) => {
      const href = original.getAttribute('href');
      if (!href || seen.has(href)) return;
      const label = original.textContent.trim().replace(/\s+/g, ' ') || original.querySelector('img')?.alt;
      if (!label) return;
      seen.add(href);
      const link = document.createElement('a');
      link.href = href;
      link.textContent = label;
      details.append(link);
    });
    mobile.append(details);
  });
  const directory = document.createElement('a');
  directory.href = '/__pages'; directory.textContent = 'Все страницы'; directory.className = 'snapshot-mobile-directory';
  mobile.append(directory); document.body.append(mobile);
  burger.setAttribute('role', 'button'); burger.setAttribute('aria-label', 'Open menu');
  burger.setAttribute('aria-expanded', 'false');
  const setOpen = (open) => { mobile.hidden = !open; burger.setAttribute('aria-expanded', String(open)); if (open) close.focus(); else burger.focus(); };
  burger.addEventListener('click', (event) => { event.preventDefault(); setOpen(true); });
  burger.addEventListener('keydown', (event) => { if (event.key === ' ') { event.preventDefault(); setOpen(true); } });
  close.addEventListener('click', () => setOpen(false));
  mobile.addEventListener('keydown', (event) => { if (event.key === 'Escape') setOpen(false); });
})();
