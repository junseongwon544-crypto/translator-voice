/* =====================================================================
   v308 🛠️ June bee v308 — 네이티브/데이터만으로는 부족한 부분을 모듈로 보강
     ① v308Detect — 자동 언어 감지(스크립트별) + 라틴 문자는 구글 자동 감지(sl=auto) 위임
     ② v308PhraseLookup — 15개 여행 언어 안전 문장 보정
        · id/ms/ru/ar/hi/tl "땅콩 빼 주세요" → "땅콩 넣지 말아 주세요" 검증 문구
        · tl "덜 달게/덜 맵게" 반전 → "너무 달지/맵지 않게 해 주세요" 검증 문구
        · 15개 언어 "몇 번 버스를 타야 하나요?" → "버스 몇 번호를 타야 하나요?" 검증 문구
        · 땅콩 알레르기 표시는 15개 언어 전부 검증된 문구로 고정
     ③ 📦 현지 택배 — 일본은 여행자용 Airporter · Bounce · LuggAgent · Yamato Hands-Free(영문 웹)로 교체
   ===================================================================== */
(function(){
  'use strict';

  /* ---------------- ① 자동 언어 감지 ---------------- */
  function v308Detect(text){
    var s = String(text == null ? '' : text);
    if(/[\u0E00-\u0E7F]/.test(s)) return 'th';
    if(/[\u0E80-\u0EFF]/.test(s)) return 'lo';
    if(/[\u1000-\u109F]/.test(s)) return 'my';
    if(/[\u1780-\u17FF]/.test(s)) return 'km';
    if(/[\uAC00-\uD7AF\u1100-\u11FF\u3130-\u318F]/.test(s)) return 'ko';
    if(/[\u3040-\u309F\u30A0-\u30FF]/.test(s)) return 'ja';
    if(/[\u4E00-\u9FFF]/.test(s)) return 'zh';
    if(/[\u0900-\u097F]/.test(s)) return 'hi';
    if(/[\u0980-\u09FF]/.test(s)) return 'bn';
    if(/[\u0A00-\u0A7F]/.test(s)) return 'pa';
    if(/[\u0A80-\u0AFF]/.test(s)) return 'gu';
    if(/[\u0B80-\u0BFF]/.test(s)) return 'ta';
    if(/[\u0C00-\u0C7F]/.test(s)) return 'te';
    if(/[\u0C80-\u0CFF]/.test(s)) return 'kn';
    if(/[\u0D00-\u0D7F]/.test(s)) return 'ml';
    if(/[\u0D80-\u0DFF]/.test(s)) return 'si';
    if(/[\u0590-\u05FF]/.test(s)) return 'he';
    if(/[\u0370-\u03FF]/.test(s)) return 'el';
    if(/[\u0530-\u058F]/.test(s)) return 'hy';
    if(/[\u10A0-\u10FF]/.test(s)) return 'ka';
    if(/[\u1200-\u137F]/.test(s)) return 'am';
    if(/[\u0600-\u06FF\u0750-\u077F]/.test(s)){
      if(/[\u0681\u0685\u0696\u069A\u06AB\u067C\u0693\u0699\u0689\u068E\u0691\u0769\u06BC\u06D0]/.test(s)) return 'ps';
      if(/[\u067E\u0686\u0698\u06AF]/.test(s)) return 'fa';
      if(/[\u0679\u0688\u0691\u06BA\u06D2\u06BE\u06D3\u06C3\u06C1]/.test(s)) return 'ur';
      return 'ar';
    }
    if(/[\u0400-\u04FF]/.test(s)){
      var sc = s.toLowerCase();
      if(/[\u0457\u0454\u0491]/.test(sc)) return 'uk';
      if(/[\u0456]/.test(sc)) return /[\u045E\u044B\u044D]/.test(sc) ? 'be' : 'uk';
      if(/[\u045E]/.test(sc)) return 'be';
      if(/[\u04D9\u0493\u049B]/.test(sc)) return 'kk';
      if(/[\u0452\u045B\u045F\u0459\u045A\u0458]/.test(sc)) return 'sr';
      if(/[\u0453\u045C\u0455]/.test(sc)) return 'mk';
      if(/[\u04E9\u04AF]/.test(sc)) return 'mn';
      return 'ru';
    }
    var slow = s.toLowerCase();
    var viStrong = /[đơướờởỡợưừứửữự]/;
    var viMarks = slow.match(/[áàảãạấầẩẫậắằẳẵặéèẻẽẹếềểễệíìỉĩịóòỏõọốồổỗộớờởỡợúùủũụứừửữựýỳỷỹỵ]/g);
    if(viStrong.test(slow) || (viMarks && viMarks.length >= 2)) return 'vi';
    /* 라틴 문자 60여 언어는 글자만으로 구분이 안 되므로 구글 자동 감지(sl=auto)에 맡긴다 */
    return 'auto';
  }
  try{ window.v308Detect = v308Detect; }catch(e1){}

  /* ---------------- ② 15개 여행 언어 안전 문장 보정 ---------------- */
  var V308_SAFE = {
    allergy: {fr:"J'ai une allergie aux arachides", de:"Ich habe eine Erdnussallergie", it:"Ho un'allergia alle arachidi", pt:"Eu tenho alergia a amendoim", id:"Saya memiliki alergi kacang", ms:"Saya mempunyai alahan kacang", ru:"У меня аллергия на арахис", tr:"Fıstık alerjim var", ar:"لدي حساسية من الفول السوداني", hi:"मुझे मूंगफली से एलर्जी है", tl:"May allergy ako sa mani", nl:"Ik heb een pinda-allergie", pl:"Mam alergię na orzeszki ziemne", el:"Έχω μια αλλεργία στα φιστίκια", sv:"Jag har jordnötsallergi"},
    noPeanut: {fr:"S'il vous plaît, n'ajoutez pas de cacahuètes", de:"Bitte keine Erdnüsse hinzufügen", it:"Si prega di non aggiungere arachidi", pt:"Por favor, não adicione amendoim", id:"Tolong jangan tambahkan kacang", ms:"Tolong jangan tambah kacang tanah", ru:"Пожалуйста, не добавляйте арахис", tr:"Lütfen fıstık eklemeyin", ar:"من فضلك لا تضيف الفول السوداني", hi:"कृपया मूंगफली न डालें", tl:"Mangyaring huwag magdagdag ng mani", nl:"Voeg alstublieft geen pinda's toe", pl:"Proszę nie dodawać orzeszków ziemnych", el:"Μην προσθέτετε φιστίκια", sv:"Vänligen tillsätt inte jordnötter"},
    notSweet: {fr:"S'il te plaît, ne le rends pas trop sucré", de:"Bitte nicht zu süß machen", it:"Per favore, non renderlo troppo dolce", pt:"Por favor, não faça isso muito doce", id:"Tolong jangan membuatnya terlalu manis", ms:"Tolong jangan buat terlalu manis", ru:"Пожалуйста, не делай это слишком сладким", tr:"Lütfen çok tatlı yapmayın", ar:"من فضلك لا تجعلها حلوة جدا", hi:"कृपया इसे ज़्यादा मीठा न बनाएं", tl:"Mangyaring huwag gawin itong masyadong matamis", nl:"Maak het alsjeblieft niet te zoet", pl:"Proszę, nie rób tego zbyt słodko", el:"Παρακαλώ μην το κάνετε πολύ γλυκό", sv:"Snälla gör det inte för sött"},
    notSpicy: {fr:"S'il vous plaît, ne le rendez pas trop épicé", de:"Bitte nicht zu scharf machen", it:"Per favore, non renderlo troppo piccante", pt:"Por favor, não deixe isso muito picante", id:"Tolong jangan membuatnya terlalu pedas", ms:"Tolong jangan buat terlalu pedas", ru:"Пожалуйста, не делайте это слишком остро", tr:"Lütfen çok baharatlı yapmayın", ar:"من فضلك لا تجعلها حار جدا", hi:"कृपया इसे ज्यादा मसालेदार न बनायें", tl:"Mangyaring huwag gawin itong masyadong maanghang", nl:"Maak het alsjeblieft niet te pikant", pl:"Proszę, nie rób tego zbyt pikantnie", el:"Παρακαλώ μην το κάνετε πολύ πικάντικο", sv:"Snälla gör det inte för kryddigt"},
    busNo: {fr:"Quel numéro de bus dois-je prendre ?", de:"Welche Busnummer soll ich nehmen?", it:"Che numero di autobus devo prendere?", pt:"Qual número de ônibus devo pegar?", id:"Nomor bus apa yang harus saya ambil?", ms:"Apakah nombor bas yang perlu saya ambil?", ru:"Какой номер автобуса мне следует сесть?", tr:"Hangi otobüs numarasını kullanmalıyım?", ar:"ما رقم الحافلة الذي يجب أن أستقله؟", hi:"मुझे कौन सी बस नंबर लेनी चाहिए?", tl:"Anong numero ng bus ang dapat kong sakyan?", nl:"Welk busnummer moet ik nemen?", pl:"Jaki numer autobusu powinienem wsiąść?", el:"Ποιον αριθμό λεωφορείου να πάρω;", sv:"Vilket bussnummer ska jag ta?"},
    whatIn: {ru:"Какие ингредиенты в нем?"}
  };
  var V308_KEYS = {
    allergy: ['땅콩 알레르기가 있어요','저는 땅콩 알레르기가 있어요','땅콩 알레르기 있어요','저 땅콩 알레르기가 있어요','땅콩 알레르기예요'],
    noPeanut: ['땅콩 빼 주세요','땅콩은 빼 주세요','땅콩은 빼주세요','땅콩은 빼 주세여','땅콩은 빼줘요','땅콩은 빼줘','땅콩은 빼고 주세요','땅콩은 빼고 주세여','땅콩 빼고 주세요','땅콩 빼줘요','땅콩 빼줘','땅콩 빼고 주세여','땅콩 넣지 말아 주세요','땅콩 넣지 마세요','땅콩 넣지 말아주세요'],
    notSweet: ['덜 달게 해 주세요','덜 달게 해 주실 수 있나요','덜 달게 해 주실 수 있어요','덜 달게 해줄 수 있어요','덜 달게 해 주실 수 있어요?','덜 달게 해줘요','덜 달게 해줘','덜 달게','덜달게 해주세요','덜달게 해줘','덜달게 해줘요','이거 덜 달게 해 주세요','이거 덜 달게 해줘요','이거 덜 달게 해줘','이거 덜 달게 해 주세여','이거 덜 달게 해 주실 수 있어요','이거 덜 달게 해 주실 수 있나요','이거 덜 달게','이거 덜달게 해 주세요','너무 달지 않게 해 주세요','너무 달지 않게 해주세요'],
    notSpicy: ['덜 맵게 해 주세요','덜 맵게 해 주실 수 있나요','덜 맵게 해 주실 수 있어요','덜 맵게 해줄 수 있어요','덜맵게','덜 맵게','덜맵게 해줘','덜맵게 해줘요','덜맵게 해주세요','이거 덜 맵게 해 주세요','이거 덜 맵게 해줘요','이거 덜 맵게 해줘','이거 덜 맵게 해 주실 수 있어요','이거 덜 맵게 해 주실 수 있나요','이거 덜 맵게','너무 맵지 않게 해 주세요','너무 맵지 않게 해주세요'],
    busNo: ['몇 번 버스를 타야 하나요?','몇 번 버스를 타야 해요?','몇 번 버스를 타야 하나여','몇 번 버스 타야 하나요?','몇 번 버스를 타야 돼요?','몇 번 버스 타야 해요?','버스 몇 번호를 타야 하나요?','버스 몇 번호를 타야 해요?','버스 몇 번을 타야 하나요?'],
    whatIn: ['이거 뭐 들어 있어요?','이거 안에 뭐가 들어 있어요?','여기 뭐가 들어 있어요?','이거 뭐 들어있어요?']
  };
  function v308Key(s){
    try{ if(window.jb278 && window.jb278.phraseKey) return window.jb278.phraseKey(s); }catch(e2){}
    return String(s == null ? '' : s).toLowerCase().replace(/[\s?!.,。？！~…·'"()\[\]{}:;\-–—]+/g, '');
  }
  var V308_MAP = {};
  (function(){
    for(var g in V308_KEYS){
      if(!Object.prototype.hasOwnProperty.call(V308_KEYS, g)) continue;
      var ks = V308_KEYS[g];
      for(var i = 0; i < ks.length; i++){
        var k = v308Key(ks[i]);
        if(k && !V308_MAP[k]) V308_MAP[k] = V308_SAFE[g];
      }
    }
  })();
  /* v322 ✍️ 영어 단독 "Sure." — 구글 번역의 어색한 직역 「확신하는.」 대신 「네, 물론이죠.」 */
  function v322SureEnKo(q){
    var s = String(q == null ? '' : q).replace(/^[\s"'“”‘’]+|[\s"'“”‘’]+$/g, '').trim().toLowerCase();
    if(!s) return '';
    s = s.replace(/[\s.!?~…]+$/g, '');
    return s === 'sure' ? '네, 물론이죠.' : '';
  }
  function v308PhraseLookup(q, from, to){
    try{
      var srcRaw = String(from == null ? '' : from).toLowerCase();
      var src = srcRaw.slice(0, 2);
      var tgt = String(to == null ? '' : to).toLowerCase().replace('_', '-');
      if(tgt === 'zh-tw' || tgt === 'zh-cn') tgt = 'zh';
      /* v322: 영어 → 한국어 단독 "Sure." 교정 */
      if((src === 'en' || srcRaw === 'auto') && (tgt === 'ko' || tgt.indexOf('ko-') === 0)){
        var v322sure = v322SureEnKo(q);
        if(v322sure) return v322sure;
      }
      if(src !== 'ko') return '';
      var k = v308Key(q);
      if(!k) return '';
      var row = V308_MAP[k];
      if(!row) return '';
      var v = row[tgt];
      if(!v && tgt.indexOf('-') > 0) v = row[tgt.slice(0, 2)];
      return v ? String(v) : '';
    }catch(e3){ return ''; }
  }
  try{ window.v308PhraseLookup = v308PhraseLookup; }catch(e4){}

  /* ---------------- ③ 📦 현지 택배 — 일본 여행자용 서비스 ---------------- */
  function v308PatchParcel(){
    try{
      var v = window.jb215 && window.jb215.v229;
      if(!v || !v.parcelApps || !v.parcel) return false;
      var AP = v.parcelApps, PC = v.parcel;
      AP.airporter = { n:'Airporter — 공항↔호텔 수하물 당일 배송', web:'https://airporter.co.jp/', track:'https://airporter.co.jp/' };
      AP.bounce = { n:'Bounce — 짐 보관·수하물 당일 배송', web:'https://bounce.com/', track:'https://bounce.com/' };
      AP.luggagent = { n:'LuggAgent — 공항·호텔 수하물 당일 배송 (영문)', web:'https://luggagent.com/japan', track:'https://luggagent.com/japan' };
      AP.yamatohf = { n:'Yamato Hands-Free Travel — 야마토 수하물 배송 (영문)', web:'https://www.global-yamato.com/en/hands-free-travel/', track:'https://www.global-yamato.com/en/hands-free-travel/' };
      PC.JP = ['airporter','bounce','luggagent','yamatohf'];
      PC.TH = ['grabex','lalamove'];
      PC.VN = ['grabex','lalamove'];
      PC.TW = ['lalamove'];
      return true;
    }catch(e5){ return false; }
  }
  v308PatchParcel();
  try{ window.v308 = { detect:v308Detect, phraseLookup:v308PhraseLookup, patchParcel:v308PatchParcel, sureEnKo:v322SureEnKo, safeCount:Object.keys(V308_MAP).length }; }catch(e6){}
})();
