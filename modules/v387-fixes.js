/* =====================================================================
   v387 55번 · 58번 QA 후속 수정 — modules/v387-fixes.js
   ---------------------------------------------------------------
   55번  앱 내 예시/더미 데이터 제거(빈 페이지) — ch3-messenger seedMock · v361 SAMPLE_DIR 는 각 모듈에서 처리
   58-4  BeeChat 친구 목록 「즐겨찾기 친구」 섹션(행 ☆★ 토글 · ch3-messenger)
   58-5  친구 검색 화면 — ① 주변 친구 찾기 무한 대기 방지(v370-profile)
                          ② QR / 명함으로 찾기 버튼(이 모듈이 #v363PaneId 맨 위에 주입)
                          ③ 받은/보낸 친구 요청 섹션 복구(수락/거절 버튼 · 이 모듈이 #v363PaneId 아래에 주입)
   58-6  명함·명함 지갑 — 지갑에 [친구 추가] 1탭 버튼(이 모듈) · 지갑엔 타인 명함만(v374-cards)
                          · 내 명함 삭제/미니 QR 항상 ON(v376-card · v375-cards)
   58-7  BeeChat 설정 — 다크 모드에서도 스위치·알림 방식·성별 칩의 ON 상태가 확실히 보이도록 색상 보정(이 모듈 CSS)
   58-2  동행·번개 성별 2종(누구나/여성만) — v348-meet
   58-3  커뮤니티/동행·번개 탭별 +방 만들기 분리 — v366-groups
   58-1  AI 대화 안내 문구·일반 질문 칩 — v383-ai-chat
   58-8  프로필 사진 label+화면 밖 input — ch3-messenger
   · index.html 무증가 — v347-gems v387-loader 가 불러온다
   ===================================================================== */
