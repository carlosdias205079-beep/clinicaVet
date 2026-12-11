document.addEventListener('DOMContentLoaded', () => {
  const root = document.documentElement;
  const sidebar = document.querySelector('.portal-sidebar');
  const menuToggle = document.querySelector('[data-menu-toggle]');

  document.querySelectorAll('a[href^="#"], [data-scroll-target]').forEach((control) => {
    control.addEventListener('click', (event) => {
      const selector = control.dataset.scrollTarget || control.getAttribute('href');
      if (!selector || selector === '#') return;
      const target = document.querySelector(selector);
      if (!target) return;
      event.preventDefault();
      target.scrollIntoView({ behavior: 'smooth', block: 'start' });
      sidebar?.classList.remove('is-open');
      menuToggle?.setAttribute('aria-expanded', 'false');
    });
  });

  menuToggle?.addEventListener('click', () => {
    const open = sidebar?.classList.toggle('is-open') || false;
    menuToggle.setAttribute('aria-expanded', String(open));
  });

  const petSearch = document.querySelector('[data-pet-search]');
  petSearch?.addEventListener('input', () => {
    const query = petSearch.value.trim().toLowerCase();
    let visible = 0;
    document.querySelectorAll('[data-pet-card]').forEach((card) => {
      const matches = (card.dataset.petName || '').includes(query);
      card.hidden = !matches;
      if (matches) visible += 1;
    });

    const grid = document.querySelector('.portal-pets-grid');
    let empty = grid?.querySelector('.portal-pet-search-empty');
    if (!empty && grid) {
      empty = document.createElement('div');
      empty.className = 'portal-empty portal-pet-search-empty';
      empty.innerHTML = '<span>⌕</span><strong>Nenhum animal encontrado</strong><p>Tente buscar pelo nome, espécie ou raça.</p>';
      grid.appendChild(empty);
    }
    if (empty) empty.hidden = visible !== 0;
  });

  document.querySelectorAll('[data-view-health]').forEach((button) => {
    button.addEventListener('click', () => {
      const healthCard = document.querySelector(button.dataset.viewHealth);
      if (!healthCard) return;
      document.querySelectorAll('.portal-pet-card').forEach((card) => card.classList.remove('is-selected'));
      button.closest('.portal-pet-card')?.classList.add('is-selected');
      healthCard.scrollIntoView({ behavior: 'smooth', block: 'start' });
      healthCard.classList.remove('is-highlighted');
      window.requestAnimationFrame(() => healthCard.classList.add('is-highlighted'));
      window.setTimeout(() => healthCard.classList.remove('is-highlighted'), 1800);
    });
  });

  document.querySelector('[data-print-health]')?.addEventListener('click', () => window.print());

  const dateField = document.querySelector('#id_data_hora_inicio');
  if (dateField) {
    const now = new Date();
    now.setMinutes(now.getMinutes() - now.getTimezoneOffset());
    dateField.min = now.toISOString().slice(0, 16);
  }

  const form = document.querySelector('.portal-request-form');
  form?.addEventListener('submit', () => {
    const submit = form.querySelector('.portal-submit');
    if (!submit) return;
    submit.disabled = true;
    submit.innerHTML = 'Enviando solicitação <span aria-hidden="true">•••</span>';
  });

  document.querySelectorAll('.portal-alert-success').forEach((alert) => {
    window.setTimeout(() => {
      alert.classList.add('is-dismissed');
      window.setTimeout(() => alert.remove(), 300);
    }, 5000);
  });

  const sections = [...document.querySelectorAll('#inicio, #meus-pets, #carteirinha, #agendamentos, #nova-solicitacao')];
  const navLinks = [...document.querySelectorAll('.portal-nav a')];
  if ('IntersectionObserver' in window) {
    const observer = new IntersectionObserver((entries) => {
      const visible = entries
        .filter((entry) => entry.isIntersecting)
        .sort((a, b) => b.intersectionRatio - a.intersectionRatio)[0];
      if (!visible) return;
      navLinks.forEach((link) => {
        link.classList.toggle('active', link.getAttribute('href') === `#${visible.target.id}`);
      });
    }, { rootMargin: '-20% 0px -60% 0px', threshold: [0.05, 0.25, 0.5] });
    sections.forEach((section) => observer.observe(section));
  }

  document.querySelectorAll('.portal-panel, .portal-stat-card').forEach((element, index) => {
    element.style.setProperty('--reveal-delay', `${Math.min(index * 45, 270)}ms`);
    element.classList.add('is-reveal-ready');
  });

  if ('IntersectionObserver' in window) {
    const revealObserver = new IntersectionObserver((entries, observer) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        entry.target.classList.add('is-revealed');
        observer.unobserve(entry.target);
      });
    }, { threshold: 0.08 });
    document.querySelectorAll('.is-reveal-ready').forEach((element) => revealObserver.observe(element));
  } else {
    document.querySelectorAll('.is-reveal-ready').forEach((element) => element.classList.add('is-revealed'));
  }
});
