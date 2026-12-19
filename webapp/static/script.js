// =========================================================
// CipherBreaker — frontend logic
// =========================================================

const ALPHABET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ';

// Tính tần suất % từng chữ cái, giống hệt cryptanalysis/frequency_analysis.py:
// chỉ giữ ký tự chữ cái, viết hoa, chia cho tổng số ký tự chữ cái.
function computeFrequency(text) {
  const clean = (text || '').toUpperCase().replace(/[^A-Z]/g, '');
  const freq = {};
  ALPHABET.split('').forEach(l => freq[l] = 0);
  if (!clean.length) return freq;
  for (const ch of clean) freq[ch] += 1;
  ALPHABET.split('').forEach(l => freq[l] = (freq[l] / clean.length) * 100);
  return freq;
}

/* ---------------- Cipher disk (signature element) ---------------- */

function buildRing(groupId, radius, startAngleDeg = -90) {
  const g = document.getElementById(groupId);
  const cx = 110, cy = 110;
  const step = 360 / 26;
  for (let i = 0; i < 26; i++) {
    const angle = (startAngleDeg + i * step) * (Math.PI / 180);
    const x = cx + radius * Math.cos(angle);
    const y = cy + radius * Math.sin(angle);
    const t = document.createElementNS('http://www.w3.org/2000/svg', 'text');
    t.setAttribute('x', x.toFixed(1));
    t.setAttribute('y', y.toFixed(1));
    t.setAttribute('dy', '0.32em');
    t.textContent = ALPHABET[i];
    g.appendChild(t);
  }
}

function rotateDisk(shift) {
  const ring = document.getElementById('disk-inner-ring');
  if (!ring) return;
  const deg = shift * (360 / 26);
  ring.style.transform = `rotate(${deg}deg)`;
}

buildRing('disk-outer-ring', 92);
buildRing('disk-inner-ring', 60);
rotateDisk(3);

/* ---------------- Tabs ---------------- */

document.querySelectorAll('.tab-btn').forEach(btn => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('.tab-btn').forEach(b => {
      b.classList.remove('is-active');
      b.setAttribute('aria-selected', 'false');
    });
    document.querySelectorAll('.panel').forEach(p => {
      p.hidden = true;
      p.classList.remove('is-active');
    });
    btn.classList.add('is-active');
    btn.setAttribute('aria-selected', 'true');
    const panel = document.getElementById(btn.dataset.tab);
    panel.hidden = false;
    panel.classList.add('is-active');
  });
});

/* ---------------- Helpers ---------------- */

async function callApi(url, payload) {
  const res = await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });
  let data;
  try {
    data = await res.json();
  } catch (e) {
    throw new Error('Server trả về dữ liệu không hợp lệ');
  }
  if (!res.ok && !data) throw new Error('Lỗi máy chủ');
  return data;
}

function setStatus(el, state, text) {
  el.textContent = text;
  el.classList.remove('is-ok', 'is-error', 'is-busy');
  if (state) el.classList.add(state);
}

function fmtTime(t) {
  if (typeof t !== 'number') return '';
  return t < 0.001 ? `${(t * 1e6).toFixed(0)} µs` : `${(t * 1000).toFixed(2)} ms`;
}

/* ---------------- Tab 1: Mã hóa / Giải mã ---------------- */

const cryptCipherSelect = document.getElementById('crypt-cipher');
const caesarKey = document.getElementById('caesar-key');
const caesarKeyOut = document.getElementById('caesar-key-out');

function updateKeyFieldsVisibility() {
  const chosen = cryptCipherSelect.value;
  document.querySelectorAll('#form-crypt .key-field').forEach(f => {
    f.hidden = f.dataset.cipher !== chosen;
  });
}
cryptCipherSelect.addEventListener('change', updateKeyFieldsVisibility);
updateKeyFieldsVisibility();

caesarKey.addEventListener('input', () => {
  caesarKeyOut.textContent = caesarKey.value;
  rotateDisk(parseInt(caesarKey.value, 10));
});

function readCryptKey() {
  const cipher = cryptCipherSelect.value;
  const body = { cipher_type: cipher };
  if (cipher === 'caesar') {
    body.key = parseInt(caesarKey.value, 10);
  } else if (cipher === 'affine') {
    body.a = parseInt(document.getElementById('affine-a').value, 10);
    body.b = parseInt(document.getElementById('affine-b').value, 10);
  } else {
    body.key = document.getElementById(`text-key-${cipher}`).value;
  }
  return body;
}

