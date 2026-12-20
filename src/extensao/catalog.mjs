export function searchUrl(site, term) {
  return 'https://' + site.host + '/busca?s=' + encodeURIComponent(term);
}

export function belongsTo(site, url) {
  try {
    const { hostname, protocol } = new URL(url);
    return protocol === 'https:' && [site.host, 'www.' + site.host].includes(hostname);
  } catch {
    return false;
  }
}

export function selectTabs(stores, tabs, group) {
  const score = tab => (group >= 0 && tab.groupId === group ? 2 : 0)
    + (new URL(tab.pendingUrl || tab.url).pathname === '/busca' ? 1 : 0);
  return stores.map(site => tabs.filter(tab => belongsTo(site, tab.pendingUrl || tab.url))
    .sort((a, b) => score(b) - score(a) || (b.lastAccessed ?? 0) - (a.lastAccessed ?? 0))[0]);
}

export function normalize(text = '') {
  return text.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase()
    .replace(/(\d)\s*[x×]\s*(?=\d)/g, '$1x')
    .replace(/(\d)\s+(?=mm\b|cm\b|kg\b|ml\b)/g, '$1')
    .replace(/[^a-z0-9]+/g, ' ').trim();
}

const dimensions = /(?<![\d.,/])(?:(\d+(?:[.,]\d+)?(?:\/\d+)?(?:\s*[x×]\s*\d+(?:[.,]\d+)?(?:\/\d+)?)+)(?:\s*(mm|cm|m)\b)?|(\d+(?:[.,]\d+)?)\s*(mm|cm|m)\b)(?![\d.,/])/gi;

export function sameDimensions(term, name) {
  return dimensionStatus(term, name) === 'match';
}

function dimensionStatus(term, name) {
  const read = value => Array.from(value.matchAll(dimensions), ([, sides, unit, length, lengthUnit]) => ({
    size: (sides || length).toLowerCase().replace(/\s/g, '').replaceAll('×', 'x').replaceAll(',', '.'),
    unit: (unit || lengthUnit)?.toLowerCase(),
    compound: Boolean(sides),
  }));
  const listed = read(name);
  let missing = false;
  for (const expected of read(term)) {
    const comparable = listed.filter(actual => actual.compound === expected.compound);
    const matches = comparable.some(actual => {
      if (expected.size === actual.size && (!expected.unit || actual.unit === expected.unit)) return true;
      if (expected.compound || !expected.unit || !actual.unit) return false;
      const scales = { mm: 1, cm: 10, m: 1000 };
      return Math.abs(Number(expected.size) * scales[expected.unit] - Number(actual.size) * scales[actual.unit]) < 0.000001;
    });
    if (!matches && comparable.length) return 'conflict';
    if (!matches) missing = true;
  }
  return missing ? 'review' : 'match';
}

function splitSearch(term) {
  const [product, ...brand] = term.split('|');
  return [product.trim(), brand.join(' ').trim()];
}

export function searchVariants(term, saved) {
  const [product, brand] = splitSearch(term);
  const compact = product.replace(/(\d)\s*[x×]\s*(?=\d)/gi, '$1x')
    .replace(/(\d)\s+(?=mm\b|cm\b|kg\b|ml\b)/gi, '$1');
  const spaced = compact.replace(/(\d)x(?=\d)/gi, '$1 x ');
  const plain = compact.normalize('NFD').replace(/\p{M}/gu, '').replace(/\s+/g, ' ');
  const measures = Array.from(plain.matchAll(dimensions), match => match[0]);
  const words = plain.replace(dimensions, ' ').trim().split(/\s+/).filter(Boolean);
  const short = [words[0], ...measures].filter(Boolean).join(' ');
  const last = words.at(-1);
  const reorder = words.length > 1 && /[a-z]/i.test(last)
    ? [last, ...words.slice(0, -1), ...measures].join(' ') : '';
  const choices = brand
    ? [product + ' ' + brand, brand + ' ' + compact, [...words, brand, ...measures].join(' '), short, plain, spaced]
    : [product, compact, plain, short, reorder, spaced];
  const queries = [];
  const seen = new Set();
  for (const query of [saved?.query, choices[0], saved?.code, ...choices.slice(1)]) {
    const key = query?.trim().toLowerCase().replace(/\s+/g, ' ');
    if (!key || seen.has(key)) continue;
    seen.add(key);
    queries.push(query.trim());
  }
  return queries.slice(0, 5);
}

