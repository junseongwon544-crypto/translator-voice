/* =====================================================================
   v310 ✨ June bee v310 — 웹·모듈 통합 폴리시 (index.html 한도 4,290,000B 때문에
     모든 새 UI/동작을 이 모듈 하나에 모은다. index.html 은 이 스크립트를 읽고
     v310 훅 1줄(window.jbAiCall · jbTranslateQ)만 노출한다)
   A. 준 요청 — A1 설정 내 📱 홈 화면 위젯 추가 · A2 3. 💱 환율·통화 번호 ·
      A3 번역기 위·아래 칸 1:1 높이 · A4 June bee 옆 VOICE 라벨 ·
      A5 🤝 동행·번개 현지 도시 GPS 인증(폰 안에서만 판정 · 좌표 비전송 · 24h 입장권) ·
      A6 커뮤니티 게시판 1줄 안내 · A7 📍 내 현재 위치 탭 제거 + 하위 화면 상단 바 숨김 ·
      A8 여행 비서 ↔ 커뮤니티 UI 통일(4열 그리드·헤더·푸터·엣지 탭) ·
      A9 #v275Coach 최대 3회 + 꾹 누르기 성공 시 영구 종료 ·
      A10 🎁 제휴 특가(나라/도시·날짜·검색 + 카테고리 칩 11종 + 📣 협찬 배지) ·
      A11 ?sos=1 홈 화면 SOS 위젯 1탭 긴급 액션 화면 + PIN 미설정 시 강제 생성 제거
   B. 원준성 님 요청 — B1 커뮤니티 설정(모드 전환·ID·계정 등록) · B2 낙서장 ⌨️ 타이핑 ·
      B3 방향 라벨 엇갈림 수정 · B4 🪪 신분증 글씨 추출+복사(하단 6자리 식별번호 제외) ·
      B5 항공권↔입국 QR 교차 업로드 검증 · B6 입국 QR 자동 여백 크롭 제거 ·
      B7 📋 여행 전 필수 등록 5번 아래 📺 전체 보기 · B8 뷰어 좌우 스와이프·핀치 줌·하단 글씨 ·
      B9 비자 자동 ✅ 등록됨 금지 · B10 뷰어 QR 서류 = 위 QR + 아래 큰 글씨 ·
      B11 비자·전자허가 서류는 원본(이미지/PDF) 그대로 · B12 비자 화면 📄 서류 올리기
   ===================================================================== */
