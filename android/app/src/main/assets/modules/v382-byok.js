/* =====================================================================
   v382 🔑 개인 API 키(BYOK) 전체 AI 라우팅 (modules/v382-byok.js)
     · v400 (1.0.200 / 400) 107번 B: AI 렌즈 결과가 이미 보이면 개인 키 오류 모달 대신 한 줄 배너(#v382ErrBanner)
     · v347-gems v382-loader 가 불러온다 (index.html 무증가)
     · 대상 5개 AI 기능: AI 튜터 · AI 렌즈(설명·제품 찾기·약국·화장품·면세환급·명소 해설)
                          · 다시 번역 · AI 일기 · AI 코스
     · 개인 키(ai_key_gemini | gemini_key_v1 | ai_key_cloudflare + ai_cf_account_v1)가 있으면
         기기에서 generativelanguage.googleapis.com(또는 api.cloudflare.com)으로 직접 호출
         — 키는 우리 워커·서버로 보내지 않고 로그·오류 문구에도 남기지 않는다
     · 개인 키가 없으면 기존 공용 워커 경로를 그대로 쓴다 (회귀 0)
     · 무료 3단계 잠금 (기산일 = 앱 첫 실행일 jb382_first_open_at, 기존 june_bee_trial_start_ms 재사용):
         1~3일차 (0 <= d < 3): AI 튜터만 즉시 잠금 · AI 렌즈·다시 번역·AI 일기·AI 코스 체험 허용
         4~6일차 (3 <= d < 6): AI 렌즈만 공용 유지 · 다시 번역·AI 일기·AI 코스·AI 튜터 잠금
         7일차~  (d >= 6):     AI 렌즈 포함 5개 전부 잠금
         PRO·프리미엄(개인 키 없음): 공용 워커 유지 (AI 튜터만 v379 3일 체험 후 잠금)
     · 잠금 팝업: 「개인 API 설정이 필요해요」 · [닫기] / [무료 키 연결하기] — 직접 탭하면 횟수 제한 없이 항상
     · 자동 안내 팝업(앱 열기·홈 진입): 키 등록 시 영구 종료 · 1~3일차 하루 1번 · 4일차 이후(잠금 상태) 하루 2번(4시간 간격)
     · 개인 키 호출 실패(401/403/429/할당량/네트워크): 조용히 공용으로 폴백하지 않고 안내 토스트+팝업
         (원하면 [공용 AI로 시도] 버튼으로 사용자가 직접 공용 사용을 고를 수 있다)
     · 실시간 음성인식(STT)은 이 모듈이 건드리지 않는다 (BYOK 제외)
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window === 'undefined') return;
  if (window.jb382Byok) return;
  var VERSION = 382;
  var WORKER = 'https://june-bee-ai.junseongwon544.workers.dev';
  var CF_MODEL = '@cf/meta/llama-3.2-11b-vision-instruct';
  var GEMINI_TEXT_MODELS = ['gemini-3.5-flash-lite', 'gemini-2.5-flash-lite', 'gemini-3.8-flash'];
  var GEMINI_VISION_MODELS = ['gemini-3.8-flash', 'gemini-3.5-flash-lite', 'gemini-2.5-flash-lite'];
  var DAY_MS = 86400000;
  var LOCK_DAYS = 3;        /* 4일차부터 잠금 (0 <= d < 3 은 1~3일차) */
  var LOCK_ALL_DAYS = 6;    /* 7일차부터 AI 렌즈까지 잠금 */
  var NUDGE_GAP_MS = 4 * 3600 * 1000;
  var WORKER_ALLOW_MS = 10 * 60 * 1000;
  var LS_FIRST_OPEN = 'jb382_first_open_at';
  var LS_LEGACY_OPEN = 'june_bee_trial_start_ms';
  var LS_NUDGE_DAY = 'jb382_nudge_day';
  var LS_NUDGE_COUNT = 'jb382_nudge_count';
  var LS_NUDGE_LAST = 'jb382_nudge_last_at';
  var LS_NUDGE_DONE = 'jb382_nudge_done';
  var LS_ALLOW_WORKER = 'jb382_allow_worker_v1';
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];

  function lsGet(k) { try { return String(localStorage.getItem(k) || ''); } catch (e) { return ''; } }
  function lsSet(k, v) { try { localStorage.setItem(k, String(v)); return true; } catch (e) { return false; } }
  function lsDel(k) { try { localStorage.removeItem(k); } catch (e) { } }
  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function normLang(v) {
    var l = String(v || '').toLowerCase().split(/[-_]/)[0];
    if (l === 'kr') l = 'ko';
    return LANGS.indexOf(l) >= 0 ? l : '';
  }
  function lang() {
    try { var a = normLang(window.JB_LANG); if (a) return a; } catch (e0) { }
    try { var b = normLang(lsGet('ui_lang_v1') || lsGet('jb_lang')); if (b) return b; } catch (e1) { }
    try { var c = normLang(document.documentElement && document.documentElement.lang); if (c) return c; } catch (e2) { }
    return 'ko';
  }
  function L(row, vars) {
    var s = row ? String(row[lang()] || row.en || row.ko || '') : '';
    if (vars) { for (var k in vars) { if (Object.prototype.hasOwnProperty.call(vars, k)) s = s.split('{' + k + '}').join(String(vars[k])); } }
    return s;
  }
  function t(key, vars) { return L(T[key] || {}, vars); }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function toast(m) {
    var msg = String(m == null ? '' : m).trim(); if (!msg) return false;
    try { if (typeof window.v234Toast === 'function') { window.v234Toast(msg); return true; } } catch (e0) { }
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(msg); return true; } } catch (e1) { }
    try { var te = el('toast'); if (te) { te.textContent = msg; te.classList.add('on'); return true; } } catch (e2) { }
    return false;
  }

  /* ------------------------------------------------------------------ *
   *  문구 (7개 국어) — 이모지 최소화
   * ------------------------------------------------------------------ */
  var T = {
    needTitle: { ko: '개인 API 설정이 필요해요', en: 'A personal API key is needed', ja: '個人APIの設定が必要です', zh: '需要设置个人 API', th: 'ต้องตั้งค่า API ส่วนตัว', vi: 'Cần cài đặt API cá nhân', es: 'Se necesita configurar tu API personal', ru:'Требуется личный API-ключ.' },
    close: { ko: '닫기', en: 'Close', ja: '閉じる', zh: '关闭', th: 'ปิด', vi: 'Đóng', es: 'Cerrar', ru:'Закрывать' },
    later: { ko: '나중에 보기', en: 'Later', ja: '後で見る', zh: '稍后查看', th: 'ไว้ทีหลัง', vi: 'Để sau', es: 'Ver después', ru:'Позже' },
    connectFree: { ko: '무료 키 연결하기', en: 'Connect a free key', ja: '無料キーをつなぐ', zh: '连接免费密钥', th: 'เชื่อมคีย์ฟรี', vi: 'Kết nối khóa miễn phí', es: 'Conectar clave gratis', ru:'Подключить бесплатный ключ' },
    connectFree1m: { ko: '1분 만에 무료 연결', en: 'Connect free in 1 min', ja: '1分で無料接続', zh: '1 分钟免费连接', th: 'เชื่อมฟรีใน 1 นาที', vi: 'Kết nối miễn phí 1 phút', es: 'Conectar gratis en 1 min', ru:'Подключитесь бесплатно за 1 минуту' },
    tryPublic: { ko: '공용 AI로 시도', en: 'Try shared AI', ja: '共有AIで試す', zh: '用公共 AI 重试', th: 'ลองใช้ AI ส่วนกลาง', vi: 'Thử AI dùng chung', es: 'Probar con IA compartida', ru:'Попробуйте общий ИИ' },
    tryPublicToast: { ko: '공용 AI로 다시 시도해 주세요', en: 'Please try again with the shared AI', ja: '共有AIでもう一度お試しください', zh: '请用公共 AI 再试一次', th: 'โปรดลองอีกครั้งด้วย AI ส่วนกลาง', vi: 'Hãy thử lại bằng AI dùng chung', es: 'Inténtalo de nuevo con la IA compartida', ru:'Пожалуйста, попробуйте еще раз с общим AI.' },
    errToast: { ko: '개인 API 키 오류 또는 한도 초과 — 설정에서 확인해 주세요', en: 'Personal API key error or limit reached — please check in Settings', ja: '個人APIキーのエラーまたは上限超過 — 設定で確認してください', zh: '个人 API 密钥错误或超出限额 — 请在设置中检查', th: 'คีย์ API ส่วนตัวผิดพลาดหรือเกินโควตา — โปรดตรวจสอบในการตั้งค่า', vi: 'Lỗi khóa API cá nhân hoặc vượt hạn mức — vui lòng kiểm tra trong Cài đặt', es: 'Error de la clave API personal o límite superado — revísalo en Ajustes', ru:'Ошибка личного ключа API или достигнут предел — проверьте в настройках.' },
    errBanner: { ko: '개인 API 키 오류 또는 한도 초과 — 설정 확인', en: 'Personal API key error or limit reached — check Settings', ja: '個人APIキーのエラーまたは上限超過 — 設定を確認', zh: '个人 API 密钥错误或超出限额 — 请检查设置', th: 'คีย์ API ส่วนตัวผิดพลาดหรือเกินโควตา — ตรวจสอบการตั้งค่า', vi: 'Lỗi khóa API cá nhân hoặc vượt hạn mức — kiểm tra Cài đặt', es: 'Error de la clave API personal o límite superado — revisa Ajustes', ru:'Ошибка личного ключа API или достигнут предел — проверьте настройки.' },
    errSettings: { ko: '설정', en: 'Settings', ja: '設定', zh: '设置', th: 'ตั้งค่า', vi: 'Cài đặt', es: 'Ajustes', ru:'Настройки' },
    errBody: { ko: '개인 키로 호출하지 못했어요. 키와 사용 한도를 확인해 주세요.', en: 'Could not call with your personal key. Please check the key and its usage limit.', ja: '個人キーで呼び出せませんでした。キーと利用上限を確認してください。', zh: '无法使用个人密钥调用。请检查密钥和使用限额。', th: 'เรียกด้วยคีย์ส่วนตัวไม่สำเร็จ โปรดตรวจสอบคีย์และโควตาการใช้งาน', vi: 'Không thể gọi bằng khóa cá nhân. Vui lòng kiểm tra khóa và hạn mức sử dụng.', es: 'No se pudo llamar con tu clave personal. Revisa la clave y su límite de uso.', ru:'Не удалось позвонить с помощью личного ключа. Пожалуйста, проверьте ключ и лимит его использования.' },
    errBodyPublic: { ko: '개인 키로 호출하지 못했어요. 키와 사용 한도를 확인해 주세요. 공용 AI로 다시 시도할 수 있어요.', en: 'Could not call with your personal key. Check the key and its limit — or try again with the shared AI.', ja: '個人キーで呼び出せませんでした。キーと利用上限を確認するか、共有AIでもう一度お試しください。', zh: '无法使用个人密钥调用。请检查密钥和限额，或用公共 AI 再试一次。', th: 'เรียกด้วยคีย์ส่วนตัวไม่สำเร็จ โปรดตรวจสอบคีย์และโควตา หรือลองอีกครั้งด้วย AI ส่วนกลาง', vi: 'Không thể gọi bằng khóa cá nhân. Hãy kiểm tra khóa và hạn mức, hoặc thử lại bằng AI dùng chung.', es: 'No se pudo llamar con tu clave personal. Revisa la clave y el límite, o inténtalo con la IA compartida.', ru:'Не удалось позвонить с помощью личного ключа. Проверьте ключ и его лимит — или повторите попытку с общим ИИ.' },
    /* 잠금 팝업 기능별 안내 */
    lockLens: { ko: 'AI 렌즈를 쓰려면 개인 Gemini API 키를 연결해 주세요.', en: 'Connect your personal Gemini API key to use AI lens.', ja: 'AIレンズを使うには個人のGemini APIキーを接続してください。', zh: '要使用 AI 镜头，请连接个人 Gemini API 密钥。', th: 'เชื่อมต่อคีย์ Gemini API ส่วนตัวเพื่อใช้เลนส์ AI', vi: 'Kết nối khóa Gemini API cá nhân để dùng Ống kính AI.', es: 'Conecta tu clave de Gemini API personal para usar Lente IA.', ru:'Подключите свой личный ключ API Gemini, чтобы использовать объектив AI.' },
    lockRetranslate: { ko: '다시 번역을 쓰려면 개인 Gemini API 키를 연결해 주세요.', en: 'Connect your personal Gemini API key to use Re-translate.', ja: '再翻訳を使うには個人のGemini APIキーを接続してください。', zh: '要使用重新翻译，请连接个人 Gemini API 密钥。', th: 'เชื่อมต่อคีย์ Gemini API ส่วนตัวเพื่อใช้แปลใหม่', vi: 'Kết nối khóa Gemini API cá nhân để dùng Dịch lại.', es: 'Conecta tu clave de Gemini API personal para usar Re-traducir.', ru:'Подключите свой личный ключ API Gemini, чтобы использовать Re-translate.' },
    lockDiary: { ko: 'AI 일기를 쓰려면 개인 Gemini API 키를 연결해 주세요.', en: 'Connect your personal Gemini API key to use AI diary.', ja: 'AI日記を使うには個人のGemini APIキーを接続してください。', zh: '要使用 AI 日记，请连接个人 Gemini API 密钥。', th: 'เชื่อมต่อคีย์ Gemini API ส่วนตัวเพื่อใช้ไดอารี่ AI', vi: 'Kết nối khóa Gemini API cá nhân để dùng Nhật ký AI.', es: 'Conecta tu clave de Gemini API personal para usar Diario IA.', ru:'Подключите свой личный ключ API Gemini, чтобы использовать дневник AI.' },
    lockCourse: { ko: 'AI 코스를 쓰려면 개인 Gemini API 키를 연결해 주세요.', en: 'Connect your personal Gemini API key to use AI course.', ja: 'AIコースを使うには個人のGemini APIキーを接続してください。', zh: '要使用 AI 路线，请连接个人 Gemini API 密钥。', th: 'เชื่อมต่อคีย์ Gemini API ส่วนตัวเพื่อใช้เส้นทาง AI', vi: 'Kết nối khóa Gemini API cá nhân để dùng Lộ trình AI.', es: 'Conecta tu clave de Gemini API personal para usar Ruta IA.', ru:'Подключите свой личный ключ API Gemini, чтобы использовать курс AI.' },
    lockTutor: { ko: 'AI 튜터를 쓰려면 개인 Gemini API 키를 연결해 주세요.', en: 'Connect your personal Gemini API key to use the AI tutor.', ja: 'AIチューターを使うには個人のGemini APIキーを接続してください。', zh: '要使用 AI 导师，请连接个人 Gemini API 密钥。', th: 'เชื่อมต่อคีย์ Gemini API ส่วนตัวเพื่อใช้ AI ติวเตอร์', vi: 'Kết nối khóa Gemini API cá nhân để dùng AI gia sư.', es: 'Conecta tu clave de Gemini API personal para usar el tutor de IA.', ru:'Подключите свой личный ключ API Gemini, чтобы использовать наставника по искусственному интеллекту.' },
    /* 자동 안내 1 (1~3일차 · 하루 1번) */
    n1title: { ko: '무료 AI 체험 중이에요 (D-{d})', en: 'Free AI trial (D-{d})', ja: '無料AI体験中です (D-{d})', zh: '免费 AI 体验中 (D-{d})', th: 'กำลังทดลองใช้ AI ฟรี (D-{d})', vi: 'Đang dùng thử AI miễn phí (D-{d})', es: 'Prueba de IA gratuita (D-{d})', ru:'Бесплатная пробная версия ИИ (D-{d})' },
    n1l1: { ko: '지금은 AI 렌즈·다시 번역·AI 일기·AI 코스를 체험으로 쓰고 계세요.', en: 'Right now you can try AI lens, Re-translate, AI diary and AI course as a free trial.', ja: '今はAIレンズ・再翻訳・AI日記・AIコースを無料体験で使えます。', zh: '现在可以免费体验 AI 镜头、重新翻译、AI 日记和 AI 路线。', th: 'ตอนนี้คุณกำลังทดลองใช้เลนส์ AI · แปลใหม่ · ไดอารี่ AI · เส้นทาง AI', vi: 'Hiện bạn đang dùng thử miễn phí Ống kính AI · Dịch lại · Nhật ký AI · Lộ trình AI.', es: 'Ahora estás probando gratis Lente IA, Re-traducir, Diario IA y Ruta IA.', ru:'Прямо сейчас вы можете попробовать AI Lens, Re-translate, AI дневник и курс AI в качестве бесплатной пробной версии.' },
    n1l2: { ko: '4일째부터는 무료 구글 키를 한 번만 연결해 두셔야 끊김 없이 계속 0원으로 쓸 수 있어요.', en: 'From day 4, connect a free Google key once so you can keep using them at 0 cost without interruption.', ja: '4日目からも0円で途切れず使い続けるには、無料のGoogleキーを一度だけつないでください。', zh: '从第 4 天起，只需连接一次免费的 Google 密钥，就能继续 0 元使用。', th: 'ตั้งแต่วันที่ 4 เชื่อมต่อคีย์ Google ฟรีเพียงครั้งเดียวเพื่อใช้ต่อได้ไม่มีสะดุด', vi: 'Từ ngày thứ 4, chỉ cần kết nối một lần khóa Google miễn phí để tiếp tục dùng 0 đồng không gián đoạn.', es: 'Desde el día 4, conecta una vez una clave gratuita de Google para seguir usándolas a 0 sin cortes.', ru:'Начиная с четвертого дня, подключите бесплатный ключ Google один раз, чтобы вы могли продолжать использовать его без перерыва по цене 0.' },
    n1l3: { ko: '1분이면 발급 끝나고, 카드 등록이나 결제는 필요 없어요.', en: 'It takes about a minute — no card or payment needed.', ja: '発行は1分ほど、カード登録や支払いは不要です。', zh: '1 分钟即可获取，无需绑卡或付款。', th: 'ใช้เวลาประมาณ 1 นาที ไม่ต้องผูกบัตรหรือชำระเงิน', vi: 'Mất khoảng 1 phút, không cần thẻ hay thanh toán.', es: 'Se consigue en un minuto, sin tarjeta ni pago.', ru:'Это занимает около минуты — ни карта, ни оплата не нужны.' },
    /* 자동 안내 2 (4~6일차 · 하루 2번) */
    n2title: { ko: '3일 체험이 끝났어요', en: 'Your 3-day trial has ended', ja: '3日間の体験が終了しました', zh: '3 天体验已结束', th: 'ครบ 3 วันทดลองใช้แล้ว', vi: 'Hết 3 ngày dùng thử', es: 'Terminó la prueba de 3 días', ru:'Ваш трехдневный пробный период закончился' },
    n2l1: { ko: 'AI 렌즈는 6일차까지 계속 쓸 수 있어요.', en: 'AI lens stays available through day 6.', ja: 'AIレンズは6日目まで引き続き使えます。', zh: 'AI 镜头可用到第 6 天。', th: 'เลนส์ AI ใช้ได้ต่อจนถึงวันที่ 6', vi: 'Ống kính AI vẫn dùng được đến ngày 6.', es: 'Lente IA sigue disponible hasta el día 6.', ru:'Объектив AI будет доступен в течение 6 дней.' },
    n2l2: { ko: '다시 번역 · AI 일기 · AI 코스 · AI 튜터를 계속 쓰려면 무료 구글 키를 연결해 주세요.', en: 'To keep using Re-translate, AI diary, AI course and AI tutor, connect a free Google key.', ja: '再翻訳・AI日記・AIコース・AIチューターを続けて使うには、無料のGoogleキーをつないでください。', zh: '要继续使用重新翻译、AI 日记、AI 路线和 AI 导师，请连接免费的 Google 密钥。', th: 'หากต้องการใช้ แปลใหม่ · ไดอารี่ AI · เส้นทาง AI · ติวเตอร์ AI ต่อ โปรดเชื่อมคีย์ Google ฟรี', vi: 'Để tiếp tục dùng Dịch lại · Nhật ký AI · Lộ trình AI · Gia sư AI, hãy kết nối khóa Google miễn phí.', es: 'Para seguir usando Re-traducir, Diario IA, Ruta IA y Tutor IA, conecta una clave gratuita de Google.', ru:'Чтобы продолжать использовать Re-translate, AI-дневник, AI-курс и AI-репетитор, подключите бесплатный ключ Google.' },
    n2l3: { ko: '결제 없이 평생 무료로 쓸 수 있고, 1분이면 끝나요.', en: 'Free forever with no payment — it takes about a minute.', ja: '支払いなしでずっと無料、1分で終わります。', zh: '无需付款，永久免费，1 分钟即可完成。', th: 'ใช้ฟรีตลอดไปไม่ต้องจ่าย ใช้เวลา 1 นาที', vi: 'Miễn phí mãi mãi không cần thanh toán, chỉ khoảng 1 phút.', es: 'Gratis para siempre sin pagos; se hace en un minuto.', ru:'Бесплатно навсегда и без оплаты — это займет около минуты.' },
    /* 자동 안내 3 (7일차 이후 · 하루 2번) */
    n3title: { ko: '무료 체험 기간이 모두 끝났어요', en: 'Your free trial has fully ended', ja: '無料体験期間が終了しました', zh: '免费体验期已全部结束', th: 'สิ้นสุดระยะทดลองใช้ฟรีแล้ว', vi: 'Đã hết toàn bộ thời gian dùng thử', es: 'Terminó todo el periodo de prueba', ru:'Ваша бесплатная пробная версия полностью завершилась' },
    n3l1: { ko: 'AI 렌즈를 포함한 AI 기능을 계속 쓰려면 내 구글 무료 키를 한 번 연결해 주세요.', en: 'To keep using AI features including AI lens, connect your free Google key once.', ja: 'AIレンズを含むAI機能を使い続けるには、ご自身の無料Googleキーを一度つないでください。', zh: '要继续使用包括 AI 镜头在内的 AI 功能，请连接一次你自己的免费 Google 密钥。', th: 'หากต้องการใช้ฟีเจอร์ AI รวมถึงเลนส์ AI ต่อ โปรดเชื่อมคีย์ Google ฟรีของคุณหนึ่งครั้ง', vi: 'Để tiếp tục dùng các tính năng AI gồm cả Ống kính AI, hãy kết nối một lần khóa Google miễn phí của bạn.', es: 'Para seguir usando las funciones de IA, incluido Lente IA, conecta una vez tu clave gratuita de Google.', ru:'Чтобы продолжать использовать функции искусственного интеллекта, включая линзу искусственного интеллекта, подключите бесплатный ключ Google один раз.' },
    n3l2: { ko: '카드 등록 없이 0원으로 바로 열리고, 일반 무료 번역기·여행 도구는 키 없이도 그대로 쓸 수 있어요.', en: 'It opens instantly at 0 cost with no card, and the free translator and travel tools keep working without a key.', ja: 'カード登録なしで0円のまますぐ開きます。通常の無料翻訳機・旅行ツールはキーなしでも使えます。', zh: '无需绑卡，0 元立即开启；普通免费翻译器和旅行工具没有密钥也能照常使用。', th: 'เปิดใช้ได้ทันทีที่ 0 บาทโดยไม่ต้องผูกบัตร และตัวแปลฟรีกับเครื่องมือท่องเที่ยวยังใช้ได้ตามเดิม', vi: 'Mở ngay 0 đồng không cần thẻ; trình dịch và công cụ du lịch miễn phí vẫn dùng bình thường không cần khóa.', es: 'Se abre al instante a 0 sin tarjeta, y el traductor y las herramientas de viaje gratuitos siguen funcionando sin clave.', ru:'Он открывается мгновенно за 0, без карты, а бесплатный переводчик и инструменты для путешествий продолжают работать без ключа.' },
    /* 설정 UI 안내 */
    setNote: { ko: '키를 등록하면 AI 튜터 · AI 렌즈 · 다시 번역 · AI 일기 · AI 코스가 모두 내 키로 먼저 실행돼요', en: 'Once a key is added, AI tutor, AI lens, Re-translate, AI diary and AI course all run on your own key first.', ja: 'キーを登録すると、AIチューター・AIレンズ・再翻訳・AI日記・AIコースがすべてご自身のキーで先に実行されます。', zh: '添加密钥后，AI 导师、AI 镜头、重新翻译、AI 日记、AI 路线都会优先使用你的密钥运行。', th: 'เมื่อเชื่อมคีย์แล้ว AI ติวเตอร์ · เลนส์ AI · แปลใหม่ · ไดอารี่ AI · เส้นทาง AI จะใช้คีย์ของคุณก่อนทั้งหมด', vi: 'Khi đã có khóa, AI gia sư · Ống kính AI · Dịch lại · Nhật ký AI · Lộ trình AI đều chạy bằng khóa của bạn trước.', es: 'Con una clave conectada, Tutor IA, Lente IA, Re-traducir, Diario IA y Ruta IA se ejecutan primero con tu clave.', ru:'После добавления ключа AI-репетитор, AI-линза, Re-translate, AI-дневник и AI-курс сначала запускаются на вашем собственном ключе.' },
    getKey: { ko: 'Gemini 키 발급', en: 'Get a Gemini key', ja: 'Geminiキー発行', zh: '获取 Gemini 密钥', th: 'รับคีย์ Gemini', vi: 'Lấy khóa Gemini', es: 'Obtener clave Gemini', ru:'Получите ключ Gemini' }
  };

  /* ------------------------------------------------------------------ *
   *  개인 키 · 등급 · 첫 실행일 · 단계
   * ------------------------------------------------------------------ */
  function geminiKey() {
    var k = '';
    try { k = String(localStorage.getItem('ai_key_gemini') || localStorage.getItem('gemini_key_v1') || '').trim(); } catch (e) { k = ''; }
    return k;
  }
  function cfToken() { return lsGet('ai_key_cloudflare').trim(); }
  function cfAccount() { return lsGet('ai_cf_account_v1').trim(); }
  function hasCf() { return !!(cfToken() && cfAccount()); }
  function hasKey() { return !!(geminiKey() || hasCf()); }
  function selectedProvider() {
    var p = '';
    try { p = String(localStorage.getItem('ai_provider_v1') || ''); } catch (e) { p = ''; }
    return p === 'cloudflare' ? 'cloudflare' : 'gemini';
  }
  /* 어느 개인 키로 부를지 — 고른 제공자가 준비돼 있으면 그것, 아니면 있는 쪽 */
  function personalProvider() {
    var gk = geminiKey(), cf = hasCf();
    if (selectedProvider() === 'cloudflare' && cf) return { kind: 'cloudflare', key: cfToken(), account: cfAccount() };
    if (gk) return { kind: 'gemini', key: gk };
    if (cf) return { kind: 'cloudflare', key: cfToken(), account: cfAccount() };
    return null;
  }
  function tier() { try { return String(window.jbGetTier ? window.jbGetTier() : 'free'); } catch (e) { return 'free'; } }
  function isFree() { return tier() === 'free'; }

  /* 첫 실행 시각 — 기존 첫 실행 키(june_bee_trial_start_ms)가 있으면 재사용, 없으면 jb382_first_open_at 에 저장 */
  function firstOpenAt(now) {
    var n = (typeof now === 'number' && isFinite(now)) ? now : Date.now();
    var v = parseInt(lsGet(LS_FIRST_OPEN) || '0', 10);
    if (!(isFinite(v) && v > 0)) {
      var legacy = parseInt(lsGet(LS_LEGACY_OPEN) || '0', 10);
      if (isFinite(legacy) && legacy > 0) v = legacy;
    }
    if (!(isFinite(v) && v > 0)) v = n;
    if (lsGet(LS_FIRST_OPEN) !== String(v)) lsSet(LS_FIRST_OPEN, String(v));
    return v;
  }
  function elapsedMs(now) {
    var n = (typeof now === 'number' && isFinite(now)) ? now : Date.now();
    return Math.max(0, n - firstOpenAt(n));
  }
  function elapsedDays(now) { return elapsedMs(now) / DAY_MS; }
  function stage(now) {
    var d = elapsedDays(now);
    if (d < LOCK_DAYS) return 1;
    if (d < LOCK_ALL_DAYS) return 2;
    return 3;
  }
  function trialDaysLeft(now) { return Math.max(1, 3 - Math.floor(elapsedDays(now))); }

  /* 무료 · 개인 키 없음일 때 기능별 공용 키 잠금 여부 */
  function lockedFor(feature, now) {
    if (hasKey()) return false;
    if (!isFree()) return false;                  /* PRO·프리미엄: v382 잠금 없음 (AI 튜터는 v379 규칙) */
    var d = elapsedDays(now);
    if (feature === 'tutor') return true;         /* 무료는 AI 튜터 1일차부터 즉시 잠금 */
    if (feature === 'lens') return d >= LOCK_ALL_DAYS;   /* 7일차부터 */
    if (feature === 'retranslate' || feature === 'diary' || feature === 'course') return d >= LOCK_DAYS; /* 4일차부터 */
    return false;
  }
  /* 공용 워커를 써도 되는지 (키가 없거나 실패했을 때 — 무료 3단계 규칙 · 유료는 항상) */
  function publicAllowed(feature, now) {
    if (!isFree()) return true;
    var d = elapsedDays(now);
    if (feature === 'tutor') return false;
    if (feature === 'lens') return d < LOCK_ALL_DAYS;
    if (feature === 'retranslate' || feature === 'diary' || feature === 'course') return d < LOCK_DAYS;
    return d < LOCK_DAYS;
  }
  /* 사용자가 [공용 AI로 시도]를 눌러 잠깐 공용을 허용한 상태인지 */
  function allowWorkerActive(now) {
    var n = (typeof now === 'number' && isFinite(now)) ? now : Date.now();
    var v = parseInt(lsGet(LS_ALLOW_WORKER) || '0', 10);
    if (!(isFinite(v) && v > 0)) return false;
    if (n - v > WORKER_ALLOW_MS) { lsDel(LS_ALLOW_WORKER); return false; }
    return true;
  }

  /* ------------------------------------------------------------------ *
   *  CSS · 모달 (잠금 · 자동 안내 · 개인 키 오류)
   * ------------------------------------------------------------------ */
  function injectCss() {
    try {
      if (el('v382ByokCss')) return;
      var st = document.createElement('style'); st.id = 'v382ByokCss';
      st.textContent =
        '.v382Mod{position:fixed;inset:0;z-index:100138;display:flex;align-items:center;justify-content:center;padding:20px;background:rgba(10,12,16,.55);font-family:-apple-system,system-ui,"Noto Sans KR",Roboto,sans-serif}' +
        '.v382Mod[hidden]{display:none}' +
        '.v382Card{width:100%;max-width:340px;box-sizing:border-box;border-radius:20px;background:#FFFFFF;color:#111318;padding:20px 18px 16px;box-shadow:0 20px 50px rgba(0,0,0,.28);border:1px solid rgba(17,24,39,.08)}' +
        'html[data-theme="dark"] .v382Card{background:#20242C;color:#F2F4F8;border-color:rgba(255,255,255,.12)}' +
        '.v382Ico{width:44px;height:44px;border-radius:50%;margin:0 auto 10px;display:flex;align-items:center;justify-content:center;background:linear-gradient(135deg,#FFD43B,#F0A500);color:#2B2110;font-size:20px;font-weight:900}' +
        '.v382Title{margin:0 0 6px;text-align:center;font-size:17px;font-weight:900;line-height:1.32;letter-spacing:-.2px;display:block}' +
        '.v382Desc{margin:0 0 14px;text-align:center;font-size:13px;font-weight:700;line-height:1.5;color:#5A6272;white-space:pre-line}' +
        'html[data-theme="dark"] .v382Desc{color:#B9C0CC}' +
        '.v382Btns{display:flex;gap:8px}' +
        '.v382Btns button{flex:1 1 0;min-height:46px;border-radius:14px;border:1px solid rgba(17,24,39,.12);background:#F6F7F9;color:#111318;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer;-webkit-tap-highlight-color:transparent;padding:4px 6px}' +
        'html[data-theme="dark"] .v382Btns button{background:#2B313C;color:#F2F4F8;border-color:rgba(255,255,255,.14)}' +
        '.v382Btns button.pri{background:linear-gradient(135deg,#FFD43B,#F0A500);border-color:#E09600;color:#2B2110}' +
        '#v382ByokNote{margin:0 0 10px;padding:10px 12px;border-radius:12px;border:1.5px solid var(--accent,#f59e0b);background:var(--soft,#f8fafc);font-size:12px;font-weight:800;line-height:1.5;color:var(--ink,#0f172a)}' +
        '#v382ByokNote button{margin-top:7px;min-height:34px;padding:5px 11px;border-radius:10px;border:1px solid var(--accent,#f59e0b);background:var(--card,#fff);color:var(--ink,#0f172a);font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer}' +
        '.v382Banner{position:fixed;left:50%;top:calc(8px + env(safe-area-inset-top,0px));transform:translateX(-50%);z-index:100139;max-width:calc(100vw - 20px);display:flex;align-items:center;gap:6px;padding:6px 8px 6px 12px;border-radius:999px;background:#2B2110;color:#FDE68A;border:1.5px solid #E09600;box-shadow:0 6px 18px rgba(0,0,0,.35);font-family:-apple-system,system-ui,"Noto Sans KR",Roboto,sans-serif;box-sizing:border-box}' +
        '.v382Banner[hidden]{display:none}' +
        '.v382BannerTx{font-size:11.5px;font-weight:900;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:calc(100vw - 150px)}' +
        '.v382BannerApi{flex:none;min-height:28px;padding:0 9px;border-radius:999px;border:1px solid rgba(253,224,71,.6);background:rgba(30,41,59,.9);color:#FDE68A;font-family:inherit;font-size:11px;font-weight:900;cursor:pointer}' +
        '.v382BannerX{flex:none;width:28px;height:28px;border-radius:50%;border:0;background:transparent;color:#FDE68A;font-size:14px;font-weight:900;cursor:pointer;line-height:1}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }
  function openApiConnect() {
    try { if (typeof window.aiConnectOpen === 'function') { window.aiConnectOpen(false); return true; } } catch (e0) { }
    try { var r = el('aiConnectRow'); if (r && r.click) { r.click(); return true; } } catch (e1) { }
    try { if (typeof window.ai238SetMode === 'function') window.ai238SetMode('key'); } catch (e2) { }
    try { var btn = el('aiConnectBtn'); if (btn && btn.click) { btn.click(); return true; } } catch (e3) { }
    try { var m = el('aiConnectModal'); if (m) { m.hidden = false; return true; } } catch (e4) { }
    return false;
  }
  function openGeminiGuide() {
    try { var b = el('aiConnectMakeBtn'); if (b && b.click && b.offsetParent !== null) { b.click(); return true; } } catch (e0) { }
    try { if (window.jb215 && typeof window.jb215.openUrl === 'function') { window.jb215.openUrl('https://aistudio.google.com/apikey'); return true; } } catch (e1) { }
    try { window.open('https://aistudio.google.com/apikey', '_blank'); return true; } catch (e2) { }
    return false;
  }

  /* ---- 잠금 팝업 (기능 직접 탭 · 횟수 제한 없음 · 자동 닫힘 없음) ---- */
  function lockDescKey(feature) {
    if (feature === 'lens') return 'lockLens';
    if (feature === 'retranslate') return 'lockRetranslate';
    if (feature === 'diary') return 'lockDiary';
    if (feature === 'course') return 'lockCourse';
    return 'lockTutor';
  }
  function ensureLockModal() {
    injectCss();
    var m = el('v382ByokModal');
    if (m) return m;
    m = document.createElement('div'); m.id = 'v382ByokModal'; m.className = 'v382Mod'; m.hidden = true;
    m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'true');
    m.innerHTML = '<div class="v382Card"><div class="v382Ico" aria-hidden="true">&#128273;</div><b class="v382Title"></b><p class="v382Desc"></p>' +
      '<div class="v382Btns"><button type="button" class="v382Close"></button><button type="button" class="pri v382Api"></button></div></div>';
    (document.body || document.documentElement).appendChild(m);
    m.querySelector('.v382Close').addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { } closeLockModal(); });
    m.querySelector('.v382Api').addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { } closeLockModal(); openApiConnect(); });
    return m;
  }
  function showLockModal(feature) {
    try {
      var m = ensureLockModal();
      m.querySelector('.v382Title').textContent = t('needTitle');
      m.querySelector('.v382Desc').textContent = t(lockDescKey(feature));
      m.querySelector('.v382Close').textContent = t('close');
      m.querySelector('.v382Api').textContent = t('connectFree');
      m.hidden = false;
      m.setAttribute('data-feature', String(feature || ''));
      return true;
    } catch (e) { return false; }
  }
  function closeLockModal() { try { var m = el('v382ByokModal'); if (m) m.hidden = true; } catch (e) { } return true; }
  function modalOpen() { var m = el('v382ByokModal'); return !!(m && !m.hidden); }

  /* ---- 자동 안내 팝업 (1~3일차 하루 1번 · 4일차 이후 하루 2번 · 4시간 간격) ---- */
  function ensureNudgeModal() {
    injectCss();
    var m = el('v382NudgeModal');
    if (m) return m;
    m = document.createElement('div'); m.id = 'v382NudgeModal'; m.className = 'v382Mod'; m.hidden = true;
    m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'true');
    m.innerHTML = '<div class="v382Card"><b class="v382Title"></b><p class="v382Desc"></p>' +
      '<div class="v382Btns"><button type="button" class="v382Close"></button><button type="button" class="pri v382Api"></button></div></div>';
    (document.body || document.documentElement).appendChild(m);
    m.querySelector('.v382Close').addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { } closeNudgeModal(); });
    m.querySelector('.v382Api').addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { } closeNudgeModal(); openApiConnect(); });
    return m;
  }
  function showNudgeModal(st, now) {
    try {
      var m = ensureNudgeModal();
      var d = (st === 1) ? trialDaysLeft(now) : 3;
      if (st === 1) {
        m.querySelector('.v382Title').textContent = t('n1title', { d: d });
        m.querySelector('.v382Desc').textContent = t('n1l1') + '\n' + t('n1l2') + '\n' + t('n1l3');
        m.querySelector('.v382Close').textContent = t('later');
        m.querySelector('.v382Api').textContent = t('connectFree');
      } else if (st === 2) {
        m.querySelector('.v382Title').textContent = t('n2title');
        m.querySelector('.v382Desc').textContent = t('n2l1') + '\n' + t('n2l2') + '\n' + t('n2l3');
        m.querySelector('.v382Close').textContent = t('close');
        m.querySelector('.v382Api').textContent = t('connectFree1m');
      } else {
        m.querySelector('.v382Title').textContent = t('n3title');
        m.querySelector('.v382Desc').textContent = t('n3l1') + '\n' + t('n3l2');
        m.querySelector('.v382Close').textContent = t('close');
        m.querySelector('.v382Api').textContent = t('connectFree');
      }
      m.setAttribute('data-stage', String(st));
      m.hidden = false;
      return true;
    } catch (e) { return false; }
  }
  function closeNudgeModal() { try { var m = el('v382NudgeModal'); if (m) m.hidden = true; } catch (e) { } return true; }
  function nudgeOpen() { var m = el('v382NudgeModal'); return !!(m && !m.hidden); }

  function todayKey(now) {
    var d = new Date((typeof now === 'number' && isFinite(now)) ? now : Date.now());
    function p2(n) { return (n < 10 ? '0' : '') + n; }
    return d.getFullYear() + '-' + p2(d.getMonth() + 1) + '-' + p2(d.getDate());
  }
  function nudgeState(now) {
    var day = todayKey(now);
    if (lsGet(LS_NUDGE_DAY) !== day) { lsSet(LS_NUDGE_DAY, day); lsSet(LS_NUDGE_COUNT, '0'); }
    var c = parseInt(lsGet(LS_NUDGE_COUNT) || '0', 10); if (!(isFinite(c) && c >= 0)) c = 0;
    var last = parseInt(lsGet(LS_NUDGE_LAST) || '0', 10); if (!isFinite(last)) last = 0;
    return { day: day, count: c, last: last };
  }
  function canNudge(now) {
    var n = (typeof now === 'number' && isFinite(now)) ? now : Date.now();
    if (lsGet(LS_NUDGE_DONE) === '1') return { ok: false, reason: 'done' };
    if (hasKey()) return { ok: false, reason: 'has_key' };
    var st = stage(n);
    var ns = nudgeState(n);
    if (st === 1) {
      if (ns.count >= 1) return { ok: false, reason: 'daily_limit', stage: st };
      return { ok: true, stage: st };
    }
    /* 4일차 이후 — 잠금 상태(무료)일 때만 하루 2번 · 최소 4시간 간격 */
    if (!isFree()) return { ok: false, reason: 'paid', stage: st };
    if (ns.count >= 2) return { ok: false, reason: 'daily_limit', stage: st };
    if (ns.last > 0 && (n - ns.last) < NUDGE_GAP_MS) return { ok: false, reason: 'gap', stage: st };
    return { ok: true, stage: st };
  }
  function maybeNudge(source, now) {
    try {
      var n = (typeof now === 'number' && isFinite(now)) ? now : Date.now();
      if (hasKey()) { lsSet(LS_NUDGE_DONE, '1'); return false; }
      var c = canNudge(n);
      if (!c.ok) return false;
      showNudgeModal(c.stage, n);
      var ns = nudgeState(n);
      lsSet(LS_NUDGE_COUNT, String(ns.count + 1));
      lsSet(LS_NUDGE_LAST, String(n));
      try { window.__jb382LastNudge = { source: String(source || ''), stage: c.stage, at: n }; } catch (e0) { }
      return true;
    } catch (e) { return false; }
  }

  /* ---- 개인 키 오류 팝업 ---- */
  function ensureErrModal() {
    injectCss();
    var m = el('v382ErrModal');
    if (m) return m;
    m = document.createElement('div'); m.id = 'v382ErrModal'; m.className = 'v382Mod'; m.hidden = true;
    m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'true');
    m.innerHTML = '<div class="v382Card"><div class="v382Ico" aria-hidden="true">!</div><b class="v382Title"></b><p class="v382Desc"></p>' +
      '<div class="v382Btns"><button type="button" class="v382Close"></button><button type="button" class="pri v382Api"></button></div></div>';
    (document.body || document.documentElement).appendChild(m);
    m.querySelector('.v382Close').addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { } m.hidden = true; });
    m.querySelector('.v382Api').addEventListener('click', function (ev) {
      try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { }
      var mode = String(m.getAttribute('data-mode') || '');
      m.hidden = true;
      if (mode === 'public') {
        lsSet(LS_ALLOW_WORKER, String(Date.now()));
        toast(t('tryPublicToast'));
      } else {
        openApiConnect();
      }
    });
    return m;
  }
  function showErrModal(feature, canPublic) {
    try {
      var m = ensureErrModal();
      m.querySelector('.v382Title').textContent = t('errToast');
      m.querySelector('.v382Desc').textContent = canPublic ? t('errBodyPublic') : t('errBody');
      m.querySelector('.v382Close').textContent = t('close');
      m.querySelector('.v382Api').textContent = canPublic ? t('tryPublic') : t('connectFree');
      m.setAttribute('data-mode', canPublic ? 'public' : 'apikey');
      m.setAttribute('data-feature', String(feature || ''));
      m.hidden = false;
      return true;
    } catch (e) { return false; }
  }
  function closeErrModal() { try { var m = el('v382ErrModal'); if (m) m.hidden = true; } catch (e) { } return true; }
  function errModalOpen() { var m = el('v382ErrModal'); return !!(m && !m.hidden); }

  /* ---- v400 107번 B: 결과 가리지 않는 한 줄 배너 ---- */
  var bannerTimer = 0;
  function ensureErrBanner() {
    injectCss();
    var b = el('v382ErrBanner');
    if (b) return b;
    b = document.createElement('div'); b.id = 'v382ErrBanner'; b.className = 'v382Banner'; b.hidden = true;
    b.setAttribute('role', 'status'); b.setAttribute('aria-live', 'polite');
    b.innerHTML = '<span class="v382BannerTx"></span><button type="button" class="v382BannerApi"></button><button type="button" class="v382BannerX" aria-label="닫기">\u2715</button>';
    (document.body || document.documentElement).appendChild(b);
    b.querySelector('.v382BannerApi').addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { } closeErrBanner(); openApiConnect(); });
    b.querySelector('.v382BannerX').addEventListener('click', function (ev) { try { ev.preventDefault(); ev.stopPropagation(); } catch (e0) { } closeErrBanner(); });
    return b;
  }
  /* v401: AI 렌즈 상단 유리 체험 배너(#aiGlassBanner · 무료 AI 체험 D-N)와 겹치지 않게 그 아래로 내려 둔다 */
  function positionErrBanner() {
    try {
      var b = el('v382ErrBanner'); if (!b || b.hidden) return;
      var top = 0;
      var g = el('aiGlassBanner');
      if (g && !g.hidden) {
        var cs = null; try { cs = window.getComputedStyle ? window.getComputedStyle(g) : null; } catch (eC) { }
        if (!cs || (cs.display !== 'none' && cs.visibility !== 'hidden')) {
          var r = g.getBoundingClientRect ? g.getBoundingClientRect() : null;
          if (r && r.height > 0 && r.width > 0 && r.bottom > 0) top = Math.round(r.bottom + 8);
        }
      }
      if (top > 0) b.style.top = top + 'px'; else b.style.top = '';
    } catch (e) { }
  }
  function showErrBanner(feature, canPublic) {
    try {
      var b = ensureErrBanner();
      var tx = b.querySelector('.v382BannerTx');
      if (tx) tx.textContent = t('errBanner');
      var ab = b.querySelector('.v382BannerApi');
      if (ab) ab.textContent = t('errSettings');
      b.setAttribute('data-feature', String(feature || ''));
      b.setAttribute('data-mode', canPublic ? 'public' : 'apikey');
      b.hidden = false;
      /* v401: 체험 배너가 보이면 그 아래로 — 늦게 그려지는 경우까지 다시 맞춘다 */
      try { positionErrBanner(); } catch (eP0) { }
      try { setTimeout(positionErrBanner, 60); setTimeout(positionErrBanner, 320); } catch (eP1) { }
      try { if (bannerTimer) clearTimeout(bannerTimer); } catch (eT0) { }
      bannerTimer = setTimeout(function () { try { var n = el('v382ErrBanner'); if (n) n.hidden = true; } catch (eT1) { } }, 9000);
      return true;
    } catch (e) { return false; }
  }
  function closeErrBanner() { try { var b = el('v382ErrBanner'); if (b) b.hidden = true; if (bannerTimer) { clearTimeout(bannerTimer); bannerTimer = 0; } } catch (e) { } return true; }
  function errBannerOpen() { var b = el('v382ErrBanner'); return !!(b && !b.hidden); }
  /* AI 렌즈 결과가 이미 화면에 보이는지 (v374 resultsVisible 우선) */
  function lensResultsShown() {
    try { if (window.jb374Lens && typeof window.jb374Lens.resultsVisible === 'function') return !!window.jb374Lens.resultsVisible(); } catch (e0) { }
    try {
      var live = el('liveFullModal');
      if (live && !live.hidden) {
        var shop = el('v374ShopCard'); if (shop && !shop.hidden && shop.querySelector('[data-v374-shop-url],.v400AliCard,.v374ShopItem')) return true;
        var tx = el('liveFullText'); if (tx && !tx.hidden && String(tx.textContent || '').trim()) return true;
        var rb = el('aiResultBox'); if (rb && !rb.hidden && String(rb.textContent || '').trim()) return true;
      }
    } catch (e1) { }
    return false;
  }

  /* ------------------------------------------------------------------ *
   *  키 안전 — 오류 문구에 키가 섞이지 않게
   * ------------------------------------------------------------------ */
  function scrub(msg) {
    var s = String(msg == null ? '' : msg);
    var keys = [geminiKey(), cfToken()];
    for (var i = 0; i < keys.length; i++) {
      var k = keys[i];
      if (k && k.length >= 6) s = s.split(k).join('***');
    }
    return s.slice(0, 300);
  }
  function apiError(status, msg, model) {
    var m = scrub(msg) || ('HTTP ' + status);
    var err = new Error(m);
    err.apiMessage = m; err.status = Number(status) || 0; err.model = model || '';
    return err;
  }

  /* ------------------------------------------------------------------ *
   *  개인 키 직접 호출 (Gemini · Cloudflare)
   * ------------------------------------------------------------------ */
  function imgList(imageB64) {
    var arr = (Object.prototype.toString.call(imageB64) === '[object Array]') ? imageB64 : [imageB64];
    var out = [];
    for (var i = 0; i < arr.length; i++) {
      var one = String(arr[i] == null ? '' : arr[i]).trim();
      if (!one) continue;
      one = one.replace(/^data:[^,]*,/, '').replace(/\s+/g, '');
      if (one) out.push(one);
    }
    return out;
  }
  function postFetch(url, headers, bodyText, signal) {
    var init = { method: 'POST', headers: headers || { 'Content-Type': 'application/json' }, body: bodyText };
    if (signal) init.signal = signal;
    return fetch(url, init);
  }
  function readJsonRes(res) {
    return res.text().then(function (raw) {
      var d = null; try { d = raw ? JSON.parse(raw) : null; } catch (e) { d = null; }
      return { res: res, data: d, raw: raw || '' };
    });
  }
  function busyStatus(s, msg) {
    var st = Number(s) || 0;
    if (st === 429 || st === 500 || st === 502 || st === 503 || st === 504) return true;
    var m = String(msg == null ? '' : msg).toLowerCase();
    return m.indexOf('high demand') >= 0 || m.indexOf('overloaded') >= 0 || m.indexOf('unavailable') >= 0 || m.indexOf('try again later') >= 0;
  }
  function modelGone(status, msg) {
    if (Number(status) === 404) return true;
    return /not found|not supported|unsupported|deprecated|does not exist|invalid model/i.test(String(msg || ''));
  }

  function directGemini(prompt, imgs, opts, key) {
    opts = opts || {};
    var hasImg = imgs.length > 0;
    var base = hasImg ? GEMINI_VISION_MODELS : GEMINI_TEXT_MODELS;
    var models = [];
    if (opts.models && opts.models.length) {
      for (var i = 0; i < opts.models.length; i++) if (models.indexOf(opts.models[i]) < 0) models.push(opts.models[i]);
    }
    for (var j = 0; j < base.length; j++) if (models.indexOf(base[j]) < 0) models.push(base[j]);
    var maxTok = (opts.maxTokens && Number(opts.maxTokens) > 0) ? Number(opts.maxTokens) : 900;
    var parts = [{ text: String(prompt == null ? '' : prompt) }];
    for (var p = 0; p < imgs.length; p++) parts.push({ inlineData: { mimeType: 'image/jpeg', data: imgs[p] } });
    var ctrl = null, signal = null;
    if (Number(opts.timeoutMs) > 0 && typeof AbortController !== 'undefined') {
      try { ctrl = new AbortController(); signal = ctrl.signal; } catch (e0) { ctrl = null; signal = null; }
    }
    function nonStream(idx, noThink, model) {
      var gc = { maxOutputTokens: maxTok };
      if (!noThink && ((opts.thinkingBudget === 0) || /^gemini-2\.5/i.test(model))) gc.thinkingConfig = { thinkingBudget: 0 };
      var body = JSON.stringify({ contents: [{ parts: parts }], generationConfig: gc });
      var url = 'https://generativelanguage.googleapis.com/v1beta/models/' + encodeURIComponent(model) + ':generateContent?key=' + encodeURIComponent(key);
      return postFetch(url, { 'Content-Type': 'application/json' }, body, signal).then(readJsonRes).then(function (o) {
        if (!o.res.ok || (o.data && o.data.error)) {
          var msg = (o.data && o.data.error && (o.data.error.message || o.data.error.status)) || ('HTTP ' + (o.res && o.res.status));
          var err = apiError(o.res && o.res.status, msg, model);
          if (!noThink && gc.thinkingConfig && err.status === 400 && /thinking/i.test(err.apiMessage)) return nonStream(idx, true, model);
          if ((modelGone(err.status, err.apiMessage) || busyStatus(err.status, err.apiMessage)) && idx + 1 < models.length) return tryModel(idx + 1, false);
          throw err;
        }
        var d = o.data || {};
        var c = d.candidates && d.candidates[0];
        var ps = (c && c.content && c.content.parts) || [];
        var txt = '';
        for (var k = 0; k < ps.length; k++) if (ps[k] && typeof ps[k].text === 'string') txt += ps[k].text;
        if (!txt && d.promptFeedback && d.promptFeedback.blockReason) {
          var be = apiError(o.res && o.res.status, 'blocked (' + d.promptFeedback.blockReason + ')', model); throw be;
        }
        return { text: txt || '', model: model };
      });
    }
    function streamGemini(idx, noThink, model) {
      var gc = { maxOutputTokens: maxTok };
      if (!noThink && /^gemini-2\.5/i.test(model)) gc.thinkingConfig = { thinkingBudget: 0 };
      var body = JSON.stringify({ contents: [{ parts: parts }], generationConfig: gc });
      var url = 'https://generativelanguage.googleapis.com/v1beta/models/' + encodeURIComponent(model) + ':streamGenerateContent?alt=sse&key=' + encodeURIComponent(key);
      function fail(msg) { var e = new Error(msg || 'stream_fail'); e.streamFail = true; return e; }
      var pr;
      try { pr = postFetch(url, { 'Content-Type': 'application/json' }, body, signal); } catch (e0) { return Promise.reject(fail('stream_fetch')); }
      return Promise.resolve(pr).then(function (res) {
        if (!res || !res.ok) {
          if (res && typeof res.text === 'function') {
            return res.text().then(function (raw) {
              var d = null; try { d = raw ? JSON.parse(raw) : null; } catch (e1) { d = null; }
              var msg = (d && d.error && (d.error.message || d.error.status)) || ('HTTP ' + (res && res.status));
              var err = apiError(res && res.status, msg, model); err.streamFail = true; throw err;
            });
          }
          return Promise.reject(fail('stream_http'));
        }
        var full = '';
        function handleLine(line) {
          var ln = String(line || '').trim();
          if (ln.indexOf('data:') !== 0) return;
          var payload = ln.slice(5).trim();
          if (!payload || payload === '[DONE]') return;
          var o = null; try { o = JSON.parse(payload); } catch (e2) { return; }
          var c = o && o.candidates && o.candidates[0];
          var ps = (c && c.content && c.content.parts) || [];
          var dTxt = '';
          for (var i2 = 0; i2 < ps.length; i2++) if (ps[i2] && typeof ps[i2].text === 'string') dTxt += ps[i2].text;
          if (!dTxt) return;
          full += dTxt;
          try { opts.onDelta(full, dTxt); } catch (e3) { }
        }
        if (res.body && typeof res.body.getReader === 'function' && typeof TextDecoder === 'function') {
          var reader = res.body.getReader(), dec = new TextDecoder('utf-8'), buf = '';
          function pump() {
            return reader.read().then(function (step) {
              if (step && step.value) buf += dec.decode(step.value, { stream: true });
              if (step && step.done) {
                try { buf += dec.decode(); } catch (eD) { }
                var tail = buf.split('\n');
                for (var t0 = 0; t0 < tail.length; t0++) handleLine(tail[t0]);
                if (!String(full || '').trim()) throw fail('stream_empty');
                return { text: full, model: model };
              }
              var lines = buf.split('\n'); buf = lines.pop();
              for (var i3 = 0; i3 < lines.length; i3++) handleLine(lines[i3]);
              return pump();
            });
          }
          return pump();
        }
        return res.text().then(function (raw) {
          var lines = String(raw || '').split('\n');
          for (var i4 = 0; i4 < lines.length; i4++) handleLine(lines[i4]);
          if (!String(full || '').trim()) throw fail('stream_empty');
          return { text: full, model: model };
        });
      });
    }
    function tryModel(idx, noThink) {
      var model = models[idx];
      if (!model) return Promise.reject(apiError(0, 'no_model', ''));
      if (typeof opts.onDelta === 'function' && typeof fetch === 'function') {
        return streamGemini(idx, noThink, model).then(function (r) {
          if (r && String(r.text || '').trim()) return r;
          return nonStream(idx, noThink, model);
        }, function (e) {
          if (!e || !e.streamFail) throw e;
          if (noThink === false && /^gemini-2\.5/i.test(model) && e.status === 400 && /thinking/i.test(String(e.apiMessage || ''))) return tryModel(idx, true);
          if ((modelGone(e.status, e.apiMessage) || busyStatus(e.status, e.apiMessage)) && idx + 1 < models.length) return tryModel(idx + 1, false);
          if (e.status === 400 || e.status === 403 || e.status === 401) throw e;
          return nonStream(idx, noThink, model);
        });
      }
      return nonStream(idx, noThink, model).catch(function (e) {
        if (noThink === false && /^gemini-2\.5/i.test(model) && e.status === 400 && /thinking/i.test(String(e.apiMessage || ''))) return tryModel(idx, true);
        if ((modelGone(e.status, e.apiMessage) || busyStatus(e.status, e.apiMessage)) && idx + 1 < models.length) return tryModel(idx + 1, false);
        throw e;
      });
    }
    var p = tryModel(0, false);
    if (ctrl && Number(opts.timeoutMs) > 0) {
      p = new Promise(function (resolve, reject) {
        var settled = false;
        var timer = setTimeout(function () {
          if (settled) return; settled = true;
          try { ctrl.abort(); } catch (eA) { }
          var te = new Error('timeout'); te.timeout = true; te.apiMessage = 'timeout'; te.status = 0; reject(te);
        }, Math.max(1000, Number(opts.timeoutMs)));
        p.then(function (v) { if (settled) return; settled = true; clearTimeout(timer); resolve(v); },
          function (e) { if (settled) return; settled = true; clearTimeout(timer); reject(e); });
      });
    }
    return p;
  }

  function directCloudflare(prompt, imgs, opts, pk) {
    opts = opts || {};
    var maxTok = (opts.maxTokens && Number(opts.maxTokens) > 0) ? Number(opts.maxTokens) : 900;
    var content = [{ type: 'text', text: String(prompt == null ? '' : prompt) }];
    for (var i = 0; i < imgs.length; i++) content.push({ type: 'image_url', image_url: { url: 'data:image/jpeg;base64,' + imgs[i] } });
    var url = 'https://api.cloudflare.com/client/v4/accounts/' + encodeURIComponent(pk.account) + '/ai/run/' + CF_MODEL;
    var headers = { 'Content-Type': 'application/json', 'Authorization': 'Bearer ' + pk.key };
    var body = JSON.stringify({ messages: [{ role: 'user', content: content }], max_tokens: maxTok });
    var ctrl = null, signal = null;
    if (Number(opts.timeoutMs) > 0 && typeof AbortController !== 'undefined') { try { ctrl = new AbortController(); signal = ctrl.signal; } catch (e0) { } }
    var p = postFetch(url, headers, body, signal).then(readJsonRes).then(function (o) {
      var b = o.data || {};
      if (!o.res.ok || b.success === false || (b.errors && b.errors.length)) {
        var msg = (b.errors && b.errors[0] && (b.errors[0].message || String(b.errors[0].code))) || ('HTTP ' + (o.res && o.res.status));
        var err = apiError(o.res && o.res.status, msg, CF_MODEL);
        if (/licen[cs]e|agree|terms|acceptable use/i.test(String(msg))) err.licenseNeeded = true;
        throw err;
      }
      var r = b.result || {};
      var txt = r.response || (r.choices && r.choices[0] && r.choices[0].message && r.choices[0].message.content) || '';
      return { text: txt, model: CF_MODEL };
    });
    if (ctrl && Number(opts.timeoutMs) > 0) {
      p = new Promise(function (resolve, reject) {
        var settled = false;
        var timer = setTimeout(function () { if (settled) return; settled = true; try { ctrl.abort(); } catch (eA) { } var te = new Error('timeout'); te.timeout = true; te.apiMessage = 'timeout'; reject(te); }, Math.max(1000, Number(opts.timeoutMs)));
        p.then(function (v) { if (settled) return; settled = true; clearTimeout(timer); resolve(v); }, function (e) { if (settled) return; settled = true; clearTimeout(timer); reject(e); });
      });
    }
    return p;
  }

  /* 개인 키로 직접 호출 — { text, model } */
  function directCall(prompt, imageB64, opts, pk) {
    var imgs = imgList(imageB64);
    var t0 = Date.now();
    var usePk = pk || personalProvider();
    if (!usePk) return Promise.reject(apiError(0, 'no_key', ''));
    var pr = (usePk.kind === 'cloudflare') ? directCloudflare(prompt, imgs, opts || {}, usePk) : directGemini(prompt, imgs, opts || {}, usePk.key);
    return pr.then(function (r) { r.ms = Date.now() - t0; return r; });
  }

  /* 공용 워커 호출 (키 없음 · 사용자가 [공용 AI로 시도]를 고른 경우) */
  function workerCall(prompt, imageB64, opts) {
    opts = opts || {};
    var imgs = imgList(imageB64);
    var payload = { provider: 'gemini', prompt: String(prompt == null ? '' : prompt), imageBase64: imgs[0] || '' };
    if (imgs.length > 1) payload.images = imgs.slice();
    if (opts.maxTokens) payload.maxTokens = opts.maxTokens;
    var body = JSON.stringify(payload);
    var headers = { 'Content-Type': 'application/json' };
    try { if (typeof window.jb283WorkerHeaders === 'function') headers = window.jb283WorkerHeaders(WORKER, headers) || headers; } catch (e0) { }
    var ctrl = null, signal = null;
    if (Number(opts.timeoutMs) > 0 && typeof AbortController !== 'undefined') { try { ctrl = new AbortController(); signal = ctrl.signal; } catch (e1) { } }
    function once(attempt) {
      return postFetch(WORKER, headers, body, signal).then(readJsonRes).then(function (o) {
        if (!o.res.ok || (o.data && o.data.error)) {
          var msg = (o.data && o.data.error && (o.data.error.message || o.data.error.status)) || ('HTTP ' + (o.res && o.res.status));
          var err = apiError(o.res && o.res.status, msg, '');
          if (attempt < 1 && busyStatus(err.status, err.apiMessage)) return once(attempt + 1);
          throw err;
        }
        return String((o.data && (o.data.text || o.data.answer)) || '').trim();
      }, function (netErr) {
        if (attempt < 1) return once(attempt + 1);
        throw netErr;
      });
    }
    var p = once(0);
    if (ctrl && Number(opts.timeoutMs) > 0) {
      p = new Promise(function (resolve, reject) {
        var settled = false;
        var timer = setTimeout(function () { if (settled) return; settled = true; try { ctrl.abort(); } catch (eA) { } var te = new Error('timeout'); te.timeout = true; te.apiMessage = 'timeout'; reject(te); }, Math.max(1000, Number(opts.timeoutMs)));
        p.then(function (v) { if (settled) return; settled = true; clearTimeout(timer); resolve(v); }, function (e) { if (settled) return; settled = true; clearTimeout(timer); reject(e); });
      });
    }
    return p;
  }

  /* 기존 callAiProvider 의 프록시 잠금(jbAiTrialActive: 첫 실행 3일)이 열려 있는지 어림 */
  function legacyProxyOpen(now) {
    var n = (typeof now === 'number' && isFinite(now)) ? now : Date.now();
    var t0 = parseInt(lsGet(LS_LEGACY_OPEN) || '0', 10);
    if (!(isFinite(t0) && t0 > 0)) return false;
    return n < t0 + LOCK_DAYS * DAY_MS;
  }

  /* askAi() 의 aiHasKey() 관문 — 4~6일차 무료 AI 렌즈는 공용 키로 계속 허용 */
  function aiLensOpen(o) {
    try {
      if (!(o && o.photo && o.kind === 'live')) return false;
      if (lockedFor('lens')) return false;
      return !!(hasKey() || publicAllowed('lens'));
    } catch (e) { return false; }
  }

  /* 개인 키 호출 실패 → 토스트 + 안내 팝업 (조용히 공용으로 폴백하지 않는다) */
  function onByokError(err, feature) {
    var msg = t('errToast');
    toast(msg);
    /* v400 107번 B: AI 렌즈 결과가 이미 표시돼 있으면 결과를 가리지 않게 한 줄 배너만 (결과가 없으면 기존 모달) */
    var featS = String(feature || '');
    if (featS === 'lens' && lensResultsShown()) showErrBanner(feature, publicAllowed(feature));
    else showErrModal(feature, publicAllowed(feature));
    try { window.__jb382LastErr = { feature: String(feature || ''), status: (err && err.status) || 0, at: Date.now() }; } catch (e0) { }
    try { err.byok = true; } catch (e1) { }
    return err;
  }

  /* callAiProvider 맨 앞에 끼우는 라우터 — 처리하면 Promise, 아니면 null */
  function ic(prompt, imageB64, opts) {
    try {
      opts = opts || {};
      var feat = String(opts.feat || 'generic');
      var pk = personalProvider();
      if (pk) {
        if (allowWorkerActive() && publicAllowed(feat)) return workerCall(prompt, imageB64, opts);
        return directCall(prompt, imageB64, opts, pk).then(function (r) {
          return String(r && r.text != null ? r.text : '').trim();
        }, function (err) {
          onByokError(err, feat);
          throw err;
        });
      }
      /* 개인 키 없음 */
      if (lockedFor(feat)) {
        showLockModal(feat);
        var le = new Error('byok_locked'); le.byokLocked = true; le.apiMessage = 'byok_locked'; le.status = 0;
        return Promise.reject(le);
      }
      /* 공용 워커 경로 — 무료 체험이면 기존 callAiProvider(프록시) 그대로, 잠금 무관 유료·렌즈 예외는 워커 직접 */
      if (publicAllowed(feat)) {
        if (legacyProxyOpen()) return null;   /* 기존 경로 그대로 (회귀 0) */
        return workerCall(prompt, imageB64, opts);
      }
      return null; /* 그 밖(무료 잠금 대상 아닌 일반 기능)은 기존 정책 그대로 */
    } catch (e) { return null; }
  }

  /* ------------------------------------------------------------------ *
   *  기능별 진입 확인 (직접 탭 → 고정 팝업, 횟수 제한 없음)
   * ------------------------------------------------------------------ */
  function gate(feature) {
    if (!lockedFor(feature)) return true;
    showLockModal(feature);
    return false;
  }

  /* ------------------------------------------------------------------ *
   *  제품 찾기 (AI 렌즈) — 개인 키 있으면 Gemini 비전 직접
   * ------------------------------------------------------------------ */
  function parseJsonLoose(raw) {
    var s = String(raw == null ? '' : raw).replace(/```(?:json)?/gi, '').trim();
    var a = s.indexOf('{'), b = s.lastIndexOf('}');
    if (a >= 0 && b > a) s = s.slice(a, b + 1);
    try { var o = JSON.parse(s); if (o && typeof o === 'object') return o; } catch (e0) { }
    try { var o2 = JSON.parse(s.replace(/,\s*([}\]])/g, '$1')); if (o2 && typeof o2 === 'object') return o2; } catch (e1) { }
    return null;
  }
  function mallLinksFor(query) {
    var q = String(query == null ? '' : query).trim();
    var out = [];
    if (!q) return out;
    try {
      if (window.jb217 && typeof window.jb217.mallLinks === 'function') {
        var arr = window.jb217.mallLinks(q) || [];
        for (var i = 0; i < arr.length; i++) {
          var m = arr[i] || {};
          if (!m.url) continue;
          /* v423 128: 구형 아마존 링크 제거 — 네이버·쿠팡 등 나머지 쇼핑몰만 남긴다 */
          if (m.amz === true || /amazon\.|amazon\.com|아마존/i.test(String(m.url || '') + ' ' + String(m.name || ''))) continue;
          out.push({ store: String(m.name || 'mall'), label: String(m.name || 'mall'), url: String(m.url) });
        }
      }
    } catch (e0) { }
    return out;
  }
  /* v423 128: BYOK 모드에서도 알리익스프레스 실상품 카드가 뜨게 — 워커 /shop/image-search 에 같은 사진을 보내
     aliProducts·aliStatus 만 받아 합친다 (워커 응답 실패·시간초과여도 BYOK 결과는 그대로 보여 준다) */
  function normalizeAli423(arr) {
    var out = [];
    if (!Array.isArray(arr)) return out;
    for (var i = 0; i < arr.length && out.length < 8; i++) {
      var it = arr[i] || {}; var title = String(it.title == null ? '' : it.title).replace(/\s+/g, ' ').trim();
      if (!title) continue;
      out.push({
        title: title.slice(0, 200), imageUrl: String(it.imageUrl || ''),
        price: (it.price === null || it.price === undefined || it.price === '') ? null : (isFinite(Number(it.price)) ? Number(it.price) : null),
        originalPrice: (it.originalPrice === null || it.originalPrice === undefined || it.originalPrice === '') ? null : (isFinite(Number(it.originalPrice)) ? Number(it.originalPrice) : null),
        currency: String(it.currency || 'KRW').toUpperCase(), url: String(it.url || ''), affiliateUrl: String(it.affiliateUrl || ''),
        shopName: String(it.shopName || ''), orders: it.orders == null ? null : Number(it.orders), rating: it.rating == null ? null : Number(it.rating)
      });
    }
    return out;
  }
  function workerAliLookup423(src, opts) {
    opts = opts || {};
    return new Promise(function (resolve) {
      try {
        var m = /^data:([^;]+);base64,(.*)$/.exec(src);
        var body = { dataUrl: src, locale: lang() };
        if (m) { body.mimeType = m[1]; body.imageBase64 = m[2]; } else { body.imageBase64 = src.replace(/^data:[^,]*,/, ''); }
        var url = WORKER + '/shop/image-search';
        var headers = { 'Content-Type': 'application/json' };
        try { if (typeof window.jb283WorkerHeaders === 'function') headers = window.jb283WorkerHeaders(url, headers) || headers; } catch (eH) { }
        var ctrl = null, signal; try { if (typeof AbortController !== 'undefined') { ctrl = new AbortController(); signal = ctrl.signal; } } catch (eC) { }
        var done = false;
        var finish = function (o) { if (done) return; done = true; try { clearTimeout(tm); } catch (eT) { } try { if (ctrl) ctrl.abort(); } catch (eA) { } resolve(o); };
        var tm = setTimeout(function () { finish({ ok: false, status: 'timeout', products: [] }); }, Math.max(3000, Number(opts.timeoutMs) || 12000));
        var init = { method: 'POST', headers: headers, body: JSON.stringify(body) };
        if (signal) init.signal = signal;
        fetch(url, init).then(function (r) { return r.text().then(function (raw) {
          var j = null; try { j = raw ? JSON.parse(raw) : null; } catch (eP) { j = null; }
          if (!r.ok || !j || j.ok === false) { finish({ ok: false, status: 'error', products: [], error: String((j && (j.aliError || j.error)) || ('http_' + r.status)) }); return; }
          finish({ ok: true, status: String(j.aliStatus || 'empty'), products: normalizeAli423(j.aliProducts), error: String(j.aliError || '') });
        }); }).catch(function (err) { finish({ ok: false, status: 'error', products: [], error: String((err && err.name) || 'network') }); });
      } catch (e) { resolve({ ok: false, status: 'error', products: [] }); }
    });
  }
  function shopSearch(dataUrl, opts) {
    opts = opts || {};
    if (lockedFor('lens')) { showLockModal('lens'); return Promise.resolve({ ok: false, error: 'byok_locked' }); }
    var pk = personalProvider();
    if (!pk) return null;   /* 개인 키 없음 → 기존 워커 /shop/image-search 그대로 */
    if (allowWorkerActive() && publicAllowed('lens')) return null;   /* 사용자가 [공용 AI로 시도]를 고른 경우 */
    var src = String(dataUrl == null ? '' : dataUrl);
    if (!src) return Promise.resolve({ ok: false, error: 'no_image' });
    var lg = lang();
    var prompt = 'You are a shopping assistant. Look at the photo and identify the product.\n'
      + 'Write name, category and features in ' + (lg === 'ko' ? 'Korean' : 'English') + ' (keep the original brand name).\n'
      + 'Return ONLY one JSON object: {"product":{"name":"product name","brand":"brand or empty","category":"short category","confidence":0.9,"features":["feature 1","feature 2","feature 3"]},'
      + '"queries":{"ko":"search query in Korean","en":"search query in English"}}\n'
      + 'Give 1 to 4 short features. confidence is 0 to 1. Never add text outside the JSON.';
    if (opts.locale) prompt += '\nUser language: ' + String(opts.locale).slice(0, 8);
    var pDirect = directCall(prompt, src, { maxTokens: 700, timeoutMs: Number(opts.timeoutMs) || 15000, models: GEMINI_VISION_MODELS }, pk);
    var pAli = workerAliLookup423(src, { timeoutMs: Math.min(Number(opts.timeoutMs) || 15000, 12000) });
    return Promise.all([pDirect, pAli]).then(function (prs) {
      var res = prs[0]; var ali = prs[1] || { products: [], status: 'error' };
      var o = parseJsonLoose(res.text);
      if (!o || !o.product) return { ok: false, error: 'no_result' };
      var p = o.product || {};
      var q = o.queries || {};
      var query = (lg === 'ko' ? (q.ko || q.en) : (q.en || q.ko)) || String(p.name || '');
      var feats = [];
      if (Object.prototype.toString.call(p.features) === '[object Array]') { for (var i = 0; i < p.features.length && feats.length < 6; i++) feats.push(String(p.features[i] || '')); }
      var links = mallLinksFor(query);
      var aliProducts = (ali && Array.isArray(ali.products)) ? ali.products : [];
      var out = {
        ok: true,
        product: { name: String(p.name || '').trim(), brand: String(p.brand || '').trim(), category: String(p.category || '').trim(), confidence: Number(p.confidence) || 0, features: feats },
        queries: { ko: String(q.ko || ''), en: String(q.en || '') },
        links: links,
        aliProducts: aliProducts,
        aliStatus: (ali && aliProducts.length > 0 && ali.status === 'ok') ? 'ok' : String((ali && ali.status) || (aliProducts.length ? 'ok' : 'empty')),
        aliError: String((ali && ali.error) || ''),
        model: String(res.model || ''), latencyMs: Number(res.ms || 0), dataUrl: src, byok: true, raw: o
      };
      var hasAny = !!(out.product.name || out.product.brand) || !!(out.queries.ko || out.queries.en) || out.links.length > 0 || aliProducts.length > 0;
      if (!hasAny) return { ok: false, error: 'no_result' };
      return out;
    }, function (err) { onByokError(err, 'lens'); return { ok: false, error: 'byok_error' }; });
  }

  /* ------------------------------------------------------------------ *
   *  다시 번역 — 개인 키 있으면 Gemini 직접
   * ------------------------------------------------------------------ */
  function retranslate(body) {
    body = body || {};
    if (lockedFor('retranslate')) { showLockModal('retranslate'); return Promise.resolve({ ok: false, error: 'byok_locked' }); }
    var pk = personalProvider();
    if (!pk) return null;   /* 개인 키 없음 → 기존 워커 /translate/retranslate 그대로 */
    if (allowWorkerActive() && publicAllowed('retranslate')) return null;   /* 사용자가 [공용 AI로 시도]를 고른 경우 */
    var from = String(body.from || 'auto'), to = String(body.to || 'en');
    var src = String(body.source || '').slice(0, 300);
    var first = String(body.firstOut || '').slice(0, 500);
    if (!src) return Promise.resolve({ ok: false, error: 'empty' });
    var lg = lang();
    var outLangName = to;
    var prompt = 'You are a professional travel translator. Improve the translation of the SOURCE text into the target language (' + to + ').\n'
      + 'SOURCE (' + from + '): ' + src + '\n'
      + 'FIRST translation: ' + (first || '(none)') + '\n'
      + 'Rules: Keep the meaning and tone. Make it natural for a traveler. If FIRST is already natural, return it unchanged. No markdown.\n'
      + 'Return ONLY one JSON object: {"translation":"improved translation in ' + outLangName + '","changed":true|false}';
    if (body.situation) prompt += '\nSituation: ' + String(body.situation).slice(0, 120);
    if (body.glossary) prompt += '\nGlossary: ' + String(body.glossary).slice(0, 500);
    return directCall(prompt, null, { maxTokens: 600, timeoutMs: 16000 }, pk).then(function (res) {
      var o = parseJsonLoose(res.text) || {};
      var second = String(o.translation || o.second || o.text || '').trim();
      if (!second) second = String(res.text || '').trim();
      var changed = (typeof o.changed === 'boolean') ? o.changed : (!!first && second !== first);
      return { ok: true, pair: from + '>' + to, source: src, first: first, second: second, changed: changed, masked: false, engine: 'byok', model: String(res.model || ''), cached: false, byok: true };
    }, function (err) { onByokError(err, 'retranslate'); return { ok: false, error: 'byok_error' }; });
  }

  /* ------------------------------------------------------------------ *
   *  설정 화면 안내 문구 보강 (#v382ByokNote)
   * ------------------------------------------------------------------ */
  function ensureSettingsNote() {
    try {
      var card = el('aiConnectCard');
      if (!card) return false;
      var note = el('v382ByokNote');
      if (!note) {
        note = document.createElement('div'); note.id = 'v382ByokNote';
        note.innerHTML = '<span class="v382nTx"></span><br><button type="button" id="v382ByokGuideBtn"></button>';
        var leg = el('aiConnectLegacy');
        if (leg && leg.parentNode === card) card.insertBefore(note, leg); else card.insertBefore(note, card.firstChild);
        note.querySelector('#v382ByokGuideBtn').addEventListener('click', function (ev) { try { ev.preventDefault(); } catch (e0) { } openGeminiGuide(); });
      }
      var tx = note.querySelector('.v382nTx');
      var s = t('setNote'), g = t('getKey');
      if (tx && tx.textContent !== s) tx.textContent = s;
      var gb = note.querySelector('#v382ByokGuideBtn');
      if (gb && gb.textContent !== g) gb.textContent = g;
      return true;
    } catch (e) { return false; }
  }

  /* ------------------------------------------------------------------ *
   *  기능 잠금 클릭 가로채기 (window 캡처 — 기존 모듈 리스너보다 먼저)
   * ------------------------------------------------------------------ */
  var FEATURE_SELECTORS = [
    ['retranslate', '#v374RetryBtn'],
    ['diary', '#v377DiaryAiBtn,#v265DiaryBtn,#v265DiaryPickBtn,#v265DiaryRegen'],
    ['course', '[data-v215-act="v229CourseGo"],[data-v215-act="v229CourseRevise"],[data-v215-act="v229CourseRedoDay"]'],
    ['lens', '#aiLiveBtn,[data-v269-run="lens"],#liveFullExplainBtn,#liveFullAskBtn,#aiLiveExplainBtn,#v217LensBtn,#v374ShopRetry']
  ];
  function featureOfTarget(tg) {
    if (!tg || !tg.closest) return '';
    for (var i = 0; i < FEATURE_SELECTORS.length; i++) {
      try { if (tg.closest(FEATURE_SELECTORS[i][1])) return FEATURE_SELECTORS[i][0]; } catch (e) { }
    }
    /* AI 코스 버튼 안쪽(아이콘·글자)은 closest 가 잡지만 [data-v215-act] 가 자식에 있을 때 보정 */
    try {
      var actNode = tg.closest('[data-v215-act]');
      if (actNode) {
        var a = String(actNode.getAttribute('data-v215-act') || '');
        if (a === 'v229CourseGo' || a === 'v229CourseRevise' || a === 'v229CourseRedoDay') return 'course';
      }
    } catch (e1) { }
    return '';
  }
  function onWinClickCapture(ev) {
    try {
      var feat = featureOfTarget(ev && ev.target);
      if (!feat) return;
      if (gate(feat)) return;
      try { ev.preventDefault(); } catch (e0) { }
      try { ev.stopPropagation(); } catch (e1) { }
      try { if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (e2) { }
    } catch (e) { }
  }

  /* ------------------------------------------------------------------ *
   *  기존 모듈 훅 — jbAiCall · jb215.v229.courseGo · jb265 · jb371Modes.goMain
   * ------------------------------------------------------------------ */
  function hookExports() {
    try {
      if (typeof window.jbAiCall === 'function' && !window.jbAiCall.__v382) {
        var origAi = window.jbAiCall;
        var wAi = function (p, i, o) {
          var b = ic(p, i, o);
          if (b) return b;
          return origAi.apply(this, arguments);
        };
        wAi.__v382 = true; wAi.__orig = origAi;
        window.jbAiCall = wAi;
      }
    } catch (e0) { }
    try {
      var v229 = window.jb215 && window.jb215.v229;
      if (v229 && typeof v229.courseGo === 'function' && !v229.courseGo.__v382) {
        var ocg = v229.courseGo;
        var wcg = function () { if (!gate('course')) return false; return ocg.apply(this, arguments); };
        wcg.__v382 = true; wcg.__orig = ocg; v229.courseGo = wcg;
      }
      if (v229 && typeof v229.courseRedoDay === 'function' && !v229.courseRedoDay.__v382) {
        var ocr = v229.courseRedoDay;
        var wcr = function () { if (!gate('course')) return false; return ocr.apply(this, arguments); };
        wcr.__v382 = true; wcr.__orig = ocr; v229.courseRedoDay = wcr;
      }
    } catch (e1) { }
    try {
      if (window.jb374Lens && typeof window.jb374Lens.retranslate === 'function' && !window.jb374Lens.retranslate.__v382) {
        var ort = window.jb374Lens.retranslate;
        var wrt = function (source, opts) {
          if (lockedFor('retranslate')) { showLockModal('retranslate'); return Promise.resolve({ ok: false, error: 'byok_locked' }); }
          return ort.apply(this, arguments);
        };
        wrt.__v382 = true; wrt.__orig = ort; window.jb374Lens.retranslate = wrt;
      }
    } catch (e2) { }
    try {
      if (window.jb371Modes && typeof window.jb371Modes.goMain === 'function' && !window.jb371Modes.goMain.__v382) {
        var ogm = window.jb371Modes.goMain;
        var wgm = function () { var r = ogm.apply(this, arguments); try { setTimeout(function () { maybeNudge('home'); }, 350); } catch (eT) { } return r; };
        wgm.__v382 = true; wgm.__orig = ogm; window.jb371Modes.goMain = wgm;
      }
    } catch (e3) { }
    try {
      if (window.jb175 && typeof window.jb175.toTranslator === 'function' && !window.jb175.toTranslator.__v382) {
        var ott = window.jb175.toTranslator;
        var wtt = function () { var r = ott.apply(this, arguments); try { setTimeout(function () { maybeNudge('home'); }, 350); } catch (eT2) { } return r; };
        wtt.__v382 = true; wtt.__orig = ott; window.jb175.toTranslator = wtt;
      }
    } catch (e4) { }
  }

  /* ------------------------------------------------------------------ *
   *  초기화
   * ------------------------------------------------------------------ */
  var started = false;
  function init() {
    if (started) return; started = true;
    try { firstOpenAt(); } catch (e0) { }
    try { injectCss(); } catch (e1) { }
    try { if (hasKey()) lsSet(LS_NUDGE_DONE, '1'); } catch (e2) { }
    try { if (typeof window !== 'undefined' && window.addEventListener) window.addEventListener('click', onWinClickCapture, true); } catch (e3) { }
    try { hookExports(); } catch (e4) { }
    try { ensureSettingsNote(); } catch (e5) { }
    try { setTimeout(function () { try { hookExports(); ensureSettingsNote(); } catch (eH) { } }, 800); } catch (e6) { }
    /* 앱 열기 · 다시 돌아오기 · 홈 진입 → 자동 안내 (하루 1번 / 2번) */
    try { setTimeout(function () { maybeNudge('app_open'); }, 1800); } catch (e7) { }
    try {
      document.addEventListener('visibilitychange', function () {
        if (document.hidden) return;
        try { hookExports(); ensureSettingsNote(); setTimeout(function () { maybeNudge('resume'); }, 450); } catch (e8) { }
      }, false);
    } catch (e9) { }
    try { window.addEventListener('focus', function () { setTimeout(function () { maybeNudge('focus'); }, 500); }); } catch (e10) { }
    try { setInterval(function () { try { if (document.hidden) return; hookExports(); ensureSettingsNote(); } catch (e11) { } }, 1200); } catch (e12) { }
  }

  /* ------------------------------------------------------------------ *
   *  내보내기
   * ------------------------------------------------------------------ */
  window.jb382Byok = {
    version: VERSION, WORKER: WORKER, DAY_MS: DAY_MS, LOCK_DAYS: LOCK_DAYS, LOCK_ALL_DAYS: LOCK_ALL_DAYS, NUDGE_GAP_MS: NUDGE_GAP_MS,
    LS: { FIRST_OPEN: LS_FIRST_OPEN, NUDGE_DAY: LS_NUDGE_DAY, NUDGE_COUNT: LS_NUDGE_COUNT, NUDGE_LAST: LS_NUDGE_LAST, NUDGE_DONE: LS_NUDGE_DONE, ALLOW_WORKER: LS_ALLOW_WORKER },
    T: T, t: t, lang: lang,
    geminiKey: geminiKey, hasKey: hasKey, hasCf: hasCf, personalProvider: personalProvider, tier: tier, isFree: isFree,
    firstOpenAt: firstOpenAt, elapsedDays: elapsedDays, stage: stage, trialDaysLeft: trialDaysLeft,
    lockedFor: lockedFor, publicAllowed: publicAllowed, gate: gate, allowWorkerActive: allowWorkerActive,
    showLockModal: showLockModal, closeLockModal: closeLockModal, modalOpen: modalOpen,
    showNudgeModal: showNudgeModal, closeNudgeModal: closeNudgeModal, nudgeOpen: nudgeOpen,
    maybeNudge: maybeNudge, canNudge: canNudge, nudgeState: nudgeState,
    showErrModal: showErrModal, closeErrModal: closeErrModal, errModalOpen: errModalOpen,
    showErrBanner: showErrBanner, closeErrBanner: closeErrBanner, errBannerOpen: errBannerOpen, lensResultsShown: lensResultsShown,
    ic: ic, intercept: ic, aiLensOpen: aiLensOpen, directCall: directCall, workerCall: workerCall, shopSearch: shopSearch, retranslate: retranslate, onByokError: onByokError,
    ensureSettingsNote: ensureSettingsNote, openApiConnect: openApiConnect, openGeminiGuide: openGeminiGuide,
    _debug: { parseJsonLoose: parseJsonLoose, mallLinksFor: mallLinksFor, scrub: scrub, legacyProxyOpen: legacyProxyOpen, workerAliLookup: workerAliLookup423 }
  };

  try {
    if (typeof document === 'undefined') { /* 단독 검사 */ }
    else if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  } catch (eW) { }
})();
