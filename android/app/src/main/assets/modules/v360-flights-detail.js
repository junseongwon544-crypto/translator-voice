/* =====================================================================
   v360 ✈️ 항공권 노선 상세 시트 · 🔔 가격 알림 모달 · 켜 둔 알림 목록 (modules/v360-flights-detail.js)
     · 특가 카드 탭 → 노선 상세 바텀시트: 헤더 `부산 ⇄ 푸꾸옥` · 날짜 칩 가로 스크롤(출발일별 묶음 · 최저가)
       · 편 카드: 출발 → 도착(+1) · 소요 시간 · 직항/경유 n회 · 항공사·편명 · 왕복·기간 · -39% · 평균가
         · 큰 가격 · [🔔 가격 알림] · [예약하기 →](linkedUrl = locale·currency 부착 · 외부 창)
       · departure_at/return_at/duration_to/airline/flight_number 필드가 없으면 시각·항공사 줄은 숨김
     · 🔔 가격 알림 모달 (Trip.com 스타일): 노선·현재 최저가 · 목표가 슬라이더(최저~평균) · 기본값 = 현재 최저가 -5%
       · "목표가 미만이면 알려드려요 · 하루 몇 번 확인해요" · [가격 알림 설정] [나중에]
       · 저장: localStorage jb360_flight_alerts_v1 + AndroidBridge.setFlightPriceAlerts(json) (SharedPreferences → FlightPriceAlertWorker)
       · 저장되면 토스트 "목표가 아래로 떨어지면 알려드릴게요" · 알림 권한은 기존 requestNotificationPermission() 재사용
     · ⚙️ 설정(#setModal)에 `🔔 항공권 가격 알림` 칸 — 켜 둔 알림 목록 확인·해제
     · 알림 탭(네이티브) → window.jb360OpenFlights(origin, dest, departDate) → 특가 목록 + 상세 시트 열기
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
    close:{ko:'닫기', en:'Close', ja:'閉じる', zh:'关闭', th:'ปิด', vi:'Đóng', es:'Cerrar', ru:'Закрывать'},
    book:{ko:'예약하기 →', en:'Book →', ja:'予約する →', zh:'预订 →', th:'จองเลย →', vi:'Đặt vé →', es:'Reservar →', ru:'Забронировать →'},
    alertBtn:{ko:'🔔 가격 알림', en:'🔔 Price alert', ja:'🔔 価格アラート', zh:'🔔 价格提醒', th:'🔔 แจ้งเตือนราคา', vi:'🔔 Báo giá', es:'🔔 Alerta de precio', ru:'🔔 Оповещение о цене'},
    alertTitle:{ko:'더 저렴한 요금을 찾고 계세요?', en:'Looking for a lower fare?', ja:'もっと安い運賃をお探しですか？', zh:'想找更便宜的票价吗？', th:'กำลังมองหาราคาที่ถูกกว่านี้อยู่ไหม?', vi:'Bạn đang tìm giá rẻ hơn?', es:'¿Buscas una tarifa más baja?', ru:'Ищете более низкий тариф?'},
    alertLine:{ko:'요금이 {p} 미만일 때 알림 받기', en:'Alert me when the fare drops below {p}', ja:'運賃が{p}未満になったら通知', zh:'票价低于{p}时提醒我', th:'แจ้งเตือนเมื่อราคาต่ำกว่า {p}', vi:'Báo khi giá vé dưới {p}', es:'Avisarme cuando la tarifa baje de {p}', ru:'Сообщите мне, когда стоимость проезда упадет ниже {p}'},
    alertSub:{ko:'목표가 미만이면 알려드려요 · 하루 몇 번 확인해요 (폰 절전 설정에 따라 조금 늦을 수 있어요)', en:'We alert you below your target · checked a few times a day (can be a little late with battery saver on)', ja:'目標価格を下回ったらお知らせします · 1日数回確認します（省電力設定により少し遅れることがあります）', zh:'低于目标价时会通知您 · 每天检查几次（省电模式下可能稍有延迟）', th:'จะแจ้งเมื่อต่ำกว่าเป้าหมาย · ตรวจวันละไม่กี่ครั้ง (โหมดประหยัดแบตอาจล่าช้าเล็กน้อย)', vi:'Sẽ báo khi giá dưới mức mục tiêu · kiểm tra vài lần mỗi ngày (chế độ tiết kiệm pin có thể chậm hơn)', es:'Te avisamos si baja de tu objetivo · comprobamos unas veces al día (con ahorro de batería puede retrasarse)', ru:'Мы предупреждаем вас о достижении целевой отметки · проверяется несколько раз в день (может быть немного поздно, если включен режим экономии заряда батареи)'},
    alertRoute:{ko:'{route} · 현재 최저가 {p}', en:'{route} · lowest now {p}', ja:'{route} · 現在の最安 {p}', zh:'{route} · 当前最低价 {p}', th:'{route} · ราคาต่ำสุดตอนนี้ {p}', vi:'{route} · rẻ nhất hiện tại {p}', es:'{route} · mínimo actual {p}', ru:'{route} · самая низкая сейчас {p}'},
    alertSet:{ko:'가격 알림 설정', en:'Set price alert', ja:'価格アラートを設定', zh:'设置价格提醒', th:'ตั้งแจ้งเตือนราคา', vi:'Đặt báo giá', es:'Crear alerta de precio', ru:'Установить оповещение о цене'},
    later:{ko:'나중에', en:'Later', ja:'あとで', zh:'以后', th:'ไว้ทีหลัง', vi:'Để sau', es:'Más tarde', ru:'Позже'},
    rangeAria:{ko:'목표가 선택', en:'Choose target price', ja:'目標価格を選ぶ', zh:'选择目标价', th:'เลือกเป้าหมายราคา', vi:'Chọn giá mục tiêu', es:'Elegir precio objetivo', ru:'Выберите целевую цену'},
    savedToast:{ko:'목표가 아래로 떨어지면 알려드릴게요', en:'We\'ll let you know when it drops below your target', ja:'目標価格を下回ったらお知らせします', zh:'低于目标价时会通知您', th:'จะแจ้งให้ทราบเมื่อราคาต่ำกว่าเป้าหมาย', vi:'Chúng tôi sẽ báo khi giá xuống dưới mức mục tiêu', es:'Te avisaremos cuando baje de tu precio objetivo', ru:'Мы сообщим вам, когда он упадет ниже вашей цели.'},
    removedToast:{ko:'가격 알림을 꺼뒀어요', en:'Price alert turned off', ja:'価格アラートをオフにしました', zh:'已关闭价格提醒', th:'ปิดการแจ้งเตือนราคาแล้ว', vi:'Đã tắt báo giá', es:'Alerta de precio desactivada', ru:'Оповещение о цене отключено'},
    settingsHead:{ko:'🔔 항공권 가격 알림', en:'🔔 Flight price alerts', ja:'🔔 航空券の価格アラート', zh:'🔔 机票价格提醒', th:'🔔 แจ้งเตือนราคาตั๋วเครื่องบิน', vi:'🔔 Báo giá vé máy bay', es:'🔔 Alertas de precio de vuelos', ru:'🔔 Оповещения о ценах на авиабилеты'},
    settingsEmpty:{ko:'켜 둔 가격 알림이 없어요', en:'No price alerts set', ja:'設定中の価格アラートはありません', zh:'没有开启的价格提醒', th:'ยังไม่มีการแจ้งเตือนราคา', vi:'Chưa có báo giá nào', es:'No hay alertas de precio activas', ru:'Оповещения о ценах не настроены'},
    settingsRemove:{ko:'해제', en:'Remove', ja:'解除', zh:'解除', th:'ยกเลิก', vi:'Bỏ', es:'Quitar', ru:'Удалять'},
    settingsTarget:{ko:'목표 {p}', en:'Target {p}', ja:'目標 {p}', zh:'目标 {p}', th:'เป้าหมาย {p}', vi:'Mục tiêu {p}', es:'Objetivo {p}', ru:'Цель {p}'},
    settingsNote:{ko:'하루 몇 번 확인해요 · 폰 절전 설정에 따라 알림이 조금 늦을 수 있어요', en:'Checked a few times a day · may be a little late with battery saver on', ja:'1日数回確認します · 省電力設定により少し遅れることがあります', zh:'每天检查几次 · 省电模式下可能稍有延迟', th:'ตรวจวันละไม่กี่ครั้ง · โหมดประหยัดแบตอาจล่าช้าเล็กน้อย', vi:'Kiểm tra vài lần mỗi ngày · chế độ tiết kiệm pin có thể chậm hơn', es:'Comprobamos unas veces al día · con ahorro de batería puede retrasarse', ru:'Проверено несколько раз в день · может быть немного поздно из-за включенной экономии заряда батареи'},
    saved:{ko:'저장됨', en:'Saved', ja:'保存済み', zh:'已保存', th:'บันทึกแล้ว', vi:'Đã lưu', es:'Guardado', ru:'Сохранено'}
  };
  function t(k, vars){
    var s = L(T[k] || {}) || k;
    if(vars){ for(var x in vars){ if(Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); } }
    return s;
  }
  function esc(s){ return String(s == null ? '' : s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
  function el(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function lsGet(k){ try{ return String(localStorage.getItem(k) || ''); }catch(e){ return ''; } }
  function lsSet(k, v){ try{ localStorage.setItem(k, String(v)); }catch(e){} }
  function toast(m){
    try{ if(typeof window.v215Toast === 'function'){ window.v215Toast(m); return; } }catch(e0){}
    try{ if(typeof window.v234Toast === 'function'){ window.v234Toast(m); return; } }catch(e1){}
    try{ if(typeof window.toast === 'function'){ window.toast(m); return; } }catch(e2){}
    try{
      var d = el('v360Toast');
      if(!d){ d = document.createElement('div'); d.id = 'v360Toast'; d.className = 'v360toast'; document.body.appendChild(d); }
      d.textContent = String(m || ''); d.style.display = 'block';
      setTimeout(function(){ try{ d.style.display = 'none'; }catch(e3){} }, 2400);
    }catch(e4){}
  }
  function fl(){ try{ return window.jb347Flights || null; }catch(e){ return null; } }
  function fCity(c){ var f = fl(); return (f && f.cityName) ? f.cityName(c) : String(c || ''); }
  function fMoney(n){ var f = fl(); return (f && f.fmtMoney) ? f.fmtMoney(n) : String(Math.round(Number(n) || 0)); }
  function fLinked(u){ var f = fl(); return (f && f.linkedUrl) ? f.linkedUrl(u) : String(u || ''); }
  function fDrop(d){
    var f = fl();
    if(f && f.dropOf){ var v = f.dropOf(d); if(v !== null && v !== undefined) return Number(v); }
    try{ if(d && d.dropPct != null && d.dropPct !== ''){ var n = Number(d.dropPct); if(isFinite(n)) return n; } }catch(e){}
    return null;
  }
  function fPctText(p){ var f = fl(); return (f && f.pctText) ? f.pctText(p) : String(Math.round(Number(p) || 0)); }
  function fTimes(d){ var f = fl(); return (f && f.flightTimes) ? f.flightTimes(d) : null; }
  function fDur(n){ var f = fl(); return (f && f.fmtDuration) ? f.fmtDuration(n) : ''; }
  function fAir(d){ var f = fl(); return (f && f.airlineText) ? f.airlineText(d) : ''; }
  function fFmtDay(s){ var f = fl(); return (f && f.fmtDay) ? f.fmtDay(s) : String(s || ''); }
  function fPeriod(d){ var f = fl(); return (f && f.periodText) ? f.periodText(d) : ''; }
  function fTrip(d){ var f = fl(); return (f && f.tripLabel) ? f.tripLabel(d) : (d && d.returnDate ? '왕복' : '편도'); }
  function fText(k, vars){ var f = fl(); return (f && f.t) ? f.t(k, vars) : ''; }

  var LS_ALERTS = 'jb360_flight_alerts_v1';
  var STATE = { dest:'', origin:'PUS', dateKey:'', deal:null, shown:[], alertDeal:null, alertRange:null, alertTarget:0 };
  var detailModal = null, alertModal = null, inited = false;

  function dateKeyOf(d){ return String((d && d.departDate) || '').slice(0, 10); }
  function originOf(d){ return String((d && d.origin) || STATE.origin || 'PUS').toUpperCase(); }
  function destOf(d){ return String((d && d.destination) || STATE.dest || '').toUpperCase(); }

  /* ---------- CSS ---------- */
  function ensureCss(){
    try{
      if(el('v360FlightsCss')) return;
      var st = document.createElement('style'); st.id = 'v360FlightsCss';
      st.textContent =
        /* 노선 상세 바텀시트 */
        '#v360Detail{position:fixed;inset:0;z-index:2620;display:flex;align-items:flex-end;justify-content:center;box-sizing:border-box;background:rgba(8,12,22,.52);font-family:inherit}' +
        '#v360Detail[hidden]{display:none !important}' +
        'body.v360FlightOpen #ch3Launcher{display:none !important}' +
        '#v360dsCard{width:min(460px,100%);max-height:88vh;max-height:88dvh;display:flex;flex-direction:column;box-sizing:border-box;border-radius:22px 22px 0 0;border:1.5px solid var(--line,#e2e8f0);border-bottom:0;background:var(--card,#fff);color:var(--ink,#0f172a);box-shadow:0 -12px 40px rgba(8,12,22,.32);overflow:hidden}' +
        'html[data-theme="dark"] #v360dsCard{background:#1b2029;border-color:rgba(255,255,255,.14)}' +
        '#v360dsHead{flex:0 0 auto;display:flex;align-items:center;gap:8px;padding:14px 14px 8px;min-width:0}' +
        '#v360dsTitle{margin:0;flex:1 1 auto;min-width:0;font-size:17px;font-weight:900;line-height:1.25;letter-spacing:-.2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '#v360dsX{flex:0 0 auto;width:32px;height:32px;border-radius:999px;border:1px solid var(--line,#e2e8f0);background:var(--bg,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:14px;font-weight:900;cursor:pointer;touch-action:manipulation;-webkit-tap-highlight-color:transparent}' +
        '#v360dsChips{flex:0 0 auto;display:flex;gap:6px;padding:0 14px 10px;overflow-x:auto;-webkit-overflow-scrolling:touch;overscroll-behavior-x:contain;touch-action:pan-x;scrollbar-width:none}' +
        '#v360dsChips::-webkit-scrollbar{display:none}' +
        '.v360dsChip{flex:0 0 auto;min-width:84px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;padding:8px 10px;border-radius:12px;border:1.5px solid var(--line,#e2e8f0);background:var(--bg,#fff);color:var(--ink,#0f172a);font-family:inherit;cursor:pointer;touch-action:manipulation;-webkit-tap-highlight-color:transparent}' +
        '.v360dsChip b{font-size:12.5px;font-weight:900;line-height:1.2;white-space:nowrap}' +
        '.v360dsChip small{font-size:11px;font-weight:900;color:#1d4ed8;line-height:1.2;white-space:nowrap}' +
        'html[data-theme="dark"] .v360dsChip small{color:#93c5fd}' +
        '.v360dsChip.on{background:#2563eb;border-color:#2563eb;color:#fff}' +
        '.v360dsChip.on small{color:#dbeafe}' +
        '#v360dsBody{flex:1 1 auto;min-height:0;overflow-y:auto;-webkit-overflow-scrolling:touch;overscroll-behavior:contain;padding:0 14px 12px}' +
        '.v360dsDeal{display:flex;flex-direction:column;gap:6px;box-sizing:border-box;margin:0 0 9px;padding:12px 12px 11px;border-radius:16px;border:1px solid var(--line,#e2e8f0);background:var(--bg,#fff)}' +
        'html[data-theme="dark"] .v360dsDeal{background:rgba(255,255,255,.03);border-color:rgba(255,255,255,.12)}' +
        '.v360dsTop{display:flex;align-items:center;gap:6px;min-width:0}' +
        '.v360dsTag{flex:0 0 auto;padding:2px 7px;border-radius:999px;background:#dbeafe;color:#1d4ed8;font-size:10.5px;font-weight:900;white-space:nowrap}' +
        'html[data-theme="dark"] .v360dsTag{background:#1e3a8a;color:#dbeafe}' +
        '.v360dsPer{flex:1 1 auto;min-width:0;font-size:11px;font-weight:800;color:var(--sub,#64748b);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '.v360dsDrop{flex:0 0 auto;padding:2px 8px;border-radius:999px;background:#fee2e2;color:#b91c1c;font-size:12px;font-weight:900;line-height:1.25;white-space:nowrap}' +
        'html[data-theme="dark"] .v360dsDrop{background:#4c1d1d;color:#fecaca}' +
        '.v360dsTimes{display:flex;align-items:center;gap:6px;min-width:0}' +
        '.v360dsT{flex:0 0 auto;display:flex;flex-direction:column;align-items:flex-start;gap:1px;min-width:0}' +
        '.v360dsTr{align-items:flex-end;text-align:right}' +
        '.v360dsT b{font-size:20px;font-weight:900;line-height:1.1;letter-spacing:-.3px;white-space:nowrap}' +
        '.v360dsT b sup{font-size:11px;font-weight:900;color:#dc2626;margin-left:1px;vertical-align:super}' +
        'html[data-theme="dark"] .v360dsT b sup{color:#fca5a5}' +
        '.v360dsT small{font-size:10.5px;font-weight:800;color:var(--sub,#64748b);white-space:nowrap;max-width:96px;overflow:hidden;text-overflow:ellipsis}' +
        '.v360dsMid{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;align-items:center;gap:2px;padding:0 2px}' +
        '.v360dsMid span{font-size:10.5px;font-weight:800;color:var(--sub,#64748b);white-space:nowrap}' +
        '.v360dsMid em{font-size:10.5px;font-weight:900;font-style:normal;color:var(--sub,#64748b);white-space:nowrap}' +
        '.v360dsLine{display:block;width:100%;height:1.5px;border-radius:999px;background:var(--line,#cbd5e1)}' +
        '.v360dsAir{font-size:11.5px;font-weight:800;color:var(--ink,#0f172a);line-height:1.35}' +
        '.v360dsAvg{font-size:11.5px;font-weight:800;color:var(--sub,#64748b);line-height:1.35}' +
        '.v360dsPriceRow{display:flex;align-items:baseline;justify-content:space-between;gap:8px;min-width:0}' +
        '.v360dsPrice{font-size:22px;font-weight:900;letter-spacing:-.4px;white-space:nowrap}' +
        '.v360dsTrip{font-size:11px;font-weight:800;color:var(--sub,#64748b);white-space:nowrap}' +
        '.v360dsBtns{display:flex;gap:7px;margin-top:2px}' +
        '.v360dsBtn{flex:1 1 0;min-width:0;min-height:42px;padding:8px 10px;border-radius:12px;border:1.5px solid var(--line,#e2e8f0);background:var(--card,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;touch-action:manipulation;-webkit-tap-highlight-color:transparent}' +
        '.v360dsBtn.bell{border-color:#93c5fd;background:#eff6ff;color:#1d4ed8}' +
        'html[data-theme="dark"] .v360dsBtn.bell{background:#172554;border-color:#3b82f6;color:#dbeafe}' +
        '.v360dsBtn.book{border-color:#2563eb;background:#2563eb;color:#fff}' +
        '.v360dsBtn:active{transform:scale(.985)}' +
        '#v360dsFoot{flex:0 0 auto;padding:8px 14px calc(10px + env(safe-area-inset-bottom,0px));border-top:1px solid var(--line,#e2e8f0)}' +
        '#v360dsNote{margin:0;font-size:10.5px;font-weight:700;color:var(--sub,#64748b);line-height:1.4;word-break:keep-all}' +
        /* 🔔 가격 알림 모달 */
        '#v360AlertModal{position:fixed;inset:0;z-index:2630;display:flex;align-items:center;justify-content:center;padding:16px;box-sizing:border-box;background:rgba(8,12,22,.56);font-family:inherit}' +
        '#v360AlertModal[hidden]{display:none !important}' +
        '#v360alCard{width:min(340px,100%);box-sizing:border-box;padding:22px 18px 18px;border-radius:20px;background:var(--card,#fff);color:var(--ink,#0f172a);box-shadow:0 18px 60px rgba(0,0,0,.4);text-align:center}' +
        'html[data-theme="dark"] #v360alCard{background:#1b2029;border:1.5px solid rgba(255,255,255,.14)}' +
        '#v360alIco{width:48px;height:48px;margin:0 auto 10px;border-radius:999px;display:flex;align-items:center;justify-content:center;font-size:23px;background:linear-gradient(150deg,#dbeafe,#bfdbfe)}' +
        'html[data-theme="dark"] #v360alIco{background:linear-gradient(150deg,#1e3a8a,#1d4ed8)}' +
        '#v360alTitle{margin:0 0 10px;font-size:17px;font-weight:900;line-height:1.3;letter-spacing:-.2px;word-break:keep-all}' +
        '#v360alLine{margin:0 0 8px;font-size:14px;font-weight:900;line-height:1.4;word-break:keep-all}' +
        '#v360alPrice{color:#2563eb;font-weight:900}' +
        'html[data-theme="dark"] #v360alPrice{color:#93c5fd}' +
        '#v360alSub{margin:0 0 6px;font-size:11px;font-weight:700;line-height:1.45;color:var(--sub,#64748b);word-break:keep-all}' +
        '#v360alRoute{margin:0 0 10px;font-size:11.5px;font-weight:900;color:var(--ink,#0f172a);line-height:1.4}' +
        '#v360alRange{width:100%;height:28px;margin:0;accent-color:#2563eb;cursor:pointer;touch-action:manipulation}' +
        '.v360alEnds{display:flex;justify-content:space-between;gap:8px;margin:-2px 0 12px;font-size:10.5px;font-weight:800;color:var(--sub,#64748b)}' +
        '#v360alSet{width:100%;min-height:48px;border-radius:12px;border:0;background:#2563eb;color:#fff;font-family:inherit;font-size:15px;font-weight:900;cursor:pointer;touch-action:manipulation;-webkit-tap-highlight-color:transparent}' +
        '#v360alSet:active{transform:scale(.985)}' +
        '#v360alLater{width:100%;min-height:44px;margin-top:8px;border-radius:12px;border:1.5px solid var(--line,#cbd5e1);background:var(--card,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:14px;font-weight:900;cursor:pointer;touch-action:manipulation;-webkit-tap-highlight-color:transparent}' +
        /* ⚙️ 설정 알림 목록 */
        '#v360AlertBox{margin:2px 0 10px;padding:10px 11px;border-radius:15px;border:1.5px solid var(--line,#e2e8f0);background:var(--bg,#fff);box-sizing:border-box}' +
        'html[data-theme="dark"] #v360AlertBox{background:rgba(255,255,255,.03);border-color:rgba(255,255,255,.14)}' +
        '#v360AlertBox .v360abTop{display:flex;align-items:center;gap:8px}' +
        '#v360AlertBox .v360abHead{flex:1 1 auto;min-width:0;font-size:13px;font-weight:900;color:var(--ink,#0f172a);line-height:1.3}' +
        '#v360AlertBox .v360abRow{display:flex;align-items:center;gap:6px;margin-top:7px;padding:8px 9px;border-radius:11px;border:1px solid var(--line,#e2e8f0);background:var(--card,#fff);min-width:0}' +
        'html[data-theme="dark"] #v360AlertBox .v360abRow{background:rgba(255,255,255,.04)}' +
        '#v360AlertBox .v360abInfo{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;gap:1px}' +
        '#v360AlertBox .v360abRoute{font-size:12px;font-weight:900;line-height:1.3;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '#v360AlertBox .v360abTarget{font-size:11px;font-weight:800;color:#1d4ed8;line-height:1.3;white-space:nowrap}' +
        'html[data-theme="dark"] #v360AlertBox .v360abTarget{color:#93c5fd}' +
        '#v360AlertBox .v360abDel{flex:0 0 auto;min-height:30px;padding:5px 10px;border-radius:999px;border:1.5px solid var(--line,#e2e8f0);background:var(--card,#fff);color:var(--sub,#64748b);font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer;touch-action:manipulation}' +
        '#v360AlertBox .v360abNote{margin:6px 1px 0;font-size:10.5px;font-weight:700;line-height:1.45;color:var(--sub,#64748b);word-break:keep-all}' +
        '#v360AlertBox .v360abEmpty{margin:6px 1px 0;font-size:11.5px;font-weight:800;line-height:1.4;color:var(--sub,#64748b)}' +
        '.v360toast{position:fixed;left:50%;bottom:calc(84px + env(safe-area-inset-bottom,0px));transform:translateX(-50%);z-index:2700;max-width:86vw;padding:10px 14px;border-radius:999px;background:rgba(15,23,42,.92);color:#fff;font-family:inherit;font-size:12px;font-weight:800;line-height:1.35;text-align:center;box-shadow:0 8px 26px rgba(0,0,0,.3)}';
      (document.head || document.documentElement).appendChild(st);
    }catch(e){}
  }

  /* ---------- 노선 상세 시트 ---------- */
  function ensureDetailDom(){
    if(detailModal && detailModal.parentNode) return detailModal;
    ensureCss();
    if(typeof document === 'undefined' || !document.body) return null;
    detailModal = document.createElement('div');
    detailModal.id = 'v360Detail'; detailModal.hidden = true;
    detailModal.setAttribute('role', 'dialog'); detailModal.setAttribute('aria-modal', 'true'); detailModal.setAttribute('aria-labelledby', 'v360dsTitle');
    detailModal.innerHTML =
      '<div id="v360dsCard">' +
        '<div id="v360dsHead"><h3 id="v360dsTitle"></h3><button type="button" id="v360dsX" aria-label="' + esc(t('close')) + '">✕</button></div>' +
        '<div id="v360dsChips"></div>' +
        '<div id="v360dsBody"></div>' +
        '<div id="v360dsFoot"><p id="v360dsNote"></p></div>' +
      '</div>';
    document.body.appendChild(detailModal);
    el('v360dsX').addEventListener('click', function(){ close(); });
    detailModal.addEventListener('click', function(ev){ if(ev && ev.target === detailModal) close(); });
    var chips = el('v360dsChips');
    chips.addEventListener('click', function(ev){
      var n = ev && ev.target, d = 0;
      while(n && d < 5){ try{ if(n.getAttribute){ var k = n.getAttribute('data-v360-date'); if(k !== null && k !== undefined && k !== ''){ STATE.dateKey = k; paintDetail(); return; } } }catch(e0){} n = n.parentNode; d++; }
    });
    var body = el('v360dsBody');
    body.addEventListener('click', function(ev){
      var n = ev && ev.target, d = 0;
      while(n && d < 6){
        try{
          if(n.getAttribute){
            var a = n.getAttribute('data-v360-open-alert');
            if(a !== null && a !== ''){ var da = STATE.shown[Number(a)]; if(da) openAlert(da); return; }
            var b = n.getAttribute('data-v360-book');
            if(b !== null && b !== ''){ var db = STATE.shown[Number(b)]; if(db) openLink(fLinked(db.link)); return; }
          }
        }catch(e0){}
        n = n.parentNode; d++;
      }
    });
    return detailModal;
  }
  function groupsFor(dest){
    var f = fl();
    var all = [];
    try{ if(f && f.visibleDeals) all = f.visibleDeals() || []; else if(f && f.state) all = (f.state().deals || []); }catch(e){ all = []; }
    var mine = [];
    for(var i = 0; i < all.length; i++){
      var d = all[i]; if(!d) continue;
      if(String(d.destination || '').toUpperCase() === dest) mine.push(d);
    }
    if(!mine.length && STATE.deal) mine = [STATE.deal];
    var groups = {}, order = [];
    for(var j = 0; j < mine.length; j++){
      var g = mine[j];
      var k = dateKeyOf(g);
      if(!groups[k]){ groups[k] = { key:k, date:k, items:[], min:Infinity }; order.push(k); }
      groups[k].items.push(g);
      var pr = Number(g.price) || 0;
      if(pr > 0 && pr < groups[k].min) groups[k].min = pr;
    }
    order.sort(function(x, y){
      if(!x && !y) return 0; if(!x) return 1; if(!y) return -1;
      return x < y ? -1 : (x > y ? 1 : 0);
    });
    return { groups:groups, order:order };
  }
  function discountAvgHtml(d){
    var pct = fDrop(d);
    var avgN = Number(d.avgPrice);
    var hasAvg = d.avgPrice != null && d.avgPrice !== '' && isFinite(avgN) && avgN > 0;
    var parts = [];
    if(pct !== null && pct > 0) parts.push(esc(fText('drop', { p: fPctText(pct) })));
    if(hasAvg) parts.push(esc(fText('avg', { p: fMoney(avgN) })));
    return parts.join(' · ');
  }
  function cardHtml(d, idx){
    var dest = destOf(d), org = originOf(d);
    var stops = Number(d.changes) || 0;
    var stopsTxt = stops ? fText('stops', { n: stops }) : fText('direct');
    var ft = fTimes(d);
    var air = fAir(d);
    var pct = fDrop(d);
    var per = fPeriod(d) + (fPeriod(d) ? ' · ' : '') + fTrip(d);
    var h = '<div class="v360dsDeal" data-v360-deal="' + esc(dest) + '" data-v360-idx="' + idx + '">';
    h += '<div class="v360dsTop"><span class="v360dsTag">' + esc(stopsTxt) + '</span><span class="v360dsPer">' + esc(per) + '</span>' +
         (pct !== null && pct > 0 ? '<span class="v360dsDrop">' + esc(fText('drop', { p: fPctText(pct) })) + '</span>' : '') + '</div>';
    if(ft){
      h += '<div class="v360dsTimes">' +
             '<div class="v360dsT"><b>' + esc(ft.dep) + '</b><small>' + esc(fCity(org)) + '</small></div>' +
             '<div class="v360dsMid"><span>' + esc(fDur(ft.dur)) + '</span><i class="v360dsLine"></i><em>' + esc(stopsTxt) + '</em></div>' +
             '<div class="v360dsT v360dsTr"><b>' + esc(ft.arr) + (ft.plus > 0 ? '<sup>+' + ft.plus + '</sup>' : '') + '</b><small>' + esc(fCity(dest)) + '</small></div>' +
           '</div>';
      if(air) h += '<div class="v360dsAir">' + esc(air) + '</div>';
    } else if(air){
      h += '<div class="v360dsAir">' + esc(air) + '</div>';
    }
    var da = discountAvgHtml(d);
    if(da) h += '<div class="v360dsAvg">' + da + '</div>';
    h += '<div class="v360dsPriceRow"><span class="v360dsPrice">' + esc(fMoney(d.price)) + '</span><span class="v360dsTrip">' + esc(fTrip(d)) + '</span></div>';
    h += '<div class="v360dsBtns">' +
           '<button type="button" class="v360dsBtn bell" data-v360-open-alert="' + idx + '">' + esc(t('alertBtn')) + '</button>' +
           '<button type="button" class="v360dsBtn book" data-v360-book="' + idx + '">' + esc(t('book')) + '</button>' +
         '</div>';
    h += '</div>';
    return h;
  }
  function paintDetail(){
    var m = ensureDetailDom(); if(!m) return false;
    var dest = STATE.dest;
    var gs = groupsFor(dest);
    var order = gs.order, groups = gs.groups;
    var sel = (STATE.dateKey && groups[STATE.dateKey]) ? STATE.dateKey : (order[0] || '');
    STATE.dateKey = sel;
    el('v360dsTitle').textContent = fCity(STATE.origin) + ' ⇄ ' + fCity(dest);
    el('v360dsX').setAttribute('aria-label', t('close'));
    var ch = '';
    for(var i = 0; i < order.length; i++){
      var g = groups[order[i]];
      var lab = g.date ? fFmtDay(g.date) : fTrip(STATE.deal || {});
      ch += '<button type="button" class="v360dsChip' + (g.key === sel ? ' on' : '') + '" data-v360-date="' + esc(g.key) + '" aria-pressed="' + (g.key === sel) + '">' +
            '<b>' + esc(lab) + '</b><small>' + esc(fMoney(g.min === Infinity ? 0 : g.min)) + '</small></button>';
    }
    el('v360dsChips').innerHTML = ch;
    var items = (groups[sel] ? groups[sel].items : []).slice(0);
    items.sort(function(x, y){ return (Number(x.price) || 0) - (Number(y.price) || 0); });
    STATE.shown = items;
    var bh = '';
    for(var j = 0; j < items.length; j++) bh += cardHtml(items[j], j);
    el('v360dsBody').innerHTML = bh;
    var nt = el('v360dsNote'); if(nt) nt.textContent = fText('notice');
    return true;
  }
  function open(deal, originHint){
    if(!deal) return false;
    ensureCss();
    var m = ensureDetailDom(); if(!m) return false;
    STATE.origin = String(deal.origin || originHint || (fl() && fl().state ? fl().state().origin : 'PUS') || 'PUS').toUpperCase();
    STATE.dest = destOf(deal);
    STATE.deal = deal;
    STATE.dateKey = dateKeyOf(deal);
    m.hidden = false;
    try{ if(document.body && document.body.classList) document.body.classList.add('v360FlightOpen'); }catch(eO){}
    paintDetail();
    return true;
  }
  function close(){
    if(detailModal) detailModal.hidden = true;
    try{ if(!(alertModal && !alertModal.hidden) && document.body && document.body.classList) document.body.classList.remove('v360FlightOpen'); }catch(eC){}
    return true;
  }
  function openLink(u){
    if(!u) return false;
    /* v366 (#38): 항공권 예약 링크는 인앱 브라우저(자동 번역 ON)로 먼저 */
    try{ if(window.jb366Links && typeof window.jb366Links.openInApp === 'function' && window.jb366Links.openInApp(u, '')) return true; }catch(eL){}
    try{ if(window.jb215 && typeof window.jb215.openUrl === 'function'){ window.jb215.openUrl(u); return true; } }catch(e0){}
    try{ if(typeof window.AndroidBridge !== 'undefined' && window.AndroidBridge && typeof window.AndroidBridge.openExternalUrl === 'function'){ if(window.AndroidBridge.openExternalUrl(u)) return true; } }catch(e1){}
    try{ if(window.open){ window.open(u, '_blank'); return true; } }catch(e2){}
    return false;
  }

  /* ---------- 🔔 가격 알림 ---------- */
  function alertsGet(){
    try{ var a = JSON.parse(lsGet(LS_ALERTS) || '[]'); return Object.prototype.toString.call(a) === '[object Array]' ? a : []; }catch(e){ return []; }
  }
  function alertsSet(arr){ lsSet(LS_ALERTS, JSON.stringify(arr || [])); }
  function alertIdOf(a){
    if(!a) return '';
    return String(a.id || ((a.origin || '') + '|' + (a.destination || '') + '|' + String(a.departDate || '').slice(0, 10)));
  }
  function nativeBridge(){
    try{ if(typeof window !== 'undefined' && window.AndroidBridge && typeof window.AndroidBridge.setFlightPriceAlerts === 'function') return window.AndroidBridge; }catch(e){}
    try{ if(typeof window !== 'undefined' && window.AndroidNative && window.AndroidNative.ok && typeof window.AndroidNative.setFlightPriceAlerts === 'function') return window.AndroidNative; }catch(e2){}
    return null;
  }
  function syncNative(arr){
    try{
      var nb = nativeBridge(); if(!nb) return false;
      var r = nb.setFlightPriceAlerts(JSON.stringify(arr || alertsGet()));
      return String(r) === 'ok';
    }catch(e){ return false; }
  }
  function requestNotify(){
    try{
      var nb = null;
      try{ nb = (window.AndroidBridge && typeof window.AndroidBridge.hasNotificationPermission === 'function') ? window.AndroidBridge : ((window.AndroidNative && window.AndroidNative.ok) ? window.AndroidNative : null); }catch(e0){}
      if(nb && typeof nb.hasNotificationPermission === 'function'){
        if(!nb.hasNotificationPermission() && typeof nb.requestNotificationPermission === 'function') nb.requestNotificationPermission();
      }
    }catch(e){}
  }
  function alertRange(deal){
    var price = Math.max(1, Math.round(Number(deal && deal.price) || 0));
    var avg = Number(deal && deal.avgPrice);
    var cur = 'krw'; try{ var f = fl(); if(f && f.currencyOf) cur = f.currencyOf(); }catch(e){}
    var step = price >= 200000 ? 1000 : (price >= 20000 ? 100 : (price >= 2000 ? 10 : 1));
    if(cur === 'jpy') step = price >= 20000 ? 1000 : 100;
    if(cur === 'usd' || cur === 'eur') step = price >= 500 ? 5 : 1;
    var max = (isFinite(avg) && avg > price) ? Math.round(avg / step) * step : Math.round(price * 1.25 / step) * step;
    var min = Math.floor(price * 0.6 / step) * step; if(min < step) min = step;
    if(min >= price) min = Math.max(step, Math.floor((price - step) / step) * step);
    if(max <= price) max = price + step * Math.max(1, Math.round(price * 0.05 / step));
    var def = Math.round(price * 0.95 / step) * step;
    if(def < min) def = min;
    if(def > max) def = max;
    if(def >= price) def = Math.max(min, price - step);
    return { min:min, max:max, step:step, value:def, price:price };
  }
  function lineHtml(target){
    var f = fl();
    var s = L(T.alertLine) || T.alertLine.ko;
    var p = fMoney(target);
    var i = s.indexOf('{p}');
    if(i < 0) return esc(s) + ' ' + esc(p);
    return esc(s.slice(0, i)) + '<b id="v360alPrice" class="v360alPrice">' + esc(p) + '</b>' + esc(s.slice(i + 3));
  }
  function ensureAlertDom(){
    if(alertModal && alertModal.parentNode) return alertModal;
    ensureCss();
    if(typeof document === 'undefined' || !document.body) return null;
    alertModal = document.createElement('div');
    alertModal.id = 'v360AlertModal'; alertModal.hidden = true;
    alertModal.setAttribute('role', 'dialog'); alertModal.setAttribute('aria-modal', 'true'); alertModal.setAttribute('aria-labelledby', 'v360alTitle');
    alertModal.innerHTML =
      '<div id="v360alCard">' +
        '<div id="v360alIco" aria-hidden="true">🔔</div>' +
        '<h3 id="v360alTitle"></h3>' +
        '<p id="v360alLine"></p>' +
        '<p id="v360alSub"></p>' +
        '<p id="v360alRoute"></p>' +
        '<input type="range" id="v360alRange" min="0" max="100" step="1" value="0">' +
        '<div class="v360alEnds"><span id="v360alMin"></span><span id="v360alMax"></span></div>' +
        '<button type="button" id="v360alSet"></button>' +
        '<button type="button" id="v360alLater"></button>' +
      '</div>';
    document.body.appendChild(alertModal);
    alertModal.addEventListener('click', function(ev){ if(ev && ev.target === alertModal) closeAlert(); });
    el('v360alLater').addEventListener('click', function(){ closeAlert(); });
    el('v360alSet').addEventListener('click', function(){ saveAlertClick(); });
    el('v360alRange').addEventListener('input', function(){ paintAlert(); });
    el('v360alRange').addEventListener('change', function(){ paintAlert(); });
    return alertModal;
  }
  function paintAlert(){
    var deal = STATE.alertDeal; if(!deal) return false;
    var r = STATE.alertRange || alertRange(deal);
    var rg = el('v360alRange');
    var target = Number(rg && rg.value); if(!(target > 0)) target = r.value;
    STATE.alertTarget = target;
    var org = originOf(deal), dest = destOf(deal);
    el('v360alTitle').textContent = t('alertTitle');
    el('v360alLine').innerHTML = lineHtml(target);
    el('v360alSub').textContent = t('alertSub');
    el('v360alRoute').textContent = t('alertRoute', { route: fCity(org) + ' ⇄ ' + fCity(dest), p: fMoney(deal.price) });
    el('v360alMin').textContent = fMoney(r.min);
    el('v360alMax').textContent = fMoney(r.max);
    el('v360alSet').textContent = t('alertSet');
    el('v360alLater').textContent = t('later');
    rg.setAttribute('aria-label', t('rangeAria'));
    return true;
  }
  function openAlert(deal){
    if(!deal) return false;
    ensureCss();
    var m = ensureAlertDom(); if(!m) return false;
    STATE.alertDeal = deal;
    var r = alertRange(deal);
    STATE.alertRange = r;
    var rg = el('v360alRange');
    if(rg){ rg.min = String(r.min); rg.max = String(r.max); rg.step = String(r.step); rg.value = String(r.value); }
    paintAlert();
    m.hidden = false;
    try{ if(document.body && document.body.classList) document.body.classList.add('v360FlightOpen'); }catch(eO){}
    return true;
  }
  function closeAlert(){
    if(alertModal) alertModal.hidden = true;
    try{ if(!(detailModal && !detailModal.hidden) && document.body && document.body.classList) document.body.classList.remove('v360FlightOpen'); }catch(eC){}
    return true;
  }
  function saveAlert(deal, target){
    var org = originOf(deal), dest = destOf(deal);
    var departDate = dateKeyOf(deal);
    var now = Date.now();
    var a = {
      id: org + '|' + dest + '|' + departDate,
      origin: org, destination: dest,
      fromName: fCity(org), toName: fCity(dest),
      target: Math.round(Number(target) || 0),
      price: Math.round(Number(deal.price) || 0),
      avgPrice: Math.round(Number(deal.avgPrice) || 0),
      currency: 'krw', locale: lang(),
      departDate: departDate, returnDate: String(deal.returnDate || '').slice(0, 10),
      createdAt: now, lastChecked: 0, lastNotified: 0, lastNotifiedPrice: 0
    };
    try{ var f = fl(); if(f && f.currencyOf) a.currency = f.currencyOf(); }catch(e){}
    var arr = alertsGet(), out = [];
    for(var i = 0; i < arr.length; i++){ if(arr[i] && alertIdOf(arr[i]) !== a.id) out.push(arr[i]); }
    out.push(a);
    alertsSet(out);
    syncNative(out);
    requestNotify();
    toast(t('savedToast'));
    return a;
  }
  function saveAlertClick(){
    var deal = STATE.alertDeal; if(!deal) return false;
    var rg = el('v360alRange');
    var target = Number(rg && rg.value); if(!(target > 0)) target = (STATE.alertRange ? STATE.alertRange.value : 0);
    saveAlert(deal, target);
    closeAlert();
    paintSettingsList();
    return true;
  }
  function removeAlert(id){
    var arr = alertsGet(), out = [];
    for(var i = 0; i < arr.length; i++){ if(arr[i] && alertIdOf(arr[i]) !== String(id)) out.push(arr[i]); }
    alertsSet(out);
    syncNative(out);
    toast(t('removedToast'));
    paintSettingsList();
    return true;
  }

  /* ---------- ⚙️ 설정: 켜 둔 알림 목록 ---------- */
  function ensureSettingsBox(){
    try{
      ensureCss();
      var sm = el('setModal'); if(!sm || typeof document === 'undefined' || !document.body) return false;
      var card = sm.querySelector ? sm.querySelector('.procard') : null; if(!card) return false;
      var box = el('v360AlertBox');
      if(!box){
        box = document.createElement('div'); box.id = 'v360AlertBox'; box.setAttribute('data-v360-alerts', 'box');
        box.innerHTML = '<div class="v360abTop"><span class="v360abHead" id="v360AlertHead"></span></div><div id="v360AlertList"></div><p class="v360abNote" id="v360AlertNote"></p>';
        var wx = el('v358WxBox'), sos = el('v355SosBox'), plan = el('v353PlanRow');
        if(wx && wx.parentNode === card) card.insertBefore(box, wx);
        else if(sos && sos.parentNode === card) card.insertBefore(box, sos);
        else if(plan && plan.parentNode === card) card.insertBefore(box, plan.nextSibling);
        else card.appendChild(box);
        var list = el('v360AlertList');
        if(list) list.addEventListener('click', function(ev){
          var n = ev && ev.target, d = 0;
          while(n && d < 5){ try{ if(n.getAttribute){ var id = n.getAttribute('data-v360-del'); if(id !== null && id !== ''){ removeAlert(id); return; } } }catch(e0){} n = n.parentNode; d++; }
        });
      }
      var hd = el('v360AlertHead'); if(hd) hd.textContent = t('settingsHead');
      var nt = el('v360AlertNote'); if(nt) nt.textContent = t('settingsNote');
      paintSettingsList();
      return true;
    }catch(e){ return false; }
  }
  function paintSettingsList(){
    try{
      var list = el('v360AlertList'); if(!list) return false;
      var arr = alertsGet();
      if(!arr.length){ list.innerHTML = '<p class="v360abEmpty" id="v360AlertEmpty">' + esc(t('settingsEmpty')) + '</p>'; return true; }
      var h = '';
      for(var i = 0; i < arr.length; i++){
        var a = arr[i] || {};
        var route = (a.fromName || fCity(a.origin || '') || '') + ' ⇄ ' + (a.toName || fCity(a.destination || '') || '');
        var tg = t('settingsTarget', { p: fMoney(a.target) });
        var id = alertIdOf(a);
        h += '<div class="v360abRow" data-v360-id="' + esc(id) + '">' +
               '<span class="v360abInfo"><span class="v360abRoute">' + esc(route) + '</span><span class="v360abTarget">' + esc(tg) + '</span></span>' +
               '<button type="button" class="v360abDel" data-v360-del="' + esc(id) + '">' + esc(t('settingsRemove')) + '</button>' +
             '</div>';
      }
      list.innerHTML = h;
      return true;
    }catch(e){ return false; }
  }

  /* ---------- 알림 탭 → 특가 목록 + 상세 열기 ---------- */
  function openFromNotification(origin, dest, departDate){
    try{ if(window.jb347Flights && typeof window.jb347Flights.open === 'function'){ window.jb347Flights.open(origin || 'PUS'); } }catch(e0){}
    var tries = 0;
    function pick(){
      tries++;
      var arr = [];
      try{ var f = fl(); arr = (f && f.state) ? (f.state().deals || []) : []; }catch(e1){ arr = []; }
      var hit = null;
      var dd = String(dest || '').toUpperCase();
      var dt = String(departDate || '').slice(0, 10);
      for(var i = 0; i < arr.length; i++){
        var d = arr[i]; if(!d) continue;
        if(String(d.destination || '').toUpperCase() !== dd) continue;
        if(dt && String(d.departDate || '').slice(0, 10) !== dt) continue;
        if(!hit || (Number(d.price) || 0) < (Number(hit.price) || 0)) hit = d;
      }
      if(hit){ open(hit, origin); return true; }
      if(tries < 30){ setTimeout(pick, 400); return false; }
      return false;
    }
    return pick();
  }

  /* ---------- 초기화 ---------- */
  function syncFromNative(){
    try{
      var nb = (window.AndroidBridge && typeof window.AndroidBridge.getFlightPriceAlerts === 'function') ? window.AndroidBridge : null;
      if(!nb) return false;
      var raw = String(nb.getFlightPriceAlerts() || '[]');
      var arr = JSON.parse(raw);
      if(Object.prototype.toString.call(arr) === '[object Array]'){ alertsSet(arr); paintSettingsList(); return true; }
    }catch(e){}
    return false;
  }
  function init(){
    try{ ensureCss(); }catch(e0){}
    try{ ensureDetailDom(); }catch(e1){}
    try{ ensureAlertDom(); }catch(e2){}
    try{ syncFromNative(); }catch(e3){}
    try{ ensureSettingsBox(); }catch(e4){}
    try{
      document.addEventListener('keydown', function(ev){
        if(!ev || !(ev.key === 'Escape' || ev.keyCode === 27)) return;
        if(alertModal && !alertModal.hidden){ closeAlert(); return; }
        if(detailModal && !detailModal.hidden) close();
      });
    }catch(e5){}
    try{
      document.addEventListener('click', function(ev){
        try{ if(el('setModal') && !el('setModal').hidden) setTimeout(function(){ try{ if(!el('v360AlertBox')) ensureSettingsBox(); else paintSettingsList(); }catch(eA){} }, 40); }catch(eC){}
      }, true);
    }catch(e6){}
    try{
      document.addEventListener('change', function(ev){
        try{
          if(ev && ev.target && ev.target.id === 'uiLangSel'){
            setTimeout(function(){
              try{ if(detailModal && !detailModal.hidden) paintDetail(); }catch(eD){}
              try{ if(alertModal && !alertModal.hidden) paintAlert(); }catch(eE){}
              try{ ensureSettingsBox(); }catch(eF){}
            }, 420);
          }
        }catch(eG){}
      }, true);
    }catch(e7){}
  }
  try{
    if(typeof window !== 'undefined'){
      window.jb360FlightsDetail = {
        version: VERSION, T: T, t: t, open: open, close: close, openAlert: openAlert, closeAlert: closeAlert,
        openFromNotification: openFromNotification, saveAlert: saveAlert, removeAlert: removeAlert, syncNative: syncNative,
        alerts: alertsGet, alertRange: alertRange, dateKeyOf: dateKeyOf, groupsFor: groupsFor, cardHtml: cardHtml,
        paintDetail: paintDetail, paintAlert: paintAlert, ensureSettingsBox: ensureSettingsBox, paintSettingsList: paintSettingsList,
        state: function(){ return STATE; }, LS_ALERTS: LS_ALERTS
      };
      window.jb360OpenFlights = openFromNotification;
    }
  }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eI){}
})();
