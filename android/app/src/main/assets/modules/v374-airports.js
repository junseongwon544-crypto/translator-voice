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
    regionAsia: { ko: '🌏 아시아', en: '🌏 Asia', ja: '🌏 アジア', zh: '🌏 亚洲', th: '🌏 เอเชีย', vi: '🌏 Châu Á', es: '🌏 Asia' },
    regionEu: { ko: '🇪🇺 유럽', en: '🇪🇺 Europe', ja: '🇪🇺 ヨーロッパ', zh: '🇪🇺 欧洲', th: '🇪🇺 ยุโรป', vi: '🇪🇺 Châu Âu', es: '🇪🇺 Europa' },
    regionAm: { ko: '🇺🇸 미주', en: '🇺🇸 Americas', ja: '🇺🇸 米州', zh: '🇺🇸 美洲', th: '🇺🇸 อเมริกา', vi: '🇺🇸 Châu Mỹ', es: '🇺🇸 América' },
    regionOc: { ko: '🦘 오세아니아', en: '🦘 Oceania', ja: '🦘 オセアニア', zh: '🦘 大洋洲', th: '🦘 โอเชียเนีย', vi: '🦘 Châu Đại Dương', es: '🦘 Oceanía' },
    regionAf: { ko: '🌍 아프리카 (보너스)', en: '🌍 Africa (bonus)', ja: '🌍 アフリカ (ボーナス)', zh: '🌍 非洲 (附加)', th: '🌍 แอฟริกา (โบนัส)', vi: '🌍 Châu Phi (thưởng)', es: '🌍 África (extra)' },
    st_airside_indoor: { ko: '실내 흡연실', en: 'Indoor smoking room', ja: '屋内喫煙室', zh: '室内吸烟室', th: 'ห้องสูบบุหรี่ในอาคาร', vi: 'Phòng hút thuốc trong nhà', es: 'Sala interior' },
    st_airside_outdoor: { ko: '야외 테라스', en: 'Outdoor terrace', ja: '屋外テラス', zh: '室外露台', th: 'ระเบียงกลางแจ้ง', vi: 'Sân thượng ngoài trời', es: 'Terraza exterior' },
    st_paid_lounge_only: { ko: '유료 라운지만', en: 'Paid lounge only', ja: '有料ラウンジのみ', zh: '仅付费休息室', th: 'เฉพาะเลานจ์เสียเงิน', vi: 'Chỉ lounge trả phí', es: 'Solo sala de pago' },
    st_landside_only: { ko: '보안검색 후 없음 (재검색 필수)', en: 'None after security (re-clear required)', ja: '保安検査後なし (再検査必要)', zh: '安检后无 (需重新安检)', th: 'ไม่มีหลังด่าน (ต้องตรวจใหม่)', vi: 'Không có sau an ninh (phải kiểm tra lại)', es: 'Nada tras seguridad (re-control)' },
    st_unconfirmed: { ko: '미확인', en: 'Unconfirmed', ja: '未確認', zh: '未确认', th: 'ยังไม่ยืนยัน', vi: 'Chưa xác nhận', es: 'Sin confirmar' },
    reSec: { ko: '재보안검색 필요', en: 'Re-security required', ja: '再保安検査が必要', zh: '需重新安检', th: 'ต้องตรวจความปลอดภัยใหม่', vi: 'Cần kiểm tra an ninh lại', es: 'Requiere nuevo control' },
    asOf: { ko: '기준일 {d}', en: 'As of {d}', ja: '基準日 {d}', zh: '基准日 {d}', th: 'ข้อมูล ณ {d}', vi: 'Tính đến {d}', es: 'A {d}' },
    off: { ko: '공식', en: 'Official', ja: '公式', zh: '官方', th: 'ทางการ', vi: 'Chính thức', es: 'Oficial' },
    mixed: { ko: '공식+제보', en: 'Official+reports', ja: '公式+報告', zh: '官方+报告', th: 'ทางการ+รายงาน', vi: 'Chính thức+BC', es: 'Oficial+reportes' },
    comm: { ko: '여행자 제보', en: 'Traveler reports', ja: '旅行者報告', zh: '旅客报告', th: 'รายงานนักเดินทาง', vi: 'Báo cáo du khách', es: 'Reportes' },
    mapBtn: { ko: '🗺️ 지도', en: '🗺️ Map', ja: '🗺️ 地図', zh: '🗺️ 地图', th: '🗺️ แผนที่', vi: '🗺️ Bản đồ', es: '🗺️ Mapa' },
    srcBtn: { ko: '출처 ↗', en: 'Source ↗', ja: '出典 ↗', zh: '来源 ↗', th: 'ที่มา ↗', vi: 'Nguồn ↗', es: 'Fuente ↗' },
    eCig: { ko: '전자담배', en: 'E-cig', ja: '電子タバコ', zh: '电子烟', th: 'บุหรี่ไฟฟ้า', vi: 'Thuốc lá điện tử', es: 'Vape' },
    airYes: { ko: '출국심사 후 가능', en: 'Airside available', ja: '出国審査後可利用', zh: '安检后可用', th: 'ใช้ได้หลังด่าน', vi: 'Có sau an ninh', es: 'Disponible airside' },
    airNo: { ko: '출국심사 후 불가', en: 'Not airside', ja: '出国審査後不可', zh: '安检后不可用', th: 'ใช้ไม่ได้หลังด่าน', vi: 'Không có sau an ninh', es: 'No airside' },
    noMatch: { ko: '검색 결과가 없어요', en: 'No matches', ja: '検索結果なし', zh: '没有结果', th: 'ไม่พบผลลัพธ์', vi: 'Không có kết quả', es: 'Sin resultados' },
    searchHint: { ko: '공항명·IATA 코드·국가로 찾기 (예: BKK, FRA, 괌)', en: 'Search airport · IATA · country (e.g. BKK, FRA, Guam)', ja: '空港名・IATA・国名で検索', zh: '按机场·IATA·国家搜索', th: 'ค้นหาสนามบิน · IATA · ประเทศ', vi: 'Tìm sân bay · IATA · quốc gia', es: 'Buscar aeropuerto · IATA · país' },
    count: { ko: '{n}곳', en: '{n} airports', ja: '{n} か所', zh: '{n} 座', th: '{n} แห่ง', vi: '{n} sân bay', es: '{n} aeropuertos' }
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
    if (a && a.iata === 'BKK') return { ko: '미확인 / 공식 1층 야외만', en: 'Unconfirmed / official: 1F outdoor only', ja: '未確認 / 公式は1階屋外のみ', zh: '未确认 / 官方仅1层室外', th: 'ยังไม่ยืนยัน / ทางการมีแค่ชั้น 1 กลางแจ้ง', vi: 'Chưa xác nhận / chính thức chỉ tầng 1 ngoài trời', es: 'Sin confirmar / oficial: solo exterior 1F' }[lang()] || '미확인 / 공식 1층 야외만';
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
        '#v374SmHint{font-size:11.5px;font-weight:800;color:var(--sub,#64748b);margin:2px 2px 8px}';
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
    acts += '</div>';
    return '<div class="v374SmAir" data-v374-air="' + esc(a.iata) + '" data-v374-status="' + esc(a.status) + '" data-v374-cc="' + esc(a.country_code || '') + '">' + body + acts + '</div>';
  }
  function matchAirport(a, q) {
    if (!q) return true;
    var s = [a.iata, a.name_ko, a.name_en, a.country_ko, a.country_code, a.region, statusLabel(a), a.status, a.locations_ko, a.e_cig_note_ko].join(' ').toLowerCase();
    return s.indexOf(q) >= 0;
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
    return any ? h : '<div id="v374SmEmpty">' + esc(tr('noMatch')) + '</div>';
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
    return h || '<div id="v374SmEmpty">' + esc(tr('noMatch')) + '</div>';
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
    state: function () { return { region: OPEN_REGION, cc: OPEN_CC, q: QUERY }; }
  };
})();