function description(text) {
  return normalize(text.replace(/\b([cs])\s*\/\s*(?:cb|cabo)\b/gi,
    (_, prefix) => prefix.toLowerCase() === 'c' ? 'com cabo' : 'sem cabo'));
}

function canonicalBrand(text = '') {
  return normalize(text).replace(/(?: (?:do brasil|brasil|br|ltda|s a))+$/g, '');
}

export function productFit(card, term) {
  const [product, brand] = splitSearch(term);
  const expected = description(product);
  const actual = description(card.name);
  const dimensions = dimensionStatus(product, card.name);
  if (dimensions === 'conflict') return { status: 'conflict', reason: 'Medida diferente da solicitada' };
  if (/^\d+$/.test(product) && card.code !== product && !actual.split(' ').includes(product)) {
    return { status: 'conflict', reason: 'Código diferente do solicitado' };
  }
  const requestedBrand = canonicalBrand(brand);
  const listedBrand = canonicalBrand(card.brand);
  if (requestedBrand && listedBrand && listedBrand !== requestedBrand) return { status: 'conflict', reason: 'Marca diferente da solicitada' };
  if ((expected.includes('com cabo') && actual.includes('sem cabo'))
    || (expected.includes('sem cabo') && actual.includes('com cabo'))) {
    return { status: 'conflict', reason: 'Versão com ou sem cabo diferente da solicitada' };
  }
  if (expected.startsWith('picareta ') && actual.startsWith('cabo ')) {
    return { status: 'conflict', reason: 'O anúncio é do cabo avulso' };
  }
  if (requestedBrand && !listedBrand && !(' ' + actual + ' ').includes(' ' + requestedBrand + ' ')) {
    return { status: 'review', reason: 'Marca não identificada no anúncio' };
  }
  if (dimensions === 'review') return { status: 'review', reason: 'Medida não identificada no título' };
  return { status: 'match' };
}

export function acceptsProduct(card, term) {
  return productFit(card, term).status === 'match';
}

export function candidates(cards, term) {
  const [product] = splitSearch(term);
  const words = description(product).split(' ').filter(word => word && !['de', 'da', 'do', 'das', 'dos', 'e'].includes(word));
  if (!words.length) return cards;
  return cards.filter(card => {
    if (!acceptsProduct(card, term)) return false;
    if (words.length === 1 && card.code === words[0]) return true;
    const cardWords = new Set(description(card.name + ' ' + (card.brand || '')).split(' '));
    return words.every(word =>
      /^\d+x\d|^\d+(?:mm|cm|m)$/.test(word) || cardWords.has(word));
  });
}

export function productImage(site, value) {
  try {
    const url = new URL(value);
    if (url.protocol !== 'https:' || url.username || url.password) return '';
    if (!belongsTo(site, url.href)) return '';
    if (/sem[-_\s]?foto|no[-_\s]?image|placeholder|indisponivel/i.test(url.pathname)) return '';
    return url.href;
  } catch {
    return '';
  }
}

export function money(text = '') {
  const match = text.trim().match(/^(?:Por:\s*)?R\$\s*(\d{1,3}(?:\.\d{3})+|\d+),(\d{2})$/i);
  if (!match) return null;
  const cents = Number(match[1].replaceAll('.', '') + match[2]);
  return Number.isSafeInteger(cents) && cents > 0 ? cents : null;
}

export function parseQuantity(label = '') {
  const text = label.trim().toUpperCase();
  const units = { KG: ['kg', 1000], G: ['kg', 1], L: ['L', 1000], ML: ['L', 1], UN: ['un', 1] };
  const after = text.match(/^(KG|G|L|ML|UN)\/(\d+(?:[.,]\d+)?)$/);
  const before = text.match(/^(?:(?:PCT|PACOTE|CX|CAIXA|SC|SACO)[\s/-]+)?(?:(\d+(?:[.,]\d+)?)\s*-?\s*)?(KG|G|L|ML|UN)$/);
  if (!after && !before) return null;
  const [unit, multiplier] = units[after?.[1] ?? before[2]];
  const amount = Number((after?.[2] ?? before?.[1] ?? '1').replace(',', '.')) * multiplier;
  if (!Number.isSafeInteger(amount) || amount <= 0) return null;
  return { amount, unit };
}

export function remembered(card, saved) {
  return Boolean(saved && card.url === saved.url && card.code === saved.code
    && card.name === saved.name && card.brand === saved.brand && card.pack === saved.pack);
}

