const display = document.getElementById('display');
const historyPreview = document.getElementById('historyPreview');
const historyList = document.getElementById('historyList');
const clearHistoryBtn = document.getElementById('clearHistory');

let ans = 0;
let shouldReset = false;
const history = [];

function sanitize(expr) {
  let e = expr.trim();
  if (e === '') return '';
  e = e.replace(/ans/gi, String(ans));
  e = e.replace(/\bpi\b/gi, 'Math.PI');
  e = e.replace(/\be\b/gi, 'Math.E');
  e = e.replace(/(\d+(?:\.\d+)?)%/g, '($1/100)');
  return e;
}

function isSafe(expr) {
  return /^[0-9+\-*/().\sMathPIe,]*$/.test(expr);
}

function format(n) {
  if (!isFinite(n)) return 'Hata';
  if (Math.abs(n) < 1e-10) return '0';
  return n.toLocaleString('tr-TR', { maximumFractionDigits: 10, useGrouping: false });
}

function addHistory(expr, result) {
  history.unshift({ expr, result });
  if (history.length > 50) history.pop();
  renderHistory();
  historyPreview.textContent = `${expr} = ${result}`;
}

function renderHistory() {
  if (history.length === 0) {
    historyList.innerHTML = '<div style="color:var(--muted); font-size:0.9rem; padding:8px;">Henüz işlem yok.</div>';
    return;
  }
  historyList.innerHTML = history.map((h, i) => `
    <div class="history-item" onclick="useHistory('${h.expr.replace(/'/g, "\\'")}')">
      <span class="expr">${h.expr}</span>
      <span class="result">${h.result}</span>
    </div>
  `).join('');
}

function useHistory(expr) {
  display.value = expr;
  shouldReset = false;
  display.focus();
}

function append(val) {
  if (shouldReset) {
    display.value = '';
    shouldReset = false;
  }
  display.value += val;
  display.focus();
}

function clearDisplay() {
  display.value = '';
  shouldReset = false;
}

function del() {
  display.value = display.value.slice(0, -1);
}

function calculate() {
  const raw = display.value;
  if (raw.trim() === '') return;
  const expr = sanitize(raw);
  if (!isSafe(expr)) {
    display.value = 'Geçersiz ifade';
    shouldReset = true;
    return;
  }
  try {
    const result = eval(expr);
    if (!isFinite(result)) throw new Error('Sonsuz');
    const out = format(result);
    display.value = out;
    ans = result;
    shouldReset = true;
    addHistory(raw, out);
  } catch (err) {
    display.value = 'Hata';
    shouldReset = true;
  }
}

document.querySelectorAll('.btn').forEach(btn => {
  btn.addEventListener('click', () => {
    const action = btn.dataset.action;
    const val = btn.dataset.val;
    const op = btn.dataset.op;
    const func = btn.dataset.func;
    if (action === 'clear') clearDisplay();
    else if (action === 'delete') del();
    else if (action === 'equal') calculate();
    else if (action === 'history') {
      document.querySelector('.history-panel').scrollIntoView({ behavior: 'smooth' });
    } else if (val !== undefined) append(val);
    else if (op !== undefined) append(' ' + op + ' ');
    else if (func === 'sqrt') append('Math.sqrt(');
    else if (func === 'pow') append(' ** ');
    else if (func === 'pct') append('%');
    else if (func === 'ans') append('ans');
    else if (func === 'pi') append('π');
  });
});

clearHistoryBtn.addEventListener('click', () => {
  history.length = 0;
  renderHistory();
  historyPreview.textContent = 'Geçmiş boş';
});

display.addEventListener('keydown', (e) => {
  if (e.key === 'Enter') { e.preventDefault(); calculate(); }
  if (e.key === 'Escape') clearDisplay();
  if (e.key === 'Backspace') { e.preventDefault(); del(); }
});

// Initialize
historyPreview.textContent = 'Geçmiş boş';
