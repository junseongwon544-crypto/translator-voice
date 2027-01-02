/* =====================================================================
   v339 🔒 켜놓기 모드(시험) · ⚙️ 핸즈프리 설정 시트 정리 · 📣/⚙️ 재배치 · 🔄 미니 swap 드래그
     ① 숨은 테스트 패널(#v338TestPanel — 버전 7회 연속 탭 / ?jbdebug=1)에 「🔒 켜놓기 모드 (시험)」 추가
        · 일반 유저 UI 에는 절대 노출하지 않는다 (테스트 패널 + 시험 중 상단 칩에만)
        · window.jb318.lockStart('src') → 내부 lockedListen(켜놓기) 경로를 시험용으로만 다시 켠다
          (index.html startListen 가드는 window.jb339LockOk 가 있을 때만 통과)
        · Deepgram 연결 중에는 JS 확정 타이머(lockSilenceTimer)를 아예 걸지 않는다 —
          window.v339LockTimerOff() → armLockSilenceTimer 가 즉시 빠져나간다
        · Deepgram 세션이 끝나면(srEnd) JS 타이머 0ms 로 바로 확정한다 — window.v339LockFinalNow() → finishLockedTurn
        · 오프라인/비상(Whisper·구글)일 때만 기존 1.3초 JS 안전망이 그대로 걸린다
        · 켜놓기 시험 중 Deepgram KeepAlive 활성 — v337 kaDesired 가 window.jb339.lockActive() 를 본다
        · 끄기: 같은 패널 버튼 또는 상단 칩(#v339LockChip) 1탭 → lockStop() → 안전 복귀
     ② 핸즈프리 모드 PRO 설정 시트(#v221EarCard) 정리
        · 상단 중복 #v256MicModeBox(📱 일반모드 / 👖 주머니 모드) hidden (DOM ID 호환 유지)
        · 하단 구버전 「자동대화모드 이어폰 출력 방식」(#v221EarOutLabel · #v221EarOutHint · .v221earout · #v263EarDivider) hidden
     ③ 📣 · ⚙️ 재배치
        · #autoReadBtn(📣 소리 켜기) → 아래 주황 번역 결과 카드(#outBubble .bubble-top .acts) 안으로 실제 DOM 이동
        · 작은 ⚙️(#v221EarSetBtn) hidden · 빈 3번째 줄(#v222ModeRow) hidden
        · 맨 위 전체 설정(#setModal) 안에 🔋 배터리 · 절전 제외 섹션(#v339SetBatt) 통합 — 원본 #v243BattBox 문구를 그대로 비춰 7개 국어 유지
     ④ 🔄 말하기 순서 바꾸기 2단 구성
        · 파란 [🔄 말하기 순서 바꾸기](#midTurnBtn) 바를 .tail 째로 [대화 모드 ▾](#v337ModeBtn) 바로 밑(#v339SwapRow)으로 이동
        · 바로 오른쪽에 글씨 없는 작은 🔄 버튼(#v339MiniSwapBtn) 한 줄 도킹 (모드 활성 시 표시)
        · 작은 🔄 는 손가락 드래그로 화면 어디로든 이동(8px 임계값으로 탭/드래그 구분)
          · 위치는 localStorage jb339_mini_swap_pos 에 저장 · 화면 안쪽으로 클램프 · 화면 크기 바뀌면 다시 클램프
          · 탭(클릭)하면 즉시 window.jb318.switchTurnNow() 호출
          · 되돌리기: 테스트 패널의 「↺ 🔄 버튼 위치 초기화」
   ===================================================================== */
