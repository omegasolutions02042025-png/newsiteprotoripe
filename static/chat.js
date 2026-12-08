(() => {
  const toggle = document.querySelector('.chat-toggle');
  const panel = document.querySelector('#chat-panel');
  const close = document.querySelector('.chat-close');
  const messages = document.querySelector('.chat-messages');
  const options = document.querySelector('.chat-options');
  const form = document.querySelector('.chat-form');
  const input = document.querySelector('#chat-input');
  let started = false;
  let lastFocus = null;

  function say(text, author = 'bot') {
    const bubble = document.createElement('div');
    bubble.className = `chat-message ${author}`;
    bubble.textContent = text;
    messages.append(bubble);
    messages.scrollTop = messages.scrollHeight;
  }
  function choices(items) {
    options.replaceChildren();
    form.hidden = true;
    items.forEach(({ label, action, href }) => {
      const control = document.createElement(href ? 'a' : 'button');
      control.className = 'chat-choice';
      control.textContent = label;
      if (href) {
        control.href = href;
      } else {
        control.type = 'button';
        control.addEventListener('click', () => { say(label, 'user'); options.replaceChildren(); action(); });
      }
      options.append(control);
    });
    messages.scrollTop = messages.scrollHeight;
  }
  const restartChoice = () => ({ label: 'Start again', action: start });
  function start() {
    messages.replaceChildren();
    say('Hi! Welcome. What brings you here today?');
    choices([
      { label: 'I want to hire nearshore talent', action: hire },
      { label: 'I want to estimate hiring costs', action: costs },
      { label: 'I’d like to learn more', action: explore },
    ]);
  }
  function hire() {
    say('We can help you find the right expertise. What roles or technologies are you looking for?');
    form.hidden = false;
    input.focus();
  }
  function costs() {
    say('Explore the cost of building a nearshore team with the savings calculator.');
    choices([
      { label: 'Open cost calculator ↗', href: '/staff-augmentation/nearshore-savings-calculator' },
      { label: 'I’m interested in hiring', action: hire },
      restartChoice(),
    ]);
  }
  function explore() {
    say('What would you like to explore?');
    choices([
      { label: 'Staff augmentation services', action: services },
      { label: 'Areas of expertise', action: expertise },
      { label: 'Careers', action: careers },
      restartChoice(),
    ]);
  }
  function topic(label, description, href) {
    say(description);
    choices([
      { label: `Explore ${label} ↗`, href },
      { label: 'I want to hire', action: hire },
      { label: 'Explore another topic', action: explore },
      restartChoice(),
    ]);
  }
  function services() {
    say('Which part of the process would you like to explore?');
    const serviceOptions = [
      ['Recruitment', 'Find and assess specialists who fit your team and technical needs.', '/staff-augmentation/recruitment'],
      ['Payroll & administration', 'Explore support with payroll and employment administration.', '/staff-augmentation/payroll-administration'],
      ['Hardware logistics', 'Explore how equipment and delivery can support onboarding.', '/staff-augmentation/hardware-logistics'],
      ['Talent retention', 'Explore ongoing support for engaged and successful teams.', '/staff-augmentation/talent-retention'],
      ['Talent platform', 'Explore ways to discover and review technical talent.', '/staff-augmentation'],
    ];
    choices([...serviceOptions.map(([label, description, href]) => ({ label, action: () => topic(label, description, href) })), { label: 'Back', action: explore }, restartChoice()]);
  }
  function expertise() {
    say('Which area are you interested in?');
    const areas = [
      ['Web app development', 'Explore teams building and evolving web applications.', '/expertise/web-development-expertise'],
      ['Mobile app development', 'Explore mobile teams and experiences for iOS and Android.', '/expertise/mobile-app-development'],
      ['Machine learning & AI', 'Explore solutions that use data, machine learning and AI.', '/expertise/machine-learning-ai'],
      ['Quality assurance', 'Explore quality engineering and software testing expertise.', '/expertise/quality-assurance'],
      ['Data engineering', 'Explore data architecture and pipelines, including SQL, BigQuery, Redshift and Snowflake.', '/expertise/data-engineering'],
      ['DevOps', 'Explore automation, infrastructure and delivery workflows.', '/expertise/devops'],
    ];
    choices([...areas.map(([label, description, href]) => ({ label, action: () => topic(label, description, href) })), { label: 'Back', action: explore }, restartChoice()]);
  }
  function careers() {
    say('Explore open roles and learn more about working with the team.');
    choices([{ label: 'Go to careers ↗', href: '/about-us/careers' }, { label: 'Back', action: explore }, restartChoice()]);
  }
  function setOpen(open) {
    panel.hidden = !open;
    toggle.setAttribute('aria-expanded', String(open));
    if (open) {
      lastFocus = document.activeElement;
      if (!started) { started = true; start(); }
      close.focus();
    } else if (lastFocus) lastFocus.focus();
  }
  toggle.addEventListener('click', () => setOpen(panel.hidden));
  close.addEventListener('click', () => setOpen(false));
  panel.addEventListener('keydown', (event) => { if (event.key === 'Escape') setOpen(false); });
  form.addEventListener('submit', (event) => {
    event.preventDefault();
    const value = input.value.trim();
    if (!value) return;
    say(value, 'user');
    input.value = '';
    say('Thanks! This is a prototype, so your message stays in this browser and is not sent or saved.');
    choices([{ label: 'Open contact page ↗', href: '/contact-us' }, restartChoice()]);
  });
})();
