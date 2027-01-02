/* =====================================================================
   v432 June bee (1.0.232 / 432) — 실기기 마감 · POS 매출/통계 · GPU 60fps 폴리시
   ---------------------------------------------------------------------
   · A. HoneyWay 가게 상세(유저/내 가게)
        ① 내 가게 상세 하단 중복 바(#v393MineCta) 숨김
        ② 가게 이름 진하게(font-weight 800) + 살짝 크게 · Gowun Dodum
        ③ [위치 정보/주소] + [디지털 명함] 상단 통합 · 지도 3버튼 상단 이동 · 하단 위치 박스/버튼 삭제
        ④ "날짜를 선택하면 예약 가능한 시간과 예약 버튼이 펼쳐져요" 문구 삭제
        ⑤ 예약 시간대 기본 접힘 — 날짜(오늘/내일/날짜 선택) 탭 시 아래로 펼침
        ⑥ 상품 카드 이름 줄바꿈 · "날짜를 선택하세요" 삭제 → 시간·가격 하단 배치 · 글씨 진하게 · 선택 요약 가격 잘림 수정
        ⑦ 안심 가격 체크(.v385FairLine) 삭제
        ⑧ 강조 타이포 — 옵션·날짜 버튼, 예약 전 확인사항·이용약관·사용방법 제목 한 단계 크게 + 진하게
        ⑨ 이용후기 팝업(#v392ReviewsSheet) 폐지 → 본문 아코디언 섹션 · 상단 [이용후기]/아직 후기 없음 탭 → 스크롤·펼침
   · B. 오너 모드 (1. 기본 정보)
        ⑩ Gowun Dodum 글씨체 통일 + 화이트 바탕 유지
        ⑪ 1~13번 확정 순서(번호 표시) — 2. 카테고리 즉시 플랫폼 전환 · 하단 중복 카테고리 삭제
        ⑫ 자잘한 설명 문구 삭제 · 사진 전환 효과/상세 안내 제목 줄바꿈 깨짐 수정
           · 가게 공개 상태 상단 [게재 중 | 휴무 | 내려두기(비공개) | 삭제] 통합 · 영업시간 안 중복 가게 상태 삭제
           · 위치 [붙여넣기] 버튼(클립보드 링크 → 주소칸 자동 입력·좌표 파싱) · 하단 좌표 안내 삭제
        ⑬ 영업시간 [매일 | 주중 | 주말] 칩 + 시간 선택기(시작~종료)
        ⑭ 예약 취소 규정 [N일 전까지] 옵션 추가
        ⑮ 등급별 제휴 할인권 통합(일반/PRO/프리미엄) + (?) 혜택 안내 + [협찬 신청하기]
   · C. 이월 마감
        ⑯ 프로필 카드 ☆ 즐겨찾기 별표 위치 이탈 수정(카드 우상단 고정)
        ⑰ 간편 POS [매출] — [오늘 | 주간 | 월간] + [통계](주간별·월간별·연도별 그래프 + 방문 시간대·요일·인기 메뉴 TOP 3) 무료
   · D. GPU 가속 & 60fps (분할 창·모달 드래그/리사이즈)
        body.jb432-dragging → backdrop-filter:none · transition:none · 내부 스크롤 pointer-events:none
        분할 칸·모달 contain:layout style · will-change:transform · 드래그 좌표 rAF 1프레임 1회
   · E. HoneyWay 맨 위 우측 [지도 | 내 예약 | 관심] — 글씨 숨기고 아이콘만 (aria-label/title 유지)
   · ES5 · index.html 무증가 — v347-gems v432-loader 가 불러온다
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window === 'undefined' || window.jb432Polish) return;
  var VERSION = 432;
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];

  function lang() {
    var l = 'ko';
    try { l = String(localStorage.getItem('ui_lang_v1') || 'ko'); } catch (e0) { }
    if (l.indexOf('zh') === 0) l = 'zh';
    if (LANGS.indexOf(l) < 0) l = 'en';
    return l;
  }
  function L(row) { return row ? String(row[lang()] || row.en || row.ko || '') : ''; }
  function tr(k, vars) {
    var row = T[k]; var s = L(row || { ko: k });
    if (vars) for (var p in vars) if (Object.prototype.hasOwnProperty.call(vars, p)) s = s.replace('{' + p + '}', String(vars[p]));
    return s;
  }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qs(s, root) { try { return (root || document).querySelector(s); } catch (e) { return null; } }
  function qsa(s, root) { try { return Array.prototype.slice.call((root || document).querySelectorAll(s)); } catch (e) { return []; } }
  function hasClass(e, c) { try { return !!(e && e.classList && e.classList.contains(c)); } catch (e0) { return false; } }
  function addClass(e, c) { try { if (e && e.classList && !e.classList.contains(c)) e.classList.add(c); } catch (e0) { } }
  function removeClass(e, c) { try { if (e && e.classList && e.classList.contains(c)) e.classList.remove(c); } catch (e0) { } }
  function toast(m) {
    try { if (window.jb397Toast && typeof window.jb397Toast === 'function') { window.jb397Toast(m); return; } } catch (e0) { }
    try { if (window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.toast) { JB_CH3_MESSENGER.toast(m); return; } } catch (e1) { }
    try { if (window.jb381 && jb381.util && typeof jb381.util.toast === 'function') { jb381.util.toast(m); return; } } catch (e2) { }
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(m); return; } } catch (e3) { }
    try { var te = el('toast'); if (te) { te.textContent = String(m); te.classList.add('on'); } } catch (e4) { }
  }
  function J381() { try { return window.jb381 || null; } catch (e) { return null; } }
  function U417() { try { return window.jb417Ux || null; } catch (e) { return null; } }
  function U420() { try { return window.jb420Ux || null; } catch (e) { return null; } }
  function W389() { try { return window.jb389OwnerWin || null; } catch (e) { return null; } }
  function OState() { try { var j = J381(); return (j && j.owner && j.owner.state) ? j.owner.state() : null; } catch (e) { return null; } }
  function OForm() { try { var o = OState(); return (o && o.form) || null; } catch (e) { return null; } }
  function pad2(n) { return (n < 10 ? '0' : '') + n; }
  function num(v) { var n = Number(v); return isFinite(n) ? n : 0; }
  function comma(n) {
    var v = Math.round(num(n)); var s = String(Math.abs(v)); var o = '';
    while (s.length > 3) { o = ',' + s.slice(-3) + o; s = s.slice(0, -3); }
    return (v < 0 ? '-' : '') + s + o;
  }
  function moneyStr(n, cur) { return comma(n) + (cur ? (' ' + cur) : ''); }
  function ymd(d) { return d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate()); }
  function parseYmd(ds) { var p = String(ds || '').split('-'); return new Date(Number(p[0]) || 1970, (Number(p[1]) || 1) - 1, Number(p[2]) || 1); }
  function addDaysDs(ds, n) { var d = parseYmd(ds); d.setDate(d.getDate() + n); return ymd(d); }
  function todayDs() { return ymd(new Date()); }

  /* =====================================================================
     7개 국어 사전
     ===================================================================== */
  var T = {
    revTitle: { ko: '이용후기', en: 'Reviews', ja: '利用者のレビュー', zh: '用户评价', th: 'รีวิวผู้ใช้', vi: 'Đánh giá', es: 'Reseñas', ru:'Отзывы' },
    revEmpty: { ko: '아직 등록된 후기가 없어요 · 이용 후 첫 후기를 남겨 주세요', en: 'No reviews yet · Leave the first review after your visit', ja: 'まだレビューがありません・利用後に最初のレビューを書いてください', zh: '还没有评价 · 使用后请写下第一条评价', th: 'ยังไม่มีรีวิว · หลังใช้บริการโปรดเขียนรีวิวแรก', vi: 'Chưa có đánh giá · Hãy viết đánh giá đầu tiên sau khi sử dụng', es: 'Aún no hay reseñas · Escribe la primera después de tu visita', ru:'Отзывов пока нет · Оставьте первый отзыв после посещения' },
    revSub: { ko: '리뷰 {n}개 · 실제 이용 고객 평점', en: '{n} reviews · rating from real guests', ja: 'レビュー{n}件・実際の利用客の評価', zh: '{n}条评价 · 真实用户评分', th: 'รีวิว {n} รายการ · คะแนนจากผู้ใช้จริง', vi: '{n} đánh giá · điểm từ khách thật', es: '{n} reseñas · valoración de clientes reales', ru:'{n} отзывов · рейтинг реальных гостей' },
    locInfo: { ko: '위치 정보', en: 'Location', ja: '位置情報', zh: '位置信息', th: 'ข้อมูลตำแหน่ง', vi: 'Vị trí', es: 'Ubicación', ru:'Расположение' },
    cardShort: { ko: '명함', en: 'Card', ja: '名刺', zh: '名片', th: 'นามบัตร', vi: 'Danh thiếp', es: 'Tarjeta', ru:'Карта' },
    mapGuide: { ko: '구글 지도·길찾기', en: 'Google Maps · Directions', ja: 'Googleマップ・道案内', zh: '谷歌地图·路线', th: 'Google Maps · เส้นทาง', vi: 'Google Maps · Chỉ đường', es: 'Google Maps · Cómo llegar', ru:'Карты Google · Маршруты' },
    copyAddr: { ko: '현지어 주소 복사', en: 'Copy local address', ja: '現地語の住所をコピー', zh: '复制当地地址', th: 'คัดลอกที่อยู่ภาษาท้องถิ่น', vi: 'Sao chép địa chỉ bản địa', es: 'Copiar dirección local', ru:'Скопировать локальный адрес' },
    taxiCall: { ko: '택시 부르기', en: 'Call a taxi', ja: 'タクシーを呼ぶ', zh: '叫出租车', th: 'เรียกแท็กซี่', vi: 'Gọi taxi', es: 'Pedir taxi', ru:'Вызов такси' },
    stats: { ko: '통계', en: 'Stats', ja: '統計', zh: '统计', th: 'สถิติ', vi: 'Thống kê', es: 'Estadísticas', ru:'Статистика' },
    perDay: { ko: '오늘', en: 'Today', ja: '今日', zh: '今天', th: 'วันนี้', vi: 'Hôm nay', es: 'Hoy', ru:'Сегодня' },
    perWeek: { ko: '주간', en: 'Week', ja: '週間', zh: '周', th: 'สัปดาห์', vi: 'Tuần', es: 'Semana', ru:'Неделя' },
    perMonth: { ko: '월간', en: 'Month', ja: '月間', zh: '月', th: 'เดือน', vi: 'Tháng', es: 'Mes', ru:'Месяц' },
    totalSales: { ko: '합계 매출', en: 'Total sales', ja: '合計売上', zh: '总销售额', th: 'ยอดขายรวม', vi: 'Tổng doanh thu', es: 'Ventas totales', ru:'Общий объем продаж' },
    paidDone: { ko: '결제 완료', en: 'Paid', ja: '支払済み', zh: '已付款', th: 'ชำระแล้ว', vi: 'Đã thanh toán', es: 'Pagado', ru:'Оплаченный' },
    cash: { ko: '현금', en: 'Cash', ja: '現金', zh: '现金', th: 'เงินสด', vi: 'Tiền mặt', es: 'Efectivo', ru:'Наличные' },
    card: { ko: '카드', en: 'Card', ja: 'カード', zh: '卡', th: 'บัตร', vi: 'Thẻ', es: 'Tarjeta', ru:'Карта' },
    qr: { ko: 'QR', en: 'QR', ja: 'QR', zh: 'QR', th: 'QR', vi: 'QR', es: 'QR', ru:'QR-код' },
    cntUnit: { ko: '{n}건', en: '{n}', ja: '{n}件', zh: '{n}笔', th: '{n} รายการ', vi: '{n} giao dịch', es: '{n}', ru:'{n}' },
    byWeek: { ko: '주간별 매출', en: 'Weekly sales', ja: '週別売上', zh: '每周销售额', th: 'ยอดขายรายสัปดาห์', vi: 'Doanh thu theo tuần', es: 'Ventas semanales', ru:'Еженедельные продажи' },
    byMonth: { ko: '월간별 매출', en: 'Monthly sales', ja: '月別売上', zh: '每月销售额', th: 'ยอดขายรายเดือน', vi: 'Doanh thu theo tháng', es: 'Ventas mensuales', ru:'Ежемесячные продажи' },
    byYear: { ko: '연도별 매출', en: 'Yearly sales', ja: '年別売上', zh: '每年销售额', th: 'ยอดขายรายปี', vi: 'Doanh thu theo năm', es: 'Ventas anuales', ru:'Годовые продажи' },
    byHour: { ko: '방문 시간대', en: 'Visit time of day', ja: '来店時間帯', zh: '到店时间段', th: 'ช่วงเวลาที่มา', vi: 'Khung giờ khách đến', es: 'Franja horaria', ru:'Время посещения' },
    byDow: { ko: '요일별', en: 'By weekday', ja: '曜日別', zh: '按星期', th: 'ตามวันในสัปดาห์', vi: 'Theo thứ', es: 'Por día de la semana', ru:'По будням' },
    topMenu: { ko: '인기 메뉴 TOP 3', en: 'Top 3 popular items', ja: '人気メニュー TOP 3', zh: '热门菜单 TOP 3', th: 'เมนูยอดนิยม TOP 3', vi: 'Món phổ biến TOP 3', es: '3 ítems populares', ru:'Топ-3 популярных товара' },
    freeStats: { ko: '무료 · 기기 저장 기록 기준', en: 'Free · based on records saved on this device', ja: '無料・端末に保存された記録基準', zh: '免费 · 按本机保存记录统计', th: 'ฟรี · จากบันทึกที่เก็บในเครื่อง', vi: 'Miễn phí · dựa trên dữ liệu lưu trên máy', es: 'Gratis · según registros guardados en el dispositivo', ru:'Бесплатно · на основе записей, сохраненных на этом устройстве' },
    close: { ko: '닫기', en: 'Close', ja: '閉じる', zh: '关闭', th: 'ปิด', vi: 'Đóng', es: 'Cerrar', ru:'Закрывать' },
    noSales: { ko: '아직 매출 기록이 없어요', en: 'No sales records yet', ja: 'まだ売上記録がありません', zh: '还没有销售记录', th: 'ยังไม่มียอดขาย', vi: 'Chưa có doanh thu', es: 'Aún no hay ventas', ru:'Пока нет записей о продажах' },
    noItems: { ko: '메뉴 기록이 아직 없어요', en: 'No item records yet', ja: 'メニュー記録がまだありません', zh: '还没有菜单记录', th: 'ยังไม่มีบันทึกเมนู', vi: 'Chưa có dữ liệu món', es: 'Aún no hay registros de platos', ru:'Пока нет записей о товарах' },
    bMorning: { ko: '아침 6–11', en: 'Morning 6–11', ja: '朝 6–11', zh: '早间 6–11', th: 'เช้า 6–11', vi: 'Sáng 6–11', es: 'Mañana 6–11', ru:'Утро 6–11' },
    bLunch: { ko: '점심 11–15', en: 'Lunch 11–15', ja: '昼 11–15', zh: '午间 11–15', th: 'เที่ยง 11–15', vi: 'Trưa 11–15', es: 'Mediodía 11–15', ru:'Обед 11–15.' },
    bAfter: { ko: '오후 15–18', en: 'Afternoon 15–18', ja: '午後 15–18', zh: '下午 15–18', th: 'บ่าย 15–18', vi: 'Chiều 15–18', es: 'Tarde 15–18', ru:'День 15–18.' },
    bEven: { ko: '저녁 18–22', en: 'Evening 18–22', ja: '夜 18–22', zh: '晚间 18–22', th: 'เย็น 18–22', vi: 'Tối 18–22', es: 'Noche 18–22', ru:'Вечер 18–22' },
    bNight: { ko: '밤 22–6', en: 'Night 22–6', ja: '深夜 22–6', zh: '深夜 22–6', th: 'ดึก 22–6', vi: 'Đêm 22–6', es: 'Madrugada 22–6', ru:'Ночь 22–6' },
    dow0: { ko: '일', en: 'Sun', ja: '日', zh: '日', th: 'อา', vi: 'CN', es: 'Dom', ru:'Солнце' },
    dow1: { ko: '월', en: 'Mon', ja: '月', zh: '一', th: 'จ', vi: 'T2', es: 'Lun', ru:'Пн.' },
    dow2: { ko: '화', en: 'Tue', ja: '火', zh: '二', th: 'อ', vi: 'T3', es: 'Mar', ru:'Вт' },
    dow3: { ko: '수', en: 'Wed', ja: '水', zh: '三', th: 'พ', vi: 'T4', es: 'Mié', ru:'Обвенчались' },
    dow4: { ko: '목', en: 'Thu', ja: '木', zh: '四', th: 'พฤ', vi: 'T5', es: 'Jue', ru:'Чт' },
    dow5: { ko: '금', en: 'Fri', ja: '金', zh: '五', th: 'ศ', vi: 'T6', es: 'Vie', ru:'Пт' },
    dow6: { ko: '토', en: 'Sat', ja: '土', zh: '六', th: 'ส', vi: 'T7', es: 'Sáb', ru:'Суббота' }
  };
  var DOW = [T.dow0, T.dow1, T.dow2, T.dow3, T.dow4, T.dow5, T.dow6];

  /* =====================================================================
     CSS
     ===================================================================== */
  function cssText() {
    var s = '';
    /* ---------- A. 가게 상세 ---------- */
    s += '#v393MineCta,#v386CtaBar.v393MineCtaBar{display:none !important}' +
         '#v386ShopTitle.v386DTitle{font-weight:800 !important;font-size:22px !important;line-height:1.3 !important;letter-spacing:-.3px;font-family:\'Gowun Dodum\',\'Apple SD Gothic Neo\',\'Noto Sans KR\',sans-serif !important;color:#111318}' +
         'html[data-theme="dark"] #v386ShopTitle.v386DTitle{color:#F2F4F8}' +
         /* 상단 메타 한 줄: 평점·태그(왼쪽) + 위치·명함 칩(오른쪽) */
         '.v432MetaRow{display:flex;align-items:center;gap:8px;min-width:0;flex-wrap:nowrap;padding:2px 0 0}' +
         '.v432MetaL{display:flex;align-items:center;gap:5px 7px;flex-wrap:wrap;flex:1 1 auto;min-width:0}' +
         '.v432MetaR{flex:0 0 auto;display:flex;align-items:center;gap:5px}' +
         '.v432LocChip,.v432CardChip{display:inline-flex;align-items:center;gap:4px;min-height:32px;padding:0 10px;border-radius:999px;border:1.5px solid rgba(128,128,128,.34);background:rgba(128,128,128,.06);color:inherit;font-family:inherit;font-size:12px;font-weight:800;cursor:pointer;white-space:nowrap;line-height:1.1;box-sizing:border-box;-webkit-tap-highlight-color:transparent}' +
         '.v432LocChip{max-width:128px}' +
         '.v432LocChip .v386Ico{flex:none;width:14px;height:14px;color:#B45309 !important}' +
         '.v432LocChip span{flex:1 1 auto;min-width:0;max-width:88px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
         '.v432LocChip em{display:none !important}' +
         '.v432CardChip{flex-direction:row !important;margin:0 !important;padding:0 10px !important;border-radius:999px !important;background:linear-gradient(135deg,rgba(255,212,59,.22),rgba(245,158,11,.1)) !important;border-color:#E6B422 !important}' +
         '.v432CardChip .v386CardIco{flex:none;width:20px !important;height:20px !important;border-radius:6px !important}' +
         '.v432CardChip .v386CardIco svg{width:12px !important;height:12px !important}' +
         '.v432CardChip .v386CardTxt,.v432CardChip .v386CardGo{display:none !important}' +
         '.v432CardChip .v432CardLbl{font-size:12px;font-weight:900;color:#7C4A03}' +
         'html[data-theme="dark"] .v432CardChip .v432CardLbl{color:#fde68a}' +
         '.v432MapRow{margin:7px 0 0 !important;display:grid !important;grid-template-columns:repeat(3,minmax(0,1fr)) !important;gap:6px !important;flex-wrap:nowrap !important}' +
         '.v432MapRow .v381BtnSm.v393IcoBtn{min-height:36px !important;border-radius:11px !important}' +
         /* 기본 접힘 시간대 패널 */
         '#v432TimePanel[hidden]{display:none !important}' +
         '.v432TimePanel{display:flex;flex-direction:column;gap:10px}' +
         /* 상품 카드 — 이름 전체 표시 · 하단 시간·가격 진하게 */
         '.v386OptCard{width:170px !important;min-width:170px !important}' +
         '.v386OptCard b{white-space:normal !important;overflow:visible !important;text-overflow:clip !important;word-break:keep-all !important;overflow-wrap:anywhere !important;display:block !important;line-height:1.3 !important;font-weight:800 !important}' +
         '.v386OptCard small{margin-top:auto;font-weight:800 !important;color:#374151 !important}' +
         'html[data-theme="dark"] .v386OptCard small{color:#E5E7EB !important}' +
         '.v386OptCard.on small{color:#7C4A03 !important}' +
         'html[data-theme="dark"] .v386OptCard.on small{color:#fde68a !important}' +
         '.v386OptCard em{font-weight:800 !important}' +
         '#v418NeedDate{display:none !important}' +
         /* 선택 상품 요약 바 — 우측 시간·가격 잘림 수정 */
         '.v386OptName{display:flex !important;align-items:baseline !important;gap:6px !important;flex-wrap:nowrap !important;min-width:0 !important}' +
         '.v386OptName b{flex:1 1 auto;min-width:0;white-space:normal;word-break:keep-all}' +
         '.v386OptName span{flex:0 0 auto !important;margin-left:auto !important;white-space:nowrap !important;overflow:visible !important;text-overflow:clip !important;padding-right:1px}' +
         /* 안심 가격 체크 삭제 */
         '.v385FairLine,#v381BkFair{display:none !important}' +
         /* 강조 타이포그래피 */
         '.v386SegTab{font-size:16px !important;font-weight:800 !important}' +
         '.v386SegTab.on{font-weight:900 !important}' +
         '.v386DateChip{font-size:15px !important;font-weight:800 !important;min-height:42px !important}' +
         '.v386DateChip.on{font-weight:900 !important}' +
         '#v386Acc .v386AccHead[data-acc="pre"],#v386AccMore .v386AccHead,.v432RevHead{font-size:17px !important;font-weight:800 !important;letter-spacing:-.2px}' +
         '#v386Acc .v386AccHead[data-acc="pre"] span,#v386AccMore .v386AccHead span,.v432RevHead span{font-weight:800}' +
         '.v386SecTtl b{font-weight:900}' +
         /* 이용후기 아코디언 */
         '.v432RevSec{padding-top:10px !important}' +
         '.v432RevItem{border-bottom:1px solid rgba(128,128,128,.18)}' +
         '.v432RevBody[hidden]{display:none !important}' +
         '.v432RevBody{padding:0 2px 12px;display:flex;flex-direction:column;gap:8px}' +
         /* HoneyWay 우측 버튼 아이콘만 */
         '#v385BkTop .v386TopBtn>span{display:none !important}' +
         '#v385BkTop .v386TopBtn{flex-direction:row !important;min-width:40px !important;width:40px !important;padding:0 !important;height:40px !important}' +
         '#v385BkTop .v386TopBtn .v386Ico{width:20px !important;height:20px !important}' +
         '#v385BkTop .v386TopBtn .v392FavBadge{position:absolute !important;top:0 !important;right:0 !important;min-width:16px !important;height:16px !important;line-height:14px !important;font-size:10px !important;padding:0 3px !important}' +
         '#v385BkTop .v386TopBtn.v392FavBtn span{display:none !important}';

    /* ---------- B. 오너 모드 ---------- */
    s += '#v381OwnerModal,#v381OwnerModal *{font-family:\'Gowun Dodum\',\'Apple SD Gothic Neo\',\'Noto Sans KR\',sans-serif !important}' +
         '#v381OwnerModal .v381Sheet{background:#FFFFFF !important}' +
         'html[data-theme="dark"] #v381OwnerModal .v381Sheet{background:#1D212A !important}' +
         '#v381OwnerBody .v381SecTtl{display:flex !important;align-items:center !important;flex-wrap:nowrap !important;gap:6px !important;margin:12px 0 6px !important}' +
         '#v381OwnerBody .v381SecTtl>b{white-space:nowrap !important;flex:0 0 auto !important;font-weight:900 !important;font-size:15.5px !important}' +
         '#v381OwnerBody .v381SecTtl>span{display:none !important}' +
         '.v432HiddenInp{position:absolute !important;width:1px !important;height:1px !important;opacity:0 !important;pointer-events:none !important;overflow:hidden !important;margin:0 !important;padding:0 !important;border:0 !important}' +
         '.v432HideLbl{display:none !important}' +
         '#v432CatChips{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:7px;margin:2px 0 4px}' +
         '.v432CatChip{min-height:46px;border-radius:12px;border:1.5px solid rgba(128,128,128,.35);background:#FFFFFF;color:#374151;font-family:inherit;font-size:14px;font-weight:800;cursor:pointer}' +
         '.v432CatChip.on{border-color:var(--v427Theme,#2563EB) !important;background:var(--v427Theme,#2563EB) !important;color:var(--v427Ink,#FFFFFF) !important;font-weight:900;box-shadow:inset 0 0 0 2px rgba(255,255,255,.65)}' +
         '.v432CatChip.on:after{content:\' ✓\';font-weight:900}' +
         'html[data-theme="dark"] .v432CatChip{background:#1C2028;color:#E5E7EB;border-color:#3B4354}' +
         'html[data-theme="dark"] .v432CatChip.on{background:var(--v427Theme,#2563EB) !important;color:var(--v427Ink,#FFFFFF) !important;border-color:var(--v427Theme,#2563EB) !important}' +
         /* v436: 2단 세부 카테고리 펼침 */
         '#v436CatWrap{display:flex;flex-direction:column;gap:6px;margin:2px 0 6px}' +
         '#v432CatChips{margin:0}' +
         '#v436SubWrap{display:flex;flex-direction:column;gap:6px}' +
         '#v436SubToggle{display:flex;align-items:center;gap:6px;min-height:42px;padding:0 12px;border-radius:12px;border:1.5px solid rgba(128,128,128,.35);background:#FFFFFF;color:#374151;font-family:inherit;font-size:13.5px;font-weight:800;cursor:pointer;text-align:left}' +
         '#v436SubToggle .v436SubLab{flex:none;color:#6B7280;font-weight:800}' +
         '#v436SubToggle b{flex:1 1 auto;min-width:0;color:var(--v427Theme,#2563EB);font-weight:900;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
         '#v436SubToggle i{flex:none;font-style:normal;color:#6B7280}' +
         '#v436SubList{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px;padding:8px;border:1.5px solid rgba(128,128,128,.22);border-radius:12px;background:#FAFAFA}' +
         '#v436SubList[hidden]{display:none !important}' +
         '.v436SubChip{min-height:40px;padding:4px 6px;border-radius:10px;border:1.5px solid rgba(128,128,128,.3);background:#FFFFFF;color:#374151;font-family:inherit;font-size:13px;font-weight:800;cursor:pointer;white-space:normal;line-height:1.2;word-break:keep-all}' +
         '.v436SubChip.on{border-color:var(--v427Theme,#2563EB) !important;background:var(--v427Theme,#2563EB) !important;color:var(--v427Ink,#FFFFFF) !important;font-weight:900}' +
         '#v436SubCustomWrap{display:flex;gap:6px}' +
         '#v436SubCustomWrap[hidden]{display:none !important}' +
         '#v436SubCustom{flex:1 1 auto;min-width:0;min-height:40px;padding:0 10px;border-radius:10px;border:1.5px solid rgba(128,128,128,.35);background:#FFFFFF;color:#111827;font-family:inherit;font-size:13px;font-weight:700;box-sizing:border-box}' +
         '#v436SubCustomSave{flex:none;min-height:40px;padding:0 12px;border-radius:10px;border:1.5px solid var(--v427Theme,#2563EB);background:var(--v427Theme,#2563EB);color:var(--v427Ink,#FFFFFF);font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
         'html[data-theme="dark"] #v436SubToggle,html[data-theme="dark"] .v436SubChip,html[data-theme="dark"] #v436SubCustom{background:#1C2028;color:#E5E7EB;border-color:#3B4354}' +
         'html[data-theme="dark"] #v436SubList{background:#151922;border-color:#3B4354}' +
         /* v438: 저장 완료된 가게는 대분류 4대 칩 잠금(선택된 1개만 강조 · 나머지는 흐리게 + 안내 1줄) */
         '#v432CatChips.v438Locked .v432CatChip:not(.on){opacity:.5;cursor:not-allowed;background:#F3F4F6 !important;color:#6B7280 !important;border-style:dashed !important;box-shadow:none !important}' +
         '#v432CatChips.v438Locked .v432CatChip:not(.on):after{content:\'\';}' +
         'html[data-theme="dark"] #v432CatChips.v438Locked .v432CatChip:not(.on){background:#161A22 !important;color:#8B95A5 !important}' +
         '#v438CatLockNote{margin:1px 0 2px;font-size:12px;font-weight:800;color:#6B7280;line-height:1.35;text-align:center}' +
         '#v438CatLockNote[hidden]{display:none !important}' +
         'html[data-theme="dark"] #v438CatLockNote{color:#AAB3C2}' +
         /* 가게 공개 상태 — 4버튼 통합 */
         '#v392PublishBox .v432PubGrid{display:grid !important;grid-template-columns:repeat(4,minmax(0,1fr)) !important;gap:5px !important;flex-wrap:nowrap !important}' +
         '#v392PublishBox .v432PubGrid .v381BtnSm{min-width:0 !important;flex:none !important;width:100% !important;min-height:42px !important;padding:3px 2px !important;font-size:11.5px !important;font-weight:800 !important;line-height:1.15 !important;white-space:normal !important;word-break:keep-all !important;background:#FFFFFF !important;color:#374151 !important;border:1.5px solid rgba(128,128,128,.4) !important}' +
         'html[data-theme="dark"] #v392PublishBox .v432PubGrid .v381BtnSm{background:#1C2028 !important;color:#E5E7EB !important}' +
         '#v392PublishBox .v432PubGrid .v432BizOpen.on{background:#DCFCE7 !important;border-color:#16A34A !important;color:#166534 !important}' +
         '#v392PublishBox .v432PubGrid .v432BizClosed.on{background:#E5E7EB !important;border-color:#6B7280 !important;color:#374151 !important}' +
         'html[data-theme="dark"] #v392PublishBox .v432PubGrid .v432BizOpen.on{background:#052e16 !important;color:#bbf7d0 !important}' +
         'html[data-theme="dark"] #v392PublishBox .v432PubGrid .v432BizClosed.on{background:#374151 !important;color:#E5E7EB !important}' +
         '#v392PublishBox .v432PubGrid .v392PubOffBtn{border-color:#D97706 !important;color:#92400E !important}' +
         '#v392PublishBox .v432PubGrid .v392DelBtn{border-color:#DC2626 !important;color:#991B1B !important}' +
         'html[data-theme="dark"] #v392PublishBox .v432PubGrid .v392PubOffBtn{color:#fde68a !important}' +
         'html[data-theme="dark"] #v392PublishBox .v432PubGrid .v392DelBtn{color:#FCA5A5 !important}' +
         /* 영업시간 칩 + 시간 선택기 */
         '#v432HoursBox{display:flex;flex-direction:column;gap:8px;margin:2px 0 8px}' +
         '.v432HoursTop{display:flex;align-items:center;gap:6px;flex-wrap:nowrap}' +
         '.v432HourChip{flex:1 1 0;min-width:0;min-height:42px;border-radius:11px;border:1.5px solid rgba(128,128,128,.38);background:#FFFFFF;color:#374151;font-family:inherit;font-size:13.5px;font-weight:800;cursor:pointer}' +
         '.v432HourChip.on{border-color:var(--v427Theme,#2563EB) !important;background:var(--v427Theme,#2563EB) !important;color:var(--v427Ink,#FFFFFF) !important;font-weight:900}' +
         'html[data-theme="dark"] .v432HourChip{background:#1C2028;color:#E5E7EB}' +
         '.v432HourSelRow{display:flex;align-items:center;gap:6px}' +
         '.v432HourSelRow select{flex:1 1 0;min-width:0;min-height:44px;border-radius:11px;border:1.5px solid rgba(128,128,128,.38);background:#FFFFFF;color:#111318;font-family:inherit;font-size:14px;font-weight:800;padding:0 6px;box-sizing:border-box}' +
         'html[data-theme="dark"] .v432HourSelRow select{background:#1C2028;color:#F2F4F8}' +
         '.v432HourTilde{flex:none;font-weight:900;color:#6B7280}' +
         '#v432HoursPrev{font-size:12px;font-weight:800;color:#64748B}' +
         'html[data-theme="dark"] #v432HoursPrev{color:#AAB3C2}' +
         /* 위치 붙여넣기 */
         '.v432PasteRow{display:flex;align-items:center;gap:6px}' +
         '.v432PasteRow input{flex:1 1 auto !important;min-width:0 !important}' +
         '.v432PasteBtn{flex:none;min-height:46px;padding:0 14px;border-radius:12px;border:1.5px solid var(--v427Theme,#2563EB);background:#FFFFFF;color:var(--v427Theme,#2563EB);font-family:inherit;font-size:13.5px;font-weight:900;cursor:pointer;white-space:nowrap}' +
         'html[data-theme="dark"] .v432PasteBtn{background:#1C2028}' +
         /* 예약 취소 규정 — N일 전까지 */
         '#v394CancelRuleSeg{grid-template-columns:repeat(4,minmax(0,1fr)) !important}' +
         '.v394SegBtn.v432CancelDaysBtn{min-width:0;padding:0 2px;font-size:12.5px !important}' +
         '.v432DaysRow{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin-top:6px}' +
         '.v432DaysRow[hidden]{display:none !important}' +
         '.v394RuleDetail.v432HideDetail{display:none !important}' +
         /* 제휴 할인권 통합 + (?) */
         '#v394PromoFld .v432PromoHead{display:flex !important;align-items:center !important;gap:6px !important;margin:0 0 6px !important}' +
         '#v394PromoFld .v432PromoHead>b{font-size:15.5px;font-weight:900;white-space:nowrap}' +
         '#v394PromoFld>span:first-child{display:none !important}' +
         '#v394PromoFld #v420TierBox{margin-top:8px !important;padding-top:8px !important;border-top:1.5px dashed rgba(128,128,128,.32)}' +
         '#v394PromoFld #v420TierBox>b{display:none !important}' +
         '#v394PromoFld .v394RuleHint{display:none !important}' +
         '#v432TierHelpOv{position:fixed;inset:0;z-index:100200;display:flex;align-items:center;justify-content:center;padding:16px;box-sizing:border-box;background:rgba(8,10,14,.58)}' +
         '#v432TierHelpOv[hidden]{display:none !important}' +
         '.v432OvCard{width:100%;max-width:400px;background:#FFFFFF;color:#111318;border-radius:20px;padding:16px 16px 14px;box-shadow:0 18px 60px rgba(0,0,0,.45);box-sizing:border-box;display:flex;flex-direction:column;gap:10px}' +
         'html[data-theme="dark"] .v432OvCard{background:#1D212A;color:#F2F4F8}' +
         '.v432OvHead{display:flex;align-items:center;gap:8px}' +
         '.v432OvHead b{flex:1;font-size:16px;font-weight:900}' +
         '.v432OvX{flex:none;width:32px;height:32px;border-radius:50%;border:0;background:rgba(128,128,128,.18);color:inherit;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
         '.v432OvList{margin:0;padding:0;list-style:none;display:flex;flex-direction:column;gap:7px}' +
         '.v432OvList li{position:relative;padding-left:16px;font-size:13.5px;font-weight:700;line-height:1.5;color:#334155;word-break:keep-all}' +
         '.v432OvList li:before{content:"";position:absolute;left:3px;top:7px;width:6px;height:6px;border-radius:50%;background:var(--v427Theme,#2563EB)}' +
         'html[data-theme="dark"] .v432OvList li{color:#CBD5E1}' +
         '.v432OvBtns{display:flex;gap:8px}' +
         '.v432OvBtns button{flex:1 1 0;min-height:46px;border-radius:12px;font-family:inherit;font-size:14px;font-weight:900;cursor:pointer}' +
         '.v432SponsorBtn{border:1.5px solid var(--v427Theme,#2563EB);background:var(--v427Theme,#2563EB);color:var(--v427Ink,#FFFFFF)}' +
         '.v432OvClose{border:1.5px solid rgba(128,128,128,.4);background:transparent;color:inherit}' +
         /* 상세 안내 소제목 번호 */
         '.v396SubTtl.v432SubTtl{font-size:14.5px !important;font-weight:900 !important;white-space:nowrap;margin-top:10px}';

    /* ---------- C. POS 매출·통계 ---------- */
    s += '#v419PosMain .v417PosSum,#v419PosMain #v419SalesSub{display:none !important}' +
         '.v432SalTop{display:flex;flex-direction:column;gap:7px;margin:0 0 8px}' +
         '.v432PerRow{display:flex;align-items:center;gap:5px}' +
         '.v432PerBtn{flex:1 1 0;min-width:0;min-height:36px;border-radius:10px;border:1.5px solid rgba(128,128,128,.35);background:#FFFFFF;color:#4B5563;font-family:inherit;font-size:12.5px;font-weight:800;cursor:pointer;padding:0 2px}' +
         '.v432PerBtn.on{background:var(--v427Theme,#2563EB) !important;border-color:var(--v427Theme,#2563EB) !important;color:var(--v427Ink,#FFFFFF) !important;font-weight:900}' +
         'html[data-theme="dark"] .v432PerBtn{background:#1C2028;color:#C7CED9}' +
         '#v432StatsBtn{flex:0 0 auto;min-height:36px;padding:0 10px;border-radius:10px;border:1.5px solid var(--v427Theme,#2563EB);background:#FFFFFF;color:var(--v427Theme,#2563EB);font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer;white-space:nowrap}' +
         'html[data-theme="dark"] #v432StatsBtn{background:#1C2028}' +
         '#v432StatsBtn.on{background:var(--v427Theme,#2563EB) !important;color:var(--v427Ink,#FFFFFF) !important}' +
         '.v432SalCards{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px}' +
         '.v432SalCard{display:flex;flex-direction:column;gap:2px;padding:8px 10px;border-radius:12px;border:1.5px solid rgba(128,128,128,.26);background:#FFFFFF;min-width:0}' +
         'html[data-theme="dark"] .v432SalCard{background:#1C2028}' +
         '.v432SalCard small{font-size:11px;font-weight:800;color:#6B7280}' +
         '.v432SalCard b{font-size:16px;font-weight:900;color:var(--v427Theme,#2563EB);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
         '.v432SalMethods{font-size:11.5px;font-weight:800;color:#4B5563;display:flex;gap:8px;flex-wrap:wrap}' +
         'html[data-theme="dark"] .v432SalMethods{color:#BAC2CF}' +
         '.v432StatsView{display:flex;flex-direction:column;gap:10px;margin:0 0 10px;padding:10px;border-radius:14px;border:1.5px solid rgba(128,128,128,.28);background:rgba(128,128,128,.04)}' +
         '.v432StatsView[hidden]{display:none !important}' +
         '.v432StHead{display:flex;align-items:center;gap:8px}' +
         '.v432StHead b{font-size:15px;font-weight:900}' +
         '.v432StHead span{flex:1;min-width:0;font-size:10.5px;font-weight:700;color:#6B7280;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
         '.v432StClose{flex:none;min-height:30px;padding:0 10px;border-radius:999px;border:1.5px solid rgba(128,128,128,.4);background:transparent;color:inherit;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer}' +
         '.v432StBlock{display:flex;flex-direction:column;gap:5px}' +
         '.v432StBlock>b{font-size:12.5px;font-weight:900;color:#374151}' +
         'html[data-theme="dark"] .v432StBlock>b{color:#E5E7EB}' +
         '.v432Bars{display:flex;align-items:flex-end;gap:3px;height:92px}' +
         '.v432Bar{flex:1 1 0;min-width:0;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;gap:2px;height:100%}' +
         '.v432BarVal{font-size:8px;font-weight:800;color:#6B7280;white-space:nowrap;overflow:hidden;max-width:100%}' +
         '.v432BarFill{width:86%;min-height:2px;border-radius:4px 4px 0 0;background:var(--v427Theme,#2563EB)}' +
         '.v432BarFill.zero{background:rgba(128,128,128,.28)}' +
         '.v432BarLb{font-size:8.5px;font-weight:800;color:#6B7280;white-space:nowrap;overflow:hidden;max-width:100%}' +
         '.v432HBars{display:flex;flex-direction:column;gap:4px}' +
         '.v432HRow{display:flex;align-items:center;gap:6px}' +
         '.v432HRow small{flex:0 0 74px;font-size:10.5px;font-weight:800;color:#4B5563;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
         'html[data-theme="dark"] .v432HRow small{color:#C7CED9}' +
         '.v432HTrack{flex:1 1 auto;height:12px;border-radius:999px;background:rgba(128,128,128,.16);overflow:hidden}' +
         '.v432HFill{display:block;height:100%;border-radius:999px;background:var(--v427Theme,#2563EB)}' +
         '.v432HRow b{flex:0 0 auto;font-size:10.5px;font-weight:900;color:#374151;white-space:nowrap}' +
         'html[data-theme="dark"] .v432HRow b{color:#E5E7EB}' +
         '.v432StEmpty{font-size:11.5px;font-weight:800;color:#6B7280;padding:4px 0}';

    /* ---------- 프로필 카드 ☆ 위치 ---------- */
    s += '.ch3-profilecard{position:relative !important}' +
         '.ch3-profilecard .v431ProfStar{position:absolute !important;top:8px !important;right:8px !important;z-index:3 !important}';

    /* ---------- D. GPU 가속 & 드래그 최적화 ---------- */
    s += 'html.v403Split #v389Win.v417InSlot,html.v403Split #ch3App.v417InSlot,html.v403Split #v417Pos.v417InSlot,html.v403Split #v381OwnerModal.v417InSlot,html.v403Split #v422HandsWin.v417InSlot,html.v403Split #v422AiWin.v417InSlot,#v389Win,#v381OwnerModal .v381Sheet,#ch3App .ch3-sheet{contain:layout style;will-change:transform}' +
         'body.jb432-dragging *{transition:none !important;backdrop-filter:none !important;-webkit-backdrop-filter:none !important}' +
         'body.jb432-dragging{overscroll-behavior:none !important;touch-action:none !important}' +
         'body.jb432-dragging #v389WinBody,body.jb432-dragging #v389Win .v389Body,body.jb432-dragging #ch3Main,body.jb432-dragging #v417PosBody,body.jb432-dragging #v417Pos .v419PosMain,body.jb432-dragging #v386Detail,body.jb432-dragging #v381OwnerBody,body.jb432-dragging #v386Home{pointer-events:none !important}' +
         'body.jb432-dragging .v417InSlot,body.jb432-dragging #v389Win,body.jb432-dragging #ch3App,body.jb432-dragging #v417Pos,body.jb432-dragging #v381OwnerModal .v381Sheet{will-change:transform !important}' +
         /* HoneyWay 목록 전환 시 무거운 카드 렌더 지연 */
         '#v386Home .v388Ad,#v386Home .v386Card{content-visibility:auto;contain-intrinsic-size:220px 260px}';
    return s;
  }
  function injectCss() {
    try {
      if (el('v432Css')) return;
      var st = document.createElement('style'); st.id = 'v432Css'; st.textContent = cssText();
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* =====================================================================
     A. 가게 상세 폴리시
     ===================================================================== */
  var REV = { open: false };
  function detailRoot() { try { return el('v386Detail'); } catch (e) { return null; } }
  function activeShop() {
    try { var j = J381(); var S = (j && j.book && j.book.activeState) ? j.book.activeState() : null; return (S && S.shop) ? S.shop : null; } catch (e) { return null; }
  }
  function dateSelectedInDetail() { return !!qs('#v386DateChips .v386DateChip.on'); }

  function ensureReviewsSection(root) {
    try {
      if (!root) return;
      var sec = el('v432SecReviews');
      if (sec) { paintRevAcc(); return; }
      var guide = el('v386SecGuide');
      if (!guide || !guide.parentNode) return;
      sec = document.createElement('section');
      sec.className = 'v386Sec v432RevSec';
      sec.id = 'v432SecReviews';
      sec.setAttribute('data-v386-sec', 'reviews');
      sec.innerHTML = '<div class="v386Acc"><div class="v386AccItem v432RevItem" id="v432RevAcc">' +
        '<button type="button" class="v386AccHead v432RevHead" id="v432RevHead" aria-expanded="false"><span>' + esc(tr('revTitle')) + '</span><i aria-hidden="true">⌄</i></button>' +
        '<div class="v386AccBody v432RevBody" id="v432RevBody" hidden>' + buildRevBody() + '</div></div></div>';
      if (guide.nextSibling) guide.parentNode.insertBefore(sec, guide.nextSibling); else guide.parentNode.appendChild(sec);
      paintRevAcc();
    } catch (e) { }
  }
  function starsStr(rate) { var full = Math.round(Number(rate) || 0), out = '', i; for (i = 1; i <= 5; i++) out += (i <= full) ? '★' : '☆'; return out; }
  function rmu(u) { try { if (typeof window.v398ResolveMediaUrl === 'function') return window.v398ResolveMediaUrl(u); } catch (e) { } return String(u == null ? '' : u); }
  function buildRevBody() {
    var s = activeShop() || {};
    var rate = num(s.ratingAvg || s.rating), rc = num(s.ratingCount || s.reviewCount);
    var h = '';
    if (rate > 0) h += '<div class="v386RevSum"><b class="v386RevScore">' + (Math.round(rate * 10) / 10) + '</b><div><div class="v386RevStars" aria-hidden="true">' + starsStr(rate) + '</div><small>' + esc(tr('revSub', { n: rc })) + '</small></div></div>';
    var rvs = Array.isArray(s.reviews) ? s.reviews : [];
    if (!rvs.length) {
      h += '<div class="v386RevEmpty" id="v432RevEmpty">' + esc(tr('revEmpty')) + '</div>';
    } else {
      h += '<div class="v386RevList" id="v432RevList">';
      for (var i = 0; i < rvs.length; i++) {
        var rv = rvs[i] || {};
        h += '<div class="v386RevItem"><b>' + esc(rv.name || '여행자') + ' <span>★ ' + num(rv.rating) + '</span></b><p>' + esc(rv.text || '') + '</p>';
        if (Array.isArray(rv.photos) && rv.photos.length) {
          var ph = []; for (var k = 0; k < rv.photos.length && ph.length < 3; k++) if (rv.photos[k]) ph.push(rv.photos[k]);
          if (ph.length) { h += '<div class="v386RevPhotos">'; for (var q = 0; q < ph.length; q++) h += '<img src="' + esc(rmu(ph[q])) + '" alt="" onerror="try{window.v398ImgErr(this)}catch(e){}\">'; h += '</div>'; }
        }
        h += '</div>';
      }
      h += '</div>';
    }
    return h;
  }
  function paintRevAcc() {
    try {
      var head = el('v432RevHead'); var body = el('v432RevBody'); if (!head || !body) return;
      head.setAttribute('aria-expanded', REV.open ? 'true' : 'false');
      var item = head.parentNode; if (item && item.classList) { if (REV.open) item.classList.add('open'); else item.classList.remove('open'); }
      body.hidden = !REV.open;
      var ic = head.querySelector('i'); if (ic) ic.textContent = REV.open ? '⌃' : '⌄';
    } catch (e) { }
  }
  function openReviewsAcc(scroll) {
    try {
      var sec = el('v432SecReviews'); if (!sec) { ensureReviewsSection(detailRoot()); sec = el('v432SecReviews'); }
      REV.open = true; paintRevAcc();
      if (scroll && sec && sec.scrollIntoView) { try { sec.scrollIntoView({ behavior: 'smooth', block: 'start' }); } catch (e0) { sec.scrollIntoView(); } }
      return true;
    } catch (e) { return false; }
  }

  function fixOptCards(root) {
    try {
      var cards = qsa('.v386OptCard', root || document);
      for (var i = 0; i < cards.length; i++) {
        var c = cards[i];
        var em = c.querySelector('em');
        if (em && em.id === 'v418NeedDate') { if (em.parentNode) em.parentNode.removeChild(em); }
        var sm = c.querySelector('small');
        if (sm && sm !== c.lastElementChild) c.appendChild(sm);
      }
    } catch (e) { }
  }

  function enhanceDetail() {
    try {
      var d = detailRoot(); if (!d) return;
      var head = d.querySelector('.v386DHead');
      if (head && head.getAttribute('data-v432') !== '1') {
        var rating = el('v386Rating'); var tags = el('v386Tags');
        var locRow = el('v386LocRow'); var cardBtn = el('v386ShopCardBtn');
        var row = document.createElement('div'); row.className = 'v432MetaRow'; row.id = 'v432MetaRow';
        var mL = document.createElement('div'); mL.className = 'v432MetaL';
        var mR = document.createElement('div'); mR.className = 'v432MetaR';
        row.appendChild(mL); row.appendChild(mR);
        if (rating && rating.parentNode) mL.appendChild(rating);
        if (tags && tags.parentNode) mL.appendChild(tags);
        if (locRow) {
          addClass(locRow, 'v432LocChip');
          locRow.setAttribute('aria-label', tr('locInfo')); locRow.title = tr('locInfo');
          mR.appendChild(locRow);
        }
        if (cardBtn) {
          addClass(cardBtn, 'v432CardChip');
          cardBtn.setAttribute('aria-label', tr('cardShort')); cardBtn.title = tr('cardShort');
          if (!cardBtn.querySelector('.v432CardLbl')) {
            var lb = document.createElement('span'); lb.className = 'v432CardLbl'; lb.textContent = tr('cardShort');
            cardBtn.appendChild(lb);
          }
          mR.appendChild(cardBtn);
        }
        /* 위치·명함 행은 제목 바로 아래에 */
        var title = el('v386ShopTitle');
        if (title && title.parentNode === head) { if (title.nextSibling) head.insertBefore(row, title.nextSibling); else head.appendChild(row); }
        else if (rating && rating.parentNode === head) head.insertBefore(row, head.firstChild); else head.appendChild(row);
        /* 안내 섹션의 위치 박스 삭제 + 지도 3버튼 상단 이동 */
        var locBox = el('v381BkLocation'); if (locBox && locBox.parentNode) locBox.parentNode.removeChild(locBox);
        var gbtns = el('v393GuideBtns');
        if (gbtns) {
          addClass(gbtns, 'v432MapRow');
          if (row.nextSibling) head.insertBefore(gbtns, row.nextSibling); else head.appendChild(gbtns);
        }
        var pickHint = el('v418PickHint'); if (pickHint && pickHint.parentNode) pickHint.parentNode.removeChild(pickHint);
        var fair = el('v381BkFair'); if (fair && fair.parentNode) fair.parentNode.removeChild(fair);
        head.setAttribute('data-v432', '1');
      }
      var guideSec = el('v386SecGuide');
      if (guideSec) {
        var hasChild = false;
        for (var gc = 0; gc < guideSec.children.length; gc++) { if (!hasClass(guideSec.children[gc], 'v432MapRow')) { hasChild = true; break; } }
        guideSec.style.display = hasChild ? '' : 'none';
      }
      /* 시간대 기본 접힘 패널 */
      var items = el('v381BkItems'); var det = el('v386OptDetail');
      var panel = el('v432TimePanel');
      if (items && !panel) {
        panel = document.createElement('div'); panel.id = 'v432TimePanel'; panel.className = 'v432TimePanel';
        items.parentNode.insertBefore(panel, items);
        panel.appendChild(items);
        if (det && det.parentNode) panel.appendChild(det);
        panel.setAttribute('data-v432-bound', '1');
      } else if (panel) {
        if (items && items.parentNode !== panel) panel.appendChild(items);
        if (det && det.parentNode !== panel) panel.appendChild(det);
      }
      if (panel) panel.hidden = !dateSelectedInDetail();
      fixOptCards(d);
      /* 이용후기 아코디언 */
      ensureReviewsSection(d);
      /* 폐지된 이용후기 팝업이 열려 있으면 닫는다 */
      var rs = el('v392ReviewsSheet'); if (rs && !rs.hidden) rs.hidden = true;
    } catch (e) { }
  }

  /* =====================================================================
     B. 오너 모드 — 1. 기본 정보 정리
     ===================================================================== */
  var CAT4 = [['massage', '마사지·스파'], ['food', '식당·카페'], ['hotel', '호텔·숙박'], ['tour', '투어·액티비티']];
  /* v436: 1단 대분류(플랫폼) 4종 + 2단 세부 카테고리(펼침 선택 · 직접 입력) */
  var SUB4 = {
    massage: [['massage', '마사지·스파'], ['thai', '타이 마사지'], ['aroma', '아로마·스파'], ['foot', '발 마사지'], ['beauty', '뷰티·네일'], ['tattoo', '타투'], ['barber', '이발·바버'], ['__custom', '직접 입력']],
    food: [['food', '식당·카페'], ['local', '현지 식당'], ['korean', '한식'], ['seafood', '해산물'], ['cafe', '카페·디저트'], ['bar', '바·루프탑'], ['__custom', '직접 입력']],
    hotel: [['hotel', '호텔·숙박'], ['hotel_only', '호텔'], ['resort', '리조트'], ['poolvilla', '풀빌라'], ['guesthouse', '게스트하우스·호스텔'], ['__custom', '직접 입력']],
    tour: [['tour', '투어·액티비티'], ['daytour', '데이 투어'], ['activity', '액티비티·체험'], ['car', '차량·픽업'], ['ticket', '티켓·입장권'], ['class', '클래스'], ['__custom', '직접 입력']]
  };
  var LS_SUB436 = 'jb436_subcat_v1';
  var CUSTOM436 = { open: false };
  var PLAT_SYNC436 = { sid: '', plat: '' };
  var HOURS_MODES = ['매일', '주중', '주말'];

  function prevSecTtl(node) {
    try {
      var n = node ? node.previousElementSibling : null; var guard = 0;
      while (n && guard < 4) { if (n.classList && n.classList.contains('v381SecTtl')) return n; n = n.previousElementSibling; guard++; }
    } catch (e) { }
    return null;
  }
  function mkTtl(text, id) {
    var d = document.createElement('div'); d.className = 'v381SecTtl v432OwnTtl';
    if (id) d.id = id;
    var b = document.createElement('b'); b.textContent = text; d.appendChild(b);
    return d;
  }

  /* ---- 가게 공개 상태 — [게재 중 | 휴무 | 내려두기(비공개) | 삭제] ---- */
  function enhancePublishBox() {
    try {
      var box = el('v392PublishBox'); if (!box) return;
      if (el('v432BizOpen')) return;
      var note = box.querySelector('.v392PublishNote'); if (note && note.parentNode) note.parentNode.removeChild(note);
      var row = box.querySelector('.v392PublishBtns'); if (!row) return;
      var f = OForm() || {};
      var bz = (String(f.bizStatus || '') === 'closed') ? 'closed' : 'open';
      addClass(row, 'v432PubGrid');
      var b1 = document.createElement('button'); b1.type = 'button'; b1.id = 'v432BizOpen';
      b1.className = 'v381BtnSm v432BizBtn v432BizOpen' + (bz === 'open' ? ' on' : '');
      b1.setAttribute('data-v381-act', 'ownerBizStatus'); b1.setAttribute('data-v', 'open'); b1.textContent = '게재 중';
      var b2 = document.createElement('button'); b2.type = 'button'; b2.id = 'v432BizClosed';
      b2.className = 'v381BtnSm v432BizBtn v432BizClosed' + (bz === 'closed' ? ' on' : '');
      b2.setAttribute('data-v381-act', 'ownerBizStatus'); b2.setAttribute('data-v', 'closed'); b2.textContent = '휴무';
      row.insertBefore(b1, row.firstChild); row.insertBefore(b2, b1.nextSibling);
    } catch (e) { }
  }

  /* ---- 2. 카테고리 — 4대 플랫폼 칩 + 2단 세부 카테고리 ---- */
  function platformLabel436(k) { for (var i = 0; i < CAT4.length; i++) if (CAT4[i][0] === k) return CAT4[i][1]; return String(k || ''); }
  function subDefs436(p) { return SUB4[p] || []; }
  function subLabelOf436(p, key) { var a = subDefs436(p); for (var i = 0; i < a.length; i++) if (a[i][0] === key) return a[i][1]; return ''; }
  function subKeyOfLabel436(p, lab) { var a = subDefs436(p); for (var i = 0; i < a.length; i++) if (a[i][1] === lab) return a[i][0]; return '__custom'; }
  function defaultSub436(p) { var a = subDefs436(p); if (a.length) return { key: a[0][0], label: a[0][1] }; return { key: '__custom', label: '기타' }; }
  /* 기존 v381OBCategory 값(beauty · cafe · restaurant · shopping · taxi · etc 등)을 4대 플랫폼으로 자동 매핑 */
  function platformOf436(c) {
    var s = String(c == null ? '' : c).replace(/^\s+|\s+$/g, '').toLowerCase();
    if (!s) return 'massage';
    if (/^(food|restaurant|cafe|coffee|local|korean|seafood|bar|shopping)$/.test(s) || /식당|맛집|카페|restaurant|cafe|food/.test(s)) return 'food';
    if (/^(hotel|hotel_only|stay|inn|resort|poolvilla|guesthouse)$/.test(s) || /호텔|숙박|hotel|resort|guesthouse/.test(s)) return 'hotel';
    if (/^(tour|tours|tour_only|daytour|activity|activities|experience|trip|ticket|tickets|class|car|taxi)$/.test(s) || /투어|액티비티|tour|activity|experience/.test(s)) return 'tour';
    if (/^(massage|thai|aroma|foot|beauty|tattoo|barber|suit|etc)$/.test(s) || /마사지|스파|뷰티|네일|타투|massage|spa|beauty|nail/.test(s)) return 'massage';
    return 'massage';
  }
  function legacySub436(platform, raw, f) {
    var s = String(raw == null ? '' : raw).replace(/^\s+|\s+$/g, '').toLowerCase();
    var lab = (f && f.categoryLabel) ? String(f.categoryLabel).trim() : '';
    if (s === 'etc') return { key: '__custom', label: lab || '기타' };
    if (s === 'suit') return { key: '__custom', label: lab || '맞춤정장' };
    if (s === 'shopping') return { key: '__custom', label: lab || '쇼핑' };
    if (s === 'taxi') return { key: 'car', label: subLabelOf436('tour', 'car') };
    if (s === 'restaurant') return { key: 'food', label: subLabelOf436('food', 'food') };
    if (s === 'cafe' || s === 'coffee') return { key: 'cafe', label: subLabelOf436('food', 'cafe') };
    if (s === 'activity' || s === 'activities' || s === 'experience') return { key: 'activity', label: subLabelOf436('tour', 'activity') };
    if (s === 'resort') return { key: 'resort', label: subLabelOf436('hotel', 'resort') };
    if (lab) { var lk = subKeyOfLabel436(platform, lab); if (lk && lk !== '__custom') return { key: lk, label: lab }; }
    var l1 = subLabelOf436(platform, s); if (l1) return { key: s, label: l1 };
    if (!s || s === platform) return defaultSub436(platform);
    return { key: '__custom', label: lab || String(raw || '기타').slice(0, 30) };
  }
  function subStore436() { try { var o = JSON.parse(localStorage.getItem(LS_SUB436) || '{}'); return (o && typeof o === 'object') ? o : {}; } catch (e) { return {}; } }
  function subSaved436(sid) { var a = subStore436(); var r = a[String(sid || '')]; return (r && typeof r === 'object') ? r : null; }
  function subSave436(sid, platform, key, label) { try { if (!sid) return; var a = subStore436(); a[String(sid)] = { plat: String(platform), key: String(key), label: String(label || '').slice(0, 30) }; localStorage.setItem(LS_SUB436, JSON.stringify(a)); } catch (e) { } }
  function shopId432() {
    /* v438 P0: 오너 모달이 열려 있으면 편집 중인 가게, 아니면 단일 현재 가게(예약 현황 선택 shopId) — 모든 저장소가 같은 shopId 키를 쓴다 */
    try { var om = el('v381OwnerModal'); var O = OState();
      if (om && !om.hidden && O) { if (O.form && O.form.shopId) return String(O.form.shopId); if (O.form && O.form._draftId) return String(O.form._draftId); if (O.shop && O.shop.shopId) return String(O.shop.shopId); if (O.shop && O.shop._draftId) return String(O.shop._draftId); }
    } catch (e0) { }
    try { if (typeof window.jb438CurrentShopId === 'function') { var cid = String(window.jb438CurrentShopId() || ''); if (cid) return cid; } } catch (eH) { }
    try { var O2 = OState(); if (O2) { if (O2.shop && O2.shop.shopId) return String(O2.shop.shopId); if (O2.form && O2.form.shopId) return String(O2.form.shopId); if (O2.shop && O2.shop._draftId) return String(O2.shop._draftId); if (O2.form && O2.form._draftId) return String(O2.form._draftId); } } catch (e0b) { }
    try { var w = W389(); var s = w && w.state ? w.state() : null; if (s) { if (s.shopFilter) return String(s.shopFilter); if (s.shopId) return String(s.shopId); } } catch (e1) { }
    try { var x = U420(); if (x && x.cat && x.cat.shopId) return String(x.cat.shopId() || 'myshop'); } catch (e2) { }
    return 'myshop';
  }
  function curRawCat432() {
    try { var sel = el('v381OBCategory'); if (sel && sel.value) return String(sel.value); } catch (e0) { }
    var f = OForm() || {}; return String(f.category || 'massage');
  }
  function curCat432() { return platformOf436(curRawCat432()); }
  /* v438: 새 가게(+) · [새로 쓰기] 직후 미저장 초안(_v438New)에만 대분류 변경 허용 — 저장 완료된 가게는 업종 잠금 */
  function isDraft438() {
    try { var o = OState(); var f = o && o.form; if (f && f._v438New === true) return true; } catch (e0) { }
    return false;
  }
  function catLocked438() { return !isDraft438(); }
  function curSub432(platform) {
    platform = platform || curCat432();
    var f = OForm() || {}; var sid = shopId432();
    var key = '', label = '';
    if (f && f.subCategoryKey && f.subCategory) { key = String(f.subCategoryKey); label = String(f.subCategory).slice(0, 30); }
    else if (f && f.subCategory) { label = String(f.subCategory).slice(0, 30); key = subKeyOfLabel436(platform, label); }
    if (!label) {
      var sv = subSaved436(sid);
      if (sv && sv.label && platformOf436(sv.plat || platform) === platform) { label = String(sv.label).slice(0, 30); key = String(sv.key || ''); }
    }
    if (!label) { var lg = legacySub436(platform, curRawCat432(), f); key = lg.key; label = lg.label; }
    if (key && key !== '__custom') { var l2 = subLabelOf436(platform, key); if (l2) label = l2; else key = '__custom'; }
    if (!key) key = '__custom';
    if (!label) { var d = defaultSub436(platform); key = d.key; label = d.label; }
    return { key: key, label: label };
  }
  function buildCatChips() {
    var wrap = document.createElement('div'); wrap.id = 'v436CatWrap';
    var box = document.createElement('div'); box.id = 'v432CatChips'; box.setAttribute('role', 'group'); box.setAttribute('aria-label', '카테고리');
    var html = '';
    for (var i = 0; i < CAT4.length; i++) html += '<button type="button" class="v432CatChip" data-v432-cat="' + CAT4[i][0] + '">' + CAT4[i][1] + '</button>';
    box.innerHTML = html; wrap.appendChild(box);
    var noteL = document.createElement('div'); noteL.id = 'v438CatLockNote'; noteL.hidden = true;
    noteL.textContent = '업종을 바꾸려면 위 [새로 쓰기]를 눌러 주세요';
    wrap.appendChild(noteL);
    var sw = document.createElement('div'); sw.id = 'v436SubWrap';
    sw.innerHTML = '<button type="button" id="v436SubToggle" aria-expanded="false" aria-controls="v436SubList"><span class="v436SubLab">세부 업종</span><b id="v436SubCur">세부 업종 선택</b><i>▾</i></button>' +
      '<div id="v436SubList" role="group" aria-label="세부 카테고리" data-platform="" hidden></div>' +
      '<div id="v436SubCustomWrap" hidden><input type="text" id="v436SubCustom" maxlength="30" placeholder="업종 이름 직접 입력 (예: 속눈썹)" aria-label="업종 이름 직접 입력"><button type="button" id="v436SubCustomSave">저장</button></div>';
    wrap.appendChild(sw);
    return wrap;
  }
  function paintOwnerSubline436(label) {
    try {
      var om = el('v381OwnerModal'); if (!om || om.hidden) return;
      var top = qs('.v381ShopTop', om); var card = top ? top.parentNode : null; if (!card) return;
      var sm = null; var ch = card.children || [];
      for (var c = 0; c < ch.length; c++) if (ch[c].tagName === 'SMALL') { sm = ch[c]; break; }
      if (!sm) return;
      var t = String(sm.textContent || '');
      var di = t.indexOf(' · ');
      var rest = di >= 0 ? t.slice(di) : '';
      var want = String(label || '') + rest;
      if (label && sm.textContent !== want) sm.textContent = want;
    } catch (e) { }
  }
  function syncPlatform436(platform, key, label) {
    try {
      var sid = shopId432(); var x = U420(); var cur = '';
      try { if (x && x.cat && x.cat.get) { var g = x.cat.get(sid); cur = String((g && g.cat) || ''); } } catch (e0) { }
      if (PLAT_SYNC436.sid === sid && PLAT_SYNC436.plat === platform && cur === platform) return;
      PLAT_SYNC436.sid = sid; PLAT_SYNC436.plat = platform;
      if (cur !== platform) { try { if (x && x.cat && x.cat.set) { x.cat.set(sid, platform); if (x.cat.repaint) x.cat.repaint(); } } catch (e1) { } }
      var newD = false; try { var oD = OState(); newD = !!(oD && oD.form && oD.form._v438New === true && !String(oD.form.shopId || '').trim()); } catch (eD) { }
      if (!newD) { try { var xid = (x && x.cat && x.cat.shopId) ? String(x.cat.shopId() || '') : ''; if (xid && xid !== sid) { var g2 = x.cat.get(xid); if (String((g2 && g2.cat) || '') !== platform) x.cat.set(xid, platform); } } catch (e2) { } }
    } catch (e) { }
  }
  function paintCatChips() {
    try {
      var platform = curCat432(); var sub = curSub432(platform);
      var lock438 = catLocked438();
      var box438 = el('v432CatChips'); if (box438) { if (lock438) box438.classList.add('v438Locked'); else box438.classList.remove('v438Locked'); }
      var chips = qsa('#v432CatChips .v432CatChip');
      for (var i = 0; i < chips.length; i++) {
        var onI = chips[i].getAttribute('data-v432-cat') === platform;
        if (onI) chips[i].classList.add('on'); else chips[i].classList.remove('on');
        if (lock438 && !onI) { try { chips[i].disabled = true; } catch (eD0) { } chips[i].setAttribute('aria-disabled', 'true'); }
        else { try { chips[i].disabled = false; } catch (eD1) { } chips[i].removeAttribute('aria-disabled'); }
      }
      var lockNote438 = el('v438CatLockNote'); if (lockNote438) lockNote438.hidden = !lock438;
      var list = el('v436SubList'); var curEl = el('v436SubCur');
      if (curEl) curEl.textContent = sub.label;
      if (list && list.getAttribute('data-platform') !== platform) {
        var defs = subDefs436(platform); var h = '';
        for (var j = 0; j < defs.length; j++) h += '<button type="button" class="v436SubChip" data-v436-sub="' + defs[j][0] + '">' + defs[j][1] + '</button>';
        list.innerHTML = h; list.setAttribute('data-platform', platform);
      }
      var sc = qsa('#v436SubList .v436SubChip'); var custom = (sub.key === '__custom');
      var customOn = custom || CUSTOM436.open;
      for (var k = 0; k < sc.length; k++) { var kk = sc[k].getAttribute('data-v436-sub'); if ((customOn && kk === '__custom') || (!customOn && kk === sub.key)) sc[k].classList.add('on'); else sc[k].classList.remove('on'); }
      var cw = el('v436SubCustomWrap'); var ci = el('v436SubCustom');
      var showCustom = custom || CUSTOM436.open;
      if (cw) cw.hidden = !showCustom;
      if (ci && custom) { try { if (document.activeElement !== ci && ci.value !== sub.label) ci.value = sub.label; } catch (e0) { } }
      paintOwnerSubline436(sub.label);
      syncPlatform436(platform, sub.key, sub.label);
    } catch (e) { }
  }
  function rerenderAfterCat436() {
    try { var jb = J381(); if (jb && jb.owner && typeof jb.owner.render === 'function') jb.owner.render(); } catch (e0) { }
    try { if (window.jb432Polish && jb432Polish.owner && typeof jb432Polish.owner.enhance === 'function') jb432Polish.owner.enhance(); } catch (e1) { }
    try { paintCatChips(); } catch (e2) { }
  }
  function firePlatformTicks436() {
    try { var m6 = window.jb426Massage; if (m6 && typeof m6.tick === 'function') m6.tick(); } catch (e0) { }
    try { var m8 = window.jb428Rest; if (m8 && typeof m8.tick === 'function') m8.tick(); } catch (e1) { }
    try { var m9 = window.jb429Hotel; if (m9 && typeof m9.tick === 'function') m9.tick(); } catch (e2) { }
    try { var m0 = window.jb430Tour; if (m0 && typeof m0.tick === 'function') m0.tick(); } catch (e3) { }
  }
  /* 플랫폼 · 세부 카테고리 · 폼/가게/U420 동기화 · 즉시 화면 전환 */
  function applyCatAll436(platform, subKey, subLabel, opts) {
    platform = platformOf436(platform) || 'massage';
    subKey = String(subKey || ''); subLabel = String(subLabel == null ? '' : subLabel).replace(/\s+/g, ' ').replace(/^\s+|\s+$/g, '').slice(0, 30);
    if (!subKey) { var d = defaultSub436(platform); subKey = d.key; subLabel = d.label; }
    if (subKey !== '__custom') { var l = subLabelOf436(platform, subKey); if (l) subLabel = l; }
    if (!subLabel) { subKey = '__custom'; subLabel = '기타'; }
    var sid = shopId432(); var beforeRaw = curRawCat432(); var beforePlat = curCat432();
    var newDraftF = false; try { var oF0 = OState(); newDraftF = !!(oF0 && oF0.form && oF0.form._v438New === true && !String(oF0.form.shopId || '').trim()); } catch (eNDF) { }
    var sel = el('v381OBCategory');
    if (sel) { try { sel.value = platform; } catch (e0) { } try { var ev = document.createEvent('HTMLEvents'); ev.initEvent('change', true, false); sel.dispatchEvent(ev); } catch (e1) { } }
    var f = OForm();
    if (f) { f.category = platform; f.subCategoryKey = subKey; f.subCategory = subLabel; f.categoryLabel = subLabel; }
    try { var cli = el('v381OBCategoryLabel'); if (cli) cli.value = subLabel; } catch (e2) { }
    try { var cw = el('v393CatLabelWrap'); if (cw) cw.hidden = (platform !== 'etc'); } catch (e3) { }
    try {
      var O = OState();
      if (O) {
        if (O.shop) { O.shop.category = platform; O.shop.subCategory = subLabel; O.shop.subCategoryKey = subKey; O.shop.categoryLabel = subLabel; }
        if (O.shops && O.shops.length) { for (var i = 0; i < O.shops.length; i++) { var s = O.shops[i]; if (s && String(s.shopId || s._draftId || '') === sid) { s.category = platform; s.subCategory = subLabel; s.subCategoryKey = subKey; s.categoryLabel = subLabel; } } }
      }
    } catch (e4) { }
    try { var x = U420(); if (x && x.cat && x.cat.set) { x.cat.set(sid, platform); if (!newDraftF) { try { var xid = x.cat.shopId ? String(x.cat.shopId() || '') : ''; if (xid && xid !== sid) x.cat.set(xid, platform); } catch (e5) { } } if (x.cat.repaint) x.cat.repaint(); } } catch (e6) { }
    subSave436(sid, platform, subKey, subLabel);
    PLAT_SYNC436 = { sid: sid, plat: platform };
    CUSTOM436.open = false;
    paintCatChips();
    firePlatformTicks436();
    var needRender = !!((opts && opts.rerender) || beforePlat !== platform || String(beforeRaw) !== platform);
    if (needRender) rerenderAfterCat436();
    if (opts && opts.toast) toast('카테고리를 ' + platformLabel436(platform) + ' · ' + subLabel + '(으)로 바꿨어요 · 화면도 함께 바뀌어요');
  }
  function pickCat432(k) {
    k = String(k || ''); if (!k) return;
    var platform = platformOf436(k);
    var curP = curCat432();
    if (catLocked438() && platform !== curP) { toast('업종을 바꾸려면 위 [새로 쓰기]를 눌러 주세요'); return; }
    var sub = (platform === curP) ? curSub432(curP) : defaultSub436(platform);
    applyCatAll436(platform, sub.key, sub.label, { toast: true, rerender: true });
  }
  function pickSub436(platform, key) {
    platform = platformOf436(platform); key = String(key || ''); if (!key) return;
    if (key === '__custom') {
      CUSTOM436.open = true;
      try {
        var cw = el('v436SubCustomWrap'); if (cw) cw.hidden = false;
        var list = el('v436SubList'); if (list) { list.hidden = false; var tg = el('v436SubToggle'); if (tg) tg.setAttribute('aria-expanded', 'true'); }
        var ci = el('v436SubCustom'); if (ci) { if (curSub432(platform).key !== '__custom') ci.value = ''; try { ci.focus(); } catch (e0) { } }
      } catch (e1) { }
      var sc = qsa('#v436SubList .v436SubChip');
      for (var i = 0; i < sc.length; i++) { if (sc[i].getAttribute('data-v436-sub') === '__custom') sc[i].classList.add('on'); else sc[i].classList.remove('on'); }
      return;
    }
    CUSTOM436.open = false;
    var lab = subLabelOf436(platform, key); if (!lab) return;
    applyCatAll436(platform, key, lab, { toast: true, rerender: platform !== curCat432() });
  }
  function submitCustom436() {
    var ci = el('v436SubCustom'); if (!ci) return;
    var lab = String(ci.value || '').replace(/\s+/g, ' ').replace(/^\s+|\s+$/g, '').slice(0, 30);
    if (!lab) { toast('업종 이름을 입력해 주세요'); try { ci.focus(); } catch (e0) { } return; }
    var platform = curCat432();
    applyCatAll436(platform, '__custom', lab, { toast: true, rerender: true });
  }

  /* ---- 7. 가게 상태 — 영업시간 칩 + 시간 선택기 ---- */
  function parseHoursStr(str) {
    var out = { mode: '매일', start: '10:00', end: '22:00', suffix: '' };
    var s = String(str == null ? '' : str).trim(); if (!s) return out;
    if (/^(주중|평일)/.test(s)) out.mode = '주중'; else if (/^주말/.test(s)) out.mode = '주말'; else if (/^매일/.test(s)) out.mode = '매일';
    var m = /(\d{1,2}:\d{2})\s*[-–~]\s*(\d{1,2}:\d{2})/.exec(s);
    if (m) { out.start = pad2(Number(m[1].split(':')[0])) + ':' + m[1].split(':')[1]; out.end = pad2(Number(m[2].split(':')[0])) + ':' + m[2].split(':')[1]; out.suffix = s.slice(m.index + m[0].length); }
    else out.suffix = s.replace(/^(매일|주중|주말|평일)\s*/, '');
    return out;
  }
  function hourOptions(sel) {
    var h = '', i, t; var cur = String(sel || '');
    for (i = 0; i < 48; i++) { t = pad2(Math.floor(i / 2)) + ':' + (i % 2 ? '30' : '00'); h += '<option value="' + t + '"' + (t === cur ? ' selected' : '') + '>' + t + '</option>'; }
    return h;
  }
  function buildHoursBox() {
    var f = OForm() || {};
    var p = parseHoursStr(f.hours || '');
    var box = document.createElement('div'); box.id = 'v432HoursBox'; box.setAttribute('data-v432-hours', p.mode + '|' + p.start + '|' + p.end);
    var chips = '';
    for (var i = 0; i < HOURS_MODES.length; i++) chips += '<button type="button" class="v432HourChip' + (HOURS_MODES[i] === p.mode ? ' on' : '') + '" data-v432-hours-mode="' + HOURS_MODES[i] + '">' + HOURS_MODES[i] + '</button>';
    box.innerHTML = '<div class="v432HoursTop">' + chips + '</div>' +
      '<div class="v432HourSelRow"><select id="v432HoursStart" aria-label="영업 시작 시간">' + hourOptions(p.start) + '</select><span class="v432HourTilde">~</span><select id="v432HoursEnd" aria-label="영업 종료 시간">' + hourOptions(p.end) + '</select></div>' +
      '<div id="v432HoursPrev"></div>';
    return box;
  }
  function hoursState432() {
    var box = el('v432HoursBox'); if (!box) return null;
    var mode = '매일'; var onChip = qs('#v432HoursBox .v432HourChip.on'); if (onChip) mode = String(onChip.getAttribute('data-v432-hours-mode') || '매일');
    var st = el('v432HoursStart'); var en = el('v432HoursEnd');
    return { mode: mode, start: st ? st.value : '10:00', end: en ? en.value : '22:00' };
  }
  function applyHours432(quiet) {
    try {
      var h = hoursState432(); if (!h) return;
      var f = OForm() || {};
      var old = parseHoursStr(f.hours || '');
      var suffix = old.suffix || '';
      var str = h.mode + ' ' + h.start + '-' + h.end + suffix;
      var inp = el('v381OBHours'); if (inp) inp.value = str;
      if (f) f.hours = str;
      var prev = el('v432HoursPrev'); if (prev) prev.textContent = '저장될 영업시간 · ' + str;
      var chips = qsa('#v432HoursBox .v432HourChip');
      for (var i = 0; i < chips.length; i++) { if (chips[i].getAttribute('data-v432-hours-mode') === h.mode) chips[i].classList.add('on'); else chips[i].classList.remove('on'); }
      if (!quiet) toast('영업시간을 ' + str + ' 으로 설정했어요');
    } catch (e) { }
  }

  /* ---- 8. 위치 [붙여넣기] ---- */
  function wirePasteLoc() {
    try {
      var inp = el('v381OBMapUrl'); if (!inp) return;
      var lbl = inp.closest('label'); if (!lbl) return;
      if (el('v432PasteLoc')) return;
      var sp = lbl.querySelector('span'); if (sp) sp.textContent = '구글 지도 공유 링크';
      var row = document.createElement('div'); row.className = 'v432PasteRow';
      lbl.insertBefore(row, inp); row.appendChild(inp);
      var b = document.createElement('button'); b.type = 'button'; b.id = 'v432PasteLoc'; b.className = 'v432PasteBtn'; b.textContent = '붙여넣기';
      b.setAttribute('aria-label', '클립보드의 구글 지도 링크 붙여넣기');
      row.appendChild(b);
    } catch (e) { }
  }
  function pasteLoc432() {
    var nav = window.navigator;
    function applyText(txt) {
      try {
        txt = String(txt || '').trim(); if (!txt) { toast('클립보드가 비어 있어요'); return; }
        var inp = el('v381OBMapUrl'); if (!inp) return;
        inp.value = txt;
        try { var ev = document.createEvent('HTMLEvents'); ev.initEvent('change', true, false); inp.dispatchEvent(ev); } catch (e0) { }
        var f = OForm(); var bb = null; try { bb = window.jb385Booking || null; } catch (e1) { }
        var ok = false;
        try { if (f && window.jb381 && jb381.util && jb381.util.mapCoordsOf) ok = false; } catch (e2) { }
        if (f) { var lat = el('v381OBLat'); var lng = el('v381OBLng'); ok = !!(lat && lng && lat.value !== '' && lng.value !== ''); }
        toast(ok ? '지도 링크를 붙여넣고 위치 좌표를 찾았어요' : '지도 링크를 붙여넣었어요 · 좌표는 저장할 때 자동으로 찾아요');
      } catch (e3) { }
    }
    try {
      if (nav && nav.clipboard && typeof nav.clipboard.readText === 'function') {
        nav.clipboard.readText().then(applyText, function () { toast('클립보드에 접근할 수 없어요 · 주소칸을 길게 눌러 붙여넣어 주세요'); });
        return;
      }
    } catch (e) { }
    toast('클립보드에 접근할 수 없어요 · 주소칸을 길게 눌러 붙여넣어 주세요');
  }

  /* ---- 14. 예약 취소 규정 — N일 전까지 ---- */
  function enhanceCancelRule() {
    try {
      var seg = el('v394CancelRuleSeg'); if (!seg) return;
      if (!el('v432CancelDays')) {
        var b = document.createElement('button'); b.type = 'button'; b.id = 'v432CancelDays';
        b.className = 'v394SegBtn v432CancelDaysBtn'; b.textContent = 'N일 전까지';
        b.setAttribute('data-v432-cancel', 'days'); b.setAttribute('data-v381-act', 'v432Noop');
        var noneBtn = seg.querySelector('.v394SegBtn[data-mode="none"]');
        if (noneBtn && noneBtn.nextSibling) seg.insertBefore(b, noneBtn.nextSibling); else seg.appendChild(b);
        /* 4번째 버튼이 [취소 불가] 뒤에 오도록: [제한 없음 | N시간 전까지 | N일 전까지 | 취소 불가] */
        var neverBtn = seg.querySelector('.v394SegBtn[data-mode="never"]');
        if (neverBtn && neverBtn.parentNode === seg) seg.insertBefore(b, neverBtn);
      }
      var f = OForm() || {};
      var hours = num(f.cancelCutoffHours);
      var isDays = (hours >= 24 && hours % 24 === 0 && !(f.cancelNoRefund === true));
      var daysBtn = el('v432CancelDays');
      var beforeBtn = seg.querySelector('.v394SegBtn[data-mode="before"]');
      if (daysBtn) {
        if (isDays) daysBtn.classList.add('on'); else daysBtn.classList.remove('on');
        daysBtn.setAttribute('aria-pressed', isDays ? 'true' : 'false');
      }
      if (beforeBtn) { if (isDays) beforeBtn.classList.remove('on'); }
      var detail = el('v394CancelRuleDetail');
      var daysRow = el('v432DaysRow');
      if (!daysRow && detail) {
        daysRow = document.createElement('div'); daysRow.id = 'v432DaysRow'; daysRow.className = 'v432DaysRow';
        var dh = '<span class="v394PresetRow" style="display:flex;gap:5px;flex-wrap:wrap">';
        var dp = [1, 2, 3, 7];
        for (var i = 0; i < dp.length; i++) dh += '<button type="button" class="v394PresetBtn v432DayPreset" data-v432-day="' + dp[i] + '">' + dp[i] + '일</button>';
        dh += '</span><label class="v394HoursIn"><span>직접 입력</span><input type="number" id="v432CancelDaysIn" min="1" max="30" inputmode="numeric"><em>일 전까지 취소 가능</em></label>';
        daysRow.innerHTML = dh;
        detail.appendChild(daysRow);
      }
      if (detail) { if (isDays) detail.hidden = false; }
      if (daysRow) {
        daysRow.hidden = !isDays;
        if (isDays) {
          var din = el('v432CancelDaysIn'); var dd = Math.max(1, Math.min(30, Math.round(hours / 24)));
          if (din) din.value = String(dd);
          var pres = qsa('#v432DaysRow .v432DayPreset');
          for (var k = 0; k < pres.length; k++) { if (num(pres[k].getAttribute('data-v432-day')) === dd) pres[k].classList.add('on'); else pres[k].classList.remove('on'); }
        }
      }
      if (detail) {
        var hrPresets = el('v394CancelPresets'); var hrIn = detail.querySelector('.v394HoursIn:not(.v432DaysRow .v394HoursIn)');
        var hrInOwn = null; try { hrInOwn = qs('#v394CancelRuleDetail>.v394HoursIn'); } catch (e0) { }
        if (isDays) { if (hrPresets) hrPresets.style.display = 'none'; if (hrInOwn) hrInOwn.style.display = 'none'; }
        else { if (hrPresets) hrPresets.style.display = ''; if (hrInOwn) hrInOwn.style.display = ''; if (daysRow) daysRow.hidden = true; }
      }
    } catch (e) { }
  }
  var SKIP_BEFORE_RESET = false;
  function setCancelDays432(days) {
    try {
      days = Math.max(1, Math.min(30, Math.floor(num(days) || 1)));
      var hours = days * 24;
      var inp = el('v381OBCancelHours'); if (inp) inp.value = String(hours);
      var f = OForm(); if (f) { f.cancelCutoffHours = hours; f.cancelNoRefund = false; f._v394CancelHours = hours; }
      var seg = el('v394CancelRuleSeg');
      var beforeBtn = seg ? seg.querySelector('.v394SegBtn[data-mode="before"]') : null;
      if (beforeBtn) { SKIP_BEFORE_RESET = true; try { beforeBtn.click(); } finally { SKIP_BEFORE_RESET = false; } }
      else { try { var j = J381(); if (j && j.owner && j.owner.render) j.owner.render(); } catch (e1) { } }
      toast('방문 ' + days + '일 전까지 취소 가능으로 설정했어요');
    } catch (e) { }
  }

  /* ---- 15. 제휴 할인권 통합 + (?) + 협찬 신청 ---- */
  function enhancePromo432() {
    try {
      var fld = el('v394PromoFld'); if (!fld) return;
      if (!qs('.v432PromoHead', fld)) {
        var sp = null; var kids = Array.prototype.slice.call(fld.children);
        for (var i = 0; i < kids.length; i++) { if (kids[i].tagName === 'SPAN') { sp = kids[i]; break; } }
        var head = document.createElement('div'); head.className = 'v432PromoHead';
        head.innerHTML = '<b>제휴 할인권</b><button type="button" class="v427HelpBtn v432TierHelpBtn" id="v432TierHelpBtn" aria-label="제휴 할인권 혜택 안내" title="제휴 할인권 혜택 안내">?</button>';
        if (sp) fld.insertBefore(head, sp); else fld.insertBefore(head, fld.firstChild);
        if (sp) sp.style.display = 'none';
      }
      var hint = el('v394PromoHint'); if (hint && hint.parentNode) hint.parentNode.removeChild(hint);
      var tb = el('v420TierBox');
      if (tb) {
        if (tb.parentNode !== fld) fld.appendChild(tb);
        var ttl = tb.querySelector(':scope > b'); if (ttl && ttl.parentNode) ttl.parentNode.removeChild(ttl);
        var note = tb.querySelector('.v420TierNote'); if (note && note.parentNode) note.parentNode.removeChild(note);
      }
      /* 안내 문구 숨김 (v427 CSS 와 중복이지만 DOM 에서도 제거) */
      var note2 = el('v388PromoLinkNote'); if (note2 && note2.parentNode) note2.parentNode.removeChild(note2);
    } catch (e) { }
  }
  function ensureTierHelp() {
    try {
      if (el('v432TierHelpOv')) return;
      var d = document.createElement('div'); d.id = 'v432TierHelpOv'; d.hidden = true;
      d.innerHTML = '<div class="v432OvCard" role="dialog" aria-modal="true" aria-label="제휴 할인권 혜택 안내">' +
        '<div class="v432OvHead"><b>제휴 할인권 혜택 안내</b><button type="button" class="v432OvX" id="v432TierHelpX" aria-label="닫기">✕</button></div>' +
        '<ul class="v432OvList">' +
        '<li>할인율이 높을수록 HoneyWay 목록 · 특가 · 첫 화면에서 <b>상위에 노출</b>돼요.</li>' +
        '<li><b>등급별 혜택</b> — 일반 회원 · PRO 회원 · 프리미엄 회원에게 각각 다른 할인율을 줄 수 있어요. 상위 등급 회원은 하위 등급 할인 가게에서도 할인을 받아요.</li>' +
        '<li><b>협찬(제휴) 시 혜택</b> — BeeChat 로그인 화면과 앱 첫 화면에 우리 가게가 함께 노출돼요.</li>' +
        '<li>노출 순위는 프리미엄 &gt; PRO &gt; 일반 순이고, 할인율이 0%이면 배너와 배지가 모두 숨겨져요.</li>' +
        '</ul>' +
        '<div class="v432OvBtns"><button type="button" class="v432SponsorBtn" id="v432SponsorBtn">협찬 신청하기</button><button type="button" class="v432OvClose" id="v432TierHelpClose">닫기</button></div></div>';
      (document.body || document.documentElement).appendChild(d);
    } catch (e) { }
  }
  function openTierHelp() { ensureTierHelp(); var ov = el('v432TierHelpOv'); if (ov) ov.hidden = false; }
  function closeTierHelp() { var ov = el('v432TierHelpOv'); if (ov) ov.hidden = true; }
  function sponsorApply432() {
    closeTierHelp();
    try {
      var btn = el('v396OwnerContactBtn');
      if (btn) { btn.click(); toast('협찬 신청은 운영팀 1:1 문의로 접수돼요'); return; }
    } catch (e) { }
    try { location.href = 'mailto:junbeesupport@gmail.com?subject=' + encodeURIComponent('June bee 협찬 신청'); } catch (e1) { }
  }

  /* ---- 1. 기본 정보 1~13번 확정 순서 ---- */
  function reorderOwnerBasic(body) {
    try {
      if (body.getAttribute('data-v432-own') === '1') return;
      var all = Array.prototype.slice.call(body.children);
      function inAll(n) { return !!n && all.indexOf(n) >= 0; }
      var tag = {}; for (var ai = 0; ai < all.length; ai++) all[ai].__v432was = 1;

      var nameI = el('v381OBName'); var nameLbl = nameI ? nameI.closest('label') : null;
      var catSel = el('v381OBCategory'); var catLbl = catSel ? catSel.closest('label') : null;
      var catBox = el('v420OwnerCatBox');
      var catLabelWrap = el('v393CatLabelWrap');
      var photoGrid = el('v381PhotoGrid'); var photoTtl = photoGrid ? photoGrid.previousElementSibling : null;
      var heroSel = el('v397HeroSel'); var fxTtl = heroSel ? heroSel.previousElementSibling : null; var hp = el('v405Hp');
      var mediaBox = el('v388MediaBox'); var vidTtl = mediaBox ? mediaBox.previousElementSibling : null;
      var blkEd = el('v381BlkEditor'); var introTtl = blkEd ? blkEd.previousElementSibling : null; var edThumb = el('v396EdThumbs');
      var hoursInp = el('v381OBHours'); var hoursLbl = hoursInp ? hoursInp.closest('label') : null;
      var acBox = el('v410AutoConfirmBox');
      var bizSeg = el('v393BizSeg'); var bizTtl = bizSeg ? bizSeg.previousElementSibling : null; var bizNote = el('v393BizNote');
      var regionI = el('v381OBRegion'); var locRow2 = regionI ? regionI.closest('.v381Row2') : null; var locTtl = locRow2 ? locRow2.previousElementSibling : null;
      var addrI = el('v381OBAddress'); var addrFld = addrI ? addrI.closest('.v381Fld') : null;
      var localI = el('v381OBLocalAddress'); var localLbl = localI ? localI.closest('label') : null;
      var mapI = el('v381OBMapUrl'); var mapLbl = mapI ? mapI.closest('label') : null;
      var latI = el('v381OBLat'); var lngI = el('v381OBLng');
      var locNote = el('v385LocNote'); var tzNote = el('v394TzNote');
      var avgI = el('v381OBAvgReply'); var avgRow = avgI ? avgI.closest('.v381Row2') : null;
      var cancelPolicyI = el('v381OBCancelPolicy'); var cancelPolicyLbl = cancelPolicyI ? cancelPolicyI.closest('label') : null;
      var cancelRule = el('v394CancelRule');
      var noShowI = el('v381OBNoshow'); var noShowLbl = noShowI ? noShowI.closest('label') : null;
      var promoFld = el('v394PromoFld');
      var detailTtl = null; var formTtl = el('v396DetailForm');
      var disclaimer = el('v396Disclaimer');
      var saveBtn = el('v381OBBasicSave');
      /* 안내 / 상세 안내 제목 찾기 */
      var guideTtl = avgRow ? prevSecTtl(avgRow) : null;
      if (!guideTtl && cancelRule) guideTtl = prevSecTtl(prevSecTtl(cancelRule));
      if (!guideTtl && promoFld) { var p1 = prevSecTtl(promoFld); guideTtl = p1; }
      for (var gi = 0; gi < all.length; gi++) {
        var nd = all[gi];
        if (nd.classList && nd.classList.contains('v381SecTtl')) {
          var tb = nd.querySelector('b'); var tx = tb ? String(tb.textContent || '') : '';
          if (tx.indexOf('안내') === 0 && tx.indexOf('상세') < 0) guideTtl = nd;
          if (tx.indexOf('상세 안내') === 0) detailTtl = nd;
        }
      }
      if (detailTtl && !formTtl) formTtl = detailTtl.nextElementSibling ? detailTtl.nextElementSibling.nextElementSibling : null;

      /* 새 제목 */
      var ttl1 = mkTtl('1. 가게 이름', 'v432OwnTtl1');
      var ttl2 = mkTtl('2. 카테고리', 'v432OwnTtl2');
      var ttl7 = mkTtl('7. 가게 상태', 'v432OwnTtl7');
      function setTtl(node, text) { if (!node) return; var b = node.querySelector ? node.querySelector('b') : null; if (b) b.textContent = text; }
      setTtl(photoTtl, '3. 사진'); setTtl(fxTtl, '4. 사진 전환 효과'); setTtl(vidTtl, '5. 홍보 영상'); setTtl(introTtl, '6. 가게 소개글');
      setTtl(locTtl, '8. 위치'); setTtl(guideTtl, '9. 안내'); setTtl(detailTtl, '10. 상세 안내 (선택)');

      /* 카테고리 칩 + 숨긴 select (4대 업종 박스는 중복이라 숨김 유지) */
      var catChips = buildCatChips();
      if (catBox) { catBox.classList.add('v432HideLbl'); catBox.hidden = true; }
      if (catLbl) { catLbl.classList.add('v432HideLbl'); catLbl.hidden = true; }
      /* 영업시간 박스 */
      var hoursBox = buildHoursBox();
      if (hoursLbl) { hoursLbl.classList.add('v432HideLbl'); hoursLbl.hidden = true; }
      /* 위치 붙여넣기 준비 */
      if (locNote && locNote.parentNode) locNote.parentNode.removeChild(locNote);
      if (bizNote && bizNote.parentNode) bizNote.parentNode.removeChild(bizNote);
      if (bizTtl && bizTtl.parentNode) bizTtl.parentNode.removeChild(bizTtl);
      if (bizSeg && bizSeg.parentNode) bizSeg.parentNode.removeChild(bizSeg);
      if (avgRow) { avgRow.classList.add('v432RowSingle'); }

      /* 순서 재배치 */
      var ordered = [
        ttl1, nameLbl,
        ttl2, catChips, catLabelWrap, catLbl, catBox,
        photoTtl, photoGrid,
        fxTtl, heroSel, hp,
        vidTtl, mediaBox,
        introTtl, blkEd, edThumb,
        ttl7, hoursBox, hoursLbl, acBox,
        locTtl, locRow2, addrFld, localLbl, mapLbl, latI, lngI, tzNote,
        guideTtl, avgRow, cancelPolicyLbl, cancelRule, noShowLbl, promoFld,
        detailTtl, disclaimer, formTtl,
        saveBtn
      ];
      var moved432 = [];
      for (var oi = 0; oi < ordered.length; oi++) { if (ordered[oi]) { moved432.push(ordered[oi]); try { body.appendChild(ordered[oi]); } catch (eAp) { } } }
      /* 남은 직계 자식(알 수 없는 요소)만 저장 버튼 앞으로 */
      for (var li = 0; li < all.length; li++) {
        var lf = all[li];
        if (!lf || lf.parentNode !== body) continue;
        if (moved432.indexOf(lf) >= 0) continue;
        if (saveBtn && saveBtn.parentNode === body) body.insertBefore(lf, saveBtn); else body.appendChild(lf);
      }
      /* 상세 안내 소제목 번호 */
      try {
        var subs = qsa('#v396DetailForm .v396SubTtl');
        for (var si = 0; si < subs.length; si++) {
          var tx0 = String(subs[si].textContent || '');
          if (tx0.indexOf('예약 전 확인사항') >= 0) { subs[si].textContent = '11. 예약 전 확인사항'; subs[si].classList.add('v432SubTtl'); }
          else if (tx0.indexOf('이용약관') >= 0) { subs[si].textContent = '12. 이용약관'; subs[si].classList.add('v432SubTtl'); }
          else if (tx0.indexOf('사용방법') >= 0) { subs[si].textContent = '13. 사용방법'; subs[si].classList.add('v432SubTtl'); }
        }
      } catch (eSub) { }

      wirePasteLoc();
      paintCatChips();
      applyHoursPreviewQuiet();
      body.setAttribute('data-v432-own', '1');
    } catch (e) { }
  }
  function applyHoursPreviewQuiet() { try { applyHours432(true); } catch (e) { } }

  function enhanceOwner() {
    try {
      var om = el('v381OwnerModal'); if (!om || om.hidden) return;
      enhancePublishBox();
      var body = el('v381OwnerBody'); if (!body) return;
      if (body.getAttribute('data-tab') !== 'basic') return;
      reorderOwnerBasic(body);
      if (body.getAttribute('data-v432-own') === '1') {
        paintCatChips(); enhanceCancelRule(); enhancePromo432();
        var lateCat = el('v420OwnerCatBox'); if (lateCat) { lateCat.hidden = true; addClass(lateCat, 'v432HideLbl'); }
        /* 늦게 주입된 [즉시 자동 확정] 박스는 7. 가게 상태(영업시간) 아래로 */
        var acB = el('v410AutoConfirmBox'); var hB = el('v432HoursBox');
        if (acB && hB && hB.parentNode === body && acB.previousElementSibling !== hB) {
          try { body.insertBefore(acB, hB.nextSibling); } catch (eAc) { }
        }
      }
      /* 오너 미리보기 안의 가게 상세도 함께 폴리시 */
      if (el('v386Detail')) enhanceDetail();
    } catch (e) { }
  }

  /* =====================================================================
     C. 프로필 카드 ☆ 위치 이탈 수정
     ===================================================================== */
  function fixProfileStar() {
    try {
      var app = el('ch3App'); if (!app || app.hidden) return;
      var sheet = qs('#ch3App .ch3-sheet'); if (!sheet) return;
      var star = sheet.querySelector('.v431ProfStar'); if (!star) return;
      var card = sheet.querySelector('.ch3-profilecard'); if (!card) return;
      if (star.parentNode !== card) { card.appendChild(star); }
    } catch (e) { }
  }

  /* =====================================================================
     D. POS [매출] — [오늘|주간|월간] + [통계]
     ===================================================================== */
  var SAL = { per: 'day', open: false, sig: '' };
  function ledger432() { try { var u = U417(); var p = u && u.posState ? u.posState() : null; return (p && p.ledger) || {}; } catch (e) { return {}; } }
  function bookings432() { try { var w = W389(); var st = w && w.state ? w.state() : null; return (st && st.bookings) || []; } catch (e) { return []; } }
  function cur432() {
    try {
      var L = ledger432(); var ks = Object.keys(L);
      for (var i = 0; i < ks.length; i++) { var d = L[ks[i]]; if (d && d.w && d.w.length) { for (var k = 0; k < d.w.length; k++) if (d.w[k] && d.w[k].currency) return String(d.w[k].currency); } }
      var o = OForm(); if (o) { if (o.currency) return String(o.currency); if (o.sections) { for (var s = 0; s < o.sections.length; s++) { var its = o.sections[s].items || []; for (var q = 0; q < its.length; q++) if (its[q] && its[q].currency) return String(its[q].currency); } } }
      var bks = bookings432(); for (var b = 0; b < bks.length; b++) if (bks[b] && bks[b].currency) return String(bks[b].currency);
    } catch (e) { }
    return '';
  }
  function bkAmt432(b) {
    if (!b) return 0;
    if (b.quoteOnly) return 0;
    var c = b.card || {}; var party = Math.max(1, num(b.partySize) || 1); var n = 0;
    if (b.totalPrice != null) n = num(b.totalPrice);
    else if (c.totalPrice != null) n = num(c.totalPrice);
    else if (b.salePrice != null && num(b.salePrice) > 0) n = num(b.salePrice) * party;
    else if (c.salePrice != null && num(c.salePrice) > 0) n = num(c.salePrice) * party;
    else if (b.unitPrice != null) n = num(b.unitPrice) * party;
    return n;
  }
  /* 날짜별 결제 완료 매출 집계 — 기기 저장 원장(jb417_pos_v1) + 예약 목록 */
  function daySales432(ds) {
    var out = { ds: ds, paid: 0, count: 0, cash: 0, card: 0, qr: 0, items: {}, hours: [], dow: 0 };
    try {
      var L = ledger432()[ds] || {}; var lb = L.b || {}; var lw = L.w || [];
      var bks = bookings432(); var seen = {};
      for (var i = 0; i < bks.length; i++) {
        var b = bks[i]; if (!b) continue;
        if (String(b.date || '') !== ds) continue;
        var st = String(b.status || ''); if (st !== 'approved' && st !== 'completed') continue;
        var bid = String(b.bookingId || ''); if (!bid) continue;
        seen[bid] = 1;
        var rec = lb[bid] || null; if (!rec || rec.status !== 'paid') continue;
        var amt = (rec.paidTotal != null) ? num(rec.paidTotal) : bkAmt432(b);
        out.paid += amt; out.count++;
        var pm = String(rec.payMethod || 'cash'); if (pm === 'card') out.card += amt; else if (pm === 'qr') out.qr += amt; else out.cash += amt;
        addItems432(out.items, rec.items, b.itemName || b.sectionName || '');
        if (b.time) out.hours.push(String(b.time));
      }
      for (var k in lb) {
        if (!Object.prototype.hasOwnProperty.call(lb, k) || seen[k]) continue;
        var r2 = lb[k]; if (!r2 || r2.status !== 'paid') continue;
        var amt2 = num(r2.paidTotal); if (!amt2 && r2.amount != null) amt2 = num(r2.amount);
        out.paid += amt2; out.count++;
        var pm2 = String(r2.payMethod || 'cash'); if (pm2 === 'card') out.card += amt2; else if (pm2 === 'qr') out.qr += amt2; else out.cash += amt2;
        addItems432(out.items, r2.items, '');
      }
      for (var w = 0; w < lw.length; w++) {
        var ww = lw[w]; if (!ww || String(ww.status || '') !== 'paid') continue;
        var amt3 = num(ww.amount); out.paid += amt3; out.count++;
        var pm3 = String(ww.payMethod || 'cash'); if (pm3 === 'card') out.card += amt3; else if (pm3 === 'qr') out.qr += amt3; else out.cash += amt3;
        addItems432(out.items, ww.items, ww.item || '');
        if (ww.time) out.hours.push(String(ww.time));
      }
      out.dow = parseYmd(ds).getDay();
    } catch (e) { }
    return out;
  }
  function addItems432(map, items, fallbackName) {
    try {
      if (items && items.length) {
        for (var i = 0; i < items.length; i++) { var it = items[i] || {}; var nm = String(it.name || '').trim(); if (!nm) continue; map[nm] = (num(map[nm]) || 0) + (num(it.qty) || 1); }
      } else if (fallbackName) { var f = String(fallbackName).trim(); if (f) map[f] = (num(map[f]) || 0) + 1; }
    } catch (e) { }
  }
  function rangeSum432(fromDs, toDs) {
    var out = { paid: 0, count: 0, cash: 0, card: 0, qr: 0, byDate: {} };
    var cur = fromDs; var guard = 0;
    while (cur <= toDs && guard < 800) {
      var d = daySales432(cur);
      out.paid += d.paid; out.count += d.count; out.cash += d.cash; out.card += d.card; out.qr += d.qr;
      out.byDate[cur] = d.paid;
      cur = addDaysDs(cur, 1); guard++;
    }
    return out;
  }
  function summaryFor432(per) {
    var t = todayDs();
    if (per === 'week') return rangeSum432(addDaysDs(t, -6), t);
    if (per === 'month') return rangeSum432(t.slice(0, 8) + '01', t);
    return rangeSum432(t, t);
  }
  function statsData432() {
    var t = todayDs(); var cur = cur432();
    var data = { weekly: [], monthly: [], yearly: [], hours: [], dow: [], top: [], currency: cur };
    try {
      /* 주간별 — 최근 8주 */
      for (var w = 7; w >= 0; w--) {
        var to = addDaysDs(t, -w * 7); var from = addDaysDs(to, -6);
        var s = rangeSum432(from, to);
        data.weekly.push({ label: (parseYmd(from).getMonth() + 1) + '/' + parseYmd(from).getDate(), value: s.paid });
      }
      /* 월간별 — 최근 6개월 */
      var now = parseYmd(t);
      for (var m = 5; m >= 0; m--) {
        var d0 = new Date(now.getFullYear(), now.getMonth() - m, 1); var d1 = new Date(now.getFullYear(), now.getMonth() - m + 1, 0);
        var ds0 = ymd(d0), ds1 = ymd(d1); if (ds1 > t) ds1 = t;
        var sm = rangeSum432(ds0, ds1);
        data.monthly.push({ label: (d0.getMonth() + 1) + '월', value: sm.paid });
      }
      /* 연도별 */
      var led432 = ledger432(); var ys = {}; ys[now.getFullYear()] = 1;
      for (var dk in led432) if (Object.prototype.hasOwnProperty.call(led432, dk)) { var y = Number(String(dk).slice(0, 4)); if (y > 2000) ys[y] = 1; }
      var ykeys = Object.keys(ys).map(Number).sort(function (a, b) { return a - b; });
      for (var yi = 0; yi < ykeys.length; yi++) {
        var yy = ykeys[yi]; var yfrom = yy + '-01-01', yto = yy + '-12-31'; if (yto > t) yto = t;
        var sy = rangeSum432(yfrom, yto);
        data.yearly.push({ label: yy + '', value: sy.paid });
      }
      /* 최근 30일 — 시간대·요일·인기 메뉴 */
      var from30 = addDaysDs(t, -29); var dcur = from30; var guard = 0;
      var hb = [0, 0, 0, 0, 0]; var dw = [0, 0, 0, 0, 0, 0, 0]; var items = {};
      while (dcur <= t && guard < 60) {
        var ds = daySales432(dcur);
        if (ds.count) {
          dw[ds.dow] += ds.count;
          for (var hi = 0; hi < ds.hours.length; hi++) {
            var hh = parseInt(String(ds.hours[hi]).split(':')[0], 10); if (!isFinite(hh)) continue;
            if (hh >= 6 && hh < 11) hb[0]++; else if (hh >= 11 && hh < 15) hb[1]++; else if (hh >= 15 && hh < 18) hb[2]++; else if (hh >= 18 && hh < 22) hb[3]++; else hb[4]++;
          }
          for (var kn in ds.items) if (Object.prototype.hasOwnProperty.call(ds.items, kn)) items[kn] = (num(items[kn]) || 0) + num(ds.items[kn]);
        }
        dcur = addDaysDs(dcur, 1); guard++;
      }
      var hlab = [tr('bMorning'), tr('bLunch'), tr('bAfter'), tr('bEven'), tr('bNight')];
      for (var q = 0; q < hb.length; q++) data.hours.push({ label: hlab[q], value: hb[q] });
      for (var dd = 0; dd < 7; dd++) data.dow.push({ label: L(DOW[dd]), value: dw[dd] });
      var arr = []; for (var nm in items) if (Object.prototype.hasOwnProperty.call(items, nm)) arr.push({ label: nm, value: num(items[nm]) });
      arr.sort(function (a, b) { return b.value - a.value; });
      data.top = arr.slice(0, 3);
    } catch (e) { }
    return data;
  }
  function barsHtml432(list, cur) {
    var max = 0; for (var i = 0; i < list.length; i++) if (list[i].value > max) max = list[i].value;
    var h = '<div class="v432Bars">';
    for (var k = 0; k < list.length; k++) {
      var v = list[k].value; var pct = max > 0 ? Math.max(2, Math.round(v / max * 100)) : 0;
      h += '<div class="v432Bar" title="' + esc(list[k].label + ' · ' + moneyStr(v, cur)) + '">' +
        '<span class="v432BarVal">' + (v > 0 ? esc(shortMoney432(v)) : '') + '</span>' +
        '<i class="v432BarFill' + (v > 0 ? '' : ' zero') + '" style="height:' + (v > 0 ? Math.max(4, Math.round(pct * 0.72)) : 2) + '%"></i>' +
        '<span class="v432BarLb">' + esc(list[k].label) + '</span></div>';
    }
    return h + '</div>';
  }
  function shortMoney432(v) {
    v = num(v);
    if (v >= 1000000) return (Math.round(v / 100000) / 10) + 'M';
    if (v >= 1000) return Math.round(v / 100) / 10 + 'k';
    return String(Math.round(v));
  }
  function hbarsHtml432(list, unit) {
    var max = 0; for (var i = 0; i < list.length; i++) if (list[i].value > max) max = list[i].value;
    if (max <= 0) return '<div class="v432StEmpty">' + esc(tr('noSales')) + '</div>';
    var h = '<div class="v432HBars">';
    for (var k = 0; k < list.length; k++) {
      var v = list[k].value; var pct = Math.round(v / max * 100);
      h += '<div class="v432HRow"><small>' + esc(list[k].label) + '</small><span class="v432HTrack"><i class="v432HFill" style="width:' + pct + '%"></i></span><b>' + esc(unit === 'money' ? moneyStr(v, '') : String(v)) + '</b></div>';
    }
    return h + '</div>';
  }
  function statsViewHtml432() {
    var d = statsData432(); var cur = d.currency || '';
    var h = '<div class="v432StatsView" id="v432StatsView">' +
      '<div class="v432StHead"><b>' + esc(tr('stats')) + '</b><span>' + esc(tr('freeStats')) + '</span><button type="button" class="v432StClose" id="v432StatsClose">' + esc(tr('close')) + '</button></div>' +
      '<div class="v432StBlock"><b>' + esc(tr('byWeek')) + '</b>' + barsHtml432(d.weekly, cur) + '</div>' +
      '<div class="v432StBlock"><b>' + esc(tr('byMonth')) + '</b>' + barsHtml432(d.monthly, cur) + '</div>' +
      '<div class="v432StBlock"><b>' + esc(tr('byYear')) + '</b>' + barsHtml432(d.yearly, cur) + '</div>' +
      '<div class="v432StBlock"><b>' + esc(tr('byHour')) + '</b>' + hbarsHtml432(d.hours, 'count') + '</div>' +
      '<div class="v432StBlock"><b>' + esc(tr('byDow')) + '</b>' + hbarsHtml432(d.dow, 'count') + '</div>' +
      '<div class="v432StBlock"><b>' + esc(tr('topMenu')) + '</b>' + (d.top.length ? hbarsHtml432(d.top, 'count') : '<div class="v432StEmpty">' + esc(tr('noItems')) + '</div>') + '</div>' +
      '</div>';
    return h;
  }
  function summaryPanelHtml432() {
    var cur = cur432(); var s = summaryFor432(SAL.per);
    var h = '<div class="v432SalTop" id="v432SalTop">' +
      '<div class="v432PerRow" role="tablist" aria-label="매출 기간">' +
      '<button type="button" class="v432PerBtn' + (SAL.per === 'day' ? ' on' : '') + '" data-v432-per="day" role="tab" aria-selected="' + (SAL.per === 'day' ? 'true' : 'false') + '">' + esc(tr('perDay')) + '</button>' +
      '<button type="button" class="v432PerBtn' + (SAL.per === 'week' ? ' on' : '') + '" data-v432-per="week" role="tab" aria-selected="' + (SAL.per === 'week' ? 'true' : 'false') + '">' + esc(tr('perWeek')) + '</button>' +
      '<button type="button" class="v432PerBtn' + (SAL.per === 'month' ? ' on' : '') + '" data-v432-per="month" role="tab" aria-selected="' + (SAL.per === 'month' ? 'true' : 'false') + '">' + esc(tr('perMonth')) + '</button>' +
      '<button type="button" id="v432StatsBtn" class="' + (SAL.open ? 'on' : '') + '" aria-pressed="' + (SAL.open ? 'true' : 'false') + '">' + esc(tr('stats')) + '</button>' +
      '</div>' +
      '<div class="v432SalCards">' +
      '<div class="v432SalCard"><small>' + esc(tr('totalSales')) + '</small><b id="v432SalTotal" data-amt="' + s.paid + '">' + esc(moneyStr(s.paid, cur)) + '</b></div>' +
      '<div class="v432SalCard"><small>' + esc(tr('paidDone')) + '</small><b id="v432SalCount" data-n="' + s.count + '">' + esc(tr('cntUnit', { n: s.count })) + '</b></div>' +
      '</div>' +
      '<div class="v432SalMethods" id="v432SalMethods"><span>' + esc(tr('cash')) + ' ' + esc(moneyStr(s.cash, cur)) + '</span><span>' + esc(tr('card')) + ' ' + esc(moneyStr(s.card, cur)) + '</span><span>' + esc(tr('qr')) + ' ' + esc(moneyStr(s.qr, cur)) + '</span></div>' +
      '</div>';
    if (SAL.open) h += statsViewHtml432();
    return h;
  }
  function salesHost() { try { return qs('#v419PosMain', el('v417Pos')); } catch (e) { return null; } }
  function cheapSig432() {
    try {
      var L = ledger432(); var n = 0; var ks = Object.keys(L);
      for (var i = 0; i < ks.length; i++) { var d = L[ks[i]] || {}; n += 1 + (d.w ? d.w.length : 0) + (d.b ? Object.keys(d.b).length : 0); }
      var bks = bookings432();
      return [lang(), SAL.per, SAL.open ? 1 : 0, n, bks.length, cur432()].join('|');
    } catch (e) { return ''; }
  }
  function ensureSalesPanel(force) {
    try {
      var pos = el('v417Pos'); if (!pos || pos.hidden) return;
      var u = U417(); var tab = ''; try { tab = u && u.pos && u.pos.tab ? u.pos.tab() : ''; } catch (e0) { }
      if (tab && tab !== 'sales') return;
      var host = salesHost(); if (!host) return;
      if (!el('v417PosSales') && !el('v432SalTop')) { /* 매출 탭 아님 */ return; }
      var sig = cheapSig432();
      var old = el('v432SalTop');
      if (!force && old && old.parentNode === host && old.getAttribute('data-v432-sig') === sig) return;
      if (old && old.parentNode) old.parentNode.removeChild(old);
      var ov = el('v432StatsView'); if (ov && ov.parentNode) ov.parentNode.removeChild(ov);
      var html = summaryPanelHtml432();
      var tmp = document.createElement('div'); tmp.innerHTML = html;
      var first = host.firstChild;
      var added = [];
      while (tmp.firstChild) { added.push(tmp.firstChild); host.insertBefore(tmp.firstChild, first); }
      for (var a = 0; a < added.length; a++) { if (added[a].id === 'v432SalTop') added[a].setAttribute('data-v432-sig', sig); }
    } catch (e) { }
  }
  function setPer432(p) { if (p !== 'day' && p !== 'week' && p !== 'month') return; SAL.per = p; ensureSalesPanel(); }
  function toggleStats432(force) { SAL.open = (force == null) ? !SAL.open : !!force; ensureSalesPanel(); return SAL.open; }

  /* =====================================================================
     D-2. 드래그/리사이즈 GPU 가속 & rAF 1프레임 1회
     ===================================================================== */
  var DRAG = { active: false, id: null, target: null, last: null, raf: 0, syn: false };
  var MOV = { raw: 0, dispatched: 0 };
  var DRAG_SEL = '.v389Tbar, .v402Resize, #v400HwBar, #v400ChatBar, #ch3App.v408Ch3Float .ch3-header, #ch3App.v408Ch3Float .v408Ch3Rz, [data-v402-resize], [data-jb432-drag]';
  function dragHandleOf(tg) { try { return (tg && tg.closest) ? tg.closest(DRAG_SEL) : null; } catch (e) { return null; } }
  function dragStart432(ev) {
    try {
      if (DRAG.active) return;
      var h = dragHandleOf(ev && ev.target); if (!h) return;
      DRAG.active = true; DRAG.id = ev.pointerId; DRAG.target = ev.target || h; DRAG.last = null; DRAG.raf = 0;
      var b = document.body; if (b && b.classList) b.classList.add('jb432-dragging');
    } catch (e) { }
  }
  function dragEnd432() {
    try {
      if (DRAG.raf) { try { cancelAnimationFrame(DRAG.raf); } catch (e0) { } DRAG.raf = 0; }
      /* 마지막 좌표가 아직 반영 안 됐으면 한 번 반영 */
      if (DRAG.last) { var l = DRAG.last; DRAG.last = null; dispatchMove432(l); }
      DRAG.active = false; DRAG.id = null; DRAG.target = null;
      var b = document.body; if (b && b.classList) b.classList.remove('jb432-dragging');
    } catch (e) { }
  }
  function dispatchMove432(snap) {
    try {
      if (!snap || !snap.target) return;
      var PE = window.PointerEvent;
      if (PE && typeof PE === 'function') {
        var ev2 = new PE('pointermove', { bubbles: true, cancelable: true, clientX: snap.x, clientY: snap.y, pointerId: snap.pointerId == null ? 1 : snap.pointerId, pointerType: snap.pointerType || 'touch', isPrimary: true, buttons: 1 });
        try { ev2.__jb432syn = 1; } catch (e0) { }
        snap.target.dispatchEvent(ev2);
      } else {
        var ev3 = document.createEvent('MouseEvents');
        ev3.initMouseEvent('pointermove', true, true, window, 0, snap.x, snap.y, snap.x, snap.y, false, false, false, false, 0, null);
        try { ev3.__jb432syn = 1; } catch (e1) { }
        snap.target.dispatchEvent(ev3);
      }
      MOV.dispatched++;
    } catch (e) { }
  }
  function onWinPointerDown432(ev) { try { dragStart432(ev); } catch (e) { } }
  function onWinPointerMove432(ev) {
    try {
      if (!ev || ev.__jb432syn) return;
      if (!DRAG.active) return;
      if (DRAG.id != null && ev.pointerId != null && ev.pointerId !== DRAG.id) return;
      MOV.raw++;
      DRAG.last = { x: Number(ev.clientX) || 0, y: Number(ev.clientY) || 0, pointerId: ev.pointerId, pointerType: ev.pointerType || 'touch', target: DRAG.target };
      try { if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (e0) { }
      try { ev.stopPropagation(); } catch (e1) { }
      if (!DRAG.raf) {
        DRAG.raf = requestAnimationFrame(function () {
          DRAG.raf = 0;
          if (!DRAG.active || !DRAG.last) return;
          var snap = DRAG.last; DRAG.last = null;
          dispatchMove432(snap);
        });
      }
    } catch (e) { }
  }
  function onWinPointerUp432(ev) { try { if (DRAG.active) dragEnd432(); } catch (e) { } }

  /* =====================================================================
     이벤트 위임
     ===================================================================== */
  function onWinClick432(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      /* ⑨ 이용후기 — 상단 탭/아직 후기 없음 → 본문 아코디언으로 스크롤·펼침 (팝업 폐지) */
      var rtab = tg.closest('[data-v381-bk="detailTab"][data-tab="reviews"]');
      if (rtab) {
        try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { }
        var d = detailRoot(); if (d) ensureReviewsSection(d);
        openReviewsAcc(true);
        return;
      }
      if (tg.closest('#v432RevHead')) { REV.open = !REV.open; paintRevAcc(); return; }
      /* 프로필 카드 별표 위치 보정 (열리는 즉시) */
      if (tg.closest('[data-act="openProfileCard"]')) { try { setTimeout(fixProfileStar, 60); setTimeout(fixProfileStar, 260); } catch (ePF) { }
      }
      /* POS 매출 기간/통계 */
      var per = tg.closest('[data-v432-per]');
      if (per) { setPer432(String(per.getAttribute('data-v432-per') || 'day')); return; }
      if (tg.closest('#v432StatsBtn')) { toggleStats432(); return; }
      if (tg.closest('#v432StatsClose')) { toggleStats432(false); return; }
      /* 오너 — 2단 세부 카테고리 (펼침/접기 · 선택 · 직접 입력) */
      var stog = tg.closest('#v436SubToggle');
      if (stog) { try { ev.preventDefault(); ev.stopPropagation(); } catch (eT0) { } var sl = el('v436SubList'); if (sl) { var openNow = sl.hidden; sl.hidden = !openNow; stog.setAttribute('aria-expanded', openNow ? 'true' : 'false'); } return; }
      var ssub = tg.closest('[data-v436-sub]');
      if (ssub) { try { ev.preventDefault(); ev.stopPropagation(); } catch (eT1) { } pickSub436(curCat432(), String(ssub.getAttribute('data-v436-sub') || '')); return; }
      var csave = tg.closest('#v436SubCustomSave');
      if (csave) { try { ev.preventDefault(); ev.stopPropagation(); } catch (eT2) { } submitCustom436(); return; }
      /* 오너 — 카테고리 */
      var cc = tg.closest('[data-v432-cat]');
      if (cc) { pickCat432(String(cc.getAttribute('data-v432-cat') || '')); return; }
      /* 오너 — 영업시간 모드 칩 */
      var hm = tg.closest('[data-v432-hours-mode]');
      if (hm) { var chips = qsa('#v432HoursBox .v432HourChip'); for (var i = 0; i < chips.length; i++) { if (chips[i] === hm) chips[i].classList.add('on'); else chips[i].classList.remove('on'); } applyHours432(false); return; }
      /* 오너 — 위치 붙여넣기 */
      if (tg.closest('#v432PasteLoc')) { pasteLoc432(); return; }
      /* 오너 — 예약 취소 규정 N일 전까지 */
      if (tg.closest('#v432CancelDays')) {
        var f = OForm() || {}; var curH = num(f.cancelCutoffHours);
        var d0 = (curH >= 24 && curH % 24 === 0) ? Math.round(curH / 24) : 1;
        setCancelDays432(d0); return;
      }
      var dp = tg.closest('[data-v432-day]');
      if (dp) { setCancelDays432(num(dp.getAttribute('data-v432-day'))); return; }
      var bseg = tg.closest('#v394CancelRuleSeg .v394SegBtn[data-mode="before"]');
      if (bseg && !SKIP_BEFORE_RESET && !ev.__jb432syn) {
        var f3 = OForm() || {}; var h3 = num(f3.cancelCutoffHours);
        if (h3 >= 24 && h3 % 24 === 0) { var inp3 = el('v381OBCancelHours'); if (inp3) inp3.value = '2'; if (f3) { f3.cancelCutoffHours = 2; f3._v394CancelHours = 2; } }
        return;
      }
      /* 오너 — 제휴 할인권 (?) · 협찬 신청 */
      if (tg.closest('#v432TierHelpBtn')) { openTierHelp(); return; }
      if (tg.closest('#v432TierHelpX') || tg.closest('#v432TierHelpClose')) { closeTierHelp(); return; }
      if (tg.closest('#v432SponsorBtn')) { sponsorApply432(); return; }
    } catch (e) { }
  }
  function onChange432(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.id) return;
      if (tg.id === 'v436SubCustom') { submitCustom436(); return; }
      if (tg.id === 'v432HoursStart' || tg.id === 'v432HoursEnd') { applyHours432(false); return; }
      if (tg.id === 'v432CancelDaysIn') {
        var d = Math.max(1, Math.min(30, Math.floor(num(tg.value) || 1)));
        setCancelDays432(d); return;
      }
    } catch (e) { }
  }

  /* =====================================================================
     래퍼 · 감시 · 주기
     ===================================================================== */
  function wrapEnhanceDetail() {
    try {
      if (typeof window.v398EnhanceDetail !== 'function' || window.v398EnhanceDetail.__v432w) return;
      var o = window.v398EnhanceDetail;
      var w = function () { var r = o.apply(this, arguments); try { enhanceDetail(); } catch (e0) { } return r; };
      w.__v432w = true; window.v398EnhanceDetail = w;
    } catch (e) { }
  }
  var POS_MO = null, OWN_MO = null;
  function watchPosBody() {
    try {
      if (POS_MO) return;
      var b = el('v417PosBody'); if (!b) return;
      POS_MO = new MutationObserver(function () {
        try { if (POS_BUSY) return; POS_BUSY = true; ensureSalesPanel(); POS_BUSY = false; } catch (e) { POS_BUSY = false; }
      });
      POS_MO.observe(b, { childList: true });
    } catch (e) { }
  }
  var POS_BUSY = false, OWN_BUSY = false;
  function watchOwnerModal() {
    try {
      if (OWN_MO) return;
      var om = el('v381OwnerModal'); if (!om) return;
      OWN_MO = new MutationObserver(function () {
        try { if (OWN_BUSY) return; OWN_BUSY = true; enhanceOwner(); OWN_BUSY = false; } catch (e) { OWN_BUSY = false; }
      });
      OWN_MO.observe(om, { childList: true, subtree: true });
    } catch (e) { }
  }

  var busy = false;
  function tick() {
    try { if (document.hidden) return; } catch (eH) { }
    if (busy) return; busy = true;
    try { watchPosBody(); watchOwnerModal(); } catch (e0) { }
    try { if (el('v381OwnerModal') && !el('v381OwnerModal').hidden) enhanceOwner(); } catch (e1) { }
    try { if (el('v386Detail')) enhanceDetail(); } catch (e2) { }
    try { fixProfileStar(); } catch (e3) { }
    try { if (el('v417Pos') && !el('v417Pos').hidden) ensureSalesPanel(); } catch (e4) { }
    busy = false;
  }

  function init() {
    try { injectCss(); } catch (e0) { }
    try { wrapEnhanceDetail(); } catch (e1) { }
    try { window.addEventListener('click', onWinClick432, true); } catch (e2) { }
    try { document.addEventListener('change', onChange432, true); } catch (e3) { }
    try { window.addEventListener('pointerdown', onWinPointerDown432, true); } catch (e4) { }
    try { window.addEventListener('pointermove', onWinPointerMove432, true); } catch (e5) { }
    try { window.addEventListener('pointerup', onWinPointerUp432, true); } catch (e6) { }
    try { window.addEventListener('pointercancel', onWinPointerUp432, true); } catch (e7) { }
    try { window.addEventListener('blur', function () { try { if (DRAG.active) dragEnd432(); } catch (eB) { } }, false); } catch (e8) { }
    try { document.addEventListener('visibilitychange', function () { try { if (document.hidden && DRAG.active) dragEnd432(); } catch (eV) { } }, false); } catch (e9) { }
    try { window.addEventListener('jb432:probe', function () { tick(); }); } catch (e10) { }
    try { document.addEventListener('keydown', function (ev) { try { if (ev && ev.target && ev.target.id === 'v436SubCustom' && ev.key === 'Enter') { ev.preventDefault(); submitCustom436(); } } catch (eK) { } }, true); } catch (e13) { }
    try { setInterval(tick, 500); } catch (e11) { }
    try { setTimeout(tick, 120); } catch (e12) { }
  }

  window.jb432Polish = {
    version: VERSION, T: T, tr: tr, tick: tick,
    detail: { enhance: enhanceDetail, reviews: { open: openReviewsAcc, state: function () { return REV.open; }, paint: paintRevAcc } },
    owner: { enhance: enhanceOwner, cat: pickCat432, sub: pickSub436, applyCat: applyCatAll436, platformOf: platformOf436, subOf: curSub432, subDefs: subDefs436, locked: catLocked438, draft: isDraft438, subListOpen: function () { var l = el('v436SubList'); return !!(l && !l.hidden); }, hours: { state: hoursState432, apply: applyHours432 }, pasteLoc: pasteLoc432, cancelDays: setCancelDays432, tierHelp: { open: openTierHelp, close: closeTierHelp }, sponsor: sponsorApply432 },
    sales: { period: function () { return SAL.per; }, setPeriod: setPer432, statsOpen: function () { return SAL.open; }, toggleStats: toggleStats432, summary: summaryFor432, stats: statsData432, enhance: ensureSalesPanel, day: daySales432 },
    star: fixProfileStar,
    perf: { dragging: function () { return DRAG.active; }, stats: function () { return { raw: MOV.raw, dispatched: MOV.dispatched }; }, sel: DRAG_SEL, end: dragEnd432 }
  };

  try {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  } catch (eI) { }
})();