(function(){
  'use strict';
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  var T = {
    lockBtn: { ko:'🔒 켜놓기 모드 (시험)', en:'🔒 Keep-on mode (test)', ja:'🔒 つけっぱなしモード（テスト）', zh:'🔒 常开模式（测试）', th:'🔒 โหมดเปิดค้าง (ทดสอบ)', vi:'🔒 Chế độ bật liên tục (thử)', es:'🔒 Modo siempre activo (prueba)', ru:'🔒 Режим продолжения (тестовый)' },
    lockOff: { ko:'🛑 켜놓기 (시험) 끄기', en:'🛑 Turn off keep-on (test)', ja:'🛑 つけっぱなし（テスト）を止める', zh:'🛑 关闭常开（测试）', th:'🛑 ปิดโหมดเปิดค้าง (ทดสอบ)', vi:'🛑 Tắt chế độ bật liên tục (thử)', es:'🛑 Apagar siempre activo (prueba)', ru:'🛑 Отключить поддержание (тест)' },
    lockOffState: { ko:'지금: 꺼짐 · 누르면 켜져요 (Deepgram 연결 시 JS 확정 타이머 OFF · KeepAlive ON)', en:'Now: off · tap to start (JS end timer OFF on Deepgram · KeepAlive ON)', ja:'今: オフ · 押すと開始（Deepgram 接続時は JS 確定タイマー OFF · KeepAlive ON）', zh:'当前：关闭 · 点按开启（Deepgram 连接时 JS 确定计时器 OFF · KeepAlive ON）', th:'ตอนนี้: ปิด · แตะเพื่อเริ่ม (Deepgram เชื่อมต่อ = ปิดตัวจับเวลา JS · KeepAlive ON)', vi:'Hiện tại: tắt · chạm để bật (Deepgram = tắt hẹn giờ JS · KeepAlive ON)', es:'Ahora: apagado · toca para iniciar (Deepgram = temporizador JS OFF · KeepAlive ON)', ru:'Сейчас: выключено · нажмите, чтобы начать (таймер окончания JS выключен в Deepgram · KeepAlive включен)' },
    lockOnState: { ko:'지금: 켜놓기 (시험) 듣는 중 · Deepgram 이면 JS 확정 타이머 0 · KeepAlive ON', en:'Now: keep-on (test) listening · JS end timer 0 on Deepgram · KeepAlive ON', ja:'今: つけっぱなし（テスト）聞き取り中 · Deepgram なら JS 確定タイマー 0 · KeepAlive ON', zh:'当前：常开（测试）收听中 · Deepgram 时 JS 确定计时器 0 · KeepAlive ON', th:'ตอนนี้: โหมดเปิดค้าง (ทดสอบ) กำลังฟัง · Deepgram = ตัวจับเวลา JS 0 · KeepAlive ON', vi:'Hiện tại: đang nghe chế độ bật liên tục (thử) · Deepgram = hẹn giờ JS 0 · KeepAlive ON', es:'Ahora: escuchando siempre activo (prueba) · Deepgram = temporizador JS 0 · KeepAlive ON', ru:'Теперь: продолжаемое (тестовое) прослушивание · Таймер завершения JS 0 на Deepgram · KeepAlive включен' },
    lockToast: { ko:'🔒 켜놓기 모드 (시험) 켬 · Deepgram 이면 JS 타이머 없이 말 끝만으로 번역해요', en:'🔒 Keep-on mode (test) on · on Deepgram it translates on speech end only, no JS timer', ja:'🔒 つけっぱなしモード（テスト）ON · Deepgram なら JS タイマーなしで発話終了だけで翻訳', zh:'🔒 已开启常开模式（测试）· Deepgram 时不用 JS 计时器，仅按说完翻译', th:'🔒 เปิดโหมดเปิดค้าง (ทดสอบ) แล้ว · Deepgram ใช้แค่จบคำพูดโดยไม่มีตัวจับเวลา JS', vi:'🔒 Đã bật chế độ bật liên tục (thử) · trên Deepgram dịch ngay khi nói xong, không cần hẹn giờ JS', es:'🔒 Modo siempre activo (prueba) activado · con Deepgram traduce al terminar de hablar sin temporizador JS', ru:'🔒 Режим продолжения (тестовый) включен · в Deepgram он переводит только в конце речи, без таймера JS' },
    lockStopToast: { ko:'🛑 켜놓기 (시험) 껐어요', en:'🛑 Keep-on (test) off', ja:'🛑 つけっぱなし（テスト）を止めました', zh:'🛑 已关闭常开（测试）', th:'🛑 ปิดโหมดเปิดค้าง (ทดสอบ) แล้ว', vi:'🛑 Đã tắt chế độ bật liên tục (thử)', es:'🛑 Siempre activo (prueba) apagado', ru:'🛑 Продолжать (тестировать) выключено' },
    lockFail: { ko:'켜놓기 (시험)을 시작하지 못했어요 · 마이크 권한을 확인해 주세요', en:'Could not start keep-on (test) · check microphone permission', ja:'つけっぱなし（テスト）を開始できませんでした · マイク権限を確認してください', zh:'无法启动常开（测试）· 请检查麦克风权限', th:'เริ่มโหมดเปิดค้าง (ทดสอบ) ไม่ได้ · กรุณาตรวจสอบสิทธิ์ไมโครโฟน', vi:'Không thể bật chế độ bật liên tục (thử) · hãy kiểm tra quyền micro', es:'No se pudo iniciar siempre activo (prueba) · revisa el permiso del micrófono', ru:'Не удалось запустить режим продолжения (тест) · проверьте разрешение микрофона' },
    chipTxt: { ko:'🔒 켜놓기 (시험) · 탭해서 끄기', en:'🔒 Keep-on (test) · tap to stop', ja:'🔒 つけっぱなし（テスト）· タップで止める', zh:'🔒 常开（测试）· 点按关闭', th:'🔒 เปิดค้าง (ทดสอบ) · แตะเพื่อปิด', vi:'🔒 Bật liên tục (thử) · chạm để tắt', es:'🔒 Siempre activo (prueba) · toca para detener', ru:'🔒 Продолжать (тест) · нажмите, чтобы остановить' },
    swapResetBtn: { ko:'↺ 🔄 버튼 위치 초기화', en:'↺ Reset 🔄 button position', ja:'↺ 🔄 ボタン位置を戻す', zh:'↺ 🔄 按钮位置复位', th:'↺ รีเซ็ตตำแหน่งปุ่ม 🔄', vi:'↺ Đưa nút 🔄 về chỗ cũ', es:'↺ Restablecer posición del botón 🔄', ru:'↺ Сбросить положение кнопки 🔄' },
    swapResetToast: { ko:'🔄 버튼을 말하기 순서 바꾸기 옆으로 되돌렸어요', en:'🔄 button is back next to the swap bar', ja:'🔄 ボタンを「話す順番を変える」の横に戻しました', zh:'🔄 按钮已放回「换说话顺序」旁边', th:'ย้ายปุ่ม 🔄 กลับไปข้างปุ่มสลับลำดับพูดแล้ว', vi:'Đã đưa nút 🔄 về cạnh nút đổi lượt nói', es:'El botón 🔄 volvió junto al botón de cambiar turno', ru:'Кнопка 🔄 снова рядом с панелью подкачки' },
    miniSwapAria: { ko:'말하기 순서 바꾸기 · 끌어서 옮기기 · 탭하면 순서 바뀜', en:'Switch speaking order · drag to move · tap to swap', ja:'話す順番を切り替え · ドラッグで移動 · タップで切替', zh:'切换说话顺序 · 拖动移动 · 点按切换', th:'สลับลำดับการพูด · ลากเพื่อย้าย · แตะเพื่อสลับ', vi:'Đổi lượt nói · kéo để di chuyển · chạm để đổi', es:'Cambiar turno de habla · arrastra para mover · toca para cambiar', ru:'Изменить порядок речи · перетащить, чтобы переместить · коснуться, чтобы поменять местами' },
    battHead: { ko:'🔋 배터리 · 절전 제외', en:'🔋 Battery · exclude from sleep', ja:'🔋 バッテリー · スリープ除外', zh:'🔋 电池 · 不受休眠限制', th:'🔋 แบตเตอรี่ · ยกเว้นการจำศีล', vi:'🔋 Pin · miễn chế độ ngủ', es:'🔋 Batería · excluir de hibernación', ru:'🔋 Батарея · выключить из сна' },
    battMust: { ko:'⚠️ 배터리 설정을 켜야 사용 가능해요', en:'⚠️ Turn on battery settings to use this', ja:'⚠️ バッテリー設定をオンにすると使えます', zh:'⚠️ 开启电池设置后才能使用', th:'⚠️ ต้องเปิดการตั้งค่าแบตเตอรี่ก่อนจึงใช้ได้', vi:'⚠️ Cần bật cài đặt pin để sử dụng', es:'⚠️ Activa los ajustes de batería para usarlo', ru:'⚠️ Чтобы использовать эту функцию, включите настройки батареи.' },
    battGo: { ko:'⚙️ 배터리 설정 열기', en:'⚙️ Open battery settings', ja:'⚙️ バッテリー設定を開く', zh:'⚙️ 打开电池设置', th:'⚙️ เปิดการตั้งค่าแบตเตอรี่', vi:'⚙️ Mở cài đặt pin', es:'⚙️ Abrir ajustes de batería', ru:'⚙️ Открыть настройки батареи' },
    battExcl: { ko:'🔋 배터리 절전 제외 설정 열기', en:'🔋 Open battery sleep-exclusion settings', ja:'🔋 バッテリーのスリープ除外設定を開く', zh:'🔋 打开电池休眠排除设置', th:'🔋 เปิดการตั้งค่ายกเว้นการจำศีลของแบตเตอรี่', vi:'🔋 Mở cài đặt miễn ngủ pin', es:'🔋 Abrir ajustes para excluir de hibernación', ru:'🔋 Откройте настройки исключения режима сна батареи.' },
    battHint: { ko:'화면을 꺼 두면 삼성 배터리 최적화·잠자는 앱이 June bee 를 재워 번역이 멈출 수 있어요 · 배터리 절전 제외로 바꾸면 화면이 꺼져도 계속 번역해요', en:'With the screen off, battery optimization may put June bee to sleep · exclude it from sleep to keep translating', ja:'画面を消すと最適化で June bee が休止することがあります · スリープ除外にすると消しても翻訳を続けます', zh:'熄屏后电池优化可能让 June bee 休眠 · 设为不受休眠限制即可熄屏继续翻译', th:'เมื่อปิดจอ การประหยัดแบตอาจทำให้ June bee หลับ · ตั้งเป็นยกเว้นการจำศีลเพื่อแปลต่อได้', vi:'Khi tắt màn hình, tối ưu pin có thể cho June bee ngủ · hãy miễn ngủ để tiếp tục dịch', es:'Con la pantalla apagada la optimización puede dormir June bee · exclúyelo de hibernación para seguir traduciendo', ru:'При выключенном экране оптимизация батареи может усыпить June Bee · исключить ее из спящего режима, чтобы продолжать переводить' },
    battWeb: { ko:'배터리 설정은 앱에서만 열 수 있어요', en:'Battery settings can only be opened in the app', ja:'バッテリー設定はアプリでのみ開けます', zh:'电池设置只能在应用中打开', th:'เปิดการตั้งค่าแบตเตอรี่ได้ในแอปเท่านั้น', vi:'Chỉ mở được cài đặt pin trong ứng dụng', es:'Los ajustes de batería solo se abren en la app', ru:'Настройки батареи можно открыть только в приложении.' }
  };
  var LS_POS = 'jb339_mini_swap_pos';
  var THRESH = 8;
  var lockOn = false;
  var pos = null;
  var drag = null;
  var lastPointerUpAt = 0;
  var battHintOpen = false;

  function nowMs(){ try{ return Date.now(); }catch(e){ return 0; } }
  function el(id){ try{ return (typeof document !== 'undefined' && document && document.getElementById) ? document.getElementById(id) : null; }catch(e){ return null; } }
  function lsGet(k){ try{ return window.localStorage.getItem(k); }catch(e){ return null; } }
  function lsSet(k, v){ try{ window.localStorage.setItem(k, String(v)); }catch(e){} }
  function lsDel(k){ try{ window.localStorage.removeItem(k); }catch(e){} }
  function langNow(){
    var l = 'ko';
    try{ l = String(lsGet('ui_lang_v1') || 'ko'); }catch(e){}
    if(l === 'zh-TW' || l === 'zh-CN' || l === 'zh_CN') l = 'zh';
    if(LANGS.indexOf(l) < 0) l = 'en';
    return l;
  }
  function tr(k){
    var e = T[k] || {};
    return e[langNow()] || e.ko || e.en || '';
  }
  function toast(msg){
    try{ if(window.jb318 && typeof window.jb318.toast === 'function'){ window.jb318.toast(msg); return true; } }catch(e0){}
    try{ if(typeof window.toast === 'function'){ window.toast(msg); return true; } }catch(e1){}
    try{ if(typeof window.v215Toast === 'function'){ window.v215Toast(msg); return true; } }catch(e2){}
    return false;
  }
  function stopProp(ev){ try{ if(ev && ev.preventDefault) ev.preventDefault(); if(ev && ev.stopPropagation) ev.stopPropagation(); }catch(e){} }

  /* ---------- Deepgram 연결 감지 ---------- */
  function dgOn(){
    try{ if(window.jb335 && typeof window.jb335.isDeepgram === 'function') return !!window.jb335.isDeepgram(); }catch(e){}
    try{
      var A = window.AndroidNative;
      if(A && A.ok){
        if(typeof A.isDeepgramFirst === 'function' && !A.isDeepgramFirst()) return false;
        if(typeof A.hasDeepgramKey === 'function' && !A.hasDeepgramKey()) return false;
        return true;
      }
    }catch(e2){}
    return false;
  }
  /* index.html armLockSilenceTimer 가 부른다 — Deepgram 연결 중이면 JS 확정 타이머를 아예 걸지 않는다 */
  function lockTimerOff(){ return dgOn(); }
  /* index.html r.onend(켜놓기) 가 부른다 — Deepgram 연결 중이면 srEnd 에서 JS 대기 없이 바로 확정 */
  function lockFinalNow(){ return dgOn(); }

  /* v335 v335Off 도 감싼다 — 켜놓기 (시험) + Deepgram 이면 자동모드 확정 타이머(armGatherTimer) 도 절대 걸리지 않게 */
  function wrapV335Off(){
    try{
      if(typeof window.v335Off !== 'function' || window.v335Off.__v339Wrap) return false;
      var orig = window.v335Off;
      var w = function(){ try{ if(lockActive() && dgOn()) return true; }catch(e){} return orig(); };
      w.__v339Wrap = true;
      window.v335Off = w;
      return true;
    }catch(e){ return false; }
  }

  /* ---------- CSS ---------- */
  function injectCss(){
    try{
      if(el('v339Style')) return true;
      if(typeof document === 'undefined' || !document || !document.createElement) return false;
      var st = document.createElement('style');
      st.id = 'v339Style';
      st.textContent =
        /* ② 핸즈프리 모드 PRO 설정 시트 정리 — 중복 선택 박스 · 구버전 출력 방식 박스 숨김 (ID 호환 유지) */
        '#v256MicModeBox{display:none !important}' +
        '#v221EarOutLabel,#v221EarOutHint,#v221EarCard .v221earout,#v263EarDivider{display:none !important}' +
        /* ③ 작은 ⚙️ · 빈 3번째 줄(#v222ModeRow) 숨김 */
        '#v221EarSetBtn{display:none !important}' +
        '#v222ModeRow{display:none !important}' +
        /* ③ 📣 — 주황 카드 상단 컨트롤 줄(.acts) 안 */
        '#autoReadBtn.v339acts{flex:0 0 auto !important;align-self:center;min-width:0;padding:6px 8px !important;font-size:12px !important;line-height:1.1 !important;border-radius:11px !important;border:0 !important;background:rgba(255,255,255,.2) !important;color:#fff !important}' +
        '#autoReadBtn.v339acts.on{background:rgba(255,255,255,.38) !important}' +
        '#outBubble .bubble-top{gap:6px;flex-wrap:nowrap}' +
        '#outBubble .bubble-top .acts{gap:3px;flex-wrap:nowrap;flex:1 1 auto;min-width:0;justify-content:flex-end}' +
        '#outBubble .bubble-top .acts button{flex:0 0 auto;white-space:nowrap}' +
        '@media (max-width:380px){#outBubble .acts button{font-size:11.5px;padding:6px 7px}#autoReadBtn.v339acts{padding:6px 7px !important;font-size:11.5px !important}}' +
        /* ③ 🔋 배터리 · 절전 제외 섹션 (전체 설정 #setModal 안) */
        '#v339SetBatt{margin:2px 0 12px;padding:10px 10px 8px;border-radius:14px;border:1.5px solid var(--line);background:var(--soft)}' +
        '#v339SetBatt #v339SetBattBox{cursor:pointer}' +
        '#v339SetBatt #v339SetBattMust{margin:0 0 8px;padding:9px 10px;border-radius:12px;background:#fff1dc;border:1.5px solid var(--accent);color:#b3400a;font-size:14px;font-weight:900;line-height:1.3;text-align:center;letter-spacing:-.2px}' +
        '#v339SetBatt #v339SetBattGo{display:block;width:100%;min-height:44px;margin:0 0 4px;border:0;border-radius:12px;background:var(--accent);color:#fff;font-family:inherit;font-size:13.5px;font-weight:900;cursor:pointer}' +
        '#v339SetBatt #v339SetBattState{margin:4px 0 8px;font-size:12px;font-weight:800;color:var(--sub);text-align:center}' +
        '#v339SetBatt #v339SetBattState.v243on{color:#15803d}' +
        '#v339SetBatt #v339SetBattExcl{display:block;width:100%;min-height:42px;border:1.5px solid var(--accent);border-radius:12px;background:var(--card);color:var(--accent-ink);font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
        '#v339SetBatt #v339SetBattHint{margin:8px 2px 0;font-size:11.5px;line-height:1.45;color:var(--sub)}' +
        /* ④ 🔄 말하기 순서 바꾸기 2단 — [대화 모드 ▾] 바로 밑 한 줄 + 작은 🔄 도킹 */
        /* v365 (#22): 주황 바↔파란 바 사이 여백 5px(4~6px) + 파란 바 위 주황색 마름모(.tail:after) 삭제 */
        '#v339SwapRow{display:none;align-items:stretch;gap:5px;width:100%;margin:5px 0 8px}' +
        '#v339SwapRow.on{display:flex}' +
        '#v339SwapRow>.tail{flex:1 1 auto;min-width:0;min-height:0;padding:0;display:flex;align-items:stretch;justify-content:center}' +
        '#v339SwapRow>.tail>.midturn{flex:1 1 auto;min-width:0;margin:0}' +
        '#v339SwapRow>.tail:after,#v339SwapRow>.tail::after{display:none !important;content:none !important}',
        '#v339MiniSwapBtn{flex:0 0 46px;width:46px;height:46px;min-height:46px;padding:0;display:inline-flex;align-items:center;justify-content:center;border:0;border-radius:14px;background:#2563eb;color:#fff;font-family:inherit;font-size:20px;font-weight:900;line-height:1;box-shadow:0 3px 10px rgba(37,99,235,.34);cursor:pointer;touch-action:none;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;-webkit-tap-highlight-color:transparent}' +
        '#v339MiniSwapBtn:active{transform:scale(.97);filter:brightness(.94)}' +
        '#v339MiniSwapBtn.v339float{position:fixed;z-index:100055;width:48px;height:48px;border-radius:50%;box-shadow:0 6px 18px rgba(0,0,0,.36);opacity:.96}' +
        /* ① 숨은 테스트 패널 — 🔒 켜놓기 모드 (시험) */
        '#v339TestBlock{margin:8px 0 2px;padding-top:8px;border-top:1px dashed #c084fc}' +
        '#v339LockChip{position:fixed;left:50%;top:calc(8px + env(safe-area-inset-top,0px));transform:translateX(-50%);z-index:100080;display:none;align-items:center;justify-content:center;max-width:94vw;padding:8px 13px;border-radius:999px;border:1.5px solid #f59e0b;background:#111827;color:#fff;font-family:inherit;font-size:12.5px;font-weight:900;line-height:1.2;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;box-shadow:0 4px 16px rgba(0,0,0,.42);cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        '#v339LockChip.on{display:inline-flex}';
      (document.head || document.documentElement || document.body).appendChild(st);
      return true;
    }catch(e){ return false; }
  }

  /* ---------- ③ 📣 이동 ---------- */
  function moveReadBtn(){
    try{
      var ar = el('autoReadBtn'); if(!ar) return false;
      var acts = (document.querySelector ? document.querySelector('#outBubble .bubble-top .acts') : null);
      if(!acts) return false;
      if(ar.parentNode === acts){ try{ ar.classList.add('v339acts'); }catch(e0){} return true; }
      var sp = el('speakBtn');
      if(sp && sp.parentNode === acts && sp.nextSibling) acts.insertBefore(ar, sp.nextSibling);
      else acts.appendChild(ar);
      try{ if(ar.classList) ar.classList.add('v339acts'); }catch(e1){}
      return true;
    }catch(e){ return false; }
  }

  /* ---------- ④ 말하기 순서 바꾸기 2단 구성 ---------- */
  function ensureSwapRow(){
    try{
      var mb = el('v337ModeBtn'); var rowG = mb ? mb.parentNode : null;
      if(!rowG || !rowG.parentNode) return false;
      var row = el('v339SwapRow');
      if(!row){
        if(!document.createElement) return false;
        row = document.createElement('div'); row.id = 'v339SwapRow'; row.className = 'v339swaprow';
        if(rowG.nextSibling) rowG.parentNode.insertBefore(row, rowG.nextSibling);
        else rowG.parentNode.appendChild(row);
      }
      var tail = (document.querySelector ? document.querySelector('.tail') : null);
      if(tail && tail.parentNode !== row) row.appendChild(tail);
      return true;
    }catch(e){ return false; }
  }
  function ptOf(ev){
    if(ev){
      if(ev.touches && ev.touches.length) return { x: ev.touches[0].clientX, y: ev.touches[0].clientY };
      if(ev.changedTouches && ev.changedTouches.length) return { x: ev.changedTouches[0].clientX, y: ev.changedTouches[0].clientY };
      if(typeof ev.clientX === 'number') return { x: ev.clientX, y: ev.clientY };
    }
    return { x: 0, y: 0 };
  }
  function clampPos(x, y){
    var b = el('v339MiniSwapBtn');
    var bw = b ? (b.offsetWidth || 48) : 48;
    var bh = b ? (b.offsetHeight || 48) : 48;
    var w = (typeof window !== 'undefined' && window.innerWidth) ? window.innerWidth : 360;
    var h = (typeof window !== 'undefined' && window.innerHeight) ? window.innerHeight : 640;
    if(!(bw > 0)) bw = 48;
    if(!(bh > 0)) bh = 48;
    var nx = Math.max(6, Math.min(Number(x) || 0, w - bw - 6));
    var ny = Math.max(6, Math.min(Number(y) || 0, h - bh - 6));
    return { x: Math.round(nx), y: Math.round(ny) };
  }
  function loadPos(){
    var raw = lsGet(LS_POS); if(!raw) return null;
    try{
      var o = JSON.parse(raw);
      if(o && isFinite(Number(o.x)) && isFinite(Number(o.y))) return { x: Number(o.x), y: Number(o.y) };
    }catch(e){}
    return null;
  }
  function applyPos(){
    var b = el('v339MiniSwapBtn'); if(!b) return false;
    if(pos && isFinite(pos.x) && isFinite(pos.y)){
      pos = clampPos(pos.x, pos.y);
      try{ if(b.classList) b.classList.add('v339float'); b.style.left = pos.x + 'px'; b.style.top = pos.y + 'px'; }catch(e){}
    } else {
      try{ if(b.classList) b.classList.remove('v339float'); b.style.left = ''; b.style.top = ''; }catch(e2){}
    }
    return true;
  }
  function switchNow(){
    try{ if(window.jb318 && typeof window.jb318.switchTurnNow === 'function'){ window.jb318.switchTurnNow(); return true; } }catch(e){}
    try{ var m = el('midTurnBtn'); if(m && m.click) m.click(); }catch(e2){}
    return false;
  }
  function dragDown(ev){
    var b = el('v339MiniSwapBtn'); if(!b) return;
    if(ev && ev.type === 'pointerdown' && ev.button != null && ev.button !== 0) return;
    var p = ptOf(ev);
    var r = b.getBoundingClientRect ? b.getBoundingClientRect() : { left: 0, top: 0 };
    drag = { on: true, moved: false, sx: p.x, sy: p.y, ox: r.left, oy: r.top };
    try{ if(ev && ev.type === 'pointerdown' && ev.pointerId != null && b.setPointerCapture) b.setPointerCapture(ev.pointerId); }catch(e){}
    try{ if(ev && ev.cancelable && ev.preventDefault) ev.preventDefault(); }catch(e2){}
  }
  function dragMove(ev){
    if(!drag || !drag.on) return false;
    var p = ptOf(ev);
    var dx = p.x - drag.sx, dy = p.y - drag.sy;
    if(!drag.moved && Math.abs(dx) < THRESH && Math.abs(dy) < THRESH) return false;   /* 8px 임계값 — 탭과 드래그 구분 */
    drag.moved = true;
    drag.lx = p.x; drag.ly = p.y;
    var c = clampPos(drag.ox + dx, drag.oy + dy);
    pos = c;
    var b = el('v339MiniSwapBtn');
    if(b){
      try{ if(b.classList) b.classList.add('v339float'); b.style.left = c.x + 'px'; b.style.top = c.y + 'px'; }catch(e){}
    }
    try{ if(ev && ev.cancelable && ev.preventDefault) ev.preventDefault(); }catch(e2){}
    return true;
  }
  /* v356: 말하기 순서 바꾸기 바(#v339SwapRow / #midTurnBtn) 근처에 놓으면 원위치로 자석 도킹 */
  var MAGNET_DIST = 72;
  function nearDockTarget(x, y){
    try{
      var ids = ['v339SwapRow', 'midTurnBtn'], i;
      for(i = 0; i < ids.length; i++){
        var e = el(ids[i]); if(!e || !e.getBoundingClientRect) continue;
        if(e.hidden) continue;
        var r = e.getBoundingClientRect(); if(!(r.width > 0 && r.height > 0)) continue;
        var dx = x < r.left ? (r.left - x) : (x > r.right ? x - r.right : 0);
        var dy = y < r.top ? (r.top - y) : (y > r.bottom ? y - r.bottom : 0);
        if(Math.sqrt(dx * dx + dy * dy) <= MAGNET_DIST) return true;
      }
    }catch(e){}
    return false;
  }
  function dragUp(ev){
    if(!drag || !drag.on) return false;
    var moved = drag.moved;
    var ux = drag.sx, uy = drag.sy;
    try{
      if(ev){
        if(typeof ev.clientX === 'number' && ev.clientX > 0){ ux = ev.clientX; uy = ev.clientY; }
        else if(ev.changedTouches && ev.changedTouches[0]){ ux = ev.changedTouches[0].clientX; uy = ev.changedTouches[0].clientY; }
      }
    }catch(eP){}
    if(moved && pos && nearDockTarget(ux, uy)){
      drag.on = false; lastPointerUpAt = nowMs();
      resetSwapPos();
      return true;
    }
    drag.on = false;
    lastPointerUpAt = nowMs();
    if(moved){
      if(pos) lsSet(LS_POS, JSON.stringify(pos));
      return true;
    }
    switchNow();
    return false;
  }
  function bindMini(b){
    try{
      if(!b || b.__v339Bound) return false;
      b.__v339Bound = true;
      var hasPtr = (typeof window !== 'undefined' && typeof window.PointerEvent !== 'undefined');
      if(hasPtr){
        b.addEventListener('pointerdown', dragDown);
        window.addEventListener('pointermove', dragMove, { passive: false });
        window.addEventListener('pointerup', dragUp);
        window.addEventListener('pointercancel', dragUp);
      } else {
        b.addEventListener('touchstart', dragDown, { passive: false });
        window.addEventListener('touchmove', dragMove, { passive: false });
        window.addEventListener('touchend', dragUp);
        window.addEventListener('touchcancel', dragUp);
      }
      b.addEventListener('click', function(ev){
        if(nowMs() - lastPointerUpAt < 600) return;   /* 포인터 탭은 dragUp 에서 이미 처리 */
        try{ if(ev && ev.preventDefault) ev.preventDefault(); }catch(e){}
        switchNow();
      });
      return true;
    }catch(e){ return false; }
  }
  function ensureMini(){
    try{
      var row = el('v339SwapRow'); if(!row) return null;
      var b = el('v339MiniSwapBtn');
      if(!b){
        if(!document.createElement) return null;
        b = document.createElement('button');
        b.type = 'button'; b.id = 'v339MiniSwapBtn'; b.className = 'v339miniswap';
        b.textContent = '🔄';
        try{ b.setAttribute('aria-label', tr('miniSwapAria')); b.title = tr('miniSwapAria'); }catch(e0){}
        bindMini(b);
        row.appendChild(b);
      }
      if(!pos) pos = loadPos();
      applyPos();
      return b;
    }catch(e){ return null; }
  }
  function resetSwapPos(){
    lsDel(LS_POS);
    pos = null;
    applyPos();
    toast(tr('swapResetToast'));
    return true;
  }
  function paintSwap(){
    var mt = el('midTurnBtn');
    var active = !!(mt && !mt.hidden);
    var row = el('v339SwapRow');
    if(row){
      try{
        if(active){ if(!row.classList.contains('on')) row.classList.add('on'); }
        else if(row.classList.contains('on')) row.classList.remove('on');
      }catch(e0){}
    }
    var b = el('v339MiniSwapBtn');
    if(b && b.getAttribute){
      var aria = tr('miniSwapAria');
      if(b.getAttribute('aria-label') !== aria){ try{ b.setAttribute('aria-label', aria); b.title = aria; }catch(e1){} }
    }
    return active;
  }

  /* ---------- ③ 🔋 배터리 · 절전 제외 (전체 설정 #setModal 안) ---------- */
  function mirror(id, txt){
    var e = el(id);
    if(e && txt != null && e.textContent !== txt) e.textContent = txt;
  }
  function openBattSettings(){
    var g = el('v263BattGoBtn');
    if(g && typeof g.click === 'function'){ try{ g.click(); }catch(e0){} return true; }
    try{
      var A = window.AndroidNative;
      if(A && typeof A.openBatteryOptimizationSettings === 'function') return !!A.openBatteryOptimizationSettings();
    }catch(e1){}
    toast(tr('battWeb'));
    return false;
  }
  function toggleBattHint(){
    battHintOpen = !battHintOpen;
    var h = el('v339SetBattHint'), b = el('v339SetBattExcl');
    if(h){ try{ h.hidden = !battHintOpen; }catch(e0){} }
    if(b){ try{ b.setAttribute('aria-expanded', battHintOpen ? 'true' : 'false'); }catch(e1){} }
    return battHintOpen;
  }
  function ensureSetBatt(){
    try{
      var sm = el('setModal'); if(!sm) return false;
      if(el('v339SetBatt')) return true;
      if(!document.createElement) return false;
      var card = sm.querySelector ? sm.querySelector('.procard') : null; if(!card) return false;
      var box = document.createElement('div');
      box.id = 'v339SetBatt';
      box.innerHTML =
        '<div class="v304SetHead" id="v339SetBattHead"></div>' +
        '<div id="v339SetBattBox">' +
          '<p id="v339SetBattMust"></p>' +
          '<button type="button" id="v339SetBattGo"></button>' +
          '<p id="v339SetBattState"></p>' +
          '<button type="button" id="v339SetBattExcl" aria-expanded="false"></button>' +
          '<p id="v339SetBattHint" hidden></p>' +
        '</div>';
      var anchor = el('v304SetSec2') || el('setCloseBtn');
      if(anchor && anchor.parentNode === card) card.insertBefore(box, anchor);
      else card.appendChild(box);
      var go = el('v339SetBattGo'), ex = el('v339SetBattExcl'), bb = el('v339SetBattBox');
      if(go) go.addEventListener('click', function(ev){ stopProp(ev); openBattSettings(); });
      if(ex) ex.addEventListener('click', function(ev){ stopProp(ev); toggleBattHint(); });
      if(bb) bb.addEventListener('click', function(ev){
        var t = ev && ev.target;
        if(t && (t.id === 'v339SetBattGo' || t.id === 'v339SetBattExcl')) return;
        toggleBattHint();
      });
      paintSetBatt();
      return true;
    }catch(e){ return false; }
  }
  function paintSetBatt(){
    if(!el('v339SetBatt')) return false;
    var head = el('v339SetBattHead');
    if(head && head.textContent !== tr('battHead')) head.textContent = tr('battHead');
    var m = el('v304BattMust'); mirror('v339SetBattMust', (m && m.textContent) ? m.textContent : tr('battMust'));
    var g = el('v263BattGoBtn'); mirror('v339SetBattGo', (g && g.textContent) ? g.textContent : tr('battGo'));
    var st = el('v243BattState'); mirror('v339SetBattState', (st && st.textContent) ? st.textContent : '');
    var ex = el('v243BattBtn'); mirror('v339SetBattExcl', (ex && ex.textContent) ? ex.textContent : tr('battExcl'));
    var h = el('v243BattHint'); mirror('v339SetBattHint', (h && h.textContent) ? h.textContent : tr('battHint'));
    var s2 = el('v339SetBattState');
    if(s2 && s2.classList){
      try{ if(st && st.classList && st.classList.contains('v243on')) s2.classList.add('v243on'); else s2.classList.remove('v243on'); }catch(e0){}
    }
    return true;
  }

  /* ---------- ① 🔒 켜놓기 모드 (시험) ---------- */
  function lockActive(){
    try{ if(window.jb318 && typeof window.jb318.lockState === 'function') return !!window.jb318.lockState().on; }catch(e){}
    return false;
  }
  function startLock(){
    if(lockActive()) return true;
    try{
      if(window.jb318 && window.jb318.st){
        var s = window.jb318.st();
        if(s && s.dialogOn && typeof window.jb318.stopDialog === 'function') window.jb318.stopDialog();
        if(s && s.earOn && typeof window.jb318.v221EarStop === 'function') window.jb318.v221EarStop();
      }
    }catch(e0){}
    /* v341 🐛 설정창(#setModal)을 닫을 때 v177 이 '자동 대화 모드'를 되살리지 않게 예약을 지운다
       · 설정 모달도 v177AwayNow() 의 덮개(…Modal)라서, 자동모드 중에 설정을 열면 v177Resume=true → 닫는 순간 dialogStart 가
         켜놓기 인식기를 stopRecog() 로 끊어 버렸다 (켜놓기가 꺼진 것처럼 무입력) */
    try{ if(window.jb177 && typeof window.jb177.state === 'function' && window.jb177.state().resume && typeof window.jb177.stopAuto === 'function') window.jb177.stopAuto('v341-lock', false); }catch(eV341){}
    var ok = false;
    try{ if(window.jb318 && typeof window.jb318.lockStart === 'function') ok = !!window.jb318.lockStart('src'); }catch(e1){ ok = false; }
    lockOn = !!ok;
    if(ok){
      try{ if(window.jb337 && typeof window.jb337.kaForce === 'function') window.jb337.kaForce(true); }catch(e2){}
      toast(tr('lockToast'));
    } else {
      toast(tr('lockFail'));
    }
    paintAll();
    return !!ok;
  }
  function stopLock(){
    lockOn = false;
    try{ if(window.jb318 && typeof window.jb318.lockStop === 'function') window.jb318.lockStop(); }catch(e){}
    try{ if(window.jb337 && typeof window.jb337.kaForce === 'function') window.jb337.kaForce(false); }catch(e2){}
    toast(tr('lockStopToast'));
    paintAll();
    return true;
  }
  function toggleLock(){ return lockActive() ? stopLock() : startLock(); }

  function ensureTestExtra(){
    try{
      var box = el('v338TestPanel'); if(!box) return false;
      if(el('v339TestBlock')) return true;
      if(!document.createElement) return false;
      var d = document.createElement('div');
      d.id = 'v339TestBlock';
      d.innerHTML =
        '<button type="button" class="v338tpBtn" id="v339LockTestBtn"></button>' +
        '<button type="button" class="v338tpBtn" id="v339SwapResetBtn"></button>' +
        '<p class="v338tpState" id="v339LockTestState"></p>';
      box.appendChild(d);
      var lb = el('v339LockTestBtn'), rb = el('v339SwapResetBtn');
      if(lb) lb.addEventListener('click', function(ev){ stopProp(ev); toggleLock(); });
      if(rb) rb.addEventListener('click', function(ev){ stopProp(ev); resetSwapPos(); });
      paintTestExtra();
      return true;
    }catch(e){ return false; }
  }
  function paintTestExtra(){
    if(!el('v339TestBlock')) return false;
    var live = lockActive();
    if(lockOn !== live) lockOn = live;
    var lb = el('v339LockTestBtn');
    if(lb){
      var lt = tr(live ? 'lockOff' : 'lockBtn');
      if(lb.textContent !== lt) lb.textContent = lt;
      try{ if(lb.classList){ if(live) lb.classList.add('on'); else lb.classList.remove('on'); } }catch(e0){}
      try{ lb.setAttribute('aria-pressed', live ? 'true' : 'false'); }catch(e1){}
    }
    var rb = el('v339SwapResetBtn');
    if(rb){ var rt = tr('swapResetBtn'); if(rb.textContent !== rt) rb.textContent = rt; }
    var st = el('v339LockTestState');
    if(st){ var stt = tr(live ? 'lockOnState' : 'lockOffState'); if(st.textContent !== stt) st.textContent = stt; }
    return true;
  }
  function ensureChip(){
    try{
      var c = el('v339LockChip');
      if(!c){
        if(typeof document === 'undefined' || !document || !document.body || !document.createElement) return null;
        c = document.createElement('button');
        c.type = 'button'; c.id = 'v339LockChip'; c.className = 'v339lockchip';
        c.addEventListener('click', function(ev){ stopProp(ev); stopLock(); });
        document.body.appendChild(c);
      }
      return c;
    }catch(e){ return null; }
  }
  function paintChip(){
    var c = el('v339LockChip'); if(!c) return false;
    var live = lockActive();
    try{
      if(live){ if(!c.classList.contains('on')) c.classList.add('on'); }
      else if(c.classList.contains('on')) c.classList.remove('on');
    }catch(e0){}
    if(live){ var tx = tr('chipTxt'); if(c.textContent !== tx) c.textContent = tx; try{ c.setAttribute('aria-label', tx); }catch(e1){} }
    return live;
  }

  function paintAll(){
    try{ paintSwap(); }catch(e0){}
    try{ paintTestExtra(); }catch(e1){}
    try{ paintChip(); }catch(e2){}
    try{ paintSetBatt(); }catch(e3){}
    return true;
  }

  /* ---------- tick ---------- */
  function tick(){
    if(typeof window.v338PollSkip === 'function' && window.v338PollSkip('v339Tick')) return false;
    try{ injectCss(); }catch(e0){}
    try{ wrapV335Off(); }catch(eW0){}
    try{ moveReadBtn(); }catch(e1){}
    try{ ensureSwapRow(); }catch(e2){}
    try{ ensureMini(); }catch(e3){}
    try{ paintSwap(); }catch(e4){}
    try{ ensureSetBatt(); }catch(e5){}
    try{ var sm = el('setModal'); if(sm && !sm.hidden) paintSetBatt(); }catch(e6){}
    try{ ensureTestExtra(); }catch(e7){}
    var live = lockActive();
    if(lockOn !== live) lockOn = live;
    if(!live && window.jb339LockOk){ try{ window.jb339LockOk = false; }catch(e8){} }
    /* v341 🐛 켜놓기 중에는 자동 대화 모드가 되살아나거나 예약이 남지 않게 — 설정창 닫기·모드 시트 같은 UI 전환으로 꺼지지 않는다 */
    try{
      if(live && window.jb318 && typeof window.jb318.st === 'function' && window.jb318.st().dialogOn && typeof window.jb318.stopDialog === 'function') window.jb318.stopDialog();
      if(live && window.jb177 && typeof window.jb177.state === 'function' && window.jb177.state().resume && typeof window.jb177.stopAuto === 'function') window.jb177.stopAuto('v341-lock', false);
    }catch(eV341t){}
    try{ paintTestExtra(); }catch(e9){}
    try{ ensureChip(); }catch(e10){}
    try{ paintChip(); }catch(e11){}
    return true;
  }

  var tickN = 0;
  function init(){
    try{ injectCss(); }catch(e0){}
    try{ wrapV335Off(); }catch(eW0){}
    try{ moveReadBtn(); }catch(e1){}
    try{ ensureSwapRow(); }catch(e2){}
    try{ ensureMini(); }catch(e3){}
    try{ ensureSetBatt(); }catch(e4){}
    try{ tick(); }catch(e5){}
    try{
      window.addEventListener('resize', function(){ try{ if(pos) applyPos(); }catch(e){} });
      window.addEventListener('orientationchange', function(){ setTimeout(function(){ try{ if(pos) applyPos(); }catch(e){} }, 120); });
    }catch(e6){}
    try{ setInterval(function(){ tickN++; tick(); }, 1200); }catch(e7){}
  }

  try{
    if(typeof window !== 'undefined'){
      window.v339LockTimerOff = lockTimerOff;
      window.v339LockFinalNow = lockFinalNow;
      window.jb339 = {
        version: 373,
        tick: tick, init: init,
        lockActive: lockActive, startLock: startLock, stopLock: stopLock, toggleLock: toggleLock,
        lockTimerOff: lockTimerOff, lockFinalNow: lockFinalNow, dgOn: dgOn,
        wrapV335Off: wrapV335Off, moveReadBtn: moveReadBtn, ensureSwapRow: ensureSwapRow, ensureMini: ensureMini, paintSwap: paintSwap,
        clampPos: clampPos, ptOf: ptOf, dragDown: dragDown, dragMove: dragMove, dragUp: dragUp,
        resetSwapPos: resetSwapPos, switchNow: switchNow, nearDockTarget: nearDockTarget, MAGNET_DIST: MAGNET_DIST,
        ensureSetBatt: ensureSetBatt, paintSetBatt: paintSetBatt, openBattSettings: openBattSettings, toggleBattHint: toggleBattHint,
        ensureTestExtra: ensureTestExtra, paintTestExtra: paintTestExtra, ensureChip: ensureChip, paintChip: paintChip,
        paintAll: paintAll,
        T: T, LS_POS: LS_POS, THRESH: THRESH,
        _state: function(){ return { lockOn: lockOn, pos: pos, battHintOpen: battHintOpen }; }
      };
    }
  }catch(eW){}

  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eInit){}
})();