(function(){
  'use strict';
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  var V310_T = {
    widgetAdd:{ko:'홈 화면 위젯 추가', en:'Add home screen widget', ja:'ホーム画面ウィジェットを追加', zh:'添加主屏幕小组件', th:'เพิ่มวิดเจ็ตหน้าจอหลัก', vi:'Thêm tiện ích màn hình chính', es:'Añadir widget a la pantalla de inicio', ru:'Добавить виджет на главный экран'},
    meetLocked:{ko:'현지에 도착하면 같은 도시 여행자끼리 열려요!', en:'Opens when you arrive — only travelers in the same city!', ja:'現地に着くと、同じ都市の旅行者どうしで開きます！', zh:'到达当地后，同一城市的旅行者之间才会开启！', th:'ถึงพื้นที่จริงแล้วจะเปิดให้เฉพาะนักเดินทางในเมืองเดียวกัน!', vi:'Mở khi bạn đến nơi — chỉ du khách cùng thành phố!', es:'Se abre al llegar — ¡solo viajeros de la misma ciudad!', ru:'Открывается по прибытии — только путешественники в одном городе!'},
    meetLocating:{ko:'현지 위치를 확인하고 있어요…', en:'Checking your local city…', ja:'現地の位置を確認しています…', zh:'正在确认当地位置…', th:'กำลังตรวจสอบเมืองปัจจุบัน…', vi:'Đang kiểm tra thành phố hiện tại…', es:'Comprobando tu ciudad actual…', ru:'Проверяем ваш местный город…'},
    meetGpsFail:{ko:'위치를 확인할 수 없어요 — 현지에서 위치를 허용하고 다시 눌러 주세요', en:'Cannot read location — allow location and try again', ja:'位置を確認できません — 現地で位置情報を許可して再試行してください', zh:'无法确认位置 — 请在当地允许定位后重试', th:'อ่านตำแหน่งไม่ได้ — อนุญาตตำแหน่งแล้วลองอีกครั้ง', vi:'Không đọc được vị trí — hãy cho phép vị trí rồi thử lại', es:'No se pudo leer la ubicación: permite la ubicación y vuelve a intentarlo', ru:'Невозможно прочитать местоположение — разрешите местоположение и повторите попытку.'},
    meetHome:{ko:'국내(집)에서는 잠겨 있어요 · 현지 여행지에 도착하면 같은 도시 여행자끼리 24시간 열려요!', en:'Locked at home · opens for travelers in the same local city for 24 hours when you arrive!', ja:'自宅（国内）ではロック · 現地都市に着くと同都市の旅行者どうし24時間開きます！', zh:'在国内（家里）时锁定 · 到达当地后同城旅行者之间开启 24 小时！', th:'ล็อกที่บ้าน(ในประเทศ) · ถึงเมืองจริงแล้วเปิดสำหรับนักเดินทางเมืองเดียวกัน 24 ชม.!', vi:'Khóa khi ở nhà (trong nước) · đến thành phố thật sẽ mở cho du khách cùng thành phố 24 giờ!', es:'Bloqueado en casa · ¡al llegar a la ciudad real se abre 24 h para viajeros de la misma ciudad!', ru:'Заблокировано дома · открывается для путешественников в том же городе на 24 часа по прибытии!'},
    meetTicket:{ko:'{city} 현지 입장권 · {h}시간 남음', en:'{city} local pass · {h}h left', ja:'{city} 現地入場券 · 残り {h} 時間', zh:'{city} 当地入场券 · 剩 {h} 小时', th:'ตั๋วเข้า {city} · เหลือ {h} ชม.', vi:'Vé vào {city} · còn {h} giờ', es:'Pase local de {city} · quedan {h} h', ru:'{city} местный проездной · осталось {h}ч'},
    meetTicketNew:{ko:'{city} 현지 도착 확인! 같은 도시 여행자끼리 24시간 열려요', en:'Confirmed in {city}! Open to travelers in the same city for 24 hours', ja:'{city} 現地到着を確認！同じ都市の旅行者どうし24時間開きます', zh:'已确认到达 {city}！同城旅行者之间开启 24 小时', th:'ยืนยันถึง {city} แล้ว! เปิดสำหรับนักเดินทางเมืองเดียวกัน 24 ชม.', vi:'Đã xác nhận ở {city}! Mở cho du khách cùng thành phố 24 giờ', es:'¡Confirmado en {city}! Abierto a viajeros de la misma ciudad por 24 h', ru:'Подтверждено в {city}! Открыто для путешественников в одном городе в течение 24 часов.'},
    meetOnlyCity:{ko:'{city} 여행자 방만 볼 수 있어요', en:'Only {city} traveler rooms are shown', ja:'{city} の旅行者ルームのみ表示', zh:'仅显示 {city} 旅行者房间', th:'แสดงเฉพาะห้องนักเดินทางใน {city}', vi:'Chỉ hiển thị phòng du khách ở {city}', es:'Solo se muestran salas de viajeros de {city}', ru:'Показаны только {city} номеров для путешественников.'},
    meetRetry:{ko:'다시 확인', en:'Check again', ja:'再確認', zh:'重新确认', th:'ตรวจอีกครั้ง', vi:'Kiểm tra lại', es:'Comprobar de nuevo', ru:'Проверьте еще раз'},
    close:{ko:'닫기', en:'Close', ja:'閉じる', zh:'关闭', th:'ปิด', vi:'Đóng', es:'Cerrar', ru:'Закрывать'},
    safe:{ko:'안전해요', en:'I am safe', ja:'大丈夫です', zh:'我没事', th:'ปลอดภัยดี', vi:'Tôi an toàn', es:'Estoy bien', ru:'я в безопасности'},
    dealsTitle:{ko:'제휴 특가', en:'Partner deals', ja:'提携お得情報', zh:'合作优惠', th:'ดีลพาร์ตเนอร์', vi:'Ưu đãi đối tác', es:'Ofertas de socios', ru:'Партнерские предложения'},
    dealsCountry:{ko:'나라 / 도시', en:'Country / city', ja:'国・都市', zh:'国家 / 城市', th:'ประเทศ / เมือง', vi:'Quốc gia / thành phố', es:'País / ciudad', ru:'Страна/город'},
    dealsDate:{ko:'날짜', en:'Date', ja:'日付', zh:'日期', th:'วันที่', vi:'Ngày', es:'Fecha', ru:'Дата'},
    dealsSearchPh:{ko:'검색 (호텔·항공·투어·eSIM…)', en:'Search (hotel · flight · tour · eSIM…)', ja:'検索（ホテル・航空券・ツアー・eSIM…）', zh:'搜索（酒店·机票·行程·eSIM…）', th:'ค้นหา (โรงแรม · ตั๋วเครื่องบิน · ทัวร์ · eSIM…)', vi:'Tìm kiếm (khách sạn · vé máy bay · tour · eSIM…)', es:'Buscar (hotel · vuelo · tour · eSIM…)', ru:'Поиск (отель · перелет · тур · eSIM…)'},
    dealsSearchBtn:{ko:'찾기', en:'Search', ja:'探す', zh:'搜索', th:'ค้นหา', vi:'Tìm', es:'Buscar', ru:'Поиск'},
    dealsSponsored:{ko:'협찬', en:'Sponsored', ja:'協賛', zh:'赞助', th:'สปอนเซอร์', vi:'Tài trợ', es:'Patrocinado', ru:'Спонсор'},
    dealsNote:{ko:'공식 제휴 링크로만 연결돼요 · 앱에서 결제하지 않아요', en:'Links go only to official partner sites · no payment in the app', ja:'公式提携リンクのみに接続します · アプリ内で支払いません', zh:'仅连接到官方合作链接 · 应用内不支付', th:'เชื่อมเฉพาะลิงก์พาร์ตเนอร์ทางการ · ไม่ชำระเงินในแอป', vi:'Chỉ liên kết đến trang đối tác chính thức · không thanh toán trong ứng dụng', es:'Solo enlaces oficiales de socios · sin pagos en la aplicación', ru:'Ссылки ведут только на официальные партнерские сайты · в приложении нет оплаты'},
    dealsEmpty:{ko:'검색어나 카테고리를 바꿔 보세요 · 공식 제휴 사이트에서 바로 찾아 드려요', en:'Try another keyword or category · opens the official partner site with your search', ja:'検索語やカテゴリを変えてみてください · 公式提携サイトでそのまま探せます', zh:'请更换关键词或分类 · 直接到官方合作网站查找', th:'ลองเปลี่ยนคำค้นหรือหมวด · เปิดเว็บพาร์ตเนอร์ทางการให้ค้นต่อ', vi:'Thử từ khóa hoặc danh mục khác · mở trang đối tác chính thức để tìm', es:'Prueba otra palabra o categoría · abre el sitio oficial del socio con tu búsqueda', ru:'Попробуйте другое ключевое слово или категорию · Откроется официальный партнерский сайт по вашему запросу.'},
    catAll:{ko:'전체', en:'All', ja:'すべて', zh:'全部', th:'ทั้งหมด', vi:'Tất cả', es:'Todo', ru:'Все'},
    catHotel:{ko:'숙소', en:'Stays', ja:'宿泊', zh:'住宿', th:'ที่พัก', vi:'Chỗ ở', es:'Alojamiento', ru:'Остается'},
    catFlight:{ko:'항공', en:'Flights', ja:'航空', zh:'机票', th:'ตั๋วเครื่องบิน', vi:'Vé máy bay', es:'Vuelos', ru:'Рейсы'},
    catFood:{ko:'식당', en:'Dining', ja:'レストラン', zh:'餐厅', th:'ร้านอาหาร', vi:'Nhà hàng', es:'Restaurantes', ru:'Столовая'},
    catEsim:{ko:'유심/eSIM', en:'SIM/eSIM', ja:'SIM/eSIM', zh:'SIM/eSIM', th:'ซิม/eSIM', vi:'SIM/eSIM', es:'SIM/eSIM', ru:'SIM/eSIM'},
    catTour:{ko:'투어/티켓', en:'Tours/tickets', ja:'ツアー・チケット', zh:'行程/门票', th:'ทัวร์/ตั๋ว', vi:'Tour/vé', es:'Tours/entradas', ru:'Туры/билеты'},
    catTransport:{ko:'교통', en:'Transport', ja:'交通', zh:'交通', th:'การเดินทาง', vi:'Di chuyển', es:'Transporte', ru:'Транспорт'},
    catInsurance:{ko:'여행자보험', en:'Travel insurance', ja:'旅行保険', zh:'旅行保险', th:'ประกันการเดินทาง', vi:'Bảo hiểm du lịch', es:'Seguro de viaje', ru:'Страхование путешествий'},
    catSpa:{ko:'마사지·스파', en:'Massage·spa', ja:'マッサージ・スパ', zh:'按摩·水疗', th:'นวด·สปา', vi:'Massage·spa', es:'Masaje·spa', ru:'Массаж·спа'},
    catShop:{ko:'쇼핑·쿠폰', en:'Shopping·coupons', ja:'ショッピング・クーポン', zh:'购物·优惠券', th:'ช้อปปิ้ง·คูปอง', vi:'Mua sắm·phiếu giảm giá', es:'Compras·cupones', ru:'Покупки · купоны'},
    catLounge:{ko:'라운지·짐보관', en:'Lounge·luggage', ja:'ラウンジ・荷物預かり', zh:'休息室·行李寄存', th:'เลานจ์·ฝากกระเป๋า', vi:'Phòng chờ·gửi hành lý', es:'Sala VIP·consigna', ru:'Гостиная · багаж'},
    commSettings:{ko:'커뮤니티 설정', en:'Community settings', ja:'コミュニティ設定', zh:'社区设置', th:'ตั้งค่าชุมชน', vi:'Cài đặt cộng đồng', es:'Ajustes de comunidad', ru:'Настройки сообщества'},
    modeTitle:{ko:'화면 모드', en:'Screen mode', ja:'画面モード', zh:'界面模式', th:'โหมดหน้าจอ', vi:'Chế độ màn hình', es:'Modo de pantalla', ru:'Режим экрана'},
    modeTranslator:{ko:'번역기 모드', en:'Translator mode', ja:'翻訳モード', zh:'翻译模式', th:'โหมดนักแปล', vi:'Chế độ dịch', es:'Modo traductor', ru:'Режим переводчика'},
    modeAssistant:{ko:'비서 모드', en:'Assistant mode', ja:'アシスタントモード', zh:'助手模式', th:'โหมดผู้ช่วย', vi:'Chế độ trợ lý', es:'Modo asistente', ru:'Режим помощника'},
    idTitle:{ko:'🆔 내 ID (닉네임)', en:'🆔 My ID (nickname)', ja:'🆔 マイID（ニックネーム）', zh:'🆔 我的ID（昵称）', th:'🆔 ID ของฉัน (ชื่อเล่น)', vi:'🆔 ID của tôi (biệt danh)', es:'🆔 Mi ID (apodo)', ru:'🆔 Мой ID (никнейм)'},
    idPh:{ko:'닉네임 (2~16글자)', en:'Nickname (2–16 chars)', ja:'ニックネーム（2〜16文字）', zh:'昵称（2~16个字符）', th:'ชื่อเล่น (2-16 ตัว)', vi:'Biệt danh (2–16 ký tự)', es:'Apodo (2–16 caracteres)', ru:'Псевдоним (2–16 символов)'},
    save:{ko:'저장', en:'Save', ja:'保存', zh:'保存', th:'บันทึก', vi:'Lưu', es:'Guardar', ru:'Сохранять'},
    idSaved:{ko:'저장했어요', en:'Saved', ja:'保存しました', zh:'已保存', th:'บันทึกแล้ว', vi:'Đã lưu', es:'Guardado', ru:'Сохранено'},
    accountTitle:{ko:'계정 등록', en:'Register account', ja:'アカウント登録', zh:'注册账号', th:'ลงทะเบียนบัญชี', vi:'Đăng ký tài khoản', es:'Registrar cuenta', ru:'Зарегистрировать аккаунт'},
    accountDesc:{ko:'이 기기의 익명 ID로 커뮤니티 계정을 등록해요 · 이 기기에만 저장돼요', en:'Register a community account with this device anonymous ID · saved on this device only', ja:'この端末の匿名IDでコミュニティアカウントを登録します · この端末にのみ保存', zh:'用本机匿名ID注册社区账号 · 仅保存在本机', th:'ลงทะเบียนบัญชีชุมชนด้วย ID ไม่ระบุตัวตนของเครื่องนี้ · บันทึกในเครื่องเท่านั้น', vi:'Đăng ký tài khoản cộng đồng bằng ID ẩn danh của máy này · chỉ lưu trên máy', es:'Registra una cuenta de comunidad con el ID anónimo de este dispositivo · solo en este dispositivo', ru:'Зарегистрируйте учетную запись сообщества с анонимным идентификатором этого устройства · сохраняется только на этом устройстве'},
    accountBtn:{ko:'계정 등록', en:'Register account', ja:'アカウント登録', zh:'注册账号', th:'ลงทะเบียนบัญชี', vi:'Đăng ký tài khoản', es:'Registrar cuenta', ru:'Зарегистрировать аккаунт'},
    accountDone:{ko:'등록됨', en:'Registered', ja:'登録済み', zh:'已注册', th:'ลงทะเบียนแล้ว', vi:'Đã đăng ký', es:'Registrado', ru:'Зарегистрирован'},
    padType:{ko:'타이핑', en:'Typing', ja:'入力', zh:'打字', th:'พิมพ์', vi:'Gõ chữ', es:'Escribir', ru:'Ввод текста'},
    padTypePh:{ko:'여기에 적으면 글로 번역해요', en:'Type here to translate as text', ja:'ここに入力すると文章で翻訳します', zh:'在这里输入即可翻译成文字', th:'พิมพ์ที่นี่เพื่อแปลเป็นข้อความ', vi:'Nhập ở đây để dịch thành chữ', es:'Escribe aquí para traducir como texto', ru:'Введите здесь, чтобы перевести как текст'},
    padTranslate:{ko:'번역', en:'Translate', ja:'翻訳', zh:'翻译', th:'แปล', vi:'Dịch', es:'Traducir', ru:'Переводить'},
    padNeedText:{ko:'먼저 번역할 글을 적어 주세요', en:'Type something to translate first', ja:'翻訳する文章を入力してください', zh:'请先输入要翻译的文字', th:'พิมพ์ข้อความที่จะแปลก่อน', vi:'Hãy nhập nội dung cần dịch', es:'Escribe algo para traducir primero', ru:'Сначала введите текст, который нужно перевести'},
    idExtract:{ko:'글씨 추출', en:'Extract text', ja:'文字を抽出', zh:'提取文字', th:'ดึงข้อความ', vi:'Trích chữ', es:'Extraer texto', ru:'Извлечь текст'},
    idCopy:{ko:'복사', en:'Copy', ja:'コピー', zh:'复制', th:'คัดลอก', vi:'Sao chép', es:'Copiar', ru:'Копировать'},
    idCopied:{ko:'복사했어요', en:'Copied', ja:'コピーしました', zh:'已复制', th:'คัดลอกแล้ว', vi:'Đã sao chép', es:'Copiado', ru:'Скопировано'},
    idBusy:{ko:'글씨를 읽고 있어요…', en:'Reading text…', ja:'文字を読み取っています…', zh:'正在读取文字…', th:'กำลังอ่านข้อความ…', vi:'Đang đọc chữ…', es:'Leyendo el texto…', ru:'Чтение текста…'},
    idHint:{ko:'이름 · 번호 · 발급일 · 만료일을 읽어요 · 사진 밑 6자리 식별번호는 읽지 않아요', en:'Reads name, number, issue and expiry dates · never reads the 6-digit number at the bottom', ja:'氏名・番号・発行日・有効期限を読みます · 写真下の6桁識別番号は読みません', zh:'读取姓名·号码·签发日·到期日 · 不读取照片下方的6位识别号', th:'อ่านชื่อ · เลขที่ · วันออก · วันหมดอายุ · ไม่อ่านเลข 6 หลักด้านล่าง', vi:'Đọc tên · số · ngày cấp · ngày hết hạn · không đọc 6 số nhận dạng cuối ảnh', es:'Lee nombre, número, fecha de emisión y caducidad · nunca lee el número de 6 dígitos de abajo', ru:'Считывает имя, номер, дату выпуска и срок действия · никогда не читает 6-значный номер внизу'},
    idNeedPhoto:{ko:'먼저 신분증 사진을 넣어 주세요', en:'Add an ID photo first', ja:'先に身分証の写真を入れてください', zh:'请先放入证件照片', th:'กรุณาใส่รูปบัตรก่อน', vi:'Hãy thêm ảnh giấy tờ trước', es:'Añade primero una foto del documento', ru:'Сначала добавьте фотографию для удостоверения личности'},
    idEmpty:{ko:'읽을 글씨를 찾지 못했어요 — 더 선명한 사진으로 해 보세요', en:'No text found — try a sharper photo', ja:'文字を読み取れません — より鮮明な写真で試してください', zh:'未找到文字 — 请用更清晰的照片重试', th:'ไม่พบข้อความ — ลองใช้รูปที่ชัดขึ้น', vi:'Không tìm thấy chữ — thử ảnh rõ hơn', es:'No se encontró texto: prueba con una foto más nítida', ru:'Текст не найден. Попробуйте сделать более резкое фото.'},
    docWrong:{ko:'사진을 확인하시고 맞는 서류(항공권 / 입국심사 QR)를 넣어 주세요', en:'Please check the photo and upload the right document (flight ticket / arrival QR)', ja:'写真を確認し、正しい書類（航空券／入国QR）を入れてください', zh:'请确认照片并放入正确的文件（机票 / 入境审查 QR）', th:'กรุณาตรวจสอบรูปและใส่เอกสารที่ถูกต้อง (ตั๋วเครื่องบิน / QR เข้าเมือง)', vi:'Hãy kiểm tra ảnh và đưa đúng giấy tờ (vé máy bay / QR nhập cảnh)', es:'Revisa la foto e incluye el documento correcto (billete / QR de entrada)', ru:'Пожалуйста, проверьте фотографию и загрузите правильный документ (авиабилет / QR-код прибытия).'},
    docChecking:{ko:'사진을 확인하고 있어요…', en:'Checking the photo…', ja:'写真を確認しています…', zh:'正在确认照片…', th:'กำลังตรวจรูป…', vi:'Đang kiểm tra ảnh…', es:'Comprobando la foto…', ru:'Проверяем фото…'},
    docSkipped:{ko:'등록하지 않았어요 · 맞는 서류를 넣어 주세요', en:'Not registered · please add the correct document', ja:'登録しませんでした · 正しい書類を入れてください', zh:'未登记 · 请放入正确的文件', th:'ไม่ได้ลงทะเบียน · กรุณาใส่เอกสารให้ถูกต้อง', vi:'Chưa đăng ký · hãy thêm đúng giấy tờ', es:'No registrado · añade el documento correcto', ru:'Не зарегистрирован · пожалуйста, добавьте правильный документ'},
    allView:{ko:'전체 보기', en:'View all', ja:'すべて表示', zh:'查看全部', th:'ดูทั้งหมด', vi:'Xem tất cả', es:'Ver todo', ru:'Посмотреть все'},
    visaUpload:{ko:'비자·전자허가 서류 올리기 (이미지·PDF)', en:'Upload visa · e-permit document (image·PDF)', ja:'ビザ・電子許可の書類をアップロード（画像・PDF）', zh:'上传签证·电子许可文件（图片·PDF）', th:'อัปโหลดเอกสารวีซ่า·e-permit (รูป·PDF)', vi:'Tải tài liệu visa·giấy phép điện tử (ảnh·PDF)', es:'Subir documento de visa · e-permiso (imagen·PDF)', ru:'Загрузить визу · документ электронного разрешения (изображение·PDF)'},
    visaUploaded:{ko:'비자·전자허가 서류를 기기에만 저장했어요', en:'Visa · e-permit document saved on this device only', ja:'ビザ・電子許可の書類を端末にのみ保存しました', zh:'签证·电子许可文件仅保存在本机', th:'บันทึกเอกสารวีซ่า·e-permit ไว้ในเครื่องเท่านั้น', vi:'Đã lưu tài liệu visa·giấy phép điện tử chỉ trên máy', es:'Documento de visa · e-permiso guardado solo en este dispositivo', ru:'Виза · Электронное разрешение сохраняется только на этом устройстве.'},
    visaNote:{ko:'비자는 직접 서류를 올리거나 ✅ 확인 완료로 표시해야 등록돼요', en:'A visa counts as done only when you upload the document or mark ✅ checked', ja:'ビザは書類をアップロードするか ✅ 確認済みにしたときだけ登録されます', zh:'只有上传文件或标记✅已确认，签证才算登记', th:'วีซ่าจะนับว่าเสร็จเมื่ออัปโหลดเอกสารหรือกด ✅ ตรวจแล้วเท่านั้น', vi:'Visa chỉ được tính khi bạn tải tài liệu lên hoặc đánh dấu ✅ đã kiểm tra', es:'La visa cuenta solo si subes el documento o marcas ✅ revisado', ru:'Виза считается выполненной только тогда, когда вы загрузите документ или отметите ✅ проверено'},
    sosTitle:{ko:'🆘 긴급 도움', en:'🆘 Emergency help', ja:'🆘 緊急ヘルプ', zh:'🆘 紧急帮助', th:'🆘 ช่วยเหลือฉุกเฉิน', vi:'🆘 Trợ giúp khẩn cấp', es:'🆘 Ayuda de emergencia', ru:'🆘Скорая помощь'},
    sosSms:{ko:'긴급 문자 바로 보내기', en:'Send emergency SMS now', ja:'緊急SMSをすぐ送る', zh:'立即发送紧急短信', th:'ส่ง SMS ฉุกเฉินทันที', vi:'Gửi SMS khẩn cấp ngay', es:'Enviar SMS de emergencia ahora', ru:'Отправьте экстренное SMS прямо сейчас'},
    sosSiren:{ko:'사이렌', en:'Siren', ja:'サイレン', zh:'警报器', th:'ไซเรน', vi:'Còi báo động', es:'Sirena', ru:'Сирена'},
    sosSirenStop:{ko:'사이렌 끄기', en:'Stop siren', ja:'サイレン停止', zh:'关闭警报器', th:'ปิดไซเรน', vi:'Tắt còi', es:'Detener sirena', ru:'Остановить сирену'},
    sosEmergency:{ko:'경찰·구급차', en:'Police · ambulance', ja:'警察・救急', zh:'警察·救护车', th:'ตำรวจ·รถพยาบาล', vi:'Cảnh sát·cấp cứu', es:'Policía·ambulancia', ru:'Полиция · скорая помощь'},
    sosTracking:{ko:'위치 추적 중', en:'Location tracking ON', ja:'位置追跡中', zh:'正在追踪位置', th:'กำลังติดตามตำแหน่ง', vi:'Đang theo dõi vị trí', es:'Siguiendo ubicación', ru:'Отслеживание местоположения включено'},
    sosTrackOff:{ko:'위치 추적 꺼짐', en:'Location tracking is OFF', ja:'位置追跡オフ', zh:'位置追踪已关闭', th:'ปิดติดตามตำแหน่ง', vi:'Đã tắt theo dõi vị trí', es:'Seguimiento desactivado', ru:'Отслеживание местоположения отключено'},
    sosAutoOn:{ko:'자동 대화 모드(음성 SOS 대기) 켜짐', en:'Auto talk mode (voice SOS listening) is ON', ja:'自動会話モード（音声SOS待機）オン', zh:'自动对话模式（语音 SOS 待命）已开启', th:'โหมดสนทนาอัตโนมัติ (รอ SOS ด้วยเสียง) เปิดอยู่', vi:'Chế độ tự nói (chờ SOS giọng nói) đang bật', es:'Modo conversación automática (escucha SOS por voz) activado', ru:'Режим автоматического разговора (прослушивание голосового SOS) включен.'},
    sosNotice:{ko:'“살려주세요” 2번 또는 “Help me” 2번 말하면 사이렌과 추적이 시작돼요', en:'Say “Help me” twice or “살려주세요” twice to start the siren and tracking', ja:'「助けて」を2回、「Help me」を2回言うとサイレンと追跡が始まります', zh:'说两次“救命”或“Help me”两次，警报器和追踪会开始', th:'พูด “Help me” สองครั้งหรือ “ช่วยด้วย” สองครั้ง ไซเรนและการติดตามจะเริ่ม', vi:'Nói “Help me” hai lần hoặc “Cứu tôi” hai lần để bật còi và theo dõi', es:'Di “Ayuda” dos veces o “Help me” dos veces para activar sirena y seguimiento', ru:'Скажите «Помоги мне» дважды или «살려주세요» дважды, чтобы включить сирену и слежение.'},
    sosNoContacts:{ko:'비상 연락처가 아직 없어요 — 🆘 비상 연락처에 가족·일행 번호를 저장해 주세요', en:'No emergency contacts yet — save family or travel-mate numbers in 🆘 emergency contacts', ja:'緊急連絡先がまだありません — 🆘 緊急連絡先に家族・同行者の番号を保存してください', zh:'还没有紧急联系人 — 请在 🆘 紧急联系人中保存家人·同行者的号码', th:'ยังไม่มีผู้ติดต่อฉุกเฉิน — บันทึกเบอร์ครอบครัว·เพื่อนร่วมเดินทางใน 🆘 ผู้ติดต่อฉุกเฉิน', vi:'Chưa có liên hệ khẩn cấp — hãy lưu số người thân·bạn đồng hành trong 🆘 liên hệ khẩn cấp', es:'Aún no hay contactos de emergencia — guarda números de familiares o compañeros en 🆘 contactos de emergencia', ru:'Контактов для экстренных случаев пока нет — сохраните номера членов семьи или спутников в 🆘 контактах для экстренных случаев.'},
    sosPinTip:{ko:'평소에 ⚙️ 설정에서 추적 중지 PIN(4자리)을 정해 두면 다른 사람이 함부로 끄지 못해요', en:'Set a 4-digit stop PIN in ⚙️ settings during normal times so others cannot stop tracking', ja:'普段から ⚙️ 設定で追跡停止PIN（4桁）を決めておくと、他人に勝手に止められません', zh:'平时在 ⚙️ 设置中设好 4 位停止 PIN，可防止他人随意关闭', th:'ตั้ง PIN หยุดติดตาม 4 หลักใน ⚙️ ตั้งค่าไว้ล่วงหน้า เพื่อไม่ให้คนอื่นปิดเอง', vi:'Hãy đặt PIN dừng theo dõi 4 số trong ⚙️ cài đặt để người khác không tự tắt được', es:'Define un PIN de 4 dígitos para detener el seguimiento en ⚙️ ajustes y que otros no lo apaguen', ru:'Установите 4-значный PIN-код остановки в настройках ⚙️ в обычное время, чтобы другие не могли прекратить отслеживание.'},
    sosStopped:{ko:'안전해요 — 위치 추적과 사이렌을 껐어요', en:'Safe — location tracking and siren are OFF', ja:'大丈夫です — 位置追跡とサイレンを止めました', zh:'安全 — 已关闭位置追踪和警报器', th:'ปลอดภัยดี — ปิดการติดตามตำแหน่งและไซเรนแล้ว', vi:'An toàn — đã tắt theo dõi vị trí và còi', es:'Estás bien — seguimiento y sirena desactivados', ru:'Безопасно — отслеживание местоположения и сирена выключены.'},
    sosPinMissingStop:{ko:'PIN이 없어서 바로 껐어요 · 평소에 ⚙️ 설정에서 4자리 PIN을 정해 두세요', en:'No PIN set, so tracking stopped right away · set a 4-digit PIN in ⚙️ settings later', ja:'PIN未設定のためすぐ止めました · 普段に ⚙️ 設定で4桁PINを決めてください', zh:'未设 PIN，已直接关闭 · 平时请在 ⚙️ 设置中设好 4 位 PIN', th:'ยังไม่ได้ตั้ง PIN จึงปิดทันที · ตั้ง PIN 4 หลักใน ⚙️ ตั้งค่าไว้ล่วงหน้า', vi:'Chưa đặt PIN nên đã tắt ngay · hãy đặt PIN 4 số trong ⚙️ cài đặt', es:'Sin PIN: se detuvo de inmediato · define un PIN de 4 dígitos en ⚙️ ajustes', ru:'PIN-код не установлен, поэтому отслеживание сразу прекращается · установите 4-значный PIN-код в настройках ⚙️ позже'},
    copyEmpty:{ko:'복사할 내용이 없어요', en:'Nothing to copy', ja:'コピーする内容がありません', zh:'没有可复制的内容', th:'ไม่มีข้อความให้คัดลอก', vi:'Không có nội dung để sao chép', es:'Nada que copiar', ru:'Нечего копировать'},
    viewNoText:{ko:'추출된 글씨가 없어요', en:'No extracted text yet', ja:'抽出された文字はまだありません', zh:'还没有提取的文字', th:'ยังไม่มีข้อความที่ดึงได้', vi:'Chưa có chữ trích xuất', es:'Aún no hay texto extraído', ru:'Извлеченного текста пока нет'},
    passport:{ko:'여권', en:'Passport', ja:'パスポート', zh:'护照', th:'พาสปอร์ต', vi:'Hộ chiếu', es:'Pasaporte', ru:'Паспорт'},
    entryDoc:{ko:'입국심사 서류', en:'Arrival document', ja:'入国審査書類', zh:'入境审查文件', th:'เอกสารตรวจคนเข้าเมือง', vi:'Giấy tờ nhập cảnh', es:'Documento de entrada', ru:'Документ о прибытии'},
    hotel:{ko:'숙소', en:'Hotel', ja:'宿', zh:'住宿', th:'ที่พัก', vi:'Khách sạn', es:'Hotel', ru:'Отель'},
    ticket:{ko:'항공권', en:'Ticket', ja:'航空券', zh:'机票', th:'ตั๋วเครื่องบิน', vi:'Vé máy bay', es:'Billete', ru:'Билет'},
    visa:{ko:'비자·전자허가', en:'Visa · e-permit', ja:'ビザ・電子許可', zh:'签证·电子许可', th:'วีซ่า·e-permit', vi:'Visa·giấy phép điện tử', es:'Visa · e-permiso', ru:'Виза · электронное разрешение'}
  };
  function v310Lang(){
    try{
      var l = String((typeof uiLang !== 'undefined' && uiLang) || (typeof localStorage !== 'undefined' && localStorage.getItem('ui_lang_v1')) || 'ko');
      if(l.indexOf('zh') === 0) l = 'zh';
      if(LANGS.indexOf(l) < 0) l = 'en';
      return l;
    }catch(e){ return 'ko'; }
  }
  function v310T(k, vars){
    var row = V310_T[k] || {};
    var s = String(row[v310Lang()] || row.en || row.ko || k);
    if(vars){ for(var x in vars){ if(Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); } }
    return s;
  }
  function v310Esc(s){ return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function v310El(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function v310Toast(m){
    var msg = String(m == null ? '' : m).trim(); if(!msg) return false;
    try{ if(typeof window.v234Toast === 'function'){ window.v234Toast(msg); return true; } }catch(e0){}
    try{ if(typeof toast === 'function'){ toast(msg); return true; } }catch(e1){}
    try{ if(typeof window.v290SavedToast === 'function' && msg.length < 12){ window.v290SavedToast(); return true; } }catch(e2){}
    try{
      var t = v310El('toast'); if(!t) return false;
      t.textContent = msg; t.classList.add('on'); clearTimeout(t._t310);
      t._t310 = setTimeout(function(){ try{ t.classList.remove('on'); }catch(e){ } }, 2100);
      return true;
    }catch(e3){ return false; }
  }
  function v310On(el, ev, fn, opt){ try{ if(el && el.addEventListener) el.addEventListener(ev, fn, opt); }catch(e){} }
  function v310Closest(node, sel){
    var n = node, d = 0;
    while(n && d < 10){
      try{ if(n.matches && n.matches(sel)) return n; if(n.msMatchesSelector && n.msMatchesSelector(sel)) return n; }catch(e){}
      n = n.parentNode; d++;
    }
    return null;
  }
  function v310OpenUrl(u){
    var s = String(u || ''); if(!s) return false;
    try{ if(window.jb215 && typeof window.jb215.openUrl === 'function') return !!window.jb215.openUrl(s); }catch(e0){}
    try{ if(typeof window.AndroidNative !== 'undefined' && window.AndroidNative && typeof window.AndroidNative.openExternalUrl === 'function' && window.AndroidNative.openExternalUrl(s)) return true; }catch(e1){}
    try{ if(typeof AND !== 'undefined' && AND && typeof AND.openExternalUrl === 'function' && AND.openExternalUrl(s)) return true; }catch(e2){}
    try{ if(typeof window.open === 'function' && window.open(s, '_blank')) return true; }catch(e3){}
    try{ location.href = s; return true; }catch(e4){ return false; }
  }
  function v310Copy(txt){
    var t = String(txt == null ? '' : txt);
    if(!t) return false;
    var ok = false;
    try{ if(navigator.clipboard && navigator.clipboard.writeText){ navigator.clipboard.writeText(t); ok = true; } }catch(e0){}
    try{ var ta = document.createElement('textarea'); ta.value = t; ta.setAttribute('readonly',''); ta.style.position = 'fixed'; ta.style.opacity = '0'; document.body.appendChild(ta); ta.select(); try{ ok = document.execCommand('copy') || ok; }catch(e1){} document.body.removeChild(ta); }catch(e2){}
    try{ if(!ok && typeof AND !== 'undefined' && AND && typeof AND.copyText === 'function'){ ok = !!AND.copyText(t); } }catch(e3){}
    return ok;
  }

  /* ===================== 순수 함수 (테스트용으로 window.v310 에도 노출) ===================== */
  /* B3: 텍스트의 문자 체계로 실제 언어 알아보기 */
  function v310ScriptLang(text){
    var s = String(text == null ? '' : text);
    if(/[\uAC00-\uD7AF\u1100-\u11FF\u3130-\u318F]/.test(s)) return 'ko';
    if(/[\u0E00-\u0E7F]/.test(s)) return 'th';
    if(/[\u3040-\u30FF]/.test(s)) return 'ja';
    if(/[\u4E00-\u9FFF]/.test(s)) return 'zh';
    if(/[\u0600-\u06FF]/.test(s)) return 'ar';
    if(/[\u0400-\u04FF]/.test(s)) return 'ru';
    if(/[\u0900-\u097F]/.test(s)) return 'hi';
    if(/[đơưĐƠƯạảấầẩẫậắằẳẵặẹẻẽếềểễệỉịọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹ]/.test(s)) return 'vi';
    if(/[\u0370-\u03FF]/.test(s)) return 'el';
    if(/[A-Za-z]/.test(s)) return 'en';
    return '';
  }
  /* B3: 라벨 "A → B" 를 실제 입력/출력 글씨에 맞게 고친다. 실제 언어를 모르면 원래 라벨 그대로 */
  function v310FixDirection(inText, outText, label, outName){
    var src = v310ScriptLang(inText), dst = v310ScriptLang(outText);
    var parts = String(label == null ? '' : label).split(/\s*(?:→|->)\s*/);
    var fromName = parts.length >= 2 ? String(parts[0]).trim() : '';
    var toName = parts.length >= 2 ? String(parts[1]).trim() : '';
    var res = { changed:false, fromName:fromName, toName:toName, outName:String(outName == null ? '' : outName), from:src, to:dst };
    if(!src || !dst) return res;
    if(src === dst) return res;
    /* 1) 라벨 앞쪽이 입력 글씨 언어와 다르면: 뒤집혔는지 아니면 틀린 이름인지 판단해 고친다 */
    if(fromName && !v310NameMatchesLang(fromName, src)){
      if(v310NameMatchesLang(fromName, dst) && v310NameMatchesLang(toName, src)){
        res.fromName = toName; res.toName = fromName; res.changed = true;
      } else {
        res.fromName = v310KnownLangName(src, fromName); res.changed = true;
      }
    }
    /* 2) 라벨 뒤쪽이 출력 글씨 언어와 다르면 고친다 */
    if(!v310NameMatchesLang(res.toName, dst)){
      var nm = v310KnownLangName(dst, res.toName || outName || '');
      if(nm && !v310NameMatchesLang(nm, src)){ res.toName = nm; res.changed = true; }
    }
    /* 3) outLang 라벨도 출력 글씨 언어와 맞춘다 */
    if(outName && !v310NameMatchesLang(outName, dst)){
      res.outName = v310KnownLangName(dst, outName) || outName;
    }
    return res;
  }
  var V310_LANG_NAMES = {
    ko:['한국어','Korean','韓国語','韩语','เกาหลี','Tiếng Hàn','Coreano'],
    en:['영어','English','英語','英语','อังกฤษ','Tiếng Anh','Inglés'],
    ja:['일본어','Japanese','日本語','日语','ญี่ปุ่น','Tiếng Nhật','Japonés'],
    zh:['중국어','Chinese','中国語','中文','จีน','Tiếng Trung','Chino'],
    th:['태국어','Thai','タイ語','泰语','ไทย','Tiếng Thái','Tailandés'],
    vi:['베트남어','Vietnamese','ベトナム語','越南语','เวียดนาม','Tiếng Việt','Vietnamita'],
    es:['스페인어','Spanish','スペイン語','西班牙语','สเปน','Tiếng Tây Ban Nha','Español'],
    ru:['러시아어','Russian','ロシア語','俄语','รัสเซีย','Tiếng Nga','Ruso'],
    ar:['아랍어','Arabic','アラビア語','阿拉伯语','อาหรับ','Tiếng Ả Rập','Árabe'],
    hi:['힌디어','Hindi','ヒンディー語','印地语','ฮินดี','Tiếng Hindi','Hindi'],
    el:['그리스어','Greek','ギリシャ語','希腊语','กรีก','Tiếng Hy Lạp','Griego']
  };
  function v310KnownLangName(code, sample){
    var arr = V310_LANG_NAMES[code]; if(!arr) return String(sample || code);
    var lg = v310Lang();
    var idx = Math.max(0, LANGS.indexOf(lg));
    if(lg === 'zh') idx = 3;
    return arr[idx] || arr[1] || arr[0];
  }
  function v310NameMatchesLang(name, code){
    var s = String(name == null ? '' : name).trim().toLowerCase();
    if(!s || !code) return false;
    var arr = V310_LANG_NAMES[code] || [];
    for(var i = 0; i < arr.length; i++){ if(String(arr[i]).toLowerCase() === s) return true; }
    var extra = { ko:['한국','韓','韩','korean'], en:['영문','english','영어'], ja:['일본','日','japanese'], zh:['중국','中文','chinese'], th:['태국','thai','ไทย'], vi:['베트남','vietnamese'], es:['스페인','spanish'], ru:['러시아','russian'], ar:['아랍','arabic'], hi:['힌디','hindi'] }[code] || [];
    for(var j = 0; j < extra.length; j++){ if(s.indexOf(String(extra[j]).toLowerCase()) >= 0) return true; }
    return false;
  }
  /* B4: 하단 6자리 식별번호(단독 6자리 숫자) 제거 */
  function v310IdFilter(text){
    var s = String(text == null ? '' : text);
    /* 식별번호 라벨이 있는 줄은 통째로 버린다 */
    var lines = s.replace(/\r/g, '').split('\n'), out = [];
    for(var i = 0; i < lines.length; i++){
      var ln = lines[i];
      if(/식별\s*번호|식별번호|distinguishing|serial\s*no/i.test(ln)) continue;
      out.push(ln);
    }
    s = out.join('\n');
    /* 공백·구분선 사이에 홀로 떨어진 6자리 숫자 제거 (11-22-123456-01 같은 면허번호 중간 6자리는 보존) */
    s = s.replace(/(^|[\s:：·•,;/|()])(\d{6})(?=$|[\s,;/|()])/g, '$1');
    s = s.replace(/[ \t]{2,}/g, ' ').replace(/\n{3,}/g, '\n\n').replace(/^[ \t]+|[ \t]+$/gm, '');
    return s.trim();
  }
  /* A5: 폰 안에서만 좌표 → 도시(반경 약 50km) 판정. 좌표는 저장·전송하지 않는다 */
  var V310_CITIES = [
    { city:'Bangkok', cc:'TH', lat:13.7563, lon:100.5018, aliases:['bangkok','방콕','กรุงเทพ','バンコク','曼谷','th'] },
    { city:'Pattaya', cc:'TH', lat:12.9236, lon:100.8825, aliases:['pattaya','파타야','พัทยา','パタヤ','芭提雅'] },
    { city:'Chiang Mai', cc:'TH', lat:18.7883, lon:98.9853, aliases:['chiang mai','chiangmai','치앙마이','เชียงใหม่','チェンマイ','清迈'] },
    { city:'Phuket', cc:'TH', lat:7.8804, lon:98.3923, aliases:['phuket','푸켓','ภูเก็ต','プーケット','普吉'] },
    { city:'Krabi', cc:'TH', lat:8.0863, lon:98.9063, aliases:['krabi','끄라비','กระบี่'] },
    { city:'Tokyo', cc:'JP', lat:35.6762, lon:139.6503, aliases:['tokyo','도쿄','東京','โตเกียว','东京'] },
    { city:'Osaka', cc:'JP', lat:34.6937, lon:135.5023, aliases:['osaka','오사카','大阪','โอซาก้า','大阪'] },
    { city:'Kyoto', cc:'JP', lat:35.0116, lon:135.7681, aliases:['kyoto','교토','京都'] },
    { city:'Fukuoka', cc:'JP', lat:33.5904, lon:130.4017, aliases:['fukuoka','후쿠오카','福岡','福冈'] },
    { city:'Sapporo', cc:'JP', lat:43.0618, lon:141.3545, aliases:['sapporo','삿포로','札幌'] },
    { city:'Okinawa', cc:'JP', lat:26.2124, lon:127.6809, aliases:['okinawa','오키나와','沖縄','那覇','naha'] },
    { city:'Da Nang', cc:'VN', lat:16.0544, lon:108.2022, aliases:['da nang','danang','다낭','ดานัง','ダナン','岘港'] },
    { city:'Hanoi', cc:'VN', lat:21.0278, lon:105.8342, aliases:['hanoi','하노이','ฮานอย','ハノイ','河内'] },
    { city:'Ho Chi Minh', cc:'VN', lat:10.8231, lon:106.6297, aliases:['ho chi minh','saigon','호치민','호찌민','โฮจิมินห์','ホーチミン','胡志明'] },
    { city:'Nha Trang', cc:'VN', lat:12.2388, lon:109.1967, aliases:['nha trang','나트랑','냐짱'] },
    { city:'Taipei', cc:'TW', lat:25.0330, lon:121.5654, aliases:['taipei','타이베이','台北','ไทเป','タイペイ'] },
    { city:'Singapore', cc:'SG', lat:1.3521, lon:103.8198, aliases:['singapore','싱가포르','สิงคโปร์','シンガポール','新加坡'] },
    { city:'Kuala Lumpur', cc:'MY', lat:3.1390, lon:101.6869, aliases:['kuala lumpur','kl','쿠알라룸푸르','กัวลาลัมเปอร์','クアラルンプール','吉隆坡'] },
    { city:'Hong Kong', cc:'HK', lat:22.3193, lon:114.1694, aliases:['hong kong','홍콩','香港','ฮ่องกง'] },
    { city:'Manila', cc:'PH', lat:14.5995, lon:120.9842, aliases:['manila','마닐라','มะนิลา','マニラ','马尼拉'] },
    { city:'Cebu', cc:'PH', lat:10.3157, lon:123.8854, aliases:['cebu','세부','เซบู','セブ','宿务'] },
    { city:'Bali', cc:'ID', lat:-8.4095, lon:115.1889, aliases:['bali','발리','บาหลี','バリ','巴厘'] },
    { city:'Jakarta', cc:'ID', lat:-6.2088, lon:106.8456, aliases:['jakarta','자카르타'] },
    { city:'Seoul', cc:'KR', lat:37.5665, lon:126.9780, aliases:['seoul','서울'] },
    { city:'Busan', cc:'KR', lat:35.1796, lon:129.0756, aliases:['busan','부산'] },
    { city:'Daegu', cc:'KR', lat:35.8714, lon:128.6014, aliases:['daegu','대구'] },
    { city:'Jeju', cc:'KR', lat:33.4996, lon:126.5312, aliases:['jeju','제주'] },
    { city:'Incheon', cc:'KR', lat:37.4563, lon:126.7052, aliases:['incheon','인천'] }
  ];
  function v310CityDistKm(a, b, c, d){
    var R = 6371, toR = Math.PI / 180;
    var dLa = (c - a) * toR, dLo = (d - b) * toR;
    var x = Math.sin(dLa / 2) * Math.sin(dLa / 2) + Math.cos(a * toR) * Math.cos(c * toR) * Math.sin(dLo / 2) * Math.sin(dLo / 2);
    return 2 * R * Math.atan2(Math.sqrt(x), Math.sqrt(1 - x));
  }
  /* v329 🚧 임시: 한국 GPS 차단 해제 플래그 — 원준성 님 테스트용. 출시 전 반드시 false(또는 이 플래그·분기 삭제)로 원복! */
  var JB_ALLOW_KR_MEET_TEMP = true;
  function v310KrMeetKind(la, lo){
    /* v329 임시: 한국 좌표여도 가장 가까운 국내 도시(서울·부산·대구·제주·인천)로 통과 */
    var kb = null, kbKm = 1e9;
    for(var i = 0; i < V310_CITIES.length; i++){ var kc = V310_CITIES[i]; if(kc.cc !== 'KR') continue; var kk = v310CityDistKm(la, lo, kc.lat, kc.lon); if(kk < kbKm){ kbKm = kk; kb = kc; } }
    return { city:(kb ? kb.city : 'Seoul'), cc:'KR', blocked:false, km:kbKm, aliases:(kb && kb.aliases ? kb.aliases.slice() : ['seoul']) };
  }
  function v310NearestCity(lat, lon, radiusKm){
    var la = Number(lat), lo = Number(lon);
    if(!isFinite(la) || !isFinite(lo) || Math.abs(la) > 90 || Math.abs(lo) > 180) return null;
    /* 국내(대한민국 영역)면 도시와 무관하게 완전 잠금 — v329 임시 해제 플래그면 통과 */
    if(la >= 33.0 && la <= 38.9 && lo >= 124.0 && lo <= 132.0){ if(JB_ALLOW_KR_MEET_TEMP) return v310KrMeetKind(la, lo); return { city:'', cc:'KR', blocked:true, km:0, aliases:[] }; }
    var r = (radiusKm == null) ? 50 : Number(radiusKm);
    var best = null, bestKm = 1e9;
    for(var i = 0; i < V310_CITIES.length; i++){
      var c = V310_CITIES[i];
      var km = v310CityDistKm(la, lo, c.lat, c.lon);
      if(km < bestKm){ bestKm = km; best = c; }
    }
    if(!best || bestKm > r) return null;
    if(best.cc === 'KR'){ if(JB_ALLOW_KR_MEET_TEMP) return { city:best.city, cc:'KR', blocked:false, km:bestKm, aliases:best.aliases.slice() }; return { city:'', cc:'KR', blocked:true, km:bestKm, aliases:[] }; }
    return { city:best.city, cc:best.cc, blocked:false, km:bestKm, aliases:best.aliases.slice() };
  }
  /* B5: 서류 분류 텍스트 휴리스틱 */
  function v310ClassifyDocText(t){
    var s = String(t == null ? '' : t).toLowerCase();
    var ticket = /(boarding\s*pass|flight|airline|gate\s*\d|seat\s*\d|\bpnr\b|booking\s*ref|항공|편명|탑승|좌석|e-?ticket|itinerary|barcode|bording|비행기표)/i.test(s);
    var entry = /(tdac|arrival\s*card|visit\s*japan|twac|sg\s*arrival|mdac|etravel|e-?cd|immigration|arrival\s*qr|입국\s*qr|입국신고|전자입국|入境|入国|thailand digital|digital arrival)/i.test(s);
    if(entry && !ticket) return 'entry_qr';
    if(ticket && !entry) return 'ticket';
    if(entry && ticket) return 'both';
    return 'other';
  }
  window.v310Pure = { scriptLang:v310ScriptLang, fixDirection:v310FixDirection, idFilter:v310IdFilter, nearestCity:v310NearestCity, classifyDocText:v310ClassifyDocText, T:v310T };
  /* ===================== 0. 스타일 주입 ===================== */
  function v310InjectCss(){
    try{
      if(v310El('v310Style')) return true;
      var st = document.createElement('style'); st.id = 'v310Style';
      st.textContent =
        /* A4 June bee 옆 VOICE */
        '.jbword{white-space:nowrap}'
        + '.jbword::after{content:"VOICE";display:inline-block;margin-left:4px;font-size:8px;font-weight:900;letter-spacing:.5px;line-height:1;color:var(--accent);vertical-align:2px}'
        + '@media (max-width:390px){.jbword::after{font-size:7px;margin-left:3px;letter-spacing:.2px}}'
        + '@media (max-width:360px){.brandline > .jbtag{display:none!important}.jbword::after{font-size:6.5px;margin-left:2px}}'
        /* A3 위·아래 칸 1:1 높이 (JS 가 --v310-eq-h 를 맞춘다) */
        + '#outBubble{min-height:var(--v310-eq-h,110px)}'
        + '#outBubble .out{min-height:2.7em}'
        /* A1 설정 안 위젯 버튼 */
        + '#v234SetWidget.v310setw{grid-column:1 / -1}'
        /* A5 동행·번개 현지 도시 잠금 */
        + '#v310MeetLock{position:fixed;inset:0;z-index:2280;display:flex;align-items:center;justify-content:center;padding:18px;background:rgba(8,12,20,.74)}'   /* v413 ⚡ 전체 화면 덮개 blur(3px) 제거 · alpha 보정 */
        + '#v310MeetLock[hidden]{display:none!important}'
        + '#v310MeetLock .v310mlCard{width:100%;max-width:360px;box-sizing:border-box;border-radius:20px;border:1.5px solid var(--line);background:var(--card);color:var(--ink);padding:20px 18px 16px;text-align:center;box-shadow:0 18px 44px rgba(0,0,0,.3)}'
        + '#v310MeetLock .v310mlIco{font-size:42px;line-height:1;margin-bottom:8px}'
        + '#v310MeetLock h3{margin:0 0 8px;font-size:17px;font-weight:900;line-height:1.35;word-break:keep-all}'
        + '#v310MeetLock p{margin:0 0 12px;font-size:12.5px;font-weight:700;line-height:1.55;color:var(--sub);word-break:keep-all}'
        + '#v310MeetLock .v310mlBtns{display:flex;gap:8px}'
        + '#v310MeetLock button{flex:1 1 0;min-height:46px;border-radius:13px;border:1.5px solid var(--line);background:var(--card);color:var(--ink);font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}'
        + '#v310MeetLock button.pri{border:0;background:linear-gradient(155deg,#FF9558,#FF7B32);color:#fff}'
        + '#v306MeetModal [data-v306-act="meet-city"]{display:none!important}'
        + '#v310MeetPass{margin:0 0 8px;padding:8px 10px;border-radius:12px;border:1.5px dashed #16a34a;background:rgba(22,163,74,.10);color:#166534;font-size:12px;font-weight:900;line-height:1.4;text-align:center}'
        + 'html[data-theme="dark"] #v310MeetPass{background:rgba(22,163,74,.18);color:#86efac}'
        /* A8 커뮤니티 UI 를 여행 비서와 통일 — 4열·78px 원형·헤더·푸터 */
        + '#v276Grid{grid-template-columns:repeat(4,minmax(0,1fr))!important;gap:8px!important;margin:0 auto 10px!important;max-width:440px}'
        + '#v276Grid .v276item{gap:6px;padding:2px 0;font-size:12.5px}'
        + '#v276Grid .v276ico{width:78px;height:78px;font-size:36px}'
        + '#v276Grid .v276lab{font-size:12.5px;line-height:1.18}'
        + '#v276Grid .v276soonBadge{right:calc(50% - 39px);top:2px}'
        + '@media (max-width:380px){#v276Grid .v276ico{width:70px;height:70px;font-size:34px}#v276Grid .v276lab{font-size:10.5px}#v276Grid .v276soonBadge{right:calc(50% - 35px)}}'
        + '#v276HubNickRow{display:none!important}'
        + '#v291CommTripTab{display:none!important}'
        + '#v276CommModal .aihead{min-height:38px;align-items:center;margin:0 auto 4px;max-width:440px;width:100%}'
        + '#v276CommModal .procard{padding-top:calc(14px + env(safe-area-inset-top))}'
        + '#v276CommModal .v276sub{margin-top:2px}'
        + '#v276Grid .v276item .v276lab{display:block}'
        + '#v287CommFoot .footlinks{display:flex;flex-wrap:wrap;justify-content:center;gap:6px;margin:2px 0 0}'
        + '#v287CommFoot .footlink{display:inline-flex;align-items:center;justify-content:center;min-height:28px;padding:0 10px;border:1px solid var(--line);border-radius:999px;background:var(--card);color:var(--ink);font-family:inherit;font-size:11px;font-weight:800;text-decoration:none;cursor:pointer}'
        + '#v287CommFoot .footlink.footpro{border-color:#f0b429;background:rgba(240,180,41,.14);color:#a16207}'
        + '#v276CommModal .v276item.v310DealsIco .v276soonBadge{display:none!important}'
        /* A10 제휴 특가 */
        + '#v310Deals{max-width:440px;width:100%;margin:0 auto;display:flex;flex-direction:column;gap:8px}'
        + '#v310Deals[hidden]{display:none!important}'
        + '#v310Deals .v310dHead{display:flex;align-items:center;gap:8px}'
        + '#v310Deals .v310dHead h4{flex:1 1 auto;min-width:0;margin:0;font-size:16px;font-weight:900}'
        + '#v310Deals .v310dBack{min-height:34px;padding:0 10px;border:1.5px solid var(--line);border-radius:10px;background:var(--card);color:var(--ink);font-family:inherit;font-size:12px;font-weight:900;cursor:pointer}'
        + '#v310Deals .v310dSearchRow{display:grid;grid-template-columns:1.1fr 1fr auto;gap:6px}'
        + '#v310Deals input,#v310Deals select{min-width:0;min-height:40px;padding:7px 9px;border:1.5px solid var(--line);border-radius:11px;background:var(--card);color:var(--ink);font-family:inherit;font-size:12.5px;font-weight:800;outline:none;box-sizing:border-box}'
        + '#v310Deals .v310dGo{min-height:40px;padding:0 11px;border:0;border-radius:11px;background:linear-gradient(155deg,#FF9558,#FF7B32);color:#fff;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer;white-space:nowrap}'
        + '#v310Deals .v310dQRow{display:flex;gap:6px}'
        + '#v310Deals .v310dQRow input{flex:1 1 auto}'
        + '#v310Deals .v310dChips{display:flex;gap:6px;overflow-x:auto;-webkit-overflow-scrolling:touch;padding:2px 2px 6px;scrollbar-width:none}'
        + '#v310Deals .v310dChips::-webkit-scrollbar{display:none}'
        + '#v310Deals .v310dChat{flex:0 0 auto;min-height:36px;padding:0 11px;border:1.5px solid var(--line);border-radius:999px;background:var(--card);color:var(--ink);font-family:inherit;font-size:12px;font-weight:900;cursor:pointer;white-space:nowrap}'
        + '#v310Deals .v310dChat.on{border-color:var(--accent);background:var(--soft);color:var(--accent-ink)}'
        + '#v310Deals .v310dList{display:flex;flex-direction:column;gap:7px}'
        + '#v310Deals .v310dRow{display:flex;align-items:center;gap:8px;padding:10px 11px;border:1.5px solid var(--line);border-radius:14px;background:var(--card);text-decoration:none;color:var(--ink)}'
        + '#v310Deals .v310dRow .ic{font-size:22px;line-height:1;flex:0 0 auto}'
        + '#v310Deals .v310dRow .tx{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;gap:2px}'
        + '#v310Deals .v310dRow .nm{font-size:13px;font-weight:900;line-height:1.25}'
        + '#v310Deals .v310dRow .sub{font-size:11px;font-weight:700;color:var(--sub);line-height:1.3}'
        + '#v310Deals .v310dBadge{flex:0 0 auto;padding:2px 7px;border-radius:999px;background:rgba(234,179,8,.16);border:1px solid rgba(234,179,8,.5);color:#a16207;font-size:10px;font-weight:900;white-space:nowrap}'
        + '#v310Deals .v310dNote{margin:0;font-size:11px;font-weight:700;color:var(--sub);line-height:1.45;text-align:center}'
        + '#v310Deals .v310dEmpty{margin:8px 0;padding:14px 10px;border:1.5px dashed var(--line);border-radius:14px;text-align:center;font-size:12px;font-weight:800;color:var(--sub);line-height:1.5}'
        /* A11 SOS 긴급 액션 화면 */
        + '#v310Sos{position:fixed;inset:0;z-index:2350;background:#7f1d1d;color:#fff;display:flex;flex-direction:column;overflow-y:auto;-webkit-overflow-scrolling:touch;padding:calc(14px + env(safe-area-inset-top)) 16px calc(18px + env(safe-area-inset-bottom));box-sizing:border-box}'
        + '#v310Sos[hidden]{display:none!important}'
        + '#v310Sos .v310sTop{display:flex;align-items:center;gap:8px;margin-bottom:10px}'
        + '#v310Sos .v310sTop h3{flex:1 1 auto;margin:0;font-size:19px;font-weight:900}'
        + '#v310Sos .v310sSafe{min-height:42px;padding:0 14px;border:0;border-radius:999px;background:#fff;color:#991b1b;font-family:inherit;font-size:14px;font-weight:900;cursor:pointer}'
        + '#v310Sos .v310sBig{width:100%;min-height:64px;margin:0 0 10px;border:0;border-radius:18px;font-family:inherit;font-size:18px;font-weight:900;cursor:pointer;display:flex;align-items:center;justify-content:center;gap:8px;padding:10px 12px;line-height:1.25}'
        + '#v310Sos #v310SosSms{background:#fff;color:#991b1b}'
        + '#v310Sos .v310sGrid{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:10px}'
        + '#v310Sos .v310sGrid button{min-height:88px;border:0;border-radius:18px;font-family:inherit;font-size:16px;font-weight:900;cursor:pointer;line-height:1.25;padding:8px}'
        + '#v310Sos #v310SosSiren{background:#fde047;color:#713f12}'
        + '#v310Sos #v310SosSiren.on{background:#f97316;color:#fff}'
        + '#v310Sos #v310SosCall{background:#fff;color:#b91c1c}'
        + '#v310Sos .v310sState{display:flex;flex-direction:column;gap:6px;margin:0 0 10px;font-size:13px;font-weight:900}'
        + '#v310Sos .v310sState div{padding:9px 11px;border-radius:12px;background:rgba(255,255,255,.14);line-height:1.35}'
        + '#v310Sos .v310sNote{margin:0 0 8px;font-size:12.5px;font-weight:800;line-height:1.5;color:#fee2e2}'
        + '#v310Sos .v310sPinTip{margin:0 0 10px;font-size:11.5px;font-weight:700;line-height:1.45;color:#fecaca}'
        /* B1 커뮤니티 설정 */
        + '#v310CommSet{max-width:440px;width:100%;margin:0 auto;display:flex;flex-direction:column;gap:10px}'
        + '#v310CommSet[hidden]{display:none!important}'
        + '#v310CommSet .v310csHead{display:flex;align-items:center;gap:8px}'
        + '#v310CommSet .v310csHead h4{flex:1 1 auto;margin:0;font-size:16px;font-weight:900}'
        + '#v310CommSet .v310csCard{border:1.5px solid var(--line);border-radius:15px;background:var(--card);padding:11px 12px}'
        + '#v310CommSet .v310csCard h5{margin:0 0 7px;font-size:13px;font-weight:900}'
        + '#v310CommSet .v310csMode{display:grid;grid-template-columns:1fr 1fr;gap:7px}'
        + '#v310CommSet .v310csMode button{min-height:46px;border:1.5px solid var(--line);border-radius:12px;background:var(--bg);color:var(--ink);font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer}'
        + '#v310CommSet .v310csMode button.on{border-color:var(--accent);background:var(--soft);color:var(--accent-ink)}'
        + '#v310CommSet .v310csRow{display:flex;gap:6px}'
        + '#v310CommSet input{flex:1 1 auto;min-width:0;min-height:42px;padding:8px 10px;border:1.5px solid var(--line);border-radius:11px;background:var(--bg);color:var(--ink);font-family:inherit;font-size:13px;font-weight:800;outline:none;box-sizing:border-box}'
        + '#v310CommSet .v310csRow button{flex:0 0 auto;min-height:42px;padding:0 12px;border:0;border-radius:11px;background:linear-gradient(155deg,#FF9558,#FF7B32);color:#fff;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer}'
        + '#v310CommSet .v310csBtn{width:100%;min-height:44px;margin-top:6px;border:1.5px solid var(--accent);border-radius:12px;background:var(--soft);color:var(--accent-ink);font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}'
        + '#v310CommSet .v310csNote{margin:6px 0 0;font-size:11px;font-weight:700;color:var(--sub);line-height:1.45}'
        + '#v310CommSet .v310csDone{margin:6px 0 0;font-size:12px;font-weight:900;color:#15803d}'
        + '#v276CommSetBtn{flex:0 0 auto;display:inline-flex;align-items:center;justify-content:center;width:38px;height:38px;padding:0;border:0;border-radius:50%;background:var(--card);border:1.5px solid var(--line);color:var(--ink);font-size:18px;cursor:pointer}'
        /* B2 낙서장 타이핑 */
        + '#v310PadTypeBox{position:absolute;inset:0;display:flex;flex-direction:column;gap:6px;padding:8px;background:#fff;z-index:3;box-sizing:border-box}'
        + '#v310PadTypeBox[hidden]{display:none!important}'
        + '#v310PadTypeBox textarea{flex:1 1 auto;min-height:80px;width:100%;box-sizing:border-box;border:1.5px solid #fdba74;border-radius:12px;padding:10px;font-family:inherit;font-size:16px;line-height:1.45;color:#111;background:#fff;resize:none;outline:none}'
        + '#v310PadTypeBox .v310ptRow{display:flex;gap:6px}'
        + '#v310PadTypeBox button{flex:1 1 0;min-height:42px;border:0;border-radius:11px;background:#FF7B32;color:#fff;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}'
        + '#v310PadTypeBox button.ghost{background:#f1f5f9;color:#334155}'
        + '#padWrap{position:relative}'
        /* B4 신분증 글씨 추출 */
        + '#v310IdExtract{border:1.5px solid var(--line);border-radius:14px;padding:10px 11px;margin:4px 0 8px;background:var(--bg)}'
        + '#v310IdExtract[hidden]{display:none!important}'
        + '#v310IdExtract .v310idHint{margin:0 0 6px;font-size:11px;font-weight:700;color:var(--sub);line-height:1.45}'
        + '#v310IdExtract .v310idBox{white-space:pre-wrap;font-size:13px;font-weight:800;line-height:1.5;color:var(--ink);padding:8px 9px;border:1px dashed var(--line);border-radius:10px;background:var(--card);min-height:24px;overflow-wrap:anywhere}'
        + '#v310IdExtract .v310idCopy{width:100%;min-height:42px;margin-top:6px;border:0;border-radius:11px;background:#FF7B32;color:#fff;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}'
        + '#v310IdExtractBtn{margin:0 0 8px!important}'
        /* B5/B6 서류 검증 경고 */
        + '#v310DocWarn{padding:10px 12px!important;margin:8px 0!important;border-radius:12px!important;border:2px solid #f59e0b!important;background:#fffbeb!important;color:#92400e!important;font-size:12.5px!important;font-weight:900!important;line-height:1.45!important}'
        + '#v310DocWarn[hidden]{display:none!important}'
        + 'html[data-theme="dark"] #v310DocWarn{background:#3b2a08!important;color:#fde68a!important;border-color:#b45309!important}'
        /* B7 전체 보기 버튼 */
        + '.v310AllViewBtn{display:flex;align-items:center;justify-content:center;gap:6px;width:100%;min-height:42px;margin:6px 0 0;border:0;border-radius:12px;background:linear-gradient(155deg,#FF9558,#FF7B32);color:#fff;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}'
        /* B8/B10/B11 뷰어 */
        + '#v171Viewer .v171vstage{touch-action:none}'
        + '#v171Viewer .v171vslide{transform-origin:center center;will-change:transform;touch-action:none}'
        + '#v171Viewer .v171vslide.v310Zoomed{overflow:auto;justify-content:flex-start;align-items:flex-start}'
        + '#v171Viewer .v310VText{width:100%;max-width:440px;box-sizing:border-box;margin:8px auto 0;padding:11px 13px;border-radius:14px;background:rgba(255,255,255,.10);border:1.5px solid rgba(255,255,255,.22);color:#fff;font-size:16px;font-weight:900;line-height:1.5;text-align:left;white-space:pre-wrap;word-break:keep-all;overflow-wrap:anywhere}'
        + '#v171Viewer .v310VText:empty{display:none}'
        + '#v171Viewer .v310VText .k{display:block;font-size:11.5px;font-weight:800;color:rgba(255,255,255,.62);margin-bottom:2px}'
        + '#v171Viewer .v310VText b{font-size:20px;font-weight:900}'
        + '#v171Viewer .v310QrBoard{display:flex;flex-direction:column;align-items:center;gap:8px;width:100%;max-width:440px;margin:0 auto;overflow:auto;max-height:100%}'
        + '#v171Viewer .v310QrTop{width:100%;display:flex;justify-content:center;align-items:center;background:#fff;border-radius:16px;padding:10px;box-sizing:border-box}'
        + '#v171Viewer .v310QrTop img{max-width:min(78vw,330px);max-height:46vh;width:auto;height:auto;object-fit:contain;display:block}'
        + '#v171Viewer .v310QrNone{color:#cbd5e1;font-size:12.5px;font-weight:800;padding:10px}'
        + '#v171Viewer .v310FullDoc{display:flex;flex-direction:column;align-items:center;gap:6px;width:100%;max-width:440px;margin:0 auto}'
        + '#v171Viewer .v310FullDoc img{max-width:100%;max-height:56vh;object-fit:contain;border-radius:12px;background:#fff}'
        + '#v171Viewer .v310FullDoc .v310VText{margin-top:4px}'
        + '#v171Viewer #v171ViewHint.v310sw{opacity:.9}'
        + '#v310SosToast{position:fixed;left:50%;bottom:22px;transform:translateX(-50%);z-index:2360;max-width:88vw;padding:10px 14px;border-radius:999px;background:rgba(15,23,42,.92);color:#fff;font-size:12.5px;font-weight:800;line-height:1.4;text-align:center;box-shadow:0 8px 22px rgba(0,0,0,.35)}'
        + '#v310SosToast[hidden]{display:none!important}';
      (document.head || document.documentElement).appendChild(st);
      return true;
    }catch(e){ return false; }
  }

  /* ===================== A1 설정 안 📱 홈 화면 위젯 추가 ===================== */
  function v310SetupWidgetBtn(){
    var b = v310El('v234SetWidget');
    if(!b) return false;
    try{ b.hidden = false; b.removeAttribute('hidden'); }catch(e){}
    try{ b.classList.add('v310setw'); }catch(e2){}
    try{ b.textContent = v310T('widgetAdd'); b.setAttribute('aria-label', v310T('widgetAdd')); b.title = v310T('widgetAdd'); }catch(e3){}
    return true;
  }

  /* ===================== A3 번역기 위·아래 칸 1:1 높이 ===================== */
  function v310EqualPanes(){
    try{
      /* v313 ⚡ 숨은 화면/비서(전체화면)가 덮고 있을 때는 레이아웃 실측(getBoundingClientRect) skip */
      if(typeof v313Hidden === 'function' && v313Hidden('v310EqualPanes')) return false;
      var ai0 = v310El('aiModal'); if(ai0 && !ai0.hidden) return false;
      var panel = document.querySelector ? document.querySelector('.panel') : null;
      var bubble = v310El('outBubble');
      if(!panel || !bubble) return false;
      var h = Math.round(panel.getBoundingClientRect().height || 0);
      if(h > 0 && Math.abs(h - (Number(window.__v310EqH) || 0)) > 1){
        window.__v310EqH = h;
        document.documentElement.style.setProperty('--v310-eq-h', h + 'px');
        try{ bubble.style.minHeight = h + 'px'; }catch(e0){}
      }
      return true;
    }catch(e){ return false; }
  }
  function v310StartEqualPanes(){
    v310EqualPanes();
    try{
      if(typeof ResizeObserver === 'function'){
        var panel = document.querySelector ? document.querySelector('.panel') : null;
        if(panel){ var ro = new ResizeObserver(function(){ v310EqualPanes(); }); ro.observe(panel); }
      }
    }catch(e){}
    try{ window.addEventListener('resize', function(){ v310EqualPanes(); }); }catch(e2){}
    try{ setTimeout(v310EqualPanes, 500); setTimeout(v310EqualPanes, 1800); }catch(e3){}
    try{ setInterval(function(){ if(typeof window.v338PollSkip==='function' && window.v338PollSkip('v310EqualPanes')) return; v310EqualPanes(); }, 6000); }catch(e4){}
  }

  /* ===================== A9 #v275Coach 최대 3회 · 꾹 누르기 성공 시 영구 종료 ===================== */
  var V310_COACH_DONE = 'jb310_coach_done_v1', V310_COACH_N = 'jb310_coach_n_v1';
  function v310CoachDone(){ try{ return localStorage.getItem(V310_COACH_DONE) === '1'; }catch(e){ return false; } }
  function v310CoachMarkDone(){
    try{ localStorage.setItem(V310_COACH_DONE, '1'); }catch(e){}
    try{ var o = v310El('v275Coach'); if(o){ o.hidden = true; if(o.classList) o.classList.remove('on'); } }catch(e2){}
    v310CoachBlockKeys();
  }
  function v310CoachBlockKeys(){
    try{
      var jb = window.jb273;
      if(!jb || typeof jb.dayCount !== 'function' || typeof jb.dayBump !== 'function') return;
      var keys = [jb.SET_DAY_KEY, jb.AS_DAY_KEY];
      for(var i = 0; i < keys.length; i++){
        var guard = 0;
        while(jb.dayCount(keys[i]).n < 99 && guard < 20){ jb.dayBump(keys[i]); guard++; }
      }
    }catch(e){}
  }
  function v310StartCoachGuard(){
    var o = v310El('v275Coach');
    if(o && typeof MutationObserver === 'function'){
      var mo = new MutationObserver(function(){
        try{
          var on = !o.hidden && o.classList && o.classList.contains('on');
          if(!on) return;
          if(v310CoachDone()){ v310CoachBlockKeys(); o.hidden = true; o.classList.remove('on'); return; }
          var n = 0;
          try{ n = parseInt(localStorage.getItem(V310_COACH_N) || '0', 10) || 0; }catch(e0){ n = 0; }
          if(o.__v310Counted !== true){
            o.__v310Counted = true;
            n++; try{ localStorage.setItem(V310_COACH_N, String(n)); }catch(e1){}
          }
          if(n > 3){ v310CoachBlockKeys(); o.hidden = true; o.classList.remove('on'); }
        }catch(e){}
      });
      mo.observe(o, { attributes:true, attributeFilter:['hidden', 'class'] });
      /* 다시 숨으면 다음 표시를 셀 수 있게 표시를 지운다 */
      var mo2 = new MutationObserver(function(){
        try{ if(o.hidden || !o.classList.contains('on')) o.__v310Counted = false; }catch(e){}
      });
      mo2.observe(o, { attributes:true, attributeFilter:['hidden', 'class'] });
    }
    /* 꾹 누르기 성공(⛒ 650ms 이상 누르기) → 코치마크 영구 종료 */
    function holdWatch(id){
      var b = v310El(id); if(!b || !b.addEventListener) return;
      var tm = 0;
      function down(){ try{ clearTimeout(tm); tm = setTimeout(function(){ tm = 0; v310CoachMarkDone(); }, 650); }catch(e){} }
      function up(){ try{ clearTimeout(tm); tm = 0; }catch(e){} }
      b.addEventListener('pointerdown', down, true);
      b.addEventListener('touchstart', down, { capture:true, passive:true });
      b.addEventListener('pointerup', up, true);
      b.addEventListener('pointercancel', up, true);
      b.addEventListener('touchend', up, true);
      b.addEventListener('touchcancel', up, true);
      b.addEventListener('pointerleave', up, true);
    }
    holdWatch('setBtn'); holdWatch('v205PrepToggle');
    var fan = v310El('v215Fan');
    if(fan && typeof MutationObserver === 'function'){
      var mo3 = new MutationObserver(function(){
        try{ if(String(fan.className || '').indexOf('on') >= 0) v310CoachMarkDone(); }catch(e){}
      });
      mo3.observe(fan, { attributes:true, attributeFilter:['class', 'hidden'] });
    }
  }

  /* ===================== A5 🤝 동행·번개 현지 도시 GPS 인증 ===================== */
  var V310_MEET_TICKET = 'jb310_meet_ticket_v1';
  var v310MeetBusy = false, v310MeetAfterLoc = false;
  function v310MeetTicketValid(){
    try{
      var o = JSON.parse(localStorage.getItem(V310_MEET_TICKET) || 'null');
      if(o && o.city && Number(o.exp) > Date.now()) return o;
    }catch(e){}
    return null;
  }
  function v310MeetTicketSet(info){
    if(!info || !info.city || info.blocked) return null;
    var o = { city:String(info.city), cc:String(info.cc || ''), at:Date.now(), exp:Date.now() + 24 * 3600 * 1000 };
    try{ localStorage.setItem(V310_MEET_TICKET, JSON.stringify(o)); }catch(e){}
    return o;
  }
  function v310MeetLockEl(){
    var m = v310El('v310MeetLock');
    if(m) return m;
    m = document.createElement('div'); m.id = 'v310MeetLock'; m.hidden = true;
    m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'true');
    m.innerHTML = '<div class="v310mlCard" role="document">'
      + '<div class="v310mlIco" aria-hidden="true">🔒</div>'
      + '<h3 id="v310MeetLockTx"></h3>'
      + '<p id="v310MeetLockSub"></p>'
      + '<div class="v310mlBtns"><button type="button" id="v310MeetLockRetry" class="pri"></button><button type="button" id="v310MeetLockClose"></button></div>'
      + '</div>';
    document.body.appendChild(m);
    v310On(m, 'click', function(ev){ try{ if(ev.target === m) v310MeetLockClose(); }catch(e){} });
    v310On(m.querySelector('#v310MeetLockClose'), 'click', v310MeetLockClose);
    v310On(m.querySelector('#v310MeetLockRetry'), 'click', function(){ v310MeetRequest(true); });
    return m;
  }
  function v310MeetLockPaint(key, sub){ var m = v310MeetLockEl(); if(!m) return;
    m.hidden = false;
    var tx = m.querySelector('#v310MeetLockTx'); if(tx) tx.textContent = v310T(key);
    var sb = m.querySelector('#v310MeetLockSub'); if(sb) sb.textContent = sub || '';
    var rb = m.querySelector('#v310MeetLockRetry'); if(rb) rb.textContent = v310T('meetRetry');
    var cb = m.querySelector('#v310MeetLockClose'); if(cb) cb.textContent = v310T('close');
  }
  function v310MeetLockClose(){ var m = v310El('v310MeetLock'); if(m) m.hidden = true; }
  function v310MeetLocate(cb){
    var g = null; try{ g = (typeof navigator !== 'undefined') ? navigator.geolocation : null; }catch(e){ g = null; }
    if(!g || typeof g.getCurrentPosition !== 'function'){ cb('nogeo', null); return false; }
    var called = false;
    var guard = setTimeout(function(){ if(!called){ called = true; cb('timeout', null); } }, 9500);
    try{
      g.getCurrentPosition(function(pos){
        if(called) return; called = true; try{ clearTimeout(guard); }catch(e0){}
        var c = pos && pos.coords;
        if(!c || !isFinite(Number(c.latitude)) || !isFinite(Number(c.longitude))){ cb('bad', null); return; }
        /* 좌표는 이 함수 안에서만 도시 판정에 쓰고 저장·전송하지 않는다 */
        var info = v310NearestCity(Number(c.latitude), Number(c.longitude), 50);
        cb(null, info);
      }, function(){ if(called) return; called = true; try{ clearTimeout(guard); }catch(e1){} cb('denied', null); },
      { enableHighAccuracy:true, timeout:8000, maximumAge:300000 });
    }catch(e2){ if(!called){ called = true; try{ clearTimeout(guard); }catch(e3){} cb('error', null); } }
    return true;
  }
  function v310MeetDecorate(){
    var m = v310El('v306MeetModal');
    var t = v310MeetTicketValid();
    if(!m || !t) return;
    var card = m.querySelector ? m.querySelector('.v306card') : null;
    if(!card) return;
    var pass = v310El('v310MeetPass');
    if(!pass){
      pass = document.createElement('div'); pass.id = 'v310MeetPass';
      var lead = card.querySelector('.v306lead');
      if(lead && lead.parentNode) lead.parentNode.insertBefore(pass, lead.nextSibling); else card.insertBefore(pass, card.firstChild);
    }
    var left = Math.max(1, Math.ceil((Number(t.exp) - Date.now()) / 3600000));
    pass.textContent = v310T('meetTicket', { city:t.city, h:left }) + ' · ' + v310T('meetOnlyCity', { city:t.city });
  }
  function v310MeetFilterDom(){
    try{
      var api = window.jb306; if(!api || !api.state) return;
      var st = api.state(); var t = v310MeetTicketValid(); if(!t) return;
      var aliases = [String(t.city).toLowerCase()];
      var rooms = document.querySelectorAll ? document.querySelectorAll('#v306MeetList .v306room') : [];
      if(!rooms.length) return;
      var items = (st && st.items) || [];
      for(var i = 0; i < rooms.length; i++){
        var rid = String(rooms[i].getAttribute('data-v306-room') || '');
        var room = null;
        for(var j = 0; j < items.length; j++){ if(String(items[j].id) === rid){ room = items[j]; break; } }
        if(!room) continue;
        var rc = String(room.city || '').toLowerCase();
        var hit = false;
        for(var a = 0; a < aliases.length; a++){ if(rc.indexOf(aliases[a]) >= 0 || (rc && aliases[a].indexOf(rc) >= 0)){ hit = true; break; } }
        if(!hit){ try{ rooms[i].hidden = true; rooms[i].style.display = 'none'; }catch(e0){} }
      }
    }catch(e){}
  }
  function v310MeetOpenAllowed(t){
    if(!window.jb306) return false;
    var st = window.jb306.state ? window.jb306.state() : null;
    if(!st) return false;
    st.city = t.city; st.cityMode = 'auto';
    var v291 = window.v291;
    var prevCF = (v291 && typeof v291.commFilterCity === 'function') ? v291.commFilterCity : null;
    if(v291 && prevCF){ v291.commFilterCity = function(){ return t.city; }; }
    try{
      var r = window.jb306.meetOpen();
      st.city = t.city; st.cityMode = 'auto';
      return r;
    } finally {
      if(v291 && prevCF) v291.commFilterCity = prevCF;
    }
  }
  function v310MeetOpenWithTicket(){
    var t = v310MeetTicketValid();
    if(!t){ v310MeetRequest(false); return false; }
    if(!window.jb306 && window.jb290Ensure){
      window.jb290Ensure('hub', function(){ v310MeetOpenWithTicket(); });
      return true;
    }
    v310MeetOpenAllowed(t);
    v310MeetDecorate();
    try{ setTimeout(function(){ v310MeetDecorate(); v310MeetFilterDom(); }, 120); }catch(e){}
    return true;
  }
  function v310MeetRequest(fromRetry){
    if(v310MeetBusy) return;
    v310MeetBusy = true;
    v310MeetLockPaint('meetLocating', '');
    v310MeetLocate(function(err, info){
      v310MeetBusy = false;
      if(err){ v310MeetLockPaint('meetGpsFail', ''); return; }
      if(!info){ v310MeetLockPaint('meetLocked', ''); return; }
      if(info.blocked){ v310MeetLockPaint('meetHome', ''); return; }
      var t = v310MeetTicketSet(info);
      v310MeetLockClose();
      v310Toast(v310T('meetTicketNew', { city:t.city }));
      v310MeetOpenWithTicket();
    });
  }
  function v310StartMeetLock(){
    /* v306 모듈이 열린 뒤(지연 로드) 에도 걸리도록 몇 번 시도 */
    function hook(){
      var api = window.jb306; if(!api || api.__v310lock) return false;
      api.__v310lock = true;
      var origOpen = api.meetOpen;
      api.meetOpen = function(){
        var t = v310MeetTicketValid();
        if(!t){ v310MeetRequest(false); return false; }
        var r = origOpen.apply(api, arguments);
        var st = api.state ? api.state() : null;
        if(st){ st.city = t.city; st.cityMode = 'auto'; }
        v310MeetDecorate(); setTimeout(v310MeetFilterDom, 80);
        return r;
      };
      var origFetch = api.meetFetch;
      api.meetFetch = function(cb){
        var t = v310MeetTicketValid();
        if(!t){ if(typeof cb === 'function') cb(false); return false; }
        var st = api.state ? api.state() : null;
        if(st){ st.city = t.city; st.cityMode = 'auto'; }
        var wrapped = function(ok){ try{ v310MeetDecorate(); v310MeetFilterDom(); }catch(e0){} if(typeof cb === 'function') cb(ok); };
        var r = origFetch.call(api, wrapped);
        try{ setTimeout(function(){ v310MeetDecorate(); v310MeetFilterDom(); }, 80); }catch(e1){}
        return r;
      };
      var origGo = api.meetGoRoom, origCreate = api.meetCreate;
      api.meetGoRoom = function(id){ var t = v310MeetTicketValid(); if(!t){ v310MeetRequest(false); return false; } var st = api.state && api.state(); if(st){ st.city = t.city; st.cityMode = 'auto'; } return origGo.call(api, id); };
      api.meetCreate = function(){ var t = v310MeetTicketValid(); if(!t){ v310MeetRequest(false); return false; } var st = api.state && api.state(); if(st){ st.city = t.city; st.cityMode = 'auto'; } return origCreate.call(api); };
      return true;
    }
    hook();
    try{ var n = 0; var iv = setInterval(function(){ n++; if(hook() || n > 60) clearInterval(iv); }, 500); }catch(e){}
    /* #v276IcoMeet 클릭은 v306 훅보다 먼저(capture) 가로채 현지 인증을 거친다 */
    v310On(document, 'click', function(ev){
      var n = ev && ev.target, d = 0, hit = false;
      while(n && d < 8){ try{ if(n.id === 'v276IcoMeet'){ hit = true; break; } }catch(e0){} n = n.parentNode; d++; }
      if(!hit) return;
      try{ if(ev.preventDefault) ev.preventDefault(); }catch(e1){}
      try{ if(ev.stopImmediatePropagation) ev.stopImmediatePropagation(); }catch(e2){}
      try{ if(ev.stopPropagation) ev.stopPropagation(); }catch(e3){}
      /* v370: 🤝 동행·번개 → 선택 창(🤝 동행 게시글 보드 / ⚡ 번개 BeeChat 번개방) */
      if(window.jb370Meet && typeof window.jb370Meet.openChooser === 'function'){ window.jb370Meet.openChooser(); return; }
      v310MeetOpenWithTicket();
    }, true);
    /* 주소 버튼(now hidden by CSS)으로 도시를 바꾸는 sock 차단 */
    v310On(document, 'click', function(ev){
      var n = ev && ev.target, d = 0, isCity = false;
      while(n && d < 8){ try{ if(n.getAttribute && n.getAttribute('data-v306-act') === 'meet-city'){ isCity = true; break; } }catch(e0){} n = n.parentNode; d++; }
      if(!isCity) return;
      try{ if(ev.preventDefault) ev.preventDefault(); }catch(e1){}
      try{ if(ev.stopImmediatePropagation) ev.stopImmediatePropagation(); }catch(e2){}
      try{ if(ev.stopPropagation) ev.stopPropagation(); }catch(e3){}
      v310MeetDecorate();
    }, true);
    /* 모임 창이 그려질 때마다 도시 잠금 배지·도시 필터Dom 적용 */
    var iv2 = setInterval(function(){
      if(typeof v313Hidden === 'function' && v313Hidden('v310MeetPoll')) return;
      var m = v310El('v306MeetModal');
      if(m && !m.hidden){ v310MeetDecorate(); v310MeetFilterDom(); }
    }, 2500);
    try{ window.addEventListener('beforeunload', function(){ try{ clearInterval(iv2); }catch(e){} }); }catch(e4){}
    /* ?sos=1 같은 다른 기능과 렬이 선 것처럼, 유효 입장권이 24시간 지나면 자동 삭제 */
    var iv3 = setInterval(function(){ try{ if(typeof v313Hidden === 'function' && v313Hidden('v310TicketPoll')) return; var o = JSON.parse(localStorage.getItem(V310_MEET_TICKET) || 'null'); if(o && Number(o.exp) <= Date.now()) localStorage.removeItem(V310_MEET_TICKET); }catch(e){} }, 60000);
    try{ window.addEventListener('beforeunload', function(){ try{ clearInterval(iv3); }catch(e){} }); }catch(e5){}
  }
  /* 창을 닫으면 창 안에 있던 유효 입장권은 그대로 남는다 (24시간) */
  void v310MeetAfterLoc;

  /* ===================== A6/A7/A8 커뮤니티 문구·상단 바·UI 통일 ===================== */
  function v310PatchCommunityI18n(){
    try{
      if(!window.jb276 || !window.jb276.i18n) return false;
      var d = window.jb276.i18n;
      d.v276BoardHint = { ko:'여행지 이야기부터 일상까지 자유롭게 나눠요', en:'Share anything, from trip tips to daily life', ja:'旅の話から日常まで自由に共有しましょう', zh:'从旅行故事到日常，都可以自由分享', th:'แชร์ได้อิสระตั้งแต่เรื่องเที่ยวจนถึงชีวิตประจำวัน', vi:'Chia sẻ thoải mái từ chuyện du lịch đến đời thường', es:'Comparte libremente desde viajes hasta el día a día', ru:'Делитесь чем угодно: от советов о путешествии до повседневной жизни.' };
      d.v288ShareDesc = { ko:'내 여행 사진 일기 & AI 코스 후기', en:'My travel photo diary & AI course reviews', ja:'旅の写真日記＆AIコースの感想', zh:'我的旅行照片日记 & AI 路线评价', th:'ไดอารี่ภาพเดินทาง & รีวิวเส้นทาง AI', vi:'Nhật ký ảnh du lịch & đánh giá lộ trình AI', es:'Mi diario de fotos de viaje y reseñas de rutas IA', ru:'Мой фотодневник путешествий и обзоры курсов по искусственному интеллекту' };
      if(window.jb276.paintLabels) window.jb276.paintLabels();
      return true;
    }catch(e){ return false; }
  }
  function v310SyncCommBar(){
    try{
      var box = v310El('v291CommBaseBar');
      if(box){
        var g = box.querySelector ? box.querySelector('[data-v291-src="gps"]') : null;
        if(g && g.parentNode) g.parentNode.removeChild(g);
      }
      var soon = v310El('v276SoonPanel'), best = v310El('v276BestPanel'), deals = v310El('v310Deals');
      var hide = !!((soon && !soon.hidden) || (best && !best.hidden) || (deals && !deals.hidden));
      /* v340 ⚡ v311HideCommBaseBar 가 이 박스를 항상 숨긴다 — 여기서 hidden=false 로 되돌리면
         서로 hidden 을 false↔true 로 계속 뒤집는 무한 왕복(관찰자 연쇄 · 초당 수회 mutation)이 생기므로 숨김만 반영한다 */
      if(box && hide && !box.hidden) box.hidden = hide;
      /* footer links + version */
      var foot = v310El('v287CommFoot');
      if(foot && !v310El('v310CommFootLinks')){
        var links = document.createElement('div'); links.className = 'footlinks'; links.id = 'v310CommFootLinks';
        links.innerHTML = '<button type="button" class="footlink footmail" id="v310CommMail">이메일</button>'
          + '<a class="footlink" id="v310CommAd" href="mailto:junbeesupport@gmail.com?subject=June%20bee%20Sponsor%20Inquiry" rel="noopener">광고 · 협찬 문의</a>'
          + '<button type="button" class="footlink footpro" id="v310CommPro">Pro</button>';
        var ver = v310El('v287CommVer');
        if(ver && ver.parentNode === foot) foot.insertBefore(links, ver); else foot.appendChild(links);
        var mail = v310El('v310CommMail');
        if(mail) mail.addEventListener('click', function(){ v310OpenUrl('mailto:junbeesupport@gmail.com'); });
        var pro = v310El('v310CommPro');
        if(pro) pro.addEventListener('click', function(){ try{ var b = v310El('v240TrProLink') || v310El('aiTripProBtn'); if(b && b.click) b.click(); }catch(e){} });
      }
      if(foot){
        var src = v310El('aiTripVer');
        var tv = v310El('v287CommVer');
        if(tv && src){ var t = String(src.textContent || '').trim(); if(t && tv.textContent !== t) tv.textContent = t; }
      }
    }catch(e){}
  }
  function v310StartCommunitySync(){
    try{
      v310PatchCommunityI18n();
      /* v313 ⚡ 커뮤니티 모달 안 변경만 100ms 한 번으로 합치고, 모달이 닫혀 있으면 건너뛴다 */
      var commTmr = 0;
      function commSoon(){
        if(typeof v313Hidden === 'function' && v313Hidden('v310CommObs')) return;
        if(commTmr) clearTimeout(commTmr);
        commTmr = setTimeout(function(){ commTmr = 0; try{ v310SyncCommBar(); }catch(e0){} }, 100);
      }
      var box = v310El('v291CommBaseBar');
      if(box && typeof MutationObserver === 'function'){
        var mo = new MutationObserver(commSoon);
        mo.observe(box, { childList:true, subtree:true });
      }
      var cm = v310El('v276CommModal');
      if(cm && typeof MutationObserver === 'function'){
        var mo2 = new MutationObserver(commSoon);
        mo2.observe(cm, { attributes:true, subtree:true, attributeFilter:['hidden'], childList:true });
      }
      v310SyncCommBar();
      setInterval(function(){
        try{
          if(typeof v313Hidden === 'function' && v313Hidden('v310CommPoll')) return;
          var cm1 = v310El('v276CommModal'); if(!cm1 || cm1.hidden) return;
          v310PatchCommunityI18n(); v310SyncCommBar();
        }catch(e0){}
      }, 2500);
    }catch(e){}
  }

  /* ===================== A10 🎁 제휴 특가 개편 ===================== */
  var V310_DEAL_CATS = [
    { id:'all', k:'catAll', ic:'🎁' },
    { id:'hotel', k:'catHotel', ic:'🏨' },
    { id:'flight', k:'catFlight', ic:'✈️' },
    { id:'food', k:'catFood', ic:'🍽️' },
    { id:'esim', k:'catEsim', ic:'📶' },
    { id:'tour', k:'catTour', ic:'🎟️' },
    { id:'transport', k:'catTransport', ic:'🚕' },
    { id:'insurance', k:'catInsurance', ic:'🛡️' },
    { id:'spa', k:'catSpa', ic:'💆' },
    { id:'shop', k:'catShop', ic:'🛍️' },
    { id:'lounge', k:'catLounge', ic:'🧳' }
  ];
  var v310DealsCat = 'all';
  function v310DealsEnc(s){ try{ return encodeURIComponent(String(s == null ? '' : s).trim()); }catch(e){ return ''; } }
  function v310DealsRows(cat, city, date, q){
    var c = String(city || '').trim() || 'Bangkok';
    var ce = v310DealsEnc(c), qe = v310DealsEnc(q || '');
    var d = String(date || '').replace(/[^0-9-]/g, '');
    var qs = q ? ('&keyword=' + qe) : '';
    var dateQ = d ? ('&checkIn=' + d) : '';
    function g(url){ return d ? url + dateQ : url; }
    var rows = {
      hotel: [
        { ic:'🏨', nm:'Agoda', sub: c + (d ? (' · ' + d) : '') + ' 호텔 최저가 검색', url: g('https://www.agoda.com/search?city=' + ce + qs) },
        { ic:'🏨', nm:'Booking.com', sub: c + ' 호텔 · 무료취소 찾기', url: g('https://www.booking.com/searchresults.html?ss=' + ce + (q ? ('&keyword=' + qe) : '')) }
      ],
      flight: [
        { ic:'✈️', nm:'Google Flights', sub: '항공권 실시간 요금 비교', url: g('https://www.google.com/travel/flights?q=' + v310DealsEnc('Flights to ' + c + (q ? ' ' + q : ''))) },
        { ic:'✈️', nm:'Skyscanner', sub: '항공권 최저가 달력 검색', url: 'https://www.skyscanner.net/transport/flights-to/' + v310DealsEnc(c.toLowerCase()) + '/' }
      ],
      food: [
        { ic:'🍽️', nm:'Google Maps 맛집', sub: c + ' 식당 · 평점 순', url: 'https://www.google.com/maps/search/' + v310DealsEnc(c + ' restaurants' + (q ? ' ' + q : '')) },
        { ic:'🍽️', nm:'Michelin Guide', sub: c + ' 미슐랭 식당', url: 'https://guide.michelin.com/en/search?q=' + ce }
      ],
      esim: [
        { ic:'📶', nm:'Airalo eSIM', sub: c + ' eSIM 데이터 요금제', url: 'https://www.airalo.com/' },
        { ic:'📶', nm:'Klook eSIM', sub: c + ' 유심·eSIM', url: 'https://www.klook.com/search/?query=' + v310DealsEnc(c + ' esim' + (q ? ' ' + q : '')) }
      ],
      tour: [
        { ic:'🎟️', nm:'Klook 투어·티켓', sub: c + ' 투어 · 입장권', url: 'https://www.klook.com/search/?query=' + v310DealsEnc(c + ' ' + (q || 'tours tickets')) },
        { ic:'🎟️', nm:'GetYourGuide', sub: c + ' 투어 · 액티비티', url: 'https://www.getyourguide.com/s/?q=' + v310DealsEnc(c + ' ' + (q || '')) }
      ],
      transport: [
        { ic:'🚕', nm:'12Go Asia', sub: c + ' 공항 이동 · 버스·기차·페리', url: 'https://12go.asia/en?z=' + ce },
        { ic:'🚕', nm:'Rome2rio', sub: c + ' 교통 경로·요금 비교', url: 'https://www.rome2rio.com/s/' + ce }
      ],
      insurance: [
        { ic:'🛡️', nm:'SafetyWing', sub: '여행자보험 · 구독형', url: 'https://safetywing.com/' },
        { ic:'🛡️', nm:'World Nomads', sub: '해외여행자보험 견적', url: 'https://www.worldnomads.com/' }
      ],
      spa: [
        { ic:'💆', nm:'Klook 마사지·스파', sub: c + ' 마사지 · 스파 예약', url: 'https://www.klook.com/search/?query=' + v310DealsEnc(c + ' massage spa ' + (q || '')) },
        { ic:'💆', nm:'Google Maps 스파', sub: c + ' 스파 · 사우나 평점 순', url: 'https://www.google.com/maps/search/' + v310DealsEnc(c + ' massage spa') }
      ],
      shop: [
        { ic:'🛍️', nm:'Klook 쿠폰·액티비티', sub: c + ' 쇼핑·쿠폰', url: 'https://www.klook.com/search/?query=' + v310DealsEnc(c + ' shopping coupon ' + (q || '')) },
        { ic:'🛍️', nm:'ShopBack', sub: '쇼핑 캐시백·쿠폰', url: 'https://www.shopback.com/' }
      ],
      lounge: [
        { ic:'🧳', nm:'DragonPass 라운지', sub: '공항 라운지 이용권', url: 'https://www.dragonpass.com/' },
        { ic:'🧳', nm:'Radical Storage 짐보관', sub: c + ' 짐보관소 검색', url: 'https://radicalstorage.com/' + ce }
      ]
    };
    var out = [];
    if(cat === 'all'){
      for(var id in rows){ if(Object.prototype.hasOwnProperty.call(rows, id)){ var r0 = rows[id][0]; out.push({ ic:r0.ic, nm:r0.nm, sub:r0.sub, url:r0.url }); } }
    } else if(rows[cat]){ out = rows[cat].slice(); }
    return out;
  }
  function v310DealsPaint(){
    var box = v310El('v310Deals'); if(!box) return false;
    var city = String((v310El('v310DealsCity') || {}).value || '').trim();
    var date = String((v310El('v310DealsDate') || {}).value || '');
    var q = String((v310El('v310DealsQ') || {}).value || '').trim();
    try{ if(city) localStorage.setItem('v310_deals_city', city); }catch(e){}
    var chips = box.querySelector ? box.querySelector('#v310DealsChips') : null;
    if(chips){
      var ch = '';
      for(var i = 0; i < V310_DEAL_CATS.length; i++){
        var c0 = V310_DEAL_CATS[i];
        ch += '<button type="button" class="v310dChat' + (c0.id === v310DealsCat ? ' on' : '') + '" data-v310-cat="' + c0.id + '">' + v310Esc(v310T(c0.k)) + '</button>';
      }
      chips.innerHTML = ch;
    }
    var list = box.querySelector ? box.querySelector('#v310DealsList') : null;
    if(list){
      var rows = v310DealsRows(v310DealsCat, city, date, q);
      var h = '';
      if(!rows.length){ h = '<div class="v310dEmpty">' + v310Esc(v310T('dealsEmpty')) + '</div>'; }
      for(var r = 0; r < rows.length; r++){
        var w = rows[r];
        h += '<a class="v310dRow" data-v310-deal="1" href="' + v310Esc(w.url) + '" rel="noopener nofollow" target="_blank">'
          + '<span class="ic" aria-hidden="true">' + w.ic + '</span>'
          + '<span class="tx"><span class="nm">' + v310Esc(w.nm) + '</span><span class="sub">' + v310Esc(w.sub) + '</span></span>'
          + '<span class="v310dBadge">' + v310Esc(v310T('dealsSponsored')) + '</span></a>';
      }
      list.innerHTML = h;
    }
    return true;
  }
  function v310DealsEnsure(){
    var card = v310El('v276CommCard'); if(!card) return null;
    var box = v310El('v310Deals');
    if(box) return box;
    box = document.createElement('div'); box.id = 'v310Deals'; box.hidden = true;
    var savedCity = ''; try{ savedCity = localStorage.getItem('v310_deals_city') || ''; }catch(e){}
    if(!savedCity){ try{ if(window.v291 && v291.commFilterCity) savedCity = String(v291.commFilterCity() || ''); }catch(e0){} }
    box.innerHTML = '<div class="v310dHead"><button type="button" class="v310dBack" id="v310DealsBack">← 돌아가기</button><h4>' + v310Esc(v310T('dealsTitle')) + '</h4></div>'
      + '<div class="v310dSearchRow">'
      + '<input id="v310DealsCity" type="text" autocomplete="off" placeholder="' + v310Esc(v310T('dealsCountry')) + '" aria-label="' + v310Esc(v310T('dealsCountry')) + '" value="' + v310Esc(savedCity) + '">'
      + '<input id="v310DealsDate" type="date" aria-label="' + v310Esc(v310T('dealsDate')) + '">'
      + '<button type="button" class="v310dGo" id="v310DealsGo">' + v310Esc(v310T('dealsSearchBtn')) + '</button>'
      + '</div>'
      + '<div class="v310dQRow"><input id="v310DealsQ" type="search" autocomplete="off" placeholder="' + v310Esc(v310T('dealsSearchPh')) + '" aria-label="' + v310Esc(v310T('dealsSearchPh')) + '"></div>'
      + '<div class="v310dChips" id="v310DealsChips"></div>'
      + '<div class="v310dList" id="v310DealsList"></div>'
      + '<p class="v310dNote">' + v310Esc(v310T('dealsNote')) + '</p>';
    var foot = v310El('v287CommFoot');
    if(foot && foot.parentNode === card) card.insertBefore(box, foot); else card.appendChild(box);
    v310On(box.querySelector('#v310DealsBack'), 'click', v310DealsClose);
    v310On(box.querySelector('#v310DealsGo'), 'click', function(){ v310DealsPaint(); var first = box.querySelector ? box.querySelector('#v310DealsList a.v310dRow') : null; if(first){ var u = first.getAttribute('href'); if(u) v310OpenUrl(u); } });
    v310On(box.querySelector('#v310DealsChips'), 'click', function(ev){
      var b = v310Closest(ev && ev.target, '[data-v310-cat]'); if(!b) return;
      v310DealsCat = String(b.getAttribute('data-v310-cat') || 'all'); v310DealsPaint();
    });
    v310On(box.querySelector('#v310DealsList'), 'click', function(ev){
      var a = v310Closest(ev && ev.target, 'a.v310dRow'); if(!a) return;
      try{ if(ev.preventDefault) ev.preventDefault(); }catch(e0){}
      var u = String(a.getAttribute('href') || ''); if(u) v310OpenUrl(u);
    });
    v310On(box.querySelector('#v310DealsQ'), 'input', function(){ v310DealsPaint(); });
    return box;
  }
  function v310DealsOpen(){
    var box = v310DealsEnsure(); if(!box) return false;
    var ids = ['v276SharePanel', 'v276BoardPanel', 'v276QaPanel', 'v276BestPanel', 'v276SoonPanel', 'v310CommSet'];
    for(var i = 0; i < ids.length; i++){ var p = v310El(ids[i]); if(p) p.hidden = true; }
    var grid = v310El('v276Grid'); if(grid) grid.hidden = true;
    var sub = v310El('v276CommSub'); if(sub) sub.hidden = true;
    var nick = v310El('v276HubNickRow'); if(nick) nick.hidden = true;
    box.hidden = false;
    v310DealsPaint();
    try{ var card = v310El('v276CommCard'); if(card) card.scrollTop = 0; }catch(e){}
    v310SyncCommBar();
    return true;
  }
  function v310DealsClose(){
    var box = v310El('v310Deals'); if(box) box.hidden = true;
    var grid = v310El('v276Grid'); if(grid) grid.hidden = false;
    var sub = v310El('v276CommSub'); if(sub) sub.hidden = false;
    var nick = v310El('v276HubNickRow'); if(nick) nick.hidden = true;
    v310SyncCommBar();
    return true;
  }
  function v310StartDeals(){
    /* #v276IcoDeals 클릭을 v276SoonPanel 대신 우리 패널로 */
    v310On(document, 'click', function(ev){
      var n = ev && ev.target, d = 0, hit = false;
      while(n && d < 8){ try{ if(n.id === 'v276IcoDeals'){ hit = true; break; } }catch(e0){} n = n.parentNode; d++; }
      if(!hit) return;
      try{ if(ev.preventDefault) ev.preventDefault(); }catch(e1){}
      try{ if(ev.stopImmediatePropagation) ev.stopImmediatePropagation(); }catch(e2){}
      try{ if(ev.stopPropagation) ev.stopPropagation(); }catch(e3){}
      v310DealsOpen();
    }, true);
    /* 반대기/다른 패널 전환 시 제휴 패널 숨기기 */
    v310On(document, 'click', function(ev){
      var t = ev && ev.target;
      if(v310Closest(t, '#v310Deals')) return;
      var box = v310El('v310Deals'); if(!box || box.hidden) return;
      if(t && t.id === 'v276IcoDeals') return;
      if(v310Closest(t, '.v276back')) box.hidden = true;
    }, false);
    try{ var d0 = v310El('v310DealsIcoBadge'); if(d0) d0.style.display = 'none'; }catch(e){}
  }

  /* ===================== A11 ?sos=1 SOS 위젯 1탭 긴급 액션 화면 ===================== */
  var V310_EMERG_NUM = { TH:['191','1669'], JP:['110','119'], VN:['113','115'], TW:['110','119'], CN:['110','120'], PH:['911','911'], SG:['999','995'], US:['911','911'], KR:['112','119'], MY:['999','999'], ID:['110','118'], HK:['999','999'] };
  var v310SosAutoDialed = false, v310SosOpen = false;
  function v310EmerCc(){
    try{ var cc = (typeof window.v291BaseCc === 'function') ? String(window.v291BaseCc() || '') : ''; if(cc) return cc.toUpperCase(); }catch(e){}
    try{ var t = v310MeetTicketValid(); if(t && t.cc) return String(t.cc).toUpperCase(); }catch(e2){}
    try{ var e = (window['안내']); void e; }catch(e3){}
    return 'TH';
  }
  function v310SosEl(){
    var m = v310El('v310Sos');
    if(m) return m;
    m = document.createElement('div'); m.id = 'v310Sos'; m.hidden = true; m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'true');
    m.innerHTML = '<div class="v310sTop"><h3 id="v310SosTitle"></h3><button type="button" class="v310sSafe" id="v310SosSafe"></button></div>'
      + '<button type="button" class="v310sBig" id="v310SosSms"></button>'
      + '<div class="v310sGrid"><button type="button" id="v310SosSiren"></button><button type="button" id="v310SosCall"></button></div>'
      + '<div class="v310sState"><div id="v310SosTrackTx"></div><div id="v310SosDialogTx"></div></div>'
      + '<p class="v310sNote" id="v310SosNoteTx"></p>'
      + '<p class="v310sPinTip" id="v310SosPinTx"></p>';
    document.body.appendChild(m);
    v310On(m.querySelector('#v310SosSafe'), 'click', v310SosSafeClose);
    v310On(m.querySelector('#v310SosSms'), 'click', v310SosSendSms);
    v310On(m.querySelector('#v310SosSiren'), 'click', v310SosSirenToggle);
    v310On(m.querySelector('#v310SosCall'), 'click', v310SosCallEmergency);
    return m;
  }
  function v310SosToast(m){
    var t = v310El('v310SosToast');
    if(!t){ t = document.createElement('div'); t.id = 'v310SosToast'; t.hidden = true; document.body.appendChild(t); }
    t.textContent = String(m || ''); t.hidden = false;
    try{ clearTimeout(t._t310); t._t310 = setTimeout(function(){ t.hidden = true; }, 2600); }catch(e){}
  }
  function v310SosPaint(){
    var m = v310El('v310Sos'); if(!m) return false;
    function tx(id, v){ var e = v310El(id); if(e) e.textContent = v; }
    tx('v310SosTitle', v310T('sosTitle'));
    tx('v310SosSafe', v310T('safe'));
    tx('v310SosSms', v310T('sosSms'));
    var sb = v310El('v310SosSiren'); if(sb){ var on = false; try{ on = !!(window.jb221 && jb221.sirenOn && jb221.sirenOn()); }catch(e){} sb.textContent = on ? v310T('sosSirenStop') : v310T('sosSiren'); if(sb.classList) sb.classList.toggle('on', on); }
    tx('v310SosCall', v310T('sosEmergency'));
    var tr = false; try{ tr = !!(window.jb220 && jb220.stateNow && jb220.stateNow()); }catch(e2){}
    tx('v310SosTrackTx', tr ? v310T('sosTracking') : v310T('sosTrackOff'));
    var db = v310El('dialogBtn'); var dOn = !!(db && db.classList && db.classList.contains('on'));
    tx('v310SosDialogTx', dOn ? v310T('sosAutoOn') : '🎙️ …');
    tx('v310SosNoteTx', v310T('sosNotice'));
    tx('v310SosPinTx', v310T('sosPinTip'));
    return true;
  }
  function v310SosStartTrack(){
    var jb = window.jb220; if(!jb) return false;
    try{ if(typeof jb.setAllow === 'function') jb.setAllow(true); if(jb.paintCard) jb.paintCard(); }catch(e){}
    try{
      if(jb.stateNow && jb.stateNow()){ if(jb.loopStart) jb.loopStart(); v310SosPaint(); return true; }
    }catch(e0){}
    var online = true; try{ online = !jb.online || jb.online(); }catch(e1){}
    if(!online){ v310SosPaint(); return false; }
    try{
      if(jb.postJson){
        jb.postJson('/sos-start', { ts:Date.now() }).then(function(r){
          var b = (r && r.body) || {};
          if(!r || !r.ok || !b.ok || !b.id || !b.writeToken) return;
          var trackUrl = String(b.trackUrl || ('https://june-bee-ai.junseongwon544.workers.dev/sos-track?id=' + encodeURIComponent(b.id)));
          try{
            jb.writeState({ id:String(b.id), writeToken:String(b.writeToken), trackUrl:trackUrl, startedAt:Date.now(), expiresAt:Number(b.expiresAt) || (Date.now() + 24 * 3600 * 1000), active:true });
            if(jb.paintBanners) jb.paintBanners();
            if(jb.loopStart) jb.loopStart();
            if(jb.pingCycle) jb.pingCycle();
          }catch(e2){}
          v310SosPaint();
        }, function(){});
      }
    }catch(e3){}
    return true;
  }
  function v310SosSendSms(){
    var em = null; try{ em = window.jb215.emergGet(); }catch(e){}
    var numbers = ''; try{ numbers = window.jb215.smsNumbers(em && em.contacts); }catch(e2){}
    if(!numbers){ v310SosToast(v310T('sosNoContacts')); return false; }
    var msg = (em && em.custom ? em.msg : (em && em.dflt)) || '';
    var st = null; try{ st = window.jb220.stateNow(); }catch(e3){}
    var trackUrl = (st && st.trackUrl) ? String(st.trackUrl) : '';
    function send(lat, lon){
      var text = '';
      try{ text = window.jb215.buildSosText(msg, lat, lon, '', trackUrl); }catch(e0){ text = msg; }
      var ok = false;
      try{ if(window.AndroidNative && typeof window.AndroidNative.openSms === 'function') ok = !!window.AndroidNative.openSms(numbers, text); }catch(e1){}
      if(!ok){ try{ var u = window.jb215.smsUrl(numbers, text); ok = v310OpenUrl(u); }catch(e2){} }
      if(ok) v310SosToast('📨 ✓');
    }
    if(typeof navigator !== 'undefined' && navigator.geolocation && navigator.geolocation.getCurrentPosition){
      var done = false; var g = setTimeout(function(){ if(!done){ done = true; send(null, null); } }, 4500);
      try{ navigator.geolocation.getCurrentPosition(function(p){ if(done) return; done = true; try{ clearTimeout(g); }catch(e0){} var c = (p && p.coords) || {}; send(c.latitude, c.longitude); }, function(){ if(done) return; done = true; try{ clearTimeout(g); }catch(e1){} send(null, null); }, { enableHighAccuracy:true, timeout:4000, maximumAge:60000 }); }catch(e2){ if(!done){ done = true; try{ clearTimeout(g); }catch(e3){} send(null, null); } }
    } else send(null, null);
    return true;
  }
  function v310SosSirenToggle(){
    var jb = window.jb221; if(!jb) return false;
    var on = false; try{ on = !!jb.sirenOn(); }catch(e){}
    try{ if(on) jb.sirenStop(); else jb.sirenStart(); }catch(e2){}
    v310SosPaint();
    return true;
  }
  function v310SosCallEmergency(){
    var cc = v310EmerCc(); var nums = V310_EMERG_NUM[cc] || ['112','112'];
    var n = nums[0];
    try{ if(window.jbSos && typeof window.jbSos.call === 'function'){ window.jbSos.call(n); return true; } }catch(e){}
    v310OpenUrl('tel:' + n); return true;
  }
  function v310SosSafeClose(){
    try{ if(window.jb221 && jb221.sirenOn && jb221.sirenOn() && jb221.sirenStop) jb221.sirenStop(); }catch(e){}
    try{ if(window.jb220 && typeof window.jb220.stopTrack === 'function'){ window.jb220.stopTrack(true); } }catch(e2){}
    try{ if(v310SosAutoDialed){ var db = v310El('dialogBtn'); if(db && db.classList && db.classList.contains('on') && db.click) db.click(); v310SosAutoDialed = false; } }catch(e3){}
    try{ if(window.jbSos && typeof window.jbSos.close === 'function') window.jbSos.close(); }catch(e4){}
    try{ var em = v310El('v220PinModal'); if(em) em.hidden = true; }catch(e5){}
    var m = v310El('v310Sos'); if(m) m.hidden = true;
    v310SosOpen = false;
    v310SosToast(v310T('sosStopped'));
    return true;
  }
  function v310SosActionOpen(){
    try{ if(typeof window.jbSplashHide === 'function') window.jbSplashHide(); }catch(e){}
    try{ var a = v310El('jbSplash'); if(a) a.hidden = true; }catch(e0){}
    try{ var b = v310El('v271TrManual'); if(b) b.hidden = true; }catch(e1){}
    try{ var c = v310El('v271AsstManual'); if(c) c.hidden = true; }catch(e2){}
    try{ var d = v310El('v265First'); if(d) d.hidden = true; }catch(e3){}
    try{ if(window.jbSos && typeof window.jbSos.close === 'function') window.jbSos.close(); }catch(e4){}
    var m = v310SosEl(); m.hidden = false; v310SosOpen = true;
    /* ③ 자동 대화 모드(음성 SOS 대기) 자동 ON */
    try{
      var db = v310El('dialogBtn');
      if(db && db.classList && !db.classList.contains('on') && db.click){ db.click(); v310SosAutoDialed = true; }
    }catch(e5){}
    /* ③ 위치 추적 자동 ON (폰 안에서만: 좌표를 상대에게 보내지 않고 SOS 추적 세션만 연다) */
    v310SosStartTrack();
    v310SosPaint();
    try{ setTimeout(v310SosPaint, 500); setTimeout(v310SosPaint, 1800); }catch(e6){}
    return true;
  }
  function v310PatchSosNoPinPin(){
    /* A11: 추적 중지할 때 지문/PIN 미설정이면 강제 생성 팝업을 띄우지 않고 바로 중지 + 평상시 설정 유도 */
    function noPinStop(ev){
      var jb = window.jb220; if(!jb) return;
      var hasPin = false; try{ hasPin = !!jb.savedPin(); }catch(e){ hasPin = true; }
      if(hasPin) return;
      try{ if(ev.preventDefault) ev.preventDefault(); }catch(e1){}
      try{ if(ev.stopImmediatePropagation) ev.stopImmediatePropagation(); }catch(e2){}
      try{ if(ev.stopPropagation) ev.stopPropagation(); }catch(e3){}
      try{ jb.stopTrack(true); }catch(e4){}
      v310Toast(v310T('sosPinMissingStop'));
    }
    var b1 = v310El('v220TrackStopBtnSos'), b2 = v310El('v220TrackStopBtnAi');
    if(b1) v310On(b1, 'click', noPinStop, true);
    if(b2) v310On(b2, 'click', noPinStop, true);
    try{
      var jb = window.jb220;
      if(jb && typeof jb.stopOpen === 'function' && !jb.__v310pinPatch){
        jb.__v310pinPatch = true;
        var orig = jb.stopOpen;
        jb.stopOpen = function(){
          var hasPin = false; try{ hasPin = !!jb.savedPin(); }catch(e){ hasPin = true; }
          if(!hasPin){ try{ jb.stopTrack(true); }catch(e0){} v310Toast(v310T('sosPinMissingStop')); return true; }
          return orig.apply(jb, arguments);
        };
      }
    }catch(e5){}
  }
  function v310StartSosAction(){
    v310PatchSosNoPinPin();
    /* 네이티브 바로가기 호출 창구를 우리 긴급 액션 화면으로 */
    try{
      var wrap = function(){ return v310SosActionOpen(); };
      window.v280OpenSosFromShortcut = wrap;
      if(window.jb280) window.jb280.openSosFromShortcut = wrap;
    }catch(e){}
    var q = ''; try{ q = String(location.search || ''); }catch(e0){}
    var hash = ''; try{ hash = String(location.hash || ''); }catch(e1){}
    if(/(?:^|[?&])sos=1(?:&|$)/.test(q) || /[?#&]sos=1(?:&|$)/.test(hash)){
      setTimeout(function(){ try{ v310SosActionOpen(); }catch(e2){} }, 60);
      setTimeout(function(){ try{ if(v310SosOpen) v310SosPaint(); }catch(e3){} }, 500);
    }
  }

  /* ===================== B1 커뮤니티 설정 ===================== */
  function v310CommSettingsEnsure(){
    var card = v310El('v276CommCard'); if(!card) return null;
    var box = v310El('v310CommSet');
    if(box) return box;
    box = document.createElement('div'); box.id = 'v310CommSet'; box.hidden = true;
    box.innerHTML = '<div class="v310csHead"><button type="button" class="v310dBack" id="v310CommSetBack">← 돌아가기</button><h4>' + v310Esc(v310T('commSettings')) + '</h4></div>'
      + '<div class="v310csCard"><h5>' + v310Esc(v310T('modeTitle')) + '</h5>'
      + '<div class="v310csMode"><button type="button" id="v310ModeTr">' + v310Esc(v310T('modeTranslator')) + '</button><button type="button" id="v310ModeAs" data-asst="1">' + v310Esc(v310T('modeAssistant')) + '</button></div></div>'
      + '<div class="v310csCard"><h5>' + v310Esc(v310T('idTitle')) + '</h5><div class="v310csRow"><input id="v310CommNick" type="text" maxlength="16" autocomplete="off" placeholder="' + v310Esc(v310T('idPh')) + '"><button type="button" id="v310CommNickSave">' + v310Esc(v310T('save')) + '</button></div></div>'
      + '<div class="v310csCard"><h5>' + v310Esc(v310T('accountTitle')) + '</h5><p class="v310csNote">' + v310Esc(v310T('accountDesc')) + '</p><button type="button" class="v310csBtn" id="v310AccountBtn">' + v310Esc(v310T('accountBtn')) + '</button><p class="v310csDone" id="v310AccountDone" hidden></p></div>';
    var foot = v310El('v287CommFoot');
    if(foot && foot.parentNode === card) card.insertBefore(box, foot); else card.appendChild(box);
    v310On(box.querySelector('#v310CommSetBack'), 'click', v310CommSettingsClose);
    v310On(box.querySelector('#v310ModeTr'), 'click', function(){
      try{ if(window.jb285 && typeof jb285.swipeMode === 'function' && jb285.swipeMode() !== 'translator' && jb285.modeToggle) jb285.modeToggle(); }catch(e){}
      v310CommSettingsPaint();
    });
    var asBtn = box.querySelector('[data-asst]');
    if(asBtn) v310On(asBtn, 'click', function(){
      try{ if(window.jb285 && typeof jb285.swipeMode === 'function' && jb285.swipeMode() !== 'assistant' && jb285.modeToggle) jb285.modeToggle(); }catch(e){}
      v310CommSettingsPaint();
    });
    v310On(box.querySelector('#v310CommNickSave'), 'click', function(){
      var inp = v310El('v310CommNick'); var v = inp ? String(inp.value || '').trim() : '';
      var ok = false; try{ ok = !!(window.jb276 && window.jb276.nickSave && window.jb276.nickSave(v)); }catch(e){}
      v310Toast(v310T(ok ? 'idSaved' : 'idPh'));
      if(ok){ try{ if(window.v290SavedToast) window.v290SavedToast(); }catch(e2){} }
    });
    v310On(box.querySelector('#v310AccountBtn'), 'click', function(){
      try{
        var uid = (window.jb276 && window.jb276.ensureUid) ? String(window.jb276.ensureUid() || '') : '';
        var nick = (window.jb276 && window.jb276.nickLoad) ? String(window.jb276.nickLoad() || '') : '';
        var o = { uid:uid, nick:nick, ah:(window.jb276 && window.jb276.uidHash ? window.jb276.uidHash(uid) : ''), at:Date.now() };
        localStorage.setItem('jb310_comm_account_v1', JSON.stringify(o));
        v310CommSettingsPaint();
        v310Toast(v310T('accountDone'));
      }catch(e){}
    });
    return box;
  }
  function v310CommSettingsPaint(){
    var box = v310El('v310CommSet'); if(!box) return false;
    var mode = 'translator';
    try{ mode = (window.jb285 && typeof jb285.swipeMode === 'function') ? jb285.swipeMode() : 'translator'; }catch(e){}
    var bTr = v310El('v310ModeTr'), bAs = v310El('v310ModeAs');
    if(bTr){ try{ bTr.classList.toggle('on', mode !== 'assistant'); bTr.setAttribute('aria-pressed', mode !== 'assistant' ? 'true' : 'false'); }catch(e2){} }
    if(bAs){ try{ bAs.classList.toggle('on', mode === 'assistant'); bAs.setAttribute('aria-pressed', mode === 'assistant' ? 'true' : 'false'); }catch(e3){} }
    var inp = v310El('v310CommNick');
    if(inp){ try{ var nick = (window.jb276 && jb276.nickLoad) ? String(jb276.nickLoad() || '') : ''; if(document.activeElement !== inp) inp.value = nick; }catch(e4){} }
    var done = v310El('v310AccountDone');
    if(done){
      var acc = null; try{ acc = JSON.parse(localStorage.getItem('jb310_comm_account_v1') || 'null'); }catch(e5){}
      if(acc && acc.nick){ done.hidden = false; done.textContent = v310T('accountDone') + ' · ' + acc.nick + ' (' + String(acc.ah || '').slice(0, 4) + '…)'; }
      else done.hidden = true;
    }
    return true;
  }
  function v310CommSettingsOpen(){
    var box = v310CommSettingsEnsure(); if(!box) return false;
    var ids = ['v276SharePanel', 'v276BoardPanel', 'v276QaPanel', 'v276BestPanel', 'v276SoonPanel', 'v310Deals'];
    for(var i = 0; i < ids.length; i++){ var p = v310El(ids[i]); if(p) p.hidden = true; }
    var grid = v310El('v276Grid'); if(grid) grid.hidden = true;
    var sub = v310El('v276CommSub'); if(sub) sub.hidden = true;
    var nick = v310El('v276HubNickRow'); if(nick) nick.hidden = true;
    box.hidden = false;
    v310CommSettingsPaint();
    v310SyncCommBar();
    try{ var card = v310El('v276CommCard'); if(card) card.scrollTop = 0; }catch(e){}
    return true;
  }
  function v310CommSettingsClose(){
    var box = v310El('v310CommSet'); if(box) box.hidden = true;
    var grid = v310El('v276Grid'); if(grid) grid.hidden = false;
    var sub = v310El('v276CommSub'); if(sub) sub.hidden = false;
    v310SyncCommBar();
    return true;
  }
  function v310StartCommSettings(){
    var head = null;
    try{ var t = v310El('v276CommTitle'); head = t ? t.parentNode : null; }catch(e){}
    if(head && !v310El('v276CommSetBtn')){
      var b = document.createElement('button'); b.type = 'button'; b.id = 'v276CommSetBtn'; b.textContent = '⚙️';
      b.setAttribute('aria-label', v310T('commSettings')); b.title = v310T('commSettings');
      var cl = v310El('v276CommClose');
      if(cl && cl.parentNode === head) head.insertBefore(b, cl); else head.appendChild(b);
      b.addEventListener('click', function(ev){ try{ if(ev.preventDefault) ev.preventDefault(); ev.stopPropagation(); }catch(e0){} v310CommSettingsOpen(); });
    }
  }

  /* ===================== B2 낙서장 ⌨️ 타이핑 ===================== */
  var v310PadTypeOn = false;
  function v310PadPair(){
    var sl = 'ko', tl = 'en';
    try{ sl = String(localStorage.getItem('sl_v1') || 'ko'); tl = String(localStorage.getItem('tl_v1') || 'en'); }catch(e){}
    if(!sl || sl === 'auto') sl = 'ko';
    if(!tl || tl === 'auto') tl = 'en';
    if(sl === tl) tl = (sl === 'ko') ? 'en' : 'ko';
    return [sl, tl];
  }
  function v310PadTypeEnsure(){
    var wrap = v310El('padWrap'); if(!wrap) return null;
    var box = v310El('v310PadTypeBox');
    if(box) return box;
    box = document.createElement('div'); box.id = 'v310PadTypeBox'; box.hidden = true;
    box.innerHTML = '<textarea id="v310PadTypeInput" placeholder="' + v310Esc(v310T('padTypePh')) + '" aria-label="' + v310Esc(v310T('padType')) + '"></textarea>'
      + '<div id="v310PadTypeRes" style="min-height:22px;font-size:14px;font-weight:900;color:#7c2d12;white-space:pre-wrap;line-height:1.45"></div>'
      + '<div class="v310ptRow"><button type="button" id="v310PadTypeTr">' + v310Esc(v310T('padTranslate')) + '</button><button type="button" class="ghost" id="v310PadTypeClose">' + v310Esc(v310T('close')) + '</button></div>';
    wrap.appendChild(box);
    v310On(box.querySelector('#v310PadTypeClose'), 'click', v310PadTypeToggle);
    v310On(box.querySelector('#v310PadTypeTr'), 'click', v310PadTypeTranslate);
    return box;
  }
  function v310PadTypeToggle(){
    var box = v310PadTypeEnsure(); if(!box) return false;
    v310PadTypeOn = !v310PadTypeOn;
    box.hidden = !v310PadTypeOn;
    var b = v310El('v310PadTypeBtn'); if(b){ try{ b.classList.toggle('on', v310PadTypeOn); }catch(e){} }
    if(v310PadTypeOn){ var ta = v310El('v310PadTypeInput'); try{ if(ta && ta.focus) ta.focus(); }catch(e2){} }
    return v310PadTypeOn;
  }
  function v310PadTypeTranslate(){
    var ta = v310El('v310PadTypeInput'); var res = v310El('v310PadTypeRes');
    var t = ta ? String(ta.value || '').trim() : '';
    if(!t){ if(res) res.textContent = v310T('padNeedText'); v310Toast(v310T('padNeedText')); return false; }
    if(typeof window.jbTranslateQ !== 'function'){ if(res) res.textContent = '…'; return false; }
    var pair = v310PadPair();
    var det = v310ScriptLang(t);
    var from = det || pair[0], to = pair[1];
    if(from === to) to = (from === 'ko') ? pair[1] : 'ko';
    if(res) res.textContent = '…';
    try{
      window.jbTranslateQ(t, from, to, true).then(function(tx){
        if(res) res.textContent = String(tx == null ? '' : tx);
      }, function(){
        if(res) res.textContent = '…';
      });
      return true;
    }catch(e){ if(res) res.textContent = '…'; return false; }
  }
  function v310StartPadTyping(){
    var tools = v310El('padTools'); if(!tools) return false;
    if(v310El('v310PadTypeBtn')) return true;
    var b = document.createElement('button'); b.type = 'button'; b.className = 'padtool'; b.id = 'v310PadTypeBtn';
    b.textContent = v310T('padType'); b.title = v310T('padType');
    var tr = v310El('padTrBtn');
    if(tr && tr.parentNode === tools) tools.insertBefore(b, tr); else tools.appendChild(b);
    b.addEventListener('click', v310PadTypeToggle);
    return true;
  }

  /* ===================== B3 방향 라벨 엇갈림 수정 ===================== */
  var v310DirSig = '';
  function v310DirectionTick(){
    try{
      if(typeof v313Hidden === 'function' && v313Hidden('v310DirectionTick')) return false;
      /* v314 ⇄ 자동 대화 모드 — 방향은 지금 듣는 차례(listenLang → 상대)가 기준이다.
         글씨 체계로 거꾸로 고치면 화면 속보와 엇갈리므로 v314AutoDirPaint 에 맡긴다 */
      if(typeof window.dialogOn !== 'undefined' && window.dialogOn && typeof window.v314AutoDirPaint === 'function'){
        return !!window.v314AutoDirPaint();
      }
      var ai0 = v310El('aiModal'); if(ai0 && !ai0.hidden) return false;
      var inp = v310El('input'), out = v310El('out'), tag = v310El('detectTag'), ol = v310El('outLang');
      if(!inp || !out || !tag) return false;
      var inTx = String(inp.value || '').trim(), outTx = String(out.textContent || '').trim();
      if(!inTx || !outTx || inTx === outTx) return false;
      if(out.classList && out.classList.contains('empty')) return false;
      var lb = String(tag.textContent || '').trim();
      if(!lb || lb === '번역 중…' || lb.indexOf('→') < 0) return false;
      var olTx = ol ? String(ol.textContent || '').trim() : '';
      var sig = inTx + '|' + outTx + '|' + lb + '|' + olTx;
      if(sig === v310DirSig) return false;
      var fix = v310FixDirection(inTx, outTx, lb, olTx);
      if(!fix.changed && fix.outName === olTx) { v310DirSig = sig; return false; }
      v310DirSig = sig;
      if(fix.changed){
        var newLb = fix.fromName + ' → ' + fix.toName;
        if(lb !== newLb) tag.textContent = newLb;
        /* 상단 바 언어 라벨도 실제 방향에 맞춘다 (자동 감지일 때는 그대로) */
        var sl = v310El('srcLabel'), tl2 = v310El('tgtLabel');
        if(sl && fix.fromName && String(sl.textContent || '').trim() !== fix.fromName && !/자동|auto/i.test(String(sl.textContent || ''))) sl.textContent = fix.fromName;
        if(tl2 && fix.toName && String(tl2.textContent || '').trim() !== fix.toName) tl2.textContent = fix.toName;
      }
      if(ol && fix.outName && olTx !== fix.outName && fix.to){ ol.textContent = fix.outName; }
      return true;
    }catch(e){ return false; }
  }
  function v310StartDirectionFix(){
    try{ setInterval(function(){ if(typeof window.v338PollSkip==='function' && window.v338PollSkip('v310DirectionTick')) return; v310DirectionTick(); }, 700); }catch(e){}
    try{
      var out = v310El('out');
      if(out && typeof MutationObserver === 'function'){
        /* v313 ⚡ 번역문 스트리밍 변경마다 즉시 실행하지 않고 120ms 한 번으로 합친다 */
        var dirTmr = 0;
        var mo = new MutationObserver(function(){
          if(dirTmr) return;
          dirTmr = setTimeout(function(){ dirTmr = 0; try{ v310DirectionTick(); }catch(e0){} }, 120);
        });
        mo.observe(out, { childList:true, characterData:true, subtree:true });
      }
    }catch(e2){}
  }

  /* ===================== B4 🪪 신분증 글씨 추출 + 복사 ===================== */
  function v310IdEnsure(){
    var card = v310El('vaultCardId'); if(!card) return null;
    var btn = v310El('v310IdExtractBtn');
    if(!btn){
      btn = document.createElement('button'); btn.type = 'button'; btn.id = 'v310IdExtractBtn'; btn.className = 'p168ghost';
      btn.textContent = v310T('idExtract');
      var save = v310El('v202IdSaveBtn');
      if(save && save.parentNode === card) card.insertBefore(btn, save.nextSibling); else card.appendChild(btn);
      btn.addEventListener('click', v310IdExtract);
    }
    var box = v310El('v310IdExtract');
    if(!box){
      box = document.createElement('div'); box.id = 'v310IdExtract'; box.hidden = true;
      box.innerHTML = '<p class="v310idHint">' + v310Esc(v310T('idHint')) + '</p>'
        + '<div class="v310idBox" id="v310IdTextBox"></div>'
        + '<button type="button" class="v310idCopy" id="v310IdCopyBtn">' + v310Esc(v310T('idCopy')) + '</button>';
      if(btn && btn.parentNode === card) card.insertBefore(box, btn.nextSibling); else card.appendChild(box);
      v310On(box.querySelector('#v310IdCopyBtn'), 'click', function(){
        var tb = v310El('v310IdTextBox'); var t = tb ? String(tb.textContent || '') : '';
        if(!t || t === v310T('idEmpty')){ v310Toast(v310T('copyEmpty')); return; }
        v310Copy(t); v310Toast(v310T('idCopied'));
      });
    }
    return box;
  }
  function v310IdExtract(){
    var box = v310IdEnsure(); if(!box) return false;
    var img = v310El('v202IdImg');
    var src = img ? String(img.getAttribute ? (img.getAttribute('src') || '') : (img.src || '')) : '';
    if(!src){ v310Toast(v310T('idNeedPhoto')); return false; }
    var tb = v310El('v310IdTextBox'); box.hidden = false;
    if(tb) tb.textContent = v310T('idBusy');
    if(typeof window.jbAiCall !== 'function'){ if(tb) tb.textContent = v310T('idEmpty'); return false; }
    var prompt = 'Read this ID card photo (Korean resident card, driver license, national ID or similar) for a traveler.'
      + ' Answer with ONLY one JSON object, no markdown, no code fence:'
      + ' {"kind":"card type","name":"full name","number":"card or license number","issueDate":"issue date or empty","expiryDate":"expiry date or empty","address":"address or empty"}'
      + ' IMPORTANT: NEVER read, mention or output the 6-digit distinguishing number printed at the bottom of the card (식별번호, standalone 6 digits). Omit that number completely from every field.'
      + ' Never invent values; use empty strings for unreadable fields.';
    try{
      window.jbAiCall(prompt, src, { maxTokens:260, timeoutMs:25000 }).then(function(raw){
        var s = String(raw || '').trim().replace(/^```[a-zA-Z]*\s*/, '').replace(/```\s*$/, '');
        var a = s.indexOf('{'), b = s.lastIndexOf('}'); if(a >= 0 && b > a) s = s.slice(a, b + 1);
        var o = null; try{ o = JSON.parse(s); }catch(e0){ o = null; }
        if(!o || typeof o !== 'object'){ if(tb) tb.textContent = v310T('idEmpty'); return; }
        var lines = [];
        function add(lab, val){
          var v = String(val == null ? '' : val).trim();
          if(!v) return;
          v = v310IdFilter(v);
          if(!v || /^\d{6}$/.test(v)) return;
          lines.push(lab + ': ' + v);
        }
        if(o.kind) add('종류', o.kind);
        add('이름', o.name); add('번호', o.number); add('발급일', o.issueDate); add('만료일', o.expiryDate); add('주소', o.address);
        var txt = v310IdFilter(lines.join('\n'));
        if(tb) tb.textContent = txt || v310T('idEmpty');
        try{ var nmInp = v310El('v202IdName'); if(nmInp && !String(nmInp.value || '').trim() && o.name){ nmInp.value = v310IdFilter(String(o.name)); } }catch(e1){}
      }, function(){ if(tb) tb.textContent = v310T('idEmpty'); });
      return true;
    }catch(e){ if(tb) tb.textContent = v310T('idEmpty'); return false; }
  }
  function v310StartIdExtract(){
    v310IdEnsure();
    setInterval(function(){
      try{
        /* v313 ⚡ 여권·신분증 보관함(#vaultModal)이 열려 있을 때만 DOM 보정 · 숨은 화면 skip */
        if(typeof v313Hidden === 'function' && v313Hidden('v310IdEnsure')) return;
        var vm = v310El('vaultModal'); if(!vm || vm.hidden) return;
        v310IdEnsure();
      }catch(e){}
    }, 2500);
  }

  /* ===================== B5/B6/B12 서류 업로드 검증 · 입국 QR 크롭 제거 · 비자 서류 ===================== */
  function v310ReadFile(file, cb){
    if(!file){ if(cb) cb(''); return false; }
    try{
      if(typeof FileReader === 'undefined'){ if(cb) cb(''); return false; }
      var fr = new FileReader();
      fr.onload = function(){
        var full = String(fr.result || '');
        if(!full){ if(cb) cb(''); return; }
        try{
          var im = new Image();
          im.onload = function(){
            try{
              var w = im.naturalWidth || im.width, h = im.naturalHeight || im.height;
              var mx = 1280; if(Math.max(w, h) <= mx){ if(cb) cb(full); return; }
              var k = mx / Math.max(w, h), cw = Math.round(w * k), ch = Math.round(h * k);
              var c = document.createElement('canvas'); c.width = cw; c.height = ch;
              var cx = c.getContext('2d'); cx.drawImage(im, 0, 0, cw, ch);
              if(cb) cb(String(c.toDataURL('image/jpeg', 0.84) || full));
            }catch(e0){ if(cb) cb(full); }
          };
          im.onerror = function(){ if(cb) cb(full); };
          im.src = full;
        }catch(e1){ if(cb) cb(full); }
      };
      fr.onerror = function(){ if(cb) cb(''); };
      fr.readAsDataURL(file);
      return true;
    }catch(e2){ if(cb) cb(''); return false; }
  }
  function v310DocWarnShow(card, msg, amberOn){
    var w = v310El('v310DocWarn');
    if(!card) return;
    if(!w){
      w = document.createElement('div'); w.id = 'v310DocWarn'; w.hidden = true;
      var head = card.querySelector ? card.querySelector('.p168cardhead') : null;
      if(head && head.parentNode === card) card.insertBefore(w, head.nextSibling); else card.insertBefore(w, card.firstChild);
    }
    w.textContent = String(msg || ''); w.hidden = !msg;
    if(w.style) w.style.borderColor = amberOn ? '#f59e0b' : '#ef4444';
  }
  function v310HideEntryRing(){ /* B6: AI 제목 읽기 초록 링 90% 멬춤 없이 바로 완료 */
    try{
      var r = v310El('v171EntryRing');
      if(r){ r.hidden = true; try{ r.style.display = 'none'; }catch(e){} var fg = v310El('v171EntryRingFg'); if(fg) fg.style.strokeDashoffset = '0'; }
    }catch(e2){}
  }
  function v310ClassifyImage(dataUrl, cb){
    if(typeof window.jbAiCall !== 'function'){ cb(null); return false; }
    var p = 'Classify this travel document photo by its content.'
      + ' Answer with ONLY one JSON object, no markdown: {"kind":"ticket"|"entry_qr"|"visa"|"other","label":"short label"}'
      + ' ticket = flight ticket, boarding pass, e-ticket, itinerary or barcode boarding pass.'
      + ' entry_qr = arrival card / immigration QR (Thailand TDAC, Visit Japan Web, Singapore SG Arrival Card, Taiwan TWAC, Malaysia MDAC, Philippines eTravel, etc.).'
      + ' visa = visa or e-permit approval document. other = unrelated photo (selfie, hotel, food, random screenshot, etc.).';
    try{
      var done = false;
      var guard = setTimeout(function(){ if(!done){ done = true; try{ cb(null); }catch(e0){} } }, 9000);
      window.jbAiCall(p, dataUrl, { maxTokens:90, timeoutMs:8000 }).then(function(raw){
        if(done) return; done = true; try{ clearTimeout(guard); }catch(e1){};
        var s = String(raw || '').trim().replace(/^```[a-zA-Z]*\s*/, '').replace(/```\s*$/, '');
        var a = s.indexOf('{'), b = s.lastIndexOf('}'); if(a >= 0 && b > a) s = s.slice(a, b + 1);
        var o = null; try{ o = JSON.parse(s); }catch(e2){ o = null; }
        var kind = (o && o.kind) ? String(o.kind).toLowerCase().trim() : '';
        if(kind === 'both'){ kind = 'ticket'; }
        cb(kind || null);
      }, function(){ if(done) return; done = true; try{ clearTimeout(guard); }catch(e3){}; cb(null); });
      return true;
    }catch(e4){ try{ cb(null); }catch(e5){}; return false; }
  }
  function v310SaveEntry(dataUrl, fname, fmime){
    try{ window.jb171.entryAdd(dataUrl, fname, fmime); }catch(e){}
    /* B6: 느린 여백 크롭·링 멬춤 없이 바로 저장을 보여 준다 */
    setTimeout(v310HideEntryRing, 450);
    setTimeout(v310HideEntryRing, 1200);
    try{ if(window.v238PreTripRefresh) setTimeout(window.v238PreTripRefresh, 1500); }catch(e2){}
  }
  function v310SaveTicketFile(file){
    try{ if(window.jb173b && typeof window.jb173b.ticketFile === 'function'){ window.jb173b.ticketFile(file); return; } }catch(e){}
  }
  function v310HandleDocFile(which, input){
    var f = input && input.files && input.files[0]; if(!f) return;
    var fname = String(f.name || ''), fmime = String(f.type || 'image/jpeg');
    var card = v310El(which === 'ticket' ? 'vaultCardTicket' : 'vaultCardEntry');
    v310DocWarnShow(card, v310T('docChecking'), true);
    v310ReadFile(f, function(dataUrl){
      if(!dataUrl){ v310DocWarnShow(card, ''); return; }
      v310ClassifyImage(dataUrl, function(kind){
        if(kind === null){
          /* AI 를 못 쓰는 상황(오프라인·키 없음·타임아웃)에는 막지 않고 원래 등록 흐름으로 */
          v310DocWarnShow(card, '');
          if(which === 'ticket') v310SaveTicketFile(f); else v310SaveEntry(dataUrl, fname, fmime);
          return;
        }
        var ok = (which === 'ticket') ? (kind === 'ticket') : (kind === 'entry_qr');
        if(!ok){
          v310DocWarnShow(card, '⚠️ ' + v310T('docWrong'), false);
          setTimeout(function(){ try{ v310Toast(v310T('docSkipped')); }catch(e){} }, 40);
          return;
        }
        v310DocWarnShow(card, '');
        if(which === 'ticket') v310SaveTicketFile(f); else v310SaveEntry(dataUrl, fname, fmime);
      });
    });
  }
  function v310StartDocVerify(){
    /* 항공권 ↔ 입국 QR 교차 업로드 차단 — 원래 change 핸들러보다 먼저(capture) 잡는다 */
    var map = { vaultEntryDocInput:'entry', vaultEntryDocCam:'entry', vaultEticketInput:'ticket', vaultEticketCam:'ticket' };
    v310On(document, 'change', function(ev){
      var t = ev && ev.target; if(!t || !t.id) return;
      var which = map[t.id]; if(!which) return;
      if(!t.files || !t.files[0]) return;
      if(typeof window.jbAiCall !== 'function') return;   /* AI 없으면 원래 흐름 그대로 */
      try{ if(ev.preventDefault) ev.preventDefault(); }catch(e0){}
      try{ if(ev.stopImmediatePropagation) ev.stopImmediatePropagation(); }catch(e1){}
      try{ if(ev.stopPropagation) ev.stopPropagation(); }catch(e2){}
      v310HandleDocFile(which, t);
      try{ t.value = ''; }catch(e3){}
    }, true);
    /* B6: 네이티브가 느리게 만드는 '전자입국신고 QR (자동 크롭)' 추가 저장은 무시 */
    function wrapEntrySaved(orig){
      if(typeof orig !== 'function' || orig.__v310wrap) return orig;
      var wrapped = function(dataUrl, name){
        var nm = String(name || '');
        if(nm.indexOf('자동 크롭') >= 0 || nm.indexOf('자동크롭') >= 0){ v310HideEntryRing(); return; }
        var r = orig.apply(this, arguments);
        v310HideEntryRing(); setTimeout(v310HideEntryRing, 500);
        return r;
      };
      wrapped.__v310wrap = true;
      try{ window.jb176EntryFileSaved = wrapped; }catch(e0){}
      try{ if(window.jb176) window.jb176.entryFileSaved = wrapped; }catch(e1){}
      return wrapped;
    }
    wrapEntrySaved(window.jb176EntryFileSaved);
    try{ var n = 0; var iv = setInterval(function(){ n++; if(wrapEntrySaved(window.jb176EntryFileSaved) && window.jb176EntryFileSaved && window.jb176EntryFileSaved.__v310wrap) clearInterval(iv); else if(n > 40) clearInterval(iv); }, 700); }catch(e2){}
  }
  function v310VisaDocsList(){
    try{ if(window.v305VisaDocs) return window.v305VisaDocs() || []; }catch(e){}
    try{
      var m = JSON.parse(localStorage.getItem('jb169_vault_meta_v1') || '{}') || {};
      var ds = m.entryDocs || [], out = [];
      for(var i = 0; i < ds.length; i++){ if(ds[i] && ds[i].visa) out.push(ds[i]); }
      return out;
    }catch(e2){ return []; }
  }
  function v310VisaUploadCard(){
    var card = v310El('v310VisaUploadCard');
    if(card) return card;
    var scroll = v310El('v215ToolScroll'); if(!scroll) return null;
    card = document.createElement('div'); card.id = 'v310VisaUploadCard';
    card.style.cssText = 'margin:8px 0 4px;padding:10px 11px;border:1.5px solid var(--accent);border-radius:14px;background:var(--soft)';
    card.innerHTML = '<input type="file" id="v310VisaFileInput" accept="image/*,application/pdf" hidden>'
      + '<button type="button" id="v310VisaUploadBtn" class="p168primary" style="width:100%;min-height:46px;border:0;border-radius:12px;background:linear-gradient(155deg,#FF9558,#FF7B32);color:#fff;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer">' + v310Esc(v310T('visaUpload')) + '</button>'
      + '<p class="p168tip" id="v310VisaUploadNote" style="margin:6px 2px 0">' + v310Esc(v310T('visaNote')) + '</p>'
      + '<div id="v310VisaUploadedList" style="margin-top:6px"></div>';
    var first = scroll.firstChild;
    if(first) scroll.insertBefore(card, first); else scroll.appendChild(card);
    var btn = card.querySelector('#v310VisaUploadBtn');
    var inp = card.querySelector('#v310VisaFileInput');
    v310On(btn, 'click', function(){ try{ inp.value = ''; }catch(e){} try{ inp.click(); }catch(e2){} });
    v310On(inp, 'change', function(){
      var f = inp.files && inp.files[0]; if(!f) return;
      try{ if(window.v305VisaHandle) window.v305VisaHandle(f, 'file'); }catch(e){}
      setTimeout(function(){
        try{ if(window.v238MarkVisa) window.v238MarkVisa(true, true); }catch(e){} 
        try{ if(window.v238PreTripRefresh) window.v238PreTripRefresh(); }catch(e2){}
        v310VisaUploadCardPaint();
        v310Toast(v310T('visaUploaded'));
      }, 700);
    });
    return card;
  }
  function v310VisaUploadCardPaint(){
    var box = v310El('v310VisaUploadedList'); if(!box) return;
    var ds = v310VisaDocsList(), h = '';
    for(var i = 0; i < ds.length; i++){
      h += '<div style="display:flex;align-items:center;gap:6px;font-size:12px;font-weight:800;padding:3px 0;color:var(--ink)"><span style="flex:1 1 auto;min-width:0;overflow-wrap:anywhere">📎 ' + v310Esc(String(ds[i].title || ds[i].name || v310T('visa'))) + '</span><button type="button" data-v310-visa-view="' + v310Esc(String(ds[i].id)) + '" style="flex:0 0 auto;min-height:30px;padding:0 9px;border:1.5px solid var(--accent);border-radius:9px;background:var(--card);color:var(--accent-ink);font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer">📺</button></div>';
    }
    box.innerHTML = h;
  }
  function v310StartVisaUpload(){
    setInterval(function(){
      try{
        if(typeof v313Hidden === 'function' && v313Hidden('v310VisaPoll')) return;
        var tool = v310El('v215Tool'); if(!tool || tool.hidden) return;
        var cur = ''; try{ cur = window.jb215 && jb215.toolCur ? String(jb215.toolCur() || '') : ''; }catch(e0){}
        if(cur !== 'visa') return;
        var c = v310VisaUploadCard(); if(c){ try{ c.style.display = ''; }catch(e1){} v310VisaUploadCardPaint(); }
      }catch(e){}
    }, 1500);
    /* 올린 비자 서류 미리보기 버튼(시트 안) */
    v310On(document, 'click', function(ev){
      var b = v310Closest(ev && ev.target, '[data-v310-visa-view]'); if(!b) return;
      var id = String(b.getAttribute('data-v310-visa-view') || '');
      try{ if(window.jb171 && window.jb171.viewerOpen){ window.jb171.viewerOpen(2, id); return; } }catch(e){}
    }, false);
    /* B9: 마지막 [완료] 가 비자 확인을 자동으로 체크하지 않게 */
    try{
      var origDone = window.v290PrepDone;
      if(typeof origDone === 'function' && !origDone.__v310nove){
        var wrapped = function(){
          var prev = null; try{ prev = JSON.parse(localStorage.getItem('jb238_pretrip_v1') || 'null'); }catch(e0){ prev = null; }
          var r = origDone.apply(window, arguments);
          try{
            var cur = JSON.parse(localStorage.getItem('jb238_pretrip_v1') || '{}') || {};
            var was = !!(prev && prev.visa && prev.visa.done);
            if(cur.visa){ cur.visa.done = was; if(!was){ cur.visa.at = (prev && prev.visa && prev.visa.at) || 0; } localStorage.setItem('jb238_pretrip_v1', JSON.stringify(cur)); }
          }catch(e1){}
          try{ if(window.v238PreTripRefresh) window.v238PreTripRefresh(); }catch(e2){}
          return r;
        };
        wrapped.__v310nove = true;
        window.v290PrepDone = wrapped;
        try{ if(window.jb238) window.jb238.prepDone = wrapped; }catch(e3){}
      }
    }catch(e4){}
    /* 비자 서류를 올리면(직접 등록) 확인 완료로 처리 — 단, 자동 처리 금지이므로 사용자가 올릴 때만 */
    var v310VisaWrapTmr = 0;
    function wrapLater(){
      var didWrap = false;
      try{
        var handle = window.v305VisaHandle;
        if(typeof handle === 'function'){
          didWrap = true;
          if(!handle.__v310visa){
            var wh = function(){
              var r = handle.apply(this, arguments);
              setTimeout(function(){ try{ if(window.v238MarkVisa) window.v238MarkVisa(true, true); if(window.v238PreTripRefresh) window.v238PreTripRefresh(); }catch(e0){} }, 350);
              return r;
            };
            wh.__v310visa = true;
            window.v305VisaHandle = wh;
          }
        }
      }catch(e5){}
      try{
        /* 비자 승인서 업로드가 직접 등록에 해당 — 서류가 있는데 체크가 비어 있으면 그때만 맞춘다 */
        var ds = v310VisaDocsList();
        if(ds.length > 0){
          var pt = JSON.parse(localStorage.getItem('jb238_pretrip_v1') || '{}') || {};
          if(!(pt.visa && pt.visa.done) && window.v238MarkVisa){ window.v238MarkVisa(true, true); if(window.v238PreTripRefresh) window.v238PreTripRefresh(); }
        }
      }catch(e6){}
      /* v313 ⚡ 래퍼를 한 번 거는 즉시 끝나는 일 — 1.8초 폴링을 계속 돌리지 않는다 */
      if(didWrap && v310VisaWrapTmr){ try{ clearInterval(v310VisaWrapTmr); }catch(e7){} v310VisaWrapTmr = 0; }
    }
    wrapLater();
    v310VisaWrapTmr = setInterval(function(){
      if(typeof v313Hidden === 'function' && v313Hidden('v310VisaWrap')) return;
      wrapLater();
    }, 3000);
    /* v290PrepDone 이 늦게 뜨는 경우에도 B9 래퍼를 건다 */
    try{
      if(!(typeof window.v290PrepDone === 'function' && window.v290PrepDone.__v310nove)){
      var vp = setInterval(function(){
        var origDone = window.v290PrepDone;
        if(typeof origDone === 'function' && origDone.__v310nove){ try{ clearInterval(vp); }catch(e0v){} return; }
        if(typeof origDone === 'function' && !origDone.__v310nove){
          var wrapped2 = function(){
            var prev = null; try{ prev = JSON.parse(localStorage.getItem('jb238_pretrip_v1') || 'null'); }catch(e0){ prev = null; }
            var r = origDone.apply(window, arguments);
            try{
              var cur = JSON.parse(localStorage.getItem('jb238_pretrip_v1') || '{}') || {};
              var was = !!(prev && prev.visa && prev.visa.done);
              if(cur.visa){ cur.visa.done = was; if(!was){ cur.visa.at = (prev && prev.visa && prev.visa.at) || 0; } localStorage.setItem('jb238_pretrip_v1', JSON.stringify(cur)); }
            }catch(e1){}
            try{ if(window.v238PreTripRefresh) window.v238PreTripRefresh(); }catch(e2){}
            return r;
          };
          wrapped2.__v310nove = true;
          window.v290PrepDone = wrapped2;
          try{ clearInterval(vp); }catch(e1v){}
        }
      }, 900);
      try{ window.addEventListener('beforeunload', function(){ try{ clearInterval(vp); }catch(e){} }); }catch(e7){}
      }
    }catch(e8){}
  }

  /* ===================== B7 📋 여행 전 필수 등록 5번 아래 📺 전체 보기 ===================== */
  function v310PrepEnhance(root){
    if(!root || !root.querySelectorAll) return false;
    var mains = root.querySelectorAll('[data-v238-step="5"] .v238stepmain');
    for(var i = 0; i < mains.length; i++){
      var m = mains[i];
      if(!m.querySelector('.v310AllViewBtn')){
        var b = document.createElement('button'); b.type = 'button'; b.className = 'v310AllViewBtn'; b.setAttribute('data-v310-allview', '1');
        b.textContent = v310T('allView');
        m.appendChild(b);
      }
      var ab = m.querySelector('.v310AllViewBtn'); if(ab){ var abt = v310T('allView'); if(ab.textContent !== abt) ab.textContent = abt; }
      if(!m.querySelector('.v310VisaHint')){
        var done = false;
        try{
          var pt = JSON.parse(localStorage.getItem('jb238_pretrip_v1') || '{}') || {};
          var vd = v310VisaDocsList();
          done = !!(pt.visa && pt.visa.done) || vd.length > 0;
        }catch(e){}
        if(!done){
          var p = document.createElement('p'); p.className = 'v310VisaHint'; p.style.cssText = 'margin:6px 0 0;font-size:11px;font-weight:700;line-height:1.45;color:var(--sub)';
          p.textContent = '💡 ' + v310T('visaNote');
          m.appendChild(p);
        }
      }
    }
    return true;
  }
  function v310StartPrepEnhance(){
    function tick(){
      try{ v310PrepEnhance(v310El('v238PreTripList')); }catch(e){}
      try{ v310PrepEnhance(v310El('v205PrepSteps')); }catch(e2){}
    }
    /* v313 ⚡ 여행 전 준비 화면(모달/패널)이 보일 때만 1.5초 보정을 돌린다 */
    function anyPrepVisible(){
      try{
        if(typeof v313Hidden === 'function' && v313Hidden('v310PrepPoll')) return false;
        var a = v310El('v238PreTripList'), am = v310El('v238PreTripModal');
        if(a && am && !am.hidden) return true;
        var pf = v310El('v205PrepFolder'), pp = v310El('v205PrepPanel');
        if(pf && pf.classList && pf.classList.contains('open')) return true;
        if(pp && pp.classList && pp.classList.contains('open')) return true;
      }catch(e0){}
      return false;
    }
    tick();
    try{
      var a = v310El('v238PreTripList'), b = v310El('v205PrepSteps');
      if(typeof MutationObserver === 'function'){
        [a, b].forEach(function(r){ if(!r) return; var pt = 0; var mo = new MutationObserver(function(){ if(pt) return; pt = setTimeout(function(){ pt = 0; try{ mo.disconnect(); }catch(eD){} tick(); try{ mo.observe(r, { childList:true, subtree:true }); }catch(eO){} }, 120); }); mo.observe(r, { childList:true, subtree:true }); });
      }
    }catch(e3){}
    setInterval(function(){ if(typeof window.v338PollSkip==='function' && window.v338PollSkip('v310PrepPoll')) return; if(anyPrepVisible()) tick(); }, 2500);
    v310On(document, 'click', function(ev){
      var b = v310Closest(ev && ev.target, '[data-v310-allview]'); if(!b) return;
      try{ if(ev.preventDefault) ev.preventDefault(); }catch(e0){}
      try{ if(window.jb171 && window.jb171.viewerOpen) window.jb171.viewerOpen(0); }catch(e1){}
    }, false);
  }

  /* ===================== B8/B10/B11 📺 전체 보기 뷰어 — 스와이프·핀치 줌·추출 글씨·QR보드 ===================== */
  function v310ViewerCss(){
    try{
      if(v310El('v310Style2')) return true;
      var st = document.createElement('style'); st.id = 'v310Style2';
      st.textContent =
        '#v171Viewer .v171vslide{position:relative}'
        + '#v171Viewer .v171vstage{overflow:hidden}'
        + '#v171Viewer .v310QrBoard{width:100%;max-width:440px;margin:0 auto;display:flex;flex-direction:column;align-items:center;gap:8px;overflow:auto;-webkit-overflow-scrolling:touch}'
        + '#v171Viewer .v310QrTop{width:100%;display:flex;justify-content:center;align-items:center;background:#fff;border-radius:16px;padding:10px;box-sizing:border-box}'
        + '#v171Viewer .v310QrTop img{max-width:min(82vw,340px);max-height:42vh;width:auto;height:auto;object-fit:contain;display:block}'
        + '#v171Viewer .v310QrTop .v310QrPh{color:#94a3b8;font-size:12.5px;font-weight:800;padding:12px}'
        + '#v171Viewer .v310VText{width:100%;max-width:440px;box-sizing:border-box;margin:8px auto 0;padding:11px 13px;border-radius:14px;background:rgba(255,255,255,.10);border:1.5px solid rgba(255,255,255,.22);color:#fff;font-size:16px;font-weight:900;line-height:1.5;text-align:left;white-space:pre-wrap;word-break:keep-all;overflow-wrap:anywhere}'
        + '#v171Viewer .v310VText:empty{display:none}'
        + '#v171Viewer .v310VText .k{display:block;font-size:11px;font-weight:800;color:rgba(255,255,255,.62);margin-bottom:2px;letter-spacing:.2px}'
        + '#v171Viewer .v310VText b{font-size:19px;font-weight:900}'
        + '#v171Viewer #v171Slide2 .v299tQr img{max-height:32vh;max-width:74vw;width:auto;height:auto;object-fit:contain}'
        + '#v171Viewer #v171Slide0 .v171vslide,#v171Viewer .v171vslide{will-change:transform;touch-action:none}'
        + '#v171Viewer .v310Zoomed .v171vimg{max-width:none}'
        + '#v171Viewer .v171vslide.v310Panned{transform-origin:center center}'
        + '#v171Viewer .v310FullDocNote{margin:6px 0 0;font-size:11.5px;font-weight:800;color:#cbd5e1;text-align:center}';
      (document.head || document.documentElement).appendChild(st);
      return true;
    }catch(e){ return false; }
  }
  var v310Zoom = { scale:1, tx:0, ty:0, slide:null };
  function v310ApplyZoom(){
    var slide = v310Zoom.slide; if(!slide) return;
    try{
      if(v310Zoom.scale > 1.02){ slide.style.transform = 'translate(' + v310Zoom.tx + 'px,' + v310Zoom.ty + 'px) scale(' + v310Zoom.scale + ')'; slide.classList.add('v310Panned'); }
      else { slide.style.transform = ''; slide.classList.remove('v310Panned'); v310Zoom.scale = 1; v310Zoom.tx = 0; v310Zoom.ty = 0; }
    }catch(e){}
  }
  function v310ZoomReset(){
    if(v310Zoom.slide){
      try{ v310Zoom.slide.style.transform = ''; v310Zoom.slide.classList.remove('v310Panned'); }catch(e){}
    }
    v310Zoom = { scale:1, tx:0, ty:0, slide:null };
  }
  function v310ViewerDocForSlide1(){
    var list = [];
    try{ list = (window.jb171 && jb171.entryList) ? (jb171.entryList() || []) : []; }catch(e){ list = []; }
    if(!list.length) return null;
    var tx = ''; try{ var t = v310El('v171SlideEntryTitle'); tx = t ? String(t.textContent || '') : ''; }catch(e2){}
    if(tx && list.length > 1){
      for(var i = 0; i < list.length; i++){
        var d = list[i]; var s = String((d.title || '') + (d.note ? (' · ' + d.note) : ''));
        if(s && tx.indexOf(String(d.title || '')) >= 0) return d;
      }
    }
    return list[0];
  }
  function v310SetVText(slide, text){
    if(!slide) return;
    var box = null;
    try{ for(var i = 0; i < slide.children.length; i++){ if(slide.children[i].className === 'v310VText'){ box = slide.children[i]; break; } } }catch(e0){}
    if(!box){ box = document.createElement('div'); box.className = 'v310VText'; slide.appendChild(box); }
    if(box.textContent !== text) box.textContent = text;
  }
  function v310PassMask(no){
    var p = String(no || '').replace(/\s+/g, '');
    if(!p) return '';
    return (p.length > 4) ? (p.slice(0, 4) + '****') : (p.slice(0, Math.min(2, p.length)) + '****');
  }
  function v310ViewerEnhance(){
    var v = v310El('v171Viewer'); if(!v || v.hidden) return false;
    var idx = 0; try{ idx = (window.jb171 && jb171.viewerIdx) ? Number(jb171.viewerIdx()) || 0 : 0; }catch(e){ idx = 0; }
    /* 1) 여권 */
    try{
      var s0 = v310El('v171Slide0');
      if(s0 && idx === 0){
        var p = null; try{ p = (window.jb173b && jb173b.passGet) ? jb173b.passGet() : null; }catch(e0){}
        var ptx = '';
        if(p){
          var pl = [];
          if(p.name) pl.push('🪪 ' + p.name);
          if(p.no) pl.push('🔢 ' + v310PassMask(p.no));
          if(p.birth) pl.push('🎂 ' + p.birth);
          if(p.nat) pl.push('🌐 ' + p.nat);
          if(p.exp) pl.push('⏳ ' + p.exp);
          ptx = pl.join('   ');
        }
        v310SetVText(s0, ptx ? (v310T('passport') + '\n' + ptx) : '');
      }
    }catch(e1){}
    /* 2) 입국심사 서류 / 비자 */
    try{
      var s1 = v310El('v171Slide1');
      if(s1 && idx === 1){
        var doc = v310ViewerDocForSlide1();
        var img = v310El('v171SlideEntryImg');
        var board = s1.querySelector ? s1.querySelector('.v310QrBoard') : null;
        if(doc && doc.visa){
          /* B11: 비자·전자허가 → 올린 서류(이미지/PDF) 상태 그대로. QR 크롭 보드 없음 */
          if(board){ board.hidden = true; }
          if(img && img.src){ img.hidden = false; }
          var vt = '🌐 ' + v310T('visa') + '\n' + String(doc.title || doc.name || '');
          if(doc.note) vt += '\n' + String(doc.note);
          v310SetVText(s1, vt);
        } else if(doc){
          /* B10: 입국 QR 서류 → 위쪽 QR 큼지막 + 아래 큰 글씨 */
          if(!board){
            board = document.createElement('div'); board.className = 'v310QrBoard';
            var top = document.createElement('div'); top.className = 'v310QrTop'; top.id = 'v310EntryQrTop';
            var bi = document.createElement('img'); bi.id = 'v310EntryQrImg'; bi.alt = 'QR'; bi.hidden = true;
            var ph = document.createElement('span'); ph.className = 'v310QrPh'; ph.id = 'v310EntryQrPh'; ph.textContent = 'QR';
            top.appendChild(bi); top.appendChild(ph); board.appendChild(top);
            s1.insertBefore(board, s1.firstChild ? s1.firstChild.nextSibling : null);
          }
          board.hidden = false;
          var bi2 = v310El('v310EntryQrImg'), ph2 = v310El('v310EntryQrPh');
          var curDocId = String(doc.id || '');
          if(board.getAttribute('data-docid') !== curDocId || !bi2 || bi2.hidden){
            board.setAttribute('data-docid', curDocId);
            try{
              window.jb169.imgLoad('entrydoc:' + curDocId, function(data){
                if(!data) return;
                if(bi2){ bi2.src = data; bi2.hidden = false; if(ph2) ph2.hidden = true; }
                if(img){ img.hidden = true; }
              });
            }catch(e2){}
          }
          if(bi2 && !bi2.hidden && img) img.hidden = true;
          var et = (doc.kind === 'qr' || String(doc.kind) === 'qr') ? '🔲 ' : '📄 ';
          var txt = et + (doc.title || v310T('entryDoc')) + (doc.note ? ('\n' + doc.note) : '');
          v310SetVText(s1, txt);
        }
      } else if(s1){ var b1 = s1.querySelector ? s1.querySelector('.v310QrBoard') : null; if(b1) b1.hidden = true; }
    }catch(e3){}
    /* 3) 항공권 */
    try{
      var s2 = v310El('v171Slide2');
      if(s2 && idx === 2){
        var t = null; try{ t = (window.jb173b && jb173b.ticketGet) ? jb173b.ticketGet() : null; }catch(e4){}
        var tl = [];
        if(t){
          var l1 = []; if(t.flight) l1.push('✈️ ' + t.flight); if(t.seat) l1.push('💺 ' + t.seat); if(l1.length) tl.push(l1.join('   '));
          if(t.from || t.to) tl.push('🛫 ' + (t.from || '?') + ' → ' + (t.to || '?'));
          var d2 = []; if(t.date) d2.push(t.date); if(t.time) d2.push(t.time); if(d2.length) tl.push('🕒 ' + d2.join(' '));
          var l4 = []; if(t.pnr) l4.push('🔖 ' + t.pnr); if(t.terminal) l4.push('🏢 ' + t.terminal); if(t.gate) l4.push('🚪 ' + t.gate); if(l4.length) tl.push(l4.join('   '));
        }
        v310SetVText(s2, tl.length ? (v310T('ticket') + '\n' + tl.join('\n')) : '');
      }
    }catch(e5){}
    /* 4) 숙소 */
    try{
      var s3 = v310El('v171Slide3');
      if(s3 && idx === 3){
        var h = null; try{ h = (window.jb171 && jb171.hotelOfDay) ? jb171.hotelOfDay(1) : null; }catch(e6){}
        if(!h){ try{ var td = window.jb169 && jb169.todayHotel ? jb169.todayHotel() : null; h = td && td.hotel ? td.hotel : null; }catch(e7){} }
        var hl = [];
        if(h){
          if(h.name) hl.push('🏨 ' + h.name);
          if(h.addr) hl.push('📍 ' + h.addr);
          if(h.phone) hl.push('☎️ ' + h.phone);
          if(h.date) hl.push('🗓️ ' + h.date);
        }
        v310SetVText(s3, hl.length ? (v310T('hotel') + '\n' + hl.join('\n')) : '');
      }
    }catch(e8){}
    return true;
  }
  var v310Pinch = null, v310Swipe = null, v310TouchZoom = false;
  function v310SlideOf(ev){
    var v = v310El('v171Viewer'); if(!v) return null;
    var idx = 0; try{ idx = Number((window.jb171 && jb171.viewerIdx) ? jb171.viewerIdx() : 0) || 0; }catch(e){}
    return v310El('v171Slide' + idx);
  }
  function v310Dist(t1, t2){ var dx = t1.clientX - t2.clientX, dy = t1.clientY - t2.clientY; return Math.sqrt(dx * dx + dy * dy); }
  function v310StartViewerGestures(){
    var stage = v310El('v171ViewStage'); if(!stage) return false;
    if(stage.__v310g) return true;
    stage.__v310g = true;
    v310On(stage, 'touchstart', function(ev){
      var v = v310El('v171Viewer'); if(!v || v.hidden) return;
      var ts = ev.touches || [];
      if(ts.length === 2){
        v310TouchZoom = true;
        var slide = v310SlideOf(ev); if(!slide) return;
        v310Zoom.slide = slide;
        var cur = v310Zoom.scale || 1;
        v310Pinch = { d0: Math.max(1, v310Dist(ts[0], ts[1])), s0: cur, tx0: v310Zoom.tx, ty0: v310Zoom.ty, cx:(ts[0].clientX + ts[1].clientX) / 2, cy:(ts[0].clientY + ts[1].clientY) / 2 };
        v310Swipe = null;
        try{ if(ev.preventDefault) ev.preventDefault(); }catch(e0){}
      } else if(ts.length === 1){
        v310Swipe = { x: ts[0].clientX, y: ts[0].clientY, tx: v310Zoom.tx, ty: v310Zoom.ty, at: Date.now(), moved: false };
      }
    }, { capture:true, passive:false });
    v310On(stage, 'touchmove', function(ev){
      var v = v310El('v171Viewer'); if(!v || v.hidden) return;
      var ts = ev.touches || [];
      if(ts.length === 2 && v310Pinch && v310Zoom.slide){
        var d = Math.max(1, v310Dist(ts[0], ts[1]));
        var ns = Math.max(1, Math.min(4, v310Pinch.s0 * (d / v310Pinch.d0)));
        v310Zoom.scale = ns;
        var cx = (ts[0].clientX + ts[1].clientX) / 2, cy = (ts[0].clientY + ts[1].clientY) / 2;
        if(ns > 1){ v310Zoom.tx = v310Pinch.tx0 + (cx - v310Pinch.cx); v310Zoom.ty = v310Pinch.ty0 + (cy - v310Pinch.cy); }
        v310ApplyZoom();
        try{ if(ev.preventDefault) ev.preventDefault(); }catch(e0){}
        return;
      }
      if(ts.length === 1 && v310Zoom.scale > 1.02 && v310Zoom.slide && v310Swipe){
        var dx = ts[0].clientX - v310Swipe.x, dy = ts[0].clientY - v310Swipe.y;
        if(Math.abs(dx) > 3 || Math.abs(dy) > 3) v310Swipe.moved = true;
        v310Zoom.tx = v310Swipe.tx + dx; v310Zoom.ty = v310Swipe.ty + dy;
        v310ApplyZoom();
        try{ if(ev.preventDefault) ev.preventDefault(); }catch(e1){}
        return;
      }
    }, { capture:true, passive:false });
    v310On(stage, 'touchend', function(ev){
      var v = v310El('v171Viewer'); if(!v || v.hidden) return;
      var ts = ev.touches || [];
      if(ts.length === 0){
        if(v310TouchZoom || v310Zoom.scale > 1.02){
          /* 확대 중일 때는 스와이프로 페이지 넘김을 하지 않는다 (핀치 축소만) */
          v310TouchZoom = false; v310Pinch = null; v310Swipe = null;
          try{ if(ev.stopImmediatePropagation) ev.stopImmediatePropagation(); }catch(e0){}
          return;
        }
        var sw = v310Swipe; v310Swipe = null; v310Pinch = null;
        if(sw){
          var ch = (ev.changedTouches && ev.changedTouches[0]) || null;
          if(ch){
            var dx = ch.clientX - sw.x, dy = ch.clientY - sw.y;
            try{ if(ev.stopImmediatePropagation) ev.stopImmediatePropagation(); }catch(e1){}
            if(Math.abs(dx) > 45 && Math.abs(dx) > Math.abs(dy) * 1.15){
              try{ if(window.jb171 && jb171.viewerGo) jb171.viewerGo(dx < 0 ? 1 : -1); }catch(e2){}
              v310ZoomReset(); setTimeout(v310ViewerEnhance, 60);
            }
          }
        }
      }
    }, { capture:true, passive:false });
    v310On(stage, 'touchcancel', function(){ v310Pinch = null; v310Swipe = null; }, { capture:true });
    /* 마우스로도 스와이프 가능 (웹) */
    var mdx = null;
    v310On(stage, 'mousedown', function(ev){
      if(v310Zoom.scale > 1.02) return;
      mdx = { x: ev.clientX, y: ev.clientY };
    });
    v310On(stage, 'mouseup', function(ev){
      if(!mdx || v310Zoom.scale > 1.02){ mdx = null; return; }
      var dx = ev.clientX - mdx.x, dy = ev.clientY - mdx.y; mdx = null;
      if(Math.abs(dx) > 45 && Math.abs(dx) > Math.abs(dy) * 1.15){ try{ if(window.jb171 && jb171.viewerGo) jb171.viewerGo(dx < 0 ? 1 : -1); v310ZoomReset(); setTimeout(v310ViewerEnhance, 60); }catch(e){} }
    });
    /* 창이 열릴 때마다 핀치 줌 초기화 + 글씨 채우기 */
    var v = v310El('v171Viewer');
    if(v && typeof MutationObserver === 'function'){
      var mo = new MutationObserver(function(){
        try{ if(v.hidden){ v310ZoomReset(); } else { v310ZoomReset(); v310ViewerEnhance(); setTimeout(v310ViewerEnhance, 200); setTimeout(v310ViewerEnhance, 700); } }catch(e){}
      });
      mo.observe(v, { attributes:true, attributeFilter:['hidden'] });
    }
    var idxLast = -1;
    setInterval(function(){
      try{
        if(typeof v313Hidden === 'function' && v313Hidden('v310ViewerPoll')) return;
        var vv = v310El('v171Viewer'); if(!vv || vv.hidden) return;
        var idx = Number((window.jb171 && jb171.viewerIdx) ? jb171.viewerIdx() : 0) || 0;
        if(idx !== idxLast){ idxLast = idx; v310ZoomReset(); }
        v310ViewerEnhance();
        var hint = v310El('v171ViewHint');
        if(hint && !hint.getAttribute('data-v310')){ hint.setAttribute('data-v310', '1'); hint.textContent = '← 좌우로 밀어 넘기기 · 두 손가락으로 확대 →'; }
      }catch(e){}
    }, 800);
    return true;
  }

  /* ===================== B13 🛒 메뉴판 장바구니 주문 → 2/5 총주문 정상 전환 ===================== */
  var V310_TOTAL_KEY = 'jb_total_order_v1', V310_CART_KEY = 'jb_menu_cart_v1';
  var v310CartFixBusy = false, v310CartSnap = null, v310CartSnapAt = 0, v310HubAsked = false;
  function v310NumPrice(v){
    var n = Number(String(v == null ? '' : v).replace(/[^0-9.]/g, ''));
    return isFinite(n) && n > 0 ? n : 0;
  }
  function v310TotalReadRaw(){
    try{ var raw = localStorage.getItem(V310_TOTAL_KEY); if(!raw) return null; var o = JSON.parse(raw); return (o && typeof o === 'object') ? o : null; }catch(e){ return null; }
  }
  function v310CartToItems(){
    var cart = null;
    try{ cart = JSON.parse(localStorage.getItem(V310_CART_KEY) || 'null'); }catch(e){ cart = null; }
    if(!cart || !cart.length) return [];
    var out = [];
    for(var i = 0; i < cart.length && i < 60; i++){
      var c = cart[i] || {};
      var ko = String(c.ko || ''), nat = String(c.native || '');
      if(!ko && !nat) continue;
      out.push({ ko:ko, native:nat, qty:Math.max(1, parseInt(c.qty, 10) || 1), price:v310NumPrice(c.price), priceText:String(c.priceText || c.price || '') });
    }
    return out;
  }
  function v310MergeTotalItems(base, add){
    var out = [], i, k;
    for(i = 0; i < (base || []).length; i++){
      var b = base[i] || {};
      if(!String(b.ko || b.native || '').trim()) continue;
      out.push({ ko:String(b.ko || ''), native:String(b.native || ''), qty:Math.max(1, parseInt(b.qty, 10) || 1), price:Number(b.price) || 0, priceText:String(b.priceText || '') });
    }
    for(i = 0; i < (add || []).length; i++){
      var a = add[i] || {}, hit = -1, key = String(a.native || a.ko || '').trim().toLowerCase();
      for(k = 0; k < out.length; k++){ if(String(out[k].native || out[k].ko || '').trim().toLowerCase() === key){ hit = k; break; } }
      if(hit >= 0) out[hit].qty += Math.max(1, parseInt(a.qty, 10) || 1);
      else out.push({ ko:String(a.ko || ''), native:String(a.native || ''), qty:Math.max(1, parseInt(a.qty, 10) || 1), price:Number(a.price) || 0, priceText:String(a.priceText || '') });
    }
    return out;
  }
  function v310TotalBuildFromCart(){
    var add = v310CartToItems(); if(!add.length) return null;
    var cur = v310TotalReadRaw() || {};
    var items = v310MergeTotalItems(cur.items || [], add);
    var sub = 0; for(var i = 0; i < items.length; i++) sub += (Number(items[i].price) || 0) * items[i].qty;
    sub = Math.round(sub * 100) / 100;
    return { v:205, ts:new Date().toISOString(), cur:String(cur.cur || ''), homeCur:String(cur.homeCur || 'KRW'), items:items,
      options:(cur.options && cur.options.length) ? cur.options : [], taxPct:Number(cur.taxPct) || 0, tipPct:Number(cur.tipPct) || 0,
      subtotal:sub, total:sub, home:0 };
  }
  function v310PrepareCartSnap(){
    try{
      var s = v310TotalBuildFromCart();
      if(s && s.items && s.items.length){ v310CartSnap = s; v310CartSnapAt = Date.now(); }
    }catch(e){}
  }
  function v310TotalCurItems(){
    try{ if(typeof window.v205TotalLoad === 'function'){ var o = window.v205TotalLoad(); if(o && o.items) return o.items.length; } }catch(e){}
    var raw = v310TotalReadRaw(); return (raw && raw.items) ? raw.items.length : 0;
  }
  function v310ListLiCount(){
    try{ return document.querySelectorAll ? document.querySelectorAll('#v205TotalList li').length : -1; }catch(e){ return -1; }
  }
  function v310EnsureTotalItems(){
    /* 저장된 총주문이 비어 있거나 총주문 화면이 비어 보이면, 방금 장바구니 주문 스냅샷으로 복구한다 */
    var n = v310TotalCurItems();
    var li = v310ListLiCount();
    if(n > 0 && li !== 0){ try{ if(typeof window.v205TotalRender === 'function') window.v205TotalRender(); }catch(e0){} return n; }
    var snap = v310CartSnap;
    var fresh = snap && (Date.now() - v310CartSnapAt < 10 * 60 * 1000);
    if(!fresh){
      /* 스냅샷이 없으면 지금 남아 있는 장바구니로라도 복구 */
      try{ var s2 = v310TotalBuildFromCart(); if(s2 && s2.items && s2.items.length){ snap = s2; fresh = true; } }catch(e1){}
    }
    if(fresh && snap){
      try{ localStorage.setItem(V310_TOTAL_KEY, JSON.stringify(snap)); }catch(e2){}
      try{ if(typeof window.v205TotalRender === 'function') window.v205TotalRender(); }catch(e3){}
      return snap.items.length;
    }
    try{ if(typeof window.v205TotalRender === 'function') window.v205TotalRender(); }catch(e4){}
    return n;
  }
  function v310EnsureV305(){
    if(window.v305 && typeof window.v305.activate === 'function') return true;
    if(!v310HubAsked && typeof window.jb290Ensure === 'function'){
      v310HubAsked = true;
      try{ window.jb290Ensure('hub', function(){ setTimeout(function(){ try{ v310FixCartOrderNow(); }catch(e){} }, 80); }); }catch(e0){}
    }
    return false;
  }
  var v310RecentOpenAt = 0;
  function v310PaintTotalFallback(){
    /* localStorage 저장이 용량 초과 등으로 실패해도 방금 주문한 내역이 화면에서 사라지지 않게 */
    try{
      var li = v310ListLiCount();
      if(li !== 0) return false;
      var snap = v310CartSnap; if(!snap || !snap.items || !snap.items.length) return false;
      if(Date.now() - v310CartSnapAt >= 10 * 60 * 1000) return false;
      var list = v310El('v205TotalList'); if(!list || !document.createElement) return false;
      var empty = v310El('v205TotalEmpty'); if(empty) empty.hidden = true;
      while(list.firstChild && list.removeChild) list.removeChild(list.firstChild);
      list.innerHTML = '';
      for(var i = 0; i < snap.items.length; i++){
        var it = snap.items[i], row = document.createElement('li');
        var box = document.createElement('div'); box.className = 'v205titem';
        var b = document.createElement('b'); b.textContent = it.ko || it.native || ''; box.appendChild(b);
        if(it.ko && it.native){ var nt = document.createElement('i'); nt.textContent = it.native; box.appendChild(nt); }
        var qty = document.createElement('span'); qty.className = 'v205tqty'; qty.textContent = '×' + it.qty;
        var pr = document.createElement('span'); pr.className = 'v205tprice'; pr.textContent = (it.price > 0) ? ((snap.cur || '') + ' ' + (Math.round(it.price * it.qty * 100) / 100)) : (it.priceText || '');
        row.appendChild(box); row.appendChild(qty); row.appendChild(pr); list.appendChild(row);
      }
      var sum = v310El('v205TotalSum'); if(sum){ sum.hidden = false;
        var gt = v310El('v205TotalGrandTx'); if(gt) gt.textContent = (snap.cur || '') + ' ' + snap.total;
        var st = v310El('v205TotalSubTx'); if(st) st.textContent = (snap.cur || '') + ' ' + snap.subtotal;
      }
      return true;
    }catch(e){ return false; }
  }
  function v310FixCartOrderNow(){
    if(v310CartFixBusy) return false;
    var menu = v310El('menuFullModal'), total = v310El('totalOrderModal');
    if(!menu || !total) return false;
    if(total.hidden) return false;
    var menuOpen = !menu.hidden;
    var stepBar = v310El('v305Steps-totalOrderModal');
    var recent = (Date.now() - v310RecentOpenAt) < 1500;
    var li = v310ListLiCount();
    var curN = v310TotalCurItems();
    var needItems = recent && li === 0 && (v310CartSnap || v310CartToItems().length > 0);
    var needStep = !stepBar && !!(window.v305 || !v310HubAsked);
    if(!menuOpen && !needItems && !needStep) return false;
    if(!menuOpen && recent && li > 0 && !needStep) return false;
    v310CartFixBusy = true;
    try{
      var hub = v310EnsureV305();
      /* ① #menuFullModal 이 열려 있으면 닫고 v305 2/5 · 총주문으로 정상 전환 */
      if(menuOpen){
        try{ if(window.jb197Menu && typeof window.jb197Menu.close === 'function') window.jb197Menu.close(); }catch(e0){}
        try{ menu.hidden = true; }catch(e1){}
        try{ if(window.v305 && window.v305.activate) window.v305.activate(1, 'L'); }catch(e2){}
        try{ total.hidden = false; }catch(e3){}
      }
      if(hub && window.v305){
        if(!v310El('v305Steps-totalOrderModal') && typeof window.v305ApplyLang === 'function'){ try{ window.v305ApplyLang(); }catch(e3a){} }
        try{ if(!v310El('v305Steps-totalOrderModal') && window.v305.activate) window.v305.activate(1, 'L'); }catch(e3b){}
        try{ if(window.v305.paintSteps) window.v305.paintSteps(1); }catch(e4){}
      }
      if(needItems || v310TotalCurItems() === 0 && recent){
        /* ② 저장된 총주문이 비어 있거나 화면이 비어 보이면 방금 장바구니 주문 스냅샷으로 복구 */
        var snap = v310CartSnap;
        var fresh = snap && (Date.now() - v310CartSnapAt < 10 * 60 * 1000);
        if(!fresh){ try{ snap = v310TotalBuildFromCart(); fresh = !!(snap && snap.items && snap.items.length); }catch(e5){}
        }
        if(fresh && snap){
          try{
            var cur = v310TotalReadRaw();
            var merged = (cur && cur.items && cur.items.length) ? v310MergeTotalItems(snap.items, cur.items) : snap.items;
            snap.items = merged;
            var sub = 0; for(var i = 0; i < merged.length; i++) sub += (Number(merged[i].price) || 0) * merged[i].qty;
            snap.subtotal = Math.round(sub * 100) / 100; snap.total = snap.subtotal;
            localStorage.setItem(V310_TOTAL_KEY, JSON.stringify(snap));
          }catch(e6){}
        }
      }
      try{ if(typeof window.v205TotalRender === 'function') window.v205TotalRender(); }catch(e7){}
      v310PaintTotalFallback();
      setTimeout(function(){
        try{
          if(typeof window.v205TotalRender === 'function') window.v205TotalRender();
          v310PaintTotalFallback();
          if(window.v305 && window.v305.paintSteps) window.v305.paintSteps(1);
        }catch(e9){}
        v310CartFixBusy = false;
      }, 140);
      void curN;
      return true;
    }catch(e){ v310CartFixBusy = false; return false; }
  }
  function v310StartCartOrderFix(){
    /* 주문 버튼을 누르는 순간의 장바구니를 미리 적어 둔다 (진짜 저장이 실패해도 여기서 복구) */
    v310On(document, 'click', function(ev){
      var n = ev && ev.target, d = 0;
      while(n && d < 8){
        try{
          var id = (n && n.id) ? n.id : '';
          if(id === 'v205TotalClearBtn' || id === 'v205TotalClearAll'){ v310CartSnap = null; }
          if(id === 'v209CartOrderBtn' || id === 'v212StageOrderBtn' || id === 'menuFullOrderBtn'){ v310PrepareCartSnap(); }
        }catch(e0){}
        n = n.parentNode; d++;
      }
    }, true);
    /* v205TotalOpen() 이 #menuFullModal 을 열어 둔 채 불리면 바로 2/5 총주문으로 정리한다 */
    try{
      var origOpen = window.v205TotalOpen;
      if(typeof origOpen === 'function' && !origOpen.__v310cart){
        var wo = function(){
          v310RecentOpenAt = Date.now();
          var r = origOpen.apply(this, arguments);
          try{ v310FixCartOrderNow(); }catch(e0){}
          try{ setTimeout(function(){ v310RecentOpenAt = Date.now(); v310FixCartOrderNow(); }, 260); }catch(e0b){}
          return r;
        };
        wo.__v310cart = true;
        window.v205TotalOpen = wo;
      }
    }catch(e1){}
    try{
      var menu = v310El('menuFullModal'), total = v310El('totalOrderModal');
      if(typeof MutationObserver === 'function'){
        var mo = new MutationObserver(function(){ try{ v310FixCartOrderNow(); }catch(e){} });
        if(menu) mo.observe(menu, { attributes:true, attributeFilter:['hidden'] });
        if(total) mo.observe(total, { attributes:true, attributeFilter:['hidden'] });
      }
    }catch(e2){}
    setInterval(function(){
      try{
        if(typeof v313Hidden === 'function' && v313Hidden('v310CartPoll')) return;
        v310FixCartOrderNow();
      }catch(e3){}
    }, 1500);
  }

  /* ===================== 초기화 ===================== */
  function v310Init(){
    try{ v310InjectCss(); }catch(e0){}
    try{ v310ViewerCss(); }catch(e1){}
    try{ v310SetupWidgetBtn(); }catch(e2){}
    try{ v310StartEqualPanes(); }catch(e3){}
    try{ v310StartCoachGuard(); }catch(e4){}
    try{ v310StartMeetLock(); }catch(e5){}
    try{ v310StartCommunitySync(); }catch(e6){}
    try{ v310StartDeals(); }catch(e7){}
    try{ v310StartSosAction(); }catch(e8){}
    try{ v310StartCommSettings(); }catch(e9){}
    try{ v310StartPadTyping(); }catch(e10){}
    try{ v310StartDirectionFix(); }catch(e11){}
    try{ v310StartIdExtract(); }catch(e12){}
    try{ v310StartDocVerify(); }catch(e13){}
    try{ v310StartVisaUpload(); }catch(e14){}
    try{ v310StartPrepEnhance(); }catch(e15){}
    try{ v310StartViewerGestures(); }catch(e16){}
    try{ v310StartCartOrderFix(); }catch(e16b){}
    /* 디바운스된 재시도 — 지연 로딩되는 모듈(준비/허브/설정 등)이 늦게 뜬 경우 대비 */
    try{
      setTimeout(function(){
        try{ v310SetupWidgetBtn(); }catch(e){}
        try{ v310StartCommSettings(); }catch(e){}
        try{ v310PatchCommunityI18n(); }catch(e){}
        try{ v310StartPrepEnhance(); }catch(e){}
        try{ v310StartPadTyping(); }catch(e){}
        try{ v310IdEnsure(); }catch(e){}
      }, 1400);
    }catch(e17){}
    /* 언어 변경 시 동적으로 다시 철하기 */
    var lastLang = v310Lang();
    setInterval(function(){
      try{
        if(typeof v313Hidden === 'function' && v313Hidden('v310LangPoll')) return;
        if(v310Lang() !== lastLang){
          lastLang = v310Lang();
          v310SetupWidgetBtn();
          v310SyncCommBar();
          v310SosPaint();
          v310CommSettingsPaint();
        }
      }catch(e18){}
    }, 2500);
    try{ window.v310 = {
      version:310, T:v310T, lang:v310Lang, t:v310T,
      scriptLang:v310ScriptLang, fixDirection:v310FixDirection, idFilter:v310IdFilter, nearestCity:v310NearestCity, classifyDocText:v310ClassifyDocText,
      meetLocked:function(){ return v310MeetLockEl && !v310El('v310MeetLock') ? false : true; }, meetTicket:function(){ return v310MeetTicketValid(); }, meetClear:function(){ try{ localStorage.removeItem(V310_MEET_TICKET); }catch(e){} },
      dealsOpen:v310DealsOpen, dealsClose:v310DealsClose, dealsRows:v310DealsRows,
      sosOpen:v310SosActionOpen, sosSafe:v310SosSafeClose, sosStartTrack:v310SosStartTrack,
      commSettingsOpen:v310CommSettingsOpen, commSettingsClose:v310CommSettingsClose,
      padTypeToggle:v310PadTypeToggle, idExtract:v310IdExtract, viewerEnhance:v310ViewerEnhance,
      cartOrderFix:v310FixCartOrderNow, cartBuild:v310TotalBuildFromCart, cartSnap:v310PrepareCartSnap
    }; }catch(e19){}
  }
  try{
    if(typeof document === 'undefined'){ /* 단독 실행(검사) 시에는 순수 함수만 노출 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', v310Init);
    else v310Init();
  }catch(eInit){}
})();
