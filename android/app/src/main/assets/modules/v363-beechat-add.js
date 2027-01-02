/* =====================================================================
   v363 👥 Bee 친구 추가 — 카톡 스타일 명함·QR 카드 + Bee ID + 밀기·당기기 (modules/v363-beechat-add.js)
     · BeeChat 헤더 👤+ 버튼(친구 추가, 설정 바로 왼쪽) → 새 「Bee 친구 추가」 화면(모달) 열림
       - 헤더 오른쪽 순서: [📲 홈 화면에 추가] · [👤+ 친구 추가] · [⚙️ 설정] (기존 ▦ QR 버튼은 안으로 통합)
     · 상단 2칸 메뉴: ① QR·명함(기본) ② Bee ID
       ① QR·명함 = 내 QR이자 내 명함 (카톡 스타일 크림/노랑 둥근 카드)
          · 가운데 카드: 내 닉네임 + @ID(발급 시) + 내 꿀벌 아바타(오른쪽 위) + 실제 QR(window.jb341.makeMatrix 재사용)
          · 카드 아래 둥근 [공유 / 내보내기] → AndroidNative.shareImage/shareText · navigator.share(카드 PNG+링크) · 복사 폴백
          · 보조 [QR 찍기](v357 스캐너 재사용) · [링크 복사]
          · 같은 탭 아래: [↑ 위로 밀어 보내기] [↓ 아래로 당겨 받기] — 접지 않고 바로 보이는 2버튼 행
            (v347-beechat 의 /ch3/airdrop 호출·60초 대기 폴백 그대로 · 주소창 없으면 로컬 안내 폴백)
          · [디지털 명함 편집] — v358 명함 에디터 열기
       ② Bee ID = v361-beechat-id 의 ID 검색·친구 신청 UI 통합(내 ID 미발급 시 「ID 만들기」 → 프로필 편집)
          · 연락처 자동 매칭 없음
     · 버전 1.0.166 / 366 · 7개 국어 · 라이트/다크 · index.html 무증가(v347-gems 로더가 불러온다)
   ===================================================================== */
