/* =====================================================================
   v347 ⑭⑮⑯ BeeChat 확장 — 자동 번역 · 헤더 QR 개인 초대 · 밀기(↑)/당기기(↓) 친구 연결
     ⑭ 메시지 자동 번역 (설계 §14)
        · 서버에는 발신자가 쓴 원문 그대로 저장한다 (이 모듈은 표시만 바꾼다)
        · 수신자 폰의 앱 언어 기준(1:1·단체방 공통) — 번역본 크게 + 원문 작게
        · 방 상단 [자동번역 ON/OFF] 토글 (localStorage jb347_auto_tr · 기본 ON)
        · 번역 우선순위: 내장 문장표 → window.__jb347Translator(테스트/외부 훅)
          → v370 번역기 앱 API(window.jbTranslateQ) → 구글 번역 웹(gtx) → AndroidNative.mlTranslate → 없으면 원문 유지
     ⑮ 헤더 QR 개인 초대 (설계 §15)
        · https://june-bee.pages.dev/?invite=<내코드> QR 생성 (v341 QR 생성기 재사용 · v348: /r/<코드> 는 SPA 폴백으로 부팅 실패해서 쿼리 링크로 변경)
        · ?invite=코드 · #invite=코드 · /r/<코드> 파싱 → 초대 안내 배너 + 친구 연결
     ⑯ 비동시 밀기(↑)/당기기(↓) 친구 연결 (설계 §16)
        · 보내는 사람: 위로 밀어 60초 서버 대기 / 받는 사람: 아래로 당겨 받기
        · POST /ch3/airdrop/push · /ch3/airdrop/pull (미배포 시 60초 대기 안내로 폴백)
   ch3-messenger.js render() 끝에서 window.jb347Ch3.afterRender() 를 호출한다.
   ===================================================================== */
