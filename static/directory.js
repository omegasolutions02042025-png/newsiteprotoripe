(() => {
  const input = document.querySelector('#page-search');
  const items = [...document.querySelectorAll('.directory-item')];
  const count = document.querySelector('.directory-count');
  const empty = document.querySelector('.directory-empty');
  input.addEventListener('input', () => {
    const query = input.value.trim().toLowerCase();
    let visible = 0;
    for (const item of items) {
      const match = item.dataset.search.includes(query);
      item.hidden = !match;
      if (match) visible += 1;
    }
    count.textContent = `${visible} ${visible === 1 ? 'page' : 'pages'}`;
    empty.hidden = visible !== 0;
  });
})();
