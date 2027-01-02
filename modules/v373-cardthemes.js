/* =====================================================================
   v373 🪪 명함 디자인 테마 + 밀기/당기기 슬라이드 다운 + 명함 지갑 + 종이 명함 OCR
     · #35 업종별 자동 테마(프리셋 12종) + 직접 만들기(색상·무늬·아이콘·레이아웃 · 실시간 미리보기)
       theme = 12키 평면 JSON (bg, fg, accent, pattern, icon, layout, name, palette, style, border, textColor, gradient) ≤ 512B
     · ▦ QR → [명함] 탭 안: [내 명함] / [명함 지갑] 전환
         - 내 명함: 기존 v358 디지털 명함 카드 + 업종 테마 바 + 테마 미리보기 + 🎨 테마 만들기
         - 명함 지갑: 받은/찍은 명함을 원본 디자인(theme) 그대로 보관·열람·삭제 (localStorage jb373_card_wallet_v1)
     · 밀기↑ 보내기: jb358Card.airPayload 에 card.theme JSON 포함 (무거운 이미지 X)
     · 당기기↓ 받기: /airdrop/pull 응답의 card.theme 로 상대 명함 카드를 위→아래로 슬라이드 다운(스프링)
       + 짧은 진동/효과 · [친구 추가] [명함첩 저장] [닫기] 3버튼 — 절대 자동 친구 등록 금지
     · 종이 명함 촬영·갤러리 → 비전 AI(워커 무료 프록시 우선 · callAiProvider) 로 상호·이름·업종·전화·주소·메신저·이메일 추출
       → 업종 자동 테마 미리보기 → [명함 지갑에 저장] 1탭 (원본 사진 첨부) · 실패 시 수동 입력 폼 + 원본 사진 첨부 폴백
     · BeeChat 대화방 + 시트: [🪪 내 명함 보내기] [🪪 명함 지갑에서 보내기] · 대화방 사진 1탭 [디지털 명함으로 저장]
     · AI 렌즈: 결과가 종이 명함처럼 보이면 [🪪 디지털 명함으로 저장] 바 자동 표시
     · index.html 무증가(v347-gems 의 v373Loader 가 불러온다)
   ===================================================================== */