export function compare(offers) {
  const groups = new Map();
  for (const offer of offers) {
    if (!offer.confirmed || !offer.cents) continue;
    const quantity = parseQuantity(offer.quantity || offer.pack);
    if (!quantity) continue;
    const { amount, unit } = quantity;
    const group = groups.get(unit) || [];
    group.push({ ...offer, amount, perUnit: offer.cents * (unit === 'un' ? 1 : 1000) / amount });
    groups.set(unit, group);
  }
  for (const group of groups.values()) {
    group.sort((a, b) => a.cents / a.amount - b.cents / b.amount);
    for (const offer of group) {
      offer.winner = group.length > 1 && offer.cents / offer.amount === group[0].cents / group[0].amount;
    }
  }
  return groups;
}

export function automaticComparisons(stores) {
  const identities = new Map();
  for (const store of stores) {
    for (const card of store.matches || []) {
      if (store.selected && store.selected !== card) continue;
      if (!card.cents || !parseQuantity(card.quantity || card.pack)) continue;
      const brand = canonicalBrand(card.brand);
      if (!brand) continue;
      const reference = card.name.match(/\bref(?:er[eê]ncia)?[.:\s]*([a-z0-9]+(?:[/-][a-z0-9]+)*)/i)?.[1];
      const name = description(card.name);
      const evidence = normalize(card.name + ' ' + (card.department || ''));
      const sizes = [...card.name.matchAll(dimensions)].map(match => normalize(match[0]))
        .filter(size => /^\d{1,2}x\d{1,2}$/.test(size));
      const polishedNail = name.startsWith('prego ') && sizes.length === 1
        && /\bpol(?:ido)?\b/.test(evidence) && /\b(?:com|c) cab(?:eca)?\b/.test(evidence)
        && !/\b(?:dupla|telheiro|galv|galvanizado|niquelado|anelado|espiral|ardox|tempera|temperado|sem)\b/.test(evidence);
      const keys = [];
      if (reference && /\d/.test(reference)) keys.push(['ref', reference.toLowerCase().replaceAll('-', '/')]);
      if (polishedNail) keys.push(['prego polido com cabeça', sizes[0]]);
      keys.push(['name', name]);
      for (const identity of keys) {
        const key = JSON.stringify([brand, ...identity]);
        const group = identities.get(key) || [];
        group.push({ ...card, site: store.site.name, confirmed: true });
        identities.set(key, group);
      }
    }
  }
  const result = [];
  const seen = new Set();
  for (const group of identities.values()) {
    for (const [unit, offers] of compare(group)) {
      if (offers.length < 2 || new Set(offers.map(card => card.site)).size !== offers.length) continue;
      const signature = JSON.stringify([unit, ...offers.map(card => [card.site, card.url || card.name]).sort()]);
      if (seen.has(signature)) continue;
      seen.add(signature);
      result.push({ title: offers[0].name, unit, offers });
    }
  }
  return result;
}

// This function runs inside the distributor tab. Keep it independent of module state.
export function readCards() {
  const visible = element => element?.getClientRects().length && getComputedStyle(element).visibility === 'visible';
  const visibleIn = (card, selector) => Array.from(card.querySelectorAll(selector)).filter(visible);
  return Array.from(document.querySelectorAll('.product-card')).filter(visible).flatMap(card => {
    const link = visibleIn(card, '.product-card__name a[href]')[0];
    if (!link) return [];
    const select = visibleIn(card, '.product-card__pack select')[0];
    const label = visibleIn(card, '.product-card__rating-legend')
      .find(field => /^Embalagem\s*:/i.test(field.innerText));
    const buy = visibleIn(card, '.product-card__addtocart').find(button => !button.matches(':disabled,[aria-disabled="true"],.disabled'));
    const price = buy && visibleIn(card, '.product-card__new-price')[0];
    const photo = card.querySelector('.product-card__image img');
    const photoSource = photo?.getAttribute('data-src') || photo?.currentSrc || photo?.getAttribute('src');
    return [{
      name: link.dataset.nome?.trim() || link.innerText.trim(),
      code: link.dataset.codigoProduto || link.dataset.idProduto || '',
      brand: link.dataset.marca || '',
      department: link.dataset.departamento || '',
      url: link.href,
      image: photoSource ? URL.parse(photoSource, document.baseURI)?.href || '' : '',
      pack: select?.selectedOptions[0]?.textContent.split(/\s*-\s*R\$/)[0].trim()
        || label?.innerText.replace(/^Embalagem\s*:\s*/i, '').trim() || '',
      price: price?.innerText.trim() || '',
      min: Number(visibleIn(card, 'input[type="number"]')[0]?.min) || 1,
    }];
  });
}
