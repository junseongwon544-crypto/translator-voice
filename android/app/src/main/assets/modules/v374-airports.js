/* =====================================================================
   v374 🚬 공항 흡연실 — 4개 지역 2단 아코디언 + 전 세계 119곳 검증 데이터
     · 데이터: modules/v374-airports-data.js (window.V374_AIRPORTS_DATA · /workspace/work/global-airport-smoking-2026.json 원문)
       - 4탭 114곳: asia 37 · europe 32 · americas 31 · oceania 14 (+ bonus_africa 5곳은 검색 결과에서만)
       - 필드 보존: iata · name_ko · name_en · region · country_code · country_ko · flag · status ·
         has_airside_smoking · re_security_required · locations_ko · e_cig_note_ko · verified_at · source_type · source_url
     · UI: 상단 4탭(🌏 아시아 · 🇪🇺 유럽 · 🇺🇸 미주 · 🦘 오세아니아) → 지역 탭 시 국가 목록(기본 접힘) →
       국가 탭 시 공항 펼침 · 검색어 입력 시 일치 국가·공항 자동 펼침 · 좌우 스와이프로 지역 전환
     · 상태 배지(구분): 실내 흡연실 / 야외 테라스 / 유료 라운지만 / 보안검색 후 없음 (재검색 필수) / 미확인
       - BKK 는 ‘미확인 / 공식 1층 야외만’ + 메모(2026년 9~12월 신규 실내 흡연실 제보 다수 — 현장 표지판 확인 권장)
     · window.jb374Airports = { version, DATA, REGIONS, groups, region, toggleCountry, search, expandAll, collapseAll,
                                 decorate, swipeRegion, statusLabel, state }
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window === 'undefined') return;
  if (window.jb374Airports) return;
  var VERSION = 374;
  var REGIONS = ['asia', 'europe', 'americas', 'oceania'];
  var STATUS_KEYS = ['airside_indoor', 'airside_outdoor', 'paid_lounge_only', 'landside_only', 'unconfirmed'];

  var T = {
    regionAsia: { ko: '🌏 아시아', en: '🌏 Asia', ja: '🌏 アジア', zh: '🌏 亚洲', th: '🌏 เอเชีย', vi: '🌏 Châu Á', es: '🌏 Asia', ru:'🌏 Азия' },
    regionEu: { ko: '🇪🇺 유럽', en: '🇪🇺 Europe', ja: '🇪🇺 ヨーロッパ', zh: '🇪🇺 欧洲', th: '🇪🇺 ยุโรป', vi: '🇪🇺 Châu Âu', es: '🇪🇺 Europa', ru:'🇪🇺 Европа' },
    regionAm: { ko: '🇺🇸 미주', en: '🇺🇸 Americas', ja: '🇺🇸 米州', zh: '🇺🇸 美洲', th: '🇺🇸 อเมริกา', vi: '🇺🇸 Châu Mỹ', es: '🇺🇸 América', ru:'🇺🇸 Америка' },
    regionOc: { ko: '🦘 오세아니아', en: '🦘 Oceania', ja: '🦘 オセアニア', zh: '🦘 大洋洲', th: '🦘 โอเชียเนีย', vi: '🦘 Châu Đại Dương', es: '🦘 Oceanía', ru:'🦘 Океания' },
    regionAf: { ko: '🌍 아프리카 (보너스)', en: '🌍 Africa (bonus)', ja: '🌍 アフリカ (ボーナス)', zh: '🌍 非洲 (附加)', th: '🌍 แอฟริกา (โบนัส)', vi: '🌍 Châu Phi (thưởng)', es: '🌍 África (extra)', ru:'🌍 Африка (бонус)' },
    st_airside_indoor: { ko: '실내 흡연실', en: 'Indoor smoking room', ja: '屋内喫煙室', zh: '室内吸烟室', th: 'ห้องสูบบุหรี่ในอาคาร', vi: 'Phòng hút thuốc trong nhà', es: 'Sala interior', ru:'Крытая комната для курения' },
    st_airside_outdoor: { ko: '야외 테라스', en: 'Outdoor terrace', ja: '屋外テラス', zh: '室外露台', th: 'ระเบียงกลางแจ้ง', vi: 'Sân thượng ngoài trời', es: 'Terraza exterior', ru:'Открытая терраса' },
    st_paid_lounge_only: { ko: '유료 라운지만', en: 'Paid lounge only', ja: '有料ラウンジのみ', zh: '仅付费休息室', th: 'เฉพาะเลานจ์เสียเงิน', vi: 'Chỉ lounge trả phí', es: 'Solo sala de pago', ru:'Только платный зал' },
    st_landside_only: { ko: '보안검색 후 없음 (재검색 필수)', en: 'None after security (re-clear required)', ja: '保安検査後なし (再検査必要)', zh: '安检后无 (需重新安检)', th: 'ไม่มีหลังด่าน (ต้องตรวจใหม่)', vi: 'Không có sau an ninh (phải kiểm tra lại)', es: 'Nada tras seguridad (re-control)', ru:'Нет после проверки безопасности (требуется повторная очистка)' },
    st_unconfirmed: { ko: '미확인', en: 'Unconfirmed', ja: '未確認', zh: '未确认', th: 'ยังไม่ยืนยัน', vi: 'Chưa xác nhận', es: 'Sin confirmar', ru:'Неподтвержденный' },
    reSec: { ko: '재보안검색 필요', en: 'Re-security required', ja: '再保安検査が必要', zh: '需重新安检', th: 'ต้องตรวจความปลอดภัยใหม่', vi: 'Cần kiểm tra an ninh lại', es: 'Requiere nuevo control', ru:'Требуется повторная безопасность' },
    asOf: { ko: '기준일 {d}', en: 'As of {d}', ja: '基準日 {d}', zh: '基准日 {d}', th: 'ข้อมูล ณ {d}', vi: 'Tính đến {d}', es: 'A {d}', ru:'По состоянию на {d}' },
    off: { ko: '공식', en: 'Official', ja: '公式', zh: '官方', th: 'ทางการ', vi: 'Chính thức', es: 'Oficial', ru:'Официальный' },
    mixed: { ko: '공식+제보', en: 'Official+reports', ja: '公式+報告', zh: '官方+报告', th: 'ทางการ+รายงาน', vi: 'Chính thức+BC', es: 'Oficial+reportes', ru:'Официальные+отчеты' },
    comm: { ko: '여행자 제보', en: 'Traveler reports', ja: '旅行者報告', zh: '旅客报告', th: 'รายงานนักเดินทาง', vi: 'Báo cáo du khách', es: 'Reportes', ru:'Отчеты путешественников' },
    mapBtn: { ko: '🗺️ 지도', en: '🗺️ Map', ja: '🗺️ 地図', zh: '🗺️ 地图', th: '🗺️ แผนที่', vi: '🗺️ Bản đồ', es: '🗺️ Mapa', ru:'🗺️ Карта' },
    srcBtn: { ko: '출처 ↗', en: 'Source ↗', ja: '出典 ↗', zh: '来源 ↗', th: 'ที่มา ↗', vi: 'Nguồn ↗', es: 'Fuente ↗', ru:'Источник ↗' },
    eCig: { ko: '전자담배', en: 'E-cig', ja: '電子タバコ', zh: '电子烟', th: 'บุหรี่ไฟฟ้า', vi: 'Thuốc lá điện tử', es: 'Vape', ru:'Электронная сигарета' },
    airYes: { ko: '출국심사 후 가능', en: 'Airside available', ja: '出国審査後可利用', zh: '安检后可用', th: 'ใช้ได้หลังด่าน', vi: 'Có sau an ninh', es: 'Disponible airside', ru:'Доступна зона после прохождения паспортного контроля' },
    airNo: { ko: '출국심사 후 불가', en: 'Not airside', ja: '出国審査後不可', zh: '安检后不可用', th: 'ใช้ไม่ได้หลังด่าน', vi: 'Không có sau an ninh', es: 'No airside', ru:'Не в контролируемой зоне' },
    noMatch: { ko: '검색 결과가 없어요', en: 'No matches', ja: '検索結果なし', zh: '没有结果', th: 'ไม่พบผลลัพธ์', vi: 'Không có kết quả', es: 'Sin resultados', ru:'Нет совпадений' },
    searchHint: { ko: '공항명·IATA 코드·국가로 찾기 (예: BKK, FRA, 괌)', en: 'Search airport · IATA · country (e.g. BKK, FRA, Guam)', ja: '空港名・IATA・国名で検索', zh: '按机场·IATA·国家搜索', th: 'ค้นหาสนามบิน · IATA · ประเทศ', vi: 'Tìm sân bay · IATA · quốc gia', es: 'Buscar aeropuerto · IATA · país', ru:'Поиск аэропорта · IATA · страны (например, BKK, FRA, Гуам)' },
    count: { ko: '{n}곳', en: '{n} airports', ja: '{n} か所', zh: '{n} 座', th: '{n} แห่ง', vi: '{n} sân bay', es: '{n} aeropuertos', ru:'{n} аэропорты' },
    /* v379 ⑪: 위치 제보 + 검증 카드 문맥(AI 최신 안내) */
    reportBtn: { ko: '위치 제보', en: 'Report location', ja: '場所を報告', zh: '报告位置', th: 'รายงานตำแหน่ง', vi: 'Báo vị trí', es: 'Reportar ubicación', ru:'Сообщить о местоположении' },
    reportTitle: { ko: '공항 흡연실 위치 제보', en: 'Report an airport smoking area', ja: '空港喫煙所の場所を報告', zh: '报告机场吸烟室位置', th: 'รายงานตำแหน่งห้องสูบบุหรี่สนามบิน', vi: 'Báo vị trí phòng hút thuốc sân bay', es: 'Reportar sala de fumadores del aeropuerto', ru:'Сообщить о месте для курения в аэропорту' },
    rAirport: { ko: '공항/도시', en: 'Airport / city', ja: '空港・都市', zh: '机场/城市', th: 'สนามบิน/เมือง', vi: 'Sân bay / thành phố', es: 'Aeropuerto / ciudad', ru:'Аэропорт/город' },
    rStatus: { ko: '상태', en: 'Status', ja: '状態', zh: '状态', th: 'สถานะ', vi: 'Trạng thái', es: 'Estado', ru:'Статус' },
    rYes: { ko: '있음', en: 'Open', ja: 'あり', zh: '有', th: 'มี', vi: 'Có', es: 'Hay', ru:'Открыть' },
    rClosed: { ko: '폐쇄됨', en: 'Closed', ja: '閉鎖', zh: '已关闭', th: 'ปิดแล้ว', vi: 'Đã đóng', es: 'Cerrado', ru:'Закрыто' },
    rMoved: { ko: '위치 변경', en: 'Moved', ja: '場所変更', zh: '位置变更', th: 'ย้ายที่', vi: 'Đã chuyển', es: 'Cambió de lugar', ru:'Взолнованный' },
    rDesc: { ko: '한 줄 설명', en: 'One-line description', ja: 'ひとこと説明', zh: '一句话说明', th: 'คำอธิบายสั้นๆ', vi: 'Mô tả ngắn', es: 'Descripción breve', ru:'Однострочное описание' },
    rNote: { ko: '메모 (선택)', en: 'Note (optional)', ja: 'メモ（任意）', zh: '备注（可选）', th: 'หมายเหตุ (ไม่บังคับ)', vi: 'Ghi chú (không bắt buộc)', es: 'Nota (opcional)', ru:'Примечание (необязательно)' },
    rSubmit: { ko: '제보하기', en: 'Submit report', ja: '報告する', zh: '提交报告', th: 'ส่งรายงาน', vi: 'Gửi báo cáo', es: 'Enviar reporte', ru:'Отправить отчет' },
    rCancel: { ko: '취소', en: 'Cancel', ja: 'キャンセル', zh: '取消', th: 'ยกเลิก', vi: 'Hủy', es: 'Cancelar', ru:'Отмена' },
    rDone: { ko: '제보가 접수됐어요', en: 'Report received', ja: '報告を受け付けました', zh: '已收到报告', th: 'ได้รับรายงานแล้ว', vi: 'Đã nhận báo cáo', es: 'Reporte recibido', ru:'Отчет получен' },
    rNeed: { ko: '공항/도시와 한 줄 설명을 적어 주세요', en: 'Please enter the airport/city and a one-line description', ja: '空港・都市とひとこと説明を入力してください', zh: '请填写机场/城市和一句话说明', th: 'กรุณากรอกสนามบิน/เมืองและคำอธิบายสั้นๆ', vi: 'Hãy nhập sân bay/thành phố và mô tả ngắn', es: 'Escribe el aeropuerto/ciudad y una descripción breve', ru:'Пожалуйста, введите аэропорт/город и однострочное описание.' },
    ctxPrefix: { ko: '앱의 검증된 카드 내용(기준일 {d}): ', en: 'Verified app card (as of {d}): ', ja: 'アプリの検証済みカード（基準日 {d}）: ', zh: '应用内已验证卡片（基准日 {d}）：', th: 'ข้อมูลการ์ดที่ตรวจสอบแล้วในแอป (ณ {d}): ', vi: 'Thẻ đã kiểm chứng trong ứng dụng (tính đến {d}): ', es: 'Tarjeta verificada en la app (a {d}): ', ru:'Карточка проверенного приложения (по состоянию на {d}):' },
    ctxAsk: { ko: '이 검증 카드 내용과 어긋나지 않게, 카드가 미확인/폐쇄라면 그 사실을 먼저 말해 주세요.', en: 'Do not contradict this verified card; if the card says unconfirmed or closed, say so first.', ja: 'この検証カードと矛盾しないように。カードが未確認・閉鎖なら、まずそれを伝えてください。', zh: '不要与这张已验证卡片矛盾；若卡片为未确认/已关闭，请先说明。', th: 'อย่าขัดกับข้อมูลการ์ดที่ตรวจสอบแล้วนี้ ถ้าการ์ดระบุว่ายังไม่ยืนยันหรือปิดแล้ว ให้บอกก่อน', vi: 'Không mâu thuẫn với thẻ đã kiểm chứng này; nếu thẻ ghi chưa xác nhận hoặc đã đóng, hãy nói rõ trước.', es: 'No contradigas esta tarjeta verificada; si dice sin confirmar o cerrado, dilo primero.', ru:'Не противоречите этой проверенной карте; если на карте написано «неподтверждено» или «закрыто», сначала скажите об этом.' }
  };
  function lang() { try { return String(localStorage.getItem('ui_lang_v1') || 'ko'); } catch (e) { return 'ko'; } }
  function tr(k, vars) {
    var r = T[k] || {}; var s = String(r[lang()] || r.en || r.ko || k);
    if (vars) { for (var v in vars) { if (Object.prototype.hasOwnProperty.call(vars, v)) s = s.split('{' + v + '}').join(String(vars[v])); } }
    return s;
  }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function data() { try { return window.V374_AIRPORTS_DATA || { airports: [], bonus_africa: [] }; } catch (e) { return { airports: [], bonus_africa: [] }; } }

  /* ---------- 데이터 접근 ---------- */
  function regionList() {
    var d = data(); var out = [];
    for (var i = 0; i < REGIONS.length; i++) {
      out.push({ key: REGIONS[i], airports: (d.airports || []).filter(function (a) { return a && a.region === REGIONS[i]; }) });
    }
    return out;
  }
  /* bonus_africa 는 IATA 문자열 목록 — 실제 공항 객체는 airports 배열에서 region==='africa' 로 찾는다 */
  function africaList() { var d = data(); return (d.airports || []).filter(function (a) { return a && a.region === 'africa'; }); }
  function bonusAfrica() { return africaList().slice(); }
  function allMain() { var d = data(); return (d.airports || []).filter(function (a) { return a && REGIONS.indexOf(a.region) >= 0; }); }
  function statusLabel(a) {
    if (a && a.iata === 'BKK') return { ko: '미확인 / 공식 1층 야외만', en: 'Unconfirmed / official: 1F outdoor only', ja: '未確認 / 公式は1階屋外のみ', zh: '未确认 / 官方仅1层室外', th: 'ยังไม่ยืนยัน / ทางการมีแค่ชั้น 1 กลางแจ้ง', vi: 'Chưa xác nhận / chính thức chỉ tầng 1 ngoài trời', es: 'Sin confirmar / oficial: solo exterior 1F', ru:'Неподтверждено/официально: только 1 эт. на открытом воздухе.' }[lang()] || '미확인 / 공식 1층 야외만';
    return tr('st_' + String((a && a.status) || 'unconfirmed'));
  }
  var BKK_MEMO = '2026년 9~12월 보안검색 후 신규 실내 흡연실 제보 다수 — 현장 표지판 확인 권장';

  /* ---------- 그룹: region → country(cc) → airports[] ---------- */
  function groups() {
    var d = data(); var out = {};
    for (var r = 0; r < REGIONS.length; r++) out[REGIONS[r]] = {};
    var arr = (d.airports || []);
    for (var i = 0; i < arr.length; i++) {
      var a = arr[i]; if (!a) continue;
      if (REGIONS.indexOf(a.region) < 0) continue;   /* africa 는 보너스 — 4탭에는 넣지 않음 */
      var cc = String(a.country_code || 'XX').toUpperCase();
      if (!out[a.region][cc]) out[a.region][cc] = [];
      out[a.region][cc].push(a);
    }
    return out;
  }
  function countryMeta(list) {
    var a = list && list[0] || {};
    return { cc: String(a.country_code || '').toUpperCase(), flag: a.flag || '🌍', name: a.country_ko || a.country_code || '', region: a.region || '' };
  }

  /* ---------- CSS ---------- */
  function injectCss() {
    try {
      if (el('v374AirCss')) return;
      var st = document.createElement('style'); st.id = 'v374AirCss';
      st.textContent =
        '#v374SmWrap{margin:10px 0 0}' +
        '#v374SmTabs{position:sticky;top:0;z-index:5;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px;padding:6px 0 8px;background:var(--bg,#fff)}' +
        '#v374SmTabs button{min-height:44px;padding:4px 2px;border-radius:12px;border:1.5px solid var(--line,#cbd5e1);background:var(--card,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:11.5px;font-weight:900;line-height:1.15;cursor:pointer;white-space:normal}' +
        '#v374SmTabs button.on{border-color:#F59E0B;background:#FFF7DB;color:#7C2D12}' +
        'html[data-theme="dark"] #v374SmTabs button.on{background:#3a2e10;color:#fde68a;border-color:#fbbf24}' +
        '.v374SmCountry{border:1.5px solid var(--line,#e2e8f0);border-radius:14px;background:var(--card,#fff);margin:0 0 7px;overflow:hidden}' +
        '.v374SmCTop{display:flex;align-items:center;gap:8px;width:100%;min-height:46px;padding:8px 12px;border:0;background:transparent;color:var(--ink,#0f172a);font-family:inherit;font-size:14px;font-weight:900;text-align:left;cursor:pointer}' +
        '.v374SmFlag{font-size:18px}' +
        '.v374SmCnt{margin-left:auto;font-size:11.5px;font-weight:800;color:var(--sub,#64748b)}' +
        '.v374SmArr{font-size:12px;color:var(--sub,#64748b);transition:transform .18s ease}' +
        '.v374SmCountry.open .v374SmCTop .v374SmArr{transform:rotate(90deg)}' +
        '.v374SmCBody{padding:0 8px 8px}' +
        '.v374SmCBody[hidden]{display:none !important}' +
        '.v374SmAir{border:1px solid var(--line,#e2e8f0);border-radius:12px;padding:9px 10px;margin:0 0 7px;background:var(--bg,#f8fafc)}' +
        '.v374SmAirName{display:flex;align-items:center;gap:6px;flex-wrap:wrap;font-size:13.5px;font-weight:900;line-height:1.3;margin:0 0 6px}' +
        '.v374SmTags{display:flex;flex-wrap:wrap;gap:4px;margin:0 0 6px}' +
        '.v374SmTag{display:inline-block;font-size:10.5px;font-weight:900;padding:2px 7px;border-radius:999px;border:1px solid var(--line,#cbd5e1);background:var(--card,#fff);color:var(--sub,#475569);white-space:nowrap}' +
        '.v374SmTag.code{background:#1E293B;color:#fff;border-color:#1E293B}' +
        '.v374SmTag.asof{background:#FFF7DB;color:#92400E;border-color:#F59E0B}' +
        '.v374SmTag.indoor{background:#DCFCE7;color:#166534;border-color:#86EFAC}' +
        '.v374SmTag.outdoor{background:#E0F2FE;color:#075985;border-color:#7DD3FC}' +
        '.v374SmTag.paid{background:#F3E8FF;color:#6B21A8;border-color:#D8B4FE}' +
        '.v374SmTag.none{background:#FEE2E2;color:#991B1B;border-color:#FCA5A5}' +
        '.v374SmTag.unk{background:#FEF3C7;color:#92400E;border-color:#FBBF24}' +
        '.v374SmTag.off{background:#DCFCE7;color:#166534;border-color:#86EFAC}' +
        '.v374SmTag.mixed{background:#DBEAFE;color:#1E40AF;border-color:#93C5FD}' +
        '.v374SmTag.comm{background:#F1F5F9;color:#475569;border-color:#CBD5E1}' +
        '.v374SmTag.resec{background:#FEF3C7;color:#92400E;border-color:#F59E0B}' +
        '.v374SmTag.bonus{background:#EDE9FE;color:#5B21B6;border-color:#C4B5FD}' +
        '.v374SmLoc{margin:0;font-size:12.5px;font-weight:700;line-height:1.5;color:var(--ink,#0f172a);word-break:keep-all;overflow-wrap:anywhere}' +
        '.v374SmEcig,.v374SmMemo{margin:5px 0 0;padding:6px 8px;border-radius:9px;font-size:11.5px;font-weight:800;line-height:1.45;word-break:keep-all}' +
        '.v374SmEcig{background:#FEF2F2;color:#991B1B;border:1px solid #FECACA}' +
        '.v374SmMemo{background:#FFFBEB;color:#92400E;border:1px solid #FDE68A}' +
        '.v374SmActs{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 0}' +
        '.v374SmActs button{min-height:32px;padding:4px 10px;border-radius:999px;border:1px solid var(--line,#cbd5e1);background:var(--card,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer}' +
        '#v374SmEmpty{font-size:12.5px;font-weight:800;color:var(--sub,#64748b);text-align:center;padding:16px 6px}' +
        '#v374SmHint{font-size:11.5px;font-weight:800;color:var(--sub,#64748b);margin:2px 2px 8px}' +
        '.v374SmRepWrap{margin:10px 0 0}' +
        '.v374SmReport{min-height:34px;padding:5px 12px;border-radius:999px;border:1px solid var(--line,#cbd5e1);background:var(--card,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer}' +
        '#v374RepModal{position:fixed;inset:0;z-index:100140;display:flex;align-items:center;justify-content:center;padding:18px;background:rgba(10,12,16,.55);font-family:-apple-system,system-ui,"Noto Sans KR",Roboto,sans-serif}' +
        '#v374RepModal[hidden]{display:none}' +
        '#v374RepModal .v374rmCard{width:100%;max-width:360px;max-height:86vh;overflow:auto;box-sizing:border-box;border-radius:20px;background:#FFFFFF;color:#111318;padding:18px 16px 14px;box-shadow:0 20px 50px rgba(0,0,0,.28);border:1px solid rgba(17,24,39,.08)}' +
        'html[data-theme="dark"] #v374RepModal .v374rmCard{background:#20242C;color:#F2F4F8;border-color:rgba(255,255,255,.12)}' +
        '#v374RepModal .v374rmTtl{margin:0 0 12px;font-size:16px;font-weight:900;text-align:center;letter-spacing:-.2px}' +
        '#v374RepModal label{display:block;font-size:11.5px;font-weight:900;margin:0 0 4px;color:#4B5563}' +
        'html[data-theme="dark"] #v374RepModal label{color:#B9C0CC}' +
        '#v374RepModal input[type="text"],#v374RepModal textarea{width:100%;box-sizing:border-box;margin:0 0 10px;padding:10px 11px;border-radius:12px;border:1px solid rgba(17,24,39,.16);background:#F8F9FB;color:inherit;font-family:inherit;font-size:13px;font-weight:700}' +
        'html[data-theme="dark"] #v374RepModal input[type="text"],html[data-theme="dark"] #v374RepModal textarea{background:#2B313C;border-color:rgba(255,255,255,.14)}' +
        '#v374RepModal .v374rmSt{display:flex;gap:6px;margin:0 0 10px}' +
        '#v374RepModal .v374rmSt button{flex:1 1 0;min-height:40px;border-radius:12px;border:1px solid rgba(17,24,39,.14);background:#F8F9FB;color:inherit;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer}' +
        '#v374RepModal .v374rmSt button.on{background:#FFD43B;border-color:#E09600;color:#2B2110}' +
        '#v374RepModal .v374rmBtns{display:flex;gap:8px;margin-top:4px}' +
        '#v374RepModal .v374rmBtns button{flex:1 1 0;min-height:46px;border-radius:14px;border:1px solid rgba(17,24,39,.12);background:#F6F7F9;color:inherit;font-family:inherit;font-size:14px;font-weight:900;cursor:pointer}' +
        '#v374RepModal .v374rmBtns button.pri{background:linear-gradient(135deg,#FFD43B,#F0A500);border-color:#E09600;color:#2B2110}' +
        '#v374Toast{position:fixed;left:12px;right:12px;bottom:calc(84px + env(safe-area-inset-bottom,0px));z-index:100150;margin:0 auto;max-width:420px;padding:10px 14px;border-radius:14px;background:rgba(17,19,24,.92);color:#F2F4F8;font-family:-apple-system,system-ui,"Noto Sans KR",Roboto,sans-serif;font-size:12.5px;font-weight:800;text-align:center;opacity:0;pointer-events:none;transition:opacity .18s ease}' +
        '#v374Toast.on{opacity:1}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  var OPEN_REGION = '';      /* 선택된 지역 (기본 접힘) */
  var OPEN_CC = {};          /* 펼쳐진 국가 { 'asia|KR': true } */
  var QUERY = '';

  function statusClass(st) {
    if (st === 'airside_indoor') return 'indoor';
    if (st === 'airside_outdoor') return 'outdoor';
    if (st === 'paid_lounge_only') return 'paid';
    if (st === 'landside_only') return 'none';
    return 'unk';
  }
  function srcBadge(src) {
    if (src === 'official') return '<span class="v374SmTag off">' + esc(tr('off')) + '</span>';
    if (src === 'mixed') return '<span class="v374SmTag mixed">' + esc(tr('mixed')) + '</span>';
    return '<span class="v374SmTag comm">' + esc(tr('comm')) + '</span>';
  }
  function airportHtml(a) {
    var cls = statusClass(a.status);
    var tags = '<span class="v374SmTag code">' + esc(a.iata) + '</span>' +
      '<span class="v374SmTag ' + cls + '" data-v374-status="' + esc(a.status) + '">' + esc(statusLabel(a)) + '</span>' +
      (a.has_airside_smoking ? '<span class="v374SmTag indoor">' + esc(tr('airYes')) + '</span>' : '<span class="v374SmTag none">' + esc(tr('airNo')) + '</span>') +
      (a.re_security_required ? '<span class="v374SmTag resec">' + esc(tr('reSec')) + '</span>' : '') +
      '<span class="v374SmTag asof">' + esc(tr('asOf', { d: String(a.verified_at || '2026-12') })) + '</span>' +
      srcBadge(a.source_type) +
      (a.region === 'africa' ? '<span class="v374SmTag bonus">' + esc(tr('regionAf')) + '</span>' : '');
    var body = '<div class="v374SmAirName"><span>' + esc(a.flag || '') + '</span><span>' + esc(a.name_ko || a.iata) + '</span>' + (a.name_en ? '<span class="v374SmTag">' + esc(a.name_en) + '</span>' : '') + '</div>' +
      '<div class="v374SmTags">' + tags + '</div>' +
      (a.locations_ko ? '<p class="v374SmLoc">' + esc(a.locations_ko) + '</p>' : '') +
      (a.e_cig_note_ko ? '<p class="v374SmEcig">🚭 ' + esc(tr('eCig')) + ' · ' + esc(a.e_cig_note_ko) + '</p>' : '') +
      (a.iata === 'BKK' ? '<p class="v374SmMemo">📝 ' + esc(BKK_MEMO) + '</p>' : '');
    var acts = '<div class="v374SmActs"><button type="button" data-v215-act="map" data-v215-q="' + esc((a.name_en || a.name_ko || a.iata) + ' smoking area') + '">' + esc(tr('mapBtn')) + '</button>';
    if (a.source_url) acts += '<button type="button" class="v374SmSource" data-v374-official="' + esc(a.source_url) + '">' + esc(tr('srcBtn')) + '</button>';
    acts += '<button type="button" class="v374SmReport" data-v374-report="' + esc(a.iata) + '">' + esc(tr('reportBtn')) + '</button>';
    acts += '</div>';
    return '<div class="v374SmAir" data-v374-air="' + esc(a.iata) + '" data-v374-status="' + esc(a.status) + '" data-v374-cc="' + esc(a.country_code || '') + '">' + body + acts + '</div>';
  }
  /* v379 ⑪: 한국어 별칭·표기 변형 — 나트랑↔냐짱 · 깜란↔깜라인 · 수완나폼↔수완나품 · 푸켓↔푸껫 등 */
  var ALIASES = {
    ICN:['인천','인천공항','서울','한국','incheon'], GMP:['김포','서울','서울김포','gimpo'], PUS:['김해','부산','gimhae'], CJU:['제주','jeju'],
    NRT:['도쿄','동경','나리타','tokyo','narita'], HND:['도쿄','동경','하네다','tokyo','haneda'], KIX:['오사카','간사이','osaka','kansai'],
    FUK:['후쿠오카','후쿠오까','fukuoka'], CTS:['삿포로','신치토세','홋카이도','sapporo','hokkaido'], NGO:['나고야','주부','chubu','nagoya'],
    HAN:['하노이','노이바이','hanoi'], SGN:['호치민','호찌민','사이공','tan son nhat','ho chi minh','saigon'], DAD:['다낭','da nang'],
    CXR:['나트랑','냐짱','냐쨩','냐짱공항','깜란','깜라인','캄란','캄라인','cam ranh','nha trang'], PQC:['푸꾸옥','푸쿽','phu quoc'],
    BKK:['방콕','수완나품','수완나폼','수안나품','수완나폼','쑤완나품','bangkok','suvarnabhumi'], DMK:['방콕','돈므앙','돈무앙','돈므엉','don mueang','bangkok'],
    HKT:['푸켓','푸껫','phuket'], CNX:['치앙마이','chiang mai'],
    TPE:['타이베이','대만','타오위안','taipei','taoyuan'], HKG:['홍콩','hong kong'], SIN:['싱가포르','창이','singapore','changi'],
    KUL:['쿠알라룸푸르','쿠알라','kuala lumpur','klia'], CGK:['자카르타','수카르노','jakarta'], DPS:['발리','덴파사르','응우라라이','bali','denpasar'],
    MNL:['마닐라','니노이','manila'], PEK:['베이징','북경','서우두','beijing'], PKX:['베이징','북경','다싱','beijing','daxing'],
    PVG:['상하이','상해','푸둥','shanghai','pudong'], SHA:['상하이','상해','훙차오','홍차오','shanghai','hongqiao'], CAN:['광저우','광주','guangzhou','canton'],
    DXB:['두바이','dubai'], DOH:['도하','하마드','doha','qatar','카타르'], AUH:['아부다비','자예드','abu dhabi'], DEL:['델리','뉴델리','delhi'], BOM:['뭄바이','봄베이','mumbai'], BLR:['벵갈루루','방갈로르','bangalore','bengaluru'],
    FRA:['프랑크푸르트','frankfurt'], MUC:['뮌헨','munich'], BER:['베를린','berlin'], DUS:['뒤셀도르프','뒤셀돌프','dusseldorf'],
    CDG:['파리','샤를드골','샤를 드골','파리공항','paris'], ORY:['파리','오를리','paris','orly'], NCE:['니스','nice'],
    LHR:['런던','히드로','히드로공항','london','heathrow'], LGW:['런던','개트윅','가트윅','london','gatwick'], MAN:['맨체스터','manchester'],
    AMS:['암스테르담','스키폴','amsterdam','schiphol'], ZRH:['취리히','zurich'], GVA:['제네바','geneva'], VIE:['비엔나','빈','오스트리아','vienna','wien'],
    FCO:['로마','피우미치노','rome','fiumicino'], MXP:['밀라노','말펜사','milan','malpensa'], VCE:['베네치아','베니스','venice'],
    MAD:['마드리드','바라하스','madrid'], BCN:['바르셀로나','엘프라트','barcelona'], LIS:['리스본','리스봉','lisbon'],
    IST:['이스탄불','istanbul'], SAW:['이스탄불','사비하','istanbul','sabiha'], AYT:['안탈리아','antalya'], ATH:['아테네','athens'],
    PRG:['프라하','prague'], BUD:['부다페스트','budapest'], WAW:['바르샤바','warsaw','warszawa'], CPH:['코펜하겐','copenhagen'], ARN:['스톡홀름','stockholm'], OSL:['오슬로','oslo'], HEL:['헬싱키','helsinki'], SVO:['모스크바','셰레메티예보','moscow'],
    LAS:['라스베이거스','라스베가스','las vegas'], MIA:['마이애미','miami'], TPA:['탬파','tampa'], BNA:['내슈빌','nashville'],
    LAX:['로스앤젤레스','엘에이','los angeles'], GPT:['걸프포트','gulfport'], JFK:['뉴욕','케네디','new york','jfk'], EWR:['뉴욕','뉴어크','뉴저지','new york','newark'],
    ORD:['시카고','오헤어','chicago','ohare'], ATL:['애틀랜타','애틀란타','atlanta'], SFO:['샌프란시스코','샌프란','san francisco'], SEA:['시애틀','seattle'], DEN:['덴버','denver'],
    DFW:['댈러스','달라스','포트워스','dallas'], IAH:['휴스턴','houston'], IAD:['워싱턴','덜레스','washington','dulles'], BOS:['보스턴','boston'], HNL:['호놀룰루','하와이','honolulu','hawaii'],
    SLC:['솔트레이크','salt lake'], DTW:['디트로이트','detroit'], MSP:['미니애폴리스','minneapolis'], YYZ:['토론토','toronto'], YVR:['밴쿠버','vancouver'], YUL:['몬트리올','montreal'],
    MEX:['멕시코시티','멕시코','mexico city'], CUN:['칸쿤','cancun'], GRU:['상파울루','상파울로','sao paulo'], EZE:['부에노스아이레스','부에노스','buenos aires'], SCL:['산티아고','santiago'], BOG:['보고타','bogota'], LIM:['리마','lima'],
    GUM:['괌','guam'], SPN:['사이판','saipan'], SYD:['시드니','sydney'], MEL:['멜버른','멜번','melbourne'], BNE:['브리즈번','brisbane'], PER:['퍼스','perth'], CNS:['케언스','cairns'], OOL:['골드코스트','gold coast'],
    AKL:['오클랜드','auckland'], CHC:['크라이스트처치','christchurch'], ZQN:['퀸스타운','queenstown'], NAN:['나디','피지','nadi','fiji'], PPT:['타히티','파아','tahiti'], ROR:['팔라우','palau'],
    CAI:['카이로','cairo'], ADD:['아디스아바바','에티오피아','addis ababa'], JNB:['요하네스버그','johannesburg'], CPT:['케이프타운','cape town'], CMN:['카사블랑카','모로코','casablanca'],
    /* 목록에 아직 없는 공항 — 별칭만 맞아도 '검색 결과 없음' 대신 제보 버튼을 쓰게 한다 */
    CEB:['세부','막탄','cebu','mactan'], MPH:['보라카이','칼리보','boracay','kalibo'], KLO:['보라카이','카티클란','kalibo','caticlan']
  };
  function normQ(v) {
    return String(v == null ? '' : v).toLowerCase()
      .replace(/[\s\-_.'’()\u00b7,/]/g, '')
      .replace(/폼/g, '품').replace(/껫/g, '켓').replace(/찌/g, '치').replace(/빠/g, '파');
  }
  function hayOf(a) {
    var al = ALIASES[a.iata] || [];
    return normQ([a.iata, a.name_ko, a.name_en, a.country_ko, a.country_code, a.region, a.locations_ko || '', a.e_cig_note_ko || ''].concat(al).join(' '));
  }
  function matchAirport(a, q) {
    if (!q) return true;
    var raw = String(q || '').trim(); if (!raw) return true;
    var h = hayOf(a);
    var nq = normQ(raw);
    if (nq && h.indexOf(nq) >= 0) return true;
    var toks = raw.split(/\s+/).map(normQ).filter(function (x) { return !!x; });
    if (toks.length > 1) {
      var all = true;
      for (var i = 0; i < toks.length; i++) { if (h.indexOf(toks[i]) < 0) { all = false; break; } }
      if (all) return true;
    }
    return false;
  }
  function bestMatch(q) {
    var raw = String(q || '').trim(); if (!raw) return null;
    var d = data(); var arr = d.airports || [];
    var exact = null;
    for (var i = 0; i < arr.length; i++) { if (arr[i] && String(arr[i].iata || '').toUpperCase() === raw.toUpperCase()) { exact = arr[i]; break; } }
    if (exact) return exact;
    for (var j = 0; j < arr.length; j++) { if (arr[j] && matchAirport(arr[j], raw)) return arr[j]; }
    return null;
  }

  function regionHtml(grp, rg) {
    var h = '', any = false;
    for (var cc in grp) {
      if (!Object.prototype.hasOwnProperty.call(grp, cc)) continue;
      var list = grp[cc]; if (!list || !list.length) continue;
      any = true;
      var meta = countryMeta(list), key = rg + '|' + cc, open = !!OPEN_CC[key];
      var body = '';
      for (var i = 0; i < list.length; i++) body += airportHtml(list[i]);
      h += '<div class="v374SmCountry' + (open ? ' open' : '') + '" data-v374-country-wrap="' + esc(cc) + '">' +
        '<button type="button" class="v374SmCTop" data-v374-country="' + esc(cc) + '" data-v374-rg="' + esc(rg) + '" aria-expanded="' + (open ? 'true' : 'false') + '">' +
        '<span class="v374SmFlag">' + esc(meta.flag) + '</span><span>' + esc(meta.name) + '</span><span class="v374SmCnt">' + list.length + '</span><span class="v374SmArr">▸</span></button>' +
        '<div class="v374SmCBody"' + (open ? '' : ' hidden') + '>' + body + '</div></div>';
    }
    return any ? h : '<div id="v374SmEmpty">' + esc(tr('noMatch')) + '<div class="v374SmRepWrap"><button type="button" class="v374SmReport" data-v374-report="">' + esc(tr('reportBtn')) + '</button></div></div>';
  }
  function matchesHtml(q) {
    var h = '';
    var d = data();
    var arrs = [{ region: 'asia' }, { region: 'europe' }, { region: 'americas' }, { region: 'oceania' }, { region: 'africa', bonus: true }];
    for (var t = 0; t < arrs.length; t++) {
      var rg = arrs[t].region;
      var list = (d.airports || []).filter(function (a) { return a && a.region === rg && matchAirport(a, q); });
      if (!list.length) continue;
      /* 국가별로 묶음 */
      var by = {};
      for (var i = 0; i < list.length; i++) { var cc = String(list[i].country_code || 'XX'); (by[cc] = by[cc] || []).push(list[i]); }
      for (var c in by) {
        if (!Object.prototype.hasOwnProperty.call(by, c)) continue;
        var gl = by[c], meta = countryMeta(gl);
        var body = ''; for (var j = 0; j < gl.length; j++) body += airportHtml(gl[j]);
        h += '<div class="v374SmCountry open" data-v374-country-wrap="' + esc(c) + '" data-v374-region-of="' + esc(rg) + '">' +
          '<button type="button" class="v374SmCTop" data-v374-country="' + esc(c) + '" data-v374-rg="' + esc(rg) + '" aria-expanded="true">' +
          '<span class="v374SmFlag">' + esc(meta.flag) + '</span><span>' + esc(meta.name) + '</span>' +
          (rg === 'africa' ? '<span class="v374SmTag bonus" style="margin-left:6px">' + esc(tr('regionAf')) + '</span>' : '') +
          '<span class="v374SmCnt">' + gl.length + '</span><span class="v374SmArr">▸</span></button>' +
          '<div class="v374SmCBody">' + body + '</div></div>';
      }
    }
    return h || ('<div id="v374SmEmpty">' + esc(tr('noMatch')) + '<div class="v374SmRepWrap"><button type="button" class="v374SmReport" data-v374-report="">' + esc(tr('reportBtn')) + '</button></div></div>');
  }
  function countMatches(rg, q) {
    var arr = africaList(); if (rg !== 'africa') { var d = data(); arr = (d.airports || []); }
    var n = 0; for (var i = 0; i < arr.length; i++) if (arr[i] && arr[i].region === rg && matchAirport(arr[i], q)) n++;
    return n;
  }
  function tabsHtml() {
    var q = String(QUERY || '').trim().toLowerCase();
    var h = '';
    for (var r = 0; r < REGIONS.length; r++) {
      var rg = REGIONS[r];
      var cls = (OPEN_REGION === rg) ? 'on' : '';
      h += '<button type="button" role="tab" data-v374-region="' + rg + '" aria-selected="' + ((OPEN_REGION === rg) ? 'true' : 'false') + '" class="' + cls + '">' + esc(tr(REGION_LABEL[rg])) + '</button>';
    }
    void q;
    return h;
  }
  var REGION_LABEL = { asia: 'regionAsia', europe: 'regionEu', americas: 'regionAm', oceania: 'regionOc' };

  function bodyHtml() {
    var q = String(QUERY || '').trim().toLowerCase();
    if (q) return matchesHtml(q);
    if (!OPEN_REGION) return '';
    var G = groups();
    return regionHtml(G[OPEN_REGION], OPEN_REGION);
  }
  function paint(sc) {
    try {
      var host = sc.querySelector('#v374SmWrap'); if (!host) return false;
      var h = '<div id="v374SmTabs" role="tablist" aria-label="smoking regions">' + tabsHtml() + '</div><div id="v374SmBody">' + bodyHtml() + '</div>';
      host.innerHTML = h;
      return true;
    } catch (e) { return false; }
  }
  function repaintBody(sc) {
    try {
      var host = sc.querySelector('#v374SmWrap'); if (!host) return false;
      var b = host.querySelector('#v374SmBody'); if (b) b.innerHTML = bodyHtml();
      var tabs = host.querySelectorAll('#v374SmTabs [data-v374-region]');
      for (var i = 0; i < tabs.length; i++) {
        var rg = tabs[i].getAttribute('data-v374-region');
        var on = (OPEN_REGION === rg) || (!!String(QUERY || '').trim() && countMatches(rg, String(QUERY).trim().toLowerCase()) > 0);
        try { tabs[i].classList.toggle('on', !!on); tabs[i].setAttribute('aria-selected', (OPEN_REGION === rg) ? 'true' : 'false'); } catch (e1) { }
      }
      return true;
    } catch (e) { return false; }
  }

  /* ---------- v379 ⑪: 위치 제보 (로컬 큐 + /community/report 최선 시도) ---------- */
  var LS_REPORTS = 'jb379_airport_reports_v1';
  var repT = 0;
  function toast(msg) {
    try {
      var e = el('v374Toast');
      if (!e) { e = document.createElement('div'); e.id = 'v374Toast'; e.setAttribute('role', 'status'); document.body.appendChild(e); }
      e.textContent = String(msg || ''); e.classList.add('on');
      try { clearTimeout(repT); } catch (e0) { }
      repT = setTimeout(function () { try { e.classList.remove('on'); } catch (e1) { } }, 2200);
    } catch (e2) { }
  }
  function reports() {
    try { var a = JSON.parse(localStorage.getItem(LS_REPORTS) || '[]'); return Array.isArray(a) ? a : []; } catch (e) { return []; }
  }
  function saveReports(list) { try { localStorage.setItem(LS_REPORTS, JSON.stringify((list || []).slice(-200))); } catch (e) { } }
  function reportState() { return { open: !!(el('v374RepModal') && !el('v374RepModal').hidden), status: repStatus, airport: repAirport, desc: repDesc, note: repNote }; }
  var repStatus = 'yes', repAirport = '', repDesc = '', repNote = '', repIata = '';
  function injectReportCss() { injectCss(); }
  function openReport(iata, q) {
    try {
      injectReportCss();
      var m = el('v374RepModal');
      if (!m) {
        m = document.createElement('div'); m.id = 'v374RepModal'; m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'true');
        m.innerHTML = '<div class="v374rmCard"><h3 class="v374rmTtl"></h3>' +
          '<label for="v374RepAir"></label><input id="v374RepAir" type="text" maxlength="60" autocomplete="off">' +
          '<label></label><div class="v374rmSt" id="v374RepSt">' +
          '<button type="button" data-v374-repst="yes"></button><button type="button" data-v374-repst="closed"></button><button type="button" data-v374-repst="moved"></button></div>' +
          '<label for="v374RepDesc"></label><input id="v374RepDesc" type="text" maxlength="100" autocomplete="off">' +
          '<label for="v374RepNote"></label><textarea id="v374RepNote" rows="2" maxlength="200"></textarea>' +
          '<div class="v374rmBtns"><button type="button" class="v374rmCancel"></button><button type="button" class="pri v374rmOk"></button></div></div>';
        document.body.appendChild(m);
        var stWrap = m.querySelector('#v374RepSt');
        stWrap.addEventListener('click', function (ev) {
          var b = ev && ev.target && ev.target.closest ? ev.target.closest('[data-v374-repst]') : null; if (!b) return;
          repStatus = String(b.getAttribute('data-v374-repst') || 'yes'); paintReport();
        });
        m.querySelector('.v374rmCancel').addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { } closeReport(); });
        m.querySelector('.v374rmOk').addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { } submitReport(); });
        m.addEventListener('click', function (ev) { if (ev && ev.target === m) closeReport(); });
      }
      var matched = iata ? bestMatch(iata) : bestMatch(q);
      repIata = iata ? String(iata) : (matched ? String(matched.iata || '') : '');
      repAirport = matched ? String(matched.name_ko || matched.iata || '') : String(q || '');
      repDesc = ''; repNote = ''; repStatus = iata ? 'yes' : 'yes';
      m.querySelector('.v374rmTtl').textContent = tr('reportTitle');
      m.querySelector('label[for="v374RepAir"]').textContent = tr('rAirport');
      m.querySelector('#v374RepAir').value = repAirport;
      var labs = m.querySelectorAll('label'); if (labs && labs[1]) labs[1].textContent = tr('rStatus');
      if (labs && labs[2]) labs[2].textContent = tr('rDesc');
      if (labs && labs[3]) labs[3].textContent = tr('rNote');
      var btns = m.querySelectorAll('#v374RepSt [data-v374-repst]');
      var keys = { yes: 'rYes', closed: 'rClosed', moved: 'rMoved' };
      for (var i = 0; i < btns.length; i++) { var k = btns[i].getAttribute('data-v374-repst'); btns[i].textContent = tr(keys[k] || 'rYes'); }
      m.querySelector('#v374RepDesc').value = ''; m.querySelector('#v374RepNote').value = '';
      m.querySelector('.v374rmCancel').textContent = tr('rCancel');
      m.querySelector('.v374rmOk').textContent = tr('rSubmit');
      paintReport();
      m.hidden = false;
      return true;
    } catch (e) { return false; }
  }
  function paintReport() {
    try {
      var m = el('v374RepModal'); if (!m) return;
      var btns = m.querySelectorAll('#v374RepSt [data-v374-repst]');
      for (var i = 0; i < btns.length; i++) btns[i].classList.toggle('on', btns[i].getAttribute('data-v374-repst') === repStatus);
    } catch (e) { }
  }
  function closeReport() { try { var m = el('v374RepModal'); if (m) m.hidden = true; } catch (e) { } return true; }
  function submitReport() {
    try {
      var m = el('v374RepModal'); if (!m) return false;
      var air = String((m.querySelector('#v374RepAir') || {}).value || '').trim();
      var desc = String((m.querySelector('#v374RepDesc') || {}).value || '').trim();
      var note = String((m.querySelector('#v374RepNote') || {}).value || '').trim();
      if (!air || !desc) { toast(tr('rNeed')); return false; }
      repAirport = air; repDesc = desc; repNote = note;
      var entry = { at: Date.now(), iata: repIata, airport: air, status: repStatus, desc: desc, note: note, q: QUERY || '' };
      var list = reports(); list.push(entry); saveReports(list);
      closeReport();
      toast(tr('rDone'));
      /* 최선 시도: 워커 /community/report 로도 보낸다 (없거나 실패해도 로컬 큐에 남는다) */
      try {
        var base = String(window.JB_CH3_API_BASE || 'https://june-bee-ai.junseongwon544.workers.dev/ch3');
        var comm = base.replace(/\/ch3\/?$/, '') + '/community/report';
        var hdr = { 'Content-Type': 'application/json' };
        try { if (typeof window.jb283WorkerHeaders === 'function') hdr = window.jb283WorkerHeaders(comm, hdr); } catch (eH) { }
        if (typeof fetch === 'function') {
          fetch(comm, { method: 'POST', headers: hdr, body: JSON.stringify({ kind: 'airport_smoking', iata: entry.iata, airport: entry.airport, status: entry.status, desc: entry.desc, note: entry.note }) }).catch(function () { });
        }
      } catch (eP) { }
      return true;
    } catch (e) { return false; }
  }
  /* AI 최신 안내 — 검색어가 검증 공항과 이어지면 그 카드 내용을 문맥으로 넣어 모순된 답을 막는다 */
  function askAi(sc) {
    try {
      var q = sc.querySelector('#v215SmokeQ'); var v = q ? String(q.value || '').trim() : '';
      var ans = sc.querySelector('#v215SmokeAiAns');
      var jb = window.jb215;
      if (!v) { try { if (jb && typeof jb.t === 'function') toast(jb.t('smokePh')); } catch (e0) { } return false; }
      var matched = bestMatch(v);
      var question = '';
      try { question = (jb && typeof jb.t === 'function') ? String(jb.t('smokeAskAi', { a: v }) || '') : ''; } catch (e1) { }
      if (!question) question = v + ' airport smoking area latest info';
      if (matched) {
        var loc = String(matched.locations_ko || '');
        var ctx = tr('ctxPrefix', { d: String(matched.verified_at || '2026-12') }) + matched.iata + ' ' + (matched.name_ko || '') + ' — ' + String((statusLabel(matched) && (statusLabel(matched).ko || statusLabel(matched))) || matched.status || '') + ' · ' + loc + '\n' + tr('ctxAsk');
        question = question + '\n' + ctx;
      }
      if (jb && typeof jb.aiAsk === 'function') { jb.aiAsk(question, ans); return true; }
      return false;
    } catch (e) { return false; }
  }

  /* ---------- 이벤트 ---------- */
  function wire(sc) {
    if (sc.__v374smWire) return; sc.__v374smWire = true;
    sc.addEventListener('click', function (ev) {
      try {
        if (currentTool() !== 'smoke') return;
        var tg = ev && ev.target;
        var rb = tg && tg.closest ? tg.closest('#v374SmTabs [data-v374-region]') : null;
        if (rb) {
          ev.preventDefault(); ev.stopPropagation();
          var rg = rb.getAttribute('data-v374-region');
          if (OPEN_REGION === rg && !QUERY) { OPEN_REGION = ''; } else { OPEN_REGION = rg; }
          OPEN_CC = {}; QUERY = '';
          var q0 = sc.querySelector('#v215SmokeQ'); if (q0) { try { q0.value = ''; } catch (eQ) { } }
          paint(sc);
          return;
        }
        var cb = tg && tg.closest ? tg.closest('.v374SmCTop[data-v374-country]') : null;
        if (cb) {
          ev.preventDefault(); ev.stopPropagation();
          var cc = cb.getAttribute('data-v374-country'), rg2 = cb.getAttribute('data-v374-rg') || OPEN_REGION || 'asia';
          var key = rg2 + '|' + cc;
          var wrap = cb.parentNode;
          var wasOpen = wrap.classList.contains('open');
          OPEN_CC[key] = !wasOpen;
          try { wrap.classList.toggle('open', !!OPEN_CC[key]); } catch (e0) { }
          var bd = wrap.querySelector('.v374SmCBody'); if (bd) bd.hidden = !OPEN_CC[key];
          cb.setAttribute('aria-expanded', OPEN_CC[key] ? 'true' : 'false');
          return;
        }
        var rb2 = tg && tg.closest ? tg.closest('[data-v374-report]') : null;
        if (rb2) {
          ev.preventDefault(); ev.stopPropagation();
          var iata = String(rb2.getAttribute('data-v374-report') || '');
          var qq = sc.querySelector('#v215SmokeQ'); var qv = qq ? String(qq.value || '').trim() : '';
          openReport(iata, qv);
          return;
        }
        var aiBtn = tg && tg.closest ? tg.closest('[data-v215-act="smokeAi"]') : null;
        if (aiBtn) {
          ev.preventDefault(); ev.stopPropagation();
          askAi(sc);
          return;
        }
        var ob = tg && tg.closest ? tg.closest('[data-v374-official]') : null;
        if (ob) {
          ev.preventDefault(); ev.stopPropagation();
          var u = ob.getAttribute('data-v374-official');
          if (u) openUrl(u);
          return;
        }
      } catch (e) { }
    }, true);
    sc.addEventListener('input', function (ev) {
      try {
        var tg = ev && ev.target;
        if (!tg || tg.id !== 'v215SmokeQ') return;
        QUERY = String(tg.value || '');
        repaintBody(sc);
      } catch (e2) { }
    }, false);
  }
  function openUrl(u) {
    try { if (window.AndroidNative && typeof window.AndroidNative.openExternalUrl === 'function' && window.AndroidNative.openExternalUrl(u)) return true; } catch (e0) { }
    try { window.open(u, '_blank'); return true; } catch (e1) { }
    try { location.href = u; return true; } catch (e2) { }
    return false;
  }
  function currentTool() {
    try { return (window.jb215 && typeof window.jb215.toolCur === 'function') ? String(window.jb215.toolCur() || '') : ''; } catch (e) { return ''; }
  }

  /* ---------- smoke 도구 열림 → 4지역 2단 아코디언으로 교체 ---------- */
  function decorate() {
    try {
      if (currentTool() !== 'smoke') return false;
      var sc = el('v215ToolScroll'); if (!sc) return false;
      if (!window.V374_AIRPORTS_DATA) return false;
      injectCss();
      wire(sc);
      if (!sc.querySelector('#v374SmWrap')) {
        var olds = sc.querySelectorAll('details.v215acc');
        var wrap = document.createElement('div'); wrap.id = 'v374SmWrap';
        if (olds && olds.length && olds[0].parentNode) olds[0].parentNode.insertBefore(wrap, olds[0]);
        else sc.appendChild(wrap);
        for (var i = 0; i < olds.length; i++) { try { if (olds[i].parentNode) olds[i].parentNode.removeChild(olds[i]); } catch (e0) { } }
        /* 기존 안내문(‘목록이 없을 수 있어요’)은 새 데이터에 맞게 숨김 */
        try {
          var subs = sc.querySelectorAll(':scope > p.v215sub');
          for (var s = 0; s < subs.length; s++) { if (/목록|없을/.test(String(subs[s].textContent || ''))) subs[s].hidden = true; }
        } catch (eS) { }
        sc.setAttribute('data-v374-smoke', '1');
        var q0 = sc.querySelector('#v215SmokeQ');
        if (q0) {
          QUERY = String(q0.value || '');
          try { q0.setAttribute('placeholder', tr('searchHint')); } catch (eP) { }
        }
        paint(sc);
        sc.setAttribute('data-v374-sig', lang());
        return true;
      }
      if (sc.getAttribute('data-v374-sig') !== lang()) {
        sc.setAttribute('data-v374-sig', lang());
        paint(sc);
      }
      return true;
    } catch (e) { return false; }
  }

  /* ---------- 외부/테스트 API ---------- */
  function region(rg) {
    OPEN_REGION = (REGIONS.indexOf(rg) >= 0) ? rg : ''; OPEN_CC = {}; QUERY = '';
    var sc = el('v215ToolScroll'); if (sc && sc.querySelector('#v374SmWrap')) paint(sc);
    return OPEN_REGION;
  }
  function toggleCountry(cc, rg) {
    rg = rg || OPEN_REGION || 'asia';
    var key = rg + '|' + cc; OPEN_CC[key] = !OPEN_CC[key];
    var sc = el('v215ToolScroll');
    if (sc && sc.querySelector('#v374SmWrap')) repaintBody(sc);
    return !!OPEN_CC[key];
  }
  function search(q) {
    QUERY = String(q == null ? '' : q);
    var sc = el('v215ToolScroll');
    var inp = sc ? sc.querySelector('#v215SmokeQ') : null;
    if (inp && inp.value !== QUERY) { try { inp.value = QUERY; } catch (e0) { } }
    if (sc && sc.querySelector('#v374SmWrap')) repaintBody(sc);
    return QUERY;
  }
  function expandAll() {
    var sc = el('v215ToolScroll');
    var n = 0;
    if (sc && sc.querySelector('#v374SmWrap')) {
      var wraps = sc.querySelectorAll('.v374SmCountry');
      for (var i = 0; i < wraps.length; i++) {
        wraps[i].classList.add('open'); n++;
        var b = wraps[i].querySelector('.v374SmCBody'); if (b) b.hidden = false;
        var cb = wraps[i].querySelector('.v374SmCTop'); if (cb) { cb.setAttribute('aria-expanded', 'true'); OPEN_CC[String(cb.getAttribute('data-v374-rg') || 'asia') + '|' + cb.getAttribute('data-v374-country')] = true; }
      }
    }
    return n;
  }
  function collapseAll() {
    OPEN_REGION = ''; OPEN_CC = {}; QUERY = '';
    var sc = el('v215ToolScroll'); if (sc && sc.querySelector('#v374SmWrap')) paint(sc);
    return true;
  }
  function swipeRegion(dir) {
    var q = String(QUERY || '').trim();
    if (q) { search(''); }
    var i = REGIONS.indexOf(OPEN_REGION);
    if (i < 0) i = (dir === 'left') ? -1 : REGIONS.length;
    var n = i + ((dir === 'left') ? 1 : -1);
    if (n < 0 || n >= REGIONS.length) return false;
    region(REGIONS[n]);
    return true;
  }

  window.jb374Airports = {
    version: VERSION, T: T, REGIONS: REGIONS, STATUS_KEYS: STATUS_KEYS,
    get DATA() { return data(); },
    groups: groups, all: allMain, bonusAfrica: bonusAfrica, statusLabel: statusLabel, BKK_MEMO: BKK_MEMO,
    decorate: decorate, region: region, toggleCountry: toggleCountry, search: search,
    expandAll: expandAll, collapseAll: collapseAll, swipeRegion: swipeRegion,
    state: function () { return { region: OPEN_REGION, cc: OPEN_CC, q: QUERY }; },
    /* v379 ⑪: 별칭·표기 변형 검색 + 위치 제보 + AI 문맥 */
    ALIASES: ALIASES, normQ: normQ, matchAirport: matchAirport, bestMatch: bestMatch,
    askQuestion: function (q) {
      var m = bestMatch(q); if (!m) return '';
      var sl = statusLabel(m); var stt = (sl && typeof sl === 'object') ? (sl.ko || '') : String(sl || m.status || '');
      return tr('ctxPrefix', { d: String(m.verified_at || '2026-12') }) + m.iata + ' ' + (m.name_ko || '') + ' — ' + stt + ' · ' + String(m.locations_ko || '') + '\n' + tr('ctxAsk');
    },
    openReport: openReport, closeReport: closeReport, submitReport: submitReport, reports: reports, LS_REPORTS: LS_REPORTS,
    reportState: reportState,
    setReportFields: function (air, status, desc, note) {
      repAirport = String(air || ''); repStatus = String(status || 'yes'); repDesc = String(desc || ''); repNote = String(note || '');
      try { var m = el('v374RepModal'); if (m) { m.querySelector('#v374RepAir').value = repAirport; m.querySelector('#v374RepDesc').value = repDesc; m.querySelector('#v374RepNote').value = repNote; paintReport(); } } catch (e) { }
      return true;
    },
    toast: toast
  };
})();