(function(){
  'use strict';
  var VERSION = 373;
  if (typeof window !== 'undefined' && window.jb373Card) return;
  var LANGS = ['ko','en','ja','zh','th','vi','es'];

  function normLang(v){
    var l = String(v || '').toLowerCase().split(/[-_]/)[0];
    if(l === 'kr') l = 'ko';
    if(l.indexOf('zh') === 0) l = 'zh';
    if(LANGS.indexOf(l) < 0) l = 'ko';
    return l;
  }
  function lang(){
    var l = 'ko';
    try{ l = String((typeof window !== 'undefined' && window.JB_LANG) || (typeof localStorage !== 'undefined' && localStorage.getItem('ui_lang_v1')) || 'ko'); }catch(e){}
    return normLang(l);
  }
  function L(row){ return row ? String(row[lang()] || row.en || row.ko || '') : ''; }

  var T = {
    tabMine:{ko:'내 명함', en:'My card', ja:'マイ名刺', zh:'我的名片', th:'นามบัตรของฉัน', vi:'Danh thiếp của tôi', es:'Mi tarjeta', ru:'Моя карта'},
    tabWallet:{ko:'명함 지갑', en:'Card wallet', ja:'名刺入れ', zh:'名片钱包', th:'กระเป๋านามบัตร', vi:'Ví danh thiếp', es:'Cartera de tarjetas', ru:'Карточный кошелек'},
    themeTitle:{ko:'🎨 명함 테마 만들기', en:'🎨 Card theme maker', ja:'🎨 名刺テーマを作る', zh:'🎨 制作名片主题', th:'🎨 สร้างธีมนามบัตร', vi:'🎨 Tạo chủ đề danh thiếp', es:'🎨 Crear tema de tarjeta', ru:'🎨 Создатель тем для карточек'},
    themeBar:{ko:'업종 테마', en:'Industry theme', ja:'業種テーマ', zh:'行业主题', th:'ธีมตามอาชีพ', vi:'Chủ đề ngành nghề', es:'Tema por sector', ru:'Отраслевая тема'},
    themeCustom:{ko:'🎨 직접 만들기', en:'🎨 Customize', ja:'🎨 自分で作る', zh:'🎨 自己制作', th:'🎨 สร้างเอง', vi:'🎨 Tùy chỉnh', es:'🎨 Personalizar', ru:'🎨 Настроить'},
    themeApplied:{ko:'테마를 적용했어요', en:'Theme applied', ja:'テーマを適用しました', zh:'已应用主题', th:'ใช้ธีมแล้ว', vi:'Đã áp dụng chủ đề', es:'Tema aplicado', ru:'Тема применена'},
    previewLive:{ko:'실시간 미리보기', en:'Live preview', ja:'リアルタイムプレビュー', zh:'实时预览', th:'ตัวอย่างสด', vi:'Xem trước trực tiếp', es:'Vista previa en vivo', ru:'Предварительный просмотр в реальном времени'},
    tBg:{ko:'배경색', en:'Background', ja:'背景色', zh:'背景色', th:'สีพื้นหลัง', vi:'Màu nền', es:'Fondo', ru:'Фон'},
    tFg:{ko:'글자색', en:'Text color', ja:'文字色', zh:'文字色', th:'สีตัวอักษร', vi:'Màu chữ', es:'Color de texto', ru:'Цвет текста'},
    tAccent:{ko:'강조색', en:'Accent', ja:'アクセント', zh:'强调色', th:'สีเน้น', vi:'Màu nhấn', es:'Acento', ru:'Акцент'},
    tPattern:{ko:'무늬', en:'Pattern', ja:'模様', zh:'图案', th:'ลวดลาย', vi:'Hoa văn', es:'Patrón', ru:'Шаблон'},
    tIcon:{ko:'아이콘', en:'Icon', ja:'アイコン', zh:'图标', th:'ไอคอน', vi:'Biểu tượng', es:'Icono', ru:'Икона'},
    tLayout:{ko:'레이아웃', en:'Layout', ja:'レイアウト', zh:'布局', th:'เลย์เอาต์', vi:'Bố cục', es:'Diseño', ru:'Макет'},
    tStyle:{ko:'스타일', en:'Style', ja:'スタイル', zh:'风格', th:'สไตล์', vi:'Phong cách', es:'Estilo', ru:'Стиль'},
    tBorder:{ko:'테두리', en:'Border', ja:'枠線', zh:'边框', th:'ขอบ', vi:'Viền', es:'Borde', ru:'Граница'},
    tGradient:{ko:'그라데이션', en:'Gradient', ja:'グラデーション', zh:'渐变', th:'ไล่สี', vi:'Chuyển màu', es:'Degradado', ru:'Градиент'},
    tName:{ko:'테마 이름', en:'Theme name', ja:'テーマ名', zh:'主题名称', th:'ชื่อธีม', vi:'Tên chủ đề', es:'Nombre del tema', ru:'Название темы'},
    apply:{ko:'적용', en:'Apply', ja:'適用', zh:'应用', th:'ใช้', vi:'Áp dụng', es:'Aplicar', ru:'Применять'},
    close:{ko:'닫기', en:'Close', ja:'閉じる', zh:'关闭', th:'ปิด', vi:'Đóng', es:'Cerrar', ru:'Закрывать'},
    back:{ko:'뒤로', en:'Back', ja:'戻る', zh:'返回', th:'ย้อนกลับ', vi:'Quay lại', es:'Atrás', ru:'Назад'},
    addPaper:{ko:'+ 종이 명함 추가', en:'+ Add paper card', ja:'+ 紙の名刺を追加', zh:'+ 添加纸质名片', th:'+ เพิ่มนามบัตรกระดาษ', vi:'+ Thêm danh thiếp giấy', es:'+ Añadir tarjeta de papel', ru:'+ Добавить бумажную карту'},
    takePhoto:{ko:'📷 사진 찍기', en:'📷 Take photo', ja:'📷 撮影', zh:'📷 拍照', th:'📷 ถ่ายรูป', vi:'📷 Chụp ảnh', es:'📷 Tomar foto', ru:'📷 Сфотографироваться'},
    pickGallery:{ko:'🖼️ 갤러리', en:'🖼️ Gallery', ja:'🖼️ ギャラリー', zh:'🖼️ 相册', th:'🖼️ แกลเลอรี', vi:'🖼️ Thư viện', es:'🖼️ Galería', ru:'🖼️ Галерея'},
    walletEmpty:{ko:'아직 저장한 명함이 없어요 · 종이 명함을 찍거나 받은 명함을 모아 보세요', en:'No saved cards yet · snap a paper card or save received ones', ja:'まだ保存した名刺がありません · 紙の名刺を撮るか、もらった名刺を保存しましょう', zh:'还没有保存的名片 · 拍张纸质名片或收藏收到的名片吧', th:'ยังไม่มีนามบัตรที่บันทึก · ถ่ายนามบัตรกระดาษหรือบันทึกที่ได้รับ', vi:'Chưa có danh thiếp nào · chụp danh thiếp giấy hoặc lưu danh thiếp nhận được', es:'Aún no hay tarjetas · fotografía una tarjeta de papel o guarda las recibidas', ru:'Сохраненных карт пока нет · прикрепите бумажную карту или сохраните полученные'},
    walletCount:{ko:'저장한 명함 {n}장', en:'{n} saved cards', ja:'保存した名刺 {n}枚', zh:'已保存 {n} 张名片', th:'บันทึกแล้ว {n} ใบ', vi:'Đã lưu {n} danh thiếp', es:'{n} tarjetas guardadas', ru:'{n} сохраненных карт'},
    walletToast:{ko:'명함 지갑에 저장했어요', en:'Saved to card wallet', ja:'名刺入れに保存しました', zh:'已保存到名片钱包', th:'บันทึกในกระเป๋านามบัตรแล้ว', vi:'Đã lưu vào ví danh thiếp', es:'Guardado en la cartera', ru:'Сохранено в карточном кошельке'},
    walletDeleted:{ko:'명함을 지웠어요', en:'Card deleted', ja:'名刺を削除しました', zh:'已删除名片', th:'ลบนามบัตรแล้ว', vi:'Đã xóa danh thiếp', es:'Tarjeta eliminada', ru:'Карта удалена'},
    ocrTitle:{ko:'🪪 종이 명함 → 디지털 명함', en:'🪪 Paper card → digital card', ja:'🪪 紙の名刺 → デジタル名刺', zh:'🪪 纸质名片 → 电子名片', th:'🪪 นามบัตรกระดาษ → นามบัตรดิจิทัล', vi:'🪪 Danh thiếp giấy → danh thiếp số', es:'🪪 Tarjeta de papel → tarjeta digital', ru:'🪪 Бумажная карта → цифровая карта'},
    ocrReading:{ko:'🤖 AI가 명함을 읽고 있어요…', en:'🤖 AI is reading the card…', ja:'🤖 AIが名刺を読んでいます…', zh:'🤖 AI 正在读取名片…', th:'🤖 AI กำลังอ่านนามบัตร…', vi:'🤖 AI đang đọc danh thiếp…', es:'🤖 La IA está leyendo la tarjeta…', ru:'🤖 ИИ читает карту…'},
    ocrFail:{ko:'AI로 읽지 못했어요 · 아래에 직접 입력해 주세요 (사진은 함께 저장돼요)', en:'Could not read with AI · type the details below (the photo is saved too)', ja:'AIで読めませんでした · 下に直接入力してください（写真も一緒に保存されます）', zh:'AI 未能读取 · 请在下方手动输入（照片会一起保存）', th:'AI อ่านไม่ได้ · กรุณาพิมพ์ด้านล่าง (รูปจะถูกบันทึกด้วย)', vi:'AI không đọc được · hãy nhập bên dưới (ảnh vẫn được lưu)', es:'La IA no pudo leer · escribe abajo (la foto también se guarda)', ru:'Не удалось прочитать с помощью AI · введите данные ниже (фото тоже сохранено)'},
    ocrSaved:{ko:'디지털 명함으로 명함 지갑에 저장했어요', en:'Saved as a digital card in your wallet', ja:'デジタル名刺として名刺入れに保存しました', zh:'已作为电子名片保存到名片钱包', th:'บันทึกเป็นนามบัตรดิจิทัลในกระเป๋าแล้ว', vi:'Đã lưu thành danh thiếp số vào ví', es:'Guardada como tarjeta digital en la cartera', ru:'Сохраняется в виде цифровой карты в вашем кошельке.'},
    ocrAgain:{ko:'🔄 다시 찍기', en:'🔄 Retake', ja:'🔄 撮り直す', zh:'🔄 重拍', th:'🔄 ถ่ายใหม่', vi:'🔄 Chụp lại', es:'🔄 Repetir', ru:'🔄 Пересдать'},
    save:{ko:'💾 명함 지갑에 저장', en:'💾 Save to wallet', ja:'💾 名刺入れに保存', zh:'💾 保存到名片钱包', th:'💾 บันทึกในกระเป๋า', vi:'💾 Lưu vào ví', es:'💾 Guardar en cartera', ru:'💾 Сохранить в кошелек'},
    fCompany:{ko:'상호 · 회사', en:'Company', ja:'会社・店名', zh:'公司·店名', th:'บริษัท·ร้าน', vi:'Công ty·cửa hàng', es:'Empresa', ru:'Компания'},
    fName:{ko:'이름', en:'Name', ja:'名前', zh:'姓名', th:'ชื่อ', vi:'Tên', es:'Nombre', ru:'Имя'},
    fTitle:{ko:'직함', en:'Title', ja:'役職', zh:'职位', th:'ตำแหน่ง', vi:'Chức vụ', es:'Cargo', ru:'Заголовок'},
    fIndustry:{ko:'업종', en:'Industry', ja:'業種', zh:'行业', th:'อาชีพ', vi:'Ngành', es:'Sector', ru:'Промышленность'},
    fPhone:{ko:'전화', en:'Phone', ja:'電話', zh:'电话', th:'โทร', vi:'Điện thoại', es:'Teléfono', ru:'Телефон'},
    fAddress:{ko:'주소', en:'Address', ja:'住所', zh:'地址', th:'ที่อยู่', vi:'Địa chỉ', es:'Dirección', ru:'Адрес'},
    fEmail:{ko:'이메일', en:'Email', ja:'メール', zh:'邮箱', th:'อีเมล', vi:'Email', es:'Correo', ru:'Электронная почта'},
    fKakao:{ko:'카톡', en:'KakaoTalk', ja:'カカオ', zh:'Kakao', th:'Kakao', vi:'Kakao', es:'Kakao', ru:'КакаоTalk'},
    fLine:{ko:'라인', en:'LINE', ja:'LINE', zh:'LINE', th:'LINE', vi:'LINE', es:'LINE', ru:'ЛИНИЯ'},
    fWhats:{ko:'WhatsApp', en:'WhatsApp', ja:'WhatsApp', zh:'WhatsApp', th:'WhatsApp', vi:'WhatsApp', es:'WhatsApp', ru:'WhatsApp'},
    fZalo:{ko:'Zalo', en:'Zalo', ja:'Zalo', zh:'Zalo', th:'Zalo', vi:'Zalo', es:'Zalo', ru:'Зало'},
    fWebsite:{ko:'웹사이트', en:'Website', ja:'ウェブサイト', zh:'网站', th:'เว็บไซต์', vi:'Trang web', es:'Sitio web', ru:'Веб-сайт'},
    fTag:{ko:'한 줄 소개', en:'One-line note', ja:'ひとこと', zh:'一句话', th:'คำอธิบายสั้น', vi:'Mô tả ngắn', es:'Nota breve', ru:'Однострочное примечание'},
    slideGot:{ko:'🪪 명함을 받았어요', en:'🪪 You received a card', ja:'🪪 名刺を受け取りました', zh:'🪪 收到了一张名片', th:'🪪 คุณได้รับนามบัตร', vi:'🪪 Bạn đã nhận được danh thiếp', es:'🪪 Recibiste una tarjeta', ru:'🪪 Вы получили карту'},
    slideSub:{ko:'당겨서 받은 명함이에요 · 원하는 것만 눌러 주세요', en:'Pulled card · choose what you want to do', ja:'下に引いて受け取った名刺です · 押すだけでOK', zh:'下拉收到的名片 · 请选择需要的操作', th:'นามบัตรที่ดึงรับมา · เลือกสิ่งที่ต้องการ', vi:'Danh thiếp vừa kéo nhận · chọn thao tác bạn muốn', es:'Tarjeta recibida · elige qué quieres hacer', ru:'Вытащенная карта · выберите, что вы хотите сделать'},
    slideAdd:{ko:'👤 친구 추가', en:'👤 Add friend', ja:'👤 友だち追加', zh:'👤 加好友', th:'👤 เพิ่มเพื่อน', vi:'👤 Kết bạn', es:'👤 Añadir amigo', ru:'👤 Добавить друга'},
    slideSave:{ko:'🪪 명함첩 저장', en:'🪪 Save to wallet', ja:'🪪 名刺入れに保存', zh:'🪪 保存到名片夹', th:'🪪 บันทึกในกระเป๋า', vi:'🪪 Lưu vào ví', es:'🪪 Guardar en cartera', ru:'🪪 Сохранить в кошелек'},
    slideSent:{ko:'친구 요청을 보냈어요', en:'Friend request sent', ja:'友だち申請を送りました', zh:'已发送好友申请', th:'ส่งคำขอเป็นเพื่อนแล้ว', vi:'Đã gửi lời mời kết bạn', es:'Solicitud enviada', ru:'Запрос на добавление в друзья отправлен'},
    slideNoUid:{ko:'상대가 아직 BeeChat에 없어서 친구 추가는 못 했어요', en:'The sender is not on BeeChat yet, so a friend request could not be sent', ja:'相手がまだBeeChatにいないため友だち追加はできませんでした', zh:'对方还不在 BeeChat，无法发送好友申请', th:'อีกฝ่ายยังไม่ได้อยู่ใน BeeChat จึงส่งคำขอเป็นเพื่อนไม่ได้', vi:'Người gửi chưa có trên BeeChat nên không thể gửi lời mời kết bạn', es:'El remitente aún no está en BeeChat, no se pudo enviar la solicitud', ru:'Отправителя еще нет в BeeChat, поэтому запрос на добавление в друзья не может быть отправлен.'},
    slideSaved:{ko:'명함첩에 저장했어요', en:'Saved to your card wallet', ja:'名刺入れに保存しました', zh:'已保存到名片夹', th:'บันทึกในกระเป๋านามบัตรแล้ว', vi:'Đã lưu vào ví danh thiếp', es:'Guardada en tu cartera', ru:'Сохранено в вашем карточном кошельке'},
    dCall:{ko:'📞 전화', en:'📞 Call', ja:'📞 電話', zh:'📞 打电话', th:'📞 โทร', vi:'📞 Gọi', es:'📞 Llamar', ru:'📞 Звоните'},
    dMap:{ko:'🗺️ 지도', en:'🗺️ Map', ja:'🗺️ 地図', zh:'🗺️ 地图', th:'🗺️ แผนที่', vi:'🗺️ Bản đồ', es:'🗺️ Mapa', ru:'🗺️ Карта'},
    dChat:{ko:'💬 채팅', en:'💬 Chat', ja:'💬 チャット', zh:'💬 聊天', th:'💬 แชท', vi:'💬 Trò chuyện', es:'💬 Chat', ru:'💬 Чат'},
    dDelete:{ko:'🗑️ 삭제', en:'🗑️ Delete', ja:'🗑️ 削除', zh:'🗑️ 删除', th:'🗑️ ลบ', vi:'🗑️ Xóa', es:'🗑️ Eliminar', ru:'🗑️ Удалить'},
    dOriginal:{ko:'원본 사진 보기', en:'Original photo', ja:'元の写真を見る', zh:'查看原图', th:'ดูภาพต้นฉบับ', vi:'Xem ảnh gốc', es:'Ver foto original', ru:'Исходное фото'},
    dSender:{ko:'보낸 사람', en:'From', ja:'送り主', zh:'发件人', th:'ผู้ส่ง', vi:'Người gửi', es:'De', ru:'От'},
    dSaved:{ko:'저장일', en:'Saved', ja:'保存日', zh:'保存日期', th:'วันที่บันทึก', vi:'Ngày lưu', es:'Guardado', ru:'Сохранено'},
    copied:{ko:'복사했어요', en:'Copied', ja:'コピーしました', zh:'已复制', th:'คัดลอกแล้ว', vi:'Đã sao chép', es:'Copiado', ru:'Скопировано'},
    chatMyCard:{ko:'🪪 내 명함 보내기', en:'🪪 Send my card', ja:'🪪 マイ名刺を送る', zh:'🪪 发送我的名片', th:'🪪 ส่งนามบัตรของฉัน', vi:'🪪 Gửi danh thiếp của tôi', es:'🪪 Enviar mi tarjeta', ru:'🪪Отправь мою открытку'},
    chatWalletCard:{ko:'🪪 명함 지갑에서 보내기', en:'🪪 Send from card wallet', ja:'🪪 名刺入れから送る', zh:'🪪 从名片钱包发送', th:'🪪 ส่งจากกระเป๋านามบัตร', vi:'🪪 Gửi từ ví danh thiếp', es:'🪪 Enviar desde la cartera', ru:'🪪 Отправка с карточного кошелька'},
    chatPickWallet:{ko:'보낼 명함 고르기', en:'Pick a card to send', ja:'送る名刺を選ぶ', zh:'选择要发送的名片', th:'เลือกนามบัตรที่จะส่ง', vi:'Chọn danh thiếp để gửi', es:'Elige una tarjeta', ru:'Выберите карту для отправки'},
    chatNoCard:{ko:'보낼 명함이 없어요', en:'No card to send', ja:'送る名刺がありません', zh:'没有可发送的名片', th:'ไม่มีนามบัตรที่จะส่ง', vi:'Không có danh thiếp để gửi', es:'No hay tarjeta para enviar', ru:'Нет карты для отправки'},
    chatSent:{ko:'명함을 보냈어요', en:'Card sent', ja:'名刺を送りました', zh:'已发送名片', th:'ส่งนามบัตรแล้ว', vi:'Đã gửi danh thiếp', es:'Tarjeta enviada', ru:'Карта отправлена'},
    imgSaveCard:{ko:'🪪 디지털 명함으로 저장', en:'🪪 Save as digital card', ja:'🪪 デジタル名刺として保存', zh:'🪪 保存为电子名片', th:'🪪 บันทึกเป็นนามบัตรดิจิทัล', vi:'🪪 Lưu thành danh thiếp số', es:'🪪 Guardar como tarjeta digital', ru:'🪪 Сохранить как цифровую карту'},
    lensCardDetected:{ko:'🪪 종이 명함으로 보여요 — 디지털 명함으로 저장할까요?', en:'🪪 Looks like a paper card — save it as a digital card?', ja:'🪪 紙の名刺のようです — デジタル名刺として保存しますか？', zh:'🪪 看起来像纸质名片 — 要保存为电子名片吗？', th:'🪪 ดูเหมือนนามบัตรกระดาษ — บันทึกเป็นนามบัตรดิจิทัลไหม?', vi:'🪪 Có vẻ là danh thiếp giấy — lưu thành danh thiếp số?', es:'🪪 Parece una tarjeta de papel — ¿guardarla como tarjeta digital?', ru:'🪪 Выглядит как бумажная карточка — сохраните ее как цифровую карту?'},
    lensSave:{ko:'저장하기', en:'Save', ja:'保存する', zh:'保存', th:'บันทึก', vi:'Lưu', es:'Guardar', ru:'Сохранять'},
    industryMassage:{ko:'마사지·스파', en:'Massage·Spa', ja:'マッサージ・スパ', zh:'按摩·水疗', th:'นวด·สปา', vi:'Massage·Spa', es:'Masaje·Spa', ru:'Массаж·Спа'},
    industryRestaurant:{ko:'식당', en:'Restaurant', ja:'飲食店', zh:'餐厅', th:'ร้านอาหาร', vi:'Nhà hàng', es:'Restaurante', ru:'Ресторан'},
    industryHotel:{ko:'호텔', en:'Hotel', ja:'ホテル', zh:'酒店', th:'โรงแรม', vi:'Khách sạn', es:'Hotel', ru:'Отель'},
    industryTour:{ko:'투어·가이드', en:'Tour·Guide', ja:'ツアー・ガイド', zh:'旅游·导游', th:'ทัวร์·ไกด์', vi:'Tour·Hướng dẫn', es:'Tour·Guía', ru:'Экскурсионный гид'},
    industryCafe:{ko:'카페', en:'Cafe', ja:'カフェ', zh:'咖啡厅', th:'คาเฟ่', vi:'Quán cà phê', es:'Café', ru:'Кафе'},
    industryBusiness:{ko:'비즈니스', en:'Business', ja:'ビジネス', zh:'商务', th:'ธุรกิจ', vi:'Kinh doanh', es:'Negocios', ru:'Бизнес'},
    industryTraveler:{ko:'여행자', en:'Traveler', ja:'旅行者', zh:'旅行者', th:'นักเดินทาง', vi:'Du khách', es:'Viajero', ru:'Путешественник'},
    industryShop:{ko:'쇼핑·상점', en:'Shop', ja:'ショップ', zh:'商店', th:'ร้านค้า', vi:'Cửa hàng', es:'Tienda', ru:'Магазин'},
    industryClinic:{ko:'병원·약국', en:'Clinic', ja:'病院・薬局', zh:'医院·药房', th:'คลินิก·ร้านยา', vi:'Phòng khám·nhà thuốc', es:'Clínica', ru:'Клиника'},
    industryBar:{ko:'바·술집', en:'Bar', ja:'バー', zh:'酒吧', th:'บาร์', vi:'Quán bar', es:'Bar', ru:'Бар'},
    industryOther:{ko:'기타', en:'Other', ja:'その他', zh:'其他', th:'อื่นๆ', vi:'Khác', es:'Otro', ru:'Другой'},
    patNone:{ko:'없음', en:'None', ja:'なし', zh:'无', th:'ไม่มี', vi:'Không', es:'Ninguno', ru:'Никто'},
    patHoneycomb:{ko:'벌집', en:'Honeycomb', ja:'ハニカム', zh:'蜂巢', th:'รังผึ้ง', vi:'Tổ ong', es:'Panal', ru:'Соты'},
    patDots:{ko:'점', en:'Dots', ja:'ドット', zh:'圆点', th:'จุด', vi:'Chấm bi', es:'Puntos', ru:'Точки'},
    patStripes:{ko:'줄무늬', en:'Stripes', ja:'ストライプ', zh:'条纹', th:'ลายทาง', vi:'Sọc', es:'Rayas', ru:'Полосы'},
    patWaves:{ko:'물결', en:'Waves', ja:'波', zh:'波浪', th:'คลื่น', vi:'Sóng', es:'Olas', ru:'Волны'},
    patLeaves:{ko:'잎', en:'Leaves', ja:'葉', zh:'叶子', th:'ใบไม้', vi:'Lá', es:'Hojas', ru:'Листья'},
    patGrid:{ko:'격자', en:'Grid', ja:'格子', zh:'网格', th:'ตาราง', vi:'Lưới', es:'Cuadrícula', ru:'Сетка'},
    layCenter:{ko:'가운데', en:'Center', ja:'中央', zh:'居中', th:'กึ่งกลาง', vi:'Giữa', es:'Centro', ru:'Центр'},
    layLeft:{ko:'왼쪽', en:'Left', ja:'左寄せ', zh:'左对齐', th:'ชิดซ้าย', vi:'Trái', es:'Izquierda', ru:'Левый'},
    layBanner:{ko:'배너', en:'Banner', ja:'バナー', zh:'横幅', th:'แบนเนอร์', vi:'Biểu ngữ', es:'Banner', ru:'Баннер'},
    layMinimal:{ko:'미니멀', en:'Minimal', ja:'ミニマル', zh:'极简', th:'มินิมอล', vi:'Tối giản', es:'Minimalista', ru:'Минимальный'},
    styModern:{ko:'모던', en:'Modern', ja:'モダン', zh:'现代', th:'โมเดิร์น', vi:'Hiện đại', es:'Moderno', ru:'Современный'},
    styClassic:{ko:'클래식', en:'Classic', ja:'クラシック', zh:'经典', th:'คลาสสิก', vi:'Cổ điển', es:'Clásico', ru:'Классический'},
    styBold:{ko:'볼드', en:'Bold', ja:'ボールド', zh:'醒目', th:'หนา', vi:'Đậm', es:'Negrita', ru:'Смелый'},
    bdNone:{ko:'없음', en:'None', ja:'なし', zh:'无', th:'ไม่มี', vi:'Không', es:'Ninguno', ru:'Никто'},
    bdThin:{ko:'얇게', en:'Thin', ja:'細線', zh:'细线', th:'เส้นบาง', vi:'Mảnh', es:'Fino', ru:'Тонкий'},
    bdBold:{ko:'굵게', en:'Bold', ja:'太線', zh:'粗线', th:'เส้นหนา', vi:'Đậm', es:'Grueso', ru:'Смелый'},
    bdGold:{ko:'골드', en:'Gold', ja:'ゴールド', zh:'金色', th:'ทอง', vi:'Vàng', es:'Oro', ru:'Золото'},
    bdDouble:{ko:'이중', en:'Double', ja:'二重', zh:'双线', th:'เส้นคู่', vi:'Đôi', es:'Doble', ru:'Двойной'}
  };
  function t(k, vars){
    var row = T[k];
    var s = row ? L(row) : String(k || '');
    if(vars){ for(var x in vars){ if(Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); } }
    return s;
  }
  function esc(s){ return String(s == null ? '' : s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
  function el(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function qs(s){ try{ return document.querySelector(s); }catch(e){ return null; } }
  function lsGet(k){ try{ return String(localStorage.getItem(k) || ''); }catch(e){ return ''; } }
  function lsSet(k, v){ try{ localStorage.setItem(k, String(v)); return true; }catch(e){ return false; } }
  function toast(msg){
    try{ var te = el('ch3Toast'); if(te){ te.textContent = String(msg); te.classList.add('show'); try{ clearTimeout(window.__v373ToastT); }catch(e0){} window.__v373ToastT = setTimeout(function(){ try{ te.classList.remove('show'); }catch(e1){} }, 2400); return; } }catch(e2){}
    try{ if(typeof window.v215Toast === 'function'){ window.v215Toast(msg); return; } }catch(e3){}
    try{ if(typeof window.v234Toast === 'function'){ window.v234Toast(msg); return; } }catch(e4){}
    try{ if(typeof window.toast === 'function'){ window.toast(msg); return; } }catch(e5){}
  }
  function ch3state(){ try{ return (window.JB_CH3_MESSENGER && window.JB_CH3_MESSENGER.getState) ? window.JB_CH3_MESSENGER.getState() : null; }catch(e){ return null; } }
  function buzz(ms){ try{ if(navigator && typeof navigator.vibrate === 'function'){ navigator.vibrate(ms || 22); } }catch(e){} }

  /* =====================================================================
     1. 테마 스키마 (12키 평면 JSON ≤ 512B)
     ===================================================================== */
  var KEYS = ['bg','fg','accent','pattern','icon','layout','name','palette','style','border','textColor','gradient'];
  /* v375: 글씨 블록(이름·소개·도시·전화·메신저…) 개별 스타일·좌표 — 기본값과 다를 때만 theme 에 짧게 저장 (없으면 12키 그대로) */
  var V375_BLOCKS = ['n','s','t','c','ph','em','ha','kk','wc','wa','ln','zl','wb'];
  var V375_FONTS = ['d','s','g','r','h','m'];
  var V375_BASE = { n:20, s:10.5, t:10.5, c:10.5, ph:11, em:11, ha:11, kk:11, wc:11, wa:11, ln:11, zl:11, wb:11 };
  var V375_FF = { d:"inherit", s:"Georgia,'Times New Roman',serif", g:"'Noto Sans KR',Arial,sans-serif", r:"'Varela Round','Noto Sans KR',sans-serif", h:"'Nanum Pen Script','Comic Sans MS',cursive", m:"ui-monospace,'Courier New',monospace" };

  var PATTERNS = ['none','honeycomb','dots','stripes','waves','leaves','grid'];
  var LAYOUTS = ['center','left','banner','minimal'];
  var STYLES = ['modern','classic','bold'];
  var BORDERS = ['none','thin','bold','gold','double'];
  var ICONS = ['🐝','💆','🍜','🏨','🚐','☕','💼','✈️','🛍️','💊','🍹','⭐'];
  var LS_MY_THEME = 'jb373_mycard_theme_v1';
  var LS_MY_INDUSTRY = 'jb373_mycard_industry_v1';
  var LS_WALLET = 'jb373_card_wallet_v1';

  function byteLen(s){
    try{ return unescape(encodeURIComponent(String(s))).length; }catch(e){ var n = 0; var t0 = String(s); for(var i = 0; i < t0.length; i++){ var c = t0.charCodeAt(i); n += c < 128 ? 1 : (c < 2048 ? 2 : 3); } return n; }
  }
  function cut(s, n){ s = String(s == null ? '' : s); return s.length > n ? s.slice(0, n) : s; }
  function hexOf(v, dflt){
    var s = String(v == null ? '' : v).trim();
    if(/^#[0-9a-fA-F]{3}$/.test(s)){ s = '#' + s.charAt(1) + s.charAt(1) + s.charAt(2) + s.charAt(2) + s.charAt(3) + s.charAt(3); }
    if(/^#[0-9a-fA-F]{6}$/.test(s)) return s.toLowerCase();
    return dflt;
  }
  var DEFAULT_THEME = { bg:'#141519', fg:'#f2d98f', accent:'#ffc62e', pattern:'honeycomb', icon:'🐝', layout:'center', name:'june-bee', palette:'gold', style:'modern', border:'gold', textColor:'#f2d98f', gradient:true };

  function sanitize(raw){
    var r = (raw && typeof raw === 'object') ? raw : {};
    var o = {};
    o.bg = cut(hexOf(r.bg, DEFAULT_THEME.bg), 16);
    o.fg = cut(hexOf(r.fg, DEFAULT_THEME.fg), 16);
    o.accent = cut(hexOf(r.accent, DEFAULT_THEME.accent), 16);
    var pat = String(r.pattern || '').toLowerCase(); o.pattern = PATTERNS.indexOf(pat) >= 0 ? pat : DEFAULT_THEME.pattern;
    o.icon = cut(String(r.icon || DEFAULT_THEME.icon), 12);
    var lay = String(r.layout || '').toLowerCase(); o.layout = LAYOUTS.indexOf(lay) >= 0 ? lay : DEFAULT_THEME.layout;
    o.name = cut(String(r.name || DEFAULT_THEME.name), 40);
    o.palette = cut(String(r.palette || DEFAULT_THEME.palette), 20);
    var sty = String(r.style || '').toLowerCase(); o.style = STYLES.indexOf(sty) >= 0 ? sty : DEFAULT_THEME.style;
    var bd = String(r.border || '').toLowerCase(); o.border = BORDERS.indexOf(bd) >= 0 ? bd : DEFAULT_THEME.border;
    o.textColor = cut(hexOf(r.textColor || r.fg, DEFAULT_THEME.textColor), 16);
    o.gradient = (r.gradient === true || r.gradient === 'true' || r.gradient === 1 || r.gradient === '1');
    /* 직렬화 ≤ 512B 보장 — 넘치면 name 부터 줄인다 */
    var s = JSON.stringify(o);
    while(byteLen(s) > 512 && o.name.length > 0){ o.name = o.name.slice(0, Math.max(0, o.name.length - 2)); s = JSON.stringify(o); }
    if(byteLen(s) > 512){ o.palette = o.palette.slice(0, 8); o.icon = o.icon.slice(0, 4); s = JSON.stringify(o); }
    /* v375: 선택 필드 — 글씨 블록 좌표(pos [x,y] %) · 개별 스타일(sty {s:크기%,f:글씨체,c:색}) — 기본값과 다를 때만 넣는다.
       필드가 없으면 예전 그대로 12키 JSON (하위 호환) · 512B 를 넘으면 sty → pos → name 순으로 덜어 낸다 */
    try{
      if(r.pos && typeof r.pos === 'object'){
        var vp = {};
        for(var pk in r.pos){
          if(!Object.prototype.hasOwnProperty.call(r.pos, pk) || V375_BLOCKS.indexOf(pk) < 0) continue;
          var pv = r.pos[pk];
          if(!pv) continue;
          var px = Array.isArray(pv) ? pv[0] : pv.x, py = Array.isArray(pv) ? pv[1] : pv.y;
          px = Math.round(Number(px)); py = Math.round(Number(py));
          if(isFinite(px) && isFinite(py)){ vp[pk] = [Math.max(4, Math.min(96, px)), Math.max(4, Math.min(96, py))]; }
        }
        if(Object.keys(vp).length) o.pos = vp;
      }
      if(r.sty && typeof r.sty === 'object'){
        var vs = {};
        for(var sk in r.sty){
          if(!Object.prototype.hasOwnProperty.call(r.sty, sk) || V375_BLOCKS.indexOf(sk) < 0) continue;
          var sv = r.sty[sk] || {}; var se = {};
          var sz = Math.round(Number(sv.s));
          if(isFinite(sz) && sz > 0 && sz !== 100){ se.s = Math.max(60, Math.min(220, sz)); }
          var ff = String(sv.f || '');
          if(V375_FONTS.indexOf(ff) >= 0 && ff !== 'd') se.f = ff;
          var cc = hexOf(sv.c, '');
          if(cc && cc !== String(o.textColor || '').toLowerCase()) se.c = cc;
          if(Object.keys(se).length) vs[sk] = se;
        }
        if(Object.keys(vs).length) o.sty = vs;
      }
      /* v376: 자유 글씨 블록(blocks:[{t,x,y,sz?,f?,c?}]) · 미니 QR(qr:1) · QR 위치(q:[x,y]) — 기본값과 다를 때만 넣는다 */
      if(Array.isArray(r.blocks)){
        var vb = [];
        for(var bi = 0; bi < r.blocks.length && vb.length < 6; bi++){
          var b0 = r.blocks[bi]; if(!b0 || typeof b0 !== 'object') continue;
          var bt = cut(String(b0.t == null ? '' : b0.t).replace(/\s+/g, ' ').trim(), 40);
          if(!bt) continue;
          var bx = Math.round(Number(b0.x)), by = Math.round(Number(b0.y));
          if(!isFinite(bx) || !isFinite(by)) continue;
          var be = { t: bt, x: Math.max(4, Math.min(96, bx)), y: Math.max(4, Math.min(96, by)) };
          var bsz = Math.round(Number(b0.sz));
          if(isFinite(bsz) && bsz > 0 && bsz !== 100) be.sz = Math.max(60, Math.min(220, bsz));
          var bf = String(b0.f || '');
          if(V375_FONTS.indexOf(bf) >= 0 && bf !== 'd') be.f = bf;
          var bc = hexOf(b0.c, '');
          if(bc && bc !== String(o.textColor || '').toLowerCase()) be.c = bc;
          vb.push(be);
        }
        if(vb.length) o.blocks = vb;
      }
      if(r.qr === 1 || r.qr === true || r.qr === '1') o.qr = 1;
      if(r.q && typeof r.q === 'object'){
        var qx = Array.isArray(r.q) ? r.q[0] : r.q.x, qy = Array.isArray(r.q) ? r.q[1] : r.q.y;
        qx = Math.round(Number(qx)); qy = Math.round(Number(qy));
        if(isFinite(qx) && isFinite(qy)) o.q = [Math.max(8, Math.min(92, qx)), Math.max(8, Math.min(92, qy))];
      }
      var sj = JSON.stringify(o);
      while(byteLen(sj) > 512 && o.sty && Object.keys(o.sty).length){ var stk = Object.keys(o.sty).pop(); delete o.sty[stk]; if(!Object.keys(o.sty).length) delete o.sty; sj = JSON.stringify(o); }
      while(byteLen(sj) > 512 && o.pos && Object.keys(o.pos).length){ var pkk = Object.keys(o.pos).pop(); delete o.pos[pkk]; if(!Object.keys(o.pos).length) delete o.pos; sj = JSON.stringify(o); }
      while(byteLen(sj) > 512 && o.blocks && o.blocks.length){ o.blocks.pop(); if(!o.blocks.length) delete o.blocks; sj = JSON.stringify(o); }
      while(byteLen(sj) > 512 && o.q){ delete o.q; sj = JSON.stringify(o); }
      while(byteLen(sj) > 512 && o.qr){ delete o.qr; sj = JSON.stringify(o); }
      while(byteLen(sj) > 512 && o.name.length > 0){ o.name = o.name.slice(0, Math.max(0, o.name.length - 2)); sj = JSON.stringify(o); }
    }catch(eV375){}
    return o;
  }
  function toJson(theme){ return JSON.stringify(sanitize(theme)); }
  function fromJson(v){
    var r = null;
    if(typeof v === 'string'){ try{ r = JSON.parse(v); }catch(e){ r = null; } }
    else if(v && typeof v === 'object') r = v;
    return sanitize(r);
  }
  function bytes(theme){ return byteLen(toJson(theme)); }

  var PRESETS = [
    { key:'massage',    nameK:'industryMassage',    theme:{ bg:'#1b0f24', fg:'#f7ecff', accent:'#d8a3ff', pattern:'leaves',    icon:'💆', layout:'center', name:'massage',    palette:'orchid',  style:'modern',  border:'thin',   textColor:'#f7ecff', gradient:true } },
    { key:'restaurant', nameK:'industryRestaurant', theme:{ bg:'#2a1206', fg:'#fff1df', accent:'#ffb347', pattern:'dots',      icon:'🍜', layout:'left',   name:'restaurant', palette:'ember',   style:'bold',    border:'bold',   textColor:'#fff1df', gradient:true } },
    { key:'hotel',      nameK:'industryHotel',      theme:{ bg:'#0b1f33', fg:'#f4f7fb', accent:'#e9c46a', pattern:'waves',     icon:'🏨', layout:'banner', name:'hotel',      palette:'navy',    style:'classic', border:'gold',   textColor:'#f4f7fb', gradient:true } },
    { key:'tour',       nameK:'industryTour',       theme:{ bg:'#0b2b1f', fg:'#eafff5', accent:'#34d399', pattern:'grid',      icon:'🚐', layout:'left',   name:'tour',       palette:'forest',  style:'modern',  border:'thin',   textColor:'#eafff5', gradient:false } },
    { key:'cafe',       nameK:'industryCafe',       theme:{ bg:'#24160c', fg:'#fdf2e4', accent:'#e8b87a', pattern:'stripes',   icon:'☕', layout:'center', name:'cafe',       palette:'mocha',   style:'classic', border:'thin',   textColor:'#fdf2e4', gradient:false } },
    { key:'business',   nameK:'industryBusiness',   theme:{ bg:'#101820', fg:'#f8fafc', accent:'#ffc62e', pattern:'honeycomb', icon:'💼', layout:'left',   name:'business',   palette:'gold',    style:'modern',  border:'gold',   textColor:'#f8fafc', gradient:true } },
    { key:'traveler',   nameK:'industryTraveler',   theme:{ bg:'#131a2b', fg:'#eef4ff', accent:'#60a5fa', pattern:'waves',     icon:'✈️', layout:'banner', name:'traveler',   palette:'sky',     style:'modern',  border:'thin',   textColor:'#eef4ff', gradient:true } },
    { key:'shop',       nameK:'industryShop',       theme:{ bg:'#2b0d1a', fg:'#fff0f5', accent:'#fb7185', pattern:'dots',      icon:'🛍️', layout:'center', name:'shop',       palette:'rose',    style:'bold',    border:'border', textColor:'#fff0f5', gradient:true } },
    { key:'clinic',     nameK:'industryClinic',     theme:{ bg:'#0c2429', fg:'#ecfeff', accent:'#22d3ee', pattern:'grid',      icon:'💊', layout:'left',   name:'clinic',     palette:'cyan',    style:'modern',  border:'thin',   textColor:'#ecfeff', gradient:false } },
    { key:'bar',        nameK:'industryBar',        theme:{ bg:'#160c1a', fg:'#ffeede', accent:'#f59e0b', pattern:'stripes',   icon:'🍹', layout:'minimal', name:'bar',       palette:'amber',   style:'bold',    border:'none',   textColor:'#ffeede', gradient:true } },
    { key:'guide',      nameK:'industryOther',      theme:{ bg:'#1f2937', fg:'#f3f4f6', accent:'#a7f3d0', pattern:'leaves',    icon:'⭐', layout:'center', name:'guide',      palette:'mint',    style:'modern',  border:'thin',   textColor:'#f3f4f6', gradient:false } }
  ];
  /* border:'border' 오타 방지 — 위 프리셋 shop 은 bold 로 보정 */
  PRESETS[7].theme.border = 'bold';
  function presetByKey(k){
    k = String(k || '').toLowerCase();
    for(var i = 0; i < PRESETS.length; i++){ if(PRESETS[i].key === k) return PRESETS[i]; }
    return null;
  }
  /* 업종 문자열(한국어·영어 등)에서 프리셋 자동 선택 */
  function presetFor(industry){
    var s = String(industry == null ? '' : industry).toLowerCase();
    if(!s) return presetByKey('business');
    function has(arr){ for(var i = 0; i < arr.length; i++){ if(s.indexOf(arr[i]) >= 0) return true; } return false; }
    if(has(['massage','spa','마사지','스파','นวด','按摩','マッサージ','स्पा','สปา'])) return presetByKey('massage');
    if(has(['restaurant','food','식당','음식점','레스토랑','餐廳','餐厅','ร้านอาหาร','飲食','料理','cafe','카페'])) return has(['cafe','카페','coffee','커피','คาเฟ่','咖啡','カフェ']) ? presetByKey('cafe') : presetByKey('restaurant');
    if(has(['hotel','호텔','숙소','リゾート','酒店','โรงแรม','resort','guesthouse','게스트하우스'])) return presetByKey('hotel');
    if(has(['tour','travel','guide','투어','여행','가이드','ツアー','导游','ทัวร์','導遊'])) return presetByKey('tour');
    if(has(['cafe','coffee','카페','커피','คาเฟ่','咖啡','カフェ'])) return presetByKey('cafe');
    if(has(['shop','store','retail','상점','쇼핑','가게','ร้านค้า','商店','ショップ'])) return presetByKey('shop');
    if(has(['clinic','hospital','pharmacy','약국','병원','의원','คลินิก','โรงพยาบาล','医院','薬局'])) return presetByKey('clinic');
    if(has(['bar','pub','술집','바','ผับ','酒吧','バー'])) return presetByKey('bar');
    if(has(['traveler','여행자',' backpacker','백패커'])) return presetByKey('traveler');
    return presetByKey('business');
  }
  function myTheme(){
    var raw = lsGet(LS_MY_THEME);
    if(!raw) return sanitize(DEFAULT_THEME);
    try{ return sanitize(JSON.parse(raw)); }catch(e){ return sanitize(DEFAULT_THEME); }
  }
  function setMyTheme(th, industry){
    var n = sanitize(th);
    lsSet(LS_MY_THEME, JSON.stringify(n));
    if(industry) lsSet(LS_MY_INDUSTRY, String(industry));
    try{ if(typeof window.jb358Card !== 'undefined'){ /* 미리보기 갱신 */ } }catch(e){}
    paintMinePreview();
    return n;
  }
  function myIndustry(){ return lsGet(LS_MY_INDUSTRY) || 'business'; }

  /* =====================================================================
     2. 명함 지갑 저장소 (localStorage)
     ===================================================================== */
  var WALLET_MAX = 100;
  function walletLoad(){
    try{ var o = JSON.parse(lsGet(LS_WALLET) || '[]'); return Array.isArray(o) ? o : []; }catch(e){ return []; }
  }
  function walletSave(arr){
    try{ localStorage.setItem(LS_WALLET, JSON.stringify((arr || []).slice(0, WALLET_MAX))); return true; }catch(e){ return false; }
  }
  function walletNorm(raw){
    var r = (raw && typeof raw === 'object') ? raw : {};
    function f(k, n){ return cut(String(r[k] == null ? '' : r[k]).trim(), n || 80); }
    return {
      id: r.id ? String(r.id) : ('wc_' + Date.now().toString(36) + Math.random().toString(36).slice(2, 7)),
      name: f('name', 40), company: f('company', 60), title: f('title', 40), industry: f('industry', 30),
      phone: f('phone', 40), address: f('address', 120), email: f('email', 70),
      kakao: f('kakao', 50), line: f('line', 50), whatsapp: f('whatsapp', 50), zalo: f('zalo', 50),
      website: f('website', 100), tagline: f('tagline', 90), memo: f('memo', 120),
      handle: f('handle', 30), userId: f('userId', 40), country: f('country', 2).toUpperCase(),
      /* v374: 지갑 검색·분류·향후 번역 전화용 필드 보존 */
      city: f('city', 40), lang: f('lang', 8).toLowerCase(), fav: !!r.fav,
      theme: sanitize(r.theme),
      photo: (typeof r.photo === 'string' && r.photo.indexOf('data:image/') === 0) ? r.photo : '',
      source: (r.source === 'paper' || r.source === 'airdrop' || r.source === 'manual' || r.source === 'lens') ? r.source : 'manual',
      createdAt: Number(r.createdAt) || Date.now()
    };
  }
  function walletList(){ return walletLoad(); }
  function walletGet(id){ var a = walletLoad(); for(var i = 0; i < a.length; i++){ if(a[i] && a[i].id === id) return a[i]; } return null; }
  function walletAdd(raw){
    var e = walletNorm(raw);
    var a = walletLoad();
    /* 같은 전화+이름이 이미 있으면 갱신 */
    for(var i = 0; i < a.length; i++){
      var x = a[i];
      if(x && ((e.phone && x.phone && x.phone === e.phone) || (e.handle && x.handle && x.handle === e.handle && x.name === e.name))){
        if(!e.photo && x.photo) e.photo = x.photo;
        e.id = x.id; e.createdAt = x.createdAt || e.createdAt;
        a[i] = e; walletSave(a); return { ok:true, updated:true, item:e };
      }
    }
    a.unshift(e);
    var ok = walletSave(a);
    if(!ok && e.photo){ e.photo = ''; ok = walletSave(a); }   /* 용량 부족 시 사진만 빼고 저장 */
    return { ok:ok, item:e };
  }
  function walletUpdate(id, patch){
    var a = walletLoad();
    for(var i = 0; i < a.length; i++){
      if(a[i] && a[i].id === id){ a[i] = walletNorm(Object.assign({}, a[i], patch || {}, { id:id, createdAt:a[i].createdAt })); walletSave(a); return { ok:true, item:a[i] }; }
    }
    return { ok:false };
  }
  function walletRemove(id){
    var a = walletLoad(); var b = a.filter(function(x){ return x && x.id !== id; });
    if(b.length === a.length) return false;
    walletSave(b); return true;
  }

  /* =====================================================================
     3. CSS
     ===================================================================== */
  function hexA(hex, a){
    var h = hexOf(hex, '#000000');
    var r = parseInt(h.slice(1, 3), 16), g = parseInt(h.slice(3, 5), 16), b = parseInt(h.slice(5, 7), 16);
    return 'rgba(' + r + ',' + g + ',' + b + ',' + a + ')';
  }
  function injectCss(){
    try{
      if(el('v373CardCss')) return;
      var st = document.createElement('style'); st.id = 'v373CardCss';
      st.textContent =
        /* ---- 카드 ---- */
        '.v373Card{position:relative;box-sizing:border-box;width:100%;aspect-ratio:16/10;border-radius:16px;overflow:hidden;display:flex;border:0;font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif;color:var(--cfg,#fff);box-shadow:0 8px 22px rgba(0,0,0,.28);isolation:isolate}' +
        '.v373Card *{box-sizing:border-box}' +
        '.v373Card .v373CardPat{position:absolute;inset:0;pointer-events:none;z-index:0;opacity:.9}' +
        '.v373Card.v373pat-honeycomb .v373CardPat{background-image:radial-gradient(circle at 50% 50%,transparent 56%,var(--cacc) 57%,var(--cacc) 60%,transparent 61%);background-size:30px 30px;opacity:.16}' +
        '.v373Card.v373pat-dots .v373CardPat{background-image:radial-gradient(var(--cacc) 1.6px,transparent 1.8px);background-size:14px 14px;opacity:.24}' +
        '.v373Card.v373pat-stripes .v373CardPat{background-image:repeating-linear-gradient(135deg,var(--cacc) 0 2px,transparent 2px 14px);opacity:.18}' +
        '.v373Card.v373pat-waves .v373CardPat{background-image:repeating-radial-gradient(circle at 0 100%,transparent 0 16px,var(--cacc) 17px 18px,transparent 19px 34px);opacity:.2}' +
        '.v373Card.v373pat-leaves .v373CardPat{background-image:radial-gradient(ellipse at 20% 20%,var(--cacc) 0 2px,transparent 3px),radial-gradient(ellipse at 80% 70%,var(--cacc) 0 2px,transparent 3px);background-size:30px 30px;opacity:.22}' +
        '.v373Card.v373pat-grid .v373CardPat{background-image:linear-gradient(var(--cacc) 1px,transparent 1px),linear-gradient(90deg,var(--cacc) 1px,transparent 1px);background-size:22px 22px;opacity:.14}' +
        '.v373Card .v373CardIn{position:relative;z-index:1;flex:1;min-width:0;display:flex;flex-direction:column;justify-content:center;gap:3px;padding:14px 16px}' +
        '.v373Card.v373lay-center .v373CardIn{align-items:center;text-align:center}' +
        '.v373Card.v373lay-left .v373CardIn{align-items:flex-start;text-align:left}' +
        '.v373Card.v373lay-banner .v373CardIn{align-items:flex-start;text-align:left;padding-top:30px}' +
        '.v373Card.v373lay-banner .v373CardIco{position:absolute;right:12px;top:10px}' +
        '.v373Card.v373lay-minimal .v373CardIn{align-items:flex-start;text-align:left;padding:12px 14px}' +
        '.v373Card.v373lay-minimal .v373CardIco{font-size:18px;line-height:1}' +
        '.v373Card .v373CardIco{font-size:26px;line-height:1;filter:drop-shadow(0 2px 4px rgba(0,0,0,.35))}' +
        '.v373Card .v373CardName{font-size:20px;font-weight:900;letter-spacing:-.3px;line-height:1.15;max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;color:var(--ctxt,#fff)}' +
        '.v373Card.v373sty-bold .v373CardName{font-size:23px;letter-spacing:-.5px}' +
        '.v373Card.v373sty-classic .v373CardName{font-family:Georgia,"Times New Roman","Noto Serif KR",serif;letter-spacing:0}' +
        '.v373Card .v373CardSub{font-size:10.5px;font-weight:800;opacity:.92;max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
        '.v373Card .v373CardTag{font-size:10.5px;font-weight:600;opacity:.82;line-height:1.3;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}' +
        '.v373Card .v373CardCon{display:flex;flex-wrap:wrap;gap:3px 8px;margin-top:4px;font-size:10px;font-weight:700;opacity:.95}' +
        '.v373Card.v373lay-center .v373CardCon{justify-content:center}' +
        '.v373Card .v373CardCon span{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:100%}' +
        '.v373Card.v373bd-thin{box-shadow:inset 0 0 0 1.5px var(--cacc),0 8px 22px rgba(0,0,0,.28)}' +
        '.v373Card.v373bd-bold{box-shadow:inset 0 0 0 3px var(--cacc),0 8px 22px rgba(0,0,0,.28)}' +
        '.v373Card.v373bd-gold{box-shadow:inset 0 0 0 2px var(--cacc),inset 0 0 0 4px rgba(255,255,255,.16),0 8px 22px rgba(0,0,0,.28)}' +
        '.v373Card.v373bd-double{box-shadow:inset 0 0 0 1.5px var(--cacc),inset 0 0 0 5px transparent,inset 0 0 0 6.5px var(--cacc),0 8px 22px rgba(0,0,0,.28)}' +
        /* ---- 명함 탭 서브탭 ---- */
        '#v373CardTabs{display:flex;gap:6px;margin:2px 0 8px}' +
        '#v373CardTabs button{flex:1 1 0;min-width:0;min-height:36px;border-radius:12px;border:1.5px solid var(--v363-line2,#CFD3DB);background:var(--v363-surf,#fff);color:var(--v363-sub,#474E5C);font-family:inherit;font-size:12px;font-weight:900;cursor:pointer;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;-webkit-tap-highlight-color:transparent}' +
        '#v373CardTabs button.on{background:#FFD43B;border-color:#2B2110;color:#171200}' +
        'html[data-theme="dark"] #v373CardTabs button.on{border-color:#C9A300;color:#171200}' +
        '#v373MineSec{margin:2px 0 0}' +
        '#v373ThemeBar{margin:6px 0 8px}' +
        '#v373ThemeBar .v373tLab{display:block;margin:0 2px 5px;font-size:11px;font-weight:900;color:var(--v363-sub,#474E5C)}' +
        '#v373ThemeChips{display:flex;flex-wrap:wrap;gap:6px}' +
        '#v373ThemeChips button{min-height:30px;padding:4px 10px;border-radius:999px;border:1.5px solid var(--v363-line2,#CFD3DB);background:var(--v363-surf,#fff);color:var(--v363-text,#111318);font-family:inherit;font-size:11px;font-weight:900;cursor:pointer;white-space:nowrap;-webkit-tap-highlight-color:transparent}' +
        '#v373ThemeChips button.on{background:#FFD43B;border-color:#2B2110;color:#171200}' +
        '#v373ThemeChips button.v373tCustom{border-style:dashed}' +
        '#v373MinePrevWrap{margin:4px 0 10px}' +
        '#v373MinePrevWrap .v373tPrevLab{display:block;margin:0 2px 5px;font-size:10.5px;font-weight:800;color:var(--v363-mute,#6E7686)}' +
        '#v373MinePrevWrap .v373Card{max-width:300px;margin:0 auto}' +
        /* ---- 지갑 ---- */
        '#v373WalletSec{padding:2px 0 6px}' +
        '.v373wActions{display:flex;gap:6px;flex-wrap:wrap;margin:0 0 8px}' +
        '.v373wActions button{flex:1 1 auto;min-width:0;min-height:38px;padding:5px 10px;border-radius:12px;border:1.5px solid #2B2110;background:#FFD43B;color:#171200;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer;white-space:nowrap;-webkit-tap-highlight-color:transparent}' +
        '.v373wActions button.ghost{background:var(--v363-surf,#fff);border-color:var(--v363-line2,#CFD3DB);color:var(--v363-text,#111318)}' +
        '#v373WalletCount{margin:0 2px 6px;font-size:10.5px;font-weight:800;color:var(--v363-mute,#6E7686)}' +
        '#v373WalletList{display:flex;flex-direction:column;gap:8px}' +
        '.v373wItem{position:relative;display:flex;flex-direction:column;gap:4px;padding:6px;border-radius:16px;border:1.5px solid var(--v363-line,#E1E4EA);background:var(--v363-surf,#fff)}' +
        '.v373wItem .v373Card{aspect-ratio:16/9;border-radius:12px;box-shadow:none;cursor:pointer}' +
        '.v373wItem .v373wMeta{display:flex;align-items:center;gap:6px;justify-content:space-between;padding:0 2px}' +
        '.v373wItem .v373wMeta span{font-size:10px;font-weight:800;color:var(--v363-sub,#474E5C);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
        '.v373wItem .v373wDel{flex:none;min-height:28px;padding:3px 9px;border-radius:999px;border:1.5px solid var(--v363-line2,#CFD3DB);background:transparent;color:var(--v363-sub,#474E5C);font-family:inherit;font-size:10.5px;font-weight:900;cursor:pointer}' +
        '.v373wEmpty{padding:16px 10px;text-align:center;font-size:11.5px;font-weight:700;line-height:1.5;color:var(--v363-sub,#474E5C);border:1.5px dashed var(--v363-line2,#CFD3DB);border-radius:14px}' +
        /* ---- 모달 공통 ---- */
        '.v373Ov{position:fixed;inset:0;z-index:100060;display:flex;align-items:center;justify-content:center;padding:12px;box-sizing:border-box;background:rgba(8,10,14,.68);font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif}' +
        '.v373Ov[hidden]{display:none !important}' +
        '.v373Sheet{width:100%;max-width:430px;max-height:92dvh;display:flex;flex-direction:column;border-radius:22px;overflow:hidden;background:#16191F;color:#F2F4F8;box-shadow:0 18px 60px rgba(0,0,0,.5)}' +
        'html:not([data-theme="dark"]) .v373Sheet{background:#FFFFFF;color:#111318}' +
        '.v373Head{flex:none;display:flex;align-items:center;gap:8px;padding:12px 12px 8px}' +
        '.v373Back{flex:none;width:36px;height:36px;border-radius:50%;border:1.5px solid rgba(128,128,128,.42);background:transparent;color:inherit;font-family:inherit;font-size:16px;font-weight:900;line-height:1;display:inline-flex;align-items:center;justify-content:center;cursor:pointer;padding:0;-webkit-tap-highlight-color:transparent}' +
        '.v373Head h3{flex:1;min-width:0;margin:0;font-size:15px;font-weight:900;line-height:1.25;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '.v373X{flex:none;width:32px;height:32px;border-radius:50%;border:1px solid rgba(128,128,128,.42);background:transparent;color:inherit;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer;padding:0}' +
        '.v373Body{flex:1 1 auto;min-height:0;overflow-y:auto;-webkit-overflow-scrolling:touch;padding:2px 14px 12px;overscroll-behavior:contain}' +
        '.v373Foot{flex:none;display:flex;gap:7px;padding:8px 14px calc(12px + env(safe-area-inset-bottom,0px));border-top:1px solid rgba(128,128,128,.25)}' +
        '.v373Foot button{flex:1 1 0;min-width:0;min-height:44px;padding:6px 8px;border-radius:13px;border:1.5px solid rgba(128,128,128,.42);background:transparent;color:inherit;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '.v373Foot button.pri{background:#FFD43B;border-color:#2B2110;color:#171200}' +
        /* ---- 테마 에디터 ---- */
        '#v373TmLive{margin:2px 0 10px}' +
        '#v373TmLive .v373Card{max-width:300px;margin:0 auto}' +
        '.v373tmRow{margin:0 0 9px}' +
        '.v373tmRow>b{display:block;margin:0 0 4px;font-size:11px;font-weight:900;opacity:.86}' +
        '.v373tmChips{display:flex;flex-wrap:wrap;gap:5px}' +
        '.v373tmChips button{min-height:30px;padding:4px 9px;border-radius:999px;border:1.5px solid rgba(128,128,128,.42);background:transparent;color:inherit;font-family:inherit;font-size:11px;font-weight:900;cursor:pointer;white-space:nowrap}' +
        '.v373tmChips button.on{background:#FFD43B;border-color:#2B2110;color:#171200}' +
        '.v373tmColors{display:flex;gap:8px}' +
        '.v373tmColors label{flex:1 1 0;min-width:0;display:flex;flex-direction:column;gap:3px;font-size:10.5px;font-weight:900;opacity:.86}' +
        '.v373tmColors input[type=color]{width:100%;height:36px;padding:0;border-radius:10px;border:1.5px solid rgba(128,128,128,.42);background:transparent;cursor:pointer}' +
        '.v373tmName{width:100%;min-height:38px;padding:7px 10px;box-sizing:border-box;border-radius:11px;border:1.5px solid rgba(128,128,128,.42);background:transparent;color:inherit;font-family:inherit;font-size:12.5px;font-weight:700}' +
        /* ---- OCR 폼 ---- */
        '#v373OcrImg{display:block;width:100%;max-height:150px;object-fit:contain;border-radius:12px;background:rgba(128,128,128,.16);margin:0 0 6px}' +
        '#v373OcrImg[hidden]{display:none !important}' +
        '#v373OcrStat{margin:0 2px 8px;font-size:11.5px;font-weight:800;line-height:1.4;opacity:.9}' +
        '#v373OcrForm .v373f{display:flex;flex-direction:column;gap:3px;margin:0 0 7px}' +
        '#v373OcrForm .v373f label{font-size:10.5px;font-weight:900;opacity:.82}' +
        '#v373OcrForm .v373f input,#v373OcrForm .v373f select{width:100%;min-height:38px;padding:7px 10px;box-sizing:border-box;border-radius:11px;border:1.5px solid rgba(128,128,128,.42);background:rgba(128,128,128,.08);color:inherit;font-family:inherit;font-size:12.5px;font-weight:700}' +
        '#v373OcrForm .v373f2{display:flex;gap:6px}#v373OcrForm .v373f2 .v373f{flex:1 1 0;min-width:0}' +
        '#v373OcrPrev{margin:8px 0 4px}#v373OcrPrev .v373Card{max-width:290px;margin:0 auto}' +
        /* ---- 슬라이드 다운 수신 ---- */
        '#v373Slide{position:fixed;inset:0;z-index:100070;display:flex;flex-direction:column;align-items:center;justify-content:flex-start;padding:26px 14px 16px;box-sizing:border-box;background:rgba(6,8,12,.78);font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif;color:#F2F4F8}' +
        '#v373Slide[hidden]{display:none !important}' +
        '#v373Slide .v373SlHead{flex:none;text-align:center;margin:0 0 12px;opacity:0;animation:v373Fade .3s ease .12s forwards}' +
        '#v373Slide .v373SlHead b{display:block;font-size:16px;font-weight:900}' +
        '#v373Slide .v373SlHead span{display:block;margin-top:3px;font-size:11px;font-weight:700;opacity:.75}' +
        '#v373SlideCard{flex:none;width:100%;max-width:320px;transform:translateY(-130%) scale(.92);opacity:.4}' +
        '#v373SlideCard.go{animation:v373Drop .82s cubic-bezier(.2,1.3,.32,1) both}' +
        '#v373Slide .v373SlInfo{flex:none;width:100%;max-width:320px;margin:8px 0 0;text-align:center;font-size:11px;font-weight:800;opacity:0;animation:v373Fade .3s ease .4s forwards}' +
        '#v373SlideBtns{flex:none;width:100%;max-width:320px;display:flex;flex-direction:column;gap:8px;margin:14px 0 0;opacity:0;animation:v373Fade .3s ease .5s forwards}' +
        '#v373SlideBtns button{width:100%;min-height:48px;padding:8px 12px;border-radius:15px;border:1.5px solid rgba(255,255,255,.3);background:#222733;color:#F2F4F8;font-family:inherit;font-size:14px;font-weight:900;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        '#v373SlideBtns button.pri{background:#FFD43B;border-color:#2B2110;color:#171200}' +
        '#v373SlideBtns button:disabled{opacity:.55}' +
        '@keyframes v373Drop{0%{transform:translateY(-130%) scale(.92);opacity:.3}55%{transform:translateY(22px) scale(1.02);opacity:1}72%{transform:translateY(-10px) scale(.995)}86%{transform:translateY(5px) scale(1.003)}100%{transform:translateY(0) scale(1);opacity:1}}' +
        '@keyframes v373Fade{to{opacity:1}}' +
        '@media (prefers-reduced-motion:reduce){#v373SlideCard.go{animation:none;transform:none;opacity:1}#v373Slide .v373SlHead,#v373Slide .v373SlInfo,#v373SlideBtns{animation:none;opacity:1}}' +
        /* ---- 지갑 상세 ---- */
        '#v373WdCard{margin:2px 0 8px}#v373WdCard .v373Card{max-width:320px;margin:0 auto}' +
        '#v373WdRows{margin:0 0 8px}' +
        '#v373WdRows .v373wdRow{display:flex;gap:8px;padding:6px 2px;border-bottom:1px solid rgba(128,128,128,.2);font-size:12px;font-weight:700}' +
        '#v373WdRows .v373wdRow i{flex:0 0 72px;font-style:normal;font-weight:900;opacity:.6;font-size:11px}' +
        '#v373WdRows .v373wdRow span{flex:1;min-width:0;word-break:break-word}' +
        '.v373WdActs{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 8px}' +
        '.v373WdActs button,.v373WdActs a{flex:1 1 30%;min-width:0;min-height:40px;display:inline-flex;align-items:center;justify-content:center;padding:5px 8px;border-radius:12px;border:1.5px solid rgba(128,128,128,.42);background:transparent;color:inherit;font-family:inherit;font-size:11.5px;font-weight:900;text-decoration:none;cursor:pointer;white-space:nowrap}' +
        '.v373WdActs button.del{color:#FF7066;border-color:rgba(255,112,102,.5)}' +
        '#v373WdPhoto{max-width:100%;border-radius:12px;margin:4px 0 6px}' +
        '#v373WdPhoto[hidden]{display:none !important}' +
        /* ---- BeeChat + 시트 추가 버튼 · 사진 위 1탭 저장 · AI 렌즈 바 ---- */
        '.v373ChatCardBtn{display:flex!important;flex-direction:column!important;align-items:flex-start!important;gap:2px!important}' +
        '.v373ImgSave{display:block;margin:4px 0 0;min-height:32px;padding:4px 10px;border-radius:999px;border:1.5px solid #2B2110;background:#FFD43B;color:#171200;font-family:inherit;font-size:11px;font-weight:900;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
        '#v373LensBar{position:fixed;left:10px;right:10px;z-index:99960;display:flex;align-items:center;gap:8px;padding:9px 10px;border-radius:16px;background:#1D212A;color:#F2F4F8;border:1.5px solid #FFD43B;box-shadow:0 8px 24px rgba(0,0,0,.45);font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif;font-size:12px;font-weight:800;line-height:1.35}' +
        '#v373LensBar[hidden]{display:none !important}' +
        '#v373LensBar span{flex:1;min-width:0}' +
        '#v373LensBar button{flex:none;min-height:34px;padding:5px 11px;border-radius:999px;border:1.5px solid #2B2110;background:#FFD43B;color:#171200;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer;white-space:nowrap}' +
        '#v373LensBar button.ghost{background:transparent;border-color:#5B6472;color:#D5DBE6}';
      (document.head || document.documentElement).appendChild(st);
    }catch(e){}
  }

  /* =====================================================================
     4. 카드 DOM 렌더
     ===================================================================== */
  function cardHtml(data, opts){
    opts = opts || {};
    var d = (data && typeof data === 'object') ? data : {};
    var th = sanitize(d.theme);
    var bgCss = '';
    try{ if(window.jb376Themes && typeof window.jb376Themes.cardBg === 'function') bgCss = String(window.jb376Themes.cardBg(th) || ''); }catch(eBg){}
    if(!bgCss) bgCss = th.gradient
      ? 'radial-gradient(circle at 86% 6%,' + hexA(th.accent, .36) + ' 0%,rgba(0,0,0,0) 56%),linear-gradient(150deg,' + th.bg + ' 0%,' + th.bg + ' 58%,' + hexA(th.accent, .22) + ' 100%)'
      : th.bg;
    var name = String(d.name || '').trim() || String(d.company || '').trim() || String(th.name || 'CARD');
    var subParts = [];
    if(d.company && d.company !== name) subParts.push(String(d.company));
    if(d.title) subParts.push(String(d.title));
    if(!d.company && !d.title && d.country) subParts.push(String(d.country).toUpperCase());
    var sub = subParts.join(' · ');
    var tag = String(d.tagline || '').trim();
    var city = String(d.city || d.address || '').trim();
    /* v375: 글씨 블록 목록 — 아이콘·이모지 없이 타이포그래피만 쓴다 */
    var blocks = [];
    function addB(id, cls, text){ if(text) blocks.push({ id:id, cls:cls, text:String(text) }); }
    addB('n', 'v373CardName', name);
    addB('s', 'v373CardSub', sub);
    addB('t', 'v373CardTag', tag);
    addB('c', 'v375CardCity', city);
    var seenC = {};
    function addC(id, label, val){
      val = String(val == null ? '' : val).trim(); if(!val) return;
      var k = id + '|' + val; if(seenC[k]) return; seenC[k] = 1;
      addB(id, 'v375CardCon', label ? (label + ' ' + val) : val);
    }
    if(d.phone) addC('ph', '', d.phone);
    if(d.email) addC('em', '', d.email);
    if(d.handle) addC('ha', '', '@' + String(d.handle).replace(/^@/, ''));
    if(d.kakao) addC('kk', 'KakaoTalk', d.kakao);
    if(d.kk) addC('kk', 'KakaoTalk', d.kk);
    if(d.wechat) addC('wc', 'WeChat', d.wechat);
    if(d.wc) addC('wc', 'WeChat', d.wc);
    if(d.whatsapp) addC('wa', 'WhatsApp', d.whatsapp);
    if(d.wa) addC('wa', 'WhatsApp', d.wa);
    if(d.line) addC('ln', 'LINE', d.line);
    if(d.zalo) addC('zl', 'Zalo', d.zalo);
    if(!blocks.length || blocks.length <= 4 && d.website && !d.phone) addC('wb', '', d.website);
    /* v358 내 명함 — contacts 배열 [{type,value}] (짧은 키: ph·em·kk·wc·wa·ha·ln·zl) */
    if(Array.isArray(d.contacts)){
      for(var i = 0; i < d.contacts.length && blocks.length < 9; i++){
        var c = d.contacts[i] || {}; if(!c.value) continue;
        var ty = String(c.type || '').toLowerCase();
        if(ty === 'phone' || ty === 'tel') addC('ph', '', c.value);
        else if(ty === 'email') addC('em', '', c.value);
        else if(ty === 'kakao' || ty === 'kk') addC('kk', 'KakaoTalk', c.value);
        else if(ty === 'wechat' || ty === 'wc') addC('wc', 'WeChat', c.value);
        else if(ty === 'whatsapp' || ty === 'wa') addC('wa', 'WhatsApp', c.value);
        else if(ty === 'insta' || ty === 'instagram' || ty === 'handle') addC('ha', '', '@' + String(c.value).replace(/^@/, ''));
        else if(ty === 'line' || ty === 'ln') addC('ln', 'LINE', c.value);
        else if(ty === 'zalo' || ty === 'zl') addC('zl', 'Zalo', c.value);
        else addC('wb', '', c.value);
      }
    }
    /* v375: 위치(pos)·스타일(sty) — 있으면 개별 블록에 인라인 적용 · v376: 자유 글씨 블록(blocks) · 미니 QR(qr) */
    var hasPos = !!(th.pos && typeof th.pos === 'object' && Object.keys(th.pos).length) || !!(th.blocks && th.blocks.length);
    var hb = '';
    for(var b = 0; b < blocks.length; b++){
      var bl = blocks[b]; var st = (th.sty && th.sty[bl.id]) || null; var po = (th.pos && th.pos[bl.id]) || null;
      var stl = '';
      if(st){
        if(st.s) stl += 'font-size:' + (Math.round((V375_BASE[bl.id] || 11) * Number(st.s) / 100) * 10) / 10 + 'px;';
        if(st.f && V375_FF[st.f]) stl += 'font-family:' + V375_FF[st.f] + ';';
        if(st.c) stl += 'color:' + st.c + ';';
      }
      if(po){ stl += 'position:absolute;left:' + po[0] + '%;top:' + po[1] + '%;transform:translate(-50%,-50%);white-space:nowrap;max-width:88%;'; }
      hb += '<span class="v375Blk ' + bl.cls + (po ? ' v375Pos' : '') + '" data-v375-blk="' + bl.id + '"' + (stl ? ' style="' + stl + '"' : '') + '>' + esc(bl.text) + '</span>';
    }
    /* v376 ③ 자유 글씨 블록 — blocks:[{t,x,y,sz?,f?,c?}] (드래그 이동 · 스타일 툴바 동일) */
    if(th.blocks && th.blocks.length){
      for(var fi = 0; fi < th.blocks.length; fi++){
        var fb0 = th.blocks[fi]; if(!fb0 || !fb0.t) continue;
        var fstl = 'font-size:' + (Math.round(12 * (Number(fb0.sz) || 100) / 100) * 10) / 10 + 'px;';
        if(fb0.f && V375_FF[fb0.f]) fstl += 'font-family:' + V375_FF[fb0.f] + ';';
        if(fb0.c) fstl += 'color:' + fb0.c + ';';
        var ftx = (fb0.x <= 22) ? '0%' : (fb0.x >= 78 ? '-100%' : '-50%');
        fstl += 'position:absolute;left:' + fb0.x + '%;top:' + fb0.y + '%;transform:translate(' + ftx + ',-50%);white-space:nowrap;max-width:88%;z-index:2;';
        hb += '<span class="v375Blk v375Pos v376FreeBlk" data-v375-blk="f' + fi + '" data-v376-free="' + fi + '" style="' + fstl + '">' + esc(fb0.t) + '</span>';
      }
    }
    /* v376 ⑤ 미니 QR — 내 BeeChat @ID·초대 링크 (기본 우하단 · 드래그 이동 q:[x,y]%) */
    if(th.qr){
      var qhtml = '';
      try{ if(window.jb376Themes && typeof window.jb376Themes.qrSvg === 'function') qhtml = window.jb376Themes.qrSvg(window.jb376Themes.qrPayload(), '#111827'); }catch(eQ){}
      if(qhtml){
        var qp = (th.q && th.q.length === 2) ? th.q : [84, 78];
        hb += '<span class="v376QrBox" data-v376-qr="1" style="position:absolute;left:' + qp[0] + '%;top:' + qp[1] + '%;transform:translate(-50%,-50%);width:20%;aspect-ratio:1/1;background:#fff;border-radius:6px;padding:5%;z-index:4;box-shadow:0 2px 8px rgba(0,0,0,.35);display:flex;align-items:center;justify-content:center" aria-label="QR">' + qhtml + '</span>';
      }
    }
    var h = '<div class="v373Card v373pat-' + th.pattern + ' v373lay-' + th.layout + ' v373sty-' + th.style + ' v373bd-' + th.border + (hasPos ? ' v375HasPos' : '') + '"' +
      ' style="--cbg:' + th.bg + ';--cfg:' + th.fg + ';--cacc:' + th.accent + ';--ctxt:' + th.textColor + ';background:' + bgCss + '"' +
      (opts.attr || '') + ' data-v373-theme="' + esc(th.name) + '" data-v373-key="' + esc(th.palette) + '" data-v375-card="1">' +
      '<i class="v373CardPat" aria-hidden="true"></i>' +
      '<div class="v373CardIn v375CardIn">' + hb + '</div></div>';
    return h;
  }

  /* =====================================================================
     5. ▦ QR → [명함] 탭: [내 명함] / [명함 지갑] 서브탭 + 테마 바 + 미리보기
     ===================================================================== */
  var SUB = 'mine';
  function myCardData(){
    var c = { name:'', tagline:'', city:'', country:'KR', contacts:[] };
    try{ if(window.jb358Card && typeof window.jb358Card.load === 'function'){ c = window.jb358Card.load() || c; } }catch(e){}
    var pcs = [];
    try{ if(window.jb358Card && typeof window.jb358Card.publicContacts === 'function') pcs = window.jb358Card.publicContacts(c) || []; }catch(e1){}
    return { name:c.name || 'JUNE', tagline:c.tagline || '', country:c.country || 'KR', city:c.city || '', contacts:pcs, theme:myTheme() };
  }
  function paintMinePreview(){
    try{
      var wrap = el('v373MinePrev');
      if(!wrap) return false;
      var d = myCardData();
      wrap.innerHTML = cardHtml(d, { attr:' data-v373-myprev="1"' });
      return true;
    }catch(e){ return false; }
  }
  function paintThemeChips(){
    try{
      var box = el('v373ThemeChips'); if(!box) return;
      if(!box.__v373built){
        box.__v373built = true;
        var h = '';
        for(var i = 0; i < PRESETS.length; i++){
          var p = PRESETS[i];
          h += '<button type="button" data-v373-preset="' + esc(p.key) + '">' + esc(p.theme.icon) + ' ' + esc(L(T[p.nameK])) + '</button>';
        }
        h += '<button type="button" class="v373tCustom" data-v373-preset="__custom">' + esc(t('themeCustom')) + '</button>';
        box.innerHTML = h;
        box.addEventListener('click', function(ev){
          try{
            var b = ev && ev.target && ev.target.closest ? ev.target.closest('[data-v373-preset]') : null;
            if(!b) return;
            ev.preventDefault(); ev.stopPropagation();
            var k = b.getAttribute('data-v373-preset');
            if(k === '__custom'){ openThemeEditor(); return; }
            var p = presetByKey(k); if(!p) return;
            var th = sanitize(p.theme); th.name = L(T[p.nameK]).slice(0, 40);
            setMyTheme(th, p.key);
            paintThemeChips();
            toast(t('themeApplied'));
          }catch(e){}
        }, false);
      }
      var cur = myIndustry();
      var bs = box.querySelectorAll('[data-v373-preset]');
      for(var j = 0; j < bs.length; j++){
        var k2 = bs[j].getAttribute('data-v373-preset');
        try{ if(k2 === cur) bs[j].classList.add('on'); else bs[j].classList.remove('on'); }catch(e2){}
      }
    }catch(e){}
  }
  function decorateCardPane(){
    try{
      var pane = el('v363PaneCard'); if(!pane) return false;
      if(!el('v373CardTabs')){
        var tabs = document.createElement('div'); tabs.id = 'v373CardTabs'; tabs.setAttribute('role', 'tablist');
        tabs.innerHTML = '<button type="button" id="v373TabMine" role="tab" data-v373-sub="mine">' + esc(t('tabMine')) + '</button>' +
          '<button type="button" id="v373TabWallet" role="tab" data-v373-sub="wallet">' + esc(t('tabWallet')) + '</button>';
        pane.insertBefore(tabs, pane.firstChild);
        tabs.addEventListener('click', function(ev){
          try{
            var b = ev && ev.target && ev.target.closest ? ev.target.closest('[data-v373-sub]') : null;
            if(!b) return;
            ev.preventDefault(); ev.stopPropagation();
            setSub(b.getAttribute('data-v373-sub'));
          }catch(e){}
        }, false);
        /* 내 명함 섹션: 테마 바 + 미리보기 (기존 #v363CardEdit 아래에 붙인다) */
        var mine = document.createElement('div'); mine.id = 'v373MineSec';
        mine.innerHTML = '<div id="v373ThemeBar"><span class="v373tLab">' + esc(t('themeBar')) + '</span><div id="v373ThemeChips"></div></div>' +
          '<div id="v373MinePrevWrap"><span class="v373tPrevLab">' + esc(t('previewLive')) + '</span><div id="v373MinePrev"></div></div>';
        var editBtn = el('v363CardEdit');
        if(editBtn && editBtn.parentNode === pane) pane.insertBefore(mine, editBtn.nextSibling); else pane.appendChild(mine);
        var wal = document.createElement('div'); wal.id = 'v373WalletSec'; wal.hidden = true;
        wal.innerHTML = '<div class="v373wActions" id="v373wActions"></div><p id="v373WalletCount"></p><div id="v373WalletList"></div>';
        pane.appendChild(wal);
        bindWalletActions();
      }
      /* 버튼 문구 현행화(언어 변경 대응) */
      var tm = el('v373TabMine'), tw = el('v373TabWallet');
      if(tm && tm.textContent !== t('tabMine')) tm.textContent = t('tabMine');
      if(tw && tw.textContent !== t('tabWallet')) tw.textContent = t('tabWallet');
      var lab = pane.querySelector('#v373ThemeBar .v373tLab'); if(lab && lab.textContent !== t('themeBar')) lab.textContent = t('themeBar');
      var pl = pane.querySelector('#v373MinePrevWrap .v373tPrevLab'); if(pl && pl.textContent !== t('previewLive')) pl.textContent = t('previewLive');
      paintThemeChips();
      applySub();
      return true;
    }catch(e){ return false; }
  }
  function setSub(s){
    SUB = (s === 'wallet') ? 'wallet' : 'mine';
    applySub();
    if(SUB === 'wallet') paintWallet();
    return SUB;
  }
  function applySub(){
    try{
      var pane = el('v363PaneCard'); if(!pane) return;
      var isWallet = SUB === 'wallet';
      var tm = el('v373TabMine'), tw = el('v373TabWallet');
      if(tm){ tm.className = isWallet ? '' : 'on'; tm.setAttribute('aria-selected', isWallet ? 'false' : 'true'); }
      if(tw){ tw.className = isWallet ? 'on' : ''; tw.setAttribute('aria-selected', isWallet ? 'true' : 'false'); }
      var host = el('v363CardHost'), edit = el('v363CardEdit'), mine = el('v373MineSec'), wal = el('v373WalletSec');
      if(host) host.hidden = isWallet || !!(pane.classList && pane.classList.contains('v374GenMode'));   /* v379: 새 명함 생성기 모드에선 상단 카드 숨김 유지 */
      if(edit) edit.hidden = isWallet;
      if(mine) mine.hidden = isWallet;
      if(wal) wal.hidden = !isWallet;
      if(!isWallet) paintMinePreview();
      pane.setAttribute('data-v373-sub', SUB);
    }catch(e){}
  }
  function bindWalletActions(){
    try{
      var box = el('v373wActions'); if(!box) return;
      box.innerHTML =
        '<button type="button" id="v373AddPaper" style="flex:1 1 100%">' + esc(t('addPaper')) + '</button>' +
        '<button type="button" class="ghost" id="v373AddCam">' + esc(t('takePhoto')) + '</button>' +
        '<button type="button" class="ghost" id="v373AddGal">' + esc(t('pickGallery')) + '</button>';
      el('v373AddPaper').addEventListener('click', function(ev){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){} pickPhoto('gallery'); }, false);
      el('v373AddCam').addEventListener('click', function(ev){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){} pickPhoto('camera'); }, false);
      el('v373AddGal').addEventListener('click', function(ev){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){} pickPhoto('gallery'); }, false);
      var list = el('v373WalletList');
      if(list && !list.__v373bind){
        list.__v373bind = true;
        list.addEventListener('click', function(ev){
          try{
            var del = ev && ev.target && ev.target.closest ? ev.target.closest('[data-v373-wdel]') : null;
            if(del){ ev.preventDefault(); ev.stopPropagation(); var id = del.getAttribute('data-v373-wdel'); walletRemove(id); paintWallet(); toast(t('walletDeleted')); return; }
            var card = ev && ev.target && ev.target.closest ? ev.target.closest('[data-v373-wopen]') : null;
            if(card){ ev.preventDefault(); ev.stopPropagation(); openWalletDetail(card.getAttribute('data-v373-wopen')); return; }
          }catch(e){}
        }, false);
      }
    }catch(e){}
  }
  function paintWallet(){
    try{
      var list = el('v373WalletList'); if(!list) return false;
      var a = walletList();
      var cnt = el('v373WalletCount'); if(cnt) cnt.textContent = t('walletCount', { n: a.length });
      if(!a.length){ list.innerHTML = '<div class="v373wEmpty">' + esc(t('walletEmpty')) + '</div>'; return true; }
      var h = '';
      for(var i = 0; i < a.length; i++){
        var e = a[i];
        var nm = e.company ? (e.name ? e.name + ' · ' + e.company : e.company) : (e.name || t('industryOther'));
        h += '<div class="v373wItem" data-v373-witem="' + esc(e.id) + '">' +
          cardHtml(e, { attr:' data-v373-wopen="' + esc(e.id) + '" role="button" tabindex="0"' }) +
          '<div class="v373wMeta"><span>' + esc(nm) + '</span><button type="button" class="v373wDel" data-v373-wdel="' + esc(e.id) + '">' + esc(t('dDelete')) + '</button></div>' +
          '</div>';
      }
      list.innerHTML = h;
      return true;
    }catch(e){ return false; }
  }

  /* =====================================================================
     6. 테마 에디터 (실시간 미리보기)
     ===================================================================== */
  var TM = null;
  function ensureThemeModal(){
    var m = el('v373ThemeModal'); if(m) return m;
    injectCss();
    m = document.createElement('div'); m.id = 'v373ThemeModal'; m.className = 'v373Ov'; m.hidden = true;
    m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'true');
    function chips(id, arr){ var h = ''; for(var i = 0; i < arr.length; i++) h += '<button type="button" data-v373-k="' + id + '" data-v373-v="' + esc(arr[i][0]) + '">' + esc(arr[i][1]) + '</button>'; return '<div class="v373tmChips" id="' + id + '">' + h + '</div>'; }
    var patArr = PATTERNS.map(function(p){ return [p, L(T['pat' + p.charAt(0).toUpperCase() + p.slice(1)])]; });
    var layArr = LAYOUTS.map(function(p){ return [p, L(T['lay' + p.charAt(0).toUpperCase() + p.slice(1)])]; });
    var styArr = STYLES.map(function(p){ return [p, L(T['sty' + p.charAt(0).toUpperCase() + p.slice(1)])]; });
    var bdArr = BORDERS.map(function(p){ return [p, L(T['bd' + p.charAt(0).toUpperCase() + p.slice(1)])]; });
    var icoArr = ICONS.map(function(p){ return [p, p]; });
    m.innerHTML = '<div class="v373Sheet">' +
      '<div class="v373Head"><button type="button" class="v373Back" id="v373TmBack" aria-label="' + esc(t('back')) + '">←</button><h3>' + esc(t('themeTitle')) + '</h3><button type="button" class="v373X" id="v373TmX" aria-label="' + esc(t('close')) + '">✕</button></div>' +
      '<div class="v373Body">' +
        '<div id="v373TmLive"></div>' +
        '<div class="v373tmRow"><b>' + esc(t('themeBar')) + '</b>' + chips('v373TmPresets', PRESETS.map(function(p){ return [p.key, p.theme.icon + ' ' + L(T[p.nameK])]; })) + '</div>' +
        '<div class="v373tmRow"><b>' + esc(t('tBg')) + ' · ' + esc(t('tFg')) + ' · ' + esc(t('tAccent')) + '</b><div class="v373tmColors">' +
          '<label>' + esc(t('tBg')) + '<input type="color" id="v373TmBg"></label>' +
          '<label>' + esc(t('tFg')) + '<input type="color" id="v373TmFg"></label>' +
          '<label>' + esc(t('tAccent')) + '<input type="color" id="v373TmAcc"></label>' +
        '</div></div>' +
        '<div class="v373tmRow"><b>' + esc(t('tPattern')) + '</b>' + chips('v373TmPattern', patArr) + '</div>' +
        '<div class="v373tmRow"><b>' + esc(t('tIcon')) + '</b>' + chips('v373TmIcon', icoArr) + '</div>' +
        '<div class="v373tmRow"><b>' + esc(t('tLayout')) + '</b>' + chips('v373TmLayout', layArr) + '</div>' +
        '<div class="v373tmRow"><b>' + esc(t('tStyle')) + '</b>' + chips('v373TmStyle', styArr) + '</div>' +
        '<div class="v373tmRow"><b>' + esc(t('tBorder')) + '</b>' + chips('v373TmBorder', bdArr) + '</div>' +
        '<div class="v373tmRow"><b>' + esc(t('tGradient')) + '</b><div class="v373tmChips" id="v373TmGradient"><button type="button" data-v373-k="gradient" data-v373-v="1">ON</button><button type="button" data-v373-k="gradient" data-v373-v="0">OFF</button></div></div>' +
        '<div class="v373tmRow"><b>' + esc(t('tName')) + '</b><input class="v373tmName" id="v373TmName" maxlength="40" autocomplete="off"></div>' +
      '</div>' +
      '<div class="v373Foot"><button type="button" class="pri" id="v373TmApply">' + esc(t('apply')) + '</button><button type="button" id="v373TmClose">' + esc(t('close')) + '</button></div>' +
    '</div>';
    (document.body || document.documentElement).appendChild(m);
    m.addEventListener('click', function(ev){ if(ev && ev.target === m) closeThemeEditor(); });
    el('v373TmBack').addEventListener('click', function(ev){ try{ ev.preventDefault(); }catch(e0){} closeThemeEditor(); });
    el('v373TmX').addEventListener('click', function(ev){ try{ ev.preventDefault(); }catch(e0){} closeThemeEditor(); });
    el('v373TmClose').addEventListener('click', function(ev){ try{ ev.preventDefault(); }catch(e0){} closeThemeEditor(); });
    el('v373TmApply').addEventListener('click', function(ev){ try{ ev.preventDefault(); }catch(e0){} applyThemeDraft(); });
    m.addEventListener('click', function(ev){
      try{
        var b = ev && ev.target && ev.target.closest ? ev.target.closest('[data-v373-k]') : null;
        if(!b) return;
        ev.preventDefault();
        var k = b.getAttribute('data-v373-k'), v = b.getAttribute('data-v373-v');
        if(!TM) return;
        if(k === 'gradient') TM.gradient = (v === '1');
        else if(k === 'v373TmPresets'){ var p = presetByKey(v); if(p){ var th = sanitize(p.theme); th.name = L(T[p.nameK]).slice(0, 40); TM = th; TM.__key = p.key; } }
        else { var tk = (String(k).indexOf('v373Tm') === 0) ? String(k).slice(6).toLowerCase() : String(k); if(tk === 'style' || tk === 'border'){ if(['classic','modern','bold'].indexOf(v) >= 0) TM.style = v; else if(tk === 'border') TM.border = v; } else TM[tk] = v; }
        paintThemeEditor();
      }catch(e){}
    });
    var colors = [['v373TmBg', 'bg'], ['v373TmFg', 'fg'], ['v373TmAcc', 'accent']];
    for(var i = 0; i < colors.length; i++){
      (function(id, key){
        var n = el(id); if(n) n.addEventListener('input', function(){ if(TM){ TM[key] = hexOf(n.value, TM[key]); if(key === 'fg') TM.textColor = TM.fg; paintThemeEditorLiveOnly(); } });
      })(colors[i][0], colors[i][1]);
    }
    var nm = el('v373TmName'); if(nm) nm.addEventListener('input', function(){ if(TM){ TM.name = nm.value.slice(0, 40); paintThemeEditorLiveOnly(); } });
    return m;
  }
  function themeEditorData(){
    var d = myCardData(); d.theme = TM || myTheme(); return d;
  }
  function paintThemeEditorLiveOnly(){
    try{ var live = el('v373TmLive'); if(live) live.innerHTML = cardHtml(themeEditorData()); }catch(e){}
  }
  function paintThemeEditor(){
    if(!TM) return;
    var m = el('v373ThemeModal'); if(!m || m.hidden) return;
    paintThemeEditorLiveOnly();
    var bg = el('v373TmBg'), fg = el('v373TmFg'), acc = el('v373TmAcc');
    if(bg) bg.value = hexOf(TM.bg, '#141519');
    if(fg) fg.value = hexOf(TM.fg, '#f2d98f');
    if(acc) acc.value = hexOf(TM.accent, '#ffc62e');
    var nm = el('v373TmName'); if(nm && document.activeElement !== nm) nm.value = TM.name || '';
    var groups = { v373TmPattern:TM.pattern, v373TmIcon:TM.icon, v373TmLayout:TM.layout, v373TmStyle:TM.style, v373TmBorder:TM.border };
    for(var id in groups){
      if(!Object.prototype.hasOwnProperty.call(groups, id)) continue;
      var bs = m.querySelectorAll('#' + id + ' button');
      for(var i = 0; i < bs.length; i++){ try{ if(bs[i].getAttribute('data-v373-v') === groups[id]) bs[i].classList.add('on'); else bs[i].classList.remove('on'); }catch(e){} }
    }
    var gb = m.querySelectorAll('#v373TmGradient button');
    for(var j = 0; j < gb.length; j++){ try{ if((gb[j].getAttribute('data-v373-v') === '1') === !!TM.gradient) gb[j].classList.add('on'); else gb[j].classList.remove('on'); }catch(e2){} }
    var pb = m.querySelectorAll('#v373TmPresets button');
    for(var k = 0; k < pb.length; k++){ try{ if(pb[k].getAttribute('data-v373-v') === TM.__key) pb[k].classList.add('on'); else pb[k].classList.remove('on'); }catch(e3){} }
  }
  function openThemeEditor(){
    try{
      injectCss();
      var cur = myTheme(); cur.__key = myIndustry();
      TM = cur;
      var m = ensureThemeModal(); m.hidden = false;
      paintThemeEditor();
      return true;
    }catch(e){ return false; }
  }
  function closeThemeEditor(){
    var m = el('v373ThemeModal'); if(m) m.hidden = true;
    return true;
  }
  function applyThemeDraft(){
    if(!TM) return false;
    var n = sanitize(TM);
    setMyTheme(n, TM.__key || myIndustry());
    toast(t('themeApplied'));
    closeThemeEditor();
    return true;
  }

  /* =====================================================================
     7. 종이 명함 OCR (AI 비전 · 워커 무료 프록시 우선 → 실패 시 수동 폼)
     ===================================================================== */
  var OCR = { busy:false, photo:'', thumb:'', data:null };
  var OCR_PROMPT = 'You are reading a photo of a paper business card. Return ONLY one compact JSON object (no markdown, no explanation) with these string keys: company, name, title, industry, phone, address, email, kakao, line, whatsapp, zalo, website, tagline. Use "" when not visible. industry must be one English keyword: massage, restaurant, hotel, tour, cafe, business, travel, shop, clinic, bar, guide, other.';
  function ocrParse(raw){
    var s = String(raw == null ? '' : raw).replace(/```json/gi, '```').replace(/```/g, ' ');
    var a = s.indexOf('{'), b = s.lastIndexOf('}');
    if(a < 0 || b <= a) return null;
    var j = null; try{ j = JSON.parse(s.slice(a, b + 1)); }catch(e){ return null; }
    if(!j || typeof j !== 'object') return null;
    function f(k){ return cut(String(j[k] == null ? '' : j[k]).replace(/^["'\s]+|["'\s]+$/g, ''), 120); }
    var ind = f('industry').toLowerCase();
    var p = presetFor(ind);
    var theme = sanitize(p.theme);
    return { company:f('company'), name:f('name'), title:f('title'), industry:(p && p.key) || 'business', phone:f('phone'), address:f('address'),
      email:f('email'), kakao:f('kakao'), line:f('line'), whatsapp:f('whatsapp'), zalo:f('zalo'), website:f('website'), tagline:f('tagline'), theme:theme };
  }
  function readFileAsDataUrl(file, cb){
    try{
      var fr = new FileReader();
      fr.onload = function(){ cb(String(fr.result || '')); };
      fr.onerror = function(){ cb(''); };
      fr.readAsDataURL(file);
    }catch(e){ cb(''); }
  }
  function shrinkImage(dataUrl, maxW, q, cb){
    try{
      if(!/^data:image\//i.test(dataUrl)){ cb(dataUrl); return; }
      var img = new Image();
      img.onload = function(){
        try{
          var w = img.naturalWidth || img.width || maxW, h = img.naturalHeight || img.height || maxW;
          var sc = Math.min(1, maxW / Math.max(w, 1));
          var cw = Math.max(1, Math.round(w * sc)), ch = Math.max(1, Math.round(h * sc));
          var cv = document.createElement('canvas'); cv.width = cw; cv.height = ch;
          var ctx = cv.getContext('2d'); ctx.drawImage(img, 0, 0, cw, ch);
          cb(cv.toDataURL('image/jpeg', q || 0.72));
        }catch(e){ cb(dataUrl); }
      };
      img.onerror = function(){ cb(dataUrl); };
      img.src = dataUrl;
    }catch(e){ cb(dataUrl); }
  }
  function pickPhoto(mode){
    try{
      var inp = document.createElement('input');
      inp.type = 'file'; inp.accept = 'image/*';
      if(mode === 'camera') inp.setAttribute('capture', 'environment');
      inp.style.position = 'fixed'; inp.style.left = '-9999px';
      inp.addEventListener('change', function(){
        var f = inp.files && inp.files[0]; if(!f) return;
        readFileAsDataUrl(f, function(url){ try{ if(inp.parentNode) inp.parentNode.removeChild(inp); }catch(e){} if(url) startOcr(url, mode); });
      });
      (document.body || document.documentElement).appendChild(inp);
      inp.click();
      return true;
    }catch(e){ return false; }
  }
  function ensureOcrModal(){
    var m = el('v373OcrModal'); if(m) return m;
    injectCss();
    m = document.createElement('div'); m.id = 'v373OcrModal'; m.className = 'v373Ov'; m.hidden = true;
    m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'true');
    var opt = '';
    var ikeys = [['massage','industryMassage'],['restaurant','industryRestaurant'],['hotel','industryHotel'],['tour','industryTour'],['cafe','industryCafe'],['business','industryBusiness'],['travel','industryTraveler'],['shop','industryShop'],['clinic','industryClinic'],['bar','industryBar'],['other','industryOther']];
    for(var i = 0; i < ikeys.length; i++) opt += '<option value="' + ikeys[i][0] + '">' + esc(L(T[ikeys[i][1]])) + '</option>';
    function fld(id, k, ph){ return '<div class="v373f"><label for="' + id + '">' + esc(t(k)) + '</label><input id="' + id + '" autocomplete="off" placeholder="' + esc(ph || '') + '"></div>'; }
    m.innerHTML = '<div class="v373Sheet">' +
      '<div class="v373Head"><button type="button" class="v373Back" id="v373OcrBack" aria-label="' + esc(t('back')) + '">←</button><h3>' + esc(t('ocrTitle')) + '</h3><button type="button" class="v373X" id="v373OcrX" aria-label="' + esc(t('close')) + '">✕</button></div>' +
      '<div class="v373Body">' +
        '<img id="v373OcrImg" alt="" hidden>' +
        '<p id="v373OcrStat"></p>' +
        '<div id="v373OcrForm">' +
          '<div class="v373f2">' + fld('v373OcrCompany', 'fCompany', 'Sunrise Massage') + fld('v373OcrName', 'fName', 'Nong A') + '</div>' +
          '<div class="v373f2">' + fld('v373OcrTitle', 'fTitle', 'Manager') +
            '<div class="v373f"><label for="v373OcrIndustry">' + esc(t('fIndustry')) + '</label><select id="v373OcrIndustry">' + opt + '</select></div></div>' +
          fld('v373OcrPhone', 'fPhone', '+66 81 234 5678') +
          fld('v373OcrAddress', 'fAddress', '') +
          '<div class="v373f2">' + fld('v373OcrEmail', 'fEmail', '') + fld('v373OcrKakao', 'fKakao', '') + '</div>' +
          '<div class="v373f2">' + fld('v373OcrLine', 'fLine', '') + fld('v373OcrWhats', 'fWhats', '') + '</div>' +
          '<div class="v373f2">' + fld('v373OcrZalo', 'fZalo', '') + fld('v373OcrWeb', 'fWebsite', 'https://') + '</div>' +
          fld('v373OcrTag', 'fTag', '') +
        '</div>' +
        '<div id="v373OcrPrev"></div>' +
      '</div>' +
      '<div class="v373Foot"><button type="button" class="pri" id="v373OcrSave">' + esc(t('save')) + '</button><button type="button" id="v373OcrAgain">' + esc(t('ocrAgain')) + '</button></div>' +
    '</div>';
    (document.body || document.documentElement).appendChild(m);
    m.addEventListener('click', function(ev){ if(ev && ev.target === m) closeOcr(); });
    el('v373OcrBack').addEventListener('click', function(ev){ try{ ev.preventDefault(); }catch(e0){} closeOcr(); });
    el('v373OcrX').addEventListener('click', function(ev){ try{ ev.preventDefault(); }catch(e0){} closeOcr(); });
    el('v373OcrAgain').addEventListener('click', function(ev){ try{ ev.preventDefault(); }catch(e0){} closeOcr(); pickPhoto('camera'); });
    el('v373OcrSave').addEventListener('click', function(ev){ try{ ev.preventDefault(); }catch(e0){} saveOcrForm(); });
    var inds = el('v373OcrIndustry');
    if(inds) inds.addEventListener('change', function(){ paintOcrPreview(); });
    var fids = ['v373OcrCompany','v373OcrName','v373OcrTitle','v373OcrPhone','v373OcrAddress','v373OcrEmail','v373OcrKakao','v373OcrLine','v373OcrWhats','v373OcrZalo','v373OcrWeb','v373OcrTag'];
    for(var j = 0; j < fids.length; j++){ (function(id){ var n = el(id); if(n) n.addEventListener('input', function(){ paintOcrPreview(); }); })(fids[j]); }
    return m;
  }
  function ocrFormData(){
    function v(id){ var n = el(id); return n ? String(n.value || '').trim() : ''; }
    var ind = v('v373OcrIndustry') || 'business';
    var p = presetFor(ind);
    var th = sanitize(Object.assign({}, p.theme, { name: L(T[p.nameK]).slice(0, 40) }));
    return { company:v('v373OcrCompany'), name:v('v373OcrName'), title:v('v373OcrTitle'), industry:ind, phone:v('v373OcrPhone'),
      address:v('v373OcrAddress'), email:v('v373OcrEmail'), kakao:v('v373OcrKakao'), line:v('v373OcrLine'), whatsapp:v('v373OcrWhats'), zalo:v('v373OcrZalo'), website:v('v373OcrWeb'), tagline:v('v373OcrTag'), theme:th };
  }
  function paintOcrPreview(){
    try{ var box = el('v373OcrPrev'); if(!box) return; box.innerHTML = cardHtml(ocrFormData()); }catch(e){}
  }
  function fillOcrForm(d, statusText){
    d = d || {};
    function set(id, val){ var n = el(id); if(n) n.value = val == null ? '' : val; }
    set('v373OcrCompany', d.company); set('v373OcrName', d.name); set('v373OcrTitle', d.title);
    set('v373OcrPhone', d.phone); set('v373OcrAddress', d.address); set('v373OcrEmail', d.email);
    set('v373OcrKakao', d.kakao); set('v373OcrLine', d.line); set('v373OcrWhats', d.whatsapp); set('v373OcrZalo', d.zalo);
    set('v373OcrWeb', d.website); set('v373OcrTag', d.tagline);
    var ind = el('v373OcrIndustry'); if(ind){ var k = String(d.industry || 'business'); var has = false; for(var i = 0; i < ind.options.length; i++){ if(ind.options[i].value === k) has = true; } ind.value = has ? k : 'business'; }
    var stat = el('v373OcrStat'); if(stat) stat.textContent = statusText || '';
    paintOcrPreview();
  }
  function startOcr(dataUrl, source){
    try{
      injectCss();
      var m = ensureOcrModal(); m.hidden = false;
      OCR.photo = dataUrl; OCR.source = source || 'paper';
      var img = el('v373OcrImg');
      if(img){ img.src = dataUrl; img.hidden = false; }
      fillOcrForm({}, t('ocrReading'));
      var st = el('v373OcrStat'); if(st) st.setAttribute('data-v373-ocr', 'reading');
      shrinkImage(dataUrl, 360, 0.6, function(thumb){ OCR.thumb = thumb || ''; });
      if(typeof window.callAiProvider !== 'function'){ fillOcrForm({}, t('ocrFail')); return { ok:false, error:'no_ai' }; }
      OCR.busy = true;
      var seq = Date.now(); OCR.seq = seq;
      Promise.resolve(window.callAiProvider(OCR_PROMPT, dataUrl, { maxTokens: 500, timeoutMs: 30000 })).then(function(raw){
        if(OCR.seq !== seq) return;
        OCR.busy = false;
        var d = ocrParse(raw);
        if(d){
          fillOcrForm(d, t('previewLive'));
          var st2 = el('v373OcrStat'); if(st2) st2.setAttribute('data-v373-ocr', 'ok');
        } else {
          fillOcrForm({}, t('ocrFail'));
          var st3 = el('v373OcrStat'); if(st3) st3.setAttribute('data-v373-ocr', 'fail');
        }
      }, function(){
        if(OCR.seq !== seq) return;
        OCR.busy = false;
        fillOcrForm({}, t('ocrFail'));
        var st4 = el('v373OcrStat'); if(st4) st4.setAttribute('data-v373-ocr', 'fail');
      });
      return { ok:true, reading:true };
    }catch(e){ return { ok:false, error:'exception' }; }
  }
  function closeOcr(){ var m = el('v373OcrModal'); if(m) m.hidden = true; OCR.busy = false; OCR.seq = 0; return true; }
  function saveOcrForm(){
    try{
      var d = ocrFormData();
      if(!d.name && !d.company && !d.phone){ toast(t('ocrFail')); return false; }
      d.photo = OCR.thumb || '';
      d.source = OCR.source || 'paper';
      var r = walletAdd(d);
      if(!r || !r.ok){ toast(t('ocrFail')); return false; }
      toast(t('ocrSaved'));
      closeOcr();
      paintWallet();
      return true;
    }catch(e){ toast(t('ocrFail')); return false; }
  }

  /* =====================================================================
     8. 지갑 상세 보기
     ===================================================================== */
  function ensureWd(){
    var m = el('v373WalletDetail'); if(m) return m;
    injectCss();
    m = document.createElement('div'); m.id = 'v373WalletDetail'; m.className = 'v373Ov'; m.hidden = true;
    m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'true');
    m.innerHTML = '<div class="v373Sheet">' +
      '<div class="v373Head"><button type="button" class="v373Back" id="v373WdBack" aria-label="' + esc(t('back')) + '">←</button><h3>' + esc(t('tabWallet')) + '</h3><button type="button" class="v373X" id="v373WdX" aria-label="' + esc(t('close')) + '">✕</button></div>' +
      '<div class="v373Body">' +
        '<div id="v373WdCard"></div>' +
        '<div class="v373WdActs" id="v373WdActs"></div>' +
        '<div id="v373WdRows"></div>' +
        '<button type="button" id="v373WdPhotoBtn" hidden>' + esc(t('dOriginal')) + '</button>' +
        '<img id="v373WdPhoto" alt="" hidden>' +
      '</div>' +
      '<div class="v373Foot"><button type="button" id="v373WdClose">' + esc(t('close')) + '</button></div>' +
    '</div>';
    (document.body || document.documentElement).appendChild(m);
    m.addEventListener('click', function(ev){ if(ev && ev.target === m) closeWalletDetail(); });
    el('v373WdBack').addEventListener('click', closeWalletDetail);
    el('v373WdX').addEventListener('click', closeWalletDetail);
    el('v373WdClose').addEventListener('click', closeWalletDetail);
    el('v373WdPhotoBtn').addEventListener('click', function(){ var im = el('v373WdPhoto'); if(im) im.hidden = !im.hidden; });
    return m;
  }
  function copyTxt(s){
    try{ if(navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(String(s)); return true; }catch(e){}
    try{ var ta = document.createElement('textarea'); ta.value = String(s); ta.style.position = 'fixed'; ta.style.left = '-9999px'; (document.body || document.documentElement).appendChild(ta); ta.select(); document.execCommand('copy'); ta.remove(); return true; }catch(e2){ return false; }
  }
  function openWalletDetail(id){
    try{
      var e = walletGet(id); if(!e) return false;
      injectCss();
      var m = ensureWd(); m.hidden = false;
      m.setAttribute('data-v373-wid', e.id);
      el('v373WdCard').innerHTML = cardHtml(e, { attr:' data-v373-wdetail="1"' });
      var acts = [];
      if(e.phone) acts.push('<a href="tel:' + esc(String(e.phone).replace(/[^\d+]/g, '')) + '" data-v373-wact="call">' + esc(t('dCall')) + '</a>');
      var mapQ = [e.company, e.address].filter(Boolean).join(' ');
      if(mapQ) acts.push('<a href="https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(mapQ) + '" target="_blank" rel="noopener" data-v373-wact="map">' + esc(t('dMap')) + '</a>');
      if(e.email) acts.push('<a href="mailto:' + esc(e.email) + '" data-v373-wact="mail">✉ ' + esc(e.email.slice(0, 14)) + '</a>');
      var chatVal = e.kakao || e.line || e.whatsapp || e.zalo || e.handle || '';
      if(chatVal) acts.push('<button type="button" data-v373-wact="chat">' + esc(t('dChat')) + '</button>');
      if(e.handle || e.userId) acts.push('<button type="button" data-v373-wact="beechat">🐝 BeeChat</button>');
      acts.push('<button type="button" class="del" data-v373-wact="delete">' + esc(t('dDelete')) + '</button>');
      var ab = el('v373WdActs'); ab.innerHTML = acts.join('');
      ab.onclick = function(ev){
        try{
          var b = ev && ev.target && ev.target.closest ? ev.target.closest('[data-v373-wact]') : null;
          if(!b) return;
          var a = b.getAttribute('data-v373-wact');
          if(b.tagName === 'A') return;
          ev.preventDefault(); ev.stopPropagation();
          if(a === 'chat'){ copyTxt(chatVal); toast(t('copied') + ' · ' + chatVal); }
          else if(a === 'beechat'){ try{ if(window.jb363Add && typeof window.jb363Add.open === 'function'){ closeWalletDetail(); window.jb363Add.open('id'); } }catch(e0){} }
          else if(a === 'delete'){ walletRemove(e.id); closeWalletDetail(); paintWallet(); toast(t('walletDeleted')); }
        }catch(e){}
      };
      var rows = [];
      function row(k, v){ if(v) rows.push('<div class="v373wdRow"><i>' + esc(k) + '</i><span>' + esc(v) + '</span></div>'); }
      row(t('fName'), e.name); row(t('fCompany'), e.company); row(t('fTitle'), e.title); row(t('fIndustry'), e.industry);
      row(t('fPhone'), e.phone); row(t('fAddress'), e.address); row(t('fEmail'), e.email);
      row('KakaoTalk', e.kakao); row('LINE', e.line); row('WhatsApp', e.whatsapp); row('Zalo', e.zalo); row(t('fWebsite'), e.website); row(t('fTag'), e.tagline);
      if(e.handle) row('@', e.handle);
      if(e.source === 'airdrop' && e.company) row(t('dSender'), e.company);
      row(t('dSaved'), new Date(e.createdAt).toLocaleDateString());
      el('v373WdRows').innerHTML = rows.join('');
      var pb = el('v373WdPhotoBtn'), im = el('v373WdPhoto');
      if(e.photo && im){ im.src = e.photo; im.hidden = true; if(pb) pb.hidden = false; } else { if(pb) pb.hidden = true; if(im) im.hidden = true; }
      return true;
    }catch(err){ return false; }
  }
  function closeWalletDetail(){ var m = el('v373WalletDetail'); if(m) m.hidden = true; return true; }

  /* =====================================================================
     9. 밀기↑ / 당기기↓ — airPayload 에 card.theme 포함 · 수신 슬라이드 다운 + 3버튼
     ===================================================================== */
  function hookAirPayload(){
    try{
      var C = window.jb358Card; if(!C || typeof C.airPayload !== 'function' || C.airPayload.__v373) return false;
      var orig = C.airPayload;
      var w = function(){
        var p = orig.apply(this, arguments) || {};
        try{ p.theme = sanitize(myTheme()); p.industry = myIndustry(); }catch(e){}
        return p;
      };
      w.__v373 = true;
      C.airPayload = w;
      return true;
    }catch(e){ return false; }
  }
  function hookFetch(){
    try{
      if(typeof window.fetch !== 'function' || window.fetch.__v373) return false;
      var orig = window.fetch;
      var wf = function(input, init){
        var url = (typeof input === 'string') ? input : ((input && input.url) || '');
        var p = orig.apply(this, arguments);
        try{
          if(url.indexOf('/airdrop/pull') >= 0){
            p.then(function(r){ try{ r.clone().json().then(function(j){ if(j && j.ok){ window.__v373LastPull = j; } }).catch(function(){}); }catch(e0){} }).catch(function(){});
          }
          var meth = String((init && init.method) || (input && input.method) || 'GET').toUpperCase();
          if(meth === 'POST' && /\/posts(\?|$)/.test(url)){
            p.then(function(r){ try{ r.clone().json().then(function(j){ if(j && j.item){ notePostServer(j.item.kind || '', j.item.at || Date.now()); } }).catch(function(){}); }catch(e1){} }).catch(function(){});
          }
        }catch(e){}
        return p;
      };
      wf.__v373 = true;
      window.fetch = wf;
      return true;
    }catch(e){ return false; }
  }
  function ensureSlide(){
    var s = el('v373Slide'); if(s) return s;
    injectCss();
    s = document.createElement('div'); s.id = 'v373Slide'; s.hidden = true;
    s.setAttribute('role', 'dialog'); s.setAttribute('aria-modal', 'true');
    s.innerHTML = '<div class="v373SlHead"><b>' + esc(t('slideGot')) + '</b><span>' + esc(t('slideSub')) + '</span></div>' +
      '<div id="v373SlideCard"></div>' +
      '<p class="v373SlInfo" id="v373SlInfo"></p>' +
      '<div id="v373SlideBtns">' +
        '<button type="button" class="pri" id="v373SlideAdd">' + esc(t('slideAdd')) + '</button>' +
        '<button type="button" id="v373SlideSave">' + esc(t('slideSave')) + '</button>' +
        '<button type="button" id="v373SlideClose">' + esc(t('close')) + '</button>' +
      '</div>';
    (document.body || document.documentElement).appendChild(s);
    el('v373SlideClose').addEventListener('click', function(ev){ try{ ev.preventDefault(); }catch(e0){} closeSlideDown(); });
    el('v373SlideSave').addEventListener('click', function(ev){ try{ ev.preventDefault(); }catch(e0){} slideSaveWallet(); });
    el('v373SlideAdd').addEventListener('click', function(ev){ try{ ev.preventDefault(); }catch(e0){} slideAddFriend(); });
    return s;
  }
  var SLIDE = { card:null, shown:false };
  function slideCardFromPull(j){
    var c = (j && j.card) || (j && j.items && j.items[0]) || (j && (j.userId || j.nickname) ? j : null);
    return c || null;
  }
  function showSlideDown(card){
    try{
      if(!card || typeof card !== 'object') return false;
      injectCss();
      var s = ensureSlide();
      SLIDE.card = card; SLIDE.shown = true;
      var theme = fromJson(card.theme);
      var data = {
        name: card.name || card.nickname || '', company: card.company || '', title: card.title || '',
        tagline: card.tagline || '', phone: (card.phone || (card.contacts || []).filter(function(x){ return x && x.type === 'phone'; }).map(function(x){ return x.value; })[0] || ''),
        email: (card.email || (card.contacts || []).filter(function(x){ return x && x.type === 'email'; }).map(function(x){ return x.value; })[0] || ''),
        handle: card.handle || '', country: card.country || '', theme: theme
      };
      var host = el('v373SlideCard');
      host.innerHTML = cardHtml(data, { attr:' data-v373-slide="1" id="v373SlideCardInner"' });
      host.className = ''; host.classList.remove('go');
      void host.offsetWidth;
      host.classList.add('go');
      var info = el('v373SlInfo');
      if(info){ var parts = []; if(card.handle) parts.push('@' + String(card.handle).replace(/^@/, '')); if(card.country) parts.push(String(card.country).toUpperCase()); parts.push(t('tabWallet') + ' · ' + theme.name); info.textContent = parts.join(' · '); }
      var addBtn = el('v373SlideAdd');
      var uid = String(card.userId || (j0() && j0().userId) || '');
      if(addBtn){ addBtn.disabled = false; addBtn.textContent = t('slideAdd'); addBtn.setAttribute('data-v373-uid', uid); }
      s.hidden = false;
      SLIDE.shownAt = Date.now();
      buzz([18, 40, 26]);
      return true;
    }catch(e){ return false; }
  }
  function j0(){ return window.__v373LastPull || null; }
  function closeSlideDown(){
    SLIDE.shown = false;
    var s = el('v373Slide'); if(s) s.hidden = true;
    return true;
  }
  function slideSaveWallet(){
    try{
      var c = SLIDE.card || {}; if(!c) return false;
      var theme = fromJson(c.theme);
      var phone = c.phone || (c.contacts || []).filter(function(x){ return x && x.type === 'phone'; }).map(function(x){ return x.value; })[0] || '';
      var email = c.email || (c.contacts || []).filter(function(x){ return x && x.type === 'email'; }).map(function(x){ return x.value; })[0] || '';
      var r = walletAdd({ name:c.name || c.nickname || '', company:c.company || '', title:c.title || '', tagline:c.tagline || '', phone:phone, email:email,
        handle:c.handle || '', userId:c.userId || '', country:c.country || '', theme:theme, source:'airdrop' });
      toast(t('slideSaved'));
      if(r && r.ok){ try{ var b = el('v373SlideSave'); if(b){ b.disabled = true; b.textContent = '✓ ' + t('slideSaved'); } }catch(e0){} paintWallet(); }
      return !!(r && r.ok);
    }catch(e){ return false; }
  }
  function slideAddFriend(){
    try{
      var c = SLIDE.card || {};
      var uid = String(c.userId || (window.__v373LastPull && window.__v373LastPull.userId) || '');
      var btn = el('v373SlideAdd');
      if(btn && btn.disabled) return false;
      if(!uid){ toast(t('slideNoUid')); return false; }
      /* 절대 자동 등록 금지 — 사용자가 [친구 추가]를 눌렀을 때만 친구 요청을 보낸다 */
      if(window.jb361Ch3 && typeof window.jb361Ch3.requestFriend === 'function'){
        window.jb361Ch3.requestFriend(uid, function(ok){
          if(ok){ toast(t('slideSent')); if(btn){ btn.disabled = true; btn.textContent = '✓ ' + t('slideSent'); } }
          else { toast(t('slideNoUid')); }
        });
        return true;
      }
      fetch((window.JB_CH3_API_BASE || '') + '/friends/request', { method:'POST', headers:{ 'Content-Type':'application/json', 'Authorization':'Bearer ' + (window.JB_CH3_SESSION || localStorage.getItem('jb_ch3_session') || localStorage.getItem('jb_ch3_session_v1') || '') }, body: JSON.stringify({ userId: uid }) })
        .then(function(r){ return r.json().catch(function(){ return null; }); })
        .then(function(j){ if(j && j.ok !== false){ toast(t('slideSent')); if(btn){ btn.disabled = true; btn.textContent = '✓ ' + t('slideSent'); } } else toast(t('slideNoUid')); })
        .catch(function(){ toast(t('slideNoUid')); });
      return true;
    }catch(e){ return false; }
  }
  function watchAirdrop(){
    try{
      var stt = el('v347AirStatus'); if(!stt) return;
      var st = stt.getAttribute('data-v347-air-state');
      if(st === 'got' && !SLIDE.shown){
        var c = slideCardFromPull(window.__v373LastPull);
        if(c && (Date.now() - (SLIDE.shownAt || 0) > 1500)){
          /* v389 추가확정4: QR 탭 밀어 보내기(kind:'qr') 수신 → 명함 슬라이드 대신 「친구 QR 도착 · [친구 추가]」 팝업(친구 추가 최우선) */
          var topA = window.__v373LastPull || {}; var kdA = String((c && c.kind) || topA.kind || '');
          if(kdA === 'qr' && window.jb389QrArrive && typeof window.jb389QrArrive.show === 'function'){
            if(window.jb389QrArrive.show(c, topA)){ SLIDE.shown = true; SLIDE.shownAt = Date.now(); return; }
          }
          showSlideDown(c);
        }
      }
    }catch(e){}
  }

  /* =====================================================================
     10. BeeChat 대화방 + 시트 카드 보내기 · 사진 1탭 저장 · AI 렌즈 자동 감지
     ===================================================================== */
  function roomSendText(txt){
    try{
      var inp = el('ch3Input'); if(!inp) return false;
      inp.value = String(txt || '');
      try{ inp.dispatchEvent(new Event('input', { bubbles:true })); }catch(e0){}
      var sb = qs('#ch3App .ch3-send');
      if(sb){ sb.click(); return true; }
      return false;
    }catch(e){ return false; }
  }
  function cardToText(d){
    d = d || {};
    var th = sanitize((d && d.theme) || myTheme());
    var lines = [];
    var nm = [d.name, d.company, d.title].filter(Boolean).join(' · ');
    lines.push('🪪 ' + (nm || t('tabMine')) + ' [' + th.icon + ' ' + th.name + ']');
    if(d.tagline) lines.push(d.tagline);
    /* v386: myCardData 의 contacts(공개 연락처)에서 전화·이메일을 뽑아 명함 글에 빠짐없이 담는다 */
    var cs = Array.isArray(d.contacts) ? d.contacts : [];
    function pickC(kind){ for(var i = 0; i < cs.length; i++){ var c = cs[i] || {}; if(String(c.type || c.kind || '').toLowerCase() === kind) return String(c.value || ''); } return ''; }
    var phone = d.phone || pickC('phone');
    var email = d.email || pickC('email');
    if(phone) lines.push('☎ ' + phone);
    if(email) lines.push('✉ ' + email);
    if(d.address) lines.push('📍 ' + d.address);
    if(d.kakao) lines.push('Kakao ' + d.kakao);
    if(d.line) lines.push('LINE ' + d.line);
    if(d.whatsapp) lines.push('WhatsApp ' + d.whatsapp);
    if(d.zalo) lines.push('Zalo ' + d.zalo);
    if(d.handle) lines.push('@' + String(d.handle).replace(/^@/, ''));
    return lines.join('\n');
  }
  function sendMyCardToRoom(){
    var d = myCardData(); d.company = d.company || ''; d.tagline = d.tagline || '';
    var txt = cardToText(d);
    try{ if(window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.closeSheet) JB_CH3_MESSENGER.closeSheet(); }catch(e){}
    var ok = roomSendText(txt);
    if(!ok){
      /* v386: 시트가 닫히며 다시 그려진 직후에도 실패하지 않게 한 프레임 뒤 한 번 더 시도 */
      setTimeout(function(){ try{ if(roomSendText(txt)) toast(t('chatSent')); }catch(e0){} }, 60);
      return false;
    }
    toast(t('chatSent'));
    return ok;
  }
  function openWalletPickForRoom(){
    try{ if(window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.closeSheet) JB_CH3_MESSENGER.closeSheet(); }catch(e){}
    var a = walletList();
    if(!a.length){ toast(t('chatNoCard')); return false; }
    var s = el('v373Slide');
    var m = el('v373PickModal');
    if(!m){
      injectCss();
      m = document.createElement('div'); m.id = 'v373PickModal'; m.className = 'v373Ov'; m.hidden = true;
      m.innerHTML = '<div class="v373Sheet"><div class="v373Head"><button type="button" class="v373Back" id="v373PickBack" aria-label="' + esc(t('back')) + '">←</button><h3>' + esc(t('chatPickWallet')) + '</h3><button type="button" class="v373X" id="v373PickX" aria-label="' + esc(t('close')) + '">✕</button></div><div class="v373Body"><div id="v373PickList" style="display:flex;flex-direction:column;gap:8px"></div></div></div>';
      (document.body || document.documentElement).appendChild(m);
      m.addEventListener('click', function(ev){ if(ev && ev.target === m) m.hidden = true; });
      el('v373PickBack').addEventListener('click', function(){ m.hidden = true; });
      el('v373PickX').addEventListener('click', function(){ m.hidden = true; });
      el('v373PickList').addEventListener('click', function(ev){
        try{
          var b = ev && ev.target && ev.target.closest ? ev.target.closest('[data-v373-pick]') : null; if(!b) return;
          ev.preventDefault(); var e = walletGet(b.getAttribute('data-v373-pick')); m.hidden = true;
          if(e && roomSendText(cardToText(e))) toast(t('chatSent'));
        }catch(e){}
      });
    }
    var h = '';
    for(var i = 0; i < a.length; i++) h += '<div data-v373-pick="' + esc(a[i].id) + '" style="cursor:pointer">' + cardHtml(a[i]) + '</div>';
    el('v373PickList').innerHTML = h;
    m.hidden = false;
    return true;
  }
  function decorateAttachSheet(){
    try{
      var sheets = document.querySelectorAll('#ch3App .ch3-sheet');
      for(var i = 0; i < sheets.length; i++){
        var sh = sheets[i];
        if(!sh.querySelector || !sh.querySelector('[data-act="attachPick"]')) continue;
        if(sh.querySelector('#v373ChatMyCard')) continue;
        var contactBtn = sh.querySelector('[data-act="attachPick"][data-kind="contact"]') || sh.querySelector('[data-act="attachPick"]');
        var b1 = document.createElement('button'); b1.type = 'button'; b1.className = 'ch3-sheetbtn v373ChatCardBtn'; b1.id = 'v373ChatMyCard';
        b1.innerHTML = esc(t('chatMyCard')) + '<small>' + esc(t('themeBar')) + ': ' + esc(myTheme().icon + ' ' + myTheme().name) + '</small>';
        b1.addEventListener('click', function(ev){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){} sendMyCardToRoom(); }, false);
        var b2 = document.createElement('button'); b2.type = 'button'; b2.className = 'ch3-sheetbtn v373ChatCardBtn'; b2.id = 'v373ChatWalletCard';
        b2.innerHTML = esc(t('chatWalletCard')) + '<small>' + esc(t('walletCount', { n: walletList().length })) + '</small>';
        b2.addEventListener('click', function(ev){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){} openWalletPickForRoom(); }, false);
        if(contactBtn && contactBtn.parentNode){ contactBtn.parentNode.insertBefore(b1, contactBtn.nextSibling); contactBtn.parentNode.insertBefore(b2, b1.nextSibling); }
        else sh.appendChild(b1);
      }
    }catch(e){}
  }
  function decorateRoomImages(){
    try{
      if(!el('ch3App') || el('ch3App').hidden) return;
      var bubbles = document.querySelectorAll('#ch3App .ch3-imgbubble');
      for(var i = 0; i < bubbles.length; i++){
        var b = bubbles[i];
        if(b.getAttribute('data-v373-cardsave') === '1') continue;
        var img = b.querySelector('img'); if(!img) continue;
        b.setAttribute('data-v373-cardsave', '1');
        var btn = document.createElement('button'); btn.type = 'button'; btn.className = 'v373ImgSave'; btn.textContent = t('imgSaveCard');
        btn.addEventListener('click', function(ev){
          try{
            ev.preventDefault(); ev.stopPropagation();
            var im = this.parentNode ? this.parentNode.querySelector('img') : null;
            var src = im ? String(im.src || '') : '';
            if(src && src.indexOf('data:image/') === 0){ startOcr(src, 'paper'); }
            else { toast(t('ocrFail')); }
          }catch(e0){}
        }, false);
        if(b.parentNode) b.parentNode.insertBefore(btn, b.nextSibling);
      }
    }catch(e){}
  }
  /* ---- AI 렌즈: 결과가 종이 명함처럼 보이면 저장 바 표시 ---- */
  var LENS_LAST = '';
  function looksLikeCard(text){
    var s = String(text || '');
    if(s.length < 12) return false;
    var phone = /(\+?\d[\d\s\-().]{6,}\d)/.test(s);
    var sig = 0;
    if(/address|주소|ที่อยู่|地址|住所/i.test(s)) sig++;
    if(/@[a-z0-9.-]+\.[a-z]{2,}/i.test(s) || /e-?mail/i.test(s)) sig++;
    if(/company|co\.?|ltd|inc|주식회사|회사|상호|บริษัท|有限|会社/i.test(s)) sig++;
    if(/tel|phone|mobile|전화|โทร|电话|電話/i.test(s)) sig++;
    if(/business\s*card|명함|นามบัตร|名片|名刺/i.test(s)) sig++;
    return phone && sig >= 2;
  }
  function ensureLensBar(){
    try{
      var bar = el('v373LensBar');
      if(!bar){
        bar = document.createElement('div'); bar.id = 'v373LensBar'; bar.hidden = true;
        bar.innerHTML = '<span>' + esc(t('lensCardDetected')) + '</span><button type="button" id="v373LensSave">' + esc(t('lensSave')) + '</button><button type="button" class="ghost" id="v373LensNo">✕</button>';
        (document.body || document.documentElement).appendChild(bar);
        el('v373LensNo').addEventListener('click', function(){ bar.hidden = true; }, false);
        el('v373LensSave').addEventListener('click', function(){
          bar.hidden = true;
          var img = '';
          try{ img = String(window.__jb299LastImg || ''); }catch(e0){}
          if(/^data:image\//i.test(img)) startOcr(img, 'lens');
          else { toast(t('ocrFail')); pickPhoto('gallery'); }
        }, false);
      }
      return bar;
    }catch(e){ return null; }
  }
  function checkLensCard(){
    try{
      var card = el('v217LiveCard');
      var txt = '';
      if(card && !card.hidden) txt = String(card.textContent || '');
      try{ if(el('aiAns')) txt += '\n' + String(el('aiAns').textContent || ''); }catch(e0){}
      if(!looksLikeCard(txt)) return false;
      if(txt === LENS_LAST) return false;
      LENS_LAST = txt;
      var bar = ensureLensBar(); if(!bar) return false;
      bar.style.top = 'calc(70px + env(safe-area-inset-top,0px))';
      bar.hidden = false;
      return true;
    }catch(e){ return false; }
  }

  /* =====================================================================
     11. 커뮤니티 0/3 카운터 (v373-fixes.js 와 공유하는 게시 기록)
     ===================================================================== */
  function notePostServer(kind, at){
    try{
      if(kind !== 'board' && kind !== 'qa' && kind !== 'diary') return;
      if(typeof window.jb373NotePost === 'function') window.jb373NotePost(kind, at);
    }catch(e){}
  }

  /* =====================================================================
     초기화
     ===================================================================== */
  function tick(){
    try{ hookAirPayload(); }catch(e0){}
    try{ decorateCardPane(); }catch(e1){}
    try{ decorateAttachSheet(); }catch(e2){}
    try{ decorateRoomImages(); }catch(e3){}
    try{ watchAirdrop(); }catch(e4){}
    try{ checkLensCard(); }catch(e5){}
  }
  function init(){
    try{ injectCss(); }catch(e0){}
    try{ hookAirPayload(); }catch(e1){}
    try{ hookFetch(); }catch(e2){}
    try{
      document.addEventListener('keydown', function(ev){
        if(ev && (ev.key === 'Escape' || ev.keyCode === 27)){
          var a = el('v373ThemeModal'), b = el('v373OcrModal'), c = el('v373WalletDetail'), d = el('v373Slide'), p = el('v373PickModal');
          if(a && !a.hidden) closeThemeEditor();
          else if(b && !b.hidden) closeOcr();
          else if(c && !c.hidden) closeWalletDetail();
          else if(p && !p.hidden) p.hidden = true;
          else if(d && !d.hidden) closeSlideDown();
        }
      });
    }catch(e3){}
    try{ setTimeout(tick, 80); setTimeout(tick, 400); setTimeout(tick, 1200); }catch(e4){}
    try{ setInterval(function(){ try{ if(typeof window.v338PollSkip === 'function' && window.v338PollSkip('v373Card')) return; }catch(eP){} tick(); }, 550); }catch(e5){}
  }

  try{
    if(typeof window !== 'undefined'){
      window.jb373Card = {
        version: VERSION, T: T, t: t,
        KEYS: KEYS, PATTERNS: PATTERNS, LAYOUTS: LAYOUTS, STYLES: STYLES, BORDERS: BORDERS, ICONS: ICONS, PRESETS: PRESETS,
        DEFAULT_THEME: DEFAULT_THEME,
        sanitize: sanitize, toJson: toJson, fromJson: fromJson, bytes: bytes, presetFor: presetFor, presetByKey: presetByKey,
        myTheme: myTheme, setMyTheme: setMyTheme, myIndustry: myIndustry,
        cardHtml: cardHtml, myCardData: myCardData,
        walletList: walletList, walletGet: walletGet, walletAdd: walletAdd, walletUpdate: walletUpdate, walletRemove: walletRemove,
        openThemeEditor: openThemeEditor, closeThemeEditor: closeThemeEditor, applyThemeDraft: applyThemeDraft,
        pickPhoto: pickPhoto, startOcr: startOcr, closeOcr: closeOcr, saveOcrForm: saveOcrForm, ocrParse: ocrParse, ocrFormData: ocrFormData,
        openWalletDetail: openWalletDetail, closeWalletDetail: closeWalletDetail,
        showSlideDown: showSlideDown, closeSlideDown: closeSlideDown, slideSaveWallet: slideSaveWallet, slideAddFriend: slideAddFriend,
        looksLikeCard: looksLikeCard, sendMyCardToRoom: sendMyCardToRoom, cardToText: cardToText,
        setSub: setSub, sub: function(){ return SUB; }, paintWallet: paintWallet, paintMinePreview: paintMinePreview,
        _slide: function(){ return SLIDE; }, _ocr: function(){ return OCR; }, decorate: tick,
        keys: { myTheme: LS_MY_THEME, myIndustry: LS_MY_INDUSTRY, wallet: LS_WALLET }
      };
    }
  }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eI){}
})();
