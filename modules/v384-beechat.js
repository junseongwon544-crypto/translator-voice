/* =====================================================================
   v384 ① BeeChat UI 개선 · 전화 다이얼로그 바텀시트 · 한 줄 상태 메시지
        ② 단체방/번개방 삭제 · 나가기 & 대화방 맨 상단 검색창
   ---------------------------------------------------------------------
   26번
     · 하단 「요청」 탭 제거 (친구 · 채팅 · 단체방 · 자동 예약 4탭)
     · 상단 「친구 추가」 버튼(#ch3AddFriendBtn)에 받은 친구 요청 숫자 배지
         - 배지 표시 중 첫 탭 → 받은 친구 요청 화면(#v384ReqModal) 먼저
         - 닫고 다시 탭하거나 요청 0건이면 → 기존 친구 추가 화면(jb363Add.open('id'))
         - 새 친구 요청이 오면 다시 받은 요청 화면부터
     · 번역 전화 다이얼로그(#v374Dialer)를 화면 맨 아래 정중앙 바텀시트로 이동
         - 상단 배너 「준비 중입니다」 (통화 아직 미지원)
         - 하단 탭 순서 「연락처 · 최근 기록 · 키패드 · 명함」 + 좌우 스와이프 1칸 이동(양 끝 정지 · BeeChat 과 동일)
         - 아래로 스와이프(또는 바깥 탭)로 닫기
     · 한 줄 상태 메시지 — 여행 중이면 자동으로 「{국가} {도시} 여행 중」 표시
         - 프로필 편집 창에 「여행 중 자동 표시」 숨김 토글(jb384_status_auto_hide_v1)
         - 여행 중이 아니거나 숨김이면 기존 직접 입력(jb366_status_v1) 그대로
         - 여행 판정: ① 기내 모니터 비행 중 상태 ② 항공권(출발~리턴) 기간 ③ 프로필 국가가 KR 이 아닐 때
   27번
     · 방 목록 롱프레스 메뉴 (단체방·번개방): 입장 · 삭제 · 나가기 (+ 방장은 방 삭제)
         - 삭제 = 내 목록에서만 숨김(방에는 그대로 있음 · 새 메시지 오면 다시 표시 · 방이 삭제되면 자동 정리)
         - 나가기 = 자발적 완전 퇴장 (서버 leave 후 내 목록에서 제거)
         - 방장이 방을 삭제하면 서버(/ch3/rooms/:id/exit)가 방을 지워 참여자 전원 목록에서 사라짐
     · 방 안 우상단 ⋯ 메뉴 (단체방·번개방): 나가기 (+ 방장은 방 삭제) · 1:1 방은 기존 메뉴 유지
     · 대화방 맨 상단 검색창(#v384RoomSearch) — 이 대화의 이전 메시지 검색 · 이전/다음 이동 · 강조
     · 🔨 방 폭파 버튼 없음 · 우측 하단 노란 여행자 커뮤니티 버튼 유지
   · index.html 무증가 — v347-gems v384-loader 가 불러온다
   ===================================================================== */
