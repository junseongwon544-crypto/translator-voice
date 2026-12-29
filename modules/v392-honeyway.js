/* =====================================================================
   v392 June bee (1.0.192 / 392) — HoneyWay · 관심 · 홍보 게시판 실서버 · 73번 정렬/폰트/오너 렉
   ---------------------------------------------------------------------
   69번: 예약 탭 브랜드명 HoneyWay (하단 4번째 탭 · 예약 홈 헤더 타이틀) · 관심(찜) 모아 보기
   71번: 공식 제휴사(오너 모드) · 무료 홍보 게시판 내 글 내려두기/다시 공개/삭제 (2단계 확인)
   68번: 무료 홍보 게시판 /promo-posts 실서버 — 목록 카드 금액 숨김 · 상세 금액 노출 · 예약 요청 폼
   73번: 안내 버튼 2×2 · 탭 배지 0 숨김 · 가게 소개 사진 가운데 정렬 + 12px · 이용후기 전용 창
         · 전체 글씨 +1~2px(보조 최소 12px) · 여유 행간 · 클룩식 간격 정돈
   · index.html 무증가 — v347-gems v392-loader 가 불러온다 (ES5)
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window !== 'undefined' && window.jb392Honeyway) return;
  var VERSION = 392;

  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }

  function injectCss() {
    try {
      if (el('v392Css')) return;
      var st = document.createElement('style'); st.id = 'v392Css';
      st.textContent =
        /* ================= 69번 HoneyWay 헤더 · 관심(찜) ================= */
        '.v392HomeHead{display:flex;align-items:baseline;gap:8px;padding:2px 2px 0;min-width:0}' +
        '.v392HomeTitle{font-size:22px;font-weight:900;letter-spacing:-.4px;color:#B45309;line-height:1.2;white-space:nowrap}' +
        'html[data-theme="dark"] .v392HomeTitle{color:#FFD43B}' +
        '.v392HomeHead small{font-size:12.5px;font-weight:700;color:#6B7280;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        'html[data-theme="dark"] .v392HomeHead small{color:#9AA4B5}' +
        '.v386Top{gap:4px}' +
        '.v386Search{padding:0 9px;gap:4px}' +
        '.v386TopBtn{position:relative;min-width:40px;padding:0 4px;font-size:12px!important}' +
        '.v386TopBtn span{font-size:12px!important;line-height:1.15;white-space:nowrap}' +
        '.v386TopBtn .v386Ico{width:18px;height:18px}' +
        '.v386SearchInput{font-size:14px!important}' +
        '.v392FavBtn.on{border-color:#E0245E;background:#FFF0F4;color:#B3123F}' +
        'html[data-theme="dark"] .v392FavBtn.on{background:#4a1020;color:#ffb3c7;border-color:#E0245E}' +
        '.v392FavBadge{position:absolute;top:1px;right:1px;min-width:18px;height:18px;padding:0 4px;border-radius:999px;background:#E0245E;color:#fff;font-size:12px;font-weight:900;font-style:normal;line-height:16px;text-align:center;box-sizing:border-box;border:1.5px solid #fff;z-index:2}' +
        'html[data-theme="dark"] .v392FavBadge{border-color:#16191F}' +
        '.v392FavBadge[hidden]{display:none!important}' +
        '.v392CardFav{position:absolute;right:8px;top:8px;z-index:2;width:38px;height:38px;border-radius:50%;border:0;background:rgba(17,19,24,.55);color:#FF5A7A;display:inline-flex;align-items:center;justify-content:center;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        '.v392CardFav .v386Ico{width:21px;height:21px}' +
        '.v392FavEmpty{margin-top:6px}' +
        /* ================= 73번 안내 버튼 2×2 대칭 그리드 ================= */
        '.v386GuideBtns{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;flex-wrap:nowrap!important}' +
        '.v386GuideBtns .v381BtnSm{flex:none!important;width:100%;min-height:46px;margin:0;padding:6px 8px;font-size:13.5px!important;line-height:1.3;white-space:normal;word-break:keep-all;display:inline-flex;align-items:center;justify-content:center;text-align:center}' +
        /* ================= 73번 이용후기 전용 창 + 후기 사진 3장 ================= */
        '.v392RevSheet{display:flex;flex-direction:column;gap:12px;padding:2px 0 6px}' +
        '.v392RevBackBtn{width:100%;min-height:46px;margin-top:10px;font-size:14.5px!important}' +
        '.v386RevPhotos{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px;margin-top:8px}' +
        '.v386RevPhotos img{display:block;width:100%;aspect-ratio:1/1;object-fit:cover;border-radius:12px;background:rgba(128,128,128,.12)}' +
        /* ================= 73번 가게 소개 사진 가운데 · 12px 라운드 ================= */
        '.v385BlogBlocks{display:flex;flex-direction:column;gap:14px;margin:4px 0}' +
        '.v385BlogBlocks .v385BlkPhoto,.v386BlogWrap .v385BlkPhoto{display:flex;justify-content:center;width:100%;max-width:100%!important;margin:0 auto!important}' +
        '.v385BlogBlocks .v385BlkPhoto img,.v386BlogWrap .v385BlkPhoto img{display:block;width:100%;height:auto;max-height:none;object-fit:cover;border-radius:12px!important;margin:0 auto!important}' +
        '.v385BlogBlocks .v385BlkPhoto.v385Photo-sm,.v386BlogWrap .v385BlkPhoto.v385Photo-sm{width:60%;max-width:60%!important}' +
        '.v385BlogBlocks .v385BlkPhoto.v385Photo-md,.v386BlogWrap .v385BlkPhoto.v385Photo-md{width:100%;max-width:100%!important}' +
        '.v385BlogBlocks .v385BlkPhoto.v385Photo-lg,.v386BlogWrap .v385BlkPhoto.v385Photo-lg{width:100%;max-width:100%!important}' +
        '.v385BlogBlocks .v385BlkPhoto.v385Photo-full,.v386BlogWrap .v385BlkPhoto.v385Photo-full{width:calc(100% + 32px);max-width:calc(100% + 32px)!important;margin-left:-16px!important;margin-right:-16px!important}' +
        '.v385BlogBlocks .v385BlkPhoto.v385Photo-full img,.v386BlogWrap .v385BlkPhoto.v385Photo-full img{border-radius:0!important}' +
        '.v385BlogBlocks .v385BlkPhoto.v385Align-left,.v386BlogWrap .v385BlkPhoto.v385Align-left{margin-left:0!important;margin-right:auto!important}' +
        '.v385BlogBlocks .v385BlkPhoto.v385Align-center,.v386BlogWrap .v385BlkPhoto.v385Align-center{margin-left:auto!important;margin-right:auto!important}' +
        '.v385BlogBlocks .v385BlkPhoto.v385Align-right,.v386BlogWrap .v385BlkPhoto.v385Align-right{margin-left:auto!important;margin-right:0!important}' +
        /* ================= 73번 전체 글씨 +1~2px · 행간 1.5~1.6 · 보조 최소 12px ================= */
        /* 홈 */
        '.v386CatTab{font-size:14.5px;min-height:40px;padding:0 13px}' +
        '.v386SortTab{font-size:13.5px;min-height:36px;padding:0 14px}' +
        '.v386RecentHead b{font-size:15px}' +
        '.v386RecentName{font-size:12.5px}' +
        '.v386RecentCard small{font-size:12px}' +
        '.v386CityBadge{font-size:12px!important;padding:3px 9px!important}' +
        '.v386CardName{font-size:15px;line-height:1.35;min-height:2.7em}' +
        '.v386CardRate{font-size:12.5px}' +
        '.v386CardPrice b{font-size:15px}' +
        '.v386CardPrice small{font-size:12px}' +
        '.v386CardBody{padding:8px 10px 11px;gap:3px}' +
        '.v386CardStrip{margin:10px 16px 0;padding:10px 12px}' +
        '.v386CardTxt b{font-size:14.5px}.v386CardTxt small{font-size:12.5px}.v386CardGo{font-size:12.5px}' +
        '.v388AdTitle{font-size:17px}.v388AdDesc{font-size:12.5px}.v388AdBrand,.v388AdLabel,.v388AdCount{font-size:12px}.v388AdCta{font-size:14px}' +
        /* 상세 */
        '.v386DHead{padding:14px 16px 4px;gap:7px}' +
        '.v386DTitle{font-size:21px;line-height:1.3}' +
        '.v386RatingRow{font-size:14px}' +
        '.v386Tag{font-size:12px!important;padding:4px 9px}' +
        '.v386LocRow{font-size:13.5px;min-height:36px}' +
        '.v386LocRow em{font-size:12.5px}' +
        '.v386OneLine{font-size:14.5px;line-height:1.55}' +
        '.v386MoreBtn{font-size:12.5px}' +
        '.v388PromoVid{margin:12px 16px 0}.v388PromoVidHead b{font-size:15px}.v388PromoVidHead span{font-size:12px}' +
        '.v386PromoWrap{padding:10px 16px 0}' +
        '.v386SegTab{font-size:15px;min-height:48px}' +
        '.v386Sec{padding:16px 16px 8px;gap:10px;scroll-margin-top:50px}' +
        '.v386SecTtl b{font-size:18px}' +
        '.v386SecTtl span{font-size:12px}' +
        '.v386DateChip{font-size:13.5px;min-height:40px;padding:0 14px}' +
        '.v386OptRow{gap:10px}' +
        '.v386OptCard{width:172px;padding:11px 12px;gap:4px}' +
        '.v386OptSec{font-size:12px}' +
        '.v386OptCard b{font-size:15.5px}' +
        '.v386OptCard small{font-size:12.5px}' +
        '.v386OptCard em{font-size:12px}' +
        '.v386OptDetail{padding:12px 13px;gap:7px}' +
        '.v386OptName b{font-size:16.5px}.v386OptName span{font-size:14px}' +
        '.v386OptDesc{font-size:13.5px;line-height:1.55}' +
        '.v386Incl,.v386Excl{gap:6px}' +
        '.v386Incl li,.v386Excl li{font-size:13.5px;line-height:1.55;gap:8px}' +
        '.v386Incl i,.v386Excl i{width:18px;height:18px;font-size:12px}' +
        '.v385FairLine{font-size:13px;line-height:1.5;padding:7px 10px}' +
        '.v385FairLine[data-v385-fair="none"]{cursor:pointer;text-decoration:underline;text-decoration-style:dotted}' +
        '.v386AccHead{min-height:48px;font-size:15px}' +
        '.v386AccHead i{font-size:16px}' +
        '.v386AccBody{padding:0 2px 12px;gap:6px}' +
        '.v386AccLine{font-size:13.5px;line-height:1.6}' +
        '.v386RevSum{padding:13px 14px;gap:12px}' +
        '.v386RevScore{font-size:32px}.v386RevStars{font-size:16px}.v386RevSum small{font-size:12.5px}' +
        '.v386RevEmpty{padding:18px 12px;font-size:14px;line-height:1.55}' +
        '.v386RevList{gap:10px}' +
        '.v386RevItem{padding:11px 12px;border-radius:13px}' +
        '.v386RevItem b{font-size:14px}.v386RevItem p{margin-top:4px;font-size:14px;line-height:1.55}' +
        '.v385BlkOut{font-size:15.5px;line-height:1.75}' +
        '.v385BlkOut.v385Size-sm{font-size:14px}' +
        '.v385BlkOut.v385Size-lg{font-size:18px}' +
        '.v386BlogWrap .v385BlkOut{font-size:15.5px;line-height:1.75}' +
        '.v386BlkQuote{font-size:15.5px;line-height:1.7}' +
        '.v386Guide{padding:12px 13px;gap:8px}' +
        '.v386GuideRow{font-size:13.5px;line-height:1.55;gap:10px}' +
        '.v386GuideRow span{flex:0 0 66px;font-size:12.5px}' +
        '.v386CtaBar{padding:10px 16px calc(10px + env(safe-area-inset-bottom,0px))}' +
        '.v386CtaPrice small{font-size:12px}' +
        '.v386CtaPrice b{font-size:18px}' +
        '.v386CtaChat{font-size:14.5px;padding:0 13px}' +
        '.v386CtaBook{font-size:15.5px;padding:0 18px}' +
        '.v386SheetNote{font-size:13px;line-height:1.5}' +
        /* 오너 모드 · 예약 폼 · 공통 버튼 */
        '.v381BookHead b{font-size:21px}.v381BookHead small{font-size:12.5px}' +
        '.v381Sub{font-size:13.5px;line-height:1.55}' +
        '.v381Fld span{font-size:12.5px}' +
        '.v381Fld input,.v381Fld textarea,.v381Input,.v381Sheet select{font-size:15px!important;min-height:46px}' +
        '.v381BtnPri{font-size:15.5px;min-height:48px}' +
        '.v381BtnPri.sm{font-size:14px;min-height:42px}' +
        '.v381BtnSm{font-size:14px!important;min-height:42px}' +
        '.v381BtnXs{font-size:12.5px!important;min-height:34px}' +
        '.v381Tab{font-size:14.5px;min-height:44px}' +
        '.v381Tier{font-size:12px!important}' +
        '.v381OwnerCard small,.v381ShopCard small,.v381PromoShop small{font-size:12.5px}' +
        '.v381ShopTop b{font-size:16px}' +
        '.v381OwnerBar .v381BtnSm{flex:1 1 0;min-height:44px}' +
        '.v381Note{font-size:13.5px;line-height:1.5}' +
        '.v381SecTtl{font-size:15px;margin:10px 0 6px}.v381SecTtl span{font-size:12px}' +
        '.v381BkNote{font-size:13px;line-height:1.5}' +
        '.v381Status{font-size:12px}' +
        '.v381PhotoAdd{font-size:13.5px}' +
        '.v388CoverBtn{font-size:12px!important;min-height:26px;padding:0 9px!important}' +
        '.v381PhotoDel{width:28px;height:28px;font-size:13px}' +
        '.v388MediaRow .v388MediaBtn{min-height:46px;font-size:14px!important;line-height:1.3}' +
        '.v388MediaNote{font-size:12.5px;line-height:1.55}' +
        '.v386EdEntry{padding:12px 13px}' +
        '.v386EdSum b{font-size:15px}.v386EdSum small{font-size:12.5px}' +
        '.v381PromoHead b{font-size:16.5px}.v381PromoHead span{font-size:12px}' +
        '.v381PromoBody{font-size:14.5px;line-height:1.55}' +
        '.v381PromoNote{font-size:12.5px;line-height:1.55}' +
        '.v381PromoInfo b{font-size:14px}.v381PromoInfo ul{font-size:13px;line-height:1.65}' +
        '.v381PromoShop b{font-size:15.5px}' +
        /* 71번 공개 상태 · 내려두기/삭제 박스 */
        '.v392PublishBox{margin:0 0 10px;padding:11px 13px;border-radius:14px;border:1.5px solid rgba(128,128,128,.3);background:rgba(128,128,128,.05);display:flex;flex-direction:column;gap:7px}' +
        '.v392PublishRow{display:flex;align-items:center;gap:8px}' +
        '.v392PublishRow b{flex:1;font-size:15px;font-weight:900}' +
        '.v392PubBadge{padding:3px 10px;border-radius:999px;font-size:12px;font-weight:900;white-space:nowrap;border:1px solid}' +
        '.v392PubBadge.active{background:#DCFCE7;color:#166534;border-color:#16A34A}' +
        '.v392PubBadge.paused{background:#FEE2E2;color:#991B1B;border-color:#DC2626}' +
        'html[data-theme="dark"] .v392PubBadge.active{background:#052e16;color:#bbf7d0;border-color:#166534}' +
        'html[data-theme="dark"] .v392PubBadge.paused{background:#3b0a0a;color:#fecaca;border-color:#7f1d1d}' +
        '.v392PublishNote{margin:0;font-size:13px;font-weight:700;color:#4B5563;line-height:1.55;word-break:keep-all}' +
        'html[data-theme="dark"] .v392PublishNote{color:#BAC2CF}' +
        '.v392PublishBtns{display:flex;gap:8px;flex-wrap:wrap}' +
        '.v392PublishBtns .v381BtnSm{flex:1 1 40%;margin:0;min-height:44px;font-size:14px!important}' +
        '.v392PubOffBtn{border-color:#D97706!important;color:#92400E!important}' +
        'html[data-theme="dark"] .v392PubOffBtn{color:#fde68a!important;border-color:#B8860B!important}' +
        '.v392PubOnBtn{border-color:#16A34A!important;color:#166534!important}' +
        'html[data-theme="dark"] .v392PubOnBtn{color:#bbf7d0!important;border-color:#16A34A!important}' +
        '.v392DelBtn{border-color:#DC2626!important;color:#991B1B!important}' +
        'html[data-theme="dark"] .v392DelBtn{color:#FCA5A5!important}' +
        '.v392PausedTier{background:#FEE2E2!important;color:#991B1B!important;border-color:#DC2626!important}' +
        'html[data-theme="dark"] .v392PausedTier{background:#3b0a0a!important;color:#fecaca!important}' +
        /* 68번 무료 홍보 게시판 실서버 카드 · 상세 · 예약 요청 */
        '.v392PromoActions{display:flex;gap:8px;align-items:stretch;margin:8px 0 8px}' +
        '.v392PromoActions .v276btn{flex:1 1 auto;margin:0;min-height:46px;font-size:15px!important;font-weight:900}' +
        '.v392PromoActions .v381BtnSm{flex:0 0 auto;margin:0;min-height:46px}' +
        '.v392PromoGrid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin-top:4px}' +
        '.v392PromoCard{display:flex;flex-direction:column;padding:0;border:1px solid rgba(128,128,128,.2);border-radius:16px;overflow:hidden;background:rgba(128,128,128,.05);color:inherit;font-family:inherit;text-align:left;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        'html[data-theme="dark"] .v392PromoCard{background:#1C2028;border-color:#2C3342}' +
        '.v392PromoThumb{display:block;width:100%;aspect-ratio:16/10;overflow:hidden;background:rgba(128,128,128,.14)}' +
        '.v392PromoThumb img{width:100%;height:100%;object-fit:cover;display:block}' +
        '.v392PromoThumb em{display:flex;align-items:center;justify-content:center;width:100%;height:100%;font-style:normal;font-size:30px;font-weight:900;color:#8A7B58}' +
        '.v392PromoInfo{display:flex;flex-direction:column;gap:4px;padding:9px 10px 11px;min-width:0}' +
        '.v392PromoName{font-size:15px;font-weight:900;line-height:1.3;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '.v392PromoRegion{align-self:flex-start;max-width:100%;padding:2px 8px;border-radius:999px;background:rgba(17,19,24,.72);color:#fff;font-size:12px;font-weight:800;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '.v392PromoDesc{font-size:13px;font-weight:700;line-height:1.45;color:#4B5563;display:-webkit-box;-webkit-line-clamp:1;-webkit-box-orient:vertical;overflow:hidden}' +
        'html[data-theme="dark"] .v392PromoDesc{color:#BAC2CF}' +
        '.v392MineList{display:flex;flex-direction:column;gap:8px}' +
        '.v392MyPost{border:1.5px solid rgba(128,128,128,.28);border-radius:14px;padding:10px 12px;display:flex;flex-direction:column;gap:6px}' +
        '.v392MyPost.paused{opacity:.82;border-style:dashed}' +
        '.v392MyPostTop{display:flex;align-items:center;gap:8px}.v392MyPostTop b{flex:1;min-width:0;font-size:15px;font-weight:900;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '.v392MyPostMeta{font-size:12.5px;font-weight:700;color:#5B6472;line-height:1.5;word-break:keep-all}' +
        'html[data-theme="dark"] .v392MyPostMeta{color:#AAB3C2}' +
        '.v392MyPostBtns{display:flex;gap:6px}' +
        '.v392MyPostBtns .v392BtnSm{flex:1 1 0;min-height:42px;border-radius:11px;border:1.5px solid rgba(128,128,128,.4);background:transparent;color:inherit;font-family:inherit;font-size:14px;font-weight:900;cursor:pointer}' +
        'html[data-theme="dark"] .v392MyPostBtns .v392BtnSm{border-color:#3B4354}' +
        '.v392PromoGallery{display:flex;gap:8px;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none;margin:0 0 12px}' +
        '.v392PromoGallery::-webkit-scrollbar{display:none}' +
        '.v392PromoShot{flex:0 0 100%;scroll-snap-align:center;border-radius:14px;overflow:hidden;background:rgba(128,128,128,.14)}' +
        '.v392PromoShot img{display:block;width:100%;aspect-ratio:16/10;object-fit:cover}' +
        '.v392PromoShotPh{display:flex;align-items:center;justify-content:center;aspect-ratio:16/10}' +
        '.v392PromoShotPh em{font-style:normal;font-size:44px;font-weight:900;color:#8A7B58}' +
        '.v392PromoDHead{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:6px}' +
        '.v392PromoDHead h3{margin:0;font-size:20px;font-weight:900;line-height:1.3}' +
        '.v392PromoDDesc{margin:0 0 10px;font-size:14.5px;font-weight:600;line-height:1.6;color:#374151;word-break:keep-all;white-space:pre-wrap}' +
        'html[data-theme="dark"] .v392PromoDDesc{color:#D7DEE8}' +
        '.v392PromoPrice{display:flex;align-items:baseline;gap:10px;padding:12px 14px;border-radius:14px;border:1.5px solid #F59E0B;background:rgba(255,212,59,.1);margin-bottom:10px}' +
        '.v392PromoPrice small{font-size:12.5px;font-weight:800;color:#6B7280}' +
        '.v392PromoPrice b{font-size:19px;font-weight:900;color:#7C4A03}' +
        'html[data-theme="dark"] .v392PromoPrice{background:#3a2f06;border-color:#B8860B}' +
        'html[data-theme="dark"] .v392PromoPrice small{color:#AAB3C2}' +
        'html[data-theme="dark"] .v392PromoPrice b{color:#fde68a}' +
        '.v392PromoInfoNote{font-size:12.5px;font-weight:700;color:#5B6472;line-height:1.55;margin-bottom:10px;word-break:keep-all}' +
        'html[data-theme="dark"] .v392PromoInfoNote{color:#AAB3C2}' +
        '.v392ReqBox{display:flex;flex-direction:column;gap:6px;padding:12px 13px;border-radius:14px;border:1.5px solid rgba(128,128,128,.28);background:rgba(128,128,128,.04);margin-bottom:8px}' +
        '.v392ReqBox>b{font-size:15.5px;font-weight:900}' +
        '.v392ReqNote{font-size:13px;font-weight:800;line-height:1.5;min-height:18px}' +
        '.v392ReqNote.ok{color:#166534}.v392ReqNote.err{color:#C81E1E}' +
        'html[data-theme="dark"] .v392ReqNote.ok{color:#86efac} html[data-theme="dark"] .v392ReqNote.err{color:#FF8A8A}' +
        '.v392PfPhotos{display:flex;gap:8px;flex-wrap:wrap;margin-top:2px}' +
        '.v392PfThumb{position:relative;width:90px;height:68px;border-radius:11px;overflow:hidden;background:rgba(128,128,128,.14)}' +
        '.v392PfThumb img{width:100%;height:100%;object-fit:cover;display:block}' +
        '.v392PfThumb button{position:absolute;top:3px;right:3px;width:24px;height:24px;border-radius:50%;border:0;background:rgba(0,0,0,.62);color:#fff;font-size:12px;font-weight:900;cursor:pointer;line-height:1}' +
        '.v392PfAdd{display:inline-flex;align-items:center;justify-content:center;width:90px;height:68px;border-radius:11px;border:1.5px dashed rgba(128,128,128,.5);font-size:12px;font-weight:900;color:#5B6472;cursor:pointer;text-align:center;padding:4px;line-height:1.3}' +
        /* ================= 73번 0 배지 숨김 + HoneyWay 탭 라벨 360px 맞춤 ================= */
        '#ch3Tabs5 .ch3-tabAuto .v389TabBadge[hidden]{display:none!important}' +
        '#ch3Tabs5{gap:1px!important;padding-left:4px!important;padding-right:4px!important}' +
        '#ch3Tabs5 .ch3-tabAuto{overflow:visible!important}' +
        '#ch3Tabs5 .ch3-tabAuto .ch3-tablab{font-size:10.5px!important;letter-spacing:-.35px!important;white-space:nowrap!important;overflow:visible!important;text-overflow:clip!important;max-width:none!important}' +
        /* 스마트에디터 추가 글씨 */
        '.v386EdTop{height:58px}.v386EdTitle{font-size:17px}.v386EdBodyWrap{}' +
        '#v386EdBody{padding-bottom:300px}' +
        /* v392: 버튼·라벨 여유 행간 1.5~1.6 */
        '.v386AccHead,.v386OptCard b,.v386OptCard small,.v386CtaBook,.v386CtaChat,.v381BtnSm,.v381BtnXs,.v381BtnPri,.v381Tab,.v386Tag,.v386SortTab,.v386CatTab,.v386DateChip,.v386SegTab,.v381Status,.v381Tier,.v392PubBadge,.v392BtnSm{line-height:1.5}' +
        '.v386OptCard b,.v386OptCard small,.v386CtaBook,.v386CtaChat{line-height:1.4}' +
        '.v386SecTtl{line-height:1.4}.v386DTitle{line-height:1.32}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* 안심 가격 체크 — 기준표에도 없는 품목은 탭하면 AI 대화의 '안심 가격 체크'로 연결 */
  function onDocClick(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      var fl = tg.closest('.v385FairLine[data-v385-fair="none"]');
      if (!fl) return;
      ev.preventDefault(); ev.stopPropagation();
      var city = '';
      try { var S = window.jb381 && window.jb381.book && window.jb381.book.state ? window.jb381.book.state() : null; if (S && S.shop) city = String(S.shop.region || S.shop.city || ''); } catch (e0) { }
      var q = '안심 가격 체크' + (city ? ' · ' + city + ' ' : ' ') + '현지 평균 시세를 알려 줘';
      if (window.jb383AiChat && typeof window.jb383AiChat.open === 'function') { window.jb383AiChat.open({ text: q }); return; }
      try { if (typeof window.v215Toast === 'function') window.v215Toast('AI 대화에서 안심 가격 체크를 물어보세요'); } catch (e1) { }
    } catch (e) { }
  }

  function init() {
    try { injectCss(); } catch (e0) { }
    try { document.addEventListener('click', onDocClick, true); } catch (e1) { }
    try {
      /* HoneyWay 탭 라벨 즉시 반영(깜빡임 최소) */
      var setLab = function () {
        try {
          var lab = document.querySelector('#ch3Tabs5 .ch3-tabAuto .ch3-tablab'); if (lab && lab.textContent !== 'HoneyWay') lab.textContent = 'HoneyWay';
          var cLab = document.getElementById('v276LabAuto'); if (cLab && cLab.textContent !== 'HoneyWay') cLab.textContent = 'HoneyWay';
        } catch (eL) { }
      };
      setLab();
      setTimeout(setLab, 400); setTimeout(setLab, 1500);
    } catch (e2) { }
  }

  try {
    if (typeof window !== 'undefined') {
      window.jb392Honeyway = { version: VERSION, injectCss: injectCss };
    }
    if (typeof document !== 'undefined') {
      if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
      else init();
    }
  } catch (eI) { }
})();
