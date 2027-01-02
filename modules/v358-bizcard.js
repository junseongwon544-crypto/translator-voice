/* =====================================================================
   v358 🪪 BeeChat 디지털 명함 카드 + 자동 제작기 (modules/v358-bizcard.js)
     · 진입: BeeChat → 친구 탭 → 맨 위 내 명함 카드 → 프로필 편집
     · 디자인: 다크 차콜 + 골드 벌집(허니콤) 패턴 · 금 테두리 · 벌 아바타 ·
       굵은 이름 · 국기/도시 배지 · 한 줄 소개 · 연락처 공개 아이콘(카톡/인스타/이메일/전화 ON/OFF) ·
       벌 로고 골드 프레임 QR · JUNE BEE TRAVEL
     · 에디터: 이름·한 줄 소개·도시·국가·연락처 4종 입력/공개 ON/OFF → 실시간 미리 보기
       → [🖼️ 사진으로 저장](Canvas 고화질 PNG → 갤러리/다운로드) + [📤 공유]
     · 밀기↑/당기기↓ (v359 /ch3/airdrop) 로 넘길 카드 데이터 구조: window.jb358Card.airPayload()
   ===================================================================== */
(function(){
  'use strict';
  var VERSION = 373;
  var LANGS = ['ko','en','ja','zh','th','vi','es'];
  function lang(){
    var l = 'ko';
    try{ l = String((typeof localStorage !== 'undefined' && localStorage.getItem('ui_lang_v1')) || 'ko'); }catch(e){}
    if(l.indexOf('zh') === 0) l = 'zh';
    if(LANGS.indexOf(l) < 0) l = 'en';
    return l;
  }
  function L(row){ return row ? String(row[lang()] || row.en || row.ko || '') : ''; }
  var T = {
    myCard:{ko:'🪪 내 명함', en:'🪪 My card', ja:'🪪 マイ名刺', zh:'🪪 我的名片', th:'🪪 นามบัตรของฉัน', vi:'🪪 Danh thiếp của tôi', es:'🪪 Mi tarjeta', ru:'🪪 Моя карта'},
    cardTitle:{ko:'🪪 내 디지털 명함', en:'🪪 My digital card', ja:'🪪 マイデジタル名刺', zh:'🪪 我的电子名片', th:'🪪 นามบัตรดิจิทัลของฉัน', vi:'🪪 Danh thiếp số của tôi', es:'🪪 Mi tarjeta digital', ru:'🪪 Моя цифровая карта'},
    edit:{ko:'✏️ 프로필 편집', en:'✏️ Edit profile', ja:'✏️ プロフィール編集', zh:'✏️ 编辑资料', th:'✏️ แก้ไขโปรไฟล์', vi:'✏️ Sửa hồ sơ', es:'✏️ Editar perfil', ru:'✏️ Редактировать профиль'},
    name:{ko:'이름', en:'Name', ja:'名前', zh:'姓名', th:'ชื่อ', vi:'Tên', es:'Nombre', ru:'Имя'},
    namePh:{ko:'예: JUN', en:'e.g. JUN', ja:'例: JUN', zh:'例：JUN', th:'เช่น JUN', vi:'VD: JUN', es:'Ej.: JUN', ru:'например ИЮНЬ'},
    tagline:{ko:'한 줄 소개', en:'One-line intro', ja:'ひとこと紹介', zh:'一句话介绍', th:'แนะนำตัวสั้นๆ', vi:'Giới thiệu ngắn', es:'Presentación breve', ru:'Однострочное вступление'},
    tagPh:{ko:'예: 여행과 앱 만드는 사람', en:'e.g. Traveler & app maker', ja:'例: 旅とアプリを作る人', zh:'例：爱旅行、做应用的人', th:'เช่น นักเดินทางและคนทำแอป', vi:'VD: Người thích du lịch và làm app', es:'Ej.: Viajera y creadora de apps', ru:'например Путешественник и создатель приложений'},
    city:{ko:'도시', en:'City', ja:'都市', zh:'城市', th:'เมือง', vi:'Thành phố', es:'Ciudad', ru:'Город'},
    cityPh:{ko:'예: 대구 / 방콕', en:'e.g. Daegu / Bangkok', ja:'例: 大邱 / バンコク', zh:'例：大邱 / 曼谷', th:'เช่น แทกู / กรุงเทพ', vi:'VD: Daegu / Bangkok', es:'Ej.: Daegu / Bangkok', ru:'например Тэгу / Бангкок'},
    country:{ko:'국가', en:'Country', ja:'国', zh:'国家', th:'ประเทศ', vi:'Quốc gia', es:'País', ru:'Страна'},
    contacts:{ko:'연락처 공개', en:'Public contacts', ja:'連絡先の公開', zh:'公开联系方式', th:'เปิดเผยช่องทางติดต่อ', vi:'Công khai liên hệ', es:'Contactos públicos', ru:'Общественные контакты'},
    contactsHint:{ko:'켜면 명함에 아이콘과 값이 보여요 · 끄면 명함에 안 보여요', en:'On shows the icon and value on the card · Off hides it', ja:'オンで名刺にアイコンと値を表示 · オフで非表示', zh:'开启后名片显示图标和内容 · 关闭则隐藏', th:'เปิดจะแสดงไอคอนและข้อมูลบนนามบัตร · ปิดจะซ่อน', vi:'Bật sẽ hiện biểu tượng và giá trị trên danh thiếp · Tắt sẽ ẩn', es:'Activado muestra el icono y el valor en la tarjeta · desactivado lo oculta', ru:'Вкл. показывает значок и номинал на карте. Выкл. скрывает их.'},
    kakao:{ko:'카톡 ID', en:'KakaoTalk ID', ja:'カカオID', zh:'Kakao ID', th:'Kakao ID', vi:'Kakao ID', es:'ID de Kakao', ru:'Идентификатор KakaoTalk'},
    insta:{ko:'인스타그램', en:'Instagram', ja:'Instagram', zh:'Instagram', th:'Instagram', vi:'Instagram', es:'Instagram', ru:'Инстаграм'},
    email:{ko:'이메일', en:'Email', ja:'メール', zh:'邮箱', th:'อีเมล', vi:'Email', es:'Correo', ru:'Электронная почта'},
    phone:{ko:'전화번호', en:'Phone', ja:'電話番号', zh:'电话号码', th:'เบอร์โทร', vi:'Điện thoại', es:'Teléfono', ru:'Телефон'},
    on:{ko:'공개', en:'ON', ja:'公開', zh:'公开', th:'เปิด', vi:'Công khai', es:'Sí', ru:'НА'},
    off:{ko:'비공개', en:'OFF', ja:'非公開', zh:'隐藏', th:'ปิด', vi:'Ẩn', es:'No', ru:'ВЫКЛЮЧЕННЫЙ'},
    savePng:{ko:'⬇️ 내려받기', en:'⬇️ Download', ja:'⬇️ ダウンロード', zh:'⬇️ 下载', th:'⬇️ ดาวน์โหลด', vi:'⬇️ Tải xuống', es:'⬇️ Descargar', ru:'⬇️ Скачать'},
    saveOnly:{ko:'저장', en:'Save', ja:'保存', zh:'保存', th:'บันทึก', vi:'Lưu', es:'Guardar', ru:'Сохранять'},
    savedCard:{ko:'명함을 저장했어요', en:'Card saved', ja:'名刺を保存しました', zh:'已保存名片', th:'บันทึกนามบัตรแล้ว', vi:'Đã lưu danh thiếp', es:'Tarjeta guardada', ru:'Карта сохранена.'},
    downloaded:{ko:'명함 사진을 내려받았어요', en:'Card image downloaded', ja:'名刺画像をダウンロードしました', zh:'已下载名片图片', th:'ดาวน์โหลดรูปนามบัตรแล้ว', vi:'Đã tải ảnh danh thiếp', es:'Imagen de tarjeta descargada', ru:'Изображение карты скачано.'},
    share:{ko:'📤 공유', en:'📤 Share', ja:'📤 共有', zh:'📤 分享', th:'📤 แชร์', vi:'📤 Chia sẻ', es:'📤 Compartir', ru:'📤 Поделиться'},
    close:{ko:'닫기', en:'Close', ja:'閉じる', zh:'关闭', th:'ปิด', vi:'Đóng', es:'Cerrar', ru:'Закрывать'},
    saved:{ko:'명함 사진을 저장했어요', en:'Card image saved', ja:'名刺画像を保存しました', zh:'已保存名片图片', th:'บันทึกรูปนามบัตรแล้ว', vi:'Đã lưu ảnh danh thiếp', es:'Imagen de tarjeta guardada', ru:'Изображение карты сохранено.'},
    saveFail:{ko:'저장하지 못했어요', en:'Could not save', ja:'保存できませんでした', zh:'保存失败', th:'บันทึกไม่สำเร็จ', vi:'Không lưu được', es:'No se pudo guardar', ru:'Не удалось сохранить'},
    shared:{ko:'명함을 공유했어요', en:'Card shared', ja:'名刺を共有しました', zh:'已分享名片', th:'แชร์นามบัตรแล้ว', vi:'Đã chia sẻ danh thiếp', es:'Tarjeta compartida', ru:'Карта открыта'},
    shareCopy:{ko:'공유를 지원하지 않아 링크를 복사했어요', en:'Sharing not supported — link copied', ja:'共有が使えないためリンクをコピーしました', zh:'无法分享，已复制链接', th:'แชร์ไม่ได้ — คัดลอกลิงก์แล้ว', vi:'Không hỗ trợ chia sẻ — đã sao chép liên kết', es:'No se puede compartir — enlace copiado', ru:'Совместное использование не поддерживается — ссылка скопирована.'},
    previewAria:{ko:'내 명함 미리보기', en:'My card preview', ja:'名刺のプレビュー', zh:'名片预览', th:'ตัวอย่างนามบัตร', vi:'Xem trước danh thiếp', es:'Vista previa de mi tarjeta', ru:'Предварительный просмотр моей карты'},
    liveHint:{ko:'입력하면 명함이 바로 바뀌어요', en:'The card updates live as you type', ja:'入力すると名刺がすぐ変わります', zh:'输入时名片实时更新', th:'พิมพ์แล้วนามบัตรเปลี่ยนทันที', vi:'Nhập là danh thiếp đổi ngay', es:'La tarjeta se actualiza al escribir', ru:'Обновления карты происходят по мере ввода'},
    footer:{ko:'JUNE BEE TRAVEL', en:'JUNE BEE TRAVEL', ja:'JUNE BEE TRAVEL', zh:'JUNE BEE TRAVEL', th:'JUNE BEE TRAVEL', vi:'JUNE BEE TRAVEL', es:'JUNE BEE TRAVEL', ru:'ИЮНЬ БИ ТРЕВЕЛ'}
  };
  function t(k, vars){
    var s = L(T[k] || {}) || k;
    if(vars){ for(var x in vars){ if(Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); } }
    return s;
  }
  function esc(s){ return String(s == null ? '' : s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
  function el(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function qs(s){ try{ return document.querySelector(s); }catch(e){ return null; } }
  function toast(msg){
    try{ var te = el('ch3Toast'); if(te){ te.textContent = msg; te.classList.add('show'); try{ clearTimeout(window.__v358ToastT); }catch(e0){} window.__v358ToastT = setTimeout(function(){ try{ te.classList.remove('show'); }catch(e1){} }, 2400); return; } }catch(e2){}
    try{ if(typeof window.v215Toast === 'function'){ window.v215Toast(msg); return; } }catch(e3){}
    try{ if(typeof window.v234Toast === 'function'){ window.v234Toast(msg); return; } }catch(e4){}
    try{ if(typeof window.toast === 'function'){ window.toast(msg); return; } }catch(e5){}
  }
  function ch3state(){ try{ return (window.JB_CH3_MESSENGER && window.JB_CH3_MESSENGER.getState) ? window.JB_CH3_MESSENGER.getState() : null; }catch(e){ return null; } }
  function inviteLink(){
    try{ if(window.jb347Ch3 && typeof window.jb347Ch3.inviteLink === 'function') return String(window.jb347Ch3.inviteLink()); }catch(e0){}
    try{ if(window.jb347Ch3 && typeof window.jb347Ch3.inviteCode === 'function') return 'https://june-bee.pages.dev/?invite=' + window.jb347Ch3.inviteCode(); }catch(e1){}
    return 'https://june-bee.pages.dev/';
  }

  /* ---------- 국가 목록 (국기) ---------- */
  var COUNTRIES = [['KR','🇰🇷','한국'],['TH','🇹🇭','ไทย'],['JP','🇯🇵','日本'],['CN','🇨🇳','中国'],['TW','🇹🇼','台灣'],['HK','🇭🇰','香港'],['VN','🇻🇳','Việt Nam'],['PH','🇵🇭','Philippines'],['SG','🇸🇬','Singapore'],['MY','🇲🇾','Malaysia'],['ID','🇮🇩','Indonesia'],['AU','🇦🇺','Australia'],['US','🇺🇸','USA'],['GB','🇬🇧','UK'],['CA','🇨🇦','Canada'],['FR','🇫🇷','France'],['DE','🇩🇪','Deutschland'],['ES','🇪🇸','España'],['IT','🇮🇹','Italia'],['IN','🇮🇳','India'],['MN','🇲🇳','Mongolia'],['RU','🇷🇺','Россия'],['GU','🇬🇺','Guam'],['TR','🇹🇷','Türkiye']];
  function flagOf(cc){
    var c = String(cc || '').trim().toUpperCase();
    for(var i = 0; i < COUNTRIES.length; i++){ if(COUNTRIES[i][0] === c) return COUNTRIES[i][1]; }
    if(/^[A-Z]{2}$/.test(c)){ try{ return String.fromCodePoint(0x1F1E6 + c.charCodeAt(0) - 65, 0x1F1E6 + c.charCodeAt(1) - 65); }catch(e){} }
    return '🌏';
  }

  /* ---------- 데이터 ---------- */
  var LS_CARD = 'jb358_bizcard_v1';
  var CONTACT_KEYS = ['kakao','insta','email','phone'];
  var V375_MSG_KEYS = ['kk','wc','wa'];   /* v375: KakaoTalk·WeChat·WhatsApp ID — 짧은 키(12키/512B 페이로드) */
  function emptyCard(){
    return { name:'', tagline:'', city:'', country:'KR', avatar:'bee',
      contacts:{ kakao:{ on:false, id:'' }, insta:{ on:false, id:'' }, email:{ on:false, id:'' }, phone:{ on:false, id:'' }, kk:{ on:false, id:'' }, wc:{ on:false, id:'' }, wa:{ on:false, id:'' } } };
  }
  function normalize(raw){
    var c = emptyCard(); if(!raw || typeof raw !== 'object') return c;
    c.name = String(raw.name || '').slice(0, 24);
    c.tagline = String(raw.tagline || '').slice(0, 60);
    c.city = String(raw.city || '').slice(0, 28);
    c.country = String(raw.country || 'KR').toUpperCase().slice(0, 2);
    c.avatar = String(raw.avatar || 'bee').slice(0, 12);
    var rc = raw.contacts || {};
    for(var i = 0; i < CONTACT_KEYS.length; i++){
      var k = CONTACT_KEYS[i]; var row = rc[k] || {};
      c.contacts[k] = { on: !!row.on, id: String(row.id || '').slice(0, 48) };
    }
    /* v375: 메신저 ID 3종 — 카드에 값이 있으면 자동으로 공개(on) 처리 */
    for(var m = 0; m < V375_MSG_KEYS.length; m++){
      var mk = V375_MSG_KEYS[m]; var mr = rc[mk] || {};
      var mid = String(mr.id || '').slice(0, 48);
      c.contacts[mk] = { on: (mr.on !== undefined ? !!mr.on : !!mid.trim()), id: mid };
    }
    return c;
  }
  function loadRaw(){ try{ var o = JSON.parse(localStorage.getItem(LS_CARD) || 'null'); return normalize(o); }catch(e){ return emptyCard(); } }
  function loadCard(){
    var c = loadRaw();
    var st = ch3state(); var pr = (st && st.profile) || {};
    if(!c.name && pr.nickname) c.name = String(pr.nickname).slice(0, 24);
    if(!c.city && pr.city) c.city = String(pr.city).slice(0, 28);
    var hasSaved = false; try{ hasSaved = !!localStorage.getItem(LS_CARD); }catch(e0){}
    if(pr.country && !hasSaved) c.country = String(pr.country || 'KR').toUpperCase().slice(0, 2);
    return c;
  }
  function saveCard(c){
    var n = normalize(c);
    try{ localStorage.setItem(LS_CARD, JSON.stringify(n)); }catch(e){}
    return n;
  }
  function publicContacts(c){
    var out = [];
    for(var i = 0; i < CONTACT_KEYS.length; i++){ var k = CONTACT_KEYS[i]; var row = c.contacts[k]; if(row && row.on && String(row.id || '').trim()) out.push({ type:k, value:String(row.id).trim() }); }
    /* v375: 메신저 ID 3종은 짧은 키 kk·wc·wa 로 내보낸다 (QR/밀기 JSON 페이로드 절약) */
    for(var m = 0; m < V375_MSG_KEYS.length; m++){ var mk = V375_MSG_KEYS[m]; var mr = (c.contacts || {})[mk]; if(mr && mr.on && String(mr.id || '').trim()) out.push({ type:mk, value:String(mr.id).trim() }); }
    return out;
  }
  function airPayload(){
    var c = loadCard();
    return {
      name: c.name, nickname: c.name, tagline: c.tagline, city: c.city, country: c.country, avatar: c.avatar || 'bee',
      contacts: publicContacts(c), invite: (function(){ try{ return window.jb347Ch3 && window.jb347Ch3.inviteCode ? window.jb347Ch3.inviteCode() : ''; }catch(e){ return ''; } })(),
      link: inviteLink()
    };
  }

  /* ---------- Canvas 그리기 ---------- */
  function rr(ctx, x, y, w, h, r){
    r = Math.min(r, w / 2, h / 2);
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.arcTo(x + w, y, x + w, y + h, r);
    ctx.arcTo(x + w, y + h, x, y + h, r);
    ctx.arcTo(x, y + h, x, y, r);
    ctx.arcTo(x, y, x + w, y, r);
    ctx.closePath();
  }
  function drawBee(ctx, cx, cy, R){
    var g = ctx.createRadialGradient(cx - R * 0.35, cy - R * 0.4, R * 0.1, cx, cy, R);
    g.addColorStop(0, '#fff4c8'); g.addColorStop(0.45, '#efcf72'); g.addColorStop(0.82, '#c4922b'); g.addColorStop(1, '#8a6218');
    ctx.beginPath(); ctx.arc(cx, cy, R, 0, Math.PI * 2); ctx.fillStyle = g; ctx.fill();
    ctx.lineWidth = Math.max(1.5, R * 0.045); ctx.strokeStyle = 'rgba(90,60,10,.55)'; ctx.stroke();
    ctx.save(); ctx.translate(cx, cy + R * 0.10);
    ctx.fillStyle = 'rgba(255,255,255,.72)';
    ctx.beginPath(); ctx.ellipse(-R * 0.34, -R * 0.28, R * 0.30, R * 0.16, -0.55, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.ellipse(R * 0.34, -R * 0.28, R * 0.30, R * 0.16, 0.55, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#33240a';
    ctx.beginPath(); ctx.ellipse(0, 0, R * 0.30, R * 0.40, 0, 0, Math.PI * 2); ctx.fill();
    ctx.save(); ctx.beginPath(); ctx.ellipse(0, 0, R * 0.30, R * 0.40, 0, 0, Math.PI * 2); ctx.clip();
    ctx.fillStyle = '#f0cf6e';
    ctx.fillRect(-R * 0.32, -R * 0.16, R * 0.64, R * 0.10);
    ctx.fillRect(-R * 0.32, R * 0.05, R * 0.64, R * 0.10);
    ctx.restore();
    ctx.fillStyle = '#33240a'; ctx.beginPath(); ctx.arc(0, -R * 0.44, R * 0.20, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = '#33240a'; ctx.lineWidth = R * 0.045; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(-R * 0.08, -R * 0.58); ctx.quadraticCurveTo(-R * 0.20, -R * 0.74, -R * 0.27, -R * 0.72); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(R * 0.08, -R * 0.58); ctx.quadraticCurveTo(R * 0.20, -R * 0.74, R * 0.27, -R * 0.72); ctx.stroke();
    ctx.fillStyle = '#f6de96';
    ctx.beginPath(); ctx.arc(-R * 0.07, -R * 0.47, R * 0.03, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.arc(R * 0.07, -R * 0.47, R * 0.03, 0, Math.PI * 2); ctx.fill();
    ctx.restore();
  }
  function drawHoneycomb(ctx, W, H){
    var r = 30, hw = Math.sqrt(3) * r, vh = 1.5 * r;
    ctx.save();
    ctx.strokeStyle = 'rgba(214,174,80,0.13)'; ctx.lineWidth = 1.4;
    for(var row = -1; row * vh < H + r; row++){
      for(var col = -1; col * hw < W + hw; col++){
        var cx = col * hw + ((row % 2) ? hw / 2 : 0), cy = row * vh;
        ctx.beginPath();
        for(var i = 0; i < 6; i++){
          var a = Math.PI / 180 * (60 * i - 30);
          var x = cx + r * Math.cos(a), y = cy + r * Math.sin(a);
          if(i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        ctx.closePath(); ctx.stroke();
      }
    }
    ctx.restore();
  }
  function wrapLines(ctx, text, maxW, maxLines){
    var s = String(text || '').trim(); if(!s) return [];
    var out = [], cur = '', i;
    var tokens = s.indexOf(' ') >= 0 ? s.split(/\s+/) : s.split('');
    var joiner = s.indexOf(' ') >= 0 ? ' ' : '';
    for(i = 0; i < tokens.length; i++){
      var next = cur ? (cur + joiner + tokens[i]) : tokens[i];
      if(ctx.measureText(next).width > maxW && cur){
        out.push(cur); cur = tokens[i];
        if(out.length >= maxLines) break;
      } else cur = next;
    }
    if(cur && out.length < maxLines) out.push(cur);
    return out;
  }
  function drawContactIcon(ctx, kind, cx, cy, S){
    var half = S / 2;
    ctx.save();
    ctx.strokeStyle = 'rgba(233,207,130,.92)'; ctx.fillStyle = 'rgba(233,207,130,.92)';
    ctx.lineWidth = 2.4; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    rr(ctx, cx - half, cy - half, S, S, S * 0.28); ctx.stroke();
    if(kind === 'kakao'){
      ctx.beginPath(); rr(ctx, cx - S * 0.30, cy - S * 0.18, S * 0.60, S * 0.34, S * 0.16); ctx.fill();
      ctx.beginPath(); ctx.moveTo(cx - S * 0.08, cy + S * 0.14); ctx.lineTo(cx - S * 0.16, cy + S * 0.30); ctx.lineTo(cx + S * 0.06, cy + S * 0.16); ctx.closePath(); ctx.fill();
      ctx.fillStyle = '#1b1c20'; ctx.font = '900 ' + Math.round(S * 0.14) + 'px system-ui,sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText('TALK', cx, cy - S * 0.02);
    } else if(kind === 'insta'){
      rr(ctx, cx - S * 0.26, cy - S * 0.26, S * 0.52, S * 0.52, S * 0.16); ctx.stroke();
      ctx.beginPath(); ctx.arc(cx, cy, S * 0.12, 0, Math.PI * 2); ctx.stroke();
      ctx.beginPath(); ctx.arc(cx + S * 0.15, cy - S * 0.15, S * 0.035, 0, Math.PI * 2); ctx.fill();
    } else if(kind === 'email'){
      rr(ctx, cx - S * 0.27, cy - S * 0.19, S * 0.54, S * 0.38, S * 0.08); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(cx - S * 0.26, cy - S * 0.16); ctx.lineTo(cx, cy + S * 0.06); ctx.lineTo(cx + S * 0.26, cy - S * 0.16); ctx.stroke();
    } else if(kind === 'phone'){
      ctx.save(); ctx.translate(cx, cy); ctx.rotate(-0.72);
      rr(ctx, -S * 0.06, -S * 0.26, S * 0.12, S * 0.52, S * 0.06); ctx.fill();
      rr(ctx, -S * 0.17, -S * 0.31, S * 0.34, S * 0.17, S * 0.07); ctx.fill();
      rr(ctx, -S * 0.17, S * 0.14, S * 0.34, S * 0.17, S * 0.07); ctx.fill();
      ctx.restore();
    }
    ctx.restore();
  }
  function drawQrBlock(ctx, x, y, S, text){
    ctx.save();
    rr(ctx, x, y, S, S, S * 0.10); ctx.fillStyle = '#f7f1df'; ctx.fill();
    ctx.lineWidth = 3; ctx.strokeStyle = 'rgba(240,215,140,.9)'; ctx.stroke();
    var pad = S * 0.09;
    var mk = null;
    try{ mk = (window.jb341 && typeof window.jb341.makeMatrix === 'function') ? window.jb341.makeMatrix(text, 'M') : null; }catch(e){ mk = null; }
    if(mk && mk.n && mk.rows){
      var n = mk.n, cell = (S - pad * 2) / n;
      ctx.fillStyle = '#241a05';
      for(var r = 0; r < n; r++){
        var row = mk.rows[r];
        for(var c = 0; c < n; c++){
          if(row.charAt(c) === '1') ctx.fillRect(x + pad + c * cell, y + pad + r * cell, Math.ceil(cell + 0.5), Math.ceil(cell + 0.5));
        }
      }
      /* 가운데 벌 로고 (작게 — QR 스캔 여유) */
      var br = S * 0.085, bx = x + S / 2, by = y + S / 2;
      ctx.beginPath(); ctx.arc(bx, by, br, 0, Math.PI * 2); ctx.fillStyle = '#f7f1df'; ctx.fill();
      drawBee(ctx, bx, by, br * 0.86);
    } else {
      ctx.fillStyle = '#241a05'; ctx.font = '900 ' + Math.round(S * 0.24) + 'px system-ui,sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText('▦', x + S / 2, y + S / 2);
    }
    ctx.restore();
  }
  function drawCard(ctx, W, H, data){
    var c = normalize(data || {});
    var k = W / 900;
    ctx.save();
    ctx.clearRect(0, 0, W, H);
    ctx.scale(k, k);
    var BW = 900, BH = 1180;
    /* 배경 */
    var bg = ctx.createLinearGradient(0, 0, BW, BH);
    bg.addColorStop(0, '#26272d'); bg.addColorStop(0.45, '#1c1d22'); bg.addColorStop(1, '#141519');
    ctx.fillStyle = bg; ctx.fillRect(0, 0, BW, BH);
    /* 금빛 글로우 */
    try{
      var gl = ctx.createRadialGradient(BW * 0.86, BH * 0.14, 10, BW * 0.86, BH * 0.14, 520);
      gl.addColorStop(0, 'rgba(214,164,64,.24)'); gl.addColorStop(1, 'rgba(214,164,64,0)');
      ctx.fillStyle = gl; ctx.fillRect(0, 0, BW, BH);
    }catch(e0){}
    /* 벌집 패턴 (테두리 안쪽으로 클립) */
    ctx.save(); rr(ctx, 14, 14, BW - 28, BH - 28, 38); ctx.clip();
    drawHoneycomb(ctx, BW, BH);
    ctx.restore();
    /* 금 테두리 */
    try{
      var rim = ctx.createLinearGradient(0, 0, BW, BH);
      rim.addColorStop(0, '#f7e6ae'); rim.addColorStop(0.3, '#c9992e'); rim.addColorStop(0.6, '#f3d883'); rim.addColorStop(0.85, '#a87d1f'); rim.addColorStop(1, '#f0d98f');
      ctx.lineWidth = 5; ctx.strokeStyle = rim;
      rr(ctx, 12, 12, BW - 24, BH - 24, 40); ctx.stroke();
    }catch(e1){}
    /* 벌 아바타 */
    drawBee(ctx, 152, 156, 66);
    /* 이름 */
    var name = c.name || 'JUN';
    ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
    var fs = 92;
    do{ ctx.font = '900 ' + fs + 'px system-ui,-apple-system,"Segoe UI",Roboto,sans-serif'; if(ctx.measureText(name).width <= BW - 128) break; fs -= 6; } while(fs > 40);
    try{
      var ng = ctx.createLinearGradient(60, 260, 560, 330);
      ng.addColorStop(0, '#fdf0c2'); ng.addColorStop(0.5, '#efd27c'); ng.addColorStop(1, '#c99a33');
      ctx.fillStyle = ng;
    }catch(e2){ ctx.fillStyle = '#f2d98f'; }
    ctx.fillText(name, 64, 320);
    /* 국기 · 국가 · 도시 배지 */
    var badge = flagOf(c.country) + ' ' + (c.country || 'KR') + (c.city ? (' · ' + c.city) : '');
    ctx.font = '800 26px system-ui,-apple-system,"Segoe UI",Roboto,sans-serif';
    var bw = Math.min(BW - 128, ctx.measureText(badge).width + 56);
    rr(ctx, 64, 350, bw, 52, 26); ctx.fillStyle = 'rgba(255,255,255,.07)'; ctx.fill();
    ctx.lineWidth = 2; ctx.strokeStyle = 'rgba(230,200,120,.55)'; ctx.stroke();
    ctx.fillStyle = '#ecd9a2'; ctx.fillText(badge, 92, 385, BW - 160);
    /* 한 줄 소개 */
    var tag = String(c.tagline || '').trim();
    if(tag){
      ctx.font = '600 33px system-ui,-apple-system,"Segoe UI",Roboto,sans-serif';
      ctx.fillStyle = '#dcd5c4';
      var lines = wrapLines(ctx, tag, BW - 128, 2);
      for(var li = 0; li < lines.length; li++) ctx.fillText(lines[li], 64, 462 + li * 44);
    }
    /* 연락처 공개분 */
    var pcs = publicContacts(c);
    if(pcs.length){
      var S = 46, gap = 14, cxp = 64 + S / 2, cyp = 566;
      for(var pi = 0; pi < pcs.length && pi < 4; pi++){
        drawContactIcon(ctx, pcs[pi].type, cxp + pi * (S + gap), cyp, S);
      }
      ctx.font = '600 21px system-ui,-apple-system,"Segoe UI",Roboto,sans-serif';
      ctx.fillStyle = 'rgba(236,217,162,.82)';
      var vals = [];
      for(var vi = 0; vi < pcs.length; vi++) vals.push(pcs[vi].value);
      var vtxt = vals.join(' · ');
      ctx.fillText(vtxt, 64, 628, BW - 128);
    }
    /* QR (초대 링크) */
    var QS = 214;
    drawQrBlock(ctx, BW - 64 - QS, BH - 108 - QS, QS, inviteLink());
    /* 푸터 */
    ctx.font = '800 23px system-ui,-apple-system,"Segoe UI",Roboto,sans-serif';
    ctx.fillStyle = 'rgba(233,207,130,.9)';
    ctx.fillText(L(T.footer), 64, BH - 58);
    ctx.restore();
    return true;
  }
  function renderPng(w){
    var W = w || 1080, H = Math.round(W * 1180 / 900);
    var cv = document.createElement('canvas'); cv.width = W; cv.height = H;
    drawCard(cv.getContext('2d'), W, H, loadCard());
    return cv.toDataURL('image/png');
  }

  /* ---------- CSS ---------- */
  function injectCss(){
    try{
      if(el('v358CardCss')) return;
      var st = document.createElement('style'); st.id = 'v358CardCss';
      st.textContent =
        '#ch3App .ch3-main .ch3-mycard.v358hidden{display:none !important}' +
        /* v367 (#26 후속): 내 명함 카드는 친구 탭 메인에서 숨기고 친구 추가(QR·명함) 화면 안에서만 보여 준다 */
        '#ch3App .ch3-main #v358MyCard{display:none !important}' +
        '#v358MyCard{margin:0 0 10px;border-radius:20px;overflow:hidden;border:1.5px solid rgba(214,174,80,.55);background:#17181c;box-shadow:0 8px 22px rgba(0,0,0,.35)}' +
        '#v358MyCard .v358MyCardBtn{display:block;width:100%;padding:0;margin:0;border:0;background:transparent;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        '#v358MyCardCanvas{display:block;width:100%;height:auto;aspect-ratio:900/1180}' +
        '#v358MyCardBar{display:flex;align-items:center;gap:8px;padding:8px 10px;background:linear-gradient(135deg,#22232a,#191a1f);border-top:1px solid rgba(214,174,80,.28)}' +
        '#v358MyCardLab{flex:1 1 auto;min-width:0;font-size:12.5px;font-weight:900;color:#f2dc9f;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '#v358MyCardEdit{flex:0 0 auto;min-height:34px;padding:6px 12px;border-radius:999px;border:1.5px solid #e9cf82;background:linear-gradient(140deg,#fff3c4,#f2d274 55%,#d8a63a);color:#3a2a08;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer}' +
        '#v358MyCardEdit:active{transform:scale(.97)}' +
        '#v358CardModal{position:fixed;inset:0;z-index:100020;display:flex;align-items:center;justify-content:center;padding:12px;box-sizing:border-box;background:rgba(8,10,14,.62);font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif}' +
        '#v358CardModal[hidden]{display:none !important}' +
        '#v358CardModal .v358cmCard{width:100%;max-width:430px;max-height:92vh;max-height:92dvh;display:flex;flex-direction:column;background:var(--v-sheet,#fff);color:var(--v-text,#111318);border-radius:22px;overflow:hidden;box-shadow:0 18px 60px rgba(0,0,0,.45)}' +
        'html[data-theme="dark"] #v358CardModal .v358cmCard{--v-sheet:#16191F;--v-text:#F2F4F8;--v-sub:#BAC2CF;--v-line:#292E39;--v-line2:#3B4354;--v-bg:#111419;background:#16191F;color:#F2F4F8}' +
        '#v358CardModal .v358cmHead{flex:0 0 auto;display:flex;align-items:center;gap:8px;padding:13px 14px 8px}' +
        '#v358CardModal .v358cmHead h3{margin:0;flex:1 1 auto;min-width:0;font-size:15.5px;font-weight:900;line-height:1.25}' +
        '#v358CardModal .v358cmX{flex:0 0 auto;width:32px;height:32px;border-radius:999px;border:1px solid var(--v-line,#e2e8f0);background:transparent;color:inherit;font-family:inherit;font-size:14px;font-weight:900;cursor:pointer}' +
        '#v358CardModal .v358cmBody{flex:1 1 auto;min-height:0;overflow-y:auto;-webkit-overflow-scrolling:touch;padding:0 14px 8px}' +
        '#v358CardPreview{display:block;width:100%;max-width:270px;height:auto;margin:2px auto 6px;border-radius:16px;box-shadow:0 10px 26px rgba(0,0,0,.35)}' +
        '#v358CardModal .v358cmHint{margin:0 0 10px;font-size:10.5px;font-weight:700;line-height:1.4;color:var(--v-sub,#64748b);text-align:center}' +
        '#v358CardModal .v358cmField{display:flex;flex-direction:column;gap:4px;margin:0 0 9px}' +
        '#v358CardModal .v358cmField label{font-size:11.5px;font-weight:900;color:var(--v-text,#111318);line-height:1.3}' +
        '#v358CardModal .v358cmField input,#v358CardModal .v358cmField select{width:100%;min-height:40px;padding:8px 11px;box-sizing:border-box;border-radius:11px;border:1.5px solid var(--v-line2,#cbd5e1);background:var(--v-bg,#fff);color:var(--v-text,#111318);font-family:inherit;font-size:13px;font-weight:700}' +
        '#v358CardModal .v358cmCHead{font-size:11.5px;font-weight:900;margin:4px 0 2px}' +
        '#v358CardModal .v358cmCSub{margin:0 0 7px;font-size:10.5px;font-weight:700;line-height:1.4;color:var(--v-sub,#64748b);word-break:keep-all}' +
        '#v358CardModal .v358cmCrow{display:flex;align-items:center;gap:6px;margin:0 0 6px}' +
        '#v358CardModal .v358cmCrow .v358cmClab{flex:0 0 74px;font-size:11px;font-weight:900;line-height:1.25}' +
        '#v358CardModal .v358cmCrow input{flex:1 1 auto;min-width:0;min-height:38px;padding:6px 9px;border-radius:10px;border:1.5px solid var(--v-line2,#cbd5e1);background:var(--v-bg,#fff);color:var(--v-text,#111318);font-family:inherit;font-size:12.5px;font-weight:700}' +
        '#v358CardModal .v358cmOn{flex:0 0 auto;min-width:56px;min-height:34px;padding:5px 8px;border-radius:999px;border:1.5px solid var(--v-line2,#cbd5e1);background:transparent;color:var(--v-sub,#64748b);font-family:inherit;font-size:11px;font-weight:900;cursor:pointer}' +
        '#v358CardModal .v358cmOn.on{border-color:#b45309;background:rgba(245,158,11,.18);color:#92400e}' +
        'html[data-theme="dark"] #v358CardModal .v358cmOn.on{border-color:#fcd34d;background:rgba(245,158,11,.24);color:#fde68a}' +
        '#v358CardModal .v358cmBtns{flex:0 0 auto;display:grid;grid-template-columns:1fr 1fr 1fr;gap:7px;padding:8px 14px calc(12px + env(safe-area-inset-bottom,0px));border-top:1px solid var(--v-line,#e2e8f0)}' +
        '#v358CardModal .v358cmBtn{min-height:46px;padding:8px 4px;border-radius:13px;border:1.5px solid var(--v-line2,#cbd5e1);background:transparent;color:inherit;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer;-webkit-tap-highlight-color:transparent;white-space:nowrap}' +
        '#v358CardModal .v358cmBtn.pri{border-color:#b45309;background:linear-gradient(140deg,#fff3c4,#f2d274 55%,#d8a63a);color:#3a2a08}' +
        '@media (max-width:360px){#v358CardModal .v358cmCrow .v358cmClab{flex-basis:64px;font-size:10.5px}#v358CardModal .v358cmBtn{font-size:10.5px}}' +
        /* v369: 명함 시트(z-index 100020) 위로 토스가 보이게 */
        '#ch3Toast{z-index:100030 !important}';
      (document.head || document.documentElement).appendChild(st);
    }catch(e){}
  }

  /* ---------- 친구 탭 내 명함 카드 ---------- */
  function paintMyCard(root){
    try{
      /* v372: 카드가 아직 DOM 밖(buildMyCard 직후)일 때도 그릴 수 있게 root 안에서 canvas 를 찾는다 —
         QR 모달 「명함」 탭에서 텅 빈 검은 네모로 보이던 버그 수정 */
      var cv = (root && root.querySelector) ? root.querySelector('#v358MyCardCanvas') : el('v358MyCardCanvas');
      if(!cv) return false;
      var ctx = cv.getContext ? cv.getContext('2d') : null; if(!ctx) return false;
      drawCard(ctx, cv.width || 900, cv.height || 1180, loadCard());
      try{ cv.setAttribute('data-v372-drawn', '1'); }catch(e1){}
      return true;
    }catch(e){ return false; }
  }
  /* v367 (#26 후속): 카드 요소를 만들거나(없으면) 갱신해 돌려준다 — 어디에 붙일지는 부르는 쪽이 정한다 */
  function buildMyCard(){
    var w = el('v358MyCard');
    if(!w){
      w = document.createElement('div'); w.id = 'v358MyCard'; w.setAttribute('data-v358-card', '1');
      w.innerHTML = '<button type="button" class="v358MyCardBtn" id="v358MyCardOpen" aria-label="' + esc(t('previewAria')) + '"><canvas id="v358MyCardCanvas" width="900" height="1180"></canvas></button>' +
        '<div class="v358MyCardBar"><span id="v358MyCardLab"></span><button type="button" id="v358MyCardEdit"></button></div>';
      /* v367: 빌드 직후에는 아직 문서에 안 붙어 있어 document.getElementById 가 못 찾는다 → w 안에서 찾는다 */
      var openB = w.querySelector('#v358MyCardOpen'); if(openB) openB.addEventListener('click', function(ev){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(e1){} openEditor(); });
      var editB = w.querySelector('#v358MyCardEdit'); if(editB) editB.addEventListener('click', function(ev){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(e2){} openEditor(); });
    }
    var lab = w.querySelector('#v358MyCardLab'); if(lab) lab.textContent = t('myCard');
    var eb = w.querySelector('#v358MyCardEdit'); if(eb) eb.textContent = t('edit');
    paintMyCard(w);
    return w;
  }
  function injectMyCard(){
    try{
      injectCss();
      var st = ch3state(); if(!st || !st.open) return false;
      if(st.view === 'room') return false;
      if(st.tab !== 'friends') return false;
      var main = qs('#ch3App .ch3-main'); if(!main) return false;
      var mc = main.querySelector('.ch3-mycard'); if(!mc) return false;
      try{ mc.classList.add('v358hidden'); }catch(e0){}
      /* v367 (#26 후속): 친구 추가(QR·명함) 화면 안에 붙어 있으면 그대로 둔다 (메인으로 되돌리지 않는다) */
      var cur = el('v358MyCard');
      var host = el('v363CardHost');
      if(host && cur && host.contains && host.contains(cur)) return true;
      var w = buildMyCard();
      if(!w) return false;
      if(mc.parentNode && w.parentNode !== mc.parentNode) mc.parentNode.insertBefore(w, mc);
      else if(mc.parentNode && w.nextSibling !== mc) mc.parentNode.insertBefore(w, mc);
      return true;
    }catch(e){ return false; }
  }
  /* v367 (#26 후속): 친구 추가(QR·명함) 화면의 호스트 안에 내 명함 카드를 붙인다 */
  function mountInto(hostEl){
    try{
      injectCss();
      if(!hostEl) return false;
      var w = buildMyCard(); if(!w) return false;
      if(w.parentNode !== hostEl) hostEl.appendChild(w);
      /* v372: DOM 에 붙인 뒤 다시 그린다 (캔버스 크기·폰트가 화면에 반영된 상태로) */
      paintMyCard(w);
      try{ setTimeout(function(){ try{ paintMyCard(w); }catch(e0){} }, 60); }catch(e1){}
      return true;
    }catch(e){ return false; }
  }

  /* ---------- 에디터 ---------- */
  var DRAFT = null;
  function ensureEditor(){
    var m = el('v358CardModal'); if(m) return m;
    injectCss();
    m = document.createElement('div'); m.id = 'v358CardModal'; m.hidden = true;
    m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'true');
    var opt = '';
    for(var i = 0; i < COUNTRIES.length; i++) opt += '<option value="' + COUNTRIES[i][0] + '">' + COUNTRIES[i][1] + ' ' + COUNTRIES[i][0] + '</option>';
    m.innerHTML = '<div class="v358cmCard" id="v358cmCard">' +
      '<div class="v358cmHead"><h3 id="v358cmTitle"></h3><button type="button" class="v358cmX" id="v358cmX">✕</button></div>' +
      '<div class="v358cmBody">' +
        '<canvas id="v358CardPreview" width="900" height="1180"></canvas>' +
        '<p class="v358cmHint" id="v358cmHint"></p>' +
        '<div class="v358cmField"><label id="v358cmNameLab" for="v358cmName"></label><input id="v358cmName" maxlength="24" autocomplete="off"></div>' +
        '<div class="v358cmField"><label id="v358cmTagLab" for="v358cmTag"></label><input id="v358cmTag" maxlength="60" autocomplete="off"></div>' +
        '<div class="v358cmField"><label id="v358cmCityLab" for="v358cmCity"></label><input id="v358cmCity" maxlength="28" autocomplete="off"></div>' +
        '<div class="v358cmField"><label id="v358cmCountryLab" for="v358cmCountry"></label><select id="v358cmCountry">' + opt + '</select></div>' +
        '<div class="v358cmCHead" id="v358cmCHead"></div>' +
        '<p class="v358cmCSub" id="v358cmCSub"></p>' +
        '<div id="v358cmContacts"></div>' +
      '</div>' +
      '<div class="v358cmBtns">' +
        '<button type="button" class="v358cmBtn pri" id="v358cmSavePng"></button>' +
        '<button type="button" class="v358cmBtn" id="v358cmDownload"></button>' +
        '<button type="button" class="v358cmBtn" id="v358cmShare"></button>' +
        '<button type="button" class="v358cmBtn" id="v358cmClose" style="grid-column:1 / -1;min-height:40px"></button>' +
      '</div>' +
    '</div>';
    document.body.appendChild(m);
    var cbox = el('v358cmContacts');
    var ch = '';
    for(var j = 0; j < CONTACT_KEYS.length; j++){
      var k = CONTACT_KEYS[j];
      ch += '<div class="v358cmCrow"><span class="v358cmClab" id="v358cmLab_' + k + '"></span>' +
        '<input id="v358cm_' + k + '" maxlength="48" autocomplete="off" inputmode="' + (k === 'email' ? 'email' : (k === 'phone' ? 'tel' : 'text')) + '">' +
        '<button type="button" class="v358cmOn" id="v358cmOn_' + k + '" role="switch" aria-checked="false"></button></div>';
    }
    cbox.innerHTML = ch;
    var wire = function(id, fn){ var n = el(id); if(n) n.addEventListener('click', function(ev){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){} fn(ev); }); };
    wire('v358cmX', function(){ closeEditor(); });
    wire('v358cmClose', function(){ closeEditor(); });
    wire('v358cmSavePng', function(){ saveCardOnly(); });
    wire('v358cmDownload', function(){ savePng(); });
    wire('v358cmShare', function(){ shareCard(); });
    m.addEventListener('click', function(ev){ if(ev && ev.target === m) closeEditor(); });
    var inputs = ['v358cmName', 'v358cmTag', 'v358cmCity'];
    for(var a = 0; a < inputs.length; a++){
      (function(id){ var n = el(id); if(n) n.addEventListener('input', function(){ onDraftInput(id); }); })(inputs[a]);
    }
    var sel = el('v358cmCountry'); if(sel) sel.addEventListener('change', function(){ onDraftInput('v358cmCountry'); });
    for(var b = 0; b < CONTACT_KEYS.length; b++){
      (function(k){
        var inp = el('v358cm_' + k); if(inp) inp.addEventListener('input', function(){ onDraftInput('v358cm_' + k); });
        var tog = el('v358cmOn_' + k); if(tog) tog.addEventListener('click', function(ev){
          try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){}
          if(!DRAFT) DRAFT = loadCard();
          DRAFT.contacts[k].on = !DRAFT.contacts[k].on;
          paintEditor();
        });
      })(CONTACT_KEYS[b]);
    }
    return m;
  }
  function onDraftInput(id){
    if(!DRAFT) return;
    if(id === 'v358cmName') DRAFT.name = String((el(id) || {}).value || '').slice(0, 24);
    else if(id === 'v358cmTag') DRAFT.tagline = String((el(id) || {}).value || '').slice(0, 60);
    else if(id === 'v358cmCity') DRAFT.city = String((el(id) || {}).value || '').slice(0, 28);
    else if(id === 'v358cmCountry') DRAFT.country = String((el(id) || {}).value || 'KR');
    else if(id.indexOf('v358cm_') === 0){ var k = id.slice('v358cm_'.length); if(DRAFT.contacts[k]) DRAFT.contacts[k].id = String((el(id) || {}).value || '').slice(0, 48); }
    paintEditor(true);
  }
  function paintEditor(keepInputs){
    try{
      var m = el('v358CardModal'); if(!m || !DRAFT) return;
      var ttl = el('v358cmTitle'); if(ttl) ttl.textContent = t('cardTitle');
      var h = el('v358cmHint'); if(h) h.textContent = t('liveHint');
      var lab = function(id, key){ var n = el(id); if(n) n.textContent = t(key); };
      lab('v358cmNameLab', 'name'); lab('v358cmTagLab', 'tagline'); lab('v358cmCityLab', 'city'); lab('v358cmCountryLab', 'country');
      lab('v358cmCHead', 'contacts'); lab('v358cmCSub', 'contactsHint');
      var ph = function(id, key){ var n = el(id); if(n && !keepInputs) n.placeholder = t(key); };
      ph('v358cmName', 'namePh'); ph('v358cmTag', 'tagPh'); ph('v358cmCity', 'cityPh');
      if(!keepInputs){
        var v = function(id, val){ var n = el(id); if(n && document.activeElement !== n) n.value = val == null ? '' : val; };
        v('v358cmName', DRAFT.name); v('v358cmTag', DRAFT.tagline); v('v358cmCity', DRAFT.city);
        var sel = el('v358cmCountry'); if(sel) sel.value = DRAFT.country || 'KR';
        for(var i = 0; i < CONTACT_KEYS.length; i++){
          var k = CONTACT_KEYS[i];
          lab('v358cmLab_' + k, k);
          var inp = el('v358cm_' + k); if(inp && document.activeElement !== inp) inp.value = (DRAFT.contacts[k] && DRAFT.contacts[k].id) || '';
        }
      }
      for(var j = 0; j < CONTACT_KEYS.length; j++){
        var k2 = CONTACT_KEYS[j];
        var tg = el('v358cmOn_' + k2); if(tg){ var on = !!(DRAFT.contacts[k2] && DRAFT.contacts[k2].on); tg.textContent = on ? t('on') : t('off'); tg.setAttribute('aria-checked', on ? 'true' : 'false'); if(on) tg.classList.add('on'); else tg.classList.remove('on'); }
      }
      var sp = el('v358cmSavePng'); if(sp) sp.textContent = t('saveOnly');
      var dl = el('v358cmDownload'); if(dl) dl.textContent = t('savePng');
      var sh = el('v358cmShare'); if(sh) sh.textContent = t('share');
      var cl = el('v358cmClose'); if(cl) cl.textContent = t('close');
      var x = el('v358cmX'); if(x) x.setAttribute('aria-label', t('close'));
      var pv = el('v358CardPreview');
      if(pv && pv.getContext) drawCard(pv.getContext('2d'), 900, 1180, DRAFT);
    }catch(e){}
  }
  function openEditor(){
    try{
      DRAFT = loadCard();
      var m = ensureEditor(); m.hidden = false;
      paintEditor(false);
      return true;
    }catch(e){ return false; }
  }
  function closeEditor(){
    try{
      if(DRAFT){ saveCard(DRAFT); }
      var m = el('v358CardModal'); if(m) m.hidden = true;
      try{ paintMyCard(); }catch(e0){}
      try{ if(window.jb347Ch3 && typeof window.jb347Ch3.afterRender === 'function') window.jb347Ch3.afterRender(); }catch(e1){}
    }catch(e){}
    return true;
  }
  function fileName(){
    var c = loadCard(); var nm = String(c.name || 'june-bee').replace(/[^\w가-힣-]+/g, '').slice(0, 16) || 'june-bee';
    return 'june-bee-card-' + nm + '.png';
  }
  /* v369: 「저장」 = 앱 안에 명함 저장만 (사진 내보내기는 「⬇️ 내려받기」= savePng) */
  function saveCardOnly(){
    try{
      if(DRAFT) saveCard(DRAFT);
      toast(t('savedCard'));
      return true;
    }catch(e){ toast(t('saveFail')); return false; }
  }
  function savePng(){
    try{
      if(DRAFT) saveCard(DRAFT);
      var url = renderPng(1080); var name = fileName();
      var saved = false;
      try{
        var b = window.AndroidBridge;
        if(b && typeof b.savePngToGallery === 'function'){ var r = String(b.savePngToGallery(url, name) || ''); if(r.indexOf('ok') === 0) saved = true; }
      }catch(eA){}
      if(!saved){
        try{
          var a = document.createElement('a'); a.href = url; a.download = name; a.style.position = 'fixed'; a.style.left = '-9999px';
          (document.body || document.documentElement).appendChild(a); a.click();
          setTimeout(function(){ try{ if(a.parentNode) a.parentNode.removeChild(a); }catch(e0){} }, 500);
        }catch(eB){}
      }
      toast(t('downloaded'));
      return true;
    }catch(eC){ toast(t('saveFail')); return false; }
  }
  function shareCard(){
    try{
      if(DRAFT) saveCard(DRAFT);
      var name = fileName();
      var text = (function(){ var c = loadCard(); return (c.name || 'June bee') + (c.tagline ? ' · ' + c.tagline : '') + ' · ' + inviteLink(); })();
      var png = renderPng(1080);
      var done = false;
      /* v369: 앱에서는 AndroidBridge.shareImage(pngDataUrl, text) 먼저 — 카톡·문자 등 다른 앱 공유 시트로 이미지+글 보내기 */
      try{
        var B = window.AndroidBridge;
        if(B && typeof B.shareImage === 'function'){
          var sr = String(B.shareImage(png, text) || '');
          if(sr === 'ok'){ toast(t('shared')); return true; }
        }
      }catch(eA){}
      try{
        if(navigator && typeof navigator.share === 'function'){
          if(typeof File === 'function' && typeof navigator.canShare === 'function'){
            try{
              var bin = atob(png.split(',')[1]); var arr = new Uint8Array(bin.length); for(var i = 0; i < bin.length; i++) arr[i] = bin.charCodeAt(i);
              var file = new File([arr], name, { type:'image/png' });
              if(navigator.canShare({ files:[file] })){
                navigator.share({ files:[file], title:'June bee', text:text }).then(function(){ done = true; }, function(){});
                return true;
              }
            }catch(eF){}
          }
          try{ navigator.share({ title:'June bee', text:text, url:inviteLink() }); return true; }catch(eS){}
        }
      }catch(eN){}
      if(!done){
        try{ if(navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text); }catch(eC){}
        toast(t('shareCopy'));
        return true;
      }
    }catch(e){ toast(t('shareFail') || t('saveFail')); return false; }
  }

  /* ---------- afterRender 훅 + 틱 ---------- */
  var hooked = false;
  function tryInject(){ try{ return injectMyCard(); }catch(e){ return false; } }
  function init(){
    try{ injectCss(); }catch(e0){}
    try{ document.addEventListener('keydown', function(ev){ if(ev && (ev.key === 'Escape' || ev.keyCode === 27)){ var m = el('v358CardModal'); if(m && !m.hidden) closeEditor(); } }); }catch(e1){}
    try{ document.addEventListener('change', function(ev){ try{ if(ev && ev.target && ev.target.id === 'uiLangSel'){ setTimeout(function(){ try{ paintEditor(false); tryInject(); }catch(e){} }, 420); } }catch(e2){} }, true); }catch(e3){}
    try{
      setInterval(function(){
        try{ if(typeof window.v338PollSkip === 'function' && window.v338PollSkip('v358Card')) return; }catch(eP){}
        var a = el('ch3App'); if(a && !a.hidden){ var st = ch3state(); if(st && st.open && st.view !== 'room' && st.tab === 'friends'){ tryInject(); } }
      }, 600);
    }catch(e4){}
  }
  try{
    if(typeof window !== 'undefined'){
      window.jb358Card = {
        version: VERSION, T: T, t: t, load: loadCard, save: saveCard, data: function(){ return loadCard(); }, airPayload: airPayload,
        normalize: normalize, publicContacts: publicContacts, open: openEditor, close: closeEditor, paint: paintMyCard, inject: injectMyCard, mountInto: mountInto,
        drawCard: drawCard, renderPng: renderPng, savePng: savePng, saveCardOnly: saveCardOnly, share: shareCard, flagOf: flagOf, inviteLink: inviteLink,
        LS_CARD: LS_CARD, CONTACT_KEYS: CONTACT_KEYS,
        _draft: function(){ return DRAFT; }, _hideMyCardRestore: function(){ var mc = qs('#ch3App .ch3-main .ch3-mycard'); if(mc) mc.classList.remove('v358hidden'); }
      };
    }
  }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eI){}
})();