(function () {
  'use strict';
  var VERSION = 384;
  if (window.jb384Beechat) return;
  window.__v384DialSheet = true;   /* v375-beechat 의 옛 좌우 드래그(왼쪽 슬라이드) 비활성 신호 */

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

  var T = {
    reqTitle: { ko: '받은 친구 요청', en: 'Friend requests', ja: '届いた友だち申請', zh: '收到的好友请求', th: 'คำขอเป็นเพื่อนที่ได้รับ', vi: 'Lời mời kết bạn đã nhận', es: 'Solicitudes recibidas', ru:'Запросы в друзья' },
    reqEmpty: { ko: '받은 친구 요청이 없어요', en: 'No friend requests', ja: '届いた友だち申請はありません', zh: '没有收到的好友请求', th: 'ไม่มีคำขอเป็นเพื่อน', vi: 'Không có lời mời kết bạn', es: 'No hay solicitudes', ru:'Нет запросов в друзья' },
    reqAccept: { ko: '수락', en: 'Accept', ja: '承認', zh: '接受', th: 'ยอมรับ', vi: 'Chấp nhận', es: 'Aceptar', ru:'Принимать' },
    reqDecline: { ko: '거절', en: 'Decline', ja: '拒否', zh: '拒绝', th: 'ปฏิเสธ', vi: 'Từ chối', es: 'Rechazar', ru:'Отклонить' },
    reqAccepted: { ko: '친구 요청을 수락했어요', en: 'Friend request accepted', ja: '友だち申請を承認しました', zh: '已接受好友请求', th: 'ตอบรับคำขอเป็นเพื่อนแล้ว', vi: 'Đã chấp nhận lời mời', es: 'Solicitud aceptada', ru:'Запрос на добавление в друзья принят' },
    reqDeclined: { ko: '친구 요청을 거절했어요', en: 'Friend request declined', ja: '友だち申請を拒否しました', zh: '已拒绝好友请求', th: 'ปฏิเสธคำขอเป็นเพื่อนแล้ว', vi: 'Đã từ chối lời mời', es: 'Solicitud rechazada', ru:'Запрос на добавление в друзья отклонен' },
    close: { ko: '닫기', en: 'Close', ja: '閉じる', zh: '关闭', th: 'ปิด', vi: 'Đóng', es: 'Cerrar', ru:'Закрывать' },
    dialSoon: { ko: '준비 중입니다', en: 'Coming soon', ja: '準備中です', zh: '准备中', th: 'กำลังเตรียมการ', vi: 'Đang chuẩn bị', es: 'En preparación', ru:'Вскоре' },
    dialSoonBanner: { ko: '준비 중입니다 · 현지어 실시간 번역 전화', en: 'Coming soon · live translated call', ja: '準備中です · 現地語リアルタイム翻訳通話', zh: '准备中 · 当地语言实时翻译通话', th: 'กำลังเตรียมการ · โทรแปลภาษาเรียลไทม์', vi: 'Đang chuẩn bị · gọi dịch trực tiếp', es: 'En preparación · llamada traducida en vivo', ru:'Скоро · Звонок в прямом эфире' },
    dialSoonNote: { ko: '준비 중입니다 · 통화는 아직 지원되지 않아요', en: 'Coming soon · calls are not supported yet', ja: '準備中です · 通話はまだ対応していません', zh: '准备中 · 尚不支持通话', th: 'กำลังเตรียมการ · ยังไม่รองรับการโทร', vi: 'Đang chuẩn bị · chưa hỗ trợ gọi', es: 'En preparación · las llamadas aún no están disponibles', ru:'Скоро · звонки пока не поддерживаются' },
    statusAutoLbl: { ko: '여행 중 자동 표시', en: 'Auto status while traveling', ja: '旅行中の自動ステータス', zh: '旅行中自动显示状态', th: 'สถานะอัตโนมัติขณะเดินทาง', vi: 'Trạng thái tự động khi đi du lịch', es: 'Estado automático de viaje', ru:'Автостатус во время путешествия' },
    statusAutoOn: { ko: '여행 중이면 「국가 도시 여행 중」으로 보여요', en: 'Shows “Traveling in country city” on your trip', ja: '旅行中は「国 都市 旅行中」と表示します', zh: '旅行中显示“在 国家 城市 旅行中”', th: 'ขณะเดินทางจะแสดง “กำลังเที่ยว ประเทศ เมือง”', vi: 'Khi đi du lịch sẽ hiện “Đang du lịch quốc gia thành phố”', es: 'Muestra “De viaje por país ciudad” en el viaje', ru:'Шоу «Путешествие по провинциальному городу» в вашей поездке.' },
    statusAutoOff: { ko: '여행 중에도 자동 문구를 숨겨요', en: 'Hides the automatic text while traveling', ja: '旅行中も自動の文面を隠します', zh: '旅行时也隐藏自动文字', th: 'ซ่อนข้อความอัตโนมัติขณะเดินทาง', vi: 'Ẩn dòng tự động khi đi du lịch', es: 'Oculta el texto automático durante el viaje', ru:'Скрывает автоматический текст во время путешествия' },
    statusNow: { ko: '지금 표시: {s}', en: 'Showing now: {s}', ja: '現在の表示: {s}', zh: '当前显示：{s}', th: 'แสดงอยู่ตอนนี้: {s}', vi: 'Đang hiển thị: {s}', es: 'Mostrando ahora: {s}', ru:'Сейчас показывает: {s}' },
    travelingFmt: { ko: '{c} 여행 중', en: 'Traveling in {c}', ja: '{c} 旅行中', zh: '在{c}旅行中', th: 'กำลังเที่ยว{c}', vi: 'Đang du lịch {c}', es: 'De viaje por {c}', ru:'Путешествие в {c}' },
    menuEnter: { ko: '입장', en: 'Enter', ja: '入室', zh: '进入', th: 'เข้าห้อง', vi: 'Vào phòng', es: 'Entrar', ru:'Входить' },
    menuDelete: { ko: '삭제', en: 'Delete', ja: '削除', zh: '删除', th: 'ลบ', vi: 'Xóa', es: 'Eliminar', ru:'Удалить' },
    menuDeleteSub: { ko: '내 목록에서만 삭제 · 새 메시지가 오면 다시 보여요', en: 'Removes it from my list only · reappears when a new message arrives', ja: '自分の一覧からのみ削除 · 新着メッセージが来ると再表示', zh: '仅从我的列表移除 · 收到新消息后重新显示', th: 'ลบเฉพาะในรายการของฉัน · มีข้อความใหม่จะแสดงอีกครั้ง', vi: 'Chỉ xóa khỏi danh sách của tôi · có tin mới sẽ hiện lại', es: 'Solo lo quita de mi lista · vuelve a aparecer si llega un mensaje', ru:'Удаляет его только из моего списка · появляется снова, когда приходит новое сообщение' },
    menuLeave: { ko: '나가기', en: 'Leave', ja: '退出', zh: '退出', th: 'ออก', vi: 'Rời đi', es: 'Salir', ru:'Оставлять' },
    menuLeaveSub: { ko: '방에서 완전히 나가요', en: 'Leave the room completely', ja: '部屋から完全に退出します', zh: '彻底退出房间', th: 'ออกจากห้องอย่างถาวร', vi: 'Rời phòng hoàn toàn', es: 'Salir de la sala por completo', ru:'Выйдите из комнаты полностью' },
    menuDestroy: { ko: '방 삭제', en: 'Delete room', ja: '部屋を削除', zh: '删除房间', th: 'ลบห้อง', vi: 'Xóa phòng', es: 'Eliminar sala', ru:'Удалить комнату' },
    menuDestroySub: { ko: '방을 삭제하면 모든 멤버의 목록에서 사라져요', en: 'Deleting the room removes it for every member', ja: '部屋を削除すると全メンバーの一覧から消えます', zh: '删除房间后所有成员的列表都会移除', th: 'ลบห้องแล้วจะหายจากรายการของทุกคน', vi: 'Xóa phòng sẽ mất khỏi danh sách mọi thành viên', es: 'Al eliminar la sala desaparece para todos', ru:'Удаление комнаты удаляет ее для всех участников.' },
    menuCancel: { ko: '취소', en: 'Cancel', ja: 'キャンセル', zh: '取消', th: 'ยกเลิก', vi: 'Hủy', es: 'Cancelar', ru:'Отмена' },
    leaveTitle: { ko: '채팅방 나가기', en: 'Leave chat', ja: 'チャットルームを退出', zh: '退出聊天室', th: 'ออกจากห้องแชท', vi: 'Rời phòng chat', es: 'Salir del chat', ru:'Выйти из чата' },
    leaveDesc: { ko: '이 방에서 나가면 목록에서 사라지고 새 메시지도 받지 않아요', en: 'Leaving removes the room from your list and you stop receiving new messages', ja: '退出すると一覧から消え、新しいメッセージも届かなくなります', zh: '退出后将从列表消失，也不再接收新消息', th: 'ออกแล้วจะหายจากรายการและไม่ได้รับข้อความใหม่', vi: 'Rời phòng sẽ mất khỏi danh sách và không nhận tin mới nữa', es: 'Al salir desaparece de tu lista y dejas de recibir mensajes', ru:'При выходе комната удаляется из вашего списка, и вы перестаете получать новые сообщения.' },
    destroyTitle: { ko: '방 삭제', en: 'Delete room', ja: '部屋を削除', zh: '删除房间', th: 'ลบห้อง', vi: 'Xóa phòng', es: 'Eliminar sala', ru:'Удалить комнату' },
    destroyDesc: { ko: '방을 삭제하면 모든 멤버의 목록에서 사라져요', en: 'Deleting the room removes it for every member', ja: '部屋を削除すると全メンバーの一覧から消えます', zh: '删除房间后所有成员的列表都会移除', th: 'ลบห้องแล้วจะหายจากรายการของทุกคน', vi: 'Xóa phòng sẽ mất khỏi danh sách mọi thành viên', es: 'Al eliminar la sala desaparece para todos', ru:'Удаление комнаты удаляет ее для всех участников.' },
    deleteDone: { ko: '목록에서 삭제했어요 · 새 메시지가 오면 다시 보여요', en: 'Removed from your list · reappears when a new message arrives', ja: '一覧から削除しました · 新着メッセージが来ると再表示されます', zh: '已从列表移除 · 收到新消息后会重新显示', th: 'ลบออกจากรายการแล้ว · มีข้อความใหม่จะแสดงอีกครั้ง', vi: 'Đã xóa khỏi danh sách · có tin mới sẽ hiện lại', es: 'Quitado de tu lista · vuelve a aparecer si llega un mensaje', ru:'Удален из списка · появляется снова при поступлении нового сообщения' },
    leaveDone: { ko: '채팅방에서 나갔어요', en: 'You left the chat', ja: 'チャットルームを退出しました', zh: '已退出聊天室', th: 'ออกจากห้องแชทแล้ว', vi: 'Đã rời phòng chat', es: 'Saliste del chat', ru:'Вы вышли из чата' },
    leaveFail: { ko: '나가지 못했어요 · 잠시 후 다시 시도해 주세요', en: 'Could not leave · please try again', ja: '退出できませんでした · もう一度お試しください', zh: '未能退出 · 请稍后再试', th: 'ออกไม่สำเร็จ · โปรดลองอีกครั้ง', vi: 'Không thể rời đi · hãy thử lại', es: 'No se pudo salir · inténtalo de nuevo', ru:'Не удалось уйти · попробуйте еще раз' },
    searchPh: { ko: '이 대화에서 검색', en: 'Search in this chat', ja: 'この会話を検索', zh: '在此对话中搜索', th: 'ค้นหาในแชทนี้', vi: 'Tìm trong cuộc trò chuyện', es: 'Buscar en este chat', ru:'Искать в этом чате' },
    searchAria: { ko: '대화 검색', en: 'Search chat', ja: '会話を検索', zh: '搜索对话', th: 'ค้นหาแชท', vi: 'Tìm cuộc trò chuyện', es: 'Buscar chat', ru:'Поиск в чате' },
    searchPrev: { ko: '이전 결과', en: 'Previous match', ja: '前の結果', zh: '上一个结果', th: 'ผลก่อนหน้า', vi: 'Kết quả trước', es: 'Resultado anterior', ru:'Предыдущий матч' },
    searchNext: { ko: '다음 결과', en: 'Next match', ja: '次の結果', zh: '下一个结果', th: 'ผลถัดไป', vi: 'Kết quả tiếp', es: 'Resultado siguiente', ru:'Следующий матч' },
    searchNo: { ko: '검색 결과가 없어요', en: 'No matches', ja: '検索結果がありません', zh: '没有匹配结果', th: 'ไม่พบผลลัพธ์', vi: 'Không có kết quả', es: 'Sin resultados', ru:'Нет совпадений' }
  };
  function t(k, vars) {
    var s = L(T[k] || {}) || k;
    if (vars) { for (var x in vars) { if (Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); } }
    return s;
  }
  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qs(sel, root) { try { return (root || document).querySelector(sel); } catch (e) { return null; } }
  function qsa(sel, root) { try { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); } catch (e) { return []; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function M() { try { return window.JB_CH3_MESSENGER || null; } catch (e) { return null; } }
  function ch3State() { try { var m = M(); return (m && m.getState) ? m.getState() : null; } catch (e) { return null; } }
  function render() { try { var m = M(); if (m && m.render) { m.render(); return true; } } catch (e) { } return false; }
  function toast(m) {
    try { var mm = M(); if (mm && mm.toast) { mm.toast(m); return; } } catch (e0) { }
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(m); return; } } catch (e1) { }
    try { if (typeof window.v234Toast === 'function') { window.v234Toast(m); return; } } catch (e2) { }
  }
  function hap() { try { if (window.jb374Haptic) window.jb374Haptic('tap'); } catch (e) { } }
  function lsGet(k, d) { try { var v = localStorage.getItem(k); return v == null ? d : v; } catch (e) { return d; } }
  function lsSet(k, v) { try { localStorage.setItem(k, String(v)); return true; } catch (e) { return false; } }
  function lsJson(k, d) { try { var o = JSON.parse(localStorage.getItem(k) || 'null'); return o == null ? d : o; } catch (e) { return d; } }

  var LS_STATUS_AUTO_HIDE = 'jb384_status_auto_hide_v1';
  var LS_ROOM_DEL = 'jb384_room_deleted_v1';
  var LS_STATUS = 'jb366_status_v1';
  var LS_FLIGHT = 'jb384_flight_v1';

  /* =====================================================================
     CSS
     ===================================================================== */
  function injectCss() {
    try {
      if (el('v384BeechatCss')) return;
      var st = document.createElement('style'); st.id = 'v384BeechatCss';
      st.textContent =
        /* 친구 추가 숫자 배지 */
        '#ch3App #ch3AddFriendBtn{position:relative}' +
        '#ch3App #ch3AddFriendBtn .v384AddBadge{position:absolute;top:-3px;right:-3px;min-width:17px;height:17px;padding:0 4px;box-sizing:border-box;border-radius:999px;background:#D92D20;color:#fff;font-size:9.5px;font-weight:900;line-height:14px;text-align:center;border:1.5px solid var(--v-surface,#fff);pointer-events:none;letter-spacing:0}' +
        /* 받은 친구 요청 화면 */
        '#v384ReqModal{position:fixed;inset:0;z-index:100090;display:flex;align-items:flex-end;justify-content:center;background:rgba(10,12,16,.52);font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif}' +
        '#v384ReqModal[hidden]{display:none !important}' +
        '#v384ReqCard{width:100%;max-width:440px;max-height:80dvh;overflow-y:auto;background:#fff;color:#111318;border-radius:20px 20px 0 0;padding:12px 12px calc(16px + env(safe-area-inset-bottom,0px));box-sizing:border-box}' +
        'html[data-theme="dark"] #v384ReqCard{background:#1D212A;color:#F2F4F8}' +
        '#v384ReqCard *{box-sizing:border-box;-webkit-tap-highlight-color:transparent}' +
        '.v384ReqHead{display:flex;align-items:center;gap:8px;padding:2px 2px 10px;border-bottom:1px solid rgba(128,128,128,.22);margin-bottom:8px}' +
        '.v384ReqHead b{flex:1;min-width:0;font-size:15px;font-weight:900;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
        '.v384ReqX{flex:none;width:30px;height:30px;border-radius:50%;border:0;background:rgba(128,128,128,.18);color:inherit;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer}' +
        '.v384ReqRow{display:flex;align-items:center;gap:10px;padding:9px 4px;border-bottom:1px solid rgba(128,128,128,.14)}' +
        '.v384ReqRow:last-child{border-bottom:0}' +
        '.v384ReqAv{flex:none;width:40px;height:40px;border-radius:50%;background:#EFE6D2;color:#5b4b22;display:inline-flex;align-items:center;justify-content:center;font-weight:900;font-size:16px;overflow:hidden}' +
        '.v384ReqMid{flex:1;min-width:0}' +
        '.v384ReqMid b{display:block;font-size:14px;font-weight:900;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
        '.v384ReqMid small{display:block;font-size:11px;font-weight:700;color:#6E7686}' +
        '.v384ReqBtns{flex:none;display:flex;gap:6px}' +
        '.v384ReqBtns button{min-height:34px;padding:0 11px;border-radius:999px;border:1.5px solid rgba(128,128,128,.4);background:transparent;color:inherit;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer}' +
        '.v384ReqBtns button.v384ReqYes{border-color:#2B2110;background:#FFD43B;color:#171200}' +
        '.v384ReqEmpty{padding:22px 8px;text-align:center;font-size:12.5px;font-weight:800;color:#6E7686}' +
        /* 프로필 편집 — 여행 중 자동 표시 토글 */
        '#ch3App .v384StatusAutoRow{margin-top:8px;display:flex;align-items:center;gap:10px}' +
        '#ch3App .v384StatusAutoRow b{font-size:12.5px;font-weight:900}' +
        '#ch3App .v384StatusAutoRow small{display:block;font-size:11px;font-weight:700;color:var(--v-sub,#474E5C);line-height:1.35;margin-top:2px;word-break:keep-all}' +
        '#v366ProfileLine .v366profstat.v384Auto{color:#B45309 !important;font-weight:900}' +
        'html[data-theme="dark"] #v366ProfileLine .v366profstat.v384Auto{color:#FBBF77 !important}' +
        /* 방/요청 메뉴 바텀시트 · 확인 창 */
        '#v384Menu{position:fixed;inset:0;z-index:100092;display:flex;align-items:flex-end;justify-content:center;background:rgba(10,12,16,.52);font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif}' +
        '#v384Menu[hidden]{display:none !important}' +
        '#v384MenuCard{width:100%;max-width:440px;max-height:86dvh;overflow-y:auto;background:#fff;color:#111318;border-radius:20px 20px 0 0;padding:10px 12px calc(14px + env(safe-area-inset-bottom,0px));box-sizing:border-box}' +
        'html[data-theme="dark"] #v384MenuCard{background:#1D212A;color:#F2F4F8}' +
        '#v384MenuCard *{box-sizing:border-box;-webkit-tap-highlight-color:transparent}' +
        '.v384MenuHead{display:flex;align-items:center;gap:8px;padding:4px 4px 10px;border-bottom:1px solid rgba(128,128,128,.22);margin-bottom:8px}' +
        '.v384MenuHead b{flex:1;min-width:0;font-size:14.5px;font-weight:900;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
        '.v384MenuRow{display:flex;align-items:center;gap:10px;width:100%;min-height:50px;padding:10px 12px;margin:6px 0;border-radius:14px;border:1.5px solid rgba(128,128,128,.28);background:transparent;color:inherit;font-family:inherit;font-size:13.5px;font-weight:800;text-align:left;cursor:pointer}' +
        '.v384MenuRow b{flex:1;min-width:0;font-weight:900}' +
        '.v384MenuRow small{display:block;font-size:10.5px;font-weight:700;color:#6E7686;margin-top:2px;line-height:1.35}' +
        'html[data-theme="dark"] .v384MenuRow small{color:#9AA4B5}' +
        '.v384MenuRow.danger{color:#C81E1E;border-color:rgba(200,30,30,.4)}' +
        'html[data-theme="dark"] .v384MenuRow.danger{color:#FF7066}' +
        '.v384MenuRow.pri{background:#FFD43B;border-color:#2B2110;color:#171200}' +
        '.v384MenuRow.pri small{color:#5A430B}' +
        '.v384MenuDesc{margin:2px 4px 8px;font-size:12px;font-weight:700;line-height:1.45;color:#474E5C;word-break:keep-all}' +
        'html[data-theme="dark"] .v384MenuDesc{color:#BAC2CF}' +
        /* 목록에서 숨긴 방 */
        '#ch3App .ch3-room.v384RoomHidden{display:none !important}' +
        /* 대화방 맨 상단 검색창 */
        '#v384RoomSearch{flex:none;display:flex;align-items:center;gap:6px;padding:6px 8px calc(6px + env(safe-area-inset-top,0px));background:var(--v-surface,#fff);border-bottom:1px solid var(--v-line,#E1E4EA);box-sizing:border-box;width:100%}' +
        '#v384RoomSearch .v384RsIco{flex:none;display:inline-flex;align-items:center;justify-content:center;width:28px;height:28px;color:var(--v-mute,#6E7686)}' +
        '#v384RoomSearch .v384RsIco svg{width:18px;height:18px}' +
        '#v384RoomSearchInput{flex:1 1 auto;min-width:0;height:34px;border-radius:999px;border:1.5px solid var(--v-line,#E1E4EA);background:var(--v-surface2,#F6F7F9);color:var(--v-text,#111318);padding:0 12px;font-family:inherit;font-size:12.5px;font-weight:700;outline:none}' +
        '#v384RoomSearchInput::placeholder{color:var(--v-mute,#6E7686)}' +
        '#v384RoomSearchCount{flex:none;font-size:11px;font-weight:900;color:var(--v-sub,#474E5C);white-space:nowrap;min-width:0}' +
        '#v384RoomSearchCount.no{color:#C81E1E}' +
        '.v384RsBtn{flex:none;width:30px;height:30px;border-radius:999px;border:1px solid var(--v-line,#E1E4EA);background:var(--v-surface,#fff);color:var(--v-text,#111318);font-family:inherit;font-size:13px;font-weight:900;line-height:1;display:inline-flex;align-items:center;justify-content:center;cursor:pointer;padding:0}' +
        '.v384RsBtn[hidden]{display:none !important}' +
        '#ch3Msgs .ch3-msg.v384Hit .ch3-bubble{box-shadow:0 0 0 2px #F59E0B !important;outline:2px solid rgba(245,158,11,.45)}' +
        '#ch3Msgs .ch3-msg.v384HitCur .ch3-bubble{box-shadow:0 0 0 2.5px #D97706 !important;background:#FFF3C4 !important}' +
        'html[data-theme="dark"] #ch3Msgs .ch3-msg.v384HitCur .ch3-bubble{background:#4A3A12 !important}' +
        /* 번역 전화 다이얼로그 — 화면 맨 아래 정중앙 바텀시트 */
        '#v374Dialer{inset:auto 0 0 0 !important;top:auto !important;left:0 !important;right:0 !important;bottom:0 !important;margin:0 auto !important;width:100% !important;max-width:460px !important;height:84vh !important;height:84dvh !important;max-height:760px !important;min-height:420px !important;border-radius:22px 22px 0 0 !important;box-shadow:0 -14px 44px rgba(0,0,0,.35) !important;overflow:hidden !important;transform:translate3d(0,104%,0) !important;transition:transform 260ms cubic-bezier(.22,.72,.2,1) !important}' +
        '#v374Dialer.v374DialOpen{transform:translate3d(0,0,0) !important}' +
        '#v374Dialer.v384DialDragging{transition:none !important}' +
        '#v384DialBackdrop{position:fixed;inset:0;z-index:159999;background:rgba(10,12,16,.42)}' +
        '#v384DialBackdrop[hidden]{display:none !important}' +
        '#v384DialHandle{position:absolute;left:50%;top:7px;transform:translateX(-50%);width:42px;height:5px;border-radius:999px;background:rgba(120,120,120,.45);z-index:3;pointer-events:none}' +
        '#v374Dialer .v375DlWrap{padding-top:6px}' +
        '#v374Dialer .v375DlBanner{font-weight:900}' +
        /* v385 44번 다크 테마 토큰 보강 */
        'html[data-theme="dark"] .v384ReqAv{background:#3A3220;color:#FDE68A}' +
        'html[data-theme="dark"] .v384ReqMid small,html[data-theme="dark"] .v384ReqEmpty{color:#9AA4B5}' +
        'html[data-theme="dark"] .v384ReqBtns button{border-color:#3B4354;color:#F2F4F8}' +
        'html[data-theme="dark"] .v384ReqBtns button.v384ReqYes{border-color:#C9A300;color:#171200}' +
        'html[data-theme="dark"] #ch3App #ch3AddFriendBtn .v384AddBadge{border-color:#16191F}' +
        'html[data-theme="dark"] #v384DialBackdrop{background:rgba(0,0,0,.62)}' +
        'html[data-theme="dark"] #v374Dialer{background:#16191F!important;color:#F2F4F8!important;border-color:#292E39!important}' +
        'html[data-theme="dark"] #ch3App .v384StatusAutoRow small{color:#BAC2CF}' +
        'html[data-theme="dark"] .v384MenuRow.pri small{color:#5A430B}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* =====================================================================
     26-① 하단 「요청」 탭 제거 + 상단 「친구 추가」 숫자 배지 + 받은 친구 요청 화면
     ===================================================================== */
  var reqShownSig = '';
  function reqList() { var st = ch3State(); return (st && st.requests) ? st.requests : []; }
  function reqSigOf(list) {
    var a = [];
    for (var i = 0; i < (list || []).length; i++) { var u = list[i] && (list[i].userId || (list[i].profile && list[i].profile.userId)); if (u) a.push(String(u)); }
    a.sort();
    return a.join(',');
  }
  function removeRequestsTab() {
    try {
      var tabs = el('ch3Tabs5'); if (!tabs) return;
      var b = tabs.querySelector('[data-tab="requests"]');
      if (b && b.parentNode) b.parentNode.removeChild(b);
    } catch (e) { }
  }
  function ensureAddBadge() {
    try {
      var btn = el('ch3AddFriendBtn'); if (!btn) return;
      var n = reqList().length;
      var b = btn.querySelector('.v384AddBadge');
      if (n > 0) {
        if (!b) { b = document.createElement('span'); b.className = 'v384AddBadge'; b.setAttribute('aria-hidden', 'true'); btn.appendChild(b); }
        var tx = n > 99 ? '99+' : String(n);
        if (b.textContent !== tx) b.textContent = tx;
        btn.setAttribute('data-v384-req', String(n));
      } else {
        if (b && b.parentNode) b.parentNode.removeChild(b);
        btn.removeAttribute('data-v384-req');
      }
    } catch (e) { }
  }
  function ensureReqModal() {
    var m = el('v384ReqModal');
    if (m) return m;
    m = document.createElement('div'); m.id = 'v384ReqModal'; m.hidden = true;
    m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'true'); m.setAttribute('aria-labelledby', 'v384ReqTitle');
    m.innerHTML = '<div id="v384ReqCard" data-v384-stop="1"></div>';
    (document.body || document.documentElement).appendChild(m);
    if (m.addEventListener) {
      m.addEventListener('click', function (ev) {
        try {
          var tg = ev && ev.target; if (!tg) return;
          if (tg === m) { closeReqModal(); return; }
          var x = tg.closest ? tg.closest('#v384ReqClose') : null;
          if (x) { ev.preventDefault(); closeReqModal(); return; }
          var b = tg.closest ? tg.closest('[data-v384-reqact]') : null;
          if (b) {
            ev.preventDefault();
            var act = b.getAttribute('data-v384-reqact');
            var uid = b.getAttribute('data-uid') || '';
            if (!uid) return;
            var mm = M();
            if (act === 'accept' && mm && typeof mm.acceptFriend === 'function') {
              Promise.resolve(mm.acceptFriend(uid)).then(function () {
                /* acceptFriendAction 은 성공 시 loadAll()+render() 까지 마치고 값을 돌려주지 않는다 */
                paintReqModal(); ensureAddBadge();
                try { toast(t('reqAccepted')); } catch (eT) { }
              }, function () { });
            } else if (act === 'decline' && mm && typeof mm.declineFriend === 'function') {
              Promise.resolve(mm.declineFriend(uid)).then(function () {
                paintReqModal(); ensureAddBadge();
                try { toast(t('reqDeclined')); } catch (eT2) { }
              }, function () { });
            }
            return;
          }
        } catch (e) { }
      }, false);
    }
    return m;
  }
  function reqAvatarHtml(pr) {
    var nm = String((pr && pr.nickname) || '?').trim();
    var av = pr && pr.avatar;
    var direct = '';
    try { if (av && av.type === 'photo' && av.fileId && window.jb370Avatar && typeof window.jb370Avatar.srcOf === 'function') direct = String(window.jb370Avatar.srcOf(av) || ''); } catch (e0) { }
    if (direct) return '<span class="v384ReqAv"><img src="' + esc(direct) + '" alt="" style="width:100%;height:100%;object-fit:cover"></span>';
    return '<span class="v384ReqAv">' + esc(nm ? nm.charAt(0).toUpperCase() : '?') + '</span>';
  }
  function paintReqModal() {
    var m = ensureReqModal();
    var card = el('v384ReqCard'); if (!card) return;
    var list = reqList();
    var h = '<div class="v384ReqHead"><b id="v384ReqTitle">' + esc(t('reqTitle')) + (list.length ? ' <span style="font-size:11.5px;color:#B45309">' + list.length + '</span>' : '') + '</b>' +
      '<button type="button" class="v384ReqX" id="v384ReqClose" aria-label="' + esc(t('close')) + '">✕</button></div>';
    if (!list.length) {
      h += '<div class="v384ReqEmpty" id="v384ReqEmpty">' + esc(t('reqEmpty')) + '</div>';
    } else {
      for (var i = 0; i < list.length; i++) {
        var q = list[i] || {}; var pr = q.profile || q; var uid = String(q.userId || pr.userId || '');
        h += '<div class="v384ReqRow" data-v384-reqrow="' + esc(uid) + '">' + reqAvatarHtml(pr) +
          '<span class="v384ReqMid"><b>' + esc(pr.nickname || '') + '</b><small>' + esc(String(pr.country || '')) + '</small></span>' +
          '<span class="v384ReqBtns"><button type="button" data-v384-reqact="decline" data-uid="' + esc(uid) + '">' + esc(t('reqDecline')) + '</button>' +
          '<button type="button" class="v384ReqYes" data-v384-reqact="accept" data-uid="' + esc(uid) + '">' + esc(t('reqAccept')) + '</button></span></div>';
      }
    }
    card.innerHTML = h;
    if (m) m.hidden = false;
  }
  function openReqModal() { try { injectCss(); paintReqModal(); return true; } catch (e) { return false; } }
  function closeReqModal() { try { var m = el('v384ReqModal'); if (m) m.hidden = true; return true; } catch (e) { return false; } }
  function isReqModalOpen() { var m = el('v384ReqModal'); return !!(m && !m.hidden); }

  /* 상단 친구 추가 버튼 — 배지 표시 중 첫 탭은 받은 친구 요청 화면 먼저 */
  function onDocClickCapture(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      var btn = tg.closest('#ch3AddFriendBtn');
      if (!btn) return;
      var st = ch3State(); if (!st || !st.open) return;
      var list = reqList();
      var sig = reqSigOf(list);
      if (list.length > 0 && sig !== reqShownSig) {
        reqShownSig = sig;
        try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { }
        openReqModal();
      }
    } catch (e) { }
  }

  /* =====================================================================
     26-③ 한 줄 상태 메시지 — 여행 중 자동 「{국가} {도시} 여행 중」
     ===================================================================== */
  function parseYmd(s) {
    var m = /^(\d{4})-(\d{1,2})-(\d{1,2})/.exec(String(s || '').trim());
    if (!m) return null;
    var d = new Date(Number(m[1]), Number(m[2]) - 1, Number(m[3]));
    return isNaN(d.getTime()) ? null : d;
  }
  function startOfDay(ms) { var d = new Date(ms || Date.now()); d.setHours(0, 0, 0, 0); return d.getTime(); }
  function parseAirportCode(str) {
    var s = String(str || '').toUpperCase();
    var m = /(?:^|[^A-Z])([A-Z]{3})(?![A-Z])/.exec(s);
    return m ? m[1] : '';
  }
  function countryNameOf(cc) {
    cc = String(cc || '').toUpperCase(); if (!cc) return '';
    try { if (window.jb346Map && typeof window.jb346Map.displayName === 'function') { var n = window.jb346Map.displayName(cc); if (n && n !== cc) return String(n); } } catch (e0) { }
    try {
      if (typeof Intl !== 'undefined' && Intl.DisplayNames) {
        var locs = { ko: 'ko', en: 'en', ja: 'ja', zh: 'zh-Hans', th: 'th', vi: 'vi', es: 'es', ru:'ru' };
        var dn = new Intl.DisplayNames([locs[lang()] || 'ko'], { type: 'region' });
        var x = dn.of(cc); if (x && x !== cc) return String(x);
      }
    } catch (e1) { }
    return cc;
  }
  function cityNameOf(code) {
    var c = String(code || '').toUpperCase(); if (!c) return '';
    try { if (window.jb347Flights && typeof window.jb347Flights.cityName === 'function') { var n = window.jb347Flights.cityName(c); if (n && n !== c) return String(n); } } catch (e0) { }
    return c;
  }
  function ccOfCode(code) {
    var c = String(code || '').toUpperCase(); if (!c) return '';
    try { var mp = window.jb347Flights && window.jb347Flights.cityMap ? window.jb347Flights.cityMap() : null; var row = mp && mp[c]; if (row && row[7]) return String(row[7]); } catch (e0) { }
    try { if (window.jb384Flight && typeof window.jb384Flight.airportInfo === 'function') { var a = window.jb384Flight.airportInfo(c); if (a && a.cc) return String(a.cc); } } catch (e1) { }
    return '';
  }
  function formatTravelText(cc, cityCode, cityOverride) {
    var cname = countryNameOf(cc);
    var city = cityOverride || (cityCode ? cityNameOf(cityCode) : '');
    var c = (cname && city && String(cname) !== String(city)) ? (cname + ' ' + city) : (cname || city || '');
    if (!c) return '';
    return t('travelingFmt', { c: c });
  }
  function autoTravelInfo(now) {
    now = now || Date.now();
    try {
      /* ① 기내 모니터(28번) — 비행 중이면 도착지 기준 */
      var fs = lsJson(LS_FLIGHT, null);
      if (fs && fs.takeoffAt && fs.to) {
        var arr = Number(fs.arriveAt) || 0;
        if (now >= Number(fs.takeoffAt) && (!arr || now <= arr + 12 * 3600 * 1000)) {
          var fcc = ccOfCode(fs.to);
          var ftx = formatTravelText(fcc, fs.to);
          if (ftx) return { traveling: true, text: ftx, cc: fcc, cityCode: fs.to, source: 'flight' };
        }
      }
    } catch (e0) { }
    try {
      /* ② 항공권(출발~리턴) 기간 */
      var tk = (window.jb179 && typeof window.jb179.tickets === 'function') ? window.jb179.tickets() : null;
      var out = tk && tk.outbound; var ret = tk && tk.ret;
      if (out && (out.date || out.to)) {
        var d0 = parseYmd(out.date); var d1 = ret ? parseYmd(ret.date) : null;
        var today = startOfDay(now);
        if (d0) {
          var s0 = d0.getTime();
          var s1 = (d1 && d1.getTime() >= s0) ? d1.getTime() : (s0 + 7 * 86400000);
          if (today >= s0 && today <= s1) {
            var code = parseAirportCode(out.to);
            if (code) {
              var cc = ccOfCode(code);
              var tx = formatTravelText(cc, code);
              if (tx) return { traveling: true, text: tx, cc: cc, cityCode: code, source: 'ticket' };
            }
            var rawTo = String(out.to || '').trim();
            if (rawTo) return { traveling: true, text: t('travelingFmt', { c: rawTo }), cc: '', cityCode: '', source: 'ticket_raw' };
          }
        }
      }
    } catch (e1) { }
    try {
      /* ③ 프로필 국가가 한국이 아니면 (예: 태국 · 파타야) 여행 중으로 표시 */
      var st = ch3State(); var p = st && st.profile;
      if (p && p.country) {
        var pc = String(p.country).toUpperCase();
        if (pc && pc !== 'KR') {
          var ptx = formatTravelText(pc, '', String(p.city || '').trim());
          if (ptx) return { traveling: true, text: ptx, cc: pc, cityCode: '', source: 'profile' };
        }
      }
    } catch (e2) { }
    return { traveling: false, text: '', cc: '', cityCode: '', source: '' };
  }
  function customStatus() { return String(lsGet(LS_STATUS, '') || ''); }
  function autoHidden() { return lsGet(LS_STATUS_AUTO_HIDE, '0') === '1'; }
  function setAutoHidden(on) { lsSet(LS_STATUS_AUTO_HIDE, on ? '1' : '0'); paintStatusUI(); return !!on; }
  function effectiveStatus(now) {
    var info = autoTravelInfo(now);
    if (info.traveling && !autoHidden()) return { text: info.text, auto: true, info: info };
    return { text: customStatus(), auto: false, info: info };
  }
  function paintStatusUI() {
    try {
      /* 친구 탭 프로필 1줄 */
      var row = el('v366ProfileLine');
      if (row) {
        var sp = row.querySelector('.v366profstat');
        if (sp) {
          var eff = effectiveStatus();
          var tx = eff.text || '';
          if (sp.textContent !== tx) sp.textContent = tx;
          if (eff.auto) { sp.classList.add('v384Auto'); sp.classList.remove('ph'); sp.setAttribute('data-v384-auto', '1'); }
          else { sp.classList.remove('v384Auto'); sp.removeAttribute('data-v384-auto'); if (!tx) sp.classList.add('ph'); }
        }
      }
      /* 프로필 편집 시트 — 상태 입력 아래 자동 표시 토글 */
      var stInp = el('ch3StatusInput');
      if (stInp && !el('v384StatusAutoRow')) {
        var field = stInp.parentNode; if (field && field.parentNode) {
          var info = autoTravelInfo();
          var hid = autoHidden();
          var rowEl = document.createElement('div');
          rowEl.className = 'ch3-setrow v384StatusAutoRow'; rowEl.id = 'v384StatusAutoRow';
          var sub = hid ? t('statusAutoOff') : (info.traveling ? t('statusNow', { s: info.text }) : t('statusAutoOn'));
          rowEl.innerHTML = '<div style="flex:1;min-width:0"><b>' + esc(t('statusAutoLbl')) + '</b><small id="v384StatusAutoSub">' + esc(sub) + '</small></div>' +
            '<button type="button" class="ch3-switch' + (hid ? '' : ' on') + '" id="v384StatusAutoSw" data-v384-act="toggleStatusAuto" role="switch" aria-checked="' + (hid ? 'false' : 'true') + '" aria-label="' + esc(t('statusAutoLbl')) + '"><i></i></button>';
          field.parentNode.insertBefore(rowEl, field.nextSibling);
        }
      } else if (el('v384StatusAutoRow')) {
        var sw = el('v384StatusAutoSw'); var sub2 = el('v384StatusAutoSub');
        var hid2 = autoHidden(); var info2 = autoTravelInfo();
        if (sw) { if (sw.classList) sw.classList.toggle('on', !hid2); sw.setAttribute('aria-checked', hid2 ? 'false' : 'true'); }
        if (sub2) sub2.textContent = hid2 ? t('statusAutoOff') : (info2.traveling ? t('statusNow', { s: info2.text }) : t('statusAutoOn'));
      }
    } catch (e) { }
  }
  function toggleStatusAuto() {
    var next = !autoHidden();
    setAutoHidden(next);
    return next;
  }

  /* =====================================================================
     26-② 번역 전화 다이얼로그 — 바텀시트 + 하단 탭 스와이프 + 아래로 닫기
     ===================================================================== */
  var DIAL_TABS = ['contacts', 'recent', 'keypad', 'cards'];
  var dialBackdrop = null;
  function isDialOpen() {
    try { var d = el('v374Dialer'); return !!(d && !d.hidden && d.classList.contains('v374DialOpen')); } catch (e) { return false; }
  }
  function ensureDialBackdrop() {
    if (dialBackdrop && dialBackdrop.parentNode) return dialBackdrop;
    dialBackdrop = el('v384DialBackdrop');
    if (!dialBackdrop) {
      dialBackdrop = document.createElement('div'); dialBackdrop.id = 'v384DialBackdrop'; dialBackdrop.hidden = true;
      (document.body || document.documentElement).appendChild(dialBackdrop);
      dialBackdrop.addEventListener('click', function () { closeDialSheet(); }, false);
    }
    return dialBackdrop;
  }
  function setupDialSheet() {
    try {
      injectCss();
      var d = el('v374Dialer'); if (!d) return;
      /* 탭 순서: 연락처 · 최근 기록 · 키패드 · 명함 */
      var nav = qs('.v375DlTabs', d);
      if (nav) {
        var curSig = []; var btns = qsa('[data-v375-dltab]', nav);
        for (var i = 0; i < btns.length; i++) curSig.push(btns[i].getAttribute('data-v375-dltab'));
        if (curSig.join(',') !== DIAL_TABS.join(',')) {
          for (var j = 0; j < DIAL_TABS.length; j++) {
            var b = nav.querySelector('[data-v375-dltab="' + DIAL_TABS[j] + '"]');
            if (b) nav.appendChild(b);
          }
        }
      }
      /* 상단 손잡이 */
      if (!el('v384DialHandle')) {
        var h = document.createElement('div'); h.id = 'v384DialHandle'; h.setAttribute('aria-hidden', 'true');
        d.appendChild(h);
      }
      /* 「준비 중입니다」 배너 · 안내 */
      var bn = el('v375DlBanner');
      var btxt = '📞 ' + t('dialSoonBanner');
      if (bn && bn.textContent !== btxt) bn.textContent = btxt;
      var notes = qsa('.v375DlNote', d);
      for (var k = 0; k < notes.length; k++) { if (notes[k].textContent !== t('dialSoonNote')) notes[k].textContent = t('dialSoonNote'); }
    } catch (e) { }
  }
  function showDialBackdrop(on) { try { var b = ensureDialBackdrop(); if (b) b.hidden = !on; } catch (e) { } }
  var ORIG_DIAL = null, ORIG_DIAL_OPEN = null, ORIG_DIAL_CLOSE = null, ORIG_DIAL_CALL = null;
  function captureOrigDialer() {
    try {
      var D = window.jb375Beep && window.jb375Beep.dialer;
      if (!D || D.__v384) return;
      ORIG_DIAL = D;
      ORIG_DIAL_OPEN = D.open; ORIG_DIAL_CLOSE = D.close; ORIG_DIAL_CALL = D.call;
      var wrapOpen = function () {
        var r = ORIG_DIAL_OPEN ? ORIG_DIAL_OPEN.apply(D, arguments) : false;
        if (r) { setupDialSheet(); showDialBackdrop(true); }
        return r;
      };
      var wrapClose = function () {
        var r = ORIG_DIAL_CLOSE ? ORIG_DIAL_CLOSE.apply(D, arguments) : false;
        try { var dd = el('v374Dialer'); if (dd) { dd.classList.remove('v384DialDragging'); try { dd.style.removeProperty('transform'); } catch (eS0) { dd.style.transform = ''; } } } catch (e0) { }
        showDialBackdrop(false);
        return r;
      };
      var wrapCall = function (num, name) {
        try { if (ORIG_DIAL_CALL) ORIG_DIAL_CALL.apply(D, arguments); } catch (e0) { }
        toast(t('dialSoonNote')); hap();
        return false;
      };
      D.open = wrapOpen; D.close = wrapClose; D.call = wrapCall; D.__v384 = true;
      try {
        var B4 = window.jb374Beep && window.jb374Beep.dialer;
        if (B4 && B4 !== D) { B4.open = wrapOpen; B4.close = wrapClose; B4.call = wrapCall; B4.__v384 = true; }
      } catch (e1) { }
    } catch (e2) { }
  }
  function openDialSheet() { try { captureOrigDialer(); return ORIG_DIAL ? ORIG_DIAL.open() : false; } catch (e) { return false; } }
  function closeDialSheet() { try { captureOrigDialer(); return ORIG_DIAL ? ORIG_DIAL.close() : false; } catch (e) { return false; } }
  function dialTabNow() {
    try {
      var on = qs('#v374Dialer .v375DlTab.on');
      if (on) { var nm = on.getAttribute('data-v375-dltab'); if (nm) return nm; }
    } catch (e0) { }
    try { if (window.jb375Beep && window.jb375Beep.dialer && window.jb375Beep.dialer.tabNow) { var t0 = window.jb375Beep.dialer.tabNow(); if (t0) return String(t0); } } catch (e1) { }
    return 'contacts';
  }
  function dialStep(dx) {
    var cur = dialTabNow(); var i = DIAL_TABS.indexOf(cur); if (i < 0) i = 0;
    var ni = i + (dx < 0 ? 1 : -1);
    if (ni < 0 || ni >= DIAL_TABS.length) return '';   /* 양 끝 정지 — BeeChat 일직선 스와이프와 동일 */
    var to = DIAL_TABS[ni];
    try {
      if (window.jb375Beep && window.jb375Beep.dialer && typeof window.jb375Beep.dialer.tab === 'function') window.jb375Beep.dialer.tab(to);
      else { var b = qs('#v374Dialer [data-v375-dltab="' + to + '"]'); if (b) b.click(); }
    } catch (e) { }
    hap();
    return to;
  }
  var DG = null;
  function onDialTouchStart(ev) {
    try {
      if (!isDialOpen()) { DG = null; return; }
      var d = el('v374Dialer');
      if (!ev.touches || ev.touches.length !== 1 || !d) { DG = null; return; }
      var tg = ev.target;
      if (tg && tg !== d && !d.contains(tg)) { DG = null; return; }
      var tt = ev.touches[0];
      var sc = (tg && tg.closest) ? tg.closest('.v375DlPane') : null;
      DG = { x: tt.clientX, y: tt.clientY, at: Date.now(), sc: sc, scTop: sc ? sc.scrollTop : 0, tg: tg, mode: '' };
      try { ev.stopPropagation(); } catch (e0) { }
    } catch (e) { DG = null; }
  }
  function onDialTouchMove(ev) {
    try {
      if (!DG || !isDialOpen()) { DG = null; return; }
      if (!ev.touches || ev.touches.length !== 1) return;
      try { ev.stopPropagation(); } catch (e0) { }
      var d = el('v374Dialer'); if (!d) return;
      var tt = ev.touches[0]; var dx = tt.clientX - DG.x, dy = tt.clientY - DG.y;
      if (!DG.mode) {
        if (Math.abs(dx) < 8 && Math.abs(dy) < 8) return;
        DG.mode = (Math.abs(dy) > Math.abs(dx) * 1.05) ? 'v' : 'h';
      }
      if (DG.mode === 'v' && dy > 0) {
        /* 세로: 아래로 끌어 내리는 피드백 */
        d.classList.add('v384DialDragging');
        try { d.style.setProperty('transform', 'translate3d(0,' + Math.round(dy) + 'px,0)', 'important'); } catch (eS) { }
      }
    } catch (e1) { }
  }
  function onDialTouchEnd(ev) {
    try {
      if (!DG || !isDialOpen()) { DG = null; return; }
      var g = DG; DG = null;
      try { ev.stopPropagation(); } catch (e0) { }
      var d = el('v374Dialer'); if (!d) return;
      var tt = ev && ev.changedTouches && ev.changedTouches[0];
      var dx = tt ? (tt.clientX - g.x) : 0, dy = tt ? (tt.clientY - g.y) : 0;
      var dt = Date.now() - g.at;
      /* touchmove 없이 start→end 만 오는 경우(빠른 플릭·자동화 포함)에도 방향을 추정 */
      var mode = g.mode || (Math.abs(dx) > Math.abs(dy) ? 'h' : 'v');
      d.classList.remove('v384DialDragging');
      try { d.style.removeProperty('transform'); } catch (eS) { d.style.transform = ''; }
      if (mode === 'v' && dy >= 80 && dy > Math.abs(dx) * 1.2) { closeDialSheet(); return; }
      if (mode === 'h' && Math.abs(dx) >= 50 && Math.abs(dx) > Math.abs(dy) * 1.5 && dt <= 1200) { dialStep(dx); return; }
    } catch (e1) { }
  }
  function wireDialerGestures() {
    if (window.__v384DialWire) return false;
    window.__v384DialWire = true;
    window.addEventListener('touchstart', onDialTouchStart, { passive: true, capture: true });
    window.addEventListener('touchmove', onDialTouchMove, { passive: true, capture: true });
    window.addEventListener('touchend', onDialTouchEnd, { passive: true, capture: true });
    window.addEventListener('touchcancel', function () { DG = null; }, { passive: true, capture: true });
    return true;
  }

  /* =====================================================================
     27번 — 단체방/번개방 삭제 · 나가기 · 방 안 ⋯ · 맨 상단 검색창
     ===================================================================== */
  function delMap() { var o = lsJson(LS_ROOM_DEL, {}); return (o && typeof o === 'object') ? o : {}; }
  function delMapSet(o) { lsSet(LS_ROOM_DEL, JSON.stringify(o || {})); }
  function seqOfRoom(r) {
    if (!r) return 0;
    var s = 0;
    if (r.lastMessage && r.lastMessage.seq != null) s = Math.max(s, Number(r.lastMessage.seq) || 0);
    if (r.lastSeq != null) s = Math.max(s, Number(r.lastSeq) || 0);
    if (r.seq != null) s = Math.max(s, Number(r.seq) || 0);
    if (r.lastReadSeq != null) s = Math.max(s, Number(r.lastReadSeq) || 0);
    return s;
  }
  function resetScoreOf(r) {
    if (!r) return 0;
    var s = 0;
    if (r.lastReadSeq != null) s = Math.max(s, Number(r.lastReadSeq) || 0);
    if (r.seq != null && r.left) s = Number(r.seq) || 0;
    return s;
  }
  function roomById(rid) {
    var st = ch3State(); if (!st) return null;
    if (st.room && st.room.roomId === rid) return st.room;
    for (var i = 0; i < (st.rooms || []).length; i++) { if (st.rooms[i] && st.rooms[i].roomId === rid) return st.rooms[i]; }
    return null;
  }
  function isHiddenRoom(r) {
    if (!r || !r.roomId) return false;
    var m = delMap(); var rec = m[r.roomId];
    if (!rec) return false;
    if (rec.left) return true;   /* 자발적 나가기 — 완전 퇴장이라 새 메시지로도 안 돌아온다 */
    var lt = Number(r.lastAt) || 0; var sq = seqOfRoom(r);
    var recLt = Number(rec.lastAt) || 0; var recSq = Number(rec.seq) || 0;
    if (lt > recLt || sq > recSq) {   /* 새 메시지가 오면 다시 보여 준다 */
      delete m[r.roomId]; delMapSet(m);
      return false;
    }
    return true;
  }
  function pruneDeleted() {
    try {
      var m = delMap(); var st = ch3State(); if (!st) return;
      var have = {};
      for (var i = 0; i < (st.rooms || []).length; i++) if (st.rooms[i] && st.rooms[i].roomId) have[st.rooms[i].roomId] = st.rooms[i];
      var changed = false;
      for (var rid in m) {
        if (!Object.prototype.hasOwnProperty.call(m, rid)) continue;
        var r = have[rid];
        if (!r) {
          /* 룸이 서버에서 사라짐(방장이 방 삭제 등) → 자동 정리 */
          delete m[rid]; changed = true; continue;
        }
        if (!m[rid].left && ((Number(r.lastAt) || 0) > (Number(m[rid].lastAt) || 0) || seqOfRoom(r) > (Number(m[rid].seq) || 0))) { delete m[rid]; changed = true; }
      }
      if (changed) delMapSet(m);
    } catch (e) { }
  }
  function applyRoomHiddenDom() {
    try {
      var rows = qsa('#ch3App .ch3-room[data-rid]');
      for (var i = 0; i < rows.length; i++) {
        var rid = rows[i].getAttribute('data-rid') || '';
        var r = roomById(rid);
        var hid = r ? isHiddenRoom(r) : false;
        rows[i].classList.toggle('v384RoomHidden', !!hid);
      }
    } catch (e) { }
  }
  function markDeleted(rid) {
    if (!rid) return false;
    var r = roomById(rid);
    var m = delMap();
    m[rid] = { at: Date.now(), lastAt: r ? (Number(r.lastAt) || 0) : 0, seq: r ? seqOfRoom(r) : 0, kind: 'delete' };
    delMapSet(m);
    applyRoomHiddenDom();
    return true;
  }
  function markLeft(rid) {
    if (!rid) return false;
    var m = delMap();
    m[rid] = { at: Date.now(), left: true, lastAt: 0, seq: 0, kind: 'leave' };
    delMapSet(m);
    try { if (typeof window.jb375MarkRoomRemoved === 'function') window.jb375MarkRoomRemoved(rid); } catch (e0) { }
    return true;
  }
  function unmarkDeleted(rid) { var m = delMap(); if (m[rid]) { delete m[rid]; delMapSet(m); } }

  /* ---- 메뉴 바텀시트 (공통) ---- */
  var MENU = { cur: null, resolve: null };
  function ensureMenu() {
    var m = el('v384Menu');
    if (m) return m;
    m = document.createElement('div'); m.id = 'v384Menu'; m.hidden = true;
    m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'true');
    m.innerHTML = '<div id="v384MenuCard" data-v384-stop="1"></div>';
    (document.body || document.documentElement).appendChild(m);
    m.addEventListener('click', function (ev) {
      try {
        var tg = ev && ev.target; if (!tg) return;
        if (tg === m) { closeMenu(); return; }
        var b = tg.closest ? tg.closest('[data-v384-menuact]') : null;
        if (!b) return;
        ev.preventDefault(); ev.stopPropagation();
        var act = b.getAttribute('data-v384-menuact');
        var cur = MENU.cur || {};
        if (act === 'close') { closeMenu(); return; }
        if (act === 'confirmYes') { var fn = MENU.resolve; closeMenu(); if (typeof fn === 'function') fn(); return; }
        if (act === 'room') {
          var rid = cur.rid || ''; var roomAct = b.getAttribute('data-v384-roomact') || '';
          if (roomAct === 'enter') { closeMenu(); openRoomFromMenu(rid); return; }
          if (roomAct === 'delete') { closeMenu(); doRoomDeleteFromList(rid); return; }
          if (roomAct === 'leave') { askConfirm('leave', rid, t('leaveTitle'), t('leaveDesc'), t('menuLeave'), function () { doRoomLeave(rid, false); }); return; }
          if (roomAct === 'destroy') { askConfirm('destroy', rid, t('destroyTitle'), t('destroyDesc'), t('menuDestroy'), function () { doRoomLeave(rid, true); }); return; }
        }
        if (act === 'roommore') {
          var rid2 = cur.rid || ''; var roomAct2 = b.getAttribute('data-v384-roomact') || '';
          if (roomAct2 === 'leave') { askConfirm('leave', rid2, t('leaveTitle'), t('leaveDesc'), t('menuLeave'), function () { doRoomLeave(rid2, false); }); return; }
          if (roomAct2 === 'destroy') { askConfirm('destroy', rid2, t('destroyTitle'), t('destroyDesc'), t('menuDestroy'), function () { doRoomLeave(rid2, true); }); return; }
        }
      } catch (e) { }
    }, false);
    return m;
  }
  function menuRow(attr, act, label, sub, cls) {
    return '<button type="button" class="v384MenuRow' + (cls ? ' ' + cls : '') + '" ' + attr + '="' + esc(act) + '"><b>' + esc(label) + (sub ? '<small>' + esc(sub) + '</small>' : '') + '</b></button>';
  }
  function openMenuHtml(title, inner, cur, resolve) {
    var m = ensureMenu();
    MENU.cur = cur || {}; MENU.resolve = (resolve === undefined) ? null : resolve;
    el('v384MenuCard').innerHTML = '<div class="v384MenuHead"><b>' + esc(title || '') + '</b><button type="button" class="v384ReqX" data-v384-menuact="close" aria-label="' + esc(t('close')) + '">✕</button></div>' + inner +
      '<button type="button" class="v384MenuRow" data-v384-menuact="close"><b>' + esc(t('menuCancel')) + '</b></button>';
    m.hidden = false;
  }
  function closeMenu() { try { var m = el('v384Menu'); if (m) m.hidden = true; MENU.resolve = null; return true; } catch (e) { return false; } }
  function isMenuOpen() { var m = el('v384Menu'); return !!(m && !m.hidden); }
  function askConfirm(kind, rid, title, desc, okLabel, fn) {
    openMenuHtml(title, '<p class="v384MenuDesc">' + esc(desc) + '</p>' + menuRow('data-v384-menuact', 'confirmYes', okLabel, '', 'danger'), { kind: kind, rid: rid }, fn);
  }

  /* ---- 단체방/번개방 롱프레스 메뉴: 입장 · 삭제 · 나가기 (+ 방장 방 삭제) ---- */
  function isGroupRoom(r) { return !!(r && (r.type === 'group' || r.isGroup || r.kind === 'group' || r.kind === 'meet' || r.kind === 'flash')); }
  function isRoomOwner(r) {
    if (!r) return false;
    var st = ch3State(); var myId = (st && st.profile && st.profile.userId) || 'me';
    if (r.owner === 'me' || r.isOwner === true) return true;
    if (r.owner && String(r.owner) === String(myId)) return true;
    if (r.ownerId && String(r.ownerId) === String(myId)) return true;
    return false;
  }
  function openRoomMenu(rid) {
    if (!rid) return false;
    var r = roomById(rid); if (!r) {
      try { if (window.jb366UI && typeof window.jb366UI.openRoomMenu === 'function') return window.jb366UI.openRoomMenu(rid); } catch (e0) { }
      return false;
    }
    /* 1:1 채팅은 기존 v366 메뉴 유지 */
    if (!isGroupRoom(r)) {
      try { if (window.jb366UI && typeof window.jb366UI.openRoomMenu === 'function') return window.jb366UI.openRoomMenu(rid); } catch (e1) { }
      return false;
    }
    injectCss();
    var inner = '';
    inner += menuRow('data-v384-menuact="room" data-v384-roomact="enter"', 'enter', t('menuEnter'), '', 'pri');
    if (!r.left) {
      inner += menuRow('data-v384-menuact="room" data-v384-roomact="delete"', 'delete', t('menuDelete'), t('menuDeleteSub'));
      inner += menuRow('data-v384-menuact="room" data-v384-roomact="leave"', 'leave', t('menuLeave'), t('menuLeaveSub'), 'danger');
      if (isRoomOwner(r)) inner += menuRow('data-v384-menuact="room" data-v384-roomact="destroy"', 'destroy', t('menuDestroy'), t('menuDestroySub'), 'danger');
    } else {
      inner += menuRow('data-v384-menuact="room" data-v384-roomact="delete"', 'delete', t('menuDelete'), t('menuDeleteSub'), 'danger');
    }
    openMenuHtml(r.name || '', inner, { kind: 'room', rid: rid });
    return true;
  }
  /* ---- 방 안 우상단 ⋯ 메뉴 ---- */
  var ORIG_ROOM_MORE = null;
  function roomMoreMenu() {
    var st = ch3State(); if (!st || !st.room) return false;
    var r = st.room; var rid = st.roomId || r.roomId || '';
    if (!isGroupRoom(r)) {
      try { if (typeof ORIG_ROOM_MORE === 'function') return ORIG_ROOM_MORE(); } catch (e0) { }
      return false;
    }
    injectCss();
    var inner = '';
    if (!r.left) {
      inner += menuRow('data-v384-menuact="roommore" data-v384-roomact="leave"', 'leave', t('menuLeave'), t('menuLeaveSub'), 'danger');
      if (isRoomOwner(r)) inner += menuRow('data-v384-menuact="roommore" data-v384-roomact="destroy"', 'destroy', t('menuDestroy'), t('menuDestroySub'), 'danger');
    } else {
      inner += menuRow('data-v384-menuact="roommore" data-v384-roomact="leave"', 'leave', t('menuLeave'), '', 'danger');
    }
    openMenuHtml(r.name || '', inner, { kind: 'roommore', rid: rid });
    return true;
  }
  function openRoomFromMenu(rid) {
    try {
      var r = roomById(rid);
      if (r && r.left) {
        var jb = qs('#ch3App .ch3-room[data-rid="' + cssEsc(rid) + '"] .ch3-joinbtn');
        if (jb && jb.click) { jb.click(); return true; }
        if (window.jb366UI && window.jb366UI.openRoomMenu) { /* fall through */ }
      }
      var m = M();
      if (m && typeof m.openRoomById === 'function') { m.openRoomById(rid); return true; }
    } catch (e) { }
    return false;
  }
  function cssEsc(s) { try { if (window.CSS && CSS.escape) return CSS.escape(String(s)); } catch (e) { } return String(s).replace(/"/g, '\\"'); }
  function doRoomDeleteFromList(rid) {
    markDeleted(rid);
    toast(t('deleteDone'));
    try { render(); applyRoomHiddenDom(); } catch (e) { }
    return true;
  }
  function doRoomLeave(rid, hard) {
    try {
      var m = M();
      if (!m || typeof m.leaveRoom !== 'function') { toast(t('leaveFail')); return false; }
      closeMenu();
      var p = m.leaveRoom(rid, !!hard);
      if (p && typeof p.then === 'function') {
        p.then(function (ok) {
          if (ok) {
            if (!hard) { markLeft(rid); toast(t('leaveDone')); } else { unmarkDeleted(rid); toast(t('menuDestroy') + ' · ' + t('leaveDone')); }
            try { render(); applyRoomHiddenDom(); } catch (e0) { }
          } else toast(t('leaveFail'));
        }, function () { toast(t('leaveFail')); });
      }
      return true;
    } catch (e) { toast(t('leaveFail')); return false; }
  }

  /* ---- 대화방 맨 상단 검색창 ---- */
  var SQ = { q: '', idx: 0, hits: [], focused: false, roomId: '' };
  var SEARCH_SVG = '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"><circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/></svg>';
  function ensureSearchBar() {
    try {
      var main = el('ch3Main'); if (!main) return null;
      var bar = el('v384RoomSearch');
      if (!bar) {
        bar = document.createElement('div'); bar.id = 'v384RoomSearch';
        bar.setAttribute('role', 'search');
        bar.innerHTML = '<span class="v384RsIco" aria-hidden="true">' + SEARCH_SVG + '</span>' +
          '<input id="v384RoomSearchInput" type="search" autocomplete="off" enterkeyhint="search" placeholder="' + esc(t('searchPh')) + '" aria-label="' + esc(t('searchAria')) + '">' +
          '<span id="v384RoomSearchCount"></span>' +
          '<button type="button" class="v384RsBtn" id="v384RoomSearchPrev" hidden aria-label="' + esc(t('searchPrev')) + '">▲</button>' +
          '<button type="button" class="v384RsBtn" id="v384RoomSearchNext" hidden aria-label="' + esc(t('searchNext')) + '">▼</button>' +
          '<button type="button" class="v384RsBtn" id="v384RoomSearchX" hidden aria-label="' + esc(t('close')) + '">✕</button>';
        var inp = bar.querySelector('#v384RoomSearchInput');
        if (inp && inp.addEventListener) {
          inp.addEventListener('input', function () { SQ.q = String(inp.value || ''); SQ.idx = 0; runSearch(true); });
          inp.addEventListener('focus', function () { SQ.focused = true; });
          inp.addEventListener('blur', function () { SQ.focused = false; });
          inp.addEventListener('keydown', function (ev) {
            try {
              if (ev.key === 'Enter') { ev.preventDefault(); if (SQ.hits.length) { SQ.idx = (SQ.idx + (ev.shiftKey ? -1 : 1) + SQ.hits.length) % SQ.hits.length; runSearch(true); } }
              else if (ev.key === 'Escape') { ev.preventDefault(); clearSearch(); }
            } catch (eK) { }
          });
        }
        bar.addEventListener('click', function (ev) {
          try {
            var tg = ev && ev.target; if (!tg || !tg.closest) return;
            if (tg.closest('#v384RoomSearchPrev')) { ev.preventDefault(); moveHit(-1); return; }
            if (tg.closest('#v384RoomSearchNext')) { ev.preventDefault(); moveHit(1); return; }
            if (tg.closest('#v384RoomSearchX')) { ev.preventDefault(); clearSearch(); return; }
          } catch (eC) { }
        });
      }
      if (bar.parentNode !== main) main.insertBefore(bar, main.firstChild);
      else if (main.firstChild !== bar) main.insertBefore(bar, main.firstChild);   /* 맨 상단 고정 */
      var inp2 = bar.querySelector('#v384RoomSearchInput');
      if (inp2 && inp2.value !== SQ.q) inp2.value = SQ.q;
      return bar;
    } catch (e) { return null; }
  }
  function collectHits() {
    var out = [];
    try {
      var q = String(SQ.q || '').trim().toLowerCase(); if (!q) return out;
      var nodes = qsa('#ch3Msgs .ch3-msg[data-mid]');
      for (var i = 0; i < nodes.length; i++) {
        var tx = String(nodes[i].textContent || '').toLowerCase();
        if (tx.indexOf(q) >= 0) out.push(nodes[i]);
      }
    } catch (e) { }
    return out;
  }
  function paintSearchCount() {
    try {
      var c = el('v384RoomSearchCount'); if (!c) return;
      var q = String(SQ.q || '').trim();
      var prev = el('v384RoomSearchPrev'), next = el('v384RoomSearchNext'), x = el('v384RoomSearchX');
      if (!q) { c.textContent = ''; c.classList.remove('no'); if (prev) prev.hidden = true; if (next) next.hidden = true; if (x) x.hidden = true; return; }
      if (x) x.hidden = false;
      if (!SQ.hits.length) { c.textContent = t('searchNo'); c.classList.add('no'); if (prev) prev.hidden = true; if (next) next.hidden = true; return; }
      c.textContent = (SQ.idx + 1) + '/' + SQ.hits.length;
      c.classList.remove('no');
      if (prev) prev.hidden = false; if (next) next.hidden = false;
    } catch (e) { }
  }
  function applyHitClasses() {
    try {
      for (var i = 0; i < SQ.hits.length; i++) {
        var n = SQ.hits[i]; if (!n || !n.classList) continue;
        n.classList.add('v384Hit');
        if (i === SQ.idx) n.classList.add('v384HitCur'); else n.classList.remove('v384HitCur');
      }
    } catch (e) { }
  }
  function scrollToHit() {
    try {
      var n = SQ.hits[SQ.idx]; if (!n) return;
      var host = el('ch3Msgs'); if (!host) return;
      var nr = n.getBoundingClientRect(), hr = host.getBoundingClientRect();
      var target = host.scrollTop + (nr.top - hr.top) - (hr.height / 2) + (nr.height / 2);
      if (target < 0) target = 0;
      host.scrollTop = Math.round(target);
    } catch (e) { }
  }
  function runSearch(scroll) {
    try {
      var q = String(SQ.q || '').trim();
      if (!q) { clearHitClasses(); SQ.hits = []; paintSearchCount(); return 0; }
      clearHitClasses();
      SQ.hits = collectHits();
      if (SQ.idx >= SQ.hits.length) SQ.idx = 0;
      if (SQ.idx < 0) SQ.idx = 0;
      applyHitClasses();
      paintSearchCount();
      if (scroll && SQ.hits.length) scrollToHit();
      return SQ.hits.length;
    } catch (e) { return 0; }
  }
  function clearHitClasses() {
    try {
      var old = qsa('#ch3Msgs .ch3-msg.v384Hit, #ch3Msgs .ch3-msg.v384HitCur');
      for (var i = 0; i < old.length; i++) { old[i].classList.remove('v384Hit'); old[i].classList.remove('v384HitCur'); }
    } catch (e) { }
  }
  function moveHit(d) {
    if (!SQ.hits.length) { runSearch(false); if (!SQ.hits.length) return 0; }
    SQ.idx = (SQ.idx + d + SQ.hits.length) % SQ.hits.length;
    applyHitClasses(); paintSearchCount(); scrollToHit();
    return SQ.idx;
  }
  function clearSearch() {
    SQ.q = ''; SQ.idx = 0; SQ.hits = []; SQ.focused = false;
    var inp = el('v384RoomSearchInput'); if (inp) inp.value = '';
    clearHitClasses(); paintSearchCount();
  }
  function searchState() { return { q: SQ.q, idx: SQ.idx, count: SQ.hits.length }; }

  /* =====================================================================
     afterRender · tick
     ===================================================================== */
  var lastRoomForSearch = '';
  function afterRender384() {
    try { injectCss(); } catch (e0) { }
    var st = ch3State(); if (!st || !st.open) return;
    try {
      removeRequestsTab();
      if (st.tab === 'requests' && st.view === 'tabs') {
        st.tab = 'friends';
        try { setTimeout(function () { render(); }, 0); } catch (eS0) { }
        return;
      }
    } catch (e1) { }
    try { ensureAddBadge(); } catch (e2) { }
    try { pruneDeleted(); } catch (e3) { }
    try { if (st.view === 'tabs') applyRoomHiddenDom(); } catch (e4) { }
    try { paintStatusUI(); } catch (e5) { }
    try {
      if (st.view === 'room' && st.room) {
        var rid = String(st.roomId || st.room.roomId || '');
        if (lastRoomForSearch && lastRoomForSearch !== rid) { SQ.q = ''; SQ.idx = 0; SQ.hits = []; }
        lastRoomForSearch = rid;
        var wasFocused = SQ.focused;
        ensureSearchBar();
        if (SQ.q) { runSearch(false); }
        else paintSearchCount();
        if (wasFocused) {
          var inp = el('v384RoomSearchInput');
          if (inp) { try { inp.focus(); var L0 = String(inp.value || '').length; try { inp.setSelectionRange(L0, L0); } catch (eSR) { } } catch (eF) { } }
        }
      } else {
        lastRoomForSearch = '';
      }
    } catch (e6) { }
  }
  function hookAfterRender() {
    try {
      var j = window.jb347Ch3;
      if (j && typeof j.afterRender === 'function' && !j.afterRender.__v384wrap) {
        var orig = j.afterRender;
        var w = function () { var r = orig.apply(this, arguments); try { afterRender384(); } catch (e) { } return r; };
        w.__v384wrap = true;
        j.afterRender = w;
        return true;
      }
    } catch (e0) { }
    return false;
  }
  var tickBusy = false;
  function tick() {
    if (tickBusy) return; tickBusy = true;
    try { if (document.hidden) { tickBusy = false; return; } } catch (eH) { }
    try { hookAfterRender(); } catch (e0) { }
    try {
      var st = ch3State();
      if (st && st.open) {
        removeRequestsTab();
        ensureAddBadge();
        if (st.view === 'tabs') { pruneDeleted(); applyRoomHiddenDom(); }
        if (st.view === 'room' && st.room) {
          if (!el('v384RoomSearch')) { ensureSearchBar(); if (SQ.q) runSearch(false); }
          else if (SQ.q) {
            /* 폴링으로 말풍선이 다시 그려져도 검색 강조 유지 */
            var curOk = SQ.hits[SQ.idx];
            if (!curOk || !curOk.isConnected || !curOk.classList.contains('v384HitCur')) runSearch(false);
          }
        }
        paintStatusUI();
      }
      if (isDialOpen()) setupDialSheet();
    } catch (e1) { }
    tickBusy = false;
  }

  /* =====================================================================
     init
     ===================================================================== */
  function dropRequestsFromSwipe() {
    try {
      var b = window.jb378Beechat;
      if (b && b.SEQ && b.SEQ.length) {
        for (var i = b.SEQ.length - 1; i >= 0; i--) { if (b.SEQ[i] === 'requests') b.SEQ.splice(i, 1); }
      }
    } catch (e) { }
  }
  var inited = false;
  function init() {
    if (inited) return; inited = true;
    try { injectCss(); } catch (e0) { }
    try { dropRequestsFromSwipe(); } catch (e1) { }
    try { captureOrigDialer(); } catch (e2) { }
    try { wireDialerGestures(); } catch (e3) { }
    try { hookAfterRender(); } catch (e4) { }
    try {
      /* 방 안 ⋯ 메뉴 — v366UI.roomMenu 교체 (단체방은 우리 메뉴, 1:1 은 기존 그대로) */
      if (window.jb366UI && typeof window.jb366UI.roomMenu === 'function' && !ORIG_ROOM_MORE) {
        ORIG_ROOM_MORE = window.jb366UI.roomMenu;
        window.jb366UI.roomMenu = roomMoreMenu;
      }
    } catch (e5) { }
    try { document.addEventListener('click', onDocClickCapture, true); } catch (e6) { }
    try {
      document.addEventListener('click', function (ev) {
        try {
          var tg = ev && ev.target; if (!tg || !tg.closest) return;
          if (tg.closest('#v384StatusAutoSw')) { ev.preventDefault(); ev.stopPropagation(); toggleStatusAuto(); return; }
        } catch (eC) { }
      }, false);
    } catch (e7) { }
    try { setInterval(tick, 500); } catch (e8) { }
    try { setTimeout(function () { try { hookAfterRender(); captureOrigDialer(); if (window.jb366UI && !ORIG_ROOM_MORE) { ORIG_ROOM_MORE = window.jb366UI.roomMenu; window.jb366UI.roomMenu = roomMoreMenu; } } catch (e) { } }, 900); } catch (e9) { }
  }

  window.jb384Beechat = {
    version: VERSION, T: T, t: t,
    reqList: reqList, openReqModal: openReqModal, closeReqModal: closeReqModal, isReqModalOpen: isReqModalOpen,
    reqShownSig: function () { return reqShownSig; },
    autoTravelInfo: autoTravelInfo, effectiveStatus: effectiveStatus, customStatus: customStatus,
    autoHidden: autoHidden, setAutoHidden: setAutoHidden, toggleStatusAuto: toggleStatusAuto,
    parseAirportCode: parseAirportCode, formatTravelText: formatTravelText,
    DIAL_TABS: DIAL_TABS, dialTabNow: dialTabNow, dialStep: dialStep,
    openDial: openDialSheet, closeDial: closeDialSheet, isDialOpen: isDialOpen,
    LS_STATUS_AUTO_HIDE: LS_STATUS_AUTO_HIDE, LS_STATUS: LS_STATUS, LS_ROOM_DEL: LS_ROOM_DEL, LS_FLIGHT: LS_FLIGHT,
    afterRender: afterRender384, tick: tick
  };
  window.jb384Rooms = {
    version: VERSION, openRoomMenu: openRoomMenu, roomMoreMenu: roomMoreMenu,
    isGroupRoom: isGroupRoom, isRoomOwner: isRoomOwner,
    isHiddenRoom: isHiddenRoom, markDeleted: markDeleted, markLeft: markLeft, unmarkDeleted: unmarkDeleted,
    delMap: delMap, pruneDeleted: pruneDeleted, applyRoomHiddenDom: applyRoomHiddenDom,
    doRoomLeave: doRoomLeave, doRoomDeleteFromList: doRoomDeleteFromList,
    isMenuOpen: isMenuOpen, closeMenu: closeMenu,
    searchState: searchState, runSearch: runSearch, moveHit: moveHit, clearSearch: clearSearch
  };

  try {
    if (typeof document === 'undefined') { /* 단독 실행 */ }
    else if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  } catch (eI) { }
})();