async function runCrypt(mode) {
  const statusEl = document.getElementById('crypt-status');
  const outEl = document.getElementById('crypt-output');
  const text = document.getElementById('crypt-text').value;
  const body = { ...readCryptKey(), text };
  const buttons = document.querySelectorAll('#form-crypt .btn');

  setStatus(statusEl, 'is-busy', 'Đang xử lý…');
  buttons.forEach(b => b.disabled = true);
  try {
    const data = await callApi(`/api/${mode}`, body);
    if (!data.success) {
      setStatus(statusEl, 'is-error', 'Lỗi');
      outEl.textContent = `❌ ${data.error || 'Không rõ lỗi'}`;
      return;
    }
    setStatus(statusEl, 'is-ok', `Xong · ${fmtTime(data.time)}`);
    const resultText = mode === 'encrypt' ? data.ciphertext : data.plaintext;
    outEl.textContent =
`Cipher : ${data.cipher_type}
Khóa   : ${JSON.stringify(data.key)}

${mode === 'encrypt' ? 'Ciphertext' : 'Plaintext'}:
${resultText}`;

    const compareEl = document.getElementById('crypt-freq-compare');
    compareEl.hidden = false;
    renderFreqChart(document.getElementById('crypt-freq-in'), computeFrequency(text));
    renderFreqChart(document.getElementById('crypt-freq-out'), computeFrequency(resultText));
  } catch (e) {
    setStatus(statusEl, 'is-error', 'Lỗi kết nối');
    outEl.textContent = `❌ ${e.message}`;
  } finally {
    buttons.forEach(b => b.disabled = false);
  }
}

document.getElementById('btn-encrypt').addEventListener('click', () => runCrypt('encrypt'));
document.getElementById('btn-decrypt').addEventListener('click', () => runCrypt('decrypt'));

/* ---------------- Tab 2: Thám mã ---------------- */

const breakCipherSelect = document.getElementById('break-cipher');

function updateBreakOptsVisibility() {
  const chosen = breakCipherSelect.value;
  document.querySelectorAll('.break-opt').forEach(f => {
    const opt = f.dataset.opt;
    let show = false;
    if (opt === 'top_n') show = ['caesar', 'affine', 'playfair'].includes(chosen);
    if (opt === 'max_key_len') show = chosen === 'vigenere';
    if (opt === 'method') show = chosen === 'monoalphabetic';
    f.hidden = !show;
  });
}
breakCipherSelect.addEventListener('change', updateBreakOptsVisibility);
updateBreakOptsVisibility();

const breakTextEl = document.getElementById('break-text');
const breakFreqEl = document.getElementById('break-freq');
let breakFreqTimer = null;

function updateBreakFreqChart() {
  renderFreqChart(breakFreqEl, computeFrequency(breakTextEl.value));
}
breakTextEl.addEventListener('input', () => {
  clearTimeout(breakFreqTimer);
  breakFreqTimer = setTimeout(updateBreakFreqChart, 200);
});
updateBreakFreqChart(); // vẽ ngay với văn bản mẫu có sẵn

