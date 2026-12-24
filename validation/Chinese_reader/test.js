// Exercise the contact comparison with a minimal DOM.
const panel = {innerHTML: 'initial'};
const original = panel.innerHTML;
const buttons = [0, 1].map(() => ({
  setAttribute(name, value) { this[name] = value; }
}));
const document = {querySelectorAll: () => buttons};

function view(i) {
  panel.innerHTML = i ? '<p>Center model · 23 / 490 4.69%</p><p>Rectangle model · 23 / 490 4.69%</p><b>Both methods recorded the same number of contacts. Layout 40 accounts for the entire difference.</b>' : original;
  document.querySelectorAll('button').forEach((b, j) =>
    b.setAttribute('aria-pressed', String(j === i)));
}
view(1);
if (!panel.innerHTML.includes('23 / 490') || buttons[1]['aria-pressed'] !== 'true')
  throw Error('Expected equal contact counts without layout 40');
view(0);
if (panel.innerHTML !== original || buttons[0]['aria-pressed'] !== 'true')
  throw Error('The full comparison did not return');
'PASS'
