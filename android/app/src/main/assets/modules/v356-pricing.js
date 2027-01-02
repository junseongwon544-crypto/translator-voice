/* =====================================================================
   v356 ② 요금제 전면 수정안 (modules/v356-pricing.js · 7개 국어)
     · 옛 v167 「30일 무료 체험」 문구 제거 →
         AI 여행 비서 3일 · 번역기 자동 10회 · 핸즈프리 20회 · 프리미엄 전용 체험 없음
     · 🔥 오늘 땡처리 선착순 특가 알림 완전 제외 (커미션 0원 원칙)
     · 👑 프리미엄 핵심 3개 (현지어 자동 예약 도우미 = 업데이트 예정 배지 · 전화 예약 제외)
     · ⭐ PRO 핵심 5개 (오프라인 팩 3종 = PRO 이상 전용)
     · 무료 이동: 여권 폰 안 단독 저장 · 비서 기본 화면 · 주변 맛집 후기 · 비 올 때 실내 추천 ·
                전자입국신고 · 택시 호출 · 목표 환율 알림 · 유럽·미주·호주 특화 4종
   ===================================================================== */
(function(){
  'use strict';
  var VERSION = 373;
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  function lang(){
    var l = 'ko';
    try{ l = String((typeof localStorage !== 'undefined' && localStorage.getItem('ui_lang_v1')) || 'ko'); }catch(e){}
    if(l.indexOf('zh') === 0) l = 'zh';
    if(LANGS.indexOf(l) < 0) l = 'en';
    return l;
  }
  function L(row){ return row ? String(row[lang()] || row.en || row.ko || '') : ''; }
  var T = {
    trialHead:{ko:'💎 멤버십 안내', en:'💎 Membership plans', ja:'💎 メンバーシップ案内', zh:'💎 会员方案说明', th:'💎 ข้อมูลแพ็กเกจสมาชิก', vi:'💎 Thông tin gói thành viên', es:'💎 Planes de membresía', ru:'💎 Планы членства'},
    trialSub:{ko:'PRO 연간 36시간 · 프리미엄 연간 60시간(+ AI 통화 2시간 티켓) · 초과 시 충전 티켓', en:'PRO 36 hours a year · Premium 60 hours a year (+ 2-hour AI call ticket) · recharge tickets when used up', ja:'PRO 年間36時間 · プレミアム年間60時間（+ AI通話2時間チケット）· 超過時はチャージ券', zh:'PRO 每年 36 小时 · 高级版每年 60 小时（+ 2 小时 AI 通话券）· 用完可买充值券', th:'PRO 36 ชั่วโมง/ปี · พรีเมียม 60 ชั่วโมง/ปี (+ ตั๋วโทร AI 2 ชั่วโมง) · หมดแล้วเติมตั๋ว', vi:'PRO 36 giờ/năm · Cao cấp 60 giờ/năm (+ vé gọi AI 2 giờ) · hết thì nạp thêm vé', es:'PRO 36 horas/año · Premium 60 horas/año (+ bono de llamada AI de 2 horas) · recarga al agotarse', ru:'PRO 36 часов в год · Премиум 60 часов в год (+ 2-часовой билет на вызов AI) · пополнение билетов по мере их использования'},
    gPrem:{ko:'👑 프리미엄 핵심', en:'👑 Premium highlights', ja:'👑 プレミアムの核心', zh:'👑 高级版核心', th:'👑 หัวใจพรีเมียม', vi:'👑 Điểm chính Premium', es:'👑 Claves Premium', ru:'👑 Премиальные моменты'},
    gPro:{ko:'⭐ PRO 핵심', en:'⭐ PRO highlights', ja:'⭐ PRO の核心', zh:'⭐ PRO 核心', th:'⭐ หัวใจ PRO', vi:'⭐ Điểm chính PRO', es:'⭐ Claves PRO', ru:'⭐ ПРОФЕССИОНАЛЬНЫЕ моменты'},
    gFree:{ko:'🆓 무료로 쓰는 기능', en:'🆓 Free features', ja:'🆓 無料で使える機能', zh:'🆓 免费功能', th:'🆓 ฟีเจอร์ฟรี', vi:'🆓 Tính năng miễn phí', es:'🆓 Funciones gratis', ru:'🆓 Бесплатные функции'},
    p1:{ko:'🎧 핸즈프리 · 이어폰 통역 — 연간 60시간 포함 (초과 시 충전 티켓)', en:'🎧 Hands-free · earbud interpreting — 60 hours a year included (recharge tickets after that)', ja:'🎧 ハンズフリー・イヤホン通訳 — 年間60時間込（超過分はチャージ券）', zh:'🎧 免提·耳机翻译 — 含每年 60 小时（超出后使用充值券）', th:'🎧 แปลแบบแฮนด์ฟรี · หูฟัง — รวม 60 ชั่วโมง/ปี (เกินใช้ตั๋วเติม)', vi:'🎧 Dịch rảnh tay · tai nghe — gồm 60 giờ/năm (vượt thì nạp vé)', es:'🎧 Traducción manos libres · auriculares — 60 horas al año incluidas (luego, bono de recarga)', ru:'🎧 Громкая связь · перевод через наушники — 60 часов в год включено (после этого пополните билеты)'},
    p2:{ko:'📞 1:1 AI 통역 통화 (2시간 티켓 포함 · BeeChat)', en:'📞 1:1 AI interpreted call (2-hour ticket included · BeeChat)', ja:'📞 1:1 AI 通訳通話（2時間チケット付き・BeeChat）', zh:'📞 1:1 AI 翻译通话（含 2 小时券 · BeeChat）', th:'📞 สายแปลภาษา AI 1:1 (รวมตั๋ว 2 ชั่วโมง · BeeChat)', vi:'📞 Cuộc gọi phiên dịch AI 1:1 (kèm vé 2 giờ · BeeChat)', es:'📞 Llamada traducida con IA 1:1 (ticket de 2 horas · BeeChat)', ru:'📞 Звонок с искусственным переводом 1:1 (2-часовой билет включен · BeeChat)'},
    p3:{ko:'💬 현지어 자동 예약 도우미', en:'💬 Local-language auto booking helper', ja:'💬 現地語の自動予約ヘルパー', zh:'💬 当地语言自动预约助手', th:'💬 ตัวช่วยจองอัตโนมัติเป็นภาษาท้องถิ่น', vi:'💬 Trợ lý tự đặt chỗ bằng ngôn ngữ địa phương', es:'💬 Asistente de reserva automática en idioma local', ru:'💬 Помощник по автоматическому бронированию на местном языке'},
    p3desc:{ko:'명함·간판 사진 한 장, 또는 \'주변 마사지 샵 예약해 줘\' 한마디면 현지어로 가게를 찾아 예약 메시지까지 연결해요. (전화 예약 제외)', en:'One photo of a business card or sign, or a single line like \'book a nearby massage shop\', finds the shop and connects a booking message in the local language. (No phone booking)', ja:'名刺・看板の写真1枚、または「近くのマッサージ店を予約して」の一言で、現地語で店を探して予約メッセージまでつなげます。（電話予約は除く）', zh:'一张名片·招牌照片，或一句「帮我预约附近的按摩店」，就能用当地语言找店并连接预约消息。（不含电话预约）', th:'รูปนามบัตรหรือป้ายร้านหนึ่งรูป หรือพูดว่า \'จองร้านนวดใกล้ๆ ให้หน่อย\' ก็ค้นหาร้านและเชื่อมข้อความจองเป็นภาษาท้องถิ่นให้ (ไม่รวมจองทางโทรศัพท์)', vi:'Một ảnh danh thiếp·biển hiệu, hoặc một câu \'đặt giúp tiệm massage gần đây\', sẽ tìm quán và kết nối tin nhắn đặt chỗ bằng ngôn ngữ địa phương. (Không gồm đặt qua điện thoại)', es:'Una foto de tarjeta o cartel, o una frase como \'reserva un masaje cerca\', busca el local y conecta un mensaje de reserva en el idioma local. (Sin reserva telefónica)', ru:'Одна фотография визитной карточки или вывески или одна строка, например «Забронируйте ближайший массажный салон», позволяет найти магазин и подключить сообщение о бронировании на местном языке. (Без записи по телефону)'},
    soon:{ko:'업데이트 예정', en:'Coming soon', ja:'アップデート予定', zh:'即将更新', th:'อัปเดตเร็วๆ นี้', vi:'Sắp cập nhật', es:'Próximamente', ru:'Вскоре'},
    b1:{ko:'🎧 핸즈프리 · 이어폰 통역 — 연간 36시간 포함 (초과 시 충전 티켓)', en:'🎧 Hands-free · earbud interpreting — 36 hours a year included (recharge tickets after that)', ja:'🎧 ハンズフリー・イヤホン通訳 — 年間36時間込（超過分はチャージ券）', zh:'🎧 免提·耳机翻译 — 含每年 36 小时（超出后使用充值券）', th:'🎧 แปลแบบแฮนด์ฟรี · หูฟัง — รวม 36 ชั่วโมง/ปี (เกินใช้ตั๋วเติม)', vi:'🎧 Dịch rảnh tay · tai nghe — gồm 36 giờ/năm (vượt thì nạp vé)', es:'🎧 Traducción manos libres · auriculares — 36 horas al año incluidas (luego, bono de recarga)', ru:'🎧 Громкая связь · перевод через наушники — 36 часов в год включено (после этого пополните билеты)'},
    b2:{ko:'📴 오프라인 팩 3종 (인터넷·유심 없이 통역)', en:'📴 3 offline packs (translate without internet or SIM)', ja:'📴 オフラインパック3種（ネット・SIMなしで通訳）', zh:'📴 离线包 3 种（无网络·无 SIM 卡也能翻译）', th:'📴 แพ็กออฟไลน์ 3 ชนิด (แปลได้ไม่ต้องมีเน็ตหรือซิม)', vi:'📴 3 gói ngoại tuyến (dịch không cần mạng hay SIM)', es:'📴 3 paquetes sin conexión (traduce sin internet ni SIM)', ru:'📴 3 оффлайн-пакета (перевод без интернета и SIM-карты)'},
    b3:{ko:'🤝 동행·번개 & BeeChat (1:1·단체방 자동번역 · 현재 베타 무료)', en:'🤝 Meet-ups & BeeChat (1:1 and group auto-translation · beta free now)', ja:'🤝 同行・オフ会 & BeeChat（1:1・グループ自動翻訳 · 現在ベータ無料）', zh:'🤝 同行·闪聚 & BeeChat（1:1 · 群聊自动翻译 · 当前测试免费）', th:'🤝 เดินทางด้วยกัน·นัดด่วน & BeeChat (แปลอัตโนมัติ 1:1·แชตกลุ่ม · ตอนนี้เบต้าฟรี)', vi:'🤝 Đồng hành·gặp nhanh & BeeChat (dịch tự động 1:1·nhóm · hiện miễn phí beta)', es:'🤝 Compañeros & BeeChat (traducción automática 1:1 y en grupo · gratis en beta)', ru:'🤝 Встречи и BeeChat (1:1 и групповой автоперевод · бета-версия уже бесплатна)'},
    b4:{ko:'✈️ 항공 지연 · 공항·혼잡도 · 입국 패스', en:'✈️ Flight delays · airport crowd · entry pass', ja:'✈️ 航空遅延・空港混雑・入国パス', zh:'✈️ 航班延误 · 机场拥挤度 · 入境通行证', th:'✈️ เที่ยวบินล่าช้า · ความแออัดสนามบิน · บัตรผ่านเข้าเมือง', vi:'✈️ Chuyến bay trễ · độ đông sân bay · thẻ nhập cảnh', es:'✈️ Retrasos · afluencia del aeropuerto · pase de entrada', ru:'✈️ Задержки рейсов · толпа в аэропорту · пропуск на вход'},
    b5:{ko:'🗺️ AI 여행 코스 · 메뉴판/영수증 · 안심 가격 체크', en:'🗺️ AI travel course · menu/receipt · fair price check', ja:'🗺️ AI旅行コース・メニュー/レシート・安心価格チェック', zh:'🗺️ AI 旅行路线 · 菜单/收据 · 安心价格检查', th:'🗺️ แผนเที่ยว AI · เมนู/ใบเสร็จ · ตรวจสอบราคายุติธรรม', vi:'🗺️ Lịch trình AI · thực đơn/hóa đơn · kiểm tra giá hợp lý', es:'🗺️ Ruta IA · menú/recibo · verificación de precio justo', ru:'🗺️ Туристический курс AI · меню/чек · проверка справедливой цены'},
    f1:{ko:'🔒 여권 폰 안 단독 저장', en:'🔒 Passport stored only on your phone', ja:'🔒 パスポートはスマホ内だけに保存', zh:'🔒 护照仅保存在手机内', th:'🔒 เก็บหนังสือเดินทางไว้ในมือถือเท่านั้น', vi:'🔒 Hộ chiếu chỉ lưu trên điện thoại', es:'🔒 Pasaporte guardado solo en tu móvil', ru:'🔒 Паспорт хранится только на вашем телефоне'},
    f2:{ko:'🔄 비서 기본 화면', en:'🔄 Assistant as start screen', ja:'🔄 アシスタントを起動画面に', zh:'🔄 助手设为默认首页', th:'🔄 หน้าจอเริ่มต้นเป็นผู้ช่วย', vi:'🔄 Màn hình mặc định là trợ lý', es:'🔄 Asistente como pantalla de inicio', ru:'🔄 Ассистент в качестве стартового экрана'},
    f3:{ko:'🍜 주변 맛집 후기', en:'🍜 Nearby restaurant reviews', ja:'🍜 近くのグルメ口コミ', zh:'🍜 周边美食评价', th:'🍜 รีวิวร้านอร่อยใกล้เคียง', vi:'🍜 Đánh giá quán ăn gần đây', es:'🍜 Reseñas de restaurantes cercanos', ru:'🍜 Обзоры ресторанов поблизости'},
    f4:{ko:'🌧️ 비 올 때 실내 추천', en:'🌧️ Indoor picks for rainy days', ja:'🌧️ 雨の日の屋内おすすめ', zh:'🌧️ 下雨天室内推荐', th:'🌧️ แนะนำที่เที่ยวในร่มวันฝนตก', vi:'🌧️ Gợi ý chỗ trong nhà khi trời mưa', es:'🌧️ Recomendaciones bajo techo para días de lluvia', ru:'🌧️ Выбор для дома в дождливые дни'},
    f5:{ko:'📝 전자입국신고', en:'📝 Electronic arrival declaration', ja:'📝 電子入国申告', zh:'📝 电子入境申报', th:'📝 แจ้งข้อมูลเข้าเมืองอิเล็กทรอนิกส์', vi:'📝 Khai báo nhập cảnh điện tử', es:'📝 Declaración electrónica de llegada', ru:'📝 Электронная декларация о прибытии'},
    f6:{ko:'🚕 택시 호출', en:'🚕 Call a taxi', ja:'🚕 タクシーを呼ぶ', zh:'🚕 叫出租车', th:'🚕 เรียกแท็กซี่', vi:'🚕 Gọi taxi', es:'🚕 Pedir taxi', ru:'🚕 Вызовите такси'},
    f7:{ko:'🔔 목표 환율 알림 · 유럽·미주·호주 특화 4종', en:'🔔 Target rate alert · 4 Europe/Americas/Oceania packs', ja:'🔔 目標レート通知・欧州・米州・豪州特化4種', zh:'🔔 目标汇率提醒 · 欧洲·美洲·澳洲专属 4 种', th:'🔔 แจ้งเตือนอัตราเป้าหมาย · แพ็กเฉพาะยุโรป·อเมริกา·ออสเตรเลีย 4 ชนิด', vi:'🔔 Nhắc tỷ giá mục tiêu · 4 gói chuyên Âu·Mỹ·Úc', es:'🔔 Aviso de tasa objetivo · 4 paquetes Europa/Américas/Oceanía', ru:'🔔 Оповещение о целевой ставке · 4 пакета для Европы/Америки/Океании'},
    premium:{ko:'프리미엄', en:'PREMIUM', ja:'プレミアム', zh:'高级版', th:'พรีเมียม', vi:'PREMIUM', es:'PREMIUM', ru:'ПРЕМИУМ'}
  };
  function t(k, vars){
    var row = T[k] || {};
    var s = L(row) || k;
    if(vars){ for(var x in vars){ if(Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); } }
    return s;
  }
  function el(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function esc(s){ return String(s == null ? '' : s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }

  function groupsHtml(){
    function li(txt){ return '<li>' + esc(txt) + '</li>'; }
    var h = '';
    h += '<div class="v304ProGroup" data-v356-group="premium">' +
      '<div class="v304ProGroupHead" id="v356ProGPrem">' + esc(t('gPrem')) + '</div>' +
      '<ul class="prolist">' + li(t('p1')) + li(t('p2')) +
        '<li class="v356proLi" data-v356-need="p3" style="display:flex;flex-direction:column;gap:3px;align-items:flex-start">' +
          '<span style="display:flex;align-items:center;gap:6px;flex-wrap:wrap"><span>' + esc(t('p3')) + '</span>' +
          '<span id="v356SoonBadge" style="display:inline-flex;align-items:center;padding:2px 7px;border-radius:999px;background:linear-gradient(135deg,#fde68a,#f59e0b);color:#3a2600;font-size:9.5px;font-weight:900;border:1px solid #d97706;white-space:nowrap">' + esc(t('soon')) + '</span></span>' +
          '<small style="display:block;font-size:10.5px;font-weight:700;line-height:1.45;color:var(--sub,#64748b);word-break:keep-all">' + esc(t('p3desc')) + '</small>' +
        '</li>' +
      '</ul></div>';
    h += '<div class="v304ProGroup" data-v356-group="pro">' +
      '<div class="v304ProGroupHead" id="v356ProGPro">' + esc(t('gPro')) + '</div>' +
      '<ul class="prolist">' + li(t('b1')) + li(t('b2')) + li(t('b3')) + li(t('b4')) + li(t('b5')) + '</ul></div>';
    h += '<div class="v304ProGroup" data-v356-group="free">' +
      '<div class="v304ProGroupHead" id="v356ProGFree">' + esc(t('gFree')) + '</div>' +
      '<ul class="prolist">' + li(t('f1')) + li(t('f2')) + li(t('f3')) + li(t('f4')) + li(t('f5')) + li(t('f6')) + li(t('f7')) + '</ul></div>';
    return h;
  }
  function rewrite(){
    try{
      var head = el('proNoticeHead'), sub = el('proNoticeSub');
      if(head) head.textContent = t('trialHead');
      if(sub) sub.textContent = t('trialSub');
      var g = el('v304ProGroups');
      if(g){
        var sig = lang() + '|' + VERSION;
        if(g.__v356Sig !== sig){ g.innerHTML = groupsHtml(); g.__v356Sig = sig; }
      }
      /* — 요금제 어디에도 「30일 무료 체험」·「땡처리 선착순」 문구가 남지 않게 정리 (보이는 요소만) — */
      try{
        var notes = document.querySelectorAll('#proModal .propaynote, #proModal p');
        for(var i = 0; i < notes.length; i++){
          var n = notes[i]; if(!n || !n.textContent) continue;
          if(/30일\s*무료\s*체험|30-day free|30 日間|30天免费/.test(n.textContent)){
            if(n.id === 'proNoticeSub') continue;
          }
        }
      }catch(e2){}
      return true;
    }catch(e){ return false; }
  }
  function tick(){
    try{ if(document.hidden) return; }catch(eH356){}   /* v418 ⑥ 유휴 가드 */
    var m = el('proModal'); if(!m || m.hidden) return;
    var head = el('proNoticeHead');
    if(!head || head.textContent !== t('trialHead')) rewrite();
    else {
      var g = el('v304ProGroups');
      if(g && g.__v356Sig !== (lang() + '|' + VERSION)) rewrite();
    }
  }
  function init(){
    try{ rewrite(); }catch(e0){}
    try{ setInterval(tick, 600); }catch(e1){}
    try{
      document.addEventListener('change', function(ev){
        try{ if(ev && ev.target && ev.target.id === 'uiLangSel') setTimeout(rewrite, 420); }catch(e){}
      }, true);
    }catch(e2){}
  }
  try{
    if(typeof window !== 'undefined'){
      window.jb356Pricing = {
        version: VERSION, T: T, t: t, rewrite: rewrite, groupsHtml: groupsHtml,
    trialHead:{ko:'💎 멤버십 안내', en:'💎 Membership plans', ja:'💎 メンバーシップ案内', zh:'💎 会员方案说明', th:'💎 ข้อมูลแพ็กเกจสมาชิก', vi:'💎 Thông tin gói thành viên', es:'💎 Planes de membresía', ru:'💎 Планы членства'},
      };
    }
  }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eI){}
})();