(function(){
  'use strict';
  var LANGS = ['ko','en','ja','zh','th','vi','es'];
  function normLang(v){
    var l = String(v || '').toLowerCase().split(/[-_]/)[0];
    if(l === 'kr') l = 'ko';
    if(l === 'zh') return 'zh';
    if(LANGS.indexOf(l) < 0) return 'ko';
    return l;
  }
  function lang(){
    try{ if(window.JB_LANG) return normLang(window.JB_LANG); }catch(e0){}
    try{ if(document && document.documentElement && document.documentElement.lang) return normLang(document.documentElement.lang); }catch(e1){}
    try{ var s = localStorage.getItem('ui_lang_v1') || localStorage.getItem('jb_lang'); if(s) return normLang(s); }catch(e2){}
    try{ var st = window.JB_CH3_MESSENGER && window.JB_CH3_MESSENGER.getState ? window.JB_CH3_MESSENGER.getState() : null; if(st && st.lang) return normLang(st.lang); }catch(e3){}
    return 'ko';
  }
  function L(row){ return row ? String(row[lang()] || row.en || row.ko || '') : ''; }
  var T = {
    qrAria:{ko:'QR 개인 초대', en:'QR personal invite', ja:'QR 個人招待', zh:'QR 个人邀请', th:'QR เชิญส่วนตัว', vi:'QR mời cá nhân', es:'QR de invitación personal', ru:'Персональное QR-приглашение'},
    addAria:{ko:'친구 추가', en:'Add friend', ja:'友だち追加', zh:'添加好友', th:'เพิ่มเพื่อน', vi:'Thêm bạn', es:'Añadir amigo', ru:'Добавить друга'},
    qrTitle:{ko:'▦ QR 개인 초대', en:'▦ QR personal invite', ja:'▦ QR 個人招待', zh:'▦ QR 个人邀请', th:'▦ QR เชิญส่วนตัว', vi:'▦ QR mời cá nhân', es:'▦ QR de invitación personal', ru:'▦ Персональное QR-приглашение'},
    qrGuide:{ko:'친구가 이 QR을 찍으면 내 초대 링크가 열려요 · 설치·가입하면 BeeChat 친구 요청이 자동으로 연결돼요', en:'When a friend scans this QR, your invite link opens · after installing/signing up, the BeeChat friend request connects automatically', ja:'友だちがこのQRを読み取ると招待リンクが開きます · インストール・登録するとBeeChatの友だち申請が自動でつながります', zh:'朋友扫描此二维码即可打开我的邀请链接 · 安装并注册后，BeeChat 好友申请会自动连接', th:'เมื่อเพื่อนสแกน QR นี้ ลิงก์เชิญจะเปิดขึ้น · หลังติดตั้ง/สมัคร BeeChat คำขอเพื่อนจะเชื่อมต่ออัตโนมัติ', vi:'Khi bạn bè quét QR này, liên kết mời của bạn sẽ mở · sau khi cài đặt/đăng ký, lời mời kết bạn BeeChat tự động kết nối', es:'Cuando un amigo escanee este QR se abre tu enlace de invitación · tras instalar/registrarse, la solicitud de amistad de BeeChat se conecta automáticamente', ru:'Когда друг сканирует этот QR-код, открывается ваша ссылка для приглашения · после установки/регистрации запрос на добавление в друзья BeeChat подключается автоматически'},
    qrMyLink:{ko:'내 초대 링크', en:'My invite link', ja:'招待リンク', zh:'我的邀请链接', th:'ลิงก์เชิญของฉัน', vi:'Liên kết mời của tôi', es:'Mi enlace de invitación', ru:'Моя ссылка для приглашения'},
    copy:{ko:'📋 링크 복사', en:'📋 Copy link', ja:'📋 リンクをコピー', zh:'📋 复制链接', th:'📋 คัดลอกลิงก์', vi:'📋 Sao chép liên kết', es:'📋 Copiar enlace', ru:'📋 Скопировать ссылку'},
    copied:{ko:'초대 링크를 복사했어요', en:'Invite link copied', ja:'招待リンクをコピーしました', zh:'已复制邀请链接', th:'คัดลอกลิงก์เชิญแล้ว', vi:'Đã sao chép liên kết mời', es:'Enlace de invitación copiado', ru:'Ссылка для приглашения скопирована.'},
    share:{ko:'📤 공유하기', en:'📤 Share', ja:'📤 共有', zh:'📤 分享', th:'📤 แชร์', vi:'📤 Chia sẻ', es:'📤 Compartir', ru:'📤 Поделиться'},
    qrScan:{ko:'📷 QR 찍기', en:'📷 Scan QR', ja:'📷 QRを読み取る', zh:'📷 扫二维码', th:'📷 สแกน QR', vi:'📷 Quét QR', es:'📷 Escanear QR', ru:'📷 Сканируйте QR'},
    qrScanTitle:{ko:'📷 친구 QR 찍기', en:'📷 Scan a friend’s QR', ja:'📷 友だちのQRを読み取る', zh:'📷 扫好友的二维码', th:'📷 สแกน QR ของเพื่อน', vi:'📷 Quét QR của bạn bè', es:'📷 Escanear el QR de un amigo', ru:'📷 Отсканируйте QR-код друга'},
    qrScanGuide:{ko:'친구 화면의 초대 QR을 비춰 주세요', en:'Point the camera at your friend’s invite QR', ja:'友だちの招待QRにカメラを向けてください', zh:'请把相机对准好友的邀请二维码', th:'หันกล้องไปที่ QR เชิญของเพื่อน', vi:'Hướng camera vào QR mời của bạn bè', es:'Apunta la cámara al QR de invitación de tu amigo', ru:'Наведите камеру на QR-код приглашения вашего друга.'},
    qrNotInvite:{ko:'June bee 초대 QR이 아니에요', en:'That is not a June bee invite QR', ja:'June bee の招待QRではありません', zh:'这不是 June bee 的邀请二维码', th:'ไม่ใช่ QR เชิญของ June bee', vi:'Không phải QR mời của June bee', es:'No es un QR de invitación de June bee', ru:'Это не QR-приглашение на июньскую пчелу'},
    qrScanFail:{ko:'QR을 읽지 못했어요 · 카메라 권한을 확인해 주세요', en:'Could not read the QR · check camera permission', ja:'QRを読み取れませんでした · カメラの権限を確認してください', zh:'没能读取二维码 · 请检查相机权限', th:'อ่าน QR ไม่ได้ · ตรวจสอบสิทธิ์กล้อง', vi:'Không đọc được QR · hãy kiểm tra quyền camera', es:'No se pudo leer el QR · revisa el permiso de cámara', ru:'Не удалось прочитать QR · проверьте разрешение камеры'},
    qrScanWeb:{ko:'QR 찍기는 카메라가 있는 앱·브라우저에서 쓸 수 있어요', en:'QR scanning needs a device with a camera', ja:'QR読み取りにはカメラが必要です', zh:'扫描二维码需要带摄像头的设备', th:'การสแกน QR ต้องมีกล้อง', vi:'Quét QR cần thiết bị có camera', es:'Escanear QR necesita un dispositivo con cámara', ru:'Для сканирования QR требуется устройство с камерой'},
    close:{ko:'닫기', en:'Close', ja:'閉じる', zh:'关闭', th:'ปิด', vi:'Đóng', es:'Cerrar', ru:'Закрывать'},
    inviteGot:{ko:'🎉 초대장을 받았어요 — 코드 {c}', en:'🎉 Invite received — code {c}', ja:'🎉 招待状が届きました — コード {c}', zh:'🎉 收到邀请 — 代码 {c}', th:'🎉 ได้รับคำเชิญ — รหัส {c}', vi:'🎉 Đã nhận lời mời — mã {c}', es:'🎉 Invitación recibida — código {c}', ru:'🎉 Приглашение получено — код {c}'},
    inviteJoin:{ko:'친구 연결하기', en:'Connect friend', ja:'友だちとつながる', zh:'连接好友', th:'เชื่อมต่อเพื่อน', vi:'Kết nối bạn bè', es:'Conectar amigo', ru:'Подключить друга'},
    inviteDone:{ko:'친구 연결을 보냈어요', en:'Friend connection sent', ja:'友だち申請を送りました', zh:'已发送好友连接', th:'ส่งคำขอเชื่อมต่อเพื่อนแล้ว', vi:'Đã gửi lời kết nối bạn bè', es:'Conexión de amistad enviada', ru:'Друзья отправлены'},
    autoTr:{ko:'자동번역', en:'Auto-translate', ja:'自動翻訳', zh:'自动翻译', th:'แปลอัตโนมัติ', vi:'Tự động dịch', es:'Traducción auto', ru:'Автоматический перевод'},
    trTag:{ko:'🌐 자동번역', en:'🌐 Auto-translated', ja:'🌐 自動翻訳', zh:'🌐 自动翻译', th:'🌐 แปลอัตโนมัติ', vi:'🌐 Tự động dịch', es:'🌐 Traducido automáticamente', ru:'🌐 Автоматический перевод'},
    airTitle:{ko:'밀기(↑)·당기기(↓) 명함 건네기', en:'Push(↑) · Pull(↓) contact cards', ja:'押し上げ(↑)・引き下げ(↓) 名刺渡し', zh:'上推(↑)·下拉(↓) 交换名片', th:'ดันขึ้น(↑)·ดึงลง(↓) ส่งนามบัตร', vi:'Đẩy lên(↑)·Kéo xuống(↓) trao danh thiếp', es:'Empujar(↑)·Tirar(↓) tarjetas de contacto', ru:'Нажать(↑) · Вытянуть(↓) карточки контактов'},
    airSub:{ko:'동시에 안 해도 돼요 · 보내는 사람이 위로 밀어 60초 대기, 받는 사람이 아래로 당기면 같은 동네에서 연결돼요 (블루투스 OFF 가능)', en:'No need to do it at the same time · sender pushes up and waits 60s, receiver pulls down to connect nearby (Bluetooth can be off)', ja:'同時でなくてOK · 送る人が上に押して60秒待ち、受け取る人が下に引くと近くでつながります（Bluetooth OFF可）', zh:'不用同时操作 · 发送者上推并等待60秒，接收者下拉即可在同一地区连接（蓝牙可关闭）', th:'ไม่ต้องทำพร้อมกัน · คนส่งดันขึ้นแล้วรอ 60 วินาที คนรับดึงลงเพื่อเชื่อมต่อในพื้นที่เดียวกัน (ปิดบลูทูธได้)', vi:'Không cần làm cùng lúc · người gửi đẩy lên chờ 60 giây, người nhận kéo xuống để kết nối gần đó (tắt Bluetooth được)', es:'No hace falta a la vez · quien envía empuja y espera 60 s, quien recibe tira para conectar cerca (Bluetooth puede estar apagado)', ru:'Нет необходимости делать это одновременно · отправитель нажимает вверх и ждет 60 секунд, получатель опускает вниз, чтобы подключиться поблизости (Bluetooth может быть отключен)'},
    airPush:{ko:'↑ 위로 밀어 보내기', en:'↑ Push to send', ja:'↑ 上に押して送る', zh:'↑ 上推发送', th:'↑ ดันขึ้นเพื่อส่ง', vi:'↑ Đẩy lên để gửi', es:'↑ Empujar para enviar', ru:'↑ Нажмите, чтобы отправить'},
    airPull:{ko:'↓ 아래로 당겨 받기', en:'↓ Pull to receive', ja:'↓ 下に引いて受け取る', zh:'↓ 下拉接收', th:'↓ ดึงลงเพื่อรับ', vi:'↓ Kéo xuống để nhận', es:'↓ Tirar para recibir', ru:'↓ Потяните, чтобы получить'},
    waiting:{ko:'📡 60초 동안 기다리는 중…', en:'📡 Waiting for 60 seconds…', ja:'📡 60秒間待機中…', zh:'📡 正在等待60秒…', th:'📡 กำลังรอ 60 วินาที…', vi:'📡 Đang chờ 60 giây…', es:'📡 Esperando 60 segundos…', ru:'📡 Ждём 60 секунд…'},
    waitDesc:{ko:'상대가 ↓ 당기면 내 명함 카드가 연결돼요 · 남은 시간 {s}초', en:'When they pull ↓ your contact card connects · {s}s left', ja:'相手が↓引くと名刺カードがつながります · 残り {s}秒', zh:'对方下拉 ↓ 后我的名片就会连接 · 剩余 {s} 秒', th:'เมื่ออีกฝ่ายดึง ↓ นามบัตรของคุณจะเชื่อมต่อ · เหลือ {s} วินาที', vi:'Khi họ kéo ↓ danh thiếp của bạn sẽ kết nối · còn {s} giây', es:'Cuando la otra persona tire ↓ tu tarjeta se conecta · quedan {s} s', ru:'Когда они тянут ↓ ваша карточка контакта подключается · осталось {s}s'},
    waitDone:{ko:'대기 시간이 끝났어요 · 다시 위로 밀어 주세요', en:'Waiting time is over · push up again', ja:'待機時間が終わりました · もう一度上に押してください', zh:'等待时间已结束 · 请再次上推', th:'หมดเวลารอแล้ว · โปรดดันขึ้นอีกครั้ง', vi:'Hết thời gian chờ · hãy đẩy lên lần nữa', es:'Se acabó la espera · empuja de nuevo', ru:'Время ожидания истекло · оттолкнитесь еще раз'},
    cancel:{ko:'취소', en:'Cancel', ja:'キャンセル', zh:'取消', th:'ยกเลิก', vi:'Hủy', es:'Cancelar', ru:'Отмена'},
    pulling:{ko:'↓ 당기는 중…', en:'↓ Pulling…', ja:'↓ 引き寄せ中…', zh:'↓ 下拉中…', th:'↓ กำลังดึง…', vi:'↓ Đang kéo…', es:'↓ Tirando…', ru:'↓ Вытягивание…'},
    pullNone:{ko:'근처에 대기 중인 카드가 없어요 · 상대가 ↑ 밀어 둔 60초 안에 ↓ 당기면 받을 수 있어요', en:'No waiting card nearby · pull ↓ within the 60 seconds after they push ↑', ja:'近くに待機中のカードがありません · 相手が↑押して待っている60秒以内に↓引くと受け取れます', zh:'附近没有等待中的卡片 · 对方上推 ↑ 后 60 秒内下拉 ↓ 即可领取', th:'ไม่มีบัตรที่รออยู่ใกล้ๆ · ดึง ↓ ภายใน 60 วินาทีหลังอีกฝ่ายดัน ↑', vi:'Không có thẻ nào đang chờ gần đây · kéo ↓ trong 60 giây sau khi họ đẩy ↑', es:'No hay tarjeta esperando cerca · tira ↓ dentro de los 60 s tras su empuje ↑', ru:'Рядом нет ожидающей карты · потяните ↓ в течение 60 секунд после того, как они нажмут ↑'},
    pullGot:{ko:'🎉 연결됐어요 — {n}님의 명함 카드', en:'🎉 Connected — contact card from {n}', ja:'🎉 つながりました — {n}さんの名刺カード', zh:'🎉 已连接 — {n} 的名片', th:'🎉 เชื่อมต่อแล้ว — นามบัตรของ {n}', vi:'🎉 Đã kết nối — danh thiếp của {n}', es:'🎉 Conectado — tarjeta de {n}', ru:'🎉 На связи — карточка контакта от {n}'},
    sendReq:{ko:'친구 요청 보내기', en:'Send friend request', ja:'友だち申請を送る', zh:'发送好友申请', th:'ส่งคำขอเป็นเพื่อน', vi:'Gửi lời mời kết bạn', es:'Enviar solicitud de amistad', ru:'Отправить запрос на добавление в друзья'},
    reqSent:{ko:'친구 요청을 보냈어요', en:'Friend request sent', ja:'友だち申請を送りました', zh:'已发送好友申请', th:'ส่งคำขอเป็นเพื่อนแล้ว', vi:'Đã gửi lời mời kết bạn', es:'Solicitud de amistad enviada', ru:'Запрос на добавление в друзья отправлен'},
    /* v368: 밀기·당기기 카드의 [친구 요청 보내기] — 성공/실패 구분 (서버에 실제로 저장) */
    reqDone:{ko:'신청함', en:'Requested', ja:'申請済み', zh:'已申请', th:'ส่งคำขอแล้ว', vi:'Đã gửi', es:'Solicitado', ru:'Запрошено'},
    reqFail:{ko:'친구 신청을 보내지 못했어요', en:'Could not send the friend request', ja:'友だち申請を送れませんでした', zh:'好友申请发送失败', th:'ส่งคำขอเป็นเพื่อนไม่สำเร็จ', vi:'Không gửi được lời mời kết bạn', es:'No se pudo enviar la solicitud', ru:'Не удалось отправить запрос на добавление в друзья'},
    reqNetwork:{ko:'서버에 연결하지 못했어요 · 다시 시도해 주세요', en:'Couldn\'t reach the server · please try again', ja:'サーバーに接続できませんでした · もう一度お試しください', zh:'无法连接服务器 · 请重试', th:'เชื่อมต่อเซิร์ฟเวอร์ไม่ได้ · กรุณาลองอีกครั้ง', vi:'Không kết nối được máy chủ · vui lòng thử lại', es:'No se pudo conectar con el servidor · inténtalo de nuevo', ru:'Не удалось связаться с сервером · попробуйте еще раз'},
    reqAlreadyFriends:{ko:'이미 친구예요', en:'You\'re already friends', ja:'すでに友だちです', zh:'已经是好友了', th:'เป็นเพื่อนกันอยู่แล้ว', vi:'Đã là bạn bè rồi', es:'Ya son amigos', ru:'Вы уже друзья'},
    reqIncoming:{ko:'상대가 먼저 보낸 요청이 있어요 · 친구 탭에서 수락해 주세요', en:'They already sent you a request · accept it in the Friends tab', ja:'相手から申請が届いています · 友だちタブで承認してください', zh:'对方已向你发送申请 · 请在好友页接受', th:'อีกฝ่ายส่งคำขอมาแล้ว · กรุณารับในแท็บเพื่อน', vi:'Họ đã gửi lời mời trước · hãy chấp nhận ở tab Bạn bè', es:'Ya te enviaron una solicitud · acéptala en la pestaña Amigos', ru:'Вам уже отправили запрос · примите его во вкладке «Друзья»'},
    reqNotFound:{ko:'계정을 찾을 수 없어요', en:'Account not found', ja:'アカウントが見つかりません', zh:'找不到该账号', th:'ไม่พบบัญชีนี้', vi:'Không tìm thấy tài khoản', es:'No se encontró la cuenta', ru:'Аккаунт не найден'},
    reqUnauthorized:{ko:'로그인이 만료됐어요 · 다시 로그인해 주세요', en:'Session expired · please sign in again', ja:'ログインの有効期限が切れました · 再度ログインしてください', zh:'登录已过期 · 请重新登录', th:'เซสชันหมดอายุแล้ว · กรุณาเข้าสู่ระบบอีกครั้ง', vi:'Phiên đã hết hạn · hãy đăng nhập lại', es:'La sesión expiró · inicia sesión de nuevo', ru:'Сессия истекла · пожалуйста, войдите снова'},
    reqBlocked:{ko:'친구 신청을 보낼 수 없는 상태예요', en:'Can\'t send a friend request to this account', ja:'このアカウントには友だち申請を送れません', zh:'无法向该账号发送好友申请', th:'ไม่สามารถส่งคำขอเป็นเพื่อนไปยังบัญชีนี้ได้', vi:'Không thể gửi lời mời kết bạn tới tài khoản này', es:'No se puede enviar una solicitud a esta cuenta', ru:'Не могу отправить запрос на добавление в друзья этому аккаунту'},
    airDemo:{ko:'🧪 서버 준비 중 — 이 기기에서 시연으로 보여 줘요', en:'🧪 Server not live yet — showing a local demo', ja:'🧪 サーバー準備中 — この端末でデモ表示しています', zh:'🧪 服务器准备中 — 正在本机演示', th:'🧪 เซิร์ฟเวอร์ยังไม่พร้อม — แสดงเดโมในเครื่อง', vi:'🧪 Máy chủ chưa sẵn sàng — đang hiển thị bản demo trên máy', es:'🧪 Servidor aún no activo — mostrando una demo local', ru:'🧪 Сервер еще не запущен — показываем локальную демо-версию'}
  };
  function t(k, vars){
    var s = L(T[k] || {}) || k;
    if(vars){ for(var x in vars){ if(Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); } }
    return s;
  }
  function esc(s){ return String(s == null ? '' : s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
  function byId(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function closest(n, sel){ try{ return n && n.closest ? n.closest(sel) : null; }catch(e){ return null; } }
  function toast(msg){
    try{ var te = byId('ch3Toast'); if(te){ te.textContent = msg; te.classList.add('show'); try{ clearTimeout(window.__v347ToastT); }catch(e0){} window.__v347ToastT = setTimeout(function(){ try{ te.classList.remove('show'); }catch(e1){} }, 2400); return; } }catch(e2){}
    try{ if(window.v234Toast) window.v234Toast(msg); }catch(e3){}
  }
  function ch3state(){ try{ return (window.JB_CH3_MESSENGER && window.JB_CH3_MESSENGER.getState) ? window.JB_CH3_MESSENGER.getState() : null; }catch(e){ return null; } }
  /* v365 (#18): 세션 키 통일 — jb_ch3_session (예전 jb_ch3_session_v1 도 읽는다) · 세션이 있을 때만 실제 워커 */
  function apiBase(){
    try{ var b = String(window.JB_CH3_API_BASE || '').replace(/\/+$/, ''); if(!b) return ''; return (window.JB_CH3_SESSION || localStorage.getItem('jb_ch3_session') || localStorage.getItem('jb_ch3_session_v1') || '') ? b : ''; }catch(e){ return ''; }
  }
  function apiToken(){ try{ return String(window.JB_CH3_SESSION || localStorage.getItem('jb_ch3_session') || localStorage.getItem('jb_ch3_session_v1') || ''); }catch(e){ return ''; } }

  /* ===================== CSS ===================== */
  function injectCss(){
    try{
      if(byId('v347Ch3Css')) return;
      var st = document.createElement('style'); st.id = 'v347Ch3Css';
      st.textContent =
        '#v347AutoTrToggle{font-size:10.5px;padding:0 8px;height:28px;border-radius:999px;white-space:nowrap;flex:0 0 auto}' +
        '#v347AutoTrToggle.off{background:var(--v-chip,#ECEFF3);color:var(--v-mute,#6E7686);border-color:var(--v-line,#E1E4EA)}' +
        '#v347QrInviteBtn{font-size:16px;font-weight:900;line-height:1}' +
        '.ch3-bubble.v347translated{display:flex;flex-direction:column;gap:3px}' +
        '.v347tr-main{font-weight:600;line-height:1.38}' +
        '.v347tr-orig{font-size:10.5px;font-weight:600;color:var(--v-mute,#6E7686);line-height:1.3;opacity:.85}' +
        '.v347tr-tag{font-size:9.5px;font-weight:800;color:var(--v-sub,#474E5C);letter-spacing:-.1px}' +
        '.v347invbanner{display:flex;flex-direction:column;gap:6px;margin:0 0 10px;padding:11px 12px;border-radius:15px;border:1.5px solid #D97706;background:#FFF7E0;color:#7C2D12;font-size:12px;font-weight:800;line-height:1.4}' +
        'html[data-theme="dark"] .v347invbanner{background:#3A2A12;color:#FDE68A;border-color:#92610C}' +
        '.v347invbanner button{align-self:flex-start;padding:7px 12px;border-radius:11px;border:0;background:#D97706;color:#fff;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer}' +
        '.v347air{margin:2px 0 10px;padding:11px 12px;border-radius:16px;border:1.5px solid var(--v-line2,#CFD3DB);background:var(--v-surface,#fff);color:var(--v-text,#111318);touch-action:pan-x;user-select:none;-webkit-user-select:none}' +
        '.v347air b{display:block;font-size:12.5px;font-weight:900;margin:0 0 3px}' +
        '.v347air.collapsed{padding:9px 12px}' +
        '.v347air.collapsed b{margin:0;display:flex;align-items:center;gap:6px;cursor:pointer;min-height:24px}' +
        '.v347air.collapsed p,.v347air.collapsed .v347airBtns,.v347air.collapsed .v347airHint{display:none !important}' +
        '.v347airHead{cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        '.v347airChev{margin-left:auto;font-style:normal;font-size:11px;font-weight:900;color:var(--v-mute,#6E7686)}' +
        '.v347air b{display:flex;align-items:center;gap:6px}' +
        '.v347air p{margin:0 0 8px;font-size:10.5px;font-weight:600;line-height:1.4;color:var(--v-sub,#474E5C);word-break:keep-all}' +
        '.v347airBtns{display:flex;gap:6px}' +
        '.v347airBtns button{flex:1 1 0;min-width:0;min-height:38px;padding:7px 6px;border-radius:11px;border:1px solid var(--v-line2,#CFD3DB);background:var(--v-surface2,#F6F7F9);color:var(--v-text,#111318);font-family:inherit;font-size:11px;font-weight:900;line-height:1.2;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        '.v347airHint{margin:6px 0 0;font-size:10px;font-weight:700;color:var(--v-mute,#6E7686);text-align:center;min-height:13px}' +
        '.v347airmeta{margin:-2px 0 10px;text-align:center;font-size:11.5px;font-weight:800;color:var(--v-sub,#474E5C);word-break:break-all}' +
        '.v347airmeta b{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:12.5px;font-weight:900;color:var(--v-text,#111318)}' +
        '.v347air.dragup{box-shadow:0 -4px 0 -1px #FFD43B inset}' +
        '.v347air.dragdown{box-shadow:0 4px 0 -1px #FFD43B inset}' +
        '#v347Modal{position:fixed;inset:0;z-index:99995;display:flex;align-items:center;justify-content:center;padding:14px;box-sizing:border-box;background:rgba(10,12,16,.55)}' +
        '#v347Modal[hidden]{display:none !important}' +
        '#v347ModalCard{width:100%;max-width:420px;max-height:88dvh;overflow-y:auto;background:var(--v-sheet,#fff);color:var(--v-text,#111318);border-radius:20px;padding:16px 15px;box-sizing:border-box;box-shadow:0 18px 60px rgba(0,0,0,.35);font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif}' +
        '#v347ModalTitle{margin:0 0 6px;font-size:16px;font-weight:900;line-height:1.25}' +
        '#v347ModalSub{margin:0 0 10px;font-size:11.5px;font-weight:700;line-height:1.45;color:var(--v-sub,#474E5C);word-break:keep-all}' +
        '#v347QrCv{display:block;margin:4px auto 10px;width:min(260px,72vw);height:auto;background:#FFF9E8;border-radius:14px}' +
        '#v347QrLink{display:block;margin:0 0 10px;padding:9px 10px;border-radius:11px;border:1px solid var(--v-line,#E1E4EA);background:var(--v-surface2,#F6F7F9);font-size:11.5px;font-weight:800;word-break:break-all;text-align:center;color:var(--v-text,#111318)}' +
        '.v347mbtns{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}' +
        '.v347mbtn{display:flex;align-items:center;justify-content:center;width:100%;min-width:0;min-height:44px;padding:8px 6px;border-radius:12px;border:1px solid var(--v-line2,#CFD3DB);background:var(--v-surface,#fff);color:var(--v-text,#111318);font-family:inherit;font-size:12px;font-weight:900;line-height:1.2;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;cursor:pointer;box-sizing:border-box}' +
        '@media (max-width:360px){.v347mbtn{font-size:11px;padding:8px 4px}}' +
        '#v357QrScan{position:fixed;inset:0;z-index:100050;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;padding:18px;box-sizing:border-box;background:rgba(8,10,14,.92);color:#fff;font-family:inherit}' +
        '#v357QrScan[hidden]{display:none !important}' +
        '#v357QrScan video{width:min(320px,86vw);height:min(320px,86vw);object-fit:cover;border-radius:16px;background:#000;border:1.5px solid rgba(255,255,255,.35)}' +
        '#v357QrScan p{margin:0;font-size:13px;font-weight:900;text-align:center}' +
        '#v357QrScan button{min-height:42px;padding:8px 18px;border-radius:12px;border:1.5px solid rgba(255,255,255,.5);background:rgba(255,255,255,.14);color:#fff;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
        '.v347mbtn.pri{background:#FFD43B;border-color:#171200;color:#171200}' +
        '#v347AirTxt{margin:8px 0 12px;padding:12px;border-radius:14px;border:1.5px dashed var(--v-line2,#CFD3DB);background:var(--v-surface2,#F6F7F9);font-size:12.5px;font-weight:800;line-height:1.5;text-align:center;word-break:keep-all}' +
        '.v347bigicon{display:block;text-align:center;font-size:38px;line-height:1;margin:2px 0 6px}' +
        'html[data-theme="dark"] #v347ModalCard{--v-sheet:#16191F;--v-text:#F2F4F8;--v-sub:#BAC2CF;--v-line:#292E39;--v-line2:#3B4354;--v-surface:#16191F;--v-surface2:#1C2028}';
      (document.head || document.documentElement).appendChild(st);
    }catch(e){}
  }

  /* ===================== ⑭ 자동 번역 ===================== */
  var LS_AUTO = 'jb347_auto_tr';
  var LS_TRCACHE = 'jb347_tr_cache_v1';
  var trCache = null;
  function autoTrOn(){ try{ return localStorage.getItem(LS_AUTO) !== '0'; }catch(e){ return true; } }
  function setAutoTr(on){ try{ localStorage.setItem(LS_AUTO, on ? '1' : '0'); }catch(e){} }
  function cacheLoad(){
    if(trCache) return trCache;
    trCache = {};
    try{ var raw = localStorage.getItem(LS_TRCACHE); if(raw){ var o = JSON.parse(raw); if(o && typeof o === 'object') trCache = o; } }catch(e){ trCache = {}; }
    return trCache;
  }
  function cacheSave(){
    try{
      var c = cacheLoad(); var keys = Object.keys(c);
      if(keys.length > 250){ for(var i = 0; i < keys.length - 250; i++) delete c[keys[i]]; }
      localStorage.setItem(LS_TRCACHE, JSON.stringify(c));
    }catch(e){}
  }
  function detectLangOf(text){
    var s = String(text || '');
    if(!s) return '';
    if(/[\uAC00-\uD7A3\u1100-\u11FF\u3130-\u318F]/.test(s)) return 'ko';
    if(/[\u3040-\u30FF]/.test(s)) return 'ja';
    if(/[\u4E00-\u9FFF]/.test(s)) return 'zh';
    if(/[\u0E00-\u0E7F]/.test(s)) return 'th';
    if(/[ăâđêôơưĂÂĐÊÔƠƯ]/.test(s)) return 'vi';
    if(/[A-Za-z]/.test(s)) return 'en';
    return '';
  }
  /* 내장 문장표 — 자주 쓰는 여행 인사·일정 문장 (ko → 6개 국어 / en → ko) */
  var TR_DICT = {
    '안녕하세요! 번역기 앱에서 보고 왔어요 👋': { en:'Hello! I found you through the translator app 👋', ja:'こんにちは！翻訳アプリで見ました 👋', zh:'你好！我在翻译应用里看到你了 👋', th:'สวัสดี! เห็นคุณจากแอปแปลภาษา 👋', vi:'Xin chào! Tôi thấy bạn qua ứng dụng dịch 👋', es:'¡Hola! Te vi en la app de traducción 👋', ru:'Привет! Я нашла вас через приложение-переводчик 👋' },
    '안녕하세요! 3월에 파타야 가요?': { en:'Hello! Are you going to Pattaya in March?', ja:'こんにちは！3月にパタヤへ行きますか？', zh:'你好！三月份去芭提雅吗？', th:'สวัสดี! มีนาคมจะไปพัทยาไหม?', vi:'Xin chào! Tháng 3 bạn đi Pattaya à?', es:'¡Hola! ¿Vas a Pattaya en marzo?', ru:'Привет! Собираетесь в Паттайю в марте?' },
    '파타야 추천 숙소 알려줄 수 있어요?': { en:'Could you recommend a place to stay in Pattaya?', ja:'パタヤのおすすめの宿を教えてもらえますか？', zh:'能推荐一下芭提雅的住宿吗？', th:'ช่วยแนะนำที่พักในพัทยาได้ไหม?', vi:'Bạn có thể gợi ý chỗ ở ở Pattaya không?', es:'¿Puedes recomendar alojamiento en Pattaya?', ru:'Не могли бы вы порекомендовать место для ночлега в Паттайе?' },
    '맑아요 ☀️ 지금 18도!': { en:'It’s clear ☀️ 18°C right now!', ja:'晴れています ☀️ 今18度！', zh:'晴朗 ☀️ 现在18度！', th:'แดดใส ☀️ ตอนนี้ 18 องศา!', vi:'Trời quang ☀️ Giờ 18 độ!', es:'Despejado ☀️ ¡Ahora 18 grados!', ru:'Ясно ☀️ сейчас 18°С!' },
    '좋아요! 왓아룬 야경 꼭 가요': { en:'Sounds good! We must see Wat Arun at night', ja:'いいですね！ワット・アルンの夜景は絶対に行きます', zh:'好呀！一定要去看郑王庙夜景', th:'ดีเลย! ต้องไปดูวิวกลางคืนวัดอรุณ', vi:'Hay quá! Nhất định phải đi ngắm Wat Arun ban đêm', es:'¡Genial! Tenemos que ver Wat Arun de noche', ru:'Звучит отлично! Мы должны увидеть Ват Арун ночью.' },
    '차이나타운 맛집도 추천할게요': { en:'I’ll also recommend good places in Chinatown', ja:'チャイナタウンのおいしいお店も紹介しますね', zh:'我也会推荐唐人街的美食', th:'จะแนะนำร้านอร่อยในไชน่าทาวน์ด้วย', vi:'Tôi sẽ giới thiệu cả quán ngon ở Phố Tàu', es:'También te recomendaré buenos sitios en Chinatown', ru:'Еще порекомендую хорошие места в Чайнатауне' },
    '내일 수상시장 8시 어때요?': { en:'How about the floating market at 8 tomorrow?', ja:'明日の水上マーケット、8時はいかが？', zh:'明天水上市场8点怎么样？', th:'พรุ่งนี้ตลาดน้ำ 8 โมงเป็นยังไง?', vi:'Mai chợ nổi 8 giờ được không?', es:'¿Qué tal el mercado flotante mañana a las 8?', ru:'Как насчет плавучего рынка завтра в 8?' },
    'Hi Yuki! 오사카 날씨 어때?': { en:'Hi Yuki! How’s the weather in Osaka?', ja:'Hi Yuki! 大阪の天気はどう？', zh:'Hi Yuki! 大阪天气怎么样？', th:'Hi Yuki! อากาศโอซาก้าเป็นยังไง?', vi:'Hi Yuki! Thời tiết Osaka thế nào?', es:'¡Hola Yuki! ¿Qué tiempo hace en Osaka?', ru:'Привет Юки! Как погода в Осаке?' },
    '좋다~ 저녁에 같이 통역 통화 해요': { en:'Nice~ Let’s do an interpreter call together this evening', ja:'いいね〜夜に一緒に通訳通話しよう', zh:'不错～晚上一起打通译电话吧', th:'ดีจัง~ เย็นนี้มาโทรแปลด้วยกัน', vi:'Hay đấy~ Tối nay gọi phiên dịch cùng nhau nhé', es:'Qué bien~ Llamemos con intérprete esta noche', ru:'Отлично~ Давай сегодня вечером вместе позвоним переводчику.' },
    '수상시장은 아침이 좋대요': { en:'They say the floating market is best in the morning', ja:'水上マーケットは朝がいいそうです', zh:'听说水上市场早上最好', th:'เขาว่าตลาดน้ำตอนเช้าดีที่สุด', vi:'Nghe nói chợ nổi đẹp nhất buổi sáng', es:'Dicen que el mercado flotante es mejor por la mañana', ru:'Говорят, плавучий рынок лучше всего утром.' },
    '방콕 여행 일정 공유해요!': { en:'Sharing the Bangkok trip plan!', ja:'バンコク旅行の予定を共有します！', zh:'分享曼谷旅行行程！', th:'มาแชร์แผนเที่ยวกรุงเทพฯ กัน!', vi:'Cùng chia sẻ lịch trình du lịch Bangkok nhé!', es:'¡Comparto el plan de viaje a Bangkok!', ru:'Делюсь планом поездки в Бангкок!' },
    '그 식당 웨이팅 있대요!': { en:'They say that restaurant has a wait!', ja:'あのお店は待ち時間があるそうです！', zh:'听说那家餐厅要排队！', th:'เขาว่าร้านนั้นมีคิวยาว!', vi:'Nghe nói quán đó phải xếp hàng!', es:'¡Dicen que ese restaurante tiene cola!', ru:'Говорят, в этом ресторане нужно ждать!' },
    '동성로 떡볶이집 강추': { en:'Highly recommend the tteokbokki place in Dongseong-ro', ja:'東城路のトッポッキ屋さんが超おすすめ', zh:'强烈推荐东城路的炒年糕店', th:'แนะนำร้านต๊อกบกกีที่ดงซองโน่', vi:'Rất nên thử quán tteokbokki ở Dongseong-ro', es:'Muy recomendada la tteokbokki de Dongseong-ro', ru:'Очень рекомендую место токпокки в Тонсон-ро.' },
    '저도 가보고 싶어요': { en:'I want to go too', ja:'私も行ってみたいです', zh:'我也想去看看', th:'ฉันก็อยากไปเหมือนกัน', vi:'Tôi cũng muốn đi thử', es:'Yo también quiero ir', ru:'я тоже хочу пойти' },
    '토요일 7시 어때요?': { en:'How about Saturday at 7?', ja:'土曜日の7時はいかが？', zh:'周六7点怎么样？', th:'เสาร์นี้ 7 โมงเป็นยังไง?', vi:'Thứ Bảy 7 giờ được không?', es:'¿Qué tal el sábado a las 7?', ru:'Как насчет субботы в 7?' },
    '예약은 제가 할게요': { en:'I’ll make the reservation', ja:'予約は私がします', zh:'我来预订', th:'เดี๋ยวฉันจองให้', vi:'Để tôi đặt chỗ', es:'Yo hago la reserva', ru:'я забронирую' },
    '대구 맛집 공유해요': { en:'Sharing great places to eat in Daegu', ja:'大邱のグルメを共有します', zh:'分享大邱美食', th:'มาแชร์ร้านอร่อยในแทกู', vi:'Chia sẻ quán ngon ở Daegu', es:'Comparto sitios ricos en Daegu', ru:'Делимся отличными местами, где можно поесть в Тэгу' },
    '주말에 가요!': { en:'I’m going this weekend!', ja:'週末に行きます！', zh:'周末去！', th:'ไปเสาร์อาทิตย์นี้!', vi:'Cuối tuần này đi nhé!', es:'¡Voy este fin de semana!', ru:'Я собираюсь на этих выходных!' }
  };
  function trLookup(text, to){
    var row = TR_DICT[text];
    if(row && row[to]) return row[to];
    return '';
  }
  /* ===================== v380 ③ BeeChat 슬랭 3단계 가드 (0원 · 번역 API 호출 전) =====================
     ① 정규화 — 공백·기호·이모지 제거, 반복 문자 압축 (gogogo→go, gooo→go, ㅋㅋㅋㅋ→ㅋㅋ)
     ② 글로벌 슬랭·인사 미니 사전 (go·gogo·lol·ㅋㅋ·ㅎㅎ·ok·thx·brb·omw·np·555 등) → 자연스러운 번역 고정
     ③ 기존 신고 경로(/translate/report)와 조용히 연동 — 동의(jb374_retrans_consent_v1==='1')일 때만, 실패해도 조용히 통과 */
  var V380_SLANG = {
    'go':      { src:'en', ko:'가자!', en:"Let's go!", ja:'行こう！', zh:'走吧！', th:'ไปกันเลย!', vi:'Đi thôi!', es:'¡Vamos!' },
    'gogo':    { src:'en', ko:'가자!', en:"Let's go!", ja:'行こう！', zh:'走吧！', th:'ไปกันเลย!', vi:'Đi thôi!', es:'¡Vamos!' },
    'lol':     { src:'en', ko:'ㅋㅋㅋ', en:'lol', ja:'www', zh:'哈哈哈', th:'555', vi:'haha', es:'jaja', ru:'ржу не могу' },
    'lmao':    { src:'en', ko:'ㅋㅋㅋ', en:'lmao', ja:'www', zh:'哈哈哈', th:'555', vi:'haha', es:'jaja', ru:'Имао' },
    'haha':    { src:'en', ko:'ㅎㅎ', en:'haha', ja:'あはは', zh:'哈哈', th:'555', vi:'haha', es:'jaja', ru:'хаха' },
    'hehe':    { src:'en', ko:'ㅎㅎ', en:'hehe', ja:'ふふ', zh:'呵呵', th:'555', vi:'hihi', es:'jeje', ru:'хе-хе' },
    'xd':      { src:'en', ko:'ㅋㅋ', en:'XD', ja:'www', zh:'哈哈', th:'555', vi:'haha', es:'jaja', ru:'XD' },
    'ㅋㅋ':    { src:'ko', ko:'ㅋㅋ', en:'lol', ja:'www', zh:'哈哈', th:'555', vi:'haha', es:'jaja', ru:'ржу не могу' },
    'ㅎㅎ':    { src:'ko', ko:'ㅎㅎ', en:'hehe', ja:'ふふ', zh:'呵呵', th:'555', vi:'hihi', es:'jeje', ru:'хе-хе' },
    '555':     { src:'th', ko:'ㅋㅋㅋ', en:'haha', ja:'www', zh:'哈哈哈', th:'555', vi:'haha', es:'jaja', ru:'хаха' },
    'ok':      { src:'en', ko:'오케이', en:'OK', ja:'オッケー', zh:'好的', th:'โอเค', vi:'OK', es:'OK', ru:'ХОРОШО' },
    'okay':    { src:'en', ko:'오케이', en:'Okay', ja:'オッケー', zh:'好的', th:'โอเค', vi:'OK', es:'Vale', ru:'Хорошо' },
    'thx':     { src:'en', ko:'고마워', en:'Thanks', ja:'ありがとう', zh:'谢谢', th:'ขอบคุณ', vi:'Cảm ơn', es:'Gracias', ru:'Спасибо' },
    'thanks':  { src:'en', ko:'고마워', en:'Thanks', ja:'ありがとう', zh:'谢谢', th:'ขอบคุณ', vi:'Cảm ơn', es:'Gracias', ru:'Спасибо' },
    'ty':      { src:'en', ko:'고마워', en:'Thanks', ja:'ありがとう', zh:'谢谢', th:'ขอบคุณ', vi:'Cảm ơn', es:'Gracias', ru:'Спасибо' },
    'brb':     { src:'en', ko:'곧 돌아올게', en:'Be right back', ja:'すぐ戻る', zh:'马上回来', th:'เดี๋ยวกลับมา', vi:'Quay lại ngay', es:'Vuelvo enseguida', ru:'Возвращайся сразу же' },
    'omw':     { src:'en', ko:'가는 중', en:'On my way', ja:'向かってる', zh:'在路上了', th:'กำลังไป', vi:'Đang tới', es:'En camino', ru:'На моем пути' },
    'np':      { src:'en', ko:'천만에', en:'No problem', ja:'どういたしまして', zh:'不客气', th:'ไม่เป็นไร', vi:'Không có gì', es:'De nada', ru:'Без проблем' },
    'hi':      { src:'en', ko:'안녕', en:'Hi', ja:'こんにちは', zh:'你好', th:'สวัสดี', vi:'Xin chào', es:'Hola', ru:'Привет' },
    'hello':   { src:'en', ko:'안녕하세요', en:'Hello', ja:'こんにちは', zh:'你好', th:'สวัสดี', vi:'Xin chào', es:'Hola', ru:'Привет' },
    'bye':     { src:'en', ko:'잘 가', en:'Bye', ja:'バイバイ', zh:'再见', th:'บาย', vi:'Tạm biệt', es:'Adiós', ru:'Пока' },
    'yes':     { src:'en', ko:'응', en:'Yes', ja:'うん', zh:'嗯', th:'ใช่', vi:'Vâng', es:'Sí', ru:'Да' },
    'no':      { src:'en', ko:'아니', en:'No', ja:'ううん', zh:'不', th:'ไม่', vi:'Không', es:'No', ru:'Нет' },
    'sure':    { src:'en', ko:'좋아', en:'Sure', ja:'いいよ', zh:'好啊', th:'ได้เลย', vi:'Được', es:'Claro', ru:'Конечно' },
    'idk':     { src:'en', ko:'몰라', en:"I don't know", ja:'わからない', zh:'不知道', th:'ไม่รู้', vi:'Không biết', es:'No sé' },
    'ttyl':    { src:'en', ko:'나중에 얘기해', en:'Talk to you later', ja:'またあとで', zh:'回头聊', th:'เดี๋ยวคุยกันใหม่', vi:'Nói chuyện sau nhé', es:'Hablamos luego', ru:'Поговорим позже' },
    'gn':      { src:'en', ko:'잘 자', en:'Good night', ja:'おやすみ', zh:'晚安', th:'ฝันดี', vi:'Chúc ngủ ngon', es:'Buenas noches', ru:'Спокойной ночи' },
    'gm':      { src:'en', ko:'좋은 아침', en:'Good morning', ja:'おはよう', zh:'早上好', th:'อรุณสวัสดิ์', vi:'Chào buổi sáng', es:'Buenos días', ru:'Доброе утро' },
    'wow':     { src:'en', ko:'와', en:'Wow', ja:'わあ', zh:'哇', th:'โอ้โห', vi:'Ồ', es:'Guau', ru:'Ух ты' },
    'omg':     { src:'en', ko:'세상에', en:'OMG', ja:'うそ', zh:'天哪', th:'โอ้โห', vi:'Trời ơi', es:'Dios mío', ru:'МОЙ БОГ' }
  };
  function v380SlangNorm(text){
    var t = String(text == null ? '' : text);
    /* NFKC 는 ㅋㅋ 같은 호환 자모를 첫가끝 자모(ᄏᄏ)로 바꿔 사전 조회를 깨뜨리므로 쓰지 않는다 */
    t = t.toLowerCase();
    t = t.replace(/[\u2000-\u206F\u2600-\u27BF\uFE0F\u200D]+/g, ' ');
    t = t.replace(/[^0-9a-z\u00C0-\u024F\u1E00-\u1EFF\u0370-\u03FF\u0400-\u04FF\u0E00-\u0E7F\u1100-\u11FF\u3040-\u30FF\u3130-\u318F\u3400-\u4DBF\u4E00-\u9FFF\uAC00-\uD7AF]+/g, ' ');
    t = t.replace(/\s+/g, ' ').trim();
    if(!t) return '';
    var toks = t.split(' '), out = [];
    for(var i = 0; i < toks.length; i++){
      var w = toks[i]; if(!w) continue;
      if(!/^\d+$/.test(w)) w = w.replace(/(.)\1{2,}/g, '$1$1');   /* ㅋㅋㅋㅋ → ㅋㅋ · gooo → goo (555 같은 숫자 반복은 그대로) */
      var mm = /^(.{2,3})\1+$/.exec(w);                          /* gogogo → go · lolol → lol · hahaha → ha */
      if(mm){
        var base = mm[1];
        if(!V380_SLANG[base] && V380_SLANG[base + base]) base = base + base;   /* hahaha → ha → haha */
        w = base;
      }
      if(!V380_SLANG[w]){                                  /* goo → go · thxx → thx */
        var c1 = w.replace(/(.)\1+$/, '$1');
        if(V380_SLANG[c1]) w = c1;
      }
      out.push(w);
    }
    var j = out.join(' ');
    if(out.length > 1){
      var same = true;
      for(var k = 1; k < out.length; k++) if(out[k] !== out[0]){ same = false; break; }
      if(same && V380_SLANG[out[0]]) j = out[0];            /* go go go → go */
    }
    return j;
  }
  function v380SlangCheck(src, to){
    var norm = v380SlangNorm(src);
    if(!norm) return { hit:true, val:'', key:'', sound:true };   /* 기호·이모지만 → 번역 생략(원문 유지) */
    var row = V380_SLANG[norm] || V380_SLANG[norm.replace(/ /g, '')] || null;
    var key = row ? (V380_SLANG[norm] ? norm : norm.replace(/ /g, '')) : '';
    if(row){
      if(String(to || '') === row.src) return { hit:true, val:'', key:key, row:row };
      var out = String(row[String(to || '').toLowerCase()] || row.en || '');
      return { hit:true, val:out, key:key, row:row };
    }
    /* 짧은 무의미 영문 1토큰(aj·xk 등 모음 없는 2~3글자) → 오역 방지용 번역 생략 */
    if(/^[a-z]{2,3}$/.test(norm) && V380_COMMON_2_3.indexOf(norm) < 0) return { hit:true, val:'', key:norm };
    return { hit:false };
  }
  var V380_COMMON_2_3 = ['so','to','in','on','it','my','me','we','he','am','is','be','do','if','of','or','at','by','up','us','as','an','the','you','and','for','but','not','can','are','was','has','had','did','get','got','let','say','see','now','out','new','old','big','one','two','six','ten','hoy','que','por','con','una','los','las','del','por','est'];
  var V380_SLANG_REPORTED = {};
  function v380SlangReport(src, from, to, sg){
    try{
      if(!sg || !sg.hit || !sg.val) return false;
      try{ if(String(localStorage.getItem('jb374_retrans_consent_v1') || '') !== '1') return false; }catch(e0){ return false; }
      var rk = String(to || '') + '|' + String(sg.key || '');
      if(V380_SLANG_REPORTED[rk]) return false;
      V380_SLANG_REPORTED[rk] = 1;
      var body = { from: from || 'auto', to: to || 'en', source: String(src || '').slice(0, 300), firstOut: ('slang:' + String(sg.key || '')).slice(0, 500), secondOut: String(sg.val || '').slice(0, 500), consent: true };
      if(window.jb374Lens && typeof window.jb374Lens.report === 'function'){
        var pr = window.jb374Lens.report({ from: body.from, to: body.to, source: body.source, firstOut: body.firstOut, secondOut: body.secondOut, consent: true });
        if(pr && typeof pr.then === 'function') pr.then(function(){}, function(){});
        return true;
      }
      var url = 'https://june-bee-ai.junseongwon544.workers.dev/translate/report';
      if(typeof fetch !== 'function') return false;
      var hd = { 'Content-Type': 'application/json' };
      try{ if(typeof window.jb283WorkerHeaders === 'function') hd = window.jb283WorkerHeaders(url, hd) || hd; }catch(eH){}
      var pf = fetch(url, { method:'POST', headers:hd, body:JSON.stringify(body) });
      if(pf && typeof pf.then === 'function') pf.then(function(){}, function(){});
      return true;
    }catch(e){ return false; }
  }
  function translate(text, to, cb){
    var src = String(text || '');
    var from = detectLangOf(src);
    if(!src){ try{ cb(''); }catch(e0){} return; }
    var key = to + '|' + src;
    var c = cacheLoad();
    if(c[key]){ try{ cb(String(c[key])); }catch(e1){} return; }
    /* v380 ②③ 슬랭·인사 미니 사전 + 신고 조용히 연동 (번역 API 호출 전 0원) */
    var v380sg = null;
    try{ v380sg = v380SlangCheck(src, to); }catch(eS0){ v380sg = null; }
    if(v380sg && v380sg.hit){
      if(v380sg.val){ c[key] = v380sg.val; cacheSave(); }
      try{ v380SlangReport(src, from, to, v380sg); }catch(eS1){}
      try{ cb(String(v380sg.val || '')); }catch(eS2){}
      return;
    }
    if(!from || from === to){ try{ cb(''); }catch(e0){} return; }
    var done = function(val){
      var v = String(val || '').trim();
      if(v && v !== src){ c[key] = v; cacheSave(); }
      try{ cb(v); }catch(e2){}
    };
    var dict = trLookup(src, to);
    if(dict){ done(dict); return; }
    if(typeof window.__jb347Translator === 'function'){
      try{
        var r = window.__jb347Translator(src, from, to);
        if(r && typeof r.then === 'function'){ r.then(function(v){ done(v); }, function(){ done(''); }); return; }
        done(r); return;
      }catch(e3){}
    }
    /* v370: 번역기 앱이 이미 쓰는 번역 API(웹 호출 경로 — window.jbTranslateQ = translateQ)로 말풍선 번역.
       원문은 서버에 그대로 저장돼 있고, 여기서는 화면에 보여 줄 번역문만 받는다. */
    try{
      if(typeof window.jbTranslateQ === 'function'){
        var P = window.jbTranslateQ(src, from, to, false);
        if(P && typeof P.then === 'function'){ P.then(function(v){ done(v); }, function(){ done(''); }); return; }
      }
    }catch(e3b){}
    /* 번역기 앱 함수가 없는 환경(웹·구버전)에서도 같은 구글 번역 웹 경로(gtx)로 직접 받아 온다 */
    try{
      if(typeof fetch === 'function'){
        var gurl = 'https://translate.googleapis.com/translate_a/single?client=gtx&dt=t&sl=' + encodeURIComponent(from) + '&tl=' + encodeURIComponent(to) + '&q=' + encodeURIComponent(src);
        fetch(gurl, { cache:'no-store' }).then(function(res){ return res && res.ok ? res.text() : ''; }).then(function(raw){
          var out = '';
          try{ var d = JSON.parse(raw); if(d && d[0] && d[0].length){ for(var i = 0; i < d[0].length; i++){ if(d[0][i] && d[0][i][0]) out += String(d[0][i][0]); } } }catch(eP){}
          done(out);
        }, function(){ done(''); });
        return;
      }
    }catch(e3c){}
    try{
      var N = window.AndroidNative;
      if(N && typeof N.mlTranslate === 'function'){
        var r2 = N.mlTranslate(src, from, to);
        if(r2 && typeof r2.then === 'function'){ r2.then(function(v){ done(v); }, function(){ done(''); }); return; }
        if(r2) { done(r2); return; }
      }
    }catch(e4){}
    done('');
  }
  function directBubble(msgEl){
    try{
      var kids = msgEl.children || [];
      for(var i = 0; i < kids.length; i++){ if(kids[i].className && String(kids[i].className).split(/\s+/).indexOf('ch3-bubble') >= 0) return kids[i]; }
      /* v366 (#34): 말풍선 구조([상대 아바타][.ch3-msgbody>말풍선][시간]) — 안쪽 말풍선까지 찾는다 */
      var q = msgEl.querySelector ? msgEl.querySelector('.ch3-msgbody .ch3-bubble, .ch3-bubble') : null;
      if(q) return q;
    }catch(e){}
    return null;
  }
  function paintRoomTranslations(){
    try{
      var msgs = byId('ch3Msgs'); if(!msgs) return;
      var on = autoTrOn();
      var to = lang();
      var nodes = msgs.querySelectorAll('.ch3-msg');
      for(var i = 0; i < nodes.length; i++){
        (function(node){
          if(node.className && String(node.className).indexOf('mine') >= 0) return;
          var bubble = directBubble(node);
          if(!bubble) return;
          var orig = bubble.getAttribute('data-v347-orig');
          if(orig == null){ orig = String(bubble.textContent || ''); /* 원문 보관 — 서버에는 원문 그대로 저장됨 */
            bubble.setAttribute('data-v347-orig', orig);
          }
          if(!on){
            if(bubble.getAttribute('data-v347-tr') === '1'){ bubble.textContent = orig; bubble.removeAttribute('data-v347-tr'); bubble.removeAttribute('data-v347-sig'); bubble.classList.remove('v347translated'); }
            return;
          }
          var from = detectLangOf(orig);
          if(!from || from === to){
            if(bubble.getAttribute('data-v347-tr') === '1'){ bubble.textContent = orig; bubble.removeAttribute('data-v347-tr'); bubble.removeAttribute('data-v347-sig'); bubble.classList.remove('v347translated'); }
            return;
          }
          var key = to + '|' + orig;
          var c = cacheLoad();
          if(c[key]){
            var tr = String(c[key]);
            var sig = to + '|' + tr;
            if(bubble.getAttribute('data-v347-sig') !== sig){
              bubble.innerHTML = '<span class="v347tr-main">' + esc(tr) + '</span><span class="v347tr-orig">' + esc(orig) + '</span><span class="v347tr-tag">' + esc(t('trTag')) + '</span>';
              bubble.setAttribute('data-v347-tr', '1'); bubble.setAttribute('data-v347-sig', sig);
              bubble.classList.add('v347translated');
            }
            return;
          }
          var want = orig;
          translate(orig, to, function(val){
            if(!val) return;
            try{
              var cur = msgs.querySelector('.ch3-msg[data-mid="' + (node.getAttribute('data-mid') || '') + '"]') || node;
              var b2 = directBubble(cur); if(!b2) return;
              if(!autoTrOn()) return;
              if(lang() !== to) return;
              if(String(b2.getAttribute('data-v347-orig') || '') !== want) return;
              b2.innerHTML = '<span class="v347tr-main">' + esc(val) + '</span><span class="v347tr-orig">' + esc(want) + '</span><span class="v347tr-tag">' + esc(t('trTag')) + '</span>';
              b2.setAttribute('data-v347-tr', '1'); b2.setAttribute('data-v347-sig', to + '|' + val);
              b2.classList.add('v347translated');
            }catch(e5){}
          });
        })(nodes[i]);
      }
    }catch(e){}
  }
  function injectRoomToggle(){
    try{
      var head = document.querySelector('#ch3App .ch3-roomhead'); if(!head) return;
      if(byId('v347AutoTrToggle')) return;
      var btn = document.createElement('button');
      btn.type = 'button'; btn.id = 'v347AutoTrToggle'; btn.className = 'ch3-rhbtn';
      var on = autoTrOn();
      btn.textContent = '🌐 ' + t('autoTr') + ' ' + (on ? 'ON' : 'OFF');
      btn.setAttribute('aria-pressed', on ? 'true' : 'false');
      btn.setAttribute('aria-label', t('autoTr') + ' ' + (on ? 'ON' : 'OFF'));
      if(!on && btn.classList) btn.classList.add('off');
      btn.addEventListener('click', function(ev){
        try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){}
        var now = !autoTrOn(); setAutoTr(now);
        var on2 = autoTrOn();
        btn.textContent = '🌐 ' + t('autoTr') + ' ' + (on2 ? 'ON' : 'OFF');
        btn.setAttribute('aria-pressed', on2 ? 'true' : 'false');
        try{ if(on2) btn.classList.remove('off'); else btn.classList.add('off'); }catch(e1){}
        paintRoomTranslations();
        toast('🌐 ' + t('autoTr') + ' ' + (on2 ? 'ON' : 'OFF'));
      });
      var ref = head.querySelector('[data-act="roomCall"]');
      if(ref && ref.parentNode) ref.parentNode.insertBefore(btn, ref); else head.appendChild(btn);
    }catch(e){}
  }

  /* ===================== ⑮ QR 개인 초대 ===================== */
  var LS_INVCODE = 'jb347_invite_code_v1';
  var LS_PENDINV = 'jb347_pending_invite';
  var LS_CLAIMED = 'jb347_invite_claimed_v1';
  function hashStr(s){
    var h = 2166136261;
    for(var i = 0; i < s.length; i++){ h ^= s.charCodeAt(i); h = (h * 16777619) >>> 0; }
    return h >>> 0;
  }
  function inviteCode(){
    var saved = '';
    try{ saved = String(localStorage.getItem(LS_INVCODE) || ''); }catch(e){}
    if(/^[A-Z2-9]{6}$/.test(saved)) return saved;
    var st = ch3state();
    var prof = (st && st.profile) || {};
    var seed = String(prof.userId || prof.nickname || 'junbee') + '|june-bee';
    var AL = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
    var h = hashStr(seed), h2 = hashStr(seed + '#2');
    var out = '';
    for(var i = 0; i < 6; i++){
      var v = (i < 3 ? h : h2) >>> ((i % 3) * 7);
      out += AL.charAt(v % AL.length);
    }
    try{ localStorage.setItem(LS_INVCODE, out); }catch(e1){}
    return out;
  }
  function inviteLink(code){ return 'https://june-bee.pages.dev/?invite=' + encodeURIComponent(String(code || inviteCode())); }
  function parseInvite(){
    var code = '';
    try{
      var q = '';
      try{ q = String(location.search || ''); }catch(e0){}
      if(q){
        var parts = q.replace(/^\?/, '').split('&');
        for(var i = 0; i < parts.length; i++){
          var kv = parts[i].split('=');
          var k = decodeURIComponent(kv[0] || '').toLowerCase();
          if(k === 'invite' || k === 'ref' || k === 'r' || k === 'code'){ code = decodeURIComponent(kv[1] || ''); break; }
        }
      }
      if(!code){
        var h = String(location.hash || '');
        var m = /(?:invite|ref|r|code)=([A-Za-z0-9]{4,12})/.exec(h);
        if(m) code = m[1];
      }
      if(!code){
        var pm = /\/r\/([A-Za-z0-9]{4,12})(?:[\/?#]|$)/.exec(String(location.pathname || ''));
        if(pm) code = pm[1];
      }
    }catch(e1){}
    code = String(code || '').toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 12);
    if(code.length < 4) return '';
    return code;
  }
  function pendingInvite(){
    try{
      var code = parseInvite();
      if(code){
        var claimed = String(localStorage.getItem(LS_CLAIMED) || '');
        if(claimed !== code) localStorage.setItem(LS_PENDINV, code);
      }
      var p = String(localStorage.getItem(LS_PENDINV) || '');
      return /^[A-Z0-9]{4,12}$/.test(p) ? p : '';
    }catch(e){ return ''; }
  }
  function ensureModal(){
    var m = byId('v347Modal');
    if(m) return m;
    m = document.createElement('div'); m.id = 'v347Modal'; m.hidden = true;
    m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'true'); m.setAttribute('aria-labelledby', 'v347ModalTitle');
    m.innerHTML = '<div id="v347ModalCard"><h3 id="v347ModalTitle"></h3><p id="v347ModalSub"></p><div id="v347ModalBody"></div><div class="v347mbtns" id="v347ModalBtns"></div></div>';
    document.body.appendChild(m);
    m.addEventListener('click', function(ev){ if(ev && ev.target === m && (Date.now() - (window.__v347ModalAt || 0)) > 300) closeModal(); });
    return m;
  }
  function openModal(){
    var m = ensureModal(); m.hidden = false; window.__v347ModalAt = Date.now(); return m;
  }
  function closeModal(){ try{ var m = byId('v347Modal'); if(m) m.hidden = true; }catch(e){} }
  function drawQr(cv, text){
    try{
      var mk = (window.jb341 && typeof window.jb341.makeMatrix === 'function') ? window.jb341.makeMatrix(text, 'M') : null;
      if(!mk) return false;
      var ctx = cv.getContext ? cv.getContext('2d') : null; if(!ctx) return false;
      var n = mk.n, qz = 3, total = n + qz * 2, S = Number(cv.width) || 520;
      var cell = Math.floor(S / total), off = Math.floor((S - cell * total) / 2);
      ctx.fillStyle = '#FFF9E8'; ctx.fillRect(0, 0, S, S);
      ctx.fillStyle = '#3a2a05';
      for(var r = 0; r < n; r++){
        var row = mk.rows[r];
        for(var c = 0; c < n; c++){ if(row.charAt(c) === '1') ctx.fillRect(off + (c + qz) * cell, off + (r + qz) * cell, cell, cell); }
      }
      return true;
    }catch(e){ return false; }
  }
  /* v357 ⑱: 📷 QR 찍기 — 상대 초대 QR을 읽어 친구 연결 (기존 초대 처리 재사용) */
  function parseInviteCodeFromText(txt){
    var s = String(txt || '').trim(); if(!s) return '';
    var m = /[?&#]invite=([A-Za-z0-9]{4,12})/i.exec(s); if(m) return m[1].toUpperCase();
    m = /\/r\/([A-Za-z0-9]{4,12})(?:[\/?#]|$)/i.exec(s); if(m) return m[1].toUpperCase();
    m = /(?:^|\s)invite[=:]([A-Za-z0-9]{4,12})(?:\s|$)/i.exec(s); if(m) return m[1].toUpperCase();
    return '';
  }
  function applyScannedInvite(txt){
    var code = parseInviteCodeFromText(txt);
    if(!code){ toast(t('qrNotInvite')); return false; }
    closeModal();
    try{ localStorage.setItem(LS_PENDINV, code); }catch(e){}
    toast(t('inviteGot', { c: code }));
    try{ if(typeof window.jbOpenMessenger === 'function'){ window.jbOpenMessenger({ tab:'friends' }); } }catch(e1){}
    setTimeout(function(){ try{ injectInviteBanner(); }catch(e2){} }, 500);
    setTimeout(function(){ try{ injectInviteBanner(); }catch(e3){} }, 1400);
    return true;
  }
  var qrScanStream = null, qrScanTimer = 0;
  function stopQrScan(){
    try{ if(qrScanTimer) clearInterval(qrScanTimer); qrScanTimer = 0; }catch(e0){}
    try{ if(qrScanStream && qrScanStream.getTracks) qrScanStream.getTracks().forEach(function(tr){ tr.stop(); }); }catch(e1){}
    qrScanStream = null;
    var ov = byId('v357QrScan'); if(ov){ ov.hidden = true; var v = ov.querySelector('video'); if(v) try{ v.srcObject = null; }catch(e2){} }
  }
  function scanInviteQr(){
    try{
      var BD = (typeof window.BarcodeDetector === 'function') ? window.BarcodeDetector : null;
      var md = (navigator && navigator.mediaDevices && navigator.mediaDevices.getUserMedia) ? navigator.mediaDevices : null;
      if(!BD || !md){ toast(t('qrScanWeb')); return false; }
      var ov = byId('v357QrScan');
      if(!ov){
        ov = document.createElement('div'); ov.id = 'v357QrScan'; ov.hidden = true;
        ov.innerHTML = '<p id="v357QrScanTtl"></p><video id="v357QrScanVideo" autoplay playsinline muted></video><p id="v357QrScanGuide"></p><button type="button" id="v357QrScanCancel"></button>';
        document.body.appendChild(ov);
        byId('v357QrScanCancel').addEventListener('click', function(ev){ try{ ev.preventDefault(); }catch(e0){} stopQrScan(); });
      }
      byId('v357QrScanTtl').textContent = t('qrScanTitle');
      byId('v357QrScanGuide').textContent = t('qrScanGuide');
      byId('v357QrScanCancel').textContent = t('cancel');
      ov.hidden = false;
      var p = md.getUserMedia({ video: { facingMode: 'environment' }, audio: false });
      if(!p || !p.then){ stopQrScan(); toast(t('qrScanFail')); return false; }
      p.then(function(stream){
        qrScanStream = stream;
        var v = byId('v357QrScanVideo'); if(!v) return;
        try{ v.srcObject = stream; }catch(eV){}
        var det = null; try{ det = new BD({ formats: ['qr_code'] }); }catch(eD){ try{ det = new BD(); }catch(eD2){ det = null; } }
        if(!det){ stopQrScan(); toast(t('qrScanFail')); return; }
        qrScanTimer = setInterval(function(){
          try{
            if(!qrScanStream) return;
            det.detect(v).then(function(codes){
              if(!codes || !codes.length) return;
              var val = String(codes[0].rawValue || '');
              var code = parseInviteCodeFromText(val);
              if(code){ stopQrScan(); applyScannedInvite(val); }
            }).catch(function(){});
          }catch(eLoop){}
        }, 350);
      }, function(){ stopQrScan(); toast(t('qrScanFail')); });
      return true;
    }catch(e){ try{ stopQrScan(); }catch(e0){} toast(t('qrScanFail')); return false; }
  }
  function openQrInvite(){
    try{
      try{ injectCss(); }catch(eI){}   /* v357 ⑱: 헤더 클릭 전에 열려도 모달 CSS 보장 */
      var code = inviteCode();
      var link = inviteLink(code);
      var m = ensureModal();
      byId('v347ModalTitle').textContent = t('qrTitle');
      byId('v347ModalSub').textContent = t('qrGuide');
      var body = byId('v347ModalBody');
      body.innerHTML = '<canvas id="v347QrCv" width="520" height="520" aria-label="' + esc(t('qrTitle')) + '"></canvas>' +
        '<div id="v347QrLink" data-v347-invite-code="' + esc(code) + '">' + esc(link) + '</div>';
      var cv = byId('v347QrCv');
      var ok = drawQr(cv, link);
      if(!ok && cv && cv.getContext){ try{ var ctx = cv.getContext('2d'); ctx.fillStyle = '#FFF9E8'; ctx.fillRect(0, 0, 520, 520); ctx.fillStyle = '#3a2a05'; ctx.font = '900 30px sans-serif'; ctx.textAlign = 'center'; ctx.fillText('▦ ' + code, 260, 260); }catch(eD){} }
      var btns = byId('v347ModalBtns');
      btns.innerHTML = '<button type="button" class="v347mbtn pri" id="v347QrCopy">' + esc(t('copy')) + '</button>' +
        '<button type="button" class="v347mbtn" id="v347QrScan">' + esc(t('qrScan')) + '</button>' +
        '<button type="button" class="v347mbtn" id="v347QrShare">' + esc(t('share')) + '</button>' +
        '<button type="button" class="v347mbtn" id="v347QrClose">' + esc(t('close')) + '</button>';
      byId('v347QrClose').addEventListener('click', function(ev){ try{ ev.stopPropagation(); }catch(e0){} closeModal(); });
      byId('v347QrScan').addEventListener('click', function(ev){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){} scanInviteQr(); });
      byId('v347QrCopy').addEventListener('click', function(){
        try{
          if(navigator.clipboard && navigator.clipboard.writeText){ navigator.clipboard.writeText(link); }
          else { var ta = document.createElement('textarea'); ta.value = link; document.body.appendChild(ta); ta.select(); try{ document.execCommand('copy'); }catch(eX){} document.body.removeChild(ta); }
        }catch(e1){}
        toast(t('copied'));
      });
      byId('v347QrShare').addEventListener('click', function(){
        try{
          if(navigator.share){ navigator.share({ title: 'June bee BeeChat', text: t('qrTitle'), url: link }); return; }
        }catch(e2){}
        try{ if(navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(link); }catch(e3){}
        toast(t('copied'));
      });
      openModal();
      return true;
    }catch(e){ return false; }
  }
  function injectHeaderQr(){
    try{
      var head = document.querySelector('#ch3App .ch3-header'); if(!head) return;
      if(byId('ch3AddFriendBtn')) return;
      /* v363: 헤더 ▦ QR 버튼은 새 「Bee 친구 추가」(QR·명함 탭) 안으로 통합 — 자리는 👤+ 친구 추가 버튼(설정 바로 왼쪽) */
      var b = document.createElement('button');
      b.type = 'button'; b.id = 'ch3AddFriendBtn'; b.className = 'ch3-iconbtn';
      b.setAttribute('aria-label', t('addAria')); b.title = t('addAria');
      b.innerHTML = '<svg class="ch3-ico" viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="9.5" cy="8" r="3.4"/><path d="M3.6 19c.6-3.1 3-4.7 5.9-4.7s5.3 1.6 5.9 4.7"/><path d="M18.6 7.5v5.2M16 10.1h5.2"/></svg>';
      b.addEventListener('click', function(ev){
        try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){}
        /* v369: 👤+ 친구 추가 = 바로 친구 검색(Bee ID) 탭 — 헤더 ▦ QR 버튼은 open('qr') 그대로 */
        if(window.jb363Add && typeof window.jb363Add.open === 'function'){ window.jb363Add.open('id'); }
        else openQrInvite();
      });
      var ref = head.querySelector('[data-act="openSettings"]');
      if(ref && ref.parentNode) ref.parentNode.insertBefore(b, ref); else head.appendChild(b);
    }catch(e){}
  }
  function claimInvite(code){
    try{ localStorage.setItem(LS_CLAIMED, code); localStorage.removeItem(LS_PENDINV); }catch(e){}
    toast(t('inviteDone'));
    try{ var st = ch3state(); if(st){ st.sheet = null; } }catch(e1){}
    var bn = byId('v347InviteBanner'); if(bn && bn.parentNode) bn.parentNode.removeChild(bn);
  }
  function injectInviteBanner(){
    try{
      var code = pendingInvite(); if(!code) return;
      var main = document.querySelector('#ch3App .ch3-main'); if(!main) return;
      if(byId('v347InviteBanner')) return;
      var d = document.createElement('div'); d.id = 'v347InviteBanner'; d.className = 'v347invbanner';
      d.setAttribute('data-v347-invite-code', code);
      d.innerHTML = '<span>' + esc(t('inviteGot', { c: code })) + '</span><button type="button" id="v347InviteJoin">' + esc(t('inviteJoin')) + '</button>';
      var st = ch3state();
      var after = main.querySelector('.ch3-mycard');
      if(after && after.parentNode) after.parentNode.insertBefore(d, after.nextSibling); else main.insertBefore(d, main.firstChild);
      byId('v347InviteJoin').addEventListener('click', function(ev){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){} claimInvite(code); });
    }catch(e){}
  }

  /* ===================== ⑯ 밀기(↑) / 당기기(↓) ===================== */
  var LS_AIR_OPEN = 'jb358_aircard_open_v1';
  function airOpen(){ try{ return localStorage.getItem(LS_AIR_OPEN) === '1'; }catch(e){ return false; } }
  function setAirOpen(v){ try{ localStorage.setItem(LS_AIR_OPEN, v ? '1' : '0'); }catch(e){} }
  function paintAirCard(){
    try{
      var card = byId('v347AirCard'); if(!card) return false;
      if(card.getAttribute('data-v363-compact') === '1'){
        /* v363: Bee 친구 추가(QR·명함) 안에서는 접지 않고 밀기·당기기 두 버튼을 바로 보여 준다 */
        card.classList.remove('collapsed');
        card.setAttribute('data-v358-air', 'open');
        var h0 = byId('v347AirHead'); if(h0) h0.setAttribute('aria-expanded', 'true');
        var c0 = card.querySelector('.v347airChev'); if(c0) c0.style.display = 'none';
        return true;
      }
      var open = airOpen();
      if(open) card.classList.remove('collapsed'); else card.classList.add('collapsed');
      card.setAttribute('data-v358-air', open ? 'open' : 'collapsed');
      var head = byId('v347AirHead');
      if(head){ head.setAttribute('aria-expanded', open ? 'true' : 'false'); }
      var chev = card.querySelector('.v347airChev'); if(chev) chev.textContent = open ? '▴' : '▾';
      return true;
    }catch(e){ return false; }
  }
  function toggleAirCard(force){
    var next = (force === true || force === false) ? !!force : !airOpen();
    setAirOpen(next);
    paintAirCard();
    return next;
  }
  var airTimer = 0, airCountdown = 0;
  function clearAir(){ if(airTimer){ clearInterval(airTimer); airTimer = 0; } }
  function airHeaders(){
    var h = { 'Content-Type':'application/json', 'Accept':'application/json' };
    var tk = apiToken(); if(tk) h['Authorization'] = 'Bearer ' + tk;
    try{ if(window.JB_APP_TOKEN) h['X-JB-App-Token'] = window.JB_APP_TOKEN; }catch(e0){}
    return h;
  }
  function airPush(kind){
    /* v389 추가확정4: QR 탭 밀어 보내기는 kind:'qr' · 명함 탭 밀어 보내기는 kind:'card' (수신 화면 팝업 구분용) */
    var kd = (kind === 'card') ? 'card' : 'qr';
    try{
      if(apiBase()){
        try{
          var payload = (function(){ try{ var p = (window.jb358Card && typeof window.jb358Card.airPayload === 'function') ? window.jb358Card.airPayload() : null; if(p) return p; }catch(eP){} return { nickname: (ch3state() && ch3state().profile && ch3state().profile.nickname) || '', country: (ch3state() && ch3state().profile && ch3state().profile.country) || '' }; })();
          try{ if(payload && typeof payload === 'object') payload.kind = kd; }catch(eK){}
          fetch(apiBase() + '/airdrop/push', { method:'POST', headers: airHeaders(), body: JSON.stringify({ kind: kd, card: payload, ttlSec: 60 }) }).catch(function(){});
        }catch(eF){}
      }
    }catch(e){}
    showAirWait();
    return true;
  }
  function showAirWait(){
    var m = ensureModal();
    byId('v347ModalTitle').textContent = t('airTitle');
    byId('v347ModalSub').textContent = t('airSub');
    var body = byId('v347ModalBody');
    body.innerHTML = '<span class="v347bigicon">↑</span><div id="v347AirStatus" data-v347-air-state="waiting">' + esc(t('waiting')) + '</div><div id="v347AirTxt">' + esc(t('waitDesc', { s: 60 })) + '</div>';
    var btns = byId('v347ModalBtns');
    btns.innerHTML = '<button type="button" class="v347mbtn" id="v347AirCancel">' + esc(t('cancel')) + '</button>';
    byId('v347AirCancel').addEventListener('click', function(){ clearAir(); closeModal(); });
    openModal();
    clearAir();
    airCountdown = 60;
    airTimer = setInterval(function(){
      airCountdown--;
      var tx = byId('v347AirTxt'); var stt = byId('v347AirStatus');
      var mm = byId('v347Modal');
      if(!mm || mm.hidden){ clearAir(); return; }
      if(airCountdown <= 0){
        clearAir();
        if(stt){ stt.textContent = t('waitDone'); stt.setAttribute('data-v347-air-state', 'done'); }
        if(tx) tx.textContent = '';
        return;
      }
      if(tx) tx.textContent = t('waitDesc', { s: airCountdown });
    }, 1000);
  }
  function airPull(){
    var m = ensureModal();
    byId('v347ModalTitle').textContent = t('airTitle');
    byId('v347ModalSub').textContent = t('airSub');
    byId('v347ModalBody').innerHTML = '<span class="v347bigicon">↓</span><div id="v347AirStatus" data-v347-air-state="pulling">' + esc(t('pulling')) + '</div>';
    var btns = byId('v347ModalBtns');
    btns.innerHTML = '<button type="button" class="v347mbtn" id="v347AirCancel">' + esc(t('cancel')) + '</button>';
    byId('v347AirCancel').addEventListener('click', function(){ closeModal(); });
    openModal();
    var finish = function(card, top){
      var stt = byId('v347AirStatus');
      if(!stt || !byId('v347Modal') || byId('v347Modal').hidden) return;
      if(card || top){
        card = card || {};
        /* v368: 워커 v368 응답 — card.userId(ac_…) · card.handle(있을 때만) · 최상위에도 userId·handle */
        var uid = String(card.userId || (top && top.userId) || '');
        var hd = String(card.handle || (top && top.handle) || '');
        var nick = card.nickname || card.name || '?';
        stt.setAttribute('data-v347-air-state', 'got');
        stt.setAttribute('data-v347-uid', uid);
        stt.textContent = t('pullGot', { n: nick });
        try{
          var mb = byId('v347ModalBody');
          var meta = byId('v347AirMeta');
          if(!meta && mb){ meta = document.createElement('div'); meta.id = 'v347AirMeta'; meta.className = 'v347airmeta'; mb.appendChild(meta); }
          if(meta){
            meta.innerHTML = (hd ? '<b>@' + esc(hd) + '</b>' : '') + (card.country ? (hd ? ' · ' : '') + esc(String(card.country).toUpperCase()) : '');
            meta.hidden = !(hd || card.country);
          }
        }catch(eM){}
        var b2 = byId('v347ModalBtns');
        b2.innerHTML = '<button type="button" class="v347mbtn pri" id="v347AirReq"' + (uid ? '' : ' disabled') + '>' + esc(t('sendReq')) + '</button><button type="button" class="v347mbtn" id="v347AirCancel">' + esc(t('close')) + '</button>';
        byId('v347AirReq').addEventListener('click', function(ev){ try{ ev.preventDefault(); }catch(e0){} airSendRequest(uid); });
        byId('v347AirCancel').addEventListener('click', function(){ closeModal(); });
      } else {
        stt.setAttribute('data-v347-air-state', 'none');
        stt.textContent = t('pullNone');
      }
    };
    if(apiBase()){
      fetch(apiBase() + '/airdrop/pull', { method:'POST', headers: airHeaders(), body: JSON.stringify({ ttlSec: 60 }) })
        .then(function(r){ return r.json().catch(function(){ return null; }); })
        .then(function(j){
          var c = (j && j.ok) ? (j.card || (j.items && j.items[0]) || (j.userId ? j : null)) : null;
          if(c) finish(c, j); else finish(null);
        })
        .catch(function(){ finish(null); });
    } else {
      setTimeout(function(){ finish(null); }, 450);
    }
    return true;
  }
  /* v368: [친구 요청 보내기] — 실제 POST /friends/request (v361 공용 구현 우선, 없으면 직접 호출) */
  function airSendRequest(uid){
    uid = String(uid || '');
    var btn = byId('v347AirReq');
    if(btn && btn.disabled) return false;
    if(!uid){ toast(t('reqFail')); return false; }
    function markDone(){ if(btn){ btn.disabled = true; btn.textContent = t('reqDone'); } }
    function failReason(reason){
      if(reason === 'already_requested' || reason === 'already_friends'){ markDone(); return; }
      try{ if(window.jb361Ch3 && typeof window.jb361Ch3.reqReasonText === 'function'){ toast(window.jb361Ch3.reqReasonText(reason)); return; } }catch(eT){}
      if(reason === 'network') toast(t('reqNetwork'));
      else if(reason === 'not_found') toast(t('reqNotFound'));
      else if(reason === 'unauthorized') toast(t('reqUnauthorized'));
      else if(reason === 'blocked') toast(t('reqBlocked'));
      else if(reason === 'incoming_request_exists') toast(t('reqIncoming'));
      else failGeneric();
    }
    function failGeneric(){ toast(t('reqFail')); }
    /* v361-beechat-id.js 의 공용 구현(POST /friends/request · 오류별 토스트 · 409 already_requested → 신청함 · state.requested) */
    if(window.jb361Ch3 && typeof window.jb361Ch3.requestFriend === 'function'){
      window.jb361Ch3.requestFriend(uid, function(ok, reason){
        if(ok){ markDone(); }
        else failReason(reason || '');
      });
      return true;
    }
    if(!apiBase()){ failGeneric(); return false; }
    try{
      fetch(apiBase() + '/friends/request', { method:'POST', headers: airHeaders(), body: JSON.stringify({ userId: uid }) })
        .then(function(r){ return r.text().then(function(tx){ var j = null; try{ j = tx ? JSON.parse(tx) : null; }catch(e1){} return { ok:r.ok, status:r.status, j:j }; }); })
        .then(function(res){
          var j = res && res.j;
          if(res && res.ok && j && j.ok !== false){ toast(t('reqSent')); markDone(); return; }
          var err = (j && (j.error || j.code)) || '';
          var detail = (j && j.detail) || '';
          if((res && res.status === 409) || err === 'conflict'){
            if(detail === 'already_requested'){ toast(t('reqSent')); markDone(); return; }
            if(detail === 'already_friends'){ toast(t('reqAlreadyFriends')); markDone(); return; }
            if(detail === 'incoming_request_exists'){ toast(t('reqIncoming')); return; }
            failGeneric(); return;
          }
          if((res && res.status === 404) || err === 'not_found'){ toast(t('reqNotFound')); return; }
          if((res && res.status === 401) || err === 'unauthorized'){ toast(t('reqUnauthorized')); return; }
          if((res && res.status === 403) || err === 'blocked'){ toast(t('reqBlocked')); return; }
          toast(t('reqNetwork'));
        })
        .catch(function(){ toast(t('reqNetwork')); });
    }catch(e2){ toast(t('reqNetwork')); }
    return true;
  }
  function injectAirCard(container){
    try{
      /* v363: 메인 친구 탭에서는 숨기고, 새 Bee 친구 추가(QR·명함) 탭 안에만 붙인다 (container 필수) */
      var main = container || null; if(!main) return false;
      var old = byId('v347AirCard');
      if(old){
        if(old.parentNode !== main) main.appendChild(old);
        return true;
      }
      var compact = !!container;
      var card = document.createElement('div'); card.id = 'v347AirCard'; card.className = 'v347air';
      if(compact) card.setAttribute('data-v363-compact', '1');
      card.innerHTML = '<b class="v347airHead" id="v347AirHead" role="button" tabindex="0" aria-expanded="true"><span>' + esc(t('airTitle')) + '</span><i class="v347airChev" aria-hidden="true">▾</i></b><p>' + esc(t('airSub')) + '</p>' +
        '<div class="v347airBtns"><button type="button" id="v347AirPushBtn">' + esc(t('airPush')) + '</button><button type="button" id="v347AirPullBtn">' + esc(t('airPull')) + '</button></div>' +
        '<p class="v347airHint" id="v347AirHint"></p>';
      main.appendChild(card);
      var pushB = byId('v347AirPushBtn'), pullB = byId('v347AirPullBtn');
      pushB.addEventListener('click', function(ev){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){} airPush('qr'); });
      pullB.addEventListener('click', function(ev){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(e1){} airPull(); });
      var headB = byId('v347AirHead');
      if(headB){
        headB.addEventListener('click', function(ev){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(eH0){} toggleAirCard(); });
        headB.addEventListener('keydown', function(ev){ try{ if(ev && (ev.key === 'Enter' || ev.key === ' ')){ ev.preventDefault(); toggleAirCard(); } }catch(eH1){} });
      }
      /* 제스처: 위로 밀면 보내기 / 아래로 당기면 받기 (접힌 카드에서는 탭·밀기 모두 펼치기) */
      function airShown(){ return airOpen() || card.getAttribute('data-v363-compact') === '1'; }
      var g = null;
      card.addEventListener('pointerdown', function(ev){
        if(airShown() && ev.target && closest(ev.target, 'button')) return;
        g = { y: Number(ev.clientY) || 0, x: Number(ev.clientX) || 0, t: Date.now() };
      });
      card.addEventListener('pointermove', function(ev){
        if(!g) return;
        var dy = (Number(ev.clientY) || 0) - g.y, dx = (Number(ev.clientX) || 0) - g.x;
        if(!airShown()) return;
        if(Math.abs(dy) < 10 || Math.abs(dx) > Math.abs(dy)) return;
        try{ card.classList.remove('dragup', 'dragdown'); card.classList.add(dy < 0 ? 'dragup' : 'dragdown'); }catch(e2){}
        var h = byId('v347AirHint'); if(h) h.textContent = dy < 0 ? '↑' : '↓';
      });
      card.addEventListener('pointerup', function(ev){
        if(!g) return;
        var dy = (Number(ev.clientY) || 0) - g.y, dx = (Number(ev.clientX) || 0) - g.x;
        var dt = Date.now() - g.t;
        g = null;
        try{ card.classList.remove('dragup', 'dragdown'); }catch(e3){}
        var h = byId('v347AirHint'); if(h) h.textContent = '';
        if(!airShown()){
          /* 접힘: 탭이거나 위로 쓸어올리면 펼치기 */
          if(Math.abs(dx) < 14 && (Math.abs(dy) < 14 || (dy < -24 && Math.abs(dx) < Math.abs(dy)))) toggleAirCard(true);
          return;
        }
        if(Math.abs(dy) < 44 || Math.abs(dx) > Math.abs(dy)) return;
        if(dy < 0) airPush('qr'); else airPull();
      });
      card.addEventListener('pointercancel', function(){ g = null; try{ card.classList.remove('dragup', 'dragdown'); }catch(e4){} });
      paintAirCard();
    }catch(e){}
  }

  /* ===================== afterRender 훅 ===================== */
  var lastRoomId = '';
  function afterRender(){
    try{ injectCss(); }catch(e0){}
    var st = ch3state();
    if(!st || !st.open) return;
    try{ injectHeaderQr(); }catch(e1){}
    if(st.view === 'room'){
      try{ injectRoomToggle(); }catch(e2){}
      try{ paintRoomTranslations(); }catch(e3){}
    } else if(st.tab === 'friends'){
      try{ injectInviteBanner(); }catch(e4){}
      /* v363: 밀기·당기기 카드는 메인 친구 탭에서 숨기고 새 Bee 친구 추가(QR·명함) 안에만 그린다 */
    }
  }
  function resetForTest(){ trCache = {}; try{ localStorage.removeItem(LS_TRCACHE); }catch(e){} }
  try{
    if(typeof window !== 'undefined'){
      window.jb347Ch3 = {
        version: 347, afterRender: afterRender,
        autoTranslateOn: autoTrOn, setAutoTranslate: setAutoTr, translate: translate, detectLang: detectLangOf, dict: TR_DICT,
        slang: V380_SLANG, slangNorm: v380SlangNorm, slangCheck: v380SlangCheck, slangReport: v380SlangReport,
        paintRoomTranslations: paintRoomTranslations,
        inviteCode: inviteCode, inviteLink: inviteLink, parseInvite: parseInvite, pendingInvite: pendingInvite,
        openQrInvite: openQrInvite, closeModal: closeModal, scanInviteQr: scanInviteQr, applyScannedInvite: applyScannedInvite, parseInviteCodeFromText: parseInviteCodeFromText, stopQrScan: stopQrScan,
        airPush: airPush, airPull: airPull, airSendRequest: airSendRequest, airHeaders: airHeaders, paintAirCard: paintAirCard, toggleAirCard: toggleAirCard, airOpen: airOpen, LS_AIR_OPEN: LS_AIR_OPEN, injectAirCard: injectAirCard,
        airPayload: function(){ try{ return (window.jb358Card && typeof window.jb358Card.airPayload === 'function') ? window.jb358Card.airPayload() : null; }catch(e){ return null; } },
        setLang: function(l){ window.JB_LANG = normLang(l); try{ document.documentElement.lang = window.JB_LANG; }catch(e0){} },
        resetForTest: resetForTest,
        t: t, T: T, ls: { auto: LS_AUTO, code: LS_INVCODE, pending: LS_PENDINV, claimed: LS_CLAIMED }
      };
    }
  }catch(eW){}
  try{
    if(typeof document !== 'undefined' && document.addEventListener){
      document.addEventListener('keydown', function(ev){ if(ev && (ev.key === 'Escape' || ev.keyCode === 27)){ var m = byId('v347Modal'); if(m && !m.hidden) closeModal(); } });
    }
  }catch(eK){}
})();