function renderBreakResults(data, cipherType) {
  const outEl = document.getElementById('break-output');
  outEl.innerHTML = '';

  // break_all trả về cấu trúc khác (dict theo từng cipher) -> xử lý riêng
  if (cipherType === 'all') {
    Object.entries(data).forEach(([key, val]) => {
      if (key === 'success') return;
      const item = document.createElement('div');
      item.className = 'result-item';
      const guess = val && (val.best || val);
      item.innerHTML = `
        <div class="result-item-head">
          <span class="badge">${key.toUpperCase()}</span>
        </div>
        <pre>${escapeHtml(JSON.stringify(guess, null, 2))}</pre>`;
      outEl.appendChild(item);
    });
    return;
  }

  const list = data.results || (data.best ? [data.best] : []);
  if (!list.length) {
    outEl.innerHTML = '<p class="hint">Không tìm được ứng viên nào.</p>';
    return;
  }
  list.forEach((cand, idx) => {
    const item = document.createElement('div');
    item.className = 'result-item' + (idx === 0 ? ' is-best' : '');
    const keyLabel = cand.key !== undefined
      ? `khóa = ${escapeHtml(JSON.stringify(cand.key))}`
      : (cand.mapping ? 'bảng ánh xạ chữ cái' : (cand.method || ''));
    item.innerHTML = `
      <div class="result-item-head">
        <span class="badge">${idx === 0 ? '★ TỐT NHẤT' : `#${idx + 1}`} · ${keyLabel}</span>
        <span>điểm: ${cand.score ?? '—'}</span>
      </div>
      ${cand.mapping ? `<pre class="mapping-line">${escapeHtml(formatMapping(cand.mapping))}</pre>` : ''}
      <pre>${escapeHtml(cand.plaintext || '')}</pre>`;
    outEl.appendChild(item);
  });
}

function formatMapping(mapping) {
  return Object.entries(mapping).map(([a, b]) => `${a}→${b}`).join('  ');
}

function escapeHtml(str) {
  return String(str).replace(/[&<>"']/g, m => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
  }[m]));
}

document.getElementById('btn-break').addEventListener('click', async () => {
  const statusEl = document.getElementById('break-status');
  const cipherType = breakCipherSelect.value;
  const text = document.getElementById('break-text').value;

  const body = { text };
  if (!document.querySelector('.break-opt[data-opt="top_n"]').hidden) {
    body.top_n = parseInt(document.getElementById('break-topn').value, 10);
  }
  if (!document.querySelector('.break-opt[data-opt="max_key_len"]').hidden) {
    body.max_key_len = parseInt(document.getElementById('break-maxlen').value, 10);
  }
  if (!document.querySelector('.break-opt[data-opt="method"]').hidden) {
    body.method = document.getElementById('break-method').value;
  }

  const breakBtn = document.getElementById('btn-break');
  setStatus(statusEl, 'is-busy', 'Đang thám mã…');
  breakBtn.disabled = true;
  try {
    const data = await callApi(`/api/break/${cipherType}`, body);
    if (!data.success) {
      setStatus(statusEl, 'is-error', 'Lỗi');
      document.getElementById('break-output').innerHTML =
        `<p class="hint">❌ ${escapeHtml(data.error || 'Không rõ lỗi')}</p>`;
      return;
    }
    setStatus(statusEl, 'is-ok', `Xong · ${fmtTime(data.time)}`);
    renderBreakResults(data, cipherType);
  } catch (e) {
    setStatus(statusEl, 'is-error', 'Lỗi kết nối');
    document.getElementById('break-output').innerHTML = `<p class="hint">❌ ${escapeHtml(e.message)}</p>`;
  } finally {
    breakBtn.disabled = false;
  }
});

/* ---------------- Tab 3: Phân tích văn bản ---------------- */

document.getElementById('btn-analyze').addEventListener('click', async () => {
  const statusEl = document.getElementById('analyze-status');
  const text = document.getElementById('analyze-text').value;

  setStatus(statusEl, 'is-busy', 'Đang phân tích…');
  try {
    const data = await callApi('/api/analyze', { text });
    if (!data.success) {
      setStatus(statusEl, 'is-error', 'Lỗi');
      document.getElementById('analyze-summary').innerHTML =
        `<p class="hint">❌ ${escapeHtml(data.error || 'Không rõ lỗi')}</p>`;
      return;
    }
    setStatus(statusEl, 'is-ok', 'Xong');
    renderAnalyzeSummary(data);
    renderFreqChart(document.getElementById('freq-chart'), data.frequency || {});
  } catch (e) {
    setStatus(statusEl, 'is-error', 'Lỗi kết nối');
    document.getElementById('analyze-summary').innerHTML = `<p class="hint">❌ ${escapeHtml(e.message)}</p>`;
  }
});

function renderAnalyzeSummary(data) {
  const box = document.getElementById('analyze-summary');
  const stats = [
    ['Độ dài', data.length],
    ['Số từ', data.word_count],
    ['Index of Coincidence', typeof data.ic === 'number' ? data.ic.toFixed(4) : '—'],
    ['Điểm fitness', data.score]
  ];
  box.innerHTML = stats.map(([label, value]) => `
    <div class="stat-box">
      <span class="stat-label">${label.toUpperCase()}</span>
      <span class="stat-value">${value ?? '—'}</span>
    </div>`).join('');
}

function renderFreqChart(container, freq) {
  container.innerHTML = '';
  const max = Math.max(...ALPHABET.split('').map(l => freq[l] || 0), 1);
  ALPHABET.split('').forEach(letter => {
    const val = freq[letter] || 0;
    const wrap = document.createElement('div');
    wrap.className = 'freq-bar';
    const bar = document.createElement('div');
    bar.className = 'bar';
    bar.style.height = `${Math.max((val / max) * 100, 2)}%`;
    bar.title = `${letter}: ${val.toFixed(2)}%`;
    const label = document.createElement('span');
    label.className = 'letter';
    label.textContent = letter;
    wrap.appendChild(bar);
    wrap.appendChild(label);
    container.appendChild(wrap);
  });
}