(function () {
  'use strict';
  var VERSION = 387;
  if (typeof window === 'undefined') return;
  if (window.jb387Fixes) return;

  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  function normLang(v) {
    var l = String(v || '').toLowerCase().split(/[-_]/)[0];
    if (l === 'kr') l = 'ko';
    if (l.indexOf('zh') === 0) l = 'zh';
    return LANGS.indexOf(l) >= 0 ? l : '';
  }
  function lang() {
    try { var a = normLang(window.JB_LANG); if (a) return a; } catch (e0) { }
    try { var b = normLang(localStorage.getItem('ui_lang_v1') || localStorage.getItem('jb_lang')); if (b) return b; } catch (e1) { }
    try { var c = normLang(document.documentElement && document.documentElement.lang); if (c) return c; } catch (e2) { }
    return 'ko';
  }
  function L(row) { return row ? String(row[lang()] || row.en || row.ko || '') : ''; }
  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qsa(sel, root) { try { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); } catch (e) { return []; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function lsGet(k, d) { try { var v = localStorage.getItem(k); return v == null ? d : v; } catch (e) { return d; } }
  function M() { try { return window.JB_CH3_MESSENGER || null; } catch (e) { return null; } }
  function C() { try { return window.jb373Card || null; } catch (e) { return null; } }
  function ch3State() { var m = M(); try { return (m && m.getState) ? m.getState() : null; } catch (e) { return null; } }
  function toast(msg) {
    try { var m = M(); if (m && m.toast) { m.toast(msg); return; } } catch (e0) { }
    try { if (window.v215Toast) { window.v215Toast(msg); return; } } catch (e1) { }
    try { var te = el('toast'); if (te) { te.textContent = String(msg); te.classList.add('on'); } } catch (e2) { }
  }
  function hap() { try { if (window.jb374Haptic) window.jb374Haptic('tap'); } catch (e) { } }

  var T = {
    /* 58-4 친구 목록 즐겨찾기 섹션 (ch3-messenger friendsHtml 가 T 에서 찾는다) */
    favSection: { ko: '즐겨찾기 친구', en: 'Favorite friends', ja: 'お気に入りの友だち', zh: '收藏的朋友', th: 'เพื่อนในรายการโปรด', vi: 'Bạn yêu thích', es: 'Amigos favoritos', ru:'Любимые друзья' },
    favAdd: { ko: '즐겨찾기', en: 'Add to favorites', ja: 'お気に入りに追加', zh: '收藏', th: 'เพิ่มในรายการโปรด', vi: 'Thêm vào yêu thích', es: 'Añadir a favoritos', ru:'Добавить в избранное' },
    favRemove: { ko: '즐겨찾기 해제', en: 'Remove favorite', ja: 'お気に入りを解除', zh: '取消收藏', th: 'นำออกจากรายการโปรด', vi: 'Bỏ yêu thích', es: 'Quitar de favoritos', ru:'Удалить избранное' },
    favAddedToast: { ko: '즐겨찾기에 추가했어요', en: 'Added to favorites', ja: 'お気に入りに追加しました', zh: '已加入收藏', th: 'เพิ่มในรายการโปรดแล้ว', vi: 'Đã thêm vào yêu thích', es: 'Añadido a favoritos', ru:'Добавлено в избранное' },
    favRemovedToast: { ko: '즐겨찾기에서 뺐어요', en: 'Removed from favorites', ja: 'お気に入りから外しました', zh: '已取消收藏', th: 'นำออกจากรายการโปรดแล้ว', vi: 'Đã bỏ khỏi yêu thích', es: 'Quitado de favoritos', ru:'Удалено из избранного' },
    friendsEmptyTitle: { ko: '아직 친구가 없어요', en: 'No friends yet', ja: 'まだ友だちがいません', zh: '还没有朋友', th: 'ยังไม่มีเพื่อน', vi: 'Chưa có bạn bè', es: 'Aún no hay amigos', ru:'Друзей пока нет' },
    friendsEmptySub: { ko: '오른쪽 위 친구 추가 버튼으로 BeeChat ID나 QR로 친구를 찾아보세요', en: 'Use the Add friend button at the top right to find friends by BeeChat ID or QR', ja: '右上の友だち追加ボタンからBeeChat IDやQRで友だちを探せます', zh: '点右上角的添加朋友按钮，用 BeeChat ID 或 QR 找朋友吧', th: 'กดปุ่มเพิ่มเพื่อนมุมขวาบนเพื่อค้นหาเพื่อนด้วย BeeChat ID หรือ QR', vi: 'Nhấn nút Thêm bạn ở góc trên bên phải để tìm bạn bằng BeeChat ID hoặc QR', es: 'Usa el botón Añadir amigo arriba a la derecha para buscar amigos por BeeChat ID o QR', ru:'Используйте кнопку «Добавить друга» в правом верхнем углу, чтобы найти друзей по идентификатору BeeChat или QR.' },
    /* 58-5 친구 검색 화면 */
    qrFindBtn: { ko: 'QR / 명함으로 찾기', en: 'Find by QR / card', ja: 'QR・名刺で探す', zh: '用 QR / 名片查找', th: 'ค้นหาด้วย QR / นามบัตร', vi: 'Tìm bằng QR / danh thiếp', es: 'Buscar con QR / tarjeta', ru:'Найти по QR/карте' },
    reqSecTitle: { ko: '친구 요청', en: 'Friend requests', ja: '友だち申請', zh: '好友请求', th: 'คำขอเป็นเพื่อน', vi: 'Lời mời kết bạn', es: 'Solicitudes de amistad', ru:'Запросы в друзья' },
    reqRecvHead: { ko: '받은 요청', en: 'Received', ja: '届いた申請', zh: '收到的请求', th: 'คำขอที่ได้รับ', vi: 'Đã nhận', es: 'Recibidas', ru:'Полученный' },
    reqSentHead: { ko: '보낸 요청', en: 'Sent', ja: '送った申請', zh: '发出的请求', th: 'คำขอที่ส่ง', vi: 'Đã gửi', es: 'Enviadas', ru:'Отправил' },
    reqEmptyRecv: { ko: '받은 친구 요청이 없어요', en: 'No received friend requests', ja: '届いた友だち申請はありません', zh: '没有收到的好友请求', th: 'ไม่มีคำขอเป็นเพื่อนที่ได้รับ', vi: 'Không có lời mời đã nhận', es: 'No hay solicitudes recibidas', ru:'Нет полученных запросов на добавление в друзья' },
    reqEmptySent: { ko: '보낸 친구 요청이 없어요', en: 'No sent friend requests', ja: '送った友だち申請はありません', zh: '没有发出的好友请求', th: 'ไม่มีคำขอเป็นเพื่อนที่ส่ง', vi: 'Không có lời mời đã gửi', es: 'No hay solicitudes enviadas', ru:'Нет отправленных запросов на добавление в друзья' },
    reqAccept: { ko: '수락', en: 'Accept', ja: '承認', zh: '接受', th: 'ยอมรับ', vi: 'Chấp nhận', es: 'Aceptar', ru:'Принимать' },
    reqDecline: { ko: '거절', en: 'Decline', ja: '拒否', zh: '拒绝', th: 'ปฏิเสธ', vi: 'Từ chối', es: 'Rechazar', ru:'Отклонить' },
    reqPending: { ko: '대기 중', en: 'Pending', ja: '待機中', zh: '等待中', th: 'รอดำเนินการ', vi: 'Đang chờ', es: 'Pendiente', ru:'В ожидании' },
    reqAcceptedToast: { ko: '친구 요청을 수락했어요', en: 'Friend request accepted', ja: '友だち申請を承認しました', zh: '已接受好友请求', th: 'ยอมรับคำขอเป็นเพื่อนแล้ว', vi: 'Đã chấp nhận lời mời', es: 'Solicitud aceptada', ru:'Запрос на добавление в друзья принят' },
    reqDeclinedToast: { ko: '친구 요청을 거절했어요', en: 'Friend request declined', ja: '友だち申請を拒否しました', zh: '已拒绝好友请求', th: 'ปฏิเสธคำขอเป็นเพื่อนแล้ว', vi: 'Đã từ chối lời mời', es: 'Solicitud rechazada', ru:'Запрос на добавление в друзья отклонен' },
    /* 58-6 명함 지갑 친구 추가 */
    walletAddFriend: { ko: '친구 추가', en: 'Add friend', ja: '友だち追加', zh: '加好友', th: 'เพิ่มเพื่อน', vi: 'Kết bạn', es: 'Añadir amigo', ru:'Добавить друга' },
    walletNoId: { ko: 'BeeChat에 등록된 ID가 없는 명함이에요', en: 'This card has no BeeChat ID', ja: 'BeeChatに登録されたIDがない名刺です', zh: '这张名片没有登记 BeeChat ID', th: 'นามบัตรนี้ไม่มี BeeChat ID', vi: 'Danh thiếp này không có BeeChat ID', es: 'Esta tarjeta no tiene BeeChat ID', ru:'У этой карты нет идентификатора BeeChat.' },
    walletHandleNotFound: { ko: '이 명함의 BeeChat ID를 찾지 못했어요', en: "Couldn't find this card's BeeChat ID", ja: 'この名刺のBeeChat IDが見つかりません', zh: '找不到这张名片的 BeeChat ID', th: 'ไม่พบ BeeChat ID ของนามบัตรนี้', vi: 'Không tìm thấy BeeChat ID của danh thiếp này', es: 'No se encontró el BeeChat ID de esta tarjeta' },
    walletRequested: { ko: '요청됨', en: 'Requested', ja: '申請済み', zh: '已申请', th: 'ส่งคำขอแล้ว', vi: 'Đã gửi', es: 'Solicitado', ru:'Запрошено' },
    walletFriend: { ko: '친구', en: 'Friend', ja: '友だち', zh: '好友', th: 'เพื่อน', vi: 'Bạn bè', es: 'Amigo', ru:'Друг' },
    walletSentToast: { ko: '친구 요청을 보냈어요', en: 'Friend request sent', ja: '友だち申請を送りました', zh: '已发送好友请求', th: 'ส่งคำขอเป็นเพื่อนแล้ว', vi: 'Đã gửi lời mời kết bạn', es: 'Solicitud enviada', ru:'Запрос на добавление в друзья отправлен' }
  };
  function t(k, vars) {
    var s = L(T[k] || {}) || k;
    if (vars) for (var v in vars) if (Object.prototype.hasOwnProperty.call(vars, v)) s = s.split('{' + v + '}').join(String(vars[v]));
    return s;
  }

  /* =====================================================================
     CSS — 58-7 설정 토글/알림 방식 · 58-2 성별 칩 · 58-4 별 버튼 · 58-5/58-6
     ===================================================================== */
  function injectCss() {
    try {
      if (el('v387FixesCss')) return;
      var st = document.createElement('style'); st.id = 'v387FixesCss';
      st.textContent =
        /* --- 58-7 · 58-2: ON/OFF 가 색으로 확실히 구분되도록 (다크 모드에서도 노란색 유지) --- */
        '#ch3App .ch3-switch{background:#BFC6D2;border:1.5px solid #98A1B0}' +
        '#ch3App .ch3-switch i{background:#fff}' +
        '#ch3App .ch3-switch.on{background:#FFD43B;border-color:#171200}' +
        '#ch3App .ch3-switch.on i{left:20px;background:#fff}' +
        'html[data-theme="dark"] #ch3App .ch3-switch{background:#39404E;border-color:#4B5465}' +
        'html[data-theme="dark"] #ch3App .ch3-switch i{background:#9AA4B5}' +
        'html[data-theme="dark"] #ch3App .ch3-switch.on{background:#FFD43B;border-color:#FFE066}' +
        'html[data-theme="dark"] #ch3App .ch3-switch.on i{left:20px;background:#171200}' +
        '#ch3App .ch3-segbtn{background:var(--v-surface,#fff);border:1.5px solid var(--v-line2,#CFD3DB);color:var(--v-sub,#474E5C)}' +
        '#ch3App .ch3-segbtn.on{background:#FFD43B;border-color:#171200;color:#171200;font-weight:900;box-shadow:0 1.5px 0 #171200}' +
        'html[data-theme="dark"] #ch3App .ch3-segbtn{background:#242933;border-color:#3B4354;color:#BAC2CF}' +
        'html[data-theme="dark"] #ch3App .ch3-segbtn.on{background:#FFD43B;border-color:#FFE066;color:#171200;box-shadow:none}' +
        '#v348SheetCard .v348shChip.on{background:#FFD43B;border-color:#171200;color:#171200}' +
        'html[data-theme="dark"] #v348SheetCard .v348shChip{background:#1C2028;color:#BAC2CF;border-color:#3B4354}' +
        'html[data-theme="dark"] #v348SheetCard .v348shChip.on{background:#FFD43B;border-color:#FFE066;color:#171200}' +
        /* --- 58-4 즐겨찾기 별 버튼 · 빈 친구 안내 --- */
        '#ch3App .v387FRow{cursor:pointer}' +
        '#ch3App .v387StarBtn{flex:none;width:38px;height:38px;margin-left:2px;border-radius:50%;border:1.5px solid var(--v-line2,#CFD3DB);background:var(--v-surface2,#F6F7F9);color:#B45309;font-family:inherit;font-size:18px;font-weight:900;line-height:1;display:inline-flex;align-items:center;justify-content:center;cursor:pointer;padding:0;-webkit-tap-highlight-color:transparent}' +
        '#ch3App .v387StarBtn.on{background:#FFF0AE;border-color:#F59E0B;color:#B45309}' +
        'html[data-theme="dark"] #ch3App .v387StarBtn{background:#242933;border-color:#3B4354;color:#FBBF24}' +
        'html[data-theme="dark"] #ch3App .v387StarBtn.on{background:#3B3413;border-color:#F59E0B;color:#FDE68A}' +
        '#ch3App .v387EmptyBox{margin:16px 2px;padding:26px 16px;border-radius:18px;border:1.5px dashed var(--v-line2,#CFD3DB);text-align:center;display:flex;flex-direction:column;gap:6px}' +
        '#ch3App .v387EmptyBox b{font-size:14px;font-weight:900;color:var(--v-text,#111318)}' +
        '#ch3App .v387EmptyBox span{font-size:12px;font-weight:700;color:var(--v-sub,#474E5C);line-height:1.45;word-break:keep-all}' +
        '#ch3App .v387FavBtn.on{border-color:#F59E0B;background:#FFF0AE;color:#5A430B;font-weight:900}' +
        'html[data-theme="dark"] #ch3App .v387FavBtn.on{background:#3B3413;color:#FDE68A;border-color:#F59E0B}' +
        /* --- 58-5 친구 검색 화면: QR/명함 버튼 · 친구 요청 섹션 --- */
        '.v387FindBox{margin:0 0 10px}' +
        '.v387FindBtn{width:100%;min-height:44px;padding:8px 12px;border-radius:14px;border:1.5px solid #2B2110;background:#FFD43B;color:#171200;font-family:inherit;font-size:13px;font-weight:900;line-height:1.2;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        'html[data-theme="dark"] .v387FindBtn{border-color:#C9A300;background:#FFD43B;color:#171200}' +
        '.v387FindBtn:active{transform:scale(.98)}' +
        '.v387ReqSec{margin:16px 0 4px;padding:12px 12px 10px;border-radius:16px;border:1.5px solid var(--v363-line,#E1E4EA);background:var(--v363-surf,#fff)}' +
        '.v387ReqSub{display:flex;align-items:center;justify-content:space-between;gap:6px;margin:4px 2px 6px;font-size:12px;font-weight:900;color:var(--v363-text,#111318)}' +
        '.v387ReqSub small{font-size:11px;font-weight:800;color:var(--v363-sub,#474E5C)}' +
        '.v387ReqRow{display:flex;align-items:center;gap:8px;padding:8px 9px;margin:0 0 6px;border-radius:13px;border:1.5px solid var(--v363-line,#E1E4EA);background:var(--v363-surf2,#F6F7F9)}' +
        '.v387ReqRow:last-child{margin-bottom:0}' +
        '.v387ReqAv{flex:none;width:40px;height:40px;border-radius:50%;overflow:hidden;display:inline-flex;align-items:center;justify-content:center;background:var(--v363-surf,#fff);font-size:14px;font-weight:900;color:var(--v363-text,#111318)}' +
        '.v387ReqAv img{width:100%;height:100%;object-fit:cover;display:block}' +
        '.v387ReqMid{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;gap:2px}' +
        '.v387ReqMid b{font-size:13px;font-weight:900;line-height:1.2;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
        '.v387ReqMid small{font-size:11px;font-weight:800;color:var(--v363-sub,#474E5C)}' +
        '.v387ReqBtns{flex:none;display:flex;gap:5px}' +
        '.v387ReqBtn{min-height:34px;padding:0 10px;border-radius:999px;border:1.5px solid var(--v363-line2,#CFD3DB);background:var(--v363-surf,#fff);color:var(--v363-text,#111318);font-family:inherit;font-size:11.5px;font-weight:900;line-height:1.2;cursor:pointer;white-space:nowrap;-webkit-tap-highlight-color:transparent}' +
        '.v387ReqBtn.yes{border-color:#2B2110;background:#FFD43B;color:#171200}' +
        'html[data-theme="dark"] .v387ReqBtn.yes{border-color:#C9A300}' +
        '.v387ReqEmpty{padding:8px 2px;font-size:11.5px;font-weight:700;color:var(--v363-sub,#474E5C);text-align:center}' +
        '.v387ReqPend{flex:none;font-size:11px;font-weight:900;color:#B45309;white-space:nowrap}' +
        'html[data-theme="dark"] .v387ReqPend{color:#FBBF24}' +
        /* --- 58-6 명함 지갑 [친구 추가] 버튼 · 내 명함 삭제 --- */
        '.v387wAdd{min-height:34px;padding:0 10px;margin-left:6px;border-radius:999px;border:1.5px solid #2B2110;background:#FFD43B;color:#171200;font-family:inherit;font-size:11.5px;font-weight:900;line-height:1.2;cursor:pointer;white-space:nowrap;-webkit-tap-highlight-color:transparent}' +
        '.v387wAdd.noid{border-color:#94A3B8;background:transparent;color:#475569}' +
        'html[data-theme="dark"] .v387wAdd.noid{border-color:#4B5465;color:#BAC2CF}' +
        '.v387wAdd[disabled]{opacity:.6;cursor:default}' +
        '.v376MyItem{position:relative}' +
        '.v376MyPick{display:flex;flex-direction:column;gap:3px;width:100%;min-width:0;padding:0;border:0;background:transparent;color:inherit;font-family:inherit;cursor:pointer;text-align:left;-webkit-tap-highlight-color:transparent}' +
        '.v376MyDel{position:absolute;top:4px;right:4px;min-height:24px;padding:0 7px;border-radius:999px;border:1.5px solid rgba(200,30,30,.45);background:#fff;color:#C81E1E;font-family:inherit;font-size:9.5px;font-weight:900;line-height:1.2;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        'html[data-theme="dark"] .v376MyDel{background:#1D212A;border-color:rgba(255,112,102,.55);color:#FF7066}' +
        '.v387MyEmpty{margin:4px 0 8px;padding:14px 10px;border-radius:13px;border:1.5px dashed var(--line,#cbd5e1);font-size:12px;font-weight:800;text-align:center;color:var(--sub,#64748b)}' +
        '.v387DelText{margin:0;font-size:13px;font-weight:800;line-height:1.5;word-break:keep-all}' +
        '.v387DelSheet .v387DelYes{background:#DC2626 !important;border-color:#DC2626 !important;color:#fff !important}' +
        /* v387: v376 내 명함 도구줄 — 토글 제거 뒤 버튼 폭 정리 */
        '#v376MineTools{display:flex;gap:6px;flex-wrap:wrap}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  function mergeStrings() {
    try {
      var m = M();
      if (m && typeof m.addStrings === 'function') m.addStrings(T);
    } catch (e) { }
  }

  /* =====================================================================
     58-5 ③ 친구 검색 화면(친구 추가 → BeeChat ID 탭) 꾸미기
       · 맨 위: [QR / 명함으로 찾기] 버튼
       · 맨 아래: 받은/보낸 친구 요청 섹션 (수락/거절)
     ===================================================================== */
  function avatarOf(p) {
    var av = p && p.avatar;
    if (av && av.type === 'photo' && av.fileId) {
      return '<span class="v387ReqAv">' + esc(String((p && p.nickname) || '?').slice(0, 1).toUpperCase()) + '</span>';
    }
    var ch = (av && av.character) || 'baseball';
    if (!/^[a-z]+$/i.test(ch)) ch = 'baseball';
    return '<span class="v387ReqAv"><img src="modules/ch3-avatars/avatar-' + esc(ch.toLowerCase()) + '.webp" alt="" loading="lazy"></span>';
  }
  function flagOf(cc) {
    var c = String(cc || '').trim().toUpperCase();
    if (!/^[A-Z]{2}$/.test(c)) return '';
    try { return String.fromCodePoint(0x1F1E6 + c.charCodeAt(0) - 65, 0x1F1E6 + c.charCodeAt(1) - 65); } catch (e) { return ''; }
  }
  function profileOf(uid, st) {
    if (!uid) return null;
    try { if (st && st.profileCache && st.profileCache[uid]) return st.profileCache[uid]; } catch (e0) { }
    try { var prof = (window.jb370Profile && window.jb370Profile.nearby) ? window.jb370Profile.nearby.items : null; if (prof) for (var i = 0; i < prof.length; i++) if (prof[i] && prof[i].userId === uid) return prof[i]; } catch (e1) { }
    return null;
  }
  function sentList(st) {
    /* 보낸 친구 요청 uid 목록 — ① 메모리 state.requested ② 기기 저장 jb361_friend_req_v1 ③ 목 저장소 outgoing */
    var out = [], seen = {};
    function add(u) { u = String(u || ''); if (!u || u === 'me' || seen[u]) return; seen[u] = 1; out.push(u); }
    try { if (st && st.requested) for (var k in st.requested) if (Object.prototype.hasOwnProperty.call(st.requested, k) && st.requested[k]) add(k); } catch (e0) { }
    try {
      var ls = (window.jb361Ch3 && window.jb361Ch3.LS && window.jb361Ch3.LS.REQ) ? window.jb361Ch3.LS.REQ : 'jb361_friend_req_v1';
      var o = JSON.parse(lsGet(ls, '{}') || '{}');
      if (o && typeof o === 'object') for (var k2 in o) if (Object.prototype.hasOwnProperty.call(o, k2)) add(k2);
    } catch (e1) { }
    try {
      var mm = M(); if (mm && mm.isMock && mm.isMock()) {
        var mk = JSON.parse(lsGet('jb_ch3_mock_v1', '{}') || '{}');
        if (mk && mk.outgoing) for (var k3 in mk.outgoing) if (Object.prototype.hasOwnProperty.call(mk.outgoing, k3)) add(k3);
      }
    } catch (e2) { }
    /* 이미 친구이거나 받은 요청에 있는 uid 는 보낸 요청에서 뺀다 */
    var fr = {}, rq = {};
    try { var f = (st && st.friends) || []; for (var i = 0; i < f.length; i++) fr[f[i].userId] = 1; } catch (e3) { }
    try { var r = (st && st.requests) || []; for (var j = 0; j < r.length; j++) rq[r[j].userId] = 1; } catch (e4) { }
    return out.filter(function (u) { return !fr[u] && !rq[u]; });
  }
  function reqSecHtml() {
    var st = ch3State();
    var inc = (st && st.requests) || [];
    var sent = sentList(st);
    var h = '<h3 class="v363-secttl" id="v387ReqTtl">' + esc(t('reqSecTitle')) + '</h3>';
    h += '<div class="v387ReqSub"><span>' + esc(t('reqRecvHead')) + '</span><small id="v387ReqRecvN">' + inc.length + '</small></div>';
    h += '<div id="v387ReqRecv">';
    if (!inc.length) h += '<div class="v387ReqEmpty" id="v387ReqRecvEmpty">' + esc(t('reqEmptyRecv')) + '</div>';
    else {
      for (var i = 0; i < inc.length; i++) {
        var it = inc[i] || {}; var p = it.profile || {};
        var uid = String(it.userId || p.userId || '');
        h += '<div class="v387ReqRow" data-v387-requid="' + esc(uid) + '">' + avatarOf(p) +
          '<span class="v387ReqMid"><b>' + esc(p.nickname || uid) + '</b><small>' + esc((flagOf(p.country) ? flagOf(p.country) + ' ' : '') + String(p.country || '')) + '</small></span>' +
          '<span class="v387ReqBtns"><button type="button" class="v387ReqBtn" data-v387-req="decline" data-uid="' + esc(uid) + '">' + esc(t('reqDecline')) + '</button>' +
          '<button type="button" class="v387ReqBtn yes" data-v387-req="accept" data-uid="' + esc(uid) + '">' + esc(t('reqAccept')) + '</button></span></div>';
      }
    }
    h += '</div>';
    h += '<div class="v387ReqSub"><span>' + esc(t('reqSentHead')) + '</span><small id="v387ReqSentN">' + sent.length + '</small></div>';
    h += '<div id="v387ReqSent">';
    if (!sent.length) h += '<div class="v387ReqEmpty" id="v387ReqSentEmpty">' + esc(t('reqEmptySent')) + '</div>';
    else {
      for (var j = 0; j < sent.length; j++) {
        var u = sent[j]; var pr = profileOf(u, st) || {};
        h += '<div class="v387ReqRow" data-v387-sentuid="' + esc(u) + '">' + avatarOf(pr) +
          '<span class="v387ReqMid"><b>' + esc(pr.nickname || u) + '</b>' + (pr.handle ? '<small>@' + esc(pr.handle) + '</small>' : '') + '</span>' +
          '<span class="v387ReqPend">' + esc(t('reqPending')) + '</span></div>';
      }
    }
    h += '</div>';
    return h;
  }
  var lastReqSig = '';
  function ensureIdPane() {
    try {
      var pane = el('v363PaneId'); if (!pane) return false;
      if (!el('v387FindBox')) {
        var box = document.createElement('div'); box.id = 'v387FindBox'; box.className = 'v387FindBox';
        box.innerHTML = '<button type="button" class="v387FindBtn" id="v387QrFindBtn" data-v387-qr="1">' + esc(t('qrFindBtn')) + '</button>';
        pane.insertBefore(box, pane.firstChild);
      }
      var fb = el('v387QrFindBtn'); if (fb && fb.textContent !== t('qrFindBtn')) fb.textContent = t('qrFindBtn');
      var sec = el('v387ReqSec');
      if (!sec) {
        sec = document.createElement('div'); sec.className = 'v363-sec v387ReqSec'; sec.id = 'v387ReqSec';
        pane.appendChild(sec);
        sec.addEventListener('click', onReqClick, false);
        lastReqSig = '';
      }
      var st = ch3State();
      var sig = '';
      try { sig = JSON.stringify([((st && st.requests) || []).map(function (x) { return [x.userId, (x.profile && x.profile.nickname) || '']; }), sentList(st), (st && st.friends || []).length, lang()]); } catch (eS) { sig = ''; }
      if (sig !== lastReqSig || !sec.firstChild) { lastReqSig = sig; sec.innerHTML = reqSecHtml(); }
      return true;
    } catch (e) { return false; }
  }
  function onReqClick(ev) {
    try {
      var b = ev && ev.target && ev.target.closest ? ev.target.closest('[data-v387-req]') : null;
      if (!b) return;
      ev.preventDefault(); ev.stopPropagation();
      var act = b.getAttribute('data-v387-req');
      var uid = b.getAttribute('data-uid') || '';
      if (!uid) return;
      var m = M(); if (!m) return;
      try { b.disabled = true; } catch (eD) { }
      if (act === 'accept' && typeof m.acceptFriend === 'function') {
        Promise.resolve(m.acceptFriend(uid)).then(function () {
          toast(t('reqAcceptedToast')); hap(); lastReqSig = ''; setTimeout(function () { try { ensureIdPane(); } catch (e0) { } }, 120);
        }, function () { try { b.disabled = false; } catch (e1) { } });
      } else if (act === 'decline' && typeof m.declineFriend === 'function') {
        Promise.resolve(m.declineFriend(uid)).then(function () {
          toast(t('reqDeclinedToast')); hap(); lastReqSig = ''; setTimeout(function () { try { ensureIdPane(); } catch (e0) { } }, 120);
        }, function () { try { b.disabled = false; } catch (e1) { } });
      }
    } catch (e) { }
  }
  function onQrFindClick(ev) {
    try {
      var b = ev && ev.target && ev.target.closest ? ev.target.closest('[data-v387-qr]') : null;
      if (!b) return;
      ev.preventDefault(); ev.stopPropagation();
      hap();
      if (window.jb363Add && typeof window.jb363Add.setTab === 'function') window.jb363Add.setTab('qr');
    } catch (e) { }
  }

  /* =====================================================================
     58-6 ② 명함 지갑 — 각 타인 명함에 [친구 추가] 1탭 버튼
     ===================================================================== */
  function isFriendUid(uid) {
    var st = ch3State(); var fr = (st && st.friends) || [];
    for (var i = 0; i < fr.length; i++) if (fr[i] && fr[i].userId === uid) return true;
    return false;
  }
  function isRequested(uid) {
    var st = ch3State();
    try { if (st && st.requested && st.requested[uid]) return true; } catch (e0) { }
    if (sentList(st).indexOf(String(uid)) >= 0) return true;
    return false;
  }
  function walletBtnLabel(e) {
    var uid = String((e && e.userId) || '');
    if (uid && isFriendUid(uid)) return { txt: t('walletFriend'), dis: true, cls: ' noid' };
    if (uid && isRequested(uid)) return { txt: t('walletRequested'), dis: true, cls: ' noid' };
    if (!uid && !String((e && e.handle) || '').trim()) return { txt: t('walletAddFriend'), dis: false, cls: ' noid' };
    return { txt: t('walletAddFriend'), dis: false, cls: '' };
  }
  function ensureWalletAdd() {
    try {
      var list = el('v373WalletList'); if (!list) return false;
      if (!list.__v387wbind) {
        list.__v387wbind = true;
        list.addEventListener('click', function (ev) {
          try {
            var b = ev && ev.target && ev.target.closest ? ev.target.closest('[data-v387-fadd]') : null;
            if (!b) return;
            ev.preventDefault(); ev.stopPropagation();
            if (b.disabled) return;
            walletFriendAdd(b.getAttribute('data-v387-fadd') || '');
          } catch (e0) { }
        }, true);
      }
      var c = C(); if (!c) return false;
      var items = qsa('.v373wItem', list);
      for (var i = 0; i < items.length; i++) {
        var id = items[i].getAttribute('data-v373-witem') || '';
        var meta = items[i].querySelector('.v373wMeta'); if (!meta) continue;
        var e = null; try { e = c.walletGet(id); } catch (eG) { }
        if (!e) continue;
        var lab = walletBtnLabel(e);
        var btn = meta.querySelector('.v387wAdd');
        if (!btn) {
          btn = document.createElement('button'); btn.type = 'button'; btn.className = 'v387wAdd';
          btn.setAttribute('data-v387-fadd', id);
          var del = meta.querySelector('.v373wDel');
          if (del && del.parentNode === meta) meta.insertBefore(btn, del); else meta.appendChild(btn);
        }
        if (btn.textContent !== lab.txt) btn.textContent = lab.txt;
        btn.className = 'v387wAdd' + lab.cls;
        try { btn.disabled = !!lab.dis; } catch (eB) { }
      }
      return true;
    } catch (e) { return false; }
  }
  function walletFriendAdd(id) {
    try {
      var c = C(); if (!c) return false;
      var e = c.walletGet(id); if (!e) return false;
      var uid = String(e.userId || '');
      var handle = String(e.handle || '').replace(/^@/, '').trim();
      if (!uid && !handle) { toast(t('walletNoId')); return false; }
      if (uid && isFriendUid(uid)) { toast(t('walletFriend')); return false; }
      if (uid && isRequested(uid)) { toast(t('walletRequested')); return false; }
      function send(uidTo) {
        try {
          if (window.jb361Ch3 && typeof window.jb361Ch3.doRequest === 'function') {
            window.jb361Ch3.doRequest(uidTo);
            toast(t('walletSentToast')); hap();
            setTimeout(function () { try { ensureWalletAdd(); } catch (e0) { } }, 450);
            return true;
          }
        } catch (e1) { }
        var mm = M(); if (mm && typeof mm.acceptFriend === 'function' && mm.getState) {
          /* 폴백: 서버 요청 API 가 없으면 ch3 상태에만 기록 */
          var st = mm.getState(); if (st) { st.requested = st.requested || {}; st.requested[uidTo] = true; }
          toast(t('walletSentToast')); setTimeout(function () { try { ensureWalletAdd(); } catch (e2) { } }, 300);
          return true;
        }
        toast(t('walletNoId'));
        return false;
      }
      if (uid) return send(uid);
      /* handle 만 있는 명함 — 서버 검색으로 uid 를 찾아 요청 */
      if (window.jb361Ch3 && typeof window.jb361Ch3.doSearch === 'function') {
        window.jb361Ch3.doSearch(handle);
        var n = 0;
        var tm = setInterval(function () {
          n++;
          var S = null; try { S = window.jb361Ch3._search ? window.jb361Ch3._search() : null; } catch (eS) { }
          if (S && S.done) {
            try { clearInterval(tm); } catch (eC) { }
            var arr = S.items || []; var hit = null;
            for (var i = 0; i < arr.length; i++) { if (String(arr[i].handle || '').toLowerCase() === handle.toLowerCase()) { hit = arr[i]; break; } }
            if (!hit && arr.length) hit = arr[0];
            if (hit && hit.userId) send(String(hit.userId)); else toast(t('walletHandleNotFound'));
          } else if (n > 30) {
            try { clearInterval(tm); } catch (eC2) { }
            toast(t('walletHandleNotFound'));
          }
        }, 200);
        return true;
      }
      toast(t('walletHandleNotFound'));
      return false;
    } catch (e) { return false; }
  }

  /* =====================================================================
     tick — 열려 있는 화면만 갱신
     ===================================================================== */
  function tick() {
    try { mergeStrings(); } catch (e0) { }
    try {
      var add = el('v363Add');
      if (add && !add.hidden && window.jb363Add && jb363Add.tab && jb363Add.tab() === 'id') ensureIdPane();
    } catch (e1) { }
    try {
      var wal = el('v373WalletSec');
      if (wal && !wal.hidden && wal.offsetParent) ensureWalletAdd();
    } catch (e2) { }
  }
  function init() {
    try { injectCss(); } catch (e0) { }
    try { mergeStrings(); } catch (e1) { }
    try { document.addEventListener('click', onQrFindClick, true); } catch (e2) { }
    try { setInterval(tick, 350); } catch (e3) { }
    try { setTimeout(tick, 200); setTimeout(tick, 800); } catch (e4) { }
  }

  window.jb387Fixes = {
    version: VERSION, T: T, t: t,
    ensureIdPane: ensureIdPane, reqSecHtml: reqSecHtml, sentList: sentList,
    ensureWalletAdd: ensureWalletAdd, walletFriendAdd: walletFriendAdd,
    walletBtnLabel: walletBtnLabel, tick: tick, injectCss: injectCss
  };
  try {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  } catch (eI) { }
})();
