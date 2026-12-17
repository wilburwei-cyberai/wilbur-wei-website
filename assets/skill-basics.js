/* Skill basics course. State stays in the page. Refresh clears it. No storage. */
(function () {
  const root = document.querySelector('[data-skill-basics]');
  if (!root) return;

  function status(node, text) {
    if (node) node.textContent = text;
  }

  const anatomyButtons = [...root.querySelectorAll('[data-anatomy]')];
  const anatomyPanels = [...root.querySelectorAll('[data-anatomy-panel]')];
  function showAnatomy(id) {
    for (const button of anatomyButtons) {
      const on = button.dataset.anatomy === id;
      button.setAttribute('aria-pressed', String(on));
    }
    for (const panel of anatomyPanels) {
      panel.classList.toggle('is-active', panel.dataset.anatomyPanel === id);
    }
  }
  if (anatomyButtons.length) {
    showAnatomy(anatomyButtons[0].dataset.anatomy);
    for (const button of anatomyButtons) {
      button.addEventListener('click', () => showAnatomy(button.dataset.anatomy));
    }
  }

  function bindChoice(selector, yesText, noText) {
    for (const card of root.querySelectorAll(selector)) {
      const feedback = card.querySelector('[data-feedback]');
      const answer = card.dataset.answer;
      for (const button of card.querySelectorAll('[data-choice]')) {
        button.addEventListener('click', () => {
          const ok = button.dataset.choice === answer;
          for (const other of card.querySelectorAll('[data-choice]')) {
            other.setAttribute('aria-pressed', String(other === button));
          }
          const explain = card.querySelector('details p');
          status(feedback, (ok ? yesText : noText) + (explain ? explain.textContent : ''));
        });
      }
    }
  }
  bindChoice('[data-trigger]', '答對了。', '再想想。');
  bindChoice('[data-spotter]', '判斷正確。', '判斷有誤。');

  const lessons = [...root.querySelectorAll('[data-quiz-lesson]')];
  function lessonScore(box) {
    const questions = [...box.querySelectorAll('[data-quiz]')];
    const answered = questions.filter(q => q.dataset.picked != null).length;
    const correct = questions.filter(q => q.dataset.picked === q.dataset.answer).length;
    const line = box.querySelector('[data-quiz-score]');
    status(line, `已答 ${answered}/3 · 答對 ${correct}`);
  }
  for (const box of lessons) lessonScore(box);
  for (const question of root.querySelectorAll('[data-quiz]')) {
    const buttons = [...question.querySelectorAll('[data-option]')];
    buttons.forEach(button => {
      button.addEventListener('click', () => {
        const answer = question.dataset.answer;
        question.dataset.picked = button.dataset.option;
        for (const other of buttons) {
          const mine = other === button;
          const right = other.dataset.option === answer;
          other.setAttribute('aria-pressed', String(mine));
          other.classList.toggle('is-correct', right);
          other.classList.toggle('is-wrong', mine && !right);
          const mark = other.querySelector('[data-mark]');
          if (mark) {
            const bits = [];
            if (right) bits.push('正確答案');
            if (mine && !right) bits.push('你的答案');
            mark.textContent = bits.length ? `（${bits.join('，')}）` : '';
          }
        }
        const ok = button.dataset.option === answer;
        const explain = question.querySelector('details p');
        status(question.querySelector('[data-feedback]'), (ok ? '答對了。' : '答錯了。') + (explain ? explain.textContent : ''));
        lessonScore(question.closest('[data-quiz-lesson]'));
      });
    });
  }

  const flags = [...root.querySelectorAll('[data-redflag]')];
  for (const card of flags) {
    const button = card.querySelector('[data-redflag-open]');
    button.addEventListener('click', () => {
      const open = card.classList.toggle('is-open');
      button.setAttribute('aria-pressed', String(open));
      button.textContent = open ? card.dataset.kind : '點開看分類';
    });
  }

  const checks = [...root.querySelectorAll('[data-check]')];
  const checkStatus = root.querySelector('[data-check-progress]');
  function countChecks() {
    const done = checks.filter(box => box.checked).length;
    status(checkStatus, `清單完成進度 ${done}/12`);
  }
  for (const box of checks) box.addEventListener('change', countChecks);
  countChecks();

  const nameInput = root.querySelector('#sb-name');
  const descInput = root.querySelector('#sb-description');
  const stepsInput = root.querySelector('#sb-steps');
  const outputInput = root.querySelector('#sb-output');
  const preview = root.querySelector('#sb-preview');
  const caption = root.querySelector('#sb-caption');
  const nameError = root.querySelector('#sb-name-error');
  const nameRule = /^[a-z0-9]+(-[a-z0-9]+)*$/;
  function field(value, fallback) {
    const text = (value || '').trim();
    return text || fallback;
  }
  function buildSkill() {
    const name = field(nameInput.value, 'my-skill');
    const description = field(descInput.value, '說明這個 skill 做什麼，以及什麼時候該使用它。');
    const rawSteps = stepsInput.value.split('\n').map(line => line.trim()).filter(Boolean);
    const steps = (rawSteps.length ? rawSteps : ['第一個步驟。', '第二個步驟。'])
      .map((line, index) => `${index + 1}. ${line}`).join('\n');
    const output = outputInput.value.trim();
    let body = `---\nname: ${name}\ndescription: ${description}\n---\n\n# ${name}\n\n${steps}\n`;
    if (output) body += `\n## 輸出格式\n\n${output}\n`;
    return { name, body };
  }
  function renderBuilder() {
    const typed = nameInput.value.trim();
    if (typed && (typed.length > 64 || !nameRule.test(typed))) {
      status(nameError, '名稱只能用小寫英文字母、數字與連字號，不能以連字號開頭或結尾，且須與資料夾同名。');
    } else {
      status(nameError, '');
    }
    const skill = buildSkill();
    preview.textContent = skill.body;
    caption.textContent = `${skill.name}/SKILL.md`;
  }
  for (const input of [nameInput, descInput, stepsInput, outputInput]) {
    input.addEventListener('input', renderBuilder);
  }
  renderBuilder();

  const copyStatus = root.querySelector('#sb-status');
  root.querySelector('#sb-copy').addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(preview.textContent);
      status(copyStatus, '已複製 SKILL.md 內容。');
    } catch (error) {
      status(copyStatus, '複製失敗，請改用下載，或手動選取下方內容複製。');
    }
  });
  root.querySelector('#sb-download').addEventListener('click', () => {
    const file = new Blob([preview.textContent], { type: 'text/markdown;charset=utf-8' });
    const url = URL.createObjectURL(file);
    const link = document.createElement('a');
    link.href = url;
    link.download = 'SKILL.md';
    link.click();
    URL.revokeObjectURL(url);
    status(copyStatus, '已下載 SKILL.md。把它放進以 skill 名稱命名的資料夾，再依第 3 課的路徑安裝。');
  });

  const completeButtons = [...root.querySelectorAll('[data-complete]')];
  for (const button of completeButtons) {
    button.addEventListener('click', () => {
      const on = button.getAttribute('aria-pressed') !== 'true';
      button.setAttribute('aria-pressed', String(on));
      button.textContent = on ? '已完成這一課 ✓（點按取消）' : '標記這一課完成';
    });
  }
  const reset = root.querySelector('#sb-reset');
  if (reset) {
    reset.addEventListener('click', () => {
      const ok = window.confirm('確定要清除本次的完成進度、測驗作答、清單勾選與 SKILL.md 草稿嗎？此動作無法復原。');
      if (!ok) return;
      for (const button of completeButtons) {
        button.setAttribute('aria-pressed', 'false');
        button.textContent = '標記這一課完成';
      }
      for (const box of checks) box.checked = false;
      countChecks();
      for (const question of root.querySelectorAll('[data-quiz]')) {
        delete question.dataset.picked;
        status(question.querySelector('[data-feedback]'), '');
        for (const button of question.querySelectorAll('[data-option]')) {
          button.setAttribute('aria-pressed', 'false');
          button.classList.remove('is-correct', 'is-wrong');
          const mark = button.querySelector('[data-mark]');
          if (mark) mark.textContent = '';
        }
      }
      for (const box of lessons) lessonScore(box);
      for (const card of root.querySelectorAll('[data-trigger], [data-spotter]')) {
        status(card.querySelector('[data-feedback]'), '');
        for (const button of card.querySelectorAll('[data-choice]')) button.setAttribute('aria-pressed', 'false');
      }
      for (const card of flags) {
        card.classList.remove('is-open');
        const button = card.querySelector('[data-redflag-open]');
        button.setAttribute('aria-pressed', 'false');
        button.textContent = '點開看分類';
      }
      nameInput.value = '';
      descInput.value = '';
      stepsInput.value = '';
      outputInput.value = '';
      status(copyStatus, '');
      renderBuilder();
      if (anatomyButtons.length) showAnatomy(anatomyButtons[0].dataset.anatomy);
    });
  }
})();