(function(){
  'use strict';
  var VERSION = 373;
  var LANGS = ['ko','en','ja','zh','th','vi','es'];
  var CHARS = ['baseball','coffee','surfing','camera','camping','cycling','music'];
  var ASSET_BASE = 'modules/ch3-avatars/';
  try{
    var cs = document.currentScript;
    if(cs && cs.src){ ASSET_BASE = cs.src.replace(/[^\/]*(\?.*)?$/, '') + 'ch3-avatars/'; }
  }catch(e0){}

  function normLang(v){
    var l = String(v || '').toLowerCase().split(/[-_]/)[0];
    if(l === 'kr') l = 'ko';
    if(LANGS.indexOf(l) < 0) return 'ko';
    return l;
  }
  function lang(){
    var l = 'ko';
    try{ l = String((typeof window !== 'undefined' && window.JB_LANG) || (typeof localStorage !== 'undefined' && localStorage.getItem('ui_lang_v1')) || 'ko'); }catch(e){}
    l = normLang(l);
    if(LANGS.indexOf(l) < 0) l = 'en';
    return l;
  }
  function L(row){ return row ? String(row[lang()] || row.en || row.ko || '') : ''; }
  var T = {
    addTitle:{ko:'친구 추가', en:'Add friend', ja:'友だち追加', zh:'添加好友', th:'เพิ่มเพื่อน', vi:'Thêm bạn', es:'Añadir amigo', ru:'Добавить друга'},
    qrTitle:{ko:'내 QR · 명함', en:'My QR · Card', ja:'マイQR・名刺', zh:'我的QR · 名片', th:'QR ของฉัน · นามบัตร', vi:'QR · Danh thiếp của tôi', es:'Mi QR · Tarjeta', ru:'Моя QR · Карта'},
    addAria:{ko:'친구 추가', en:'Add friend', ja:'友だち追加', zh:'添加好友', th:'เพิ่มเพื่อน', vi:'Thêm bạn', es:'Añadir amigo', ru:'Добавить друга'},
    tabQr:{ko:'QR', en:'QR', ja:'QR', zh:'QR', th:'QR', vi:'QR', es:'QR', ru:'QR-код'},
    tabCard:{ko:'명함', en:'Card', ja:'名刺', zh:'名片', th:'นามบัตร', vi:'Danh thiếp', es:'Tarjeta', ru:'Карта'},
    tabId:{ko:'친구 검색', en:'Friend search', ja:'友だち検索', zh:'好友搜索', th:'ค้นหาเพื่อน', vi:'Tìm bạn bè', es:'Buscar amigos', ru:'Поиск друзей'},
    secFindById:{ko:'ID로 찾기', en:'Search by ID', ja:'IDで探す', zh:'按 ID 搜索', th:'ค้นหาด้วย ID', vi:'Tìm bằng ID', es:'Buscar por ID', ru:'Поиск по идентификатору'},
    secFindNear:{ko:'주변 친구 찾기', en:'Find friends nearby', ja:'近くの友だちを探す', zh:'查找附近的好友', th:'ค้นหาเพื่อนใกล้เคียง', vi:'Tìm bạn bè gần đây', es:'Buscar amigos cercanos', ru:'Найдите друзей поблизости'},
    nearEmptyNote:{ko:'상대도 최근 10분 내 체크인해야 떠요', en:'The other person also needs to check in within the last 10 minutes to appear', ja:'相手も最近10分以内にチェックインしないと表示されません', zh:'对方也需要在最近10分钟内签到才会显示', th:'อีกฝ่ายต้องเช็กอินภายใน 10 นาทีล่าสุดจึงจะแสดง', vi:'Người kia cũng cần check-in trong 10 phút gần đây mới hiện ra', es:'La otra persona también debe hacer check-in en los últimos 10 minutos para aparecer', ru:'Чтобы появиться, другому человеку также необходимо зарегистрироваться в течение последних 10 минут.'},
    backAria:{ko:'뒤로', en:'Back', ja:'戻る', zh:'返回', th:'ย้อนกลับ', vi:'Quay lại', es:'Atrás', ru:'Назад'},
    closeAria:{ko:'닫기', en:'Close', ja:'閉じる', zh:'关闭', th:'ปิด', vi:'Đóng', es:'Cerrar', ru:'Закрывать'},
    qrAria:{ko:'내 BeeChat 명함 QR', en:'My BeeChat card QR', ja:'マイBeeChat名刺QR', zh:'我的 BeeChat 名片二维码', th:'QR นามบัตร BeeChat ของฉัน', vi:'QR danh thiếp BeeChat của tôi', es:'QR de mi tarjeta BeeChat', ru:'Моя карта BeeChat QR'},
    qrLogo:{ko:'June bee · BeeChat', en:'June bee · BeeChat', ja:'June bee · BeeChat', zh:'June bee · BeeChat', th:'June bee · BeeChat', vi:'June bee · BeeChat', es:'June bee · BeeChat', ru:'June bee · BeeChat'},
    qrCap:{ko:'친구가 이 QR을 찍으면 내 초대 링크가 열려요', en:'When a friend scans this QR your invite link opens', ja:'友だちがこのQRを読み取ると招待リンクが開きます', zh:'朋友扫描这个二维码就会打开我的邀请链接', th:'เมื่อเพื่อนสแกน QR นี้ ลิงก์เชิญของคุณจะเปิดขึ้น', vi:'Khi bạn bè quét QR này, liên kết mời của bạn sẽ mở', es:'Cuando un amigo escanee este QR se abre tu enlace de invitación', ru:'Когда друг сканирует этот QR-код, откроется ваша ссылка для приглашения.'},
    noIdYet:{ko:'ID 만들기', en:'Create ID', ja:'IDを作る', zh:'创建ID', th:'สร้าง ID', vi:'Tạo ID', es:'Crear ID', ru:'Создать идентификатор'},
    shareBtn:{ko:'공유 / 내보내기', en:'Share / Export', ja:'共有 / 書き出し', zh:'分享 / 导出', th:'แชร์ / ส่งออก', vi:'Chia sẻ / Xuất', es:'Compartir / Exportar', ru:'Поделиться / Экспортировать'},
    qrScanBtn:{ko:'QR 찍기', en:'Scan QR', ja:'QRを読み取る', zh:'扫二维码', th:'สแกน QR', vi:'Quét QR', es:'Escanear QR', ru:'Сканировать QR-код'},
    copyBtn:{ko:'링크 복사', en:'Copy link', ja:'リンクをコピー', zh:'复制链接', th:'คัดลอกลิงก์', vi:'Sao chép liên kết', es:'Copiar enlace', ru:'Копировать ссылку'},
    copied:{ko:'초대 링크를 복사했어요', en:'Invite link copied', ja:'招待リンクをコピーしました', zh:'已复制邀请链接', th:'คัดลอกลิงก์เชิญแล้ว', vi:'Đã sao chép liên kết mời', es:'Enlace de invitación copiado', ru:'Ссылка для приглашения скопирована.'},
    shared:{ko:'공유 창을 열었어요', en:'Share sheet opened', ja:'共有画面を開きました', zh:'已打开分享窗口', th:'เปิดหน้าต่างแชร์แล้ว', vi:'Đã mở bảng chia sẻ', es:'Se abrió el panel de compartir', ru:'Лист обмена открыт'},
    shareText:{ko:'{n}님의 June bee BeeChat 명함이에요 · QR을 찍거나 링크로 친구 추가해 줘!', en:'Here is the June bee BeeChat card from {n} · scan the QR or open the link to add me!', ja:'{n}さんのJune bee BeeChat名刺です · QRを読み取るかリンクから友だち追加してください！', zh:'这是 {n} 的 June bee BeeChat 名片 · 扫码或打开链接加我为好友吧！', th:'นี่คือนามบัตร June bee BeeChat ของ {n} · สแกน QR หรือเปิดลิงก์เพื่อเพิ่มเพื่อน', vi:'Đây là danh thiếp June bee BeeChat của {n} · hãy quét QR hoặc mở liên kết để kết bạn!', es:'Esta es la tarjeta June bee BeeChat de {n} · ¡escanea el QR o abre el enlace para agregarme!', ru:'Вот открытка BeeChat June Bee от {n} · отсканируйте QR или откройте ссылку, чтобы добавить меня!'},
    cardEdit:{ko:'디지털 명함 편집', en:'Edit digital card', ja:'デジタル名刺を編集', zh:'编辑数字名片', th:'แก้ไขนามบัตรดิจิทัล', vi:'Sửa danh thiếp số', es:'Editar tarjeta digital', ru:'Редактировать цифровую карту'},
    profileEdit:{ko:'프로필 편집', en:'Edit profile', ja:'プロフィール編集', zh:'编辑个人资料', th:'แก้ไขโปรไฟล์', vi:'Sửa hồ sơ', es:'Editar perfil', ru:'Редактировать профиль'},
    statusPh:{ko:'상태 메시지 없음', en:'No status message', ja:'ステータスメッセージなし', zh:'没有状态消息', th:'ไม่มีข้อความสถานะ', vi:'Chưa có trạng thái', es:'Sin mensaje de estado', ru:'Нет сообщения о состоянии'},
    myId:{ko:'내 Bee ID', en:'My Bee ID', ja:'マイBee ID', zh:'我的 Bee ID', th:'Bee ID ของฉัน', vi:'Bee ID của tôi', es:'Mi Bee ID', ru:'Мой пчелиный идентификатор'},
    makeId:{ko:'ID 만들기', en:'Create ID', ja:'IDを作る', zh:'创建ID', th:'สร้าง ID', vi:'Tạo ID', es:'Crear ID', ru:'Создать идентификатор'},
    idHint:{ko:'친구가 내 ID(@)를 검색해 친구 신청을 보낼 수 있어요', en:'Friends can search your ID (@) and send you a friend request', ja:'友だちがあなたのID（@）を検索して友だち申請を送れます', zh:'好友可以搜索你的 ID（@）并发送好友申请', th:'เพื่อนสามารถค้นหา ID (@) ของคุณและส่งคำขอเป็นเพื่อนได้', vi:'Bạn bè có thể tìm ID (@) của bạn và gửi lời mời kết bạn', es:'Tus amigos pueden buscar tu ID (@) y enviarte una solicitud', ru:'Друзья могут найти ваш идентификатор (@) и отправить вам запрос на добавление в друзья.'},
    searchPh:{ko:'@ID 또는 닉네임으로 검색', en:'Search by @ID or nickname', ja:'@ID またはニックネームで検索', zh:'按 @ID 或昵称搜索', th:'ค้นหาด้วย @ID หรือชื่อเล่น', vi:'Tìm theo @ID hoặc biệt danh', es:'Buscar por @ID o apodo', ru:'Поиск по @ID или нику'},
    searchBtn:{ko:'검색', en:'Search', ja:'検索', zh:'搜索', th:'ค้นหา', vi:'Tìm', es:'Buscar', ru:'Поиск'},
    searchAria:{ko:'Bee ID로 친구 검색', en:'Search friends by Bee ID', ja:'Bee IDで友だち検索', zh:'用 Bee ID 搜索好友', th:'ค้นหาเพื่อนด้วย Bee ID', vi:'Tìm bạn bè bằng Bee ID', es:'Buscar amigos por Bee ID', ru:'Поиск друзей по Bee ID'},
    resultNone:{ko:'검색 결과가 없어요', en:'No results found', ja:'検索結果がありません', zh:'没有搜索结果', th:'ไม่พบผลลัพธ์', vi:'Không tìm thấy kết quả', es:'Sin resultados', ru:'Результаты не найдены'},
    searchLocalNote:{ko:'서버 검색 준비 중 · 기기 목록에서 찾았어요', en:'Server search is not ready · searched the device list', ja:'サーバー検索は準備中 · 端末のリストから探しました', zh:'服务器搜索准备中 · 已从设备列表查找', th:'การค้นหาบนเซิร์ฟเวอร์ยังไม่พร้อม · ค้นจากรายการในเครื่อง', vi:'Máy chủ tìm kiếm chưa sẵn sàng · đã tìm trong danh sách trên thiết bị', es:'La búsqueda en servidor aún no está lista · se buscó en la lista del dispositivo', ru:'Поиск сервера не готов · поиск по списку устройств'},
    addFriend:{ko:'친구 신청', en:'Add friend', ja:'友だち申請', zh:'加好友', th:'เพิ่มเพื่อน', vi:'Kết bạn', es:'Añadir amigo', ru:'Добавить друга'},
    requested:{ko:'신청함', en:'Requested', ja:'申請済み', zh:'已申请', th:'ส่งคำขอแล้ว', vi:'Đã gửi', es:'Solicitado', ru:'Запрошено'},
    isFriend:{ko:'친구', en:'Friend', ja:'友だち', zh:'好友', th:'เพื่อน', vi:'Bạn bè', es:'Amigo', ru:'Друг'},
    searching:{ko:'찾는 중…', en:'Searching…', ja:'検索中…', zh:'搜索中…', th:'กำลังค้นหา…', vi:'Đang tìm…', es:'Buscando…', ru:'Идет поиск…'},
    noMatchHint:{ko:'없는 ID는 검색 결과에 나오지 않아요', en:'Unknown IDs do not show up in the results', ja:'存在しないIDは検索結果に出ません', zh:'不存在的 ID 不会出现在搜索结果里', th:'ID ที่ไม่มีจะไม่แสดงในผลการค้นหา', vi:'ID không tồn tại sẽ không hiện trong kết quả', es:'Un ID que no existe no aparece en los resultados', ru:'Неизвестные идентификаторы не отображаются в результатах.'}
  };
  function t(k, vars){
    var s = L(T[k] || {}) || k;
    if(vars){ for(var x in vars){ if(Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); } }
    return s;
  }
  function esc(s){ return String(s == null ? '' : s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
  function el(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function qs(s){ try{ return document.querySelector(s); }catch(e){ return null; } }
  function ch3state(){ try{ return (window.JB_CH3_MESSENGER && window.JB_CH3_MESSENGER.getState) ? window.JB_CH3_MESSENGER.getState() : null; }catch(e){ return null; } }
  function toast(msg){
    try{
      var te = el('ch3Toast');
      if(te){
        te.textContent = String(msg);
        te.classList.add('show');
        try{ clearTimeout(window.__v363ToastT); }catch(e0){}
        window.__v363ToastT = setTimeout(function(){ try{ te.classList.remove('show'); }catch(e1){} }, 2400);
        return;
      }
    }catch(e2){}
    try{ if(window.v215Toast) window.v215Toast(msg); return; }catch(e3){}
    try{ if(window.v234Toast) window.v234Toast(msg); return; }catch(e4){}
    try{ if(window.toast) window.toast(msg); }catch(e5){}
  }

  /* ---------- 상태 ---------- */
  var ST = { open:false, tab:'qr', q:'', busy:false, poll:0 };

  /* v367 (#26 후속): QR·명함 화면의 국적 · 상태 메시지 한 줄 */
  function profileMetaText(){
    try{
      var st = ch3state(); var pr = (st && st.profile) || {};
      var cc = String(pr.country || '').trim().toUpperCase();
      var country = '';
      if(/^[A-Z]{2}$/.test(cc)){
        var flag = '';
        try{ flag = String.fromCodePoint(0x1F1E6 + cc.charCodeAt(0) - 65, 0x1F1E6 + cc.charCodeAt(1) - 65) + ' '; }catch(eF){ flag = ''; }
        country = flag + cc;
      }
      var status = '';
      try{ status = String(localStorage.getItem('jb366_status_v1') || '').trim(); }catch(eS){}
      var parts = [];
      if(country) parts.push(country);
      parts.push(status || t('statusPh'));
      return parts.join(' · ');
    }catch(e){ return ''; }
  }

  /* ---------- 내 카드 정보 ---------- */
  function cardInfo(){
    var st = ch3state();
    var pr = (st && st.profile) || {};
    var name = String(pr.nickname || '').trim() || 'Bee';
    var av = pr.avatar || {};
    var ch = av.character || 'baseball';
    if(CHARS.indexOf(ch) < 0) ch = 'baseball';
    var handle = '';
    try{ handle = (window.jb361Ch3 && window.jb361Ch3.getMyHandle) ? String(window.jb361Ch3.getMyHandle() || '') : ''; }catch(e0){}
    var code = '', link = '';
    try{ if(window.jb347Ch3 && window.jb347Ch3.inviteCode){ code = String(window.jb347Ch3.inviteCode() || ''); link = String(window.jb347Ch3.inviteLink(code) || ''); } }catch(e1){}
    if(!link){ link = 'https://june-bee.pages.dev/?invite=' + encodeURIComponent(code || ''); }
    return { name:name, handle:handle, char:ch, avatarSrc:ASSET_BASE + 'avatar-' + ch + '.webp', code:code, link:link };
  }

  /* ---------- CSS ---------- */
  function injectCss(){
    try{
      if(el('v363AddCss')) return;
      var st = document.createElement('style'); st.id = 'v363AddCss';
      st.textContent =
        '#ch3App #ch3AddFriendBtn{display:inline-flex;align-items:center;justify-content:center}' +
        '#ch3App #ch3AddFriendBtn .ch3-ico{width:20px;height:20px}' +
        '#v363Add{position:fixed;inset:0;z-index:99990;display:flex;align-items:center;justify-content:center;padding:10px;box-sizing:border-box;background:rgba(10,12,16,.56);font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif}' +
        '#v363Add[hidden]{display:none !important}' +
        '#v363AddCard{width:100%;max-width:440px;height:94dvh;max-height:780px;display:flex;flex-direction:column;overflow:hidden;border-radius:22px;box-shadow:0 18px 60px rgba(0,0,0,.4);background:var(--v363-bg,#F2F3F5);color:var(--v363-text,#111318);--v363-bg:#F2F3F5;--v363-surf:#FFFFFF;--v363-surf2:#F6F7F9;--v363-text:#111318;--v363-sub:#474E5C;--v363-mute:#6E7686;--v363-line:#E1E4EA;--v363-line2:#CFD3DB}' +
        'html[data-theme="dark"] #v363AddCard{--v363-bg:#14161C;--v363-surf:#1D212A;--v363-surf2:#232833;--v363-text:#F2F4F8;--v363-sub:#BAC2CF;--v363-mute:#8C95A6;--v363-line:#2A2F3A;--v363-line2:#3B4354}' +
        '#v363AddCard *{box-sizing:border-box;-webkit-tap-highlight-color:transparent}' +
        '.v363-head{flex:none;display:flex;align-items:center;gap:6px;padding:9px 10px 8px;background:var(--v363-surf,#fff);border-bottom:1px solid var(--v363-line,#E1E4EA)}' +
        '.v363-hbtn{flex:none;width:36px;height:36px;border-radius:50%;border:1.5px solid var(--v363-line2,#CFD3DB);background:var(--v363-surf2,#F6F7F9);color:var(--v363-text,#111318);font-family:inherit;font-size:15px;font-weight:900;line-height:1;display:flex;align-items:center;justify-content:center;cursor:pointer;padding:0}' +
        '#v363AddTitle{flex:1;min-width:0;margin:0;font-size:16.5px;font-weight:900;letter-spacing:-.2px;line-height:1.25;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '.v363-tabs{flex:none;display:flex;gap:8px;padding:10px 12px 6px;background:var(--v363-bg,#F2F3F5)}' +
        '.v363-tab{flex:1 1 0;min-width:0;min-height:42px;padding:6px 8px;border-radius:14px;border:1.5px solid var(--v363-line2,#CFD3DB);background:var(--v363-surf,#fff);color:var(--v363-sub,#474E5C);font-family:inherit;font-size:13px;font-weight:900;line-height:1.2;cursor:pointer;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '.v363-tab.on{background:#FFD43B;border-color:#2B2110;color:#171200;box-shadow:0 1.5px 0 #2B2110}' +
        '.v363-tabs[hidden]{display:none !important}' +
        '.v363-cardpane{display:block;margin:6px 0 0}' +
        'html[data-theme="dark"] .v363-tab.on{border-color:#C9A300;color:#171200;box-shadow:0 1.5px 0 #C9A300}' +
        '.v363-body{flex:1 1 auto;min-height:0;overflow-y:auto;-webkit-overflow-scrolling:touch;padding:6px 12px 16px;overscroll-behavior:contain}' +
        '.v363-pane{display:block}' +
        /* ① QR·명함 카드 */
        '.v363-qrcard{position:relative;margin:6px auto 12px;width:100%;max-width:320px;padding:16px 16px 14px;border-radius:26px;background:linear-gradient(160deg,#FFF8DD 0%,#FFEB99 52%,#FFD95A 100%);border:1.5px solid #E6C55C;box-shadow:0 10px 26px rgba(120,84,10,.22);color:#2B2110;text-align:center}' +
        '.v363-qrtop{display:flex;align-items:flex-start;justify-content:space-between;gap:8px}' +
        '.v363-qrlogo{font-size:11px;font-weight:900;color:#7A5B10;letter-spacing:.1px;padding-top:4px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;text-align:left}' +
        '.v363-qrav{display:block;flex:none;width:62px;height:62px;border-radius:50%;border:2px solid #fff;background:#FFF1B8;box-shadow:0 3px 8px rgba(120,84,10,.25);object-fit:cover}' +
        '#v363QrName{display:block;margin:2px 0 2px;font-size:22px;font-weight:900;line-height:1.2;word-break:break-word;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
        '.v363-qrid{display:inline-block;margin:0 0 10px;padding:2px 10px;border-radius:999px;background:rgba(43,33,16,.08);font-family:ui-monospace,Menlo,Consolas,monospace;font-size:12.5px;font-weight:900;color:#5A430B;max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
        'button.v363-qrid{cursor:pointer;border:1.5px dashed #B08A1E;background:rgba(255,255,255,.55);font-family:inherit;font-size:11.5px}' +
        '.v363-qrframe{display:block;width:max-content;max-width:100%;margin:0 auto;padding:8px;border-radius:18px;background:#FFFDF4;box-shadow:0 0 0 1.5px #EAD7A0,0 6px 16px rgba(120,84,10,.18);line-height:0}' +
        '#v363QrCanvas{display:block;width:min(213px,55vw);height:auto;border-radius:12px}' +
        '.v363-qrcap{display:block;margin:10px auto 0;max-width:250px;font-size:11px;font-weight:800;color:#6B4A12;line-height:1.38;word-break:keep-all}' +
        '.v363-share{display:block;width:100%;max-width:320px;margin:0 auto 8px;min-height:46px;padding:8px 14px;border-radius:999px;border:1.5px solid #2B2110;background:#FFD43B;color:#171200;font-family:inherit;font-size:13.5px;font-weight:900;line-height:1.2;cursor:pointer;box-shadow:0 2px 0 #2B2110}' +
        '.v363-share:active{transform:translateY(1px)}' +
        '.v363-subacts{display:flex;gap:8px;width:100%;max-width:320px;margin:0 auto 10px}' +
        '.v363-subbtn{flex:1 1 0;min-width:0;min-height:40px;padding:6px 8px;border-radius:999px;border:1.5px solid var(--v363-line2,#CFD3DB);background:var(--v363-surf,#fff);color:var(--v363-text,#111318);font-family:inherit;font-size:12px;font-weight:900;line-height:1.2;cursor:pointer;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        /* 밀기·당기기 (v347 카드가 친구 추가 안으로 이동) */
        '.v363-airhost{width:100%;max-width:320px;margin:0 auto 10px}' +
        '.v363-qrmeta{margin:0 0 8px;font-size:11.5px;font-weight:800;color:#5A430B;line-height:1.35;word-break:keep-all}' +
        '.v363-cardhost{width:100%;max-width:320px;margin:0 auto 10px}' +
        '.v363-airhost .v347air{margin:0;touch-action:pan-x}' +
        '.v363-airhost .v347air b{font-size:12px}' +
        '.v363-airhost .v347air[data-v363-compact="1"] .v347airChev{display:none !important}' +
        'html[data-theme="dark"] #v363Add .v347air{border-color:#3B4354;background:#1D212A;color:#F2F4F8}' +
        'html[data-theme="dark"] #v363Add .v347air p{color:#BAC2CF}' +
        'html[data-theme="dark"] #v363Add .v347airBtns button{background:#262B36;border-color:#3B4354;color:#F2F4F8}' +
        'html[data-theme="dark"] #v363Add .v347airHint{color:#8C95A6}' +
        '.v363-cardedit{display:block;width:100%;max-width:320px;margin:0 auto;min-height:42px;padding:7px 12px;border-radius:14px;border:1.5px dashed var(--v363-line2,#CFD3DB);background:transparent;color:var(--v363-sub,#474E5C);font-family:inherit;font-size:12px;font-weight:900;line-height:1.25;cursor:pointer}' +
        /* ② Bee ID 탭 */
        '.v363-idmy{display:flex;align-items:center;gap:8px;flex-wrap:wrap;padding:11px 12px;border-radius:16px;border:1.5px solid var(--v363-line,#E1E4EA);background:var(--v363-surf,#fff);margin:6px 0 10px}' +
        '.v363-idmylab{font-size:11.5px;font-weight:900;color:var(--v363-sub,#474E5C);white-space:nowrap}' +
        '#v363IdMine{display:inline-flex;align-items:center;min-height:30px;max-width:100%;padding:3px 11px;border-radius:999px;border:1.5px solid var(--v363-line2,#CFD3DB);background:var(--v363-surf2,#F6F7F9);color:var(--v363-text,#111318);font-family:ui-monospace,Menlo,Consolas,monospace;font-size:12.5px;font-weight:900;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
        '#v363IdMine.v363none{font-family:inherit;border-style:dashed;cursor:pointer;background:#FFD43B;border-color:#2B2110;color:#171200}' +
        '#v363IdHint{margin:0 2px 10px;font-size:10.5px;font-weight:700;line-height:1.4;color:var(--v363-mute,#6E7686);word-break:keep-all}' +
        '.v363-idrow{display:flex;align-items:center;gap:6px}' +
        '#v363IdInput{flex:1 1 auto;min-width:0;height:42px;border-radius:13px;border:1.5px solid var(--v363-line2,#CFD3DB);padding:0 12px;font-family:inherit;font-size:13px;font-weight:700;background:var(--v363-surf,#fff);color:var(--v363-text,#111318);outline:none}' +
        '#v363IdInput::placeholder{color:var(--v363-mute,#6E7686);font-weight:700}' +
        '#v363IdSearchBtn{flex:0 0 auto;min-width:60px;height:42px;padding:0 13px;border-radius:13px;border:1.5px solid #2B2110;background:#FFD43B;color:#171200;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer}' +
        '#v363IdNote{margin:7px 2px 0;font-size:10.5px;font-weight:700;line-height:1.35;color:var(--v363-sub,#474E5C)}' +
        '#v363IdNote[hidden]{display:none !important}' +
        '#v363IdResults{display:flex;flex-direction:column;gap:7px;margin-top:8px}' +
        '.v363-idcard{display:flex;align-items:center;gap:8px;padding:9px 10px;border-radius:14px;border:1.5px solid var(--v363-line,#E1E4EA);background:var(--v363-surf,#fff)}' +
        '.v363-idav{flex:0 0 auto;width:42px;height:42px;border-radius:50%;overflow:hidden;display:flex;align-items:center;justify-content:center;background:var(--v363-surf2,#F6F7F9);font-size:15px;font-weight:900}' +
        '.v363-idav img{width:100%;height:100%;object-fit:cover;display:block}' +
        '.v363-idmid{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;gap:2px}' +
        '.v363-idnick{font-size:13px;font-weight:900;line-height:1.2;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
        '.v363-idsub{display:flex;align-items:center;gap:4px;min-width:0;font-size:11px;font-weight:800;color:var(--v363-sub,#474E5C)}' +
        '.v363-idhandle{font-family:ui-monospace,Menlo,Consolas,monospace;font-weight:800;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
        '.v363-idadd{flex:0 0 auto;min-height:34px;padding:5px 11px;border-radius:999px;border:1.5px solid #2B2110;background:#FFD43B;color:#171200;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer;white-space:nowrap}' +
        '.v363-idadd[disabled]{background:var(--v363-surf2,#F6F7F9);border-color:var(--v363-line2,#CFD3DB);color:var(--v363-sub,#474E5C);cursor:default}' +
        '.v363-idempty{padding:10px 2px;font-size:11.5px;font-weight:700;color:var(--v363-sub,#474E5C);text-align:center;line-height:1.4}' +
        /* v369: 친구 검색 탭 2섹션 — ID로 찾기 · 주변 친구 찾기 */
        '.v363-sec{display:block}' +
        '.v363-secnear{margin:16px 0 0;padding:12px 12px 13px;border-radius:16px;border:1.5px dashed var(--v363-line2,#CFD3DB);background:var(--v363-surf,#fff)}' +
        '.v363-secttl{margin:8px 2px 8px;font-size:13px;font-weight:900;letter-spacing:-.2px;color:var(--v363-text,#111318)}' +
        '.v363-nearnote{margin:0;font-size:11.5px;font-weight:700;line-height:1.45;color:var(--v363-sub,#474E5C);word-break:keep-all}',
        '@media (max-width:360px){#v363Add{padding:6px}.v363-body{padding:4px 10px 14px}.v363-qrcard{padding:14px 12px 12px}#v363QrCanvas{width:min(190px,52vw)}.v363-tab{font-size:12.5px}}' +
        '@media (max-height:640px){#v363AddCard{height:96dvh}}';
      (document.head || document.documentElement).appendChild(st);
    }catch(e){}
  }

  /* ---------- QR 그리기 (v341 makeMatrix 재사용 — v357 덮어쓰기 수정 보존) ---------- */
  function drawQrTo(cv, text, bg, fg, qz){
    try{
      var mk = (window.jb341 && typeof window.jb341.makeMatrix === 'function') ? window.jb341.makeMatrix(text, 'M') : null;
      if(!mk) return false;
      var ctx = cv.getContext ? cv.getContext('2d') : null; if(!ctx) return false;
      var n = mk.n, quiet = (qz == null ? 3 : qz), total = n + quiet * 2, S = Number(cv.width) || 520;
      var cell = Math.floor(S / total), off = Math.floor((S - cell * total) / 2);
      ctx.fillStyle = bg || '#FFFDF4'; ctx.fillRect(0, 0, S, S);
      ctx.fillStyle = fg || '#2B2110';
      for(var r = 0; r < n; r++){
        var row = mk.rows[r];
        for(var c = 0; c < n; c++){ if(row.charAt(c) === '1') ctx.fillRect(off + (c + quiet) * cell, off + (r + quiet) * cell, cell, cell); }
      }
      return true;
    }catch(e){ return false; }
  }
  function paintQr(){
    try{
      var cv = el('v363QrCanvas'); if(!cv) return false;
      var info = cardInfo();
      var ok = drawQrTo(cv, info.link, '#FFFDF4', '#2B2110', 3);
      if(!ok && cv.getContext){
        try{ var ctx = cv.getContext('2d'), S = Number(cv.width) || 520; ctx.fillStyle = '#FFFDF4'; ctx.fillRect(0, 0, S, S); ctx.fillStyle = '#2B2110'; ctx.font = '900 30px sans-serif'; ctx.textAlign = 'center'; ctx.fillText('▦ ' + info.code, S / 2, S / 2); }catch(eD){}
      }
      try{ cv.setAttribute('data-v363-qr', ok ? '1' : '0'); }catch(eA){}
      return ok;
    }catch(e){ return false; }
  }
  /* 공유용 카드 PNG (글자·QR만 그린다 — 이미지 없이 file:// 에서도 toDataURL 안전) */
  function renderCardPng(){
    try{
      var info = cardInfo();
      var W = 900, H = 1180;
      var cv = document.createElement('canvas'); cv.width = W; cv.height = H;
      var ctx = cv.getContext('2d'); if(!ctx) return '';
      var g = ctx.createLinearGradient(0, 0, W, H);
      g.addColorStop(0, '#FFF8DD'); g.addColorStop(0.52, '#FFEB99'); g.addColorStop(1, '#FFD95A');
      ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
      ctx.strokeStyle = '#E6C55C'; ctx.lineWidth = 14; ctx.strokeRect(7, 7, W - 14, H - 14);
      ctx.textAlign = 'center'; ctx.fillStyle = '#7A5B10'; ctx.font = '900 34px -apple-system, Roboto, sans-serif';
      ctx.fillText('June bee · BeeChat', W / 2, 100);
      ctx.fillStyle = '#2B2110'; ctx.font = '900 78px -apple-system, Roboto, sans-serif';
      ctx.fillText(info.name, W / 2, 210);
      if(info.handle){
        ctx.fillStyle = '#5A430B'; ctx.font = '900 42px monospace';
        ctx.fillText('@' + info.handle, W / 2, 278);
      }
      var QS = 560, qx = (W - QS) / 2, qy = 340;
      ctx.fillStyle = '#FFFDF4';
      ctx.fillRect(qx - 18, qy - 18, QS + 36, QS + 36);
      ctx.strokeStyle = '#EAD7A0'; ctx.lineWidth = 4; ctx.strokeRect(qx - 18, qy - 18, QS + 36, QS + 36);
      try{
        var mk = (window.jb341 && typeof window.jb341.makeMatrix === 'function') ? window.jb341.makeMatrix(info.link, 'M') : null;
        if(mk){
          var n = mk.n, quiet = 3, total = n + quiet * 2, cell = Math.floor(QS / total), off = qx + Math.floor((QS - cell * total) / 2), offy = qy + Math.floor((QS - cell * total) / 2);
          ctx.fillStyle = '#2B2110';
          for(var r = 0; r < n; r++){ var row = mk.rows[r]; for(var c = 0; c < n; c++){ if(row.charAt(c) === '1') ctx.fillRect(off + (c + quiet) * cell, offy + (r + quiet) * cell, cell, cell); } }
        }
      }catch(eQ){}
      ctx.fillStyle = '#6B4A12'; ctx.font = '800 32px -apple-system, Roboto, sans-serif';
      var cap = t('qrCap');
      ctx.fillText(cap.length > 42 ? cap.slice(0, 42) + '…' : cap, W / 2, H - 108);
      ctx.fillStyle = '#7A5B10'; ctx.font = '700 26px monospace';
      ctx.fillText('june-bee.pages.dev', W / 2, H - 56);
      return cv.toDataURL('image/png');
    }catch(e){ return ''; }
  }

  /* ---------- 복사 / 공유 ---------- */
  function copyText(s){
    var txt = String(s == null ? '' : s);
    try{ if(navigator.clipboard && navigator.clipboard.writeText){ navigator.clipboard.writeText(txt); return true; } }catch(e0){}
    try{ var A = window.AndroidNative; if(A && typeof A.copyText === 'function'){ if(A.copyText(txt)) return true; } }catch(e1){}
    try{
      var ta = document.createElement('textarea'); ta.value = txt; ta.setAttribute('readonly', '');
      ta.style.position = 'fixed'; ta.style.left = '-9999px'; ta.style.top = '0';
      (document.body || document.documentElement).appendChild(ta);
      try{ ta.focus(); ta.select(); }catch(eS){}
      var ok = false; try{ ok = document.execCommand('copy'); }catch(eC){}
      try{ if(ta.parentNode) ta.parentNode.removeChild(ta); }catch(eR){}
      return ok;
    }catch(e2){ return false; }
  }
  function copyLink(){
    try{
      var info = cardInfo();
      copyText(info.link);
      toast(t('copied'));
      return info.link;
    }catch(e){ return ''; }
  }
  function shareCard(){
    try{
      var info = cardInfo();
      var text = t('shareText', { n: info.name }) + ' ' + info.link;
      var png = '';
      try{ png = renderCardPng(); }catch(eP){ png = ''; }
      /* ① Android 네이티브: 텍스트 공유가 있으면 먼저 */
      try{
        var A = window.AndroidNative;
        if(A && typeof A.shareText === 'function'){
          var r0 = String(A.shareText(text) || '');
          if(r0 === 'ok' || r0 === 'success'){ toast(t('shared')); return 'native-text'; }
        }
      }catch(e0){}
      /* ② Android 네이티브: 카드 PNG + 링크 (shareImage) */
      try{
        var A1 = window.AndroidNative;
        if(A1 && typeof A1.shareImage === 'function' && png){
          var r1 = String(A1.shareImage(png, text) || '');
          if(r1 === 'ok'){ toast(t('shared')); return 'native-image'; }
        }
      }catch(e1){}
      /* ③ 웹 공유 시트: 카드 PNG 파일 + 링크(가능하면) → 텍스트·링크 */
      try{
        if(navigator && typeof navigator.share === 'function'){
          if(png && typeof File === 'function' && typeof navigator.canShare === 'function'){
            try{
              var bin = atob(png.split(',')[1]), arr = new Uint8Array(bin.length);
              for(var i = 0; i < bin.length; i++) arr[i] = bin.charCodeAt(i);
              var file = new File([arr], 'june-bee-card.png', { type:'image/png' });
              if(navigator.canShare({ files:[file] })){
                var pr = navigator.share({ files:[file], title:'June bee BeeChat', text:text });
                if(pr && pr.catch) pr.catch(function(){});
                toast(t('shared'));
                return 'web-file';
              }
            }catch(eF){}
          }
          var pr2 = navigator.share({ title:'June bee BeeChat', text:text, url:info.link });
          if(pr2 && pr2.catch) pr2.catch(function(){});
          toast(t('shared'));
          return 'web-text';
        }
      }catch(e2){}
      /* ④ 폴백: 링크 복사 */
      copyText(text);
      toast(t('copied'));
      return 'copy';
    }catch(e){ return ''; }
  }
  function scanQr(){
    try{
      if(window.jb347Ch3 && typeof window.jb347Ch3.scanInviteQr === 'function'){
        var prev = '';
        try{ prev = String(localStorage.getItem('jb347_pending_invite') || ''); }catch(e0){}
        var ok = window.jb347Ch3.scanInviteQr();
        if(ok){
          /* 스캔 성공으로 초대 코드가 저장되면 새 모달을 닫아 친구 탭의 초대 배너가 보이게 한다 */
          var n = 0;
          var tmr = setInterval(function(){
            n++;
            var now = '';
            try{ now = String(localStorage.getItem('jb347_pending_invite') || ''); }catch(e1){}
            if(now && (now !== prev || el('v347InviteBanner'))){ try{ clearInterval(tmr); }catch(eC){} closeModal(); return; }
            if(n > 450){ try{ clearInterval(tmr); }catch(eC2){} }
          }, 200);
        }
        return ok;
      }
    }catch(e){}
    return false;
  }

  /* ---------- 탭 ① QR·명함 ---------- */
  function qrPaneHtml(){
    var info = cardInfo();
    var idPart = info.handle
      ? '<span class="v363-qrid" id="v363QrId">@' + esc(info.handle) + '</span>'
      : '<button type="button" class="v363-qrid" id="v363QrId" data-v363-makeid="1">' + esc(t('noIdYet')) + '</button>';
    return '<section class="v363-pane" id="v363PaneQr" role="tabpanel" aria-labelledby="v363TabQr" data-v363-pane="qr">' +
      '<div class="v363-qrcard" id="v363QrCard" data-v363-card="1">' +
        '<div class="v363-qrtop"><span class="v363-qrlogo">' + esc(t('qrLogo')) + '</span>' +
          '<img class="v363-qrav" id="v363QrAvatar" src="' + esc(info.avatarSrc) + '" alt="" draggable="false"></div>' +
        '<b id="v363QrName">' + esc(info.name) + '</b>' +
        idPart +
        /* v367 (#26 후속): 국적 · 상태 메시지 한 줄 */
        '<div class="v363-qrmeta" id="v363QrMeta">' + esc(profileMetaText()) + '</div>' +
        '<div class="v363-qrframe"><canvas id="v363QrCanvas" width="520" height="520" aria-label="' + esc(t('qrAria')) + '"></canvas></div>' +
        '<span class="v363-qrcap" id="v363QrCap">' + esc(t('qrCap')) + '</span>' +
      '</div>' +
      '<button type="button" class="v363-share" id="v363ShareBtn">' + esc(t('shareBtn')) + '</button>' +
      '<div class="v363-subacts">' +
        /* v367 (#26 후속): 프로필 편집 버튼 */
        '<button type="button" class="v363-subbtn" id="v363ProfileEditBtn">' + esc(t('profileEdit')) + '</button>' +
        '<button type="button" class="v363-subbtn" id="v363QrScanBtn">' + esc(t('qrScanBtn')) + '</button>' +
        '<button type="button" class="v363-subbtn" id="v363CopyBtn">' + esc(t('copyBtn')) + '</button>' +
      '</div>' +
      '<div class="v363-airhost" id="v363AirHost"></div>' +
    '</section>';
  }

  /* ---------- 탭 ② 명함 (v372: QR·명함 → [QR] | [명함] 분리 · 디지털 내 명함 카드 정상 렌더링) ---------- */
  function cardPaneHtml(){
    return '<section class="v363-pane v363-cardpane" id="v363PaneCard" role="tabpanel" aria-labelledby="v363TabCard" data-v363-pane="card">' +
      '<div class="v363-cardhost" id="v363CardHost"></div>' +
      '<button type="button" class="v363-cardedit" id="v363CardEdit">' + esc(t('cardEdit')) + '</button>' +
    '</section>';
  }

  /* ---------- 탭 ② Bee ID (v361 검색·신청 통합) ---------- */
  function idPaneHtml(){
    var h = '';
    try{ h = (window.jb361Ch3 && window.jb361Ch3.getMyHandle) ? String(window.jb361Ch3.getMyHandle() || '') : ''; }catch(e0){}
    var mine = h
      ? '<span id="v363IdMine" data-v363-myid="1">@' + esc(h) + '</span>'
      : '<button type="button" id="v363IdMine" class="v363none">' + esc(t('makeId')) + '</button>';
    return '<section class="v363-pane" id="v363PaneId" role="tabpanel" aria-labelledby="v363TabId" data-v363-pane="id">' +
      /* v369: 두 섹션 — ① ID로 찾기(내 ID 칩·검색·결과) ② 주변 친구 찾기(v372: 「준비 중」 문구 제거 · 빈 결과 「상대도 최근 10분 내 체크인해야 떠요」 안내 · v373에서 주석 현행화) */
      '<div class="v363-sec" id="v363SecId">' +
        '<h3 class="v363-secttl" id="v363SecIdTtl">' + esc(t('secFindById')) + '</h3>' +
        '<div class="v363-idmy"><span class="v363-idmylab">' + esc(t('myId')) + '</span>' + mine + '</div>' +
        '<p id="v363IdHint">' + esc(t('idHint')) + '</p>' +
        '<div class="v363-idrow">' +
          '<input id="v363IdInput" type="search" inputmode="search" autocomplete="off" autocapitalize="off" spellcheck="false" maxlength="24" value="' + esc(ST.q || '') + '" placeholder="' + esc(t('searchPh')) + '" aria-label="' + esc(t('searchAria')) + '">' +
          '<button type="button" id="v363IdSearchBtn">' + esc(t('searchBtn')) + '</button>' +
        '</div>' +
        '<div id="v363IdNote" hidden></div>' +
        '<div id="v363IdResults"></div>' +
      '</div>' +
      '<div class="v363-sec v363-secnear" id="v363SecNear">' +
        '<h3 class="v363-secttl" id="v363SecNearTtl">' + esc(t('secFindNear')) + '</h3>' +
        '<p class="v363-nearnote" id="v363NearNote" hidden></p>' +
      '</div>' +
    '</section>';
  }
  function isFriendUid(uid){
    try{ var st = ch3state(); var fr = (st && st.friends) || []; for(var i = 0; i < fr.length; i++){ if(fr[i] && fr[i].userId === uid) return true; } }catch(e){}
    return false;
  }
  function isRequestedUid(uid){
    try{ var st = ch3state(); if(st && st.requested && st.requested[uid]) return true; }catch(e0){}
    /* v368: 세션이 있으면 서버 기준 — 기기에 남은 옛 실패 기록은 무시(jb361-beechat-id 와 같은 규칙) */
    try{ if(window.JB_CH3_SESSION || localStorage.getItem('jb_ch3_session') || localStorage.getItem('jb_ch3_session_v1')) return false; }catch(eS){}
    try{
      var ls = window.jb361Ch3 && window.jb361Ch3.LS ? window.jb361Ch3.LS.REQ : 'jb361_friend_req_v1';
      var o = JSON.parse(localStorage.getItem(ls) || 'null');
      return !!(o && typeof o === 'object' && o[String(uid)]);
    }catch(e1){ return false; }
  }
  function flagOf(cc){
    var c = String(cc || '').toUpperCase();
    if(!/^[A-Z]{2}$/.test(c)) return '🌏';
    try{ return String.fromCodePoint(0x1F1E6 + c.charCodeAt(0) - 65, 0x1F1E6 + c.charCodeAt(1) - 65); }catch(e){ return '🌏'; }
  }
  function idCardHtml(p){
    var av = p && p.avatar;
    var avHtml;
    if(av && av.type === 'photo' && av.fileId){
      avHtml = '<span class="v363-idav">' + esc(String(p.nickname || '?').slice(0, 1).toUpperCase()) + '</span>';
    } else {
      var ch = (av && av.character) || 'baseball';
      if(CHARS.indexOf(ch) < 0) ch = 'baseball';
      avHtml = '<span class="v363-idav"><img src="' + esc(ASSET_BASE + 'avatar-' + ch + '.webp') + '" alt="" loading="lazy"></span>';
    }
    var fr = isFriendUid(p.userId), rq = isRequestedUid(p.userId);
    var label = fr ? t('isFriend') : (rq ? t('requested') : t('addFriend'));
    var dis = (fr || rq) ? ' disabled' : '';
    return '<div class="v363-idcard" data-v363-uid="' + esc(p.userId) + '" data-v363-handle="' + esc(p.handle || '') + '">' + avHtml +
      '<span class="v363-idmid"><b class="v363-idnick">' + esc(p.nickname || '') + '</b>' +
      '<span class="v363-idsub"><span>' + flagOf(p.country) + '</span>' + (p.country ? '<span>' + esc(String(p.country).toUpperCase()) + '</span>' : '') +
      (p.handle ? '<span class="v363-idhandle">@' + esc(p.handle) + '</span>' : '') + '</span></span>' +
      '<button type="button" class="v363-idadd" data-v363-add="' + esc(p.userId) + '"' + dis + '>' + esc(label) + '</button></div>';
  }
  function paintIdResults(){
    try{
      var box = el('v363IdResults'); if(!box) return false;
      var S = null;
      try{ S = (window.jb361Ch3 && window.jb361Ch3._search) ? window.jb361Ch3._search() : null; }catch(e0){}
      var note = el('v363IdNote');
      if(!S || (!S.done && !S.q)){ box.innerHTML = ''; if(note){ note.hidden = true; note.textContent = ''; } return true; }
      if(S.src === 'loading'){ box.innerHTML = '<div class="v363-idempty">' + esc(t('searching')) + '</div>'; if(note){ note.hidden = true; note.textContent = ''; } return true; }
      var items = S.items || [];
      /* v368: 실서버 검색 실패는 샘플을 보여 주지 않고 오류 안내만 · tooShort 등은 S.note 문구를 그대로 보여 준다 */
      if(S.src === 'error'){ box.innerHTML = '<div class="v363-idempty" data-v363-err="1">' + esc(S.note || t('resultNone')) + '</div>'; }
      else if(!items.length){ box.innerHTML = S.done ? '<div class="v363-idempty">' + esc((S.src === 'server' && S.note) ? S.note : t('resultNone')) + '</div>' : ''; }
      else {
        var h = '';
        for(var i = 0; i < items.length; i++) h += idCardHtml(items[i]);
        box.innerHTML = h;
      }
      if(note){
        var nt = (S.done && S.src === 'local') ? (S.note || t('searchLocalNote')) : '';
        note.textContent = nt; note.hidden = !nt;
      }
      return true;
    }catch(e){ return false; }
  }
  function stopPoll(){ if(ST.poll){ try{ clearInterval(ST.poll); }catch(e0){} ST.poll = 0; } }
  function startPoll(){
    stopPoll();
    var n = 0;
    ST.poll = setInterval(function(){
      n++;
      try{
        var S = (window.jb361Ch3 && window.jb361Ch3._search) ? window.jb361Ch3._search() : null;
        paintIdResults();
        if(ST.tab !== 'id' || !ST.open || n > 80 || (S && S.src !== 'loading')) stopPoll();
      }catch(e){ stopPoll(); }
    }, 150);
  }
  function doIdSearch(qRaw){
    var q = String(qRaw == null ? '' : qRaw).trim();
    ST.q = q;
    if(!q){ try{ if(window.jb361Ch3 && window.jb361Ch3.doSearch) window.jb361Ch3.doSearch(''); }catch(e0){} paintIdResults(); return false; }
    try{
      if(window.jb361Ch3 && typeof window.jb361Ch3.doSearch === 'function'){
        window.jb361Ch3.doSearch(q);
        paintIdResults();
        var S = window.jb361Ch3._search ? window.jb361Ch3._search() : null;
        if(S && S.src === 'loading') startPoll(); else paintIdResults();
        return true;
      }
    }catch(e1){}
    return false;
  }
  function doIdRequest(uid){
    if(!uid) return false;
    try{
      if(window.jb361Ch3 && typeof window.jb361Ch3.doRequest === 'function'){
        window.jb361Ch3.doRequest(uid);
        setTimeout(function(){ try{ paintIdResults(); }catch(e0){} }, 260);
        return true;
      }
    }catch(e1){}
    return false;
  }
  function openProfileEditFromId(){
    /* v377 ⑦: 친구 추가(QR 탭)에서 연 프로필 편집 — 시트를 닫으면 이 창으로 돌아오도록 복귀 탭을 기억 */
    try{ window.__v363ReturnToAdd = ST.tab || 'qr'; window.__v363ReturnAt = Date.now(); }catch(eR0){}
    closeModal();
    try{
      var mc = qs('#ch3App .ch3-mycard');
      if(mc && mc.click){ mc.click(); return true; }
    }catch(e0){}
    try{
      var st = ch3state();
      if(st){ st.sheet = { type:'profileEdit' }; if(typeof window.jbOpenMessenger === 'function') window.jbOpenMessenger({ tab:'friends' }); }
    }catch(e1){}
    return false;
  }

  /* ---------- 모달 DOM ---------- */
  function ensureModal(){
    var m = el('v363Add');
    if(m) return m;
    m = document.createElement('div');
    m.id = 'v363Add'; m.hidden = true;
    m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'true'); m.setAttribute('aria-labelledby', 'v363AddTitle');
    m.innerHTML = '<div id="v363AddCard">' +
      '<header class="v363-head">' +
        '<button type="button" class="v363-hbtn" id="v363AddBack" aria-label=""></button>' +
        '<h2 id="v363AddTitle"></h2>' +
        '<button type="button" class="v363-hbtn" id="v363AddClose" aria-label=""></button>' +
      '</header>' +
      '<nav class="v363-tabs" role="tablist">' +
        '<button type="button" class="v363-tab" id="v363TabQr" role="tab" data-v363-tab="qr" aria-selected="false"></button>' +
        '<button type="button" class="v363-tab" id="v363TabCard" role="tab" data-v363-tab="card" aria-selected="false"></button>' +
        '<button type="button" class="v363-tab" id="v363TabId" role="tab" data-v363-tab="id" aria-selected="false"></button>' +
      '</nav>' +
      '<div class="v363-body" id="v363Body"></div>' +
    '</div>';
    (document.body || document.documentElement).appendChild(m);
    m.addEventListener('click', function(ev){
      try{ if(ev && ev.target === m && (Date.now() - (window.__v363OpenAt || 0)) > 300) closeModal(); }catch(e){}
    });
    el('v363AddBack').addEventListener('click', function(ev){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){} closeModal(); });
    el('v363AddClose').addEventListener('click', function(ev){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){} closeModal(); });
    el('v363TabQr').addEventListener('click', function(ev){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){} setTab('qr'); });
    el('v363TabCard').addEventListener('click', function(ev){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){} setTab('card'); });
    el('v363TabId').addEventListener('click', function(ev){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){} setTab('id'); });
    return m;
  }
  function paintHead(){
    try{
      var m = ensureModal();
      el('v363AddTitle').textContent = t('addTitle');
      el('v363AddBack').textContent = '←';
      el('v363AddBack').setAttribute('aria-label', t('backAria'));
      el('v363AddBack').title = t('backAria');
      el('v363AddClose').textContent = '✕';
      el('v363AddClose').setAttribute('aria-label', t('closeAria'));
      el('v363AddClose').title = t('closeAria');
      /* v372: ▦ QR 모달 탭 = [QR] | [명함] 2개 · 👤+ 친구 검색은 탭 없이 id 화면 직행 */
      /* v386: QR 버튼으로 들어오면 헤더 「내 QR · 명함」 · 친구 추가 버튼으로 들어오면 「친구 추가」 */
      el('v363AddTitle').textContent = (ST.tab === 'id') ? t('addTitle') : t('qrTitle');
      el('v363TabQr').textContent = t('tabQr');
      el('v363TabCard').textContent = t('tabCard');
      el('v363TabId').textContent = t('tabId');
      var nav = m.querySelector('.v363-tabs'); if (nav) nav.hidden = (ST.tab === 'id');
      /* v372: ▦ QR 모달의 상단 탭은 [QR] | [명함] 두 개만 — 친구 검색 탭 버튼은 id 화면 전용(숨김) */
      try{ el('v363TabId').style.display = (ST.tab === 'id') ? '' : 'none'; }catch(eTid){}
      var isQr = ST.tab === 'qr', isCard = ST.tab === 'card', isId = ST.tab === 'id';
      el('v363TabQr').className = 'v363-tab' + (isQr ? ' on' : '');
      el('v363TabCard').className = 'v363-tab' + (isCard ? ' on' : '');
      el('v363TabId').className = 'v363-tab' + (isId ? ' on' : '');
      el('v363TabQr').setAttribute('aria-selected', isQr ? 'true' : 'false');
      el('v363TabCard').setAttribute('aria-selected', isCard ? 'true' : 'false');
      el('v363TabId').setAttribute('aria-selected', isId ? 'true' : 'false');
      m.setAttribute('data-v363-tab', ST.tab);
    }catch(e){}
  }
  function bindQrPane(){
    try{
      var sh = el('v363ShareBtn');
      if(sh) sh.addEventListener('click', function(ev){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){} shareCard(); });
      var cp = el('v363CopyBtn');
      if(cp) cp.addEventListener('click', function(ev){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){} copyLink(); });
      var sc = el('v363QrScanBtn');
      if(sc) sc.addEventListener('click', function(ev){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){} scanQr(); });
      var meta = el('v363QrMeta'); if(meta) meta.textContent = profileMetaText();
      var pe = el('v363ProfileEditBtn');
      if(pe) pe.addEventListener('click', function(ev){
        try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){}
        try{ closeModal(); }catch(e1){}
        try{ openProfileEditFromId(); }catch(e2){}
      });
      var mk = el('v363QrId');
      if(mk && mk.getAttribute && mk.getAttribute('data-v363-makeid') === '1') mk.addEventListener('click', function(ev){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){} openProfileEditFromId(); });
      paintQr();
      /* 밀기·당기기 — v347 카드를 이 탭 안에 붙인다 (친구 탭 메인에서는 숨김) */
      var host = el('v363AirHost');
      if(host && window.jb347Ch3 && typeof window.jb347Ch3.injectAirCard === 'function'){
        window.jb347Ch3.injectAirCard(host);
      }
    }catch(e){}
  }
  /* ---------- 탭 ② 명함 — 디지털 내 명함 카드를 붙이고 (다시) 그린다 ---------- */
  function bindCardPane(){
    try{
      var ce = el('v363CardEdit');
      if(ce) ce.addEventListener('click', function(ev){
        try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){}
        try{ if(window.jb358Card && typeof window.jb358Card.open === 'function') window.jb358Card.open(); }catch(e1){}
      });
      var chost = el('v363CardHost');
      if(chost && window.jb358Card && typeof window.jb358Card.mountInto === 'function'){
        window.jb358Card.mountInto(chost);
        if (typeof window.jb358Card.paint === 'function'){ try{ window.jb358Card.paint(chost); }catch(eP){} }
        else if (typeof window.jb358Card.repaint === 'function'){ try{ window.jb358Card.repaint(chost); }catch(eP2){} }
      }
    }catch(e){}
  }
  function bindIdPane(){
    try{
      var inp = el('v363IdInput'), btn = el('v363IdSearchBtn'), mine = el('v363IdMine'), box = el('v363IdResults');
      if(inp){
        inp.addEventListener('input', function(){ ST.q = inp.value; });
        inp.addEventListener('keydown', function(ev){ if(ev && (ev.key === 'Enter' || ev.keyCode === 13)){ try{ ev.preventDefault(); }catch(e0){} doIdSearch(inp.value); } });
      }
      if(btn) btn.addEventListener('click', function(ev){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){} var i = el('v363IdInput'); doIdSearch(i ? i.value : ''); });
      if(mine && mine.className && String(mine.className).indexOf('v363none') >= 0){
        mine.addEventListener('click', function(ev){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){} openProfileEditFromId(); });
      }
      if(box && !box.__v363bind){
        box.__v363bind = true;
        box.addEventListener('click', function(ev){
          try{
            var b = ev && ev.target && ev.target.closest ? ev.target.closest('[data-v363-add]') : null;
            if(b && !b.disabled){ ev.preventDefault(); doIdRequest(b.getAttribute('data-v363-add') || ''); }
          }catch(e1){}
        });
      }
      /* v361 검색 상태가 남아 있으면 그대로 다시 그린다 */
      paintIdResults();
    }catch(e){}
  }
  function renderPane(){
    try{
      var body = el('v363Body'); if(!body) return;
      stopPoll();
      if (ST.tab === 'id'){ body.innerHTML = idPaneHtml(); bindIdPane(); }
      else if (ST.tab === 'card'){ body.innerHTML = cardPaneHtml(); bindCardPane(); }
      else { body.innerHTML = qrPaneHtml(); bindQrPane(); }
    }catch(e){}
  }
  function setTab(tab){
    ST.tab = (tab === 'id') ? 'id' : (tab === 'card' ? 'card' : 'qr');
    paintHead();
    renderPane();
    return ST.tab;
  }
  function openModal(tab){
    try{
      injectCss();
      var m = ensureModal();
      ST.open = true;
      ST.tab = (tab === 'id') ? 'id' : (tab === 'card' ? 'card' : 'qr');
      window.__v363OpenAt = Date.now();
      paintHead();
      renderPane();
      m.hidden = false;
      return true;
    }catch(e){ return false; }
  }
  function closeModal(){
    try{
      stopPoll();
      var m = el('v363Add'); if(m) m.hidden = true;
      ST.open = false;
      try{ if(window.jb347Ch3 && typeof window.jb347Ch3.stopQrScan === 'function') window.jb347Ch3.stopQrScan(); }catch(e0){}
      /* 친구 탭 복귀 — BeeChat 이 닫혀 있으면 친구 탭으로 연다 */
      try{
        var app = el('ch3App');
        if((!app || app.hidden) && typeof window.jbOpenMessenger === 'function') window.jbOpenMessenger({ tab:'friends' });
      }catch(e1){}
      return true;
    }catch(e){ return false; }
  }
  function isOpen(){ var m = el('v363Add'); return !!(m && !m.hidden && ST.open); }

  /* ---------- 초기화 ---------- */
  function init(){
    try{ injectCss(); }catch(e0){}
    try{
      document.addEventListener('keydown', function(ev){
        try{ if(ev && (ev.key === 'Escape' || ev.keyCode === 27)){ if(isOpen()) closeModal(); } }catch(e0){}
      });
    }catch(e1){}
    try{
      document.addEventListener('change', function(ev){
        try{ if(ev && ev.target && ev.target.id === 'uiLangSel'){ setTimeout(function(){ try{ if(isOpen()){ paintHead(); renderPane(); } }catch(e0){} }, 420); } }catch(e0){}
      }, true);
    }catch(e2){}
  }

  try{
    if(typeof window !== 'undefined'){
      window.jb363Add = {
        version: VERSION, T: T, t: t,
        open: function(tab){ return openModal(tab || 'qr'); },
        close: closeModal, isOpen: isOpen, setTab: setTab, tab: function(){ return ST.tab; },
        cardInfo: cardInfo, renderCardPng: renderCardPng, paintQr: paintQr,
        share: shareCard, copyLink: copyLink, copyText: copyText, scanQr: scanQr,
        doSearch: doIdSearch, doRequest: doIdRequest, paintResults: paintIdResults,
        /* v377 ⑦: 프로필 편집 시트를 닫았을 때 친구 추가 창으로 돌아갈 탭 — 한 번 꺼내면 지운다 */
        takeReturnTab: function(){
          try{
            var r = String(window.__v363ReturnToAdd || '');
            var at = Number(window.__v363ReturnAt || 0);
            window.__v363ReturnToAdd = ''; window.__v363ReturnAt = 0;
            if(!r) return '';
            if(at && (Date.now() - at) > 600000) return '';
            return r;
          }catch(eRT){ return ''; }
        },
        peekReturnTab: function(){ try{ return String(window.__v363ReturnToAdd || ''); }catch(eRP){ return ''; } },
        _state: function(){ return ST; }
      };
    }
  }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eI){}
})();
