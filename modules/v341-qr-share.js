/* =====================================================================
   v341 🔳 헤더 QR 공유 — "맨 위 June bee 로고 옆 ▦ QR 뱃지 · 로고 길게 누르기 · 첫 실행 말풍선"
    ① 헤더 `▦ QR` 뱃지 (#v341QrBadge) — .brandline 안 #proBtn 바로 뒤(.jblogo 옆) · 평소 조용히 있다가 5초마다 살짝 반짝
       · prefers-reduced-motion 이면 반짝임 끔 · 문서가 숨으면(document.hidden) 애니메이션 정지(.v341paused)
       · aria-label = 「친구에게 June bee 보내기 QR」(7개 국어)
    ② 로고(.jblogo) 길게 누르기(~600ms) — 탭은 기존 그대로, 롱프레스면 같은 QR 화면을 연다
       · 10px 넘게 움직이면 취소 · 롱프레스 직후의 click 은 한 번 삼킨다 · contextmenu(글자 선택 메뉴) 막음
    ③ QR 화면 (#v341QrModal) — 제목 「친구에게 June bee 보내기」 · 맨 위 QR 팻말 든 준비가 날아오는 애니메이션(GIF)
       · 큰 QR(캔버스 660px → 화면 300px 이상) · 안내문 「카메라로 찍으면 설치 페이지가 열려요」 · 링크 구글 플레이 https://play.google.com/store/apps/details?id=com.junseongwon.translatorvoice (v366) · 닫기
       · 여는 동안 화면 밝기 최대(Android 브리지 setScreenBrightness/setBrightness 가 있으면 사용, 없으면 생략) · 닫으면 원래대로(-1)
       · 여는 곳: 뱃지 탭 · 로고 롱프레스 · ⚙️ 설정 더보기의 「📤 친구에게 June bee 보내기」(#v341QrSetBtn)
    ④ 첫 실행 말풍선 (#v341QrHint) — localStorage jb341_qr_hint_v1 로 딱 한 번
       · 「🐝 로고 길게 누르면 친구에게 보내는 QR이 떠요」 · 6.5초 뒤 자동으로 사라짐 · 탭하면 QR 열기
    ⑤ QR 생성 — qrcode-generator (c) 2009 Kazuhiko Arase, MIT License 를 이 파일 안에 내장(오프라인 · 외부 CDN 없음)
       · 바이트 모드 UTF-8 · 오류정정 H(안 맞으면 M→L 폴백) · 모듈 색 #3a2a05 · 바탕 #FFF9E8 · 여백 4모듈
       · 가운데에 준비 얼굴 원형(modules/v341-qr-face.png) — 얼굴은 오류정정이 덮어 줘요(실제 디코딩 검사는 tests/v341_qr_share.py)
===================================================================== */
(function(){
  'use strict';
  var VERSION = 373;
  var QR_URL = 'https://play.google.com/store/apps/details?id=com.junseongwon.translatorvoice';   /* v366: 웹 pages.dev 대신 구글 플레이 설치 링크 (QR·링크 복사·공유 모두 같은 상수) */
  var LS_HINT = 'jb341_qr_hint_v1';
  var LP_MS = 600, MOVE_PX = 10, HINT_MS = 6500;
  var QZ = 4, BACK = 660, ECL = 'H', FACE_R = 4.7;
  var INK = '#3a2a05', CREAM = '#FFF9E8';
  var FACE_SRC = 'modules/v341-qr-face.png', BEE_SRC = 'modules/v341-qr-bee.webp';
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  var T = {
    aria: {
      ko: '친구에게 June bee 보내기 QR',
      en: 'QR to send June bee to a friend',
      ja: '友だちに June bee を送るQR',
      zh: '把 June bee 分享给朋友的二维码',
      th: 'QR ส่ง June bee ให้เพื่อน',
      vi: 'Mã QR gửi June bee cho bạn bè',
      es: 'Código QR para enviar June bee a un amigo', ru:'QR, чтобы отправить июньскую пчелу другу'
    },
    title: {
      ko: '친구에게 June bee 보내기',
      en: 'Send June bee to a friend',
      ja: '友だちに June bee を送る',
      zh: '把 June bee 分享给朋友',
      th: 'ส่ง June bee ให้เพื่อน',
      vi: 'Gửi June bee cho bạn bè',
      es: 'Envía June bee a un amigo', ru:'Отправить июньскую пчелку другу'
    },
    guide: {
      ko: '카메라로 찍으면 설치 페이지가 열려요',
      en: 'Scan with a camera to open the install page',
      ja: 'カメラで読み取るとインストールページが開きます',
      zh: '用相机扫描即可打开安装页面',
      th: 'สแกนด้วยกล้องเพื่อเปิดหน้าติดตั้ง',
      vi: 'Quét bằng camera để mở trang cài đặt',
      es: 'Escanea con la cámara para abrir la página de instalación', ru:'Сканируйте с помощью камеры, чтобы открыть страницу установки.'
    },
    close: {
      ko: '닫기', en: 'Close', ja: '閉じる', zh: '关闭', th: 'ปิด', vi: 'Đóng', es: 'Cerrar', ru:'Закрывать'
    },
    /* v365 (#21): QR 팝업 공유하기 · 링크 복사 */
    share: {
      ko: '공유하기', en: 'Share', ja: '共有', zh: '分享', th: 'แชร์', vi: 'Chia sẻ', es: 'Compartir', ru:'Делиться'
    },
    copyLink: {
      ko: '링크 복사', en: 'Copy link', ja: 'リンクをコピー', zh: '复制链接', th: 'คัดลอกลิงก์', vi: 'Sao chép liên kết', es: 'Copiar enlace', ru:'Копировать ссылку'
    },
    copied: {
      ko: '링크를 복사했어요 · 카톡에 붙여넣어 보내세요', en: 'Link copied · paste it into KakaoTalk to send', ja: 'リンクをコピーしました · カカオトークに貼り付けて送ってください', zh: '已复制链接 · 粘贴到聊天里发送吧', th: 'คัดลอกลิงก์แล้ว · วางในแชทเพื่อส่งได้เลย', vi: 'Đã sao chép liên kết · dán vào tin nhắn để gửi', es: 'Enlace copiado · pégalo en un chat para enviar', ru:'Ссылка скопирована · вставьте ее в KakaoTalk, чтобы отправить'
    },
    copyFail: {
      ko: '링크를 복사하지 못했어요', en: 'Could not copy the link', ja: 'リンクをコピーできませんでした', zh: '复制链接失败', th: 'คัดลอกลิงก์ไม่สำเร็จ', vi: 'Không sao chép được liên kết', es: 'No se pudo copiar el enlace', ru:'Не удалось скопировать ссылку'
    },
    shareMsg: {
      ko: 'June bee — 여행 통역·번역 비서! 여기서 받아 보세요', en: 'June bee — your travel interpreting & translation assistant! Get it here', ja: 'June bee — 旅行の通訳・翻訳アシスタント！ここからどうぞ', zh: 'June bee — 旅行口译·翻译助手！在这里下载', th: 'June bee — ผู้ช่วยแปลและล่ามสำหรับเดินทาง! รับได้ที่นี่', vi: 'June bee — trợ lý phiên dịch·dịch thuật du lịch! Tải tại đây', es: 'June bee — ¡tu asistente de interpretación y traducción de viaje! Consíguelo aquí', ru:'June bee — ваш помощник переводчика в путешествиях! Получите это здесь'
    },
    setRow: {
      ko: '📤 친구에게 June bee 보내기',
      en: '📤 Send June bee to a friend',
      ja: '📤 友だちに June bee を送る',
      zh: '📤 把 June bee 分享给朋友',
      th: '📤 ส่ง June bee ให้เพื่อน',
      vi: '📤 Gửi June bee cho bạn bè',
      es: '📤 Enviar June bee a un amigo', ru:'📤 Отправьте июньскую пчелку другу'
    },
    hint: {
      ko: '로고 길게 누르면 친구에게 보내는 QR이 떠요',
      en: 'Long-press the logo to show the QR to send to a friend',
      ja: 'ロゴを長押しすると友だちに送るQRが出ます',
      zh: '长按标志会出现分享给朋友的二维码',
      th: 'กดโลโก้ค้างไว้จะมี QR สำหรับส่งให้เพื่อน',
      vi: 'Nhấn giữ logo để hiện mã QR gửi cho bạn bè',
      es: 'Mantén pulsado el logo para ver el QR y enviarlo a un amigo', ru:'Нажмите и удерживайте логотип, чтобы показать QR-код для отправки другу.'
    }
  };

  function lang(){
    var l = 'ko';
    try{ l = String((typeof localStorage !== 'undefined' && localStorage.getItem('ui_lang_v1')) || 'ko'); }catch(e){}
    if(l.indexOf('zh') === 0) l = 'zh';
    if(l.indexOf('ko') === 0) l = 'ko';
    if(LANGS.indexOf(l) < 0) l = 'en';
    return l;
  }
  function t(k){
    var row = T[k] || {};
    return String(row[lang()] || row.ko || k);
  }
  function el(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function qs(sel, root){ try{ return (root || document).querySelector(sel); }catch(e){ return null; } }
  function on(node, ev, fn, cap){ try{ if(node && node.addEventListener){ node.addEventListener(ev, fn, !!cap); return true; } }catch(e){} return false; }
  function stop(ev){
    try{ if(ev){ if(ev.preventDefault) ev.preventDefault(); if(ev.stopPropagation) ev.stopPropagation(); } }catch(e){}
  }
  function nowMs(){ try{ return Date.now(); }catch(e){ return 0; } }
  function lsGet(k){ try{ return localStorage.getItem(k); }catch(e){ return null; } }
  function lsSet(k, v){ try{ localStorage.setItem(k, String(v)); return true; }catch(e){ return false; } }

  /* ---------- ⑤ QR 생성기 (MIT) — qrcode-generator v1.4.4, Kazuhiko Arase ---------- */
  /* qrcode-generator v1.4.4 (minified webinar build, UMD wrapper 제거) — Copyright (c) 2009 Kazuhiko Arase — MIT License:
   Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation
   files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy,
   modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the
   Software is furnished to do so, subject to the following conditions: The above copyright notice and this permission notice
   shall be included in all copies or substantial portions of the Software. THE SOFTWARE IS PROVIDED "AS IS", WITHOUT
   WARRANTY OF ANY KIND. */
  var qrcode=function(){var t=function(t,r){var e=t,n=g[r],o=null,i=0,a=null,u=[],f={},c=function(t,r){o=function(t){for(var r=new Array(t),e=0;e<t;e+=1){r[e]=new Array(t);for(var n=0;n<t;n+=1)r[e][n]=null}return r}(i=4*e+17),l(0,0),l(i-7,0),l(0,i-7),s(),h(),d(t,r),e>=7&&v(t),null==a&&(a=p(e,n,u)),w(a,r)},l=function(t,r){for(var e=-1;e<=7;e+=1)if(!(t+e<=-1||i<=t+e))for(var n=-1;n<=7;n+=1)r+n<=-1||i<=r+n||(o[t+e][r+n]=0<=e&&e<=6&&(0==n||6==n)||0<=n&&n<=6&&(0==e||6==e)||2<=e&&e<=4&&2<=n&&n<=4)},h=function(){for(var t=8;t<i-8;t+=1)null==o[t][6]&&(o[t][6]=t%2==0);for(var r=8;r<i-8;r+=1)null==o[6][r]&&(o[6][r]=r%2==0)},s=function(){for(var t=B.getPatternPosition(e),r=0;r<t.length;r+=1)for(var n=0;n<t.length;n+=1){var i=t[r],a=t[n];if(null==o[i][a])for(var u=-2;u<=2;u+=1)for(var f=-2;f<=2;f+=1)o[i+u][a+f]=-2==u||2==u||-2==f||2==f||0==u&&0==f}},v=function(t){for(var r=B.getBCHTypeNumber(e),n=0;n<18;n+=1){var a=!t&&1==(r>>n&1);o[Math.floor(n/3)][n%3+i-8-3]=a}for(n=0;n<18;n+=1){a=!t&&1==(r>>n&1);o[n%3+i-8-3][Math.floor(n/3)]=a}},d=function(t,r){for(var e=n<<3|r,a=B.getBCHTypeInfo(e),u=0;u<15;u+=1){var f=!t&&1==(a>>u&1);u<6?o[u][8]=f:u<8?o[u+1][8]=f:o[i-15+u][8]=f}for(u=0;u<15;u+=1){f=!t&&1==(a>>u&1);u<8?o[8][i-u-1]=f:u<9?o[8][15-u-1+1]=f:o[8][15-u-1]=f}o[i-8][8]=!t},w=function(t,r){for(var e=-1,n=i-1,a=7,u=0,f=B.getMaskFunction(r),c=i-1;c>0;c-=2)for(6==c&&(c-=1);;){for(var g=0;g<2;g+=1)if(null==o[n][c-g]){var l=!1;u<t.length&&(l=1==(t[u]>>>a&1)),f(n,c-g)&&(l=!l),o[n][c-g]=l,-1==(a-=1)&&(u+=1,a=7)}if((n+=e)<0||i<=n){n-=e,e=-e;break}}},p=function(t,r,e){for(var n=A.getRSBlocks(t,r),o=b(),i=0;i<e.length;i+=1){var a=e[i];o.put(a.getMode(),4),o.put(a.getLength(),B.getLengthInBits(a.getMode(),t)),a.write(o)}var u=0;for(i=0;i<n.length;i+=1)u+=n[i].dataCount;if(o.getLengthInBits()>8*u)throw"code length overflow. ("+o.getLengthInBits()+">"+8*u+")";for(o.getLengthInBits()+4<=8*u&&o.put(0,4);o.getLengthInBits()%8!=0;)o.putBit(!1);for(;!(o.getLengthInBits()>=8*u||(o.put(236,8),o.getLengthInBits()>=8*u));)o.put(17,8);return function(t,r){for(var e=0,n=0,o=0,i=new Array(r.length),a=new Array(r.length),u=0;u<r.length;u+=1){var f=r[u].dataCount,c=r[u].totalCount-f;n=Math.max(n,f),o=Math.max(o,c),i[u]=new Array(f);for(var g=0;g<i[u].length;g+=1)i[u][g]=255&t.getBuffer()[g+e];e+=f;var l=B.getErrorCorrectPolynomial(c),h=k(i[u],l.getLength()-1).mod(l);for(a[u]=new Array(l.getLength()-1),g=0;g<a[u].length;g+=1){var s=g+h.getLength()-a[u].length;a[u][g]=s>=0?h.getAt(s):0}}var v=0;for(g=0;g<r.length;g+=1)v+=r[g].totalCount;var d=new Array(v),w=0;for(g=0;g<n;g+=1)for(u=0;u<r.length;u+=1)g<i[u].length&&(d[w]=i[u][g],w+=1);for(g=0;g<o;g+=1)for(u=0;u<r.length;u+=1)g<a[u].length&&(d[w]=a[u][g],w+=1);return d}(o,n)};f.addData=function(t,r){var e=null;switch(r=r||"Byte"){case"Numeric":e=M(t);break;case"Alphanumeric":e=x(t);break;case"Byte":e=m(t);break;case"Kanji":e=L(t);break;default:throw"mode:"+r}u.push(e),a=null},f.isDark=function(t,r){if(t<0||i<=t||r<0||i<=r)throw t+","+r;return o[t][r]},f.getModuleCount=function(){return i},f.make=function(){if(e<1){for(var t=1;t<40;t++){for(var r=A.getRSBlocks(t,n),o=b(),i=0;i<u.length;i++){var a=u[i];o.put(a.getMode(),4),o.put(a.getLength(),B.getLengthInBits(a.getMode(),t)),a.write(o)}var g=0;for(i=0;i<r.length;i++)g+=r[i].dataCount;if(o.getLengthInBits()<=8*g)break}e=t}c(!1,function(){for(var t=0,r=0,e=0;e<8;e+=1){c(!0,e);var n=B.getLostPoint(f);(0==e||t>n)&&(t=n,r=e)}return r}())},f.createTableTag=function(t,r){t=t||2;var e="";e+='<table style="',e+=" border-width: 0px; border-style: none;",e+=" border-collapse: collapse;",e+=" padding: 0px; margin: "+(r=void 0===r?4*t:r)+"px;",e+='">',e+="<tbody>";for(var n=0;n<f.getModuleCount();n+=1){e+="<tr>";for(var o=0;o<f.getModuleCount();o+=1)e+='<td style="',e+=" border-width: 0px; border-style: none;",e+=" border-collapse: collapse;",e+=" padding: 0px; margin: 0px;",e+=" width: "+t+"px;",e+=" height: "+t+"px;",e+=" background-color: ",e+=f.isDark(n,o)?"#000000":"#ffffff",e+=";",e+='"/>';e+="</tr>"}return e+="</tbody>",e+="</table>"},f.createSvgTag=function(t,r,e,n){var o={};"object"==typeof arguments[0]&&(t=(o=arguments[0]).cellSize,r=o.margin,e=o.alt,n=o.title),t=t||2,r=void 0===r?4*t:r,(e="string"==typeof e?{text:e}:e||{}).text=e.text||null,e.id=e.text?e.id||"qrcode-description":null,(n="string"==typeof n?{text:n}:n||{}).text=n.text||null,n.id=n.text?n.id||"qrcode-title":null;var i,a,u,c,g=f.getModuleCount()*t+2*r,l="";for(c="l"+t+",0 0,"+t+" -"+t+",0 0,-"+t+"z ",l+='<svg version="1.1" xmlns="http://www.w3.org/2000/svg"',l+=o.scalable?"":' width="'+g+'px" height="'+g+'px"',l+=' viewBox="0 0 '+g+" "+g+'" ',l+=' preserveAspectRatio="xMinYMin meet"',l+=n.text||e.text?' role="img" aria-labelledby="'+y([n.id,e.id].join(" ").trim())+'"':"",l+=">",l+=n.text?'<title id="'+y(n.id)+'">'+y(n.text)+"</title>":"",l+=e.text?'<description id="'+y(e.id)+'">'+y(e.text)+"</description>":"",l+='<rect width="100%" height="100%" fill="white" cx="0" cy="0"/>',l+='<path d="',a=0;a<f.getModuleCount();a+=1)for(u=a*t+r,i=0;i<f.getModuleCount();i+=1)f.isDark(a,i)&&(l+="M"+(i*t+r)+","+u+c);return l+='" stroke="transparent" fill="black"/>',l+="</svg>"},f.createDataURL=function(t,r){t=t||2,r=void 0===r?4*t:r;var e=f.getModuleCount()*t+2*r,n=r,o=e-r;return I(e,e,(function(r,e){if(n<=r&&r<o&&n<=e&&e<o){var i=Math.floor((r-n)/t),a=Math.floor((e-n)/t);return f.isDark(a,i)?0:1}return 1}))},f.createImgTag=function(t,r,e){t=t||2,r=void 0===r?4*t:r;var n=f.getModuleCount()*t+2*r,o="";return o+="<img",o+=' src="',o+=f.createDataURL(t,r),o+='"',o+=' width="',o+=n,o+='"',o+=' height="',o+=n,o+='"',e&&(o+=' alt="',o+=y(e),o+='"'),o+="/>"};var y=function(t){for(var r="",e=0;e<t.length;e+=1){var n=t.charAt(e);switch(n){case"<":r+="&lt;";break;case">":r+="&gt;";break;case"&":r+="&amp;";break;case'"':r+="&quot;";break;default:r+=n}}return r};return f.createASCII=function(t,r){if((t=t||1)<2)return function(t){t=void 0===t?2:t;var r,e,n,o,i,a=1*f.getModuleCount()+2*t,u=t,c=a-t,g={"██":"█","█ ":"▀"," █":"▄","  ":" "},l={"██":"▀","█ ":"▀"," █":" ","  ":" "},h="";for(r=0;r<a;r+=2){for(n=Math.floor((r-u)/1),o=Math.floor((r+1-u)/1),e=0;e<a;e+=1)i="█",u<=e&&e<c&&u<=r&&r<c&&f.isDark(n,Math.floor((e-u)/1))&&(i=" "),u<=e&&e<c&&u<=r+1&&r+1<c&&f.isDark(o,Math.floor((e-u)/1))?i+=" ":i+="█",h+=t<1&&r+1>=c?l[i]:g[i];h+="\n"}return a%2&&t>0?h.substring(0,h.length-a-1)+Array(a+1).join("▀"):h.substring(0,h.length-1)}(r);t-=1,r=void 0===r?2*t:r;var e,n,o,i,a=f.getModuleCount()*t+2*r,u=r,c=a-r,g=Array(t+1).join("██"),l=Array(t+1).join("  "),h="",s="";for(e=0;e<a;e+=1){for(o=Math.floor((e-u)/t),s="",n=0;n<a;n+=1)i=1,u<=n&&n<c&&u<=e&&e<c&&f.isDark(o,Math.floor((n-u)/t))&&(i=0),s+=i?g:l;for(o=0;o<t;o+=1)h+=s+"\n"}return h.substring(0,h.length-1)},f.renderTo2dContext=function(t,r){r=r||2;for(var e=f.getModuleCount(),n=0;n<e;n++)for(var o=0;o<e;o++)t.fillStyle=f.isDark(n,o)?"black":"white",t.fillRect(n*r,o*r,r,r)},f};t.stringToBytes=(t.stringToBytesFuncs={default:function(t){for(var r=[],e=0;e<t.length;e+=1){var n=t.charCodeAt(e);r.push(255&n)}return r}}).default,t.createStringToBytes=function(t,r){var e=function(){for(var e=S(t),n=function(){var t=e.read();if(-1==t)throw"eof";return t},o=0,i={};;){var a=e.read();if(-1==a)break;var u=n(),f=n()<<8|n();i[String.fromCharCode(a<<8|u)]=f,o+=1}if(o!=r)throw o+" != "+r;return i}(),n="?".charCodeAt(0);return function(t){for(var r=[],o=0;o<t.length;o+=1){var i=t.charCodeAt(o);if(i<128)r.push(i);else{var a=e[t.charAt(o)];"number"==typeof a?(255&a)==a?r.push(a):(r.push(a>>>8),r.push(255&a)):r.push(n)}}return r}};var r,e,n,o,i,a=1,u=2,f=4,c=8,g={L:1,M:0,Q:3,H:2},l=0,h=1,s=2,v=3,d=4,w=5,p=6,y=7,B=(r=[[],[6,18],[6,22],[6,26],[6,30],[6,34],[6,22,38],[6,24,42],[6,26,46],[6,28,50],[6,30,54],[6,32,58],[6,34,62],[6,26,46,66],[6,26,48,70],[6,26,50,74],[6,30,54,78],[6,30,56,82],[6,30,58,86],[6,34,62,90],[6,28,50,72,94],[6,26,50,74,98],[6,30,54,78,102],[6,28,54,80,106],[6,32,58,84,110],[6,30,58,86,114],[6,34,62,90,118],[6,26,50,74,98,122],[6,30,54,78,102,126],[6,26,52,78,104,130],[6,30,56,82,108,134],[6,34,60,86,112,138],[6,30,58,86,114,142],[6,34,62,90,118,146],[6,30,54,78,102,126,150],[6,24,50,76,102,128,154],[6,28,54,80,106,132,158],[6,32,58,84,110,136,162],[6,26,54,82,110,138,166],[6,30,58,86,114,142,170]],e=1335,n=7973,i=function(t){for(var r=0;0!=t;)r+=1,t>>>=1;return r},(o={}).getBCHTypeInfo=function(t){for(var r=t<<10;i(r)-i(e)>=0;)r^=e<<i(r)-i(e);return 21522^(t<<10|r)},o.getBCHTypeNumber=function(t){for(var r=t<<12;i(r)-i(n)>=0;)r^=n<<i(r)-i(n);return t<<12|r},o.getPatternPosition=function(t){return r[t-1]},o.getMaskFunction=function(t){switch(t){case l:return function(t,r){return(t+r)%2==0};case h:return function(t,r){return t%2==0};case s:return function(t,r){return r%3==0};case v:return function(t,r){return(t+r)%3==0};case d:return function(t,r){return(Math.floor(t/2)+Math.floor(r/3))%2==0};case w:return function(t,r){return t*r%2+t*r%3==0};case p:return function(t,r){return(t*r%2+t*r%3)%2==0};case y:return function(t,r){return(t*r%3+(t+r)%2)%2==0};default:throw"bad maskPattern:"+t}},o.getErrorCorrectPolynomial=function(t){for(var r=k([1],0),e=0;e<t;e+=1)r=r.multiply(k([1,C.gexp(e)],0));return r},o.getLengthInBits=function(t,r){if(1<=r&&r<10)switch(t){case a:return 10;case u:return 9;case f:case c:return 8;default:throw"mode:"+t}else if(r<27)switch(t){case a:return 12;case u:return 11;case f:return 16;case c:return 10;default:throw"mode:"+t}else{if(!(r<41))throw"type:"+r;switch(t){case a:return 14;case u:return 13;case f:return 16;case c:return 12;default:throw"mode:"+t}}},o.getLostPoint=function(t){for(var r=t.getModuleCount(),e=0,n=0;n<r;n+=1)for(var o=0;o<r;o+=1){for(var i=0,a=t.isDark(n,o),u=-1;u<=1;u+=1)if(!(n+u<0||r<=n+u))for(var f=-1;f<=1;f+=1)o+f<0||r<=o+f||0==u&&0==f||a==t.isDark(n+u,o+f)&&(i+=1);i>5&&(e+=3+i-5)}for(n=0;n<r-1;n+=1)for(o=0;o<r-1;o+=1){var c=0;t.isDark(n,o)&&(c+=1),t.isDark(n+1,o)&&(c+=1),t.isDark(n,o+1)&&(c+=1),t.isDark(n+1,o+1)&&(c+=1),0!=c&&4!=c||(e+=3)}for(n=0;n<r;n+=1)for(o=0;o<r-6;o+=1)t.isDark(n,o)&&!t.isDark(n,o+1)&&t.isDark(n,o+2)&&t.isDark(n,o+3)&&t.isDark(n,o+4)&&!t.isDark(n,o+5)&&t.isDark(n,o+6)&&(e+=40);for(o=0;o<r;o+=1)for(n=0;n<r-6;n+=1)t.isDark(n,o)&&!t.isDark(n+1,o)&&t.isDark(n+2,o)&&t.isDark(n+3,o)&&t.isDark(n+4,o)&&!t.isDark(n+5,o)&&t.isDark(n+6,o)&&(e+=40);var g=0;for(o=0;o<r;o+=1)for(n=0;n<r;n+=1)t.isDark(n,o)&&(g+=1);return e+=Math.abs(100*g/r/r-50)/5*10},o),C=function(){for(var t=new Array(256),r=new Array(256),e=0;e<8;e+=1)t[e]=1<<e;for(e=8;e<256;e+=1)t[e]=t[e-4]^t[e-5]^t[e-6]^t[e-8];for(e=0;e<255;e+=1)r[t[e]]=e;var n={glog:function(t){if(t<1)throw"glog("+t+")";return r[t]},gexp:function(r){for(;r<0;)r+=255;for(;r>=256;)r-=255;return t[r]}};return n}();function k(t,r){if(void 0===t.length)throw t.length+"/"+r;var e=function(){for(var e=0;e<t.length&&0==t[e];)e+=1;for(var n=new Array(t.length-e+r),o=0;o<t.length-e;o+=1)n[o]=t[o+e];return n}(),n={getAt:function(t){return e[t]},getLength:function(){return e.length},multiply:function(t){for(var r=new Array(n.getLength()+t.getLength()-1),e=0;e<n.getLength();e+=1)for(var o=0;o<t.getLength();o+=1)r[e+o]^=C.gexp(C.glog(n.getAt(e))+C.glog(t.getAt(o)));return k(r,0)},mod:function(t){if(n.getLength()-t.getLength()<0)return n;for(var r=C.glog(n.getAt(0))-C.glog(t.getAt(0)),e=new Array(n.getLength()),o=0;o<n.getLength();o+=1)e[o]=n.getAt(o);for(o=0;o<t.getLength();o+=1)e[o]^=C.gexp(C.glog(t.getAt(o))+r);return k(e,0).mod(t)}};return n}var A=function(){var t=[[1,26,19],[1,26,16],[1,26,13],[1,26,9],[1,44,34],[1,44,28],[1,44,22],[1,44,16],[1,70,55],[1,70,44],[2,35,17],[2,35,13],[1,100,80],[2,50,32],[2,50,24],[4,25,9],[1,134,108],[2,67,43],[2,33,15,2,34,16],[2,33,11,2,34,12],[2,86,68],[4,43,27],[4,43,19],[4,43,15],[2,98,78],[4,49,31],[2,32,14,4,33,15],[4,39,13,1,40,14],[2,121,97],[2,60,38,2,61,39],[4,40,18,2,41,19],[4,40,14,2,41,15],[2,146,116],[3,58,36,2,59,37],[4,36,16,4,37,17],[4,36,12,4,37,13],[2,86,68,2,87,69],[4,69,43,1,70,44],[6,43,19,2,44,20],[6,43,15,2,44,16],[4,101,81],[1,80,50,4,81,51],[4,50,22,4,51,23],[3,36,12,8,37,13],[2,116,92,2,117,93],[6,58,36,2,59,37],[4,46,20,6,47,21],[7,42,14,4,43,15],[4,133,107],[8,59,37,1,60,38],[8,44,20,4,45,21],[12,33,11,4,34,12],[3,145,115,1,146,116],[4,64,40,5,65,41],[11,36,16,5,37,17],[11,36,12,5,37,13],[5,109,87,1,110,88],[5,65,41,5,66,42],[5,54,24,7,55,25],[11,36,12,7,37,13],[5,122,98,1,123,99],[7,73,45,3,74,46],[15,43,19,2,44,20],[3,45,15,13,46,16],[1,135,107,5,136,108],[10,74,46,1,75,47],[1,50,22,15,51,23],[2,42,14,17,43,15],[5,150,120,1,151,121],[9,69,43,4,70,44],[17,50,22,1,51,23],[2,42,14,19,43,15],[3,141,113,4,142,114],[3,70,44,11,71,45],[17,47,21,4,48,22],[9,39,13,16,40,14],[3,135,107,5,136,108],[3,67,41,13,68,42],[15,54,24,5,55,25],[15,43,15,10,44,16],[4,144,116,4,145,117],[17,68,42],[17,50,22,6,51,23],[19,46,16,6,47,17],[2,139,111,7,140,112],[17,74,46],[7,54,24,16,55,25],[34,37,13],[4,151,121,5,152,122],[4,75,47,14,76,48],[11,54,24,14,55,25],[16,45,15,14,46,16],[6,147,117,4,148,118],[6,73,45,14,74,46],[11,54,24,16,55,25],[30,46,16,2,47,17],[8,132,106,4,133,107],[8,75,47,13,76,48],[7,54,24,22,55,25],[22,45,15,13,46,16],[10,142,114,2,143,115],[19,74,46,4,75,47],[28,50,22,6,51,23],[33,46,16,4,47,17],[8,152,122,4,153,123],[22,73,45,3,74,46],[8,53,23,26,54,24],[12,45,15,28,46,16],[3,147,117,10,148,118],[3,73,45,23,74,46],[4,54,24,31,55,25],[11,45,15,31,46,16],[7,146,116,7,147,117],[21,73,45,7,74,46],[1,53,23,37,54,24],[19,45,15,26,46,16],[5,145,115,10,146,116],[19,75,47,10,76,48],[15,54,24,25,55,25],[23,45,15,25,46,16],[13,145,115,3,146,116],[2,74,46,29,75,47],[42,54,24,1,55,25],[23,45,15,28,46,16],[17,145,115],[10,74,46,23,75,47],[10,54,24,35,55,25],[19,45,15,35,46,16],[17,145,115,1,146,116],[14,74,46,21,75,47],[29,54,24,19,55,25],[11,45,15,46,46,16],[13,145,115,6,146,116],[14,74,46,23,75,47],[44,54,24,7,55,25],[59,46,16,1,47,17],[12,151,121,7,152,122],[12,75,47,26,76,48],[39,54,24,14,55,25],[22,45,15,41,46,16],[6,151,121,14,152,122],[6,75,47,34,76,48],[46,54,24,10,55,25],[2,45,15,64,46,16],[17,152,122,4,153,123],[29,74,46,14,75,47],[49,54,24,10,55,25],[24,45,15,46,46,16],[4,152,122,18,153,123],[13,74,46,32,75,47],[48,54,24,14,55,25],[42,45,15,32,46,16],[20,147,117,4,148,118],[40,75,47,7,76,48],[43,54,24,22,55,25],[10,45,15,67,46,16],[19,148,118,6,149,119],[18,75,47,31,76,48],[34,54,24,34,55,25],[20,45,15,61,46,16]],r=function(t,r){var e={};return e.totalCount=t,e.dataCount=r,e},e={};return e.getRSBlocks=function(e,n){var o=function(r,e){switch(e){case g.L:return t[4*(r-1)+0];case g.M:return t[4*(r-1)+1];case g.Q:return t[4*(r-1)+2];case g.H:return t[4*(r-1)+3];default:return}}(e,n);if(void 0===o)throw"bad rs block @ typeNumber:"+e+"/errorCorrectionLevel:"+n;for(var i=o.length/3,a=[],u=0;u<i;u+=1)for(var f=o[3*u+0],c=o[3*u+1],l=o[3*u+2],h=0;h<f;h+=1)a.push(r(c,l));return a},e}(),b=function(){var t=[],r=0,e={getBuffer:function(){return t},getAt:function(r){var e=Math.floor(r/8);return 1==(t[e]>>>7-r%8&1)},put:function(t,r){for(var n=0;n<r;n+=1)e.putBit(1==(t>>>r-n-1&1))},getLengthInBits:function(){return r},putBit:function(e){var n=Math.floor(r/8);t.length<=n&&t.push(0),e&&(t[n]|=128>>>r%8),r+=1}};return e},M=function(t){var r=a,e=t,n={getMode:function(){return r},getLength:function(t){return e.length},write:function(t){for(var r=e,n=0;n+2<r.length;)t.put(o(r.substring(n,n+3)),10),n+=3;n<r.length&&(r.length-n==1?t.put(o(r.substring(n,n+1)),4):r.length-n==2&&t.put(o(r.substring(n,n+2)),7))}},o=function(t){for(var r=0,e=0;e<t.length;e+=1)r=10*r+i(t.charAt(e));return r},i=function(t){if("0"<=t&&t<="9")return t.charCodeAt(0)-"0".charCodeAt(0);throw"illegal char :"+t};return n},x=function(t){var r=u,e=t,n={getMode:function(){return r},getLength:function(t){return e.length},write:function(t){for(var r=e,n=0;n+1<r.length;)t.put(45*o(r.charAt(n))+o(r.charAt(n+1)),11),n+=2;n<r.length&&t.put(o(r.charAt(n)),6)}},o=function(t){if("0"<=t&&t<="9")return t.charCodeAt(0)-"0".charCodeAt(0);if("A"<=t&&t<="Z")return t.charCodeAt(0)-"A".charCodeAt(0)+10;switch(t){case" ":return 36;case"$":return 37;case"%":return 38;case"*":return 39;case"+":return 40;case"-":return 41;case".":return 42;case"/":return 43;case":":return 44;default:throw"illegal char :"+t}};return n},m=function(r){var e=f,n=t.stringToBytes(r),o={getMode:function(){return e},getLength:function(t){return n.length},write:function(t){for(var r=0;r<n.length;r+=1)t.put(n[r],8)}};return o},L=function(r){var e=c,n=t.stringToBytesFuncs.SJIS;if(!n)throw"sjis not supported.";!function(){var t=n("友");if(2!=t.length||38726!=(t[0]<<8|t[1]))throw"sjis not supported."}();var o=n(r),i={getMode:function(){return e},getLength:function(t){return~~(o.length/2)},write:function(t){for(var r=o,e=0;e+1<r.length;){var n=(255&r[e])<<8|255&r[e+1];if(33088<=n&&n<=40956)n-=33088;else{if(!(57408<=n&&n<=60351))throw"illegal char at "+(e+1)+"/"+n;n-=49472}n=192*(n>>>8&255)+(255&n),t.put(n,13),e+=2}if(e<r.length)throw"illegal char at "+(e+1)}};return i},D=function(){var t=[],r={writeByte:function(r){t.push(255&r)},writeShort:function(t){r.writeByte(t),r.writeByte(t>>>8)},writeBytes:function(t,e,n){e=e||0,n=n||t.length;for(var o=0;o<n;o+=1)r.writeByte(t[o+e])},writeString:function(t){for(var e=0;e<t.length;e+=1)r.writeByte(t.charCodeAt(e))},toByteArray:function(){return t},toString:function(){var r="";r+="[";for(var e=0;e<t.length;e+=1)e>0&&(r+=","),r+=t[e];return r+="]"}};return r},S=function(t){var r=t,e=0,n=0,o=0,i={read:function(){for(;o<8;){if(e>=r.length){if(0==o)return-1;throw"unexpected end of file./"+o}var t=r.charAt(e);if(e+=1,"="==t)return o=0,-1;t.match(/^\s$/)||(n=n<<6|a(t.charCodeAt(0)),o+=6)}var i=n>>>o-8&255;return o-=8,i}},a=function(t){if(65<=t&&t<=90)return t-65;if(97<=t&&t<=122)return t-97+26;if(48<=t&&t<=57)return t-48+52;if(43==t)return 62;if(47==t)return 63;throw"c:"+t};return i},I=function(t,r,e){for(var n=function(t,r){var e=t,n=r,o=new Array(t*r),i={setPixel:function(t,r,n){o[r*e+t]=n},write:function(t){t.writeString("GIF87a"),t.writeShort(e),t.writeShort(n),t.writeByte(128),t.writeByte(0),t.writeByte(0),t.writeByte(0),t.writeByte(0),t.writeByte(0),t.writeByte(255),t.writeByte(255),t.writeByte(255),t.writeString(","),t.writeShort(0),t.writeShort(0),t.writeShort(e),t.writeShort(n),t.writeByte(0);var r=a(2);t.writeByte(2);for(var o=0;r.length-o>255;)t.writeByte(255),t.writeBytes(r,o,255),o+=255;t.writeByte(r.length-o),t.writeBytes(r,o,r.length-o),t.writeByte(0),t.writeString(";")}},a=function(t){for(var r=1<<t,e=1+(1<<t),n=t+1,i=u(),a=0;a<r;a+=1)i.add(String.fromCharCode(a));i.add(String.fromCharCode(r)),i.add(String.fromCharCode(e));var f,c,g,l=D(),h=(f=l,c=0,g=0,{write:function(t,r){if(t>>>r!=0)throw"length over";for(;c+r>=8;)f.writeByte(255&(t<<c|g)),r-=8-c,t>>>=8-c,g=0,c=0;g|=t<<c,c+=r},flush:function(){c>0&&f.writeByte(g)}});h.write(r,n);var s=0,v=String.fromCharCode(o[s]);for(s+=1;s<o.length;){var d=String.fromCharCode(o[s]);s+=1,i.contains(v+d)?v+=d:(h.write(i.indexOf(v),n),i.size()<4095&&(i.size()==1<<n&&(n+=1),i.add(v+d)),v=d)}return h.write(i.indexOf(v),n),h.write(e,n),h.flush(),l.toByteArray()},u=function(){var t={},r=0,e={add:function(n){if(e.contains(n))throw"dup key:"+n;t[n]=r,r+=1},size:function(){return r},indexOf:function(r){return t[r]},contains:function(r){return void 0!==t[r]}};return e};return i}(t,r),o=0;o<r;o+=1)for(var i=0;i<t;i+=1)n.setPixel(i,o,e(i,o));var a=D();n.write(a);for(var u=function(){var t=0,r=0,e=0,n="",o={},i=function(t){n+=String.fromCharCode(a(63&t))},a=function(t){if(t<0);else{if(t<26)return 65+t;if(t<52)return t-26+97;if(t<62)return t-52+48;if(62==t)return 43;if(63==t)return 47}throw"n:"+t};return o.writeByte=function(n){for(t=t<<8|255&n,r+=8,e+=1;r>=6;)i(t>>>r-6),r-=6},o.flush=function(){if(r>0&&(i(t<<6-r),t=0,r=0),e%3!=0)for(var o=3-e%3,a=0;a<o;a+=1)n+="="},o.toString=function(){return n},o}(),f=a.toByteArray(),c=0;c<f.length;c+=1)u.writeByte(f[c]);return u.flush(),"data:image/gif;base64,"+u};return t}();qrcode.stringToBytesFuncs["UTF-8"]=function(t){return function(t){for(var r=[],e=0;e<t.length;e++){var n=t.charCodeAt(e);n<128?r.push(n):n<2048?r.push(192|n>>6,128|63&n):n<55296||n>=57344?r.push(224|n>>12,128|n>>6&63,128|63&n):(e++,n=65536+((1023&n)<<10|1023&t.charCodeAt(e)),r.push(240|n>>18,128|n>>12&63,128|n>>6&63,128|63&n))}return r}(t)}

  function makeMatrix(text, ecl){
    var txt = (text == null) ? QR_URL : String(text);
    var levels = ecl ? [String(ecl).toUpperCase()] : ['H', 'M', 'L'];
    var lastErr = null;
    try{ qrcode.stringToBytes = qrcode.stringToBytesFuncs['UTF-8']; }catch(eU){}
    for(var i = 0; i < levels.length; i++){
      try{
        var q = qrcode(0, levels[i]);
        q.addData(txt);
        q.make();
        var n = q.getModuleCount(), rows = [], r, c;
        for(r = 0; r < n; r++){
          var s = '';
          for(c = 0; c < n; c++) s += q.isDark(r, c) ? '1' : '0';
          rows.push(s);
        }
        return { n: n, version: (n - 17) / 4, ecl: levels[i], rows: rows };
      }catch(e){ lastErr = e; }
    }
    return null;
  }

  /* ---------- 상태 ---------- */
  var openState = false, lastSrc = '', inited = false, openedAt = 0;
  var hintTimer = 0, tryTimer = 0, tryN = 0, visWired = false, keyWired = false, scrollWired = false;
  var lpTimer = 0, lpState = { down: false, fired: false }, lpSX = 0, lpSY = 0, lpFiredAt = 0;
  var faceImg = null, faceOk = false, brightOn = false;

  /* ---------- CSS ---------- */
  function cssText(){
    return '' +
      /* ① 헤더 ▦ QR 뱃지 — .jblogo 옆 · 평소 조용, 5초마다 살짝 반짝 */
      '#v341QrBadge.v341qrb{flex:0 0 auto;order:0;display:inline-flex;align-items:center;justify-content:center;gap:2px;height:24px;min-height:0;min-width:0;padding:0 6px;margin:0;box-sizing:border-box;border:1.5px solid #E7C978;border-radius:999px;background:linear-gradient(180deg,#FFF3C4,#FFE38A);color:#3a2a05;font-family:Pretendard,system-ui,sans-serif;font-size:9.5px;font-weight:900;letter-spacing:-.2px;line-height:1;white-space:nowrap;cursor:pointer;-webkit-tap-highlight-color:transparent;animation:v341Pulse 5s ease-in-out 1.4s infinite}' +
      '#v341QrBadge.v341qrb:active{filter:brightness(.93)}' +
      '#v341QrBadge.v341qrb.v341paused{animation-play-state:paused}' +
      '@keyframes v341Pulse{0%,84%,100%{box-shadow:0 0 0 0 rgba(255,170,30,0);transform:scale(1)}88%{box-shadow:0 0 0 4px rgba(255,170,30,.45);transform:scale(1.1)}94%{box-shadow:0 0 0 8px rgba(255,170,30,0);transform:scale(1)}}' +
      '@media (max-width:430px){#v341QrBadge.v341qrb{height:22px;padding:0 4px;font-size:8.5px;gap:1px}}' +
      '@media (max-width:360px){#v341QrBadge.v341qrb{padding:0 3px;font-size:8px;letter-spacing:-.4px}}' +
      /* ② 로고 롱프레스 — 글자 선택 메뉴 막기 */
      '.brandline .jblogo{-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}' +
      /* ④ 첫 실행 말풍선 */
      '.v341qrHint{position:fixed;left:12px;top:64px;z-index:1200;max-width:min(74vw,244px);margin:0;padding:9px 12px;border:1.5px solid #E7C978;border-radius:14px;background:#FFFDF4;color:#3a2a05;font-family:Pretendard,system-ui,sans-serif;font-size:11.5px;font-weight:800;line-height:1.42;text-align:left;box-shadow:0 8px 22px rgba(68,44,4,.26);cursor:pointer;animation:v341HintIn .42s cubic-bezier(.3,1.5,.5,1) both;-webkit-tap-highlight-color:transparent}' +
      '.v341qrHint[hidden]{display:none!important}' +
      '.v341qrHint::before{content:"";position:absolute;left:18px;top:-7px;width:12px;height:12px;border-left:1.5px solid #E7C978;border-top:1.5px solid #E7C978;background:#FFFDF4;transform:rotate(45deg);border-radius:2px 0 0 0}' +
      '@keyframes v341HintIn{0%{opacity:0;transform:translateY(-8px) scale(.86)}100%{opacity:1;transform:none}}' +
      /* ③ QR 화면 */
      '.v341qrM{position:fixed;inset:0;z-index:3300;display:flex;align-items:center;justify-content:center;padding:10px;box-sizing:border-box;background:rgba(26,18,4,.76)}' +   /* v413 ⚡ 전체 화면 덮개 blur(3px) 제거 · alpha 보정 */
      '.v341qrM[hidden]{display:none!important}' +
      '.v341qrCard{position:relative;width:min(94vw,382px);max-height:calc(100vh - 16px);max-height:calc(100dvh - 16px);overflow-y:auto;box-sizing:border-box;padding:10px 12px 14px;border-radius:26px;border:2px solid #F1D992;background:#FFF9E8;color:#3a2a05;text-align:center;font-family:Pretendard,system-ui,sans-serif;box-shadow:0 24px 60px rgba(40,25,0,.42);animation:v341CardIn .26s ease-out both}' +
      '@keyframes v341CardIn{0%{opacity:0;transform:translateY(16px) scale(.95)}100%{opacity:1;transform:none}}' +
      '.v341qrX{position:absolute;right:10px;top:10px;z-index:3;width:32px;height:32px;border:0;border-radius:50%;background:rgba(58,42,5,.08);color:#3a2a05;font-family:inherit;font-size:14px;font-weight:900;line-height:1;cursor:pointer}' +
      '.v341qrFly{width:148px;height:148px;margin:2px auto 0;border-radius:24px;overflow:hidden;background:#FDF4CD;box-shadow:0 8px 18px rgba(120,84,10,.16);will-change:transform}' +
      '.v341qrBee{display:block;width:148px;height:148px;object-fit:contain;pointer-events:none;-webkit-user-drag:none}' +
      '.v341qrM.v341play .v341qrFly{animation:v341FlyIn .95s cubic-bezier(.22,.9,.3,1) both}' +
      '.v341qrM.v341play .v341qrBee{animation:v341Bob 2.4s ease-in-out .95s infinite}' +
      '@keyframes v341FlyIn{0%{opacity:0;transform:translate(-46px,52px) rotate(-14deg) scale(.5)}55%{opacity:1;transform:translate(7px,-6px) rotate(3deg) scale(1.04)}78%{transform:translate(-2px,1px) rotate(-1deg) scale(.99)}100%{opacity:1;transform:none}}' +
      '@keyframes v341Bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-4px)}}' +
      '.v341qrTtl{margin:6px 0 8px;font-size:17px;font-weight:900;line-height:1.3;letter-spacing:-.3px;color:#3a2a05}' +
      '.v341qrFrame{display:inline-block;padding:0;border-radius:18px;background:#FFF9E8;box-shadow:0 0 0 1.5px #EAD7A0,0 8px 20px rgba(120,84,10,.16);line-height:0;overflow:hidden}' +
      '.v341qrCv{display:block;width:min(86vw,314px);height:min(86vw,314px);border-radius:18px}' +
      '.v341qrGuide{margin:10px 0 3px;font-size:12.5px;font-weight:800;line-height:1.4;color:#6b4a12}' +
      '.v341qrLink{display:inline-block;margin:0 0 11px;font-size:13px;font-weight:900;letter-spacing:.1px;color:#b45309;text-decoration:underline;text-underline-offset:2px;word-break:break-all}' +
      '.v341qrClose{display:block;width:100%;height:44px;border:0;border-radius:15px;background:#3a2a05;color:#FFF3D0;font-family:inherit;font-size:14px;font-weight:900;letter-spacing:-.2px;cursor:pointer}' +
      '.v341qrClose:active{filter:brightness(1.15)}' +
      /* v365 (#21): 공유하기 · 링크 복사 버튼 (닫기 위) */
      '.v341qrActs{display:flex;gap:8px;margin:0 0 8px}' +
      '.v341qrAct{flex:1 1 0;min-width:0;height:44px;padding:0 8px;border-radius:15px;border:1.5px solid #E2C675;background:#FFFDF4;color:#3a2a05;font-family:inherit;font-size:13px;font-weight:900;letter-spacing:-.2px;white-space:nowrap;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
      '.v341qrAct.v341qrShare{border-color:#D9A400;background:#FFD43B;color:#2A1C00}' +
      '.v341qrAct:active{filter:brightness(.95)}' +
      '@media (max-width:380px){.v341qrCard{padding:8px 8px 12px}.v341qrFly,.v341qrBee{width:132px;height:132px}}' +
      '@media (max-height:640px){.v341qrFly,.v341qrBee{width:104px;height:104px}.v341qrCard{padding-top:6px}}' +
      '.v341qrSet{grid-column:1/-1}' +
      '@media (prefers-reduced-motion:reduce){#v341QrBadge.v341qrb{animation:none!important}.v341qrM.v341play .v341qrFly,.v341qrM.v341play .v341qrBee,.v341qrHint,.v341qrCard{animation:none!important}}';
  }
  function injectCss(){
    try{
      if(el('v341QrCss')) return true;
      var st = document.createElement('style'); st.id = 'v341QrCss';
      st.textContent = cssText();
      (document.head || document.documentElement).appendChild(st);
      return true;
    }catch(e){ return false; }
  }

  /* ---------- ① 헤더 ▦ QR 뱃지 ---------- */
  function badgeClick(ev){ stop(ev); openQr('badge'); return true; }
  function ensureBadge(){
    try{
      if(el('v341QrBadge')) return true;
      var bl = qs('.brandline'); if(!bl) return false;
      var b = document.createElement('button');
      b.type = 'button'; b.id = 'v341QrBadge'; b.className = 'v341qrb';
      b.textContent = '▦ QR';
      b.setAttribute('aria-label', t('aria')); b.title = t('aria');
      on(b, 'click', badgeClick);
      var pro = el('proBtn'), logo = qs('.jblogo', bl);
      var anchor = (pro && pro.parentNode === bl) ? pro : logo;
      if(anchor && anchor.parentNode === bl) bl.insertBefore(b, anchor.nextSibling);
      else bl.appendChild(b);
      return true;
    }catch(e){ return false; }
  }
  function visibilityWiring(){
    try{
      if(visWired) return false;
      visWired = true;
      var b0 = el('v341QrBadge');
      if(document.hidden && b0 && b0.classList) b0.classList.add('v341paused');
      on(document, 'visibilitychange', function(){
        var b = el('v341QrBadge'); if(!b || !b.classList) return;
        if(document.hidden) b.classList.add('v341paused'); else b.classList.remove('v341paused');
      });
      return true;
    }catch(e){ return false; }
  }

  /* ---------- ② 로고 길게 누르기 (~600ms) ---------- */
  function lpCancelTimer(){
    try{ if(lpTimer){ clearTimeout(lpTimer); lpTimer = 0; } }catch(e){}
  }
  function lpDown(ev){
    try{
      if(ev && ev.button != null && ev.button !== 0) return false;
      lpCancelTimer();
      lpState.fired = false; lpState.down = true;
      lpSX = (ev && ev.clientX) || 0; lpSY = (ev && ev.clientY) || 0;
      lpTimer = setTimeout(function(){
        lpTimer = 0;
        if(!lpState.down) return;
        lpState.fired = true; lpFiredAt = nowMs();
        openQr('logo');
      }, LP_MS);
      return true;
    }catch(e){ return false; }
  }
  function lpMove(ev){
    if(!lpState.down) return false;
    var dx = ((ev && ev.clientX) || 0) - lpSX, dy = ((ev && ev.clientY) || 0) - lpSY;
    if((dx * dx + dy * dy) > (MOVE_PX * MOVE_PX)){ lpState.down = false; lpCancelTimer(); }
    return true;
  }
  function lpUp(){
    var fired = !!lpState.fired;
    lpState.down = false; lpCancelTimer();
    return fired;
  }
  function lpCancel(){
    lpState.down = false; lpState.fired = false; lpCancelTimer();
    return true;
  }
  function wireLogoLongPress(){
    try{
      var logo = qs('.jblogo'); if(!logo) return false;
      if(logo.__v341lpWired) return true;
      logo.__v341lpWired = true;
      if(typeof window !== 'undefined' && window.PointerEvent){
        on(logo, 'pointerdown', lpDown); on(logo, 'pointermove', lpMove);
        on(logo, 'pointerup', lpUp); on(logo, 'pointercancel', lpCancel); on(logo, 'pointerleave', lpCancel);
      } else {
        on(logo, 'touchstart', lpDown); on(logo, 'touchmove', lpMove); on(logo, 'touchend', lpUp); on(logo, 'touchcancel', lpCancel);
        on(logo, 'mousedown', lpDown); on(logo, 'mousemove', lpMove); on(logo, 'mouseup', lpUp); on(logo, 'mouseleave', lpCancel);
      }
      on(logo, 'click', function(ev){
        if(lpState.fired || (lpFiredAt && (nowMs() - lpFiredAt) < 800)){
          lpState.fired = false; lpFiredAt = 0;
          stop(ev);
        }
      }, true);
      on(logo, 'contextmenu', function(ev){ stop(ev); });
      return true;
    }catch(e){ return false; }
  }

  /* ---------- ③ QR 화면 (모달) ---------- */
  function mk(tag, id, cls){
    var e = document.createElement(tag);
    if(id) e.id = id;
    if(cls) e.className = cls;
    return e;
  }
  function ensureModal(){
    try{
      if(el('v341QrModal')) return true;
      if(!document.body || !document.createElement) return false;
      var m = mk('div', 'v341QrModal', 'v341qrM');
      m.hidden = true;
      m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'true'); m.setAttribute('aria-labelledby', 'v341QrTitle');
      var card = mk('div', 'v341QrCard', 'v341qrCard');
      var xb = mk('button', 'v341QrX', 'v341qrX'); xb.type = 'button'; xb.textContent = '✕';
      var fly = mk('div', 'v341QrFly', 'v341qrFly');
      var bee = mk('img', 'v341QrBee', 'v341qrBee'); bee.src = BEE_SRC; bee.alt = ''; bee.draggable = false;
      var ttl = mk('h3', 'v341QrTitle', 'v341qrTtl');
      var frame = mk('div', 'v341QrFrame', 'v341qrFrame');
      var cv = mk('canvas', 'v341QrCanvas', 'v341qrCv'); cv.width = BACK; cv.height = BACK;
      var guide = mk('p', 'v341QrGuide', 'v341qrGuide');
      var link = mk('a', 'v341QrLink', 'v341qrLink'); link.href = QR_URL; link.target = '_blank'; link.rel = 'noopener'; link.textContent = QR_URL;
      var cb = mk('button', 'v341QrClose', 'v341qrClose'); cb.type = 'button';
      /* v365 (#21): 공유하기(Android 공유 시트·Web Share API) · 링크 복사 */
      var acts = mk('div', 'v341QrActs', 'v341qrActs');
      var shb = mk('button', 'v341QrShare', 'v341qrAct v341qrShare'); shb.type = 'button';
      var cpb = mk('button', 'v341QrCopy', 'v341qrAct v341qrCopy'); cpb.type = 'button';
      acts.appendChild(shb); acts.appendChild(cpb);
      fly.appendChild(bee); frame.appendChild(cv);
      card.appendChild(xb); card.appendChild(fly); card.appendChild(ttl); card.appendChild(frame);
      card.appendChild(guide); card.appendChild(acts); card.appendChild(link); card.appendChild(cb);
      m.appendChild(card);
      document.body.appendChild(m);
      on(cb, 'click', function(ev){ stop(ev); closeQr(); });
      on(xb, 'click', function(ev){ stop(ev); closeQr(); });
      on(shb, 'click', function(ev){ stop(ev); shareLink(); });
      on(cpb, 'click', function(ev){ stop(ev); copyLink(); });
      on(m, 'click', function(ev){ if(ev && ev.target === m && (nowMs() - openedAt) > 450) closeQr(); });
      if(!keyWired){
        keyWired = true;
        on(document, 'keydown', function(ev){ if(openState && ev && (ev.key === 'Escape' || ev.keyCode === 27)) closeQr(); });
      }
      return true;
    }catch(e){ return false; }
  }
  function applyI18n(){
    try{
      var b = el('v341QrBadge');
      if(b){ b.setAttribute('aria-label', t('aria')); b.title = t('aria'); }
      var x = el('v341QrX'); if(x) x.setAttribute('aria-label', t('close'));
      var ti = el('v341QrTitle'); if(ti) ti.textContent = t('title');
      var g = el('v341QrGuide'); if(g) g.textContent = t('guide');
      var c = el('v341QrClose'); if(c) c.textContent = t('close');
      var sb = el('v341QrShare'); if(sb){ sb.textContent = t('share'); sb.setAttribute('aria-label', t('share')); }
      var cpb = el('v341QrCopy'); if(cpb){ cpb.textContent = t('copyLink'); cpb.setAttribute('aria-label', t('copyLink')); }
      var cv = el('v341QrCanvas'); if(cv) cv.setAttribute('aria-label', t('aria'));
      var h = el('v341QrHint'); if(h){ h.textContent = t('hint'); h.setAttribute('aria-label', t('hint')); }
      var s = el('v341QrSetBtn'); if(s){ s.textContent = t('setRow'); s.setAttribute('aria-label', t('setRow')); }
      return true;
    }catch(e){ return false; }
  }
  function restartFly(){
    try{
      var m = el('v341QrModal'), f = el('v341QrFly');
      if(!m || !f) return false;
      if(m.classList) m.classList.remove('v341play');
      void f.offsetWidth;
      if(m.classList) m.classList.add('v341play');
      return true;
    }catch(e){ return false; }
  }
  function preloadFace(){
    try{
      if(faceImg || typeof Image === 'undefined') return false;
      faceImg = new Image();
      faceImg.onload = function(){ faceOk = true; try{ if(openState) drawQr(); }catch(e){} };
      faceImg.onerror = function(){ faceOk = false; };
      faceImg.src = FACE_SRC;
      return true;
    }catch(e){ return false; }
  }
  function drawFaceFallback(ctx, cx, cy, r){
    try{
      ctx.fillStyle = '#CFE7FC'; ctx.beginPath(); ctx.arc(cx, cy, r, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = '#FFD43B'; ctx.font = '900 ' + Math.round(r * 1.05) + 'px sans-serif';
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText('🐝', cx, cy + Math.round(r * 0.06));
    }catch(e){}
  }
  function drawQr(){
    try{
      var cv = el('v341QrCanvas'); if(!cv || !cv.getContext) return false;
      var ctx = cv.getContext('2d'); if(!ctx) return false;
      var m = makeMatrix(QR_URL, ECL); if(!m) return false;
      var n = m.n, total = n + QZ * 2;
      var S = Number(cv.width) || BACK;
      var cell = Math.floor(S / total), off = Math.floor((S - cell * total) / 2);
      try{ ctx.clearRect(0, 0, S, S); }catch(e0){}
      ctx.fillStyle = CREAM; ctx.fillRect(0, 0, S, S);
      ctx.fillStyle = INK;
      for(var r = 0; r < n; r++){
        var row = m.rows[r];
        for(var c = 0; c < n; c++){
          if(row.charAt(c) === '1') ctx.fillRect(off + (c + QZ) * cell, off + (r + QZ) * cell, cell, cell);
        }
      }
      var cx = S / 2, cy = S / 2, fr = Math.round(cell * FACE_R), ring = Math.round(cell * 0.6);
      if(fr > 0){
        ctx.fillStyle = CREAM;
        ctx.beginPath(); ctx.arc(cx, cy, fr + ring, 0, Math.PI * 2); ctx.fill();
        var drew = false;
        if(faceOk && faceImg){
          try{
            ctx.save(); ctx.beginPath(); ctx.arc(cx, cy, fr, 0, Math.PI * 2); ctx.clip();
            ctx.drawImage(faceImg, cx - fr, cy - fr, fr * 2, fr * 2); ctx.restore();
            drew = true;
          }catch(e1){ drew = false; }
        }
        if(!drew) drawFaceFallback(ctx, cx, cy, fr);
      }
      return true;
    }catch(e){ return false; }
  }
  function setBright(onWant){
    var want = !!onWant;
    try{
      var N = (typeof window !== 'undefined') ? window.AndroidNative : null;
      if(!N) return false;
      if(typeof N.setScreenBrightness === 'function'){ N.setScreenBrightness(want ? 1 : -1); brightOn = want; return true; }
      if(typeof N.setBrightness === 'function'){ N.setBrightness(want ? 100 : -1); brightOn = want; return true; }
    }catch(e){}
    return false;
  }
  function qrToast(msg){
    /* v365 (#21): 전역 토스트 — v234Toast 우선(다른 모듈과 동일) · v215Toast · toast 함수 순 (window.toast 는 #toast 요소라 함수일 때만) */
    try{ if(typeof window.v234Toast === 'function'){ window.v234Toast(msg); return true; } }catch(e0){}
    try{ if(typeof window.v215Toast === 'function'){ window.v215Toast(msg); return true; } }catch(e2){}
    try{ if(typeof window.toast === 'function'){ window.toast(msg); return true; } }catch(e1){}
    return false;
  }
  /* v365 (#21): 링크 복사 — Clipboard API → 옛 복사 방식 순서 */
  function copyLink(){
    var txt = QR_URL;
    function ok(){ qrToast(t('copied')); return true; }
    function failed(){ qrToast(t('copyFail')); return false; }
    try{
      if(typeof navigator !== 'undefined' && navigator.clipboard && typeof navigator.clipboard.writeText === 'function'){
        navigator.clipboard.writeText(txt).then(ok, function(){ legacyCopy(txt) ? ok() : failed(); });
        return true;
      }
    }catch(e0){}
    return legacyCopy(txt) ? ok() : failed();
  }
  function legacyCopy(txt){
    try{
      var ta = document.createElement('textarea');
      ta.value = txt; ta.setAttribute('readonly', '');
      ta.style.position = 'fixed'; ta.style.left = '-9999px'; ta.style.top = '0';
      document.body.appendChild(ta);
      ta.focus(); ta.select();
      try{ ta.setSelectionRange(0, txt.length); }catch(e0){}
      var ok = false;
      try{ ok = !!(document.execCommand && document.execCommand('copy')); }catch(e1){ ok = false; }
      try{ document.body.removeChild(ta); }catch(e2){}
      return ok;
    }catch(e){ return false; }
  }
  /* v365 (#21): 공유하기 — Android 기본 공유 시트(AndroidBridge.shareText · Intent.ACTION_SEND) → Web Share API 순서, 둘 다 없으면 링크 복사로 안내 */
  function shareLink(){
    var msg = t('shareMsg') + '\n' + QR_URL;
    try{
      var AB = (typeof window !== 'undefined') ? (window.AndroidBridge || null) : null;
      if(AB && typeof AB.shareText === 'function'){
        var r = '';
        try{ r = String(AB.shareText(msg, t('title')) || ''); }catch(e0){ r = ''; }
        if(r === 'ok') return true;
      }
    }catch(e1){}
    try{
      if(typeof navigator !== 'undefined' && typeof navigator.share === 'function'){
        navigator.share({ title: t('title'), text: t('shareMsg'), url: QR_URL }).then(function(){}, function(){ /* 취소·실패는 조용히 */ });
        return true;
      }
    }catch(e2){}
    return copyLink();
  }
  function openQr(src){
    try{
      hideHint();
      if(!ensureModal()) return false;
      applyI18n();
      var m = el('v341QrModal'); if(!m) return false;
      m.hidden = false;
      openState = true; lastSrc = src ? String(src) : ''; openedAt = nowMs();
      try{ lsSet(LS_HINT, '1'); }catch(e0){}
      restartFly();
      drawQr();
      setBright(true);
      try{ var cl = el('v341QrClose'); if(cl && cl.focus) cl.focus(); }catch(e1){}
      return true;
    }catch(e){ return false; }
  }
  function closeQr(){
    try{ var m = el('v341QrModal'); if(m) m.hidden = true; }catch(e0){}
    if(openState) setBright(false);
    openState = false; lastSrc = '';
    return true;
  }

  /* ---------- ⚙️ 설정 더보기 「📤 친구에게 June bee 보내기」 ---------- */
  function setClick(ev){
    stop(ev);
    try{ var sm = el('setModal'); if(sm) sm.hidden = true; }catch(e){}
    openQr('settings');
    return true;
  }
  function ensureSetRow(){
    try{
      if(el('v341QrSetBtn')) return true;
      var grid = qs('.v234setgrid'); if(!grid) return false;
      var b = document.createElement('button');
      b.type = 'button'; b.id = 'v341QrSetBtn'; b.className = 'v234setbtn3 v341qrSet';
      b.textContent = t('setRow'); b.setAttribute('aria-label', t('setRow'));
      on(b, 'click', setClick);
      grid.appendChild(b);
      return true;
    }catch(e){ return false; }
  }

  /* ---------- ④ 첫 실행 말풍선 ---------- */
  function hintClick(ev){ stop(ev); hideHint(); openQr('hint'); return true; }
  function ensureHint(){
    try{
      if(el('v341QrHint')) return true;
      if(!document.body) return false;
      var h = document.createElement('button');
      h.type = 'button'; h.id = 'v341QrHint'; h.className = 'v341qrHint'; h.hidden = true;
      on(h, 'click', hintClick);
      document.body.appendChild(h);
      return true;
    }catch(e){ return false; }
  }
  function positionHint(){
    try{
      var h = el('v341QrHint'), lg = qs('.jblogo');
      if(!h || !lg || !lg.getBoundingClientRect) return false;
      var r = lg.getBoundingClientRect();
      var vw = (typeof window !== 'undefined' && window.innerWidth) ? window.innerWidth : 360;
      var bw = h.offsetWidth || 236;
      var left = Math.round(r.left || 0);
      if(left + bw > vw - 8) left = Math.max(8, vw - bw - 8);
      if(left < 8) left = 8;
      var top = Math.round((r.bottom || r.top || 0) + 8);
      h.style.left = left + 'px'; h.style.top = top + 'px';
      return true;
    }catch(e){ return false; }
  }
  function hintBlocked(){
    try{
      var sp = el('jbSplash'); if(sp && !sp.hidden) return true;
      var m1 = el('v271TrManual'), m2 = el('v271AsstManual');
      if((m1 && !m1.hidden) || (m2 && !m2.hidden)) return true;
      var ai = el('aiModal'), cn = el('aiConnectModal'), sm = el('setModal');
      if((ai && !ai.hidden) || (cn && !cn.hidden) || (sm && !sm.hidden)) return true;
      if(openState) return true;
    }catch(e){}
    return false;
  }
  function hideHint(){
    try{ if(hintTimer){ clearTimeout(hintTimer); hintTimer = 0; } }catch(e){}
    var h = el('v341QrHint');
    if(h){ if(h.classList) h.classList.remove('on'); h.hidden = true; }
    return true;
  }
  function showHint(){
    if(lsGet(LS_HINT) === '1') return false;
    if(!ensureHint()) return false;
    var h = el('v341QrHint'); if(!h) return false;
    applyI18n();
    lsSet(LS_HINT, '1');
    positionHint();
    h.hidden = false;
    if(h.classList) h.classList.add('on');
    try{ clearTimeout(hintTimer); }catch(e){}
    hintTimer = setTimeout(hideHint, HINT_MS);
    if(!scrollWired){
      scrollWired = true;
      on(typeof window !== 'undefined' ? window : document, 'scroll', function(){ var x = el('v341QrHint'); if(x && !x.hidden) hideHint(); }, true);
    }
    return true;
  }
  function tryHint(){
    try{ clearTimeout(tryTimer); tryTimer = 0; }catch(e){}
    if(lsGet(LS_HINT) === '1') return false;
    if(hintBlocked()){
      if(tryN < 20){ tryN++; tryTimer = setTimeout(tryHint, 700); }
      return false;
    }
    tryN = 0;
    return showHint();
  }

  /* ---------- init ---------- */
  function init(){
    if(inited) return true;
    inited = true;
    try{ injectCss(); }catch(e0){}
    try{ ensureBadge(); }catch(e1){}
    try{ ensureSetRow(); }catch(e2){}
    try{ ensureHint(); }catch(e3){}
    try{ ensureModal(); }catch(e4){}
    try{ wireLogoLongPress(); }catch(e5){}
    try{ visibilityWiring(); }catch(e6){}
    try{ preloadFace(); }catch(e7){}
    try{ applyI18n(); }catch(e8){}
    try{ tryTimer = setTimeout(tryHint, 900); }catch(e9){}
    return true;
  }

  try{
    if(typeof window !== 'undefined'){
      var API = {
        version: VERSION, URL: QR_URL, LS_HINT: LS_HINT, LP_MS: LP_MS, MOVE_PX: MOVE_PX, HINT_MS: HINT_MS,
        QZ: QZ, BACK: BACK, ECL: ECL, FACE_R: FACE_R, INK: INK, CREAM: CREAM, FACE_SRC: FACE_SRC, BEE_SRC: BEE_SRC,
        init: init, open: openQr, close: closeQr, openQr: openQr, closeQr: closeQr,
        isOpen: function(){ return openState; },
        makeMatrix: makeMatrix, draw: drawQr, render: drawQr,
        ensureBadge: ensureBadge, ensureModal: ensureModal, ensureSetRow: ensureSetRow, ensureHint: ensureHint,
        injectCss: injectCss, applyI18n: applyI18n, badgeClick: badgeClick, setClick: setClick, hintClick: hintClick,
        wireLogo: wireLogoLongPress, lpDown: lpDown, lpMove: lpMove, lpUp: lpUp, lpCancel: lpCancel,
        tryHint: tryHint, showHint: showHint, hideHint: hideHint, hintBlocked: hintBlocked, positionHint: positionHint,
        setBright: setBright, preloadFace: preloadFace, restartFly: restartFly, drawFaceFallback: drawFaceFallback,
        shareLink: shareLink, copyLink: copyLink, legacyCopy: legacyCopy,
        t: t, T: T, lang: lang,
        _state: function(){ return { open: openState, lastSrc: lastSrc, inited: inited, brightOn: brightOn, lpDown: lpState.down, lpFired: lpState.fired, faceOk: faceOk }; }
      };
      window.v341QrShare = API;
      window.jb341 = API;
    }
  }catch(eW){}

  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eInit){}
})();
