/* SkillSpector course tools. No network, no libraries.
   Scoring follows the README: base points, confidence, same-rule weights
   1 / 0.5 / 0.25, executable 1.3, then floor and cap at 100.
   Any active CRITICAL finding forces DO NOT INSTALL. An incomplete scan
   downgrades SAFE to CAUTION without changing the score. */
(function () {
  const BASE = { CRITICAL: 50, HIGH: 25, MEDIUM: 10, LOW: 5 };
  const RANK = { CRITICAL: 4, HIGH: 3, MEDIUM: 2, LOW: 1 };
  const WEIGHTS = [1, 0.5, 0.25];

  function scoreFindings(rows) {
    const groups = new Map();
    let critical = false;
    for (const row of rows) {
      const conf = Number(row.confidence) / 100;
      if (!(conf > 0)) continue;
      if (row.severity === 'CRITICAL') critical = true;
      const list = groups.get(row.rule) || [];
      list.push({ severity: row.severity, conf, executable: !!row.executable });
      groups.set(row.rule, list);
    }
    let total = 0;
    for (const list of groups.values()) {
      list.sort((a, b) => RANK[b.severity] - RANK[a.severity]);
      list.forEach((row, index) => {
        const weight = WEIGHTS[index] || 0;
        const mult = row.executable ? 1.3 : 1;
        total += BASE[row.severity] * row.conf * weight * mult;
      });
    }
    const score = Math.min(100, Math.floor(total + 1e-9));
    let severity = 'CRITICAL';
    let recommendation = 'DO NOT INSTALL';
    if (score <= 20) { severity = 'LOW'; recommendation = 'SAFE'; }
    else if (score <= 50) { severity = 'MEDIUM'; recommendation = 'CAUTION'; }
    else if (score <= 80) { severity = 'HIGH'; recommendation = 'DO NOT INSTALL'; }
    if (critical) recommendation = 'DO NOT INSTALL';
    return { score, severity, recommendation, critical };
  }

  function band(result, incomplete) {
    const recommendation = incomplete && result.recommendation === 'SAFE' ? 'CAUTION' : result.recommendation;
    return { ...result, recommendation, incomplete: !!incomplete };
  }

  const api = { scoreFindings, band };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  if (typeof document === 'undefined') return;

  const root = document.querySelector('.course-page');
  if (!root) return;

  const explorer = document.querySelector('#pattern-explorer');
  if (explorer) {
    explorer.hidden = false;
    const query = explorer.querySelector('#pattern-query');
    const buttons = [...explorer.querySelectorAll('[data-layer]')];
    const cards = [...document.querySelectorAll('.pattern-card')];
    const groups = [...document.querySelectorAll('.pattern-group')];
    const count = document.querySelector('#pattern-count');
    let layer = '';
    const apply = () => {
      const needle = query.value.trim().toLocaleLowerCase();
      let visible = 0;
      for (const card of cards) {
        const text = card.dataset.search || '';
        const show = (!layer || card.dataset.layer === layer) && (!needle || text.includes(needle));
        card.hidden = !show;
        if (show) visible += 1;
      }
      for (const group of groups) {
        group.hidden = !group.querySelector('.pattern-card:not([hidden])');
      }
      count.textContent = `顯示 ${visible} / ${cards.length}`;
    };
    query.addEventListener('input', apply);
    for (const button of buttons) {
      button.addEventListener('click', () => {
        layer = button.dataset.layer;
        for (const other of buttons) other.setAttribute('aria-pressed', String(other === button));
        apply();
      });
    }
    apply();
  }

  function shQuote(value) {
    if (value === '') return "''";
    if (/^[A-Za-z0-9_./:@%+=,-]+$/.test(value)) return value;
    return `"${value.replace(/(["\\$`])/g, '\\$1')}"`;
  }

  const builder = document.querySelector('#command-builder');
  if (builder) {
    const kind = builder.querySelector('#cmd-kind');
    const target = builder.querySelector('#cmd-target');
    const noLlm = builder.querySelector('#cmd-no-llm');
    const format = builder.querySelector('#cmd-format');
    const output = builder.querySelector('#cmd-output');
    const baseline = builder.querySelector('#cmd-baseline');
    const shown = builder.querySelector('#cmd-output-text');
    const status = builder.querySelector('#cmd-status');
    const placeholders = JSON.parse(builder.dataset.placeholders);
    const render = () => {
      const id = kind.value;
      target.placeholder = placeholders[id] || '';
      if (!target.value) target.value = target.placeholder;
      const bits = ['skillspector scan', shQuote(target.value.trim() || target.placeholder)];
      if (id === 'collection') bits.push('--recursive');
      if (noLlm.checked) bits.push('--no-llm');
      if (format.value !== 'terminal') {
        bits.push('--format', format.value);
        const file = output.value.trim();
        if (file) bits.push('--output', shQuote(file));
      }
      const base = baseline.value.trim();
      if (base) bits.push('--baseline', shQuote(base));
      shown.textContent = bits.join(' ');
    };
    for (const el of [kind, target, noLlm, format, output, baseline]) {
      el.addEventListener('input', render);
      el.addEventListener('change', render);
    }
    kind.addEventListener('change', () => { target.value = ''; render(); });
    builder.querySelector('#cmd-copy').addEventListener('click', async () => {
      try {
        await navigator.clipboard.writeText(shown.textContent);
        status.textContent = '已複製';
      } catch (error) {
        status.textContent = '請手動選取指令複製';
      }
    });
    render();
  }

  const scorer = document.querySelector('#score-sim');
  if (scorer) {
    const list = scorer.querySelector('#score-rows');
    const template = scorer.querySelector('#score-row-template');
    const incomplete = scorer.querySelector('#score-incomplete');
    const readout = scorer.querySelector('#score-result');
    const addRow = (preset) => {
      const node = template.content.firstElementChild.cloneNode(true);
      if (preset) {
        node.querySelector('[data-field=rule]').value = preset.rule;
        node.querySelector('[data-field=severity]').value = preset.severity;
        node.querySelector('[data-field=confidence]').value = String(preset.confidence);
        node.querySelector('[data-field=executable]').checked = !!preset.executable;
      }
      node.querySelector('[data-remove]').addEventListener('click', () => {
        if (list.children.length === 1) return;
        node.remove();
        render();
      });
      for (const field of node.querySelectorAll('input, select')) field.addEventListener('input', render);
      list.append(node);
    };
    const readRows = () => [...list.children].map(row => ({
      rule: row.querySelector('[data-field=rule]').value.trim() || 'RULE',
      severity: row.querySelector('[data-field=severity]').value,
      confidence: Number(row.querySelector('[data-field=confidence]').value),
      executable: row.querySelector('[data-field=executable]').checked,
    }));
    const render = () => {
      const result = band(scoreFindings(readRows()), incomplete.checked);
      const critical = result.critical ? '有有效的 CRITICAL，建議直接是 DO NOT INSTALL。' : '沒有有效的 CRITICAL。';
      const gap = result.incomplete ? '掃描標成不完整：若原本是 SAFE，建議改為 CAUTION，分數不變。' : '這次試算沒有把掃描標成不完整。';
      readout.textContent = `分數 ${result.score}，總分級 ${result.severity}，建議 ${result.recommendation}。${critical}${gap}`;
    };
    scorer.querySelector('#score-add').addEventListener('click', () => { addRow(); render(); });
    scorer.querySelector('#score-example').addEventListener('click', () => {
      list.replaceChildren();
      addRow({ rule: 'EX', severity: 'HIGH', confidence: 40, executable: false });
      incomplete.checked = false;
      render();
    });
    incomplete.addEventListener('change', render);
    if (!list.children.length) addRow({ rule: 'EX', severity: 'HIGH', confidence: 40, executable: false });
    render();
  }

  const checks = document.querySelector('#practice-list');
  if (checks) {
    const key = 'skillspector-course-checks';
    let saved = {};
    try { saved = JSON.parse(localStorage.getItem(key) || '{}'); } catch (error) { saved = {}; }
    const boxes = [...checks.querySelectorAll('input[type=checkbox]')];
    for (const box of boxes) {
      box.checked = !!saved[box.id];
      box.addEventListener('change', () => {
        const next = {};
        for (const item of boxes) next[item.id] = item.checked;
        try { localStorage.setItem(key, JSON.stringify(next)); } catch (error) { /* private mode */ }
      });
    }
  }
})();
