/* =====================================================================
   v393 June bee (1.0.193 / 393) — 74번 묶음 UI 보강
   ---------------------------------------------------------------------
   74-2  안내 버튼 1줄 균등 3버튼 · 국가별 택시 부르기 바텀시트
   74-4  오너 모드 상단 지점 탭 바(가로 스크롤 · [+])
   74-5  내 가게 상세 하단 균등 2버튼([내 가게 관리] | [예약 현황 창])
   74-8  영업 상태 2종(영업 중=초록 / 휴무=회색) · [이날 휴무] 토글 · 휴무 달력 표시
   74-9  시간표 시간 입력 10:00 잘림 수정
   74-10 [예약 N석] 손님 디지털 명함 카드 팝업
   74-11 예약 1:1 대화방 BeeChat 스타일 · 읽음 숫자 1 · 실제 프로필
   · index.html 무증가 — v347-gems v393-loader 가 불러온다 (ES5)
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window !== 'undefined' && window.jb393Booking) return;
  var VERSION = 393;
  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }

  function injectCss() {
    try {
      if (el('v393Css')) return;
      var st = document.createElement('style');
      st.id = 'v393Css';
      st.textContent =
        /* ================= 74-4 오너 모드 상단 지점 탭 바 ================= */
        '.v381Head.v393OwnerHead{gap:6px;align-items:center;padding:2px 0 10px}' +
        '.v393BranchTabs{flex:1;min-width:0;display:flex;align-items:center;gap:6px;overflow-x:auto;white-space:nowrap;scrollbar-width:none;-webkit-overflow-scrolling:touch;padding:2px 2px 3px}' +
        '.v393BranchTabs::-webkit-scrollbar{display:none}' +
        '.v393BranchTab{flex:0 0 auto;min-height:36px;padding:0 12px;border-radius:999px;border:1.5px solid rgba(128,128,128,.35);background:transparent;color:inherit;font-family:inherit;font-size:13px;font-weight:900;white-space:nowrap;cursor:pointer;line-height:1.3}' +
        '.v393BranchTab.on{border-color:#B45309;background:#FFD43B;color:#2B1D00}' +
        'html[data-theme="dark"] .v393BranchTab.on{background:#FFD43B;color:#2B1D00;border-color:#FFD43B}' +
        '.v393BranchAdd{flex:0 0 auto;width:36px;height:36px;padding:0;border-radius:50%;border:1.5px dashed rgba(128,128,128,.55);background:transparent;color:inherit;font-family:inherit;font-size:19px;font-weight:900;line-height:1;cursor:pointer}' +
        /* ================= 74-7 오너 모드 탭 1줄 균등 3버튼 ================= */
        '.v393OwnerTabs{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px!important;flex-wrap:nowrap!important;margin:8px 0!important}' +
        '.v393OwnerTabs .v381Tab{flex:none!important;width:100%;min-width:0;padding:0 4px;font-size:13.5px!important;white-space:nowrap;min-height:44px}' +
        /* ================= 74-8 영업 상태 2종 ================= */
        '.v393BizBadge{display:inline-flex;align-items:center;justify-content:center;padding:2px 9px;border-radius:999px;font-size:11.5px;font-weight:900;white-space:nowrap;border:1px solid;line-height:1.4}' +
        '.v393BizBadge.open{background:#DCFCE7!important;color:#166534!important;border-color:#16A34A!important}' +
        '.v393BizBadge.closed{background:#E5E7EB!important;color:#4B5563!important;border-color:#9CA3AF!important}' +
        'html[data-theme="dark"] .v393BizBadge.open{background:#052e16!important;color:#bbf7d0!important;border-color:#16A34A!important}' +
        'html[data-theme="dark"] .v393BizBadge.closed{background:#374151!important;color:#D1D5DB!important;border-color:#6B7280!important}' +
        '.v393BizSeg{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin:4px 0 6px}' +
        '.v393BizBtn{min-height:44px;border-radius:12px;border:1.5px solid rgba(128,128,128,.35);background:transparent;color:inherit;font-family:inherit;font-size:14.5px;font-weight:900;cursor:pointer}' +
        '.v393BizBtn.open.on{background:#DCFCE7;border-color:#16A34A;color:#166534}' +
        '.v393BizBtn.closed.on{background:#E5E7EB;border-color:#6B7280;color:#374151}' +
        'html[data-theme="dark"] .v393BizBtn.open.on{background:#052e16;color:#bbf7d0;border-color:#16A34A}' +
        'html[data-theme="dark"] .v393BizBtn.closed.on{background:#374151;color:#E5E7EB;border-color:#6B7280}' +
        /* [이날 휴무] 토글 + 달력 휴무 표시 */
        '.v393DateHead{display:flex!important;align-items:center!important;gap:8px;flex-wrap:wrap}' +
        '.v393DayOffToggle{margin-left:auto;display:inline-flex;align-items:center;gap:6px;min-height:36px;padding:0 11px;border-radius:999px;border:1.5px solid rgba(128,128,128,.4);font-size:13px;font-weight:900;cursor:pointer;white-space:nowrap;line-height:1.2}' +
        '.v393DayOffToggle input{width:17px;height:17px;margin:0;accent-color:#6B7280}' +
        '.v393DayOffToggle.on{background:#E5E7EB;border-color:#6B7280;color:#374151}' +
        'html[data-theme="dark"] .v393DayOffToggle.on{background:#374151;color:#F2F4F8;border-color:#9CA3AF}' +
        '.v393OffBanner{border:1.5px solid #9CA3AF;background:#E5E7EB;color:#374151;border-radius:12px;padding:8px 10px;font-size:12.5px;font-weight:800;margin:4px 0 6px;line-height:1.45}' +
        'html[data-theme="dark"] .v393OffBanner{background:#374151;color:#E5E7EB}' +
        '.v381CalDay{display:flex!important;flex-direction:column!important;align-items:center;justify-content:center;min-height:38px;padding:1px 0;line-height:1.05}' +
        '.v393CalNum{display:block;line-height:1.1}' +
        '.v393CalOff{display:block;font-style:normal;font-size:8.5px;font-weight:900;color:#4B5563;line-height:1.1;margin-top:1px}' +
        '.v381CalDay.off{background:#E5E7EB!important;border-color:#9CA3AF!important;color:#4B5563!important}' +
        'html[data-theme="dark"] .v381CalDay.off{background:#374151!important;border-color:#9CA3AF!important;color:#E5E7EB!important}' +
        'html[data-theme="dark"] .v393CalOff{color:#D1D5DB}' +
        /* ================= 74-9 시간표 시간 입력 잘림 수정 ================= */
        '.v381SlotRow input[type="time"].v381SlotTime{width:112px!important;min-width:112px!important;padding:0 8px!important;font-size:13.5px!important;box-sizing:border-box}' +
        '.v381SlotRow input[type="time"].v381SlotTime::-webkit-calendar-picker-indicator{margin-left:0;padding:0;width:16px;height:16px;opacity:.72}' +
        /* [예약 N석] 배지 버튼 */
        '.v393SlotResBtn{margin-left:auto!important;min-height:32px;padding:0 10px;border-radius:999px;border:1.5px solid #F59E0B;background:#FFF7D6;color:#7C4A03;font-family:inherit;font-size:12px!important;font-weight:900;cursor:pointer;white-space:nowrap;line-height:1.2}' +
        '.v393SlotResBtn.empty{background:transparent!important;border-style:dashed;border-color:rgba(128,128,128,.45)!important;color:#6B7280!important}' +
        'html[data-theme="dark"] .v393SlotResBtn{background:#4a3506;color:#fde68a}' +
        /* ================= 74-2 안내 1줄 균등 3버튼 ================= */
        '.v393Guide3{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:8px!important;flex-wrap:nowrap!important}' +
        '.v393Guide3 .v381BtnSm{width:100%!important;min-width:0!important;min-height:46px;margin:0!important;padding:6px 4px!important;font-size:13px!important;line-height:1.3!important;white-space:normal;word-break:keep-all;display:inline-flex!important;align-items:center;justify-content:center;text-align:center}' +
        '.v393GuideRows{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:8px!important}' +
        '.v393GuideRows>*{width:100%!important;min-width:0!important;margin:0!important;min-height:46px;padding:6px 4px!important;font-size:13px!important;line-height:1.3!important;white-space:normal;word-break:keep-all;display:inline-flex;align-items:center;justify-content:center;text-align:center}' +
        /* ================= 74-2 택시 부르기 바텀시트 ================= */
        '.v393TaxiList{display:flex;flex-direction:column;gap:8px;margin:6px 0 8px}' +
        '.v393TaxiOpt{display:flex;flex-direction:column;gap:2px;align-items:flex-start;min-height:56px;padding:10px 13px;border-radius:14px;border:1.5px solid rgba(128,128,128,.35);background:transparent;color:inherit;font-family:inherit;text-align:left;cursor:pointer;width:100%}' +
        '.v393TaxiOpt b{font-size:15.5px;font-weight:900}' +
        '.v393TaxiOpt small{font-size:12px;font-weight:700;color:#6B7280}' +
        'html[data-theme="dark"] .v393TaxiOpt small{color:#AAB3C2}' +
        '.v393TaxiOpt:disabled{opacity:.45;cursor:default}' +
        /* ================= 74-5 내 가게 관리 시트 · 하단 2버튼 ================= */
        '.v393MineCta{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;width:100%}' +
        '.v393MineCtaBar{padding-left:14px;padding-right:14px}' +
        '.v393MineBtn{width:100%;min-height:46px;padding:0 8px;border-radius:13px;border:1.5px solid #b45309;background:linear-gradient(135deg,#FFD43B,#F59E0B);color:#2B1D00;font-family:inherit;font-size:15px;font-weight:900;cursor:pointer;white-space:nowrap;line-height:1.3}' +
        '.v393MineBtn.win{background:#fff;border-color:#D1D5DB;color:#111318}' +
        'html[data-theme="dark"] .v393MineBtn.win{background:#1C2028;border-color:#3B4354;color:#F2F4F8}' +
        '.v393ManageList{display:flex;flex-direction:column;gap:8px;margin:4px 0 6px}' +
        '.v393ManageRow{display:flex;align-items:center;gap:8px;min-height:52px;padding:10px 12px;border-radius:14px;border:1.5px solid rgba(128,128,128,.32);background:transparent;color:inherit;font-family:inherit;text-align:left;cursor:pointer;width:100%}' +
        '.v393ManageRow b{font-size:14px;font-weight:900;white-space:nowrap}' +
        '.v393ManageRow span{flex:1;min-width:0;font-size:13px;font-weight:800;color:#5B6472;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        'html[data-theme="dark"] .v393ManageRow span{color:#AAB3C2}' +
        '.v393ManageRow em{font-style:normal;font-size:11px;font-weight:900;color:#B45309;white-space:nowrap}' +
        '.v393ManageRow.on{border-color:#F59E0B;background:#FFF7D6}' +
        'html[data-theme="dark"] .v393ManageRow.on{background:#4a3506}' +
        /* ================= 74-10 손님 디지털 명함 카드 팝업 ================= */
        '.v393GuestSwipe{display:flex;gap:10px;overflow-x:auto;scroll-snap-type:x mandatory;padding:2px 2px 8px;scrollbar-width:none;-webkit-overflow-scrolling:touch}' +
        '.v393GuestSwipe::-webkit-scrollbar{display:none}' +
        '.v393GuestCard{flex:0 0 100%;scroll-snap-align:center;border:1.5px solid #F59E0B;border-radius:16px;padding:12px 13px;display:flex;flex-direction:column;gap:6px;background:rgba(255,212,59,.08);box-sizing:border-box}' +
        '.v393GuestTop{display:flex;align-items:center;justify-content:space-between;gap:8px}' +
        '.v393GuestIdx{font-size:11.5px;font-weight:900;color:#B45309}' +
        '.v393GuestName{font-size:18px;font-weight:900;line-height:1.3}' +
        '.v393GuestLine{display:flex;gap:8px;font-size:13px;line-height:1.5}' +
        '.v393GuestLine span{flex:0 0 62px;font-weight:800;color:#6B7280}' +
        'html[data-theme="dark"] .v393GuestLine span{color:#AAB3C2}' +
        '.v393GuestLine b{flex:1;min-width:0;font-weight:800;word-break:break-word}' +
        '.v393GuestActs{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin-top:6px}' +
        '.v393GuestActs .v381BtnSm{flex:1 1 auto;min-height:42px;padding:0 10px;font-size:13.5px}' +
        '.v393GuestActsLab{flex:0 0 100%;font-size:12px;font-weight:900;color:#6B7280}' +
        /* ================= 74-8 가게 카드 상단 영업 상태 배지 ================= */
        '.v386Card .v386CardImg{position:relative}' +
        '.v393CardBizBadge{position:absolute;left:8px;top:8px;z-index:2;padding:2px 8px;border-radius:999px;font-size:11px;font-weight:900;line-height:1.4;border:1px solid}' +
        '.v393CardBizBadge.open{background:rgba(220,252,231,.94);color:#166534;border-color:#16A34A}' +
        '.v393CardBizBadge.closed{background:rgba(229,231,235,.94);color:#374151;border-color:#9CA3AF}' +
        'html[data-theme="dark"] .v393CardBizBadge.open{background:rgba(5,46,22,.9);color:#bbf7d0;border-color:#16A34A}' +
        'html[data-theme="dark"] .v393CardBizBadge.closed{background:rgba(55,65,81,.92);color:#E5E7EB;border-color:#9CA3AF}' +
        /* ================= 74-11 예약 1:1 대화방 — 일반 BeeChat 스타일 ================= */
        '#v381RoomModal .v381Sheet.v393RoomSheet{background:#FFFFFF;color:#111318;padding:0;display:flex;flex-direction:column;height:92dvh;max-height:92dvh;overflow:hidden;border-radius:22px 22px 0 0;max-width:460px}' +
        'html[data-theme="dark"] #v381RoomModal .v381Sheet.v393RoomSheet{background:#0C0E12;color:#F2F4F8}' +
        '.v393RoomHead{flex:none;margin:0;padding:10px 12px;background:#fff;border-bottom:1px solid #E1E4EA;display:flex;align-items:center;gap:8px}' +
        'html[data-theme="dark"] .v393RoomHead{background:#16191F;border-bottom-color:#292E39}' +
        '.v393RoomHead .ch3-av{width:38px;height:38px;border-width:1.5px}' +
        '.v393RoomHeadMid{flex:1;min-width:0;display:flex;flex-direction:column;gap:1px}' +
        '.v393RoomHeadMid b{font-size:15.5px;font-weight:900;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;line-height:1.3}' +
        '.v393RoomHeadMid small{font-size:11.5px;font-weight:700;color:#6E7686;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '.v393RoomScroll{flex:1;min-height:0;overflow-y:auto;padding:10px 12px 8px;display:flex;flex-direction:column;gap:8px;background:#FFFFFF}' +
        'html[data-theme="dark"] .v393RoomScroll{background:#0C0E12}' +
        '.v393RoomScroll .v381RoomSummary{margin:0;background:#fff;border:1px solid #E1E4EA;border-radius:16px;padding:10px 12px}' +
        'html[data-theme="dark"] .v393RoomScroll .v381RoomSummary{background:#16191F;border-color:#292E39}' +
        '.v393RoomMsgs{background:transparent!important;border:0!important;border-radius:0!important;padding:0!important;max-height:none!important;overflow:visible!important;display:flex!important;flex-direction:column;gap:8px;margin:0!important}' +
        '.v393RoomMsg{display:flex;align-items:flex-end;gap:6px;max-width:88%;align-self:flex-start}' +
        '.v393RoomMsg.mine{align-self:flex-end;justify-content:flex-end}' +
        '.v393RoomMav{width:30px!important;height:30px!important;align-self:flex-start;margin-top:2px;border-width:1px!important}' +
        '.v393RoomMsgBody{display:flex;flex-direction:column;align-items:flex-start;min-width:0;max-width:100%}' +
        '.v393RoomMsg.mine .v393RoomMsgBody{align-items:flex-end}' +
        '.v393RoomSender{font-size:11px;font-weight:800;color:#6E7686;margin:0 4px 2px}' +
        '.v393RoomBubble{padding:8px 11px;border-radius:16px;border:1.5px solid #DFE2E8;background:#fff;color:#111318;font-size:13.5px;font-weight:500;line-height:1.45;word-break:break-word;white-space:pre-wrap}' +
        '.v393RoomMsg.mine .v393RoomBubble{background:#FFE45C;border-color:#DCC014;color:#171200;font-weight:600}' +
        'html[data-theme="dark"] .v393RoomBubble{background:#212632;border-color:#333A4A;color:#F2F4F8}' +
        'html[data-theme="dark"] .v393RoomMsg.mine .v393RoomBubble{background:#FFD43B;border-color:#C9A300;color:#171200}' +
        '.v393RoomMeta{flex:none;display:flex;flex-direction:column;align-items:flex-start;justify-content:flex-end;gap:2px;padding-bottom:2px}' +
        '.v393RoomMsg.mine .v393RoomMeta{align-items:flex-end}' +
        '.v393RoomTime{font-size:9.5px;color:#8C95A6;font-weight:700;white-space:nowrap}' +
        '.v393RoomUnread{display:inline-flex;align-items:center;justify-content:center;min-width:16px;height:16px;padding:0 4px;border-radius:999px;background:#FFD43B;color:#171200;border:1px solid #DCC014;font-size:9.5px;font-weight:900;line-height:1}' +
        '.v393RoomCardWrap{align-self:stretch;display:flex;flex-direction:column}' +
        '.v393RoomCardWrap .v381CardBox{max-width:88%}' +
        '.v393RoomScroll .v381UserCardMsg{align-self:flex-start;max-width:88%}' +
        '.v393RoomComposer{flex:none;margin:0;padding:7px 8px calc(7px + env(safe-area-inset-bottom,0px));background:#fff;border-top:1px solid #E1E4EA;display:flex;align-items:center;gap:6px}' +
        'html[data-theme="dark"] .v393RoomComposer{background:#16191F;border-top-color:#292E39}' +
        '.v393RoomComposer .v381Input{flex:1;min-height:42px;border-radius:22px;border:1.5px solid #E1E4EA;padding:0 13px;font-size:14px}' +
        '.v393RoomComposer .v381BtnPri{min-height:42px;border-radius:22px;margin:0;border-color:#171200;background:#FFD43B;color:#171200;font-weight:900;padding:0 15px}' +
        'html[data-theme="dark"] .v393RoomComposer .v381Input{background:#1C2028;border-color:#292E39;color:#F2F4F8}' +
        '.v393RoomErr{margin:0 12px 6px}' +
        '.v393RoomRO{margin:0 12px 10px}' +
        '.v393RoomScroll .v381SysMsg{margin:2px auto}' +
        /* ================= v393 추가: 업종(호텔·숙박) · 기타 직접 입력 라벨 ================= */
        '.v393CatLabelFld[hidden],#v393PfCatLabelWrap[hidden]{display:none!important}' +
        '.v393CardCat{font-size:12px;font-weight:800;color:#6B7280;line-height:1.35;margin-top:-1px}' +
        'html[data-theme="dark"] .v393CardCat{color:#AAB3C2}' +
        '.v393PromoCat{display:inline-flex;align-items:center;align-self:flex-start;padding:1px 7px;border-radius:999px;background:#EEF2FF;color:#3730A3;font-size:11px;font-weight:900;line-height:1.5;white-space:nowrap}' +
        '.v393PromoCatD{margin-left:6px}' +
        'html[data-theme="dark"] .v393PromoCat{background:#1E1B4B;color:#C7D2FE}' +
        /* ================= v426 163: 예약 대화방·상세 안내 아이콘 버튼 한 줄 ================= */
        '.v381Row3.v393IconRow{display:flex!important;flex-wrap:nowrap!important;gap:6px!important;margin:5px 0 2px}' +
        '.v381Row3.v393IconRow .v393IcoBtn,.v393Guide3.v393IconRow .v393IcoBtn{flex:1 1 0!important;min-width:0!important;width:auto!important;min-height:40px!important;padding:0!important;font-size:0!important;line-height:1!important;display:flex!important;align-items:center;justify-content:center;white-space:nowrap!important;box-sizing:border-box!important}' +
        '.v393Guide3.v393IconRow{gap:6px!important}' +
        '.v393IcoBtn::before{font-size:18px;line-height:1;font-weight:400}' +
        '.v393IcoBtn[data-v381-act="roomCopyAddr"]::before,.v393IcoBtn[data-v381-bk="copyAddr"]::before{content:"📋"}' +
        '.v393IcoBtn[data-v381-act="roomMap"]::before,.v393IcoBtn[data-v381-bk="mapOpen"]::before{content:"🗺️"}' +
        '.v393IcoBtn[data-v381-act="roomTaxiSheet"]::before,.v393IcoBtn[data-v381-bk="taxiSheet"]::before{content:"🚕"}' +
        'html[data-theme="dark"] .v381Row3.v393IconRow .v393IcoBtn,html[data-theme="dark"] .v393Guide3.v393IconRow .v393IcoBtn{background:rgba(255,255,255,.05)}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  function init() {
    try { injectCss(); } catch (e0) { }
    try { setTimeout(injectCss, 300); } catch (e1) { }
  }

  try {
    if (typeof window !== 'undefined') window.jb393Booking = { version: VERSION, injectCss: injectCss };
    if (typeof document !== 'undefined') {
      if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
      else init();
    }
  } catch (eI) { }
})();
