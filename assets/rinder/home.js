const header = document.querySelector('.rinder-header');
const menu = header.querySelector('.rinder-menu-toggle');
const navigation = header.querySelector('#rinder-nav');

menu.addEventListener('click', () => {
  menu.setAttribute('aria-expanded', String(menu.getAttribute('aria-expanded') === 'false'));
});
navigation.addEventListener('click', (event) => {
  if (event.target.closest('a')) menu.setAttribute('aria-expanded', 'false');
});
header.addEventListener('keydown', (event) => {
  if (event.key === 'Escape' && menu.getAttribute('aria-expanded') === 'true') {
    menu.setAttribute('aria-expanded', 'false');
    menu.focus();
  }
});

const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
if ('IntersectionObserver' in window && !reducedMotion.matches) {
  const observer = new IntersectionObserver((entries) => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      observer.unobserve(entry.target);

      if (!reducedMotion.matches) entry.target.classList.add('rinder-reveal');
    }
  }, { threshold: 0.15 });

  const revealTargets = ['#inicio h1', '.rinder-card'];
  for (const id of ['empresa', 'solucoes', 'tecnologia', 'metodologia', 'planos', 'perguntas', 'contato']) {
    const heading = document.querySelector(`#${id} h2`);
    if (heading) observer.observe(heading);
  }
  document.querySelectorAll(revealTargets.join(', ')).forEach((element) => observer.observe(element));
}

const support = document.querySelector('.rinder-support');
support.addEventListener('keydown', (event) => {
  if (event.key === 'Escape' && support.open) {
    support.open = false;
    support.querySelector('summary').focus();
  }
});

const contactForm = document.querySelector('.rinder-contact-form');
const submitContact = contactForm.querySelector('button[type="submit"]');
const contactStatus = contactForm.querySelector('.rinder-form-status');

contactForm.addEventListener('submit', async (event) => {
  event.preventDefault();
  submitContact.disabled = true;
  contactStatus.textContent = 'Enviando sua solicitação…';

  try {
    const response = await fetch(contactForm.action, {
      method: 'POST',
      body: new URLSearchParams(new FormData(contactForm)),
      headers: { Accept: 'application/json' }
    });
    const result = await response.json();
    contactStatus.textContent = result.message;
    if (response.ok) contactForm.reset();
  } catch {
    contactStatus.textContent = 'Não foi possível enviar agora. Tente novamente.';
  } finally {
    submitContact.disabled = false;
    contactStatus.tabIndex = -1;
    contactStatus.focus();
  }
});
