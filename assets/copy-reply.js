// 상황별 답글 복사 버튼: 화면의 답글 문구를 그대로 복사한다.
(function () {
  function selectReply(el) {
    var range = document.createRange();
    range.selectNodeContents(el);
    var sel = window.getSelection();
    sel.removeAllRanges();
    sel.addRange(range);
  }
  function fallbackCopy(text) {
    var ta = document.createElement('textarea');
    ta.value = text;
    ta.setAttribute('readonly', '');
    ta.style.position = 'fixed';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.select();
    var ok = false;
    try { ok = document.execCommand('copy'); } catch (e) { ok = false; }
    document.body.removeChild(ta);
    return ok;
  }
  document.querySelectorAll('.copy-btn').forEach(function (btn) {
    var timer = null;
    btn.addEventListener('click', function () {
      var card = btn.closest('section');
      var reply = card ? card.querySelector('.reply') : null;
      var status = card ? card.querySelector('.copy-status') : null;
      if (!reply) return;
      var text = reply.textContent.trim();
      // 성공·실패 모두 aria-live 상태줄로 알린다. 같은 문구 재복사 때도
      // 읽히도록 먼저 비우고 짧게 늦춰 넣으며, 문구는 다음 클릭까지 남긴다.
      function announce(msg, color) {
        if (!status) return;
        clearTimeout(timer);
        status.textContent = '';
        timer = setTimeout(function () {
          status.style.color = color;
          status.textContent = msg;
        }, 50);
      }
      function succeed() {
        announce('✓ 복사 완료 — 붙여넣기 전 수정 확인', '#1e6b3a');
      }
      function fail() {
        selectReply(reply);
        announce('자동 복사가 안 됐어요. 선택된 답글을 길게 눌러 복사해 주세요.', '');
      }
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(succeed, function () {
          if (fallbackCopy(text)) succeed(); else fail();
        });
      } else if (fallbackCopy(text)) {
        succeed();
      } else {
        fail();
      }
    });
  });
})();
