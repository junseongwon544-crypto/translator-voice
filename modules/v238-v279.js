/* =====================================================================
   v238 📋 여행 전 필수 등록 — 여권 · 항공권 · 숙소 · 입국 QR · 비자 5종 통합 허브
         + 🔰 초보자용 AI 연결 화면 (쉬운 말 카드 2장 · 1분 무료 키 가이드 · 고급 설정 접기)
   ===================================================================== */
(function(){
  'use strict';
  var LANGS = ['ko','en','ja','zh','th','vi','es'];
  var V238_I18N = {
    /* ---- 📋 여행 전 필수 등록 (허브 · 배너 · 부채꼴 라벨) ---- */
    v238Pretrip:{ko:'여행 전 필수', en:'Before-trip essentials', ja:'旅行前の必須', zh:'出行前必办', th:'จำเป็นก่อนเดินทาง', vi:'Bắt buộc trước chuyến đi', es:'Esenciales antes del viaje', ru:'Что необходимо перед поездкой'},
    v238Banner:{ko:'여행 전 필수 등록 ({n}/5)', en:'Before-trip essentials ({n}/5)', ja:'旅行前の必須登録（{n}/5）', zh:'出行前必办登记（{n}/5）', th:'ลงทะเบียนจำเป็นก่อนเดินทาง ({n}/5)', vi:'Đăng ký bắt buộc trước chuyến đi ({n}/5)', es:'Registro esencial antes del viaje ({n}/5)', ru:'Все необходимое перед поездкой ({n}/5)'},
    v238BannerDone:{ko:'여행 준비 완료 (5/5)', en:'Trip prep complete (5/5)', ja:'旅行の準備完了（5/5）', zh:'出行准备完成（5/5）', th:'เตรียมพร้อมเดินทางครบแล้ว (5/5)', vi:'Chuẩn bị chuyến đi hoàn tất (5/5)', es:'Preparación del viaje completa (5/5)', ru:'Подготовка к поездке завершена (5/5)'},
    v238BannerSub:{ko:'여권 · 항공권 · 숙소 · 입국 QR · 비자', en:'Passport · Ticket · Hotel · Arrival QR · Visa', ja:'パスポート・航空券・宿・入国QR・ビザ', zh:'护照·机票·住宿·入境QR·签证', th:'พาสปอร์ต · ตั๋วเครื่องบิน · ที่พัก · QR เข้าเมือง · วีซ่า', vi:'Hộ chiếu · Vé máy bay · Khách sạn · QR nhập cảnh · Visa', es:'Pasaporte · Vuelo · Hotel · QR de entrada · Visa', ru:'Паспорт · Билет · Отель · QR-код прибытия · Виза'},
    v238BannerSubDone:{ko:'5가지 모두 끝났어요 · 이제 출발만 남았어요!', en:'All five are done · now just go!', ja:'5つすべて完了 · あとは出発だけ！', zh:'5项全部完成 · 只剩出发了！', th:'ครบทั้ง 5 อย่างแล้ว · เหลือแค่เดินทาง!', vi:'Xong cả 5 việc · giờ chỉ còn lên đường!', es:'Las cinco listas · ¡ya solo queda salir!', ru:'Все пять готовы · теперь идите!'},
    v238Title:{ko:'여행 전 필수 등록', en:'Before-trip essentials', ja:'旅行前の必須登録', zh:'出行前必办登记', th:'ลงทะเบียนจำเป็นก่อนเดินทาง', vi:'Đăng ký bắt buộc trước chuyến đi', es:'Registro esencial antes del viaje', ru:'Что необходимо перед поездкой'},
    v238Sub:{ko:'여권 · 항공권 · 숙소 · 입국 QR · 비자 — 5가지를 여기서 순서대로 끝내요', en:'Passport · Ticket · Hotel · Arrival QR · Visa — finish all five here in order', ja:'パスポート・航空券・宿・入国QR・ビザ — 5つをここで順番に済ませましょう', zh:'护照·机票·住宿·入境QR·签证 — 在这里按顺序完成这5项', th:'พาสปอร์ต · ตั๋วเครื่องบิน · ที่พัก · QR เข้าเมือง · วีซ่า — ทำครบ 5 อย่างที่นี่ตามลำดับ', vi:'Hộ chiếu · Vé máy bay · Khách sạn · QR nhập cảnh · Visa — hoàn tất cả 5 việc theo thứ tự tại đây', es:'Pasaporte · Vuelo · Hotel · QR de entrada · Visa — completa las cinco aquí en orden', ru:'Паспорт · Билет · Отель · QR-код прибытия · Виза — заполните все пять здесь по порядку.'},
    v238Count:{ko:'{n}/5', en:'{n}/5', ja:'{n}/5', zh:'{n}/5', th:'{n}/5', vi:'{n}/5', es:'{n}/5', ru:'{n}/5'},
    v238Foot:{ko:'여기서 등록한 내용은 AI 코스 · 택시 · 숙소 막차 · 입국심사와 바로 연동돼요', en:'What you register here links straight to AI courses, taxi, last train and immigration', ja:'ここで登録した内容はAIコース・タクシー・終電・入国審査とそのまま連動します', zh:'在这里登记的内容会直接联动AI路线、打车、末班车和入境审查', th:'ข้อมูลที่ลงทะเบียนที่นี่จะเชื่อมกับการวางแผน AI รถแท็กซี่ รถไฟขากลับ และการตรวจคนเข้าเมืองทันที', vi:'Những gì bạn đăng ký ở đây được liên kết ngay với lộ trình AI, taxi, chuyến cuối và nhập cảnh', es:'Lo que registres aquí se conecta al instante con rutas IA, taxi, último tren e inmigración', ru:'То, что вы регистрируете здесь, напрямую связано с курсами искусственного интеллекта, такси, последним поездом и иммиграцией.'},
    v238Close:{ko:'닫기', en:'Close', ja:'閉じる', zh:'关闭', th:'ปิด', vi:'Đóng', es:'Cerrar', ru:'Закрывать'},
    v238BackAria:{ko:'뒤로', en:'Back', ja:'戻る', zh:'返回', th:'ย้อนกลับ', vi:'Quay lại', es:'Volver', ru:'Назад'},
    v238Day:{ko:'{n}일차', en:'Day {n}', ja:'{n}日目', zh:'第{n}天', th:'วันที่ {n}', vi:'Ngày {n}', es:'Día {n}', ru:'День {n}'},
    v238MoreCount:{ko:'외 {n}곳', en:'+{n} more', ja:'ほか{n}か所', zh:'另{n}处', th:'และอีก {n} แห่ง', vi:'và {n} nơi khác', es:'y {n} más', ru:'+{n} ещё'},
    v238MoreDocs:{ko:'외 {n}장', en:'+{n} more', ja:'ほか{n}枚', zh:'另{n}张', th:'และอีก {n} ใบ', vi:'và {n} ảnh khác', es:'y {n} más', ru:'+{n} ещё'},
    v238EntryDocDefault:{ko:'입국 QR · 문서', en:'Arrival QR · document', ja:'入国QR・書類', zh:'入境QR·文件', th:'QR · เอกสารเข้าเมือง', vi:'QR · giấy tờ nhập cảnh', es:'QR · documento de entrada', ru:'QR-код прибытия · документ'},

    /* ---- ①~⑤ 단계 이름 ---- */
    v238Step1Name:{ko:'여권 정보', en:'Passport info', ja:'パスポート情報', zh:'护照信息', th:'ข้อมูลพาสปอร์ต', vi:'Thông tin hộ chiếu', es:'Datos del pasaporte', ru:'Паспортные данные'},
    v238Step2Name:{ko:'항공권 / 바우처', en:'Flight ticket / voucher', ja:'航空券・バウチャー', zh:'机票 / 凭证', th:'ตั๋วเครื่องบิน / วอเชอร์', vi:'Vé máy bay / voucher', es:'Billete / voucher', ru:'Авиабилеты/ваучер'},
    v238Step3Name:{ko:'숙소 등록', en:'Hotel', ja:'宿の登録', zh:'登记住宿', th:'ลงทะเบียนที่พัก', vi:'Đăng ký khách sạn', es:'Registro de hotel', ru:'Отель'},
    v238Step4Name:{ko:'입국 QR 등록', en:'Arrival QR', ja:'入国QRの登録', zh:'入境QR登记', th:'ลงทะเบียน QR เข้าเมือง', vi:'Đăng ký QR nhập cảnh', es:'Registro de QR de entrada', ru:'QR-код прибытия'},
    v238Step5Name:{ko:'비자 · 전자허가', en:'Visa · e-permit', ja:'ビザ・電子許可', zh:'签证·电子许可', th:'วีซ่า · e-permit', vi:'Visa · giấy phép điện tử', es:'Visa · e-permiso', ru:'Виза · электронное разрешение'},

    /* ---- 아직 등록 전일 때 보여 주는 설명 ---- */
    v238Step1Todo:{ko:'국적 · 여권번호 · 만료일을 등록해 두면 입국서류가 저절로 채워져요', en:'Save nationality, passport number and expiry — arrival forms fill themselves', ja:'国籍・パスポート番号・有効期限を登録すると入国書類が自動で埋まります', zh:'登记国籍、护照号码和有效期，入境文件会自动填好', th:'บันทึกสัญชาติ · เลขพาสปอร์ต · วันหมดอายุ ไว้แล้วเอกสารเข้าเมืองจะกรอกให้เอง', vi:'Đăng ký quốc tịch · số hộ chiếu · ngày hết hạn để tờ khai nhập cảnh tự điền', es:'Guarda nacionalidad, número y caducidad: los formularios se rellenan solos', ru:'Сохраните гражданство, номер паспорта и срок его действия — формы прибытия заполняются сами.'},
    v238Step2Todo:{ko:'e-티켓 · 예약번호 · QR/파일을 올려 두면 공항 알림과 입국서류에 쓰여요', en:'Upload the e-ticket, booking number or QR — used for flight alerts and arrival forms', ja:'eチケット・予約番号・QR/ファイルを入れると空港通知と入国書類に使われます', zh:'上传电子机票、预订号或QR/文件，用于机场提醒和入境文件', th:'อัปโหลด e-ticket · เลขที่จอง · QR/ไฟล์ ไว้ใช้แจ้งเตือนสนามบินและเอกสารเข้าเมือง', vi:'Tải e-ticket · mã đặt chỗ · QR/tệp để dùng cho thông báo sân bay và tờ khai nhập cảnh', es:'Sube el e-ticket, código de reserva o QR: se usa para avisos de vuelo y formularios', ru:'Загрузите электронный билет, номер бронирования или QR-код — они используются для оповещений о рейсах и форм прибытия.'},
    v238Step3Todo:{ko:'호텔 이름 · 주소 · 체크인을 넣어 두면 AI 코스 · 택시 · 막차 · 입국서류에 바로 연동돼요', en:'Add hotel name, address and check-in — AI courses, taxi, last train and arrival forms link right away', ja:'ホテル名・住所・チェックインを入れるとAIコース・タクシー・終電・入国書類にすぐ連動します', zh:'填写酒店名称、地址和入住日期，AI路线、打车、末班车和入境文件会立刻联动', th:'ใส่ชื่อโรงแรม · ที่อยู่ · วันเช็กอิน แล้วจะเชื่อมกับวางแผน AI รถแท็กซี่ รถไฟขากลับ และเอกสารเข้าเมืองทันที', vi:'Nhập tên khách sạn · địa chỉ · nhận phòng để liên kết ngay lộ trình AI, taxi, chuyến cuối và tờ khai nhập cảnh', es:'Pon nombre, dirección y check-in del hotel: se enlaza con rutas IA, taxi, último tren y formularios', ru:'Добавьте название отеля, адрес и регистрацию заезда — сразу же ссылка на курсы AI, такси, последний поезд и форму прибытия.'},
    v238Step4Todo:{ko:'태국 TDAC · 일본 Visit Japan Web 등 입국 신고서/QR을 올려 두세요', en:'Upload the arrival form/QR — Thailand TDAC, Japan Visit Japan Web and more', ja:'タイTDAC・日本 Visit Japan Web などの入国申告書/QRを入れておきましょう', zh:'请上传泰国TDAC、日本Visit Japan Web等入境申报单/QR', th:'อัปโหลดใบแจ้งเข้าเมือง/QR เช่น TDAC ไทย · Visit Japan Web ญี่ปุ่น ไว้เลย', vi:'Tải tờ khai/QR nhập cảnh như TDAC Thái Lan, Visit Japan Web Nhật Bản vào đây', es:'Sube el formulario/QR de entrada: TDAC de Tailandia, Visit Japan Web de Japón y más', ru:'Загрузите форму прибытия/QR — Таиланд TDAC, Япония Посетите Japan Web и многое другое'},
    v238Step5Todo:{ko:'여권 국적에 맞는 비자 · ETA · ESTA를 확인하고 ✅ 확인 완료로 표시해 두세요', en:'Check the visa · ETA · ESTA for your passport and mark ✅ confirmed', ja:'パスポート国籍に合うビザ・ETA・ESTAを確認し、✅ 確認済みにしましょう', zh:'确认与护照国籍相符的签证·ETA·ESTA，并标记✅已确认', th:'ตรวจสอบวีซ่า · ETA · ESTA ตามสัญชาติพาสปอร์ต แล้วกด ✅ ตรวจแล้ว', vi:'Kiểm tra visa · ETA · ESTA theo quốc tịch hộ chiếu rồi đánh dấu ✅ đã kiểm tra', es:'Revisa la visa · ETA · ESTA de tu pasaporte y marca ✅ confirmado', ru:'Проверьте визу · ETA · ESTA в паспорте и отметку ✅ подтверждено'},

    /* ---- 배지 · 요약 · 버튼 ---- */
    v238DoneBadge:{ko:'등록됨', en:'Registered', ja:'登録済み', zh:'已登记', th:'ลงทะเบียนแล้ว', vi:'Đã đăng ký', es:'Registrado', ru:'Зарегистрирован'},
    v238TodoBadge:{ko:'등록 필요', en:'Register now', ja:'登録が必要', zh:'需要登记', th:'ต้องลงทะเบียน', vi:'Cần đăng ký', es:'Falta registrar', ru:'Зарегистрируйтесь сейчас'},
    v239PrepTileDone:{ko:'완료', en:'Done', ja:'完了', zh:'完成', th:'เสร็จแล้ว', vi:'Xong', es:'Listo', ru:'Сделанный'},
    v239PrepTileNeed:{ko:'등록 필요 {n}/5', en:'Register now {n}/5', ja:'登録が必要 {n}/5', zh:'需要登记 {n}/5', th:'ต้องลงทะเบียน {n}/5', vi:'Cần đăng ký {n}/5', es:'Falta registrar {n}/5', ru:'Зарегистрируйтесь сейчас {n}/5'},
    v238PassNoLab:{ko:'여권번호 {no}', en:'Passport No. {no}', ja:'パスポート番号 {no}', zh:'护照号码 {no}', th:'เลขพาสปอร์ต {no}', vi:'Số hộ chiếu {no}', es:'Pasaporte n.º {no}', ru:'Паспорт № {no}'},
    v238PassExpLab:{ko:'만료 {exp}', en:'Expires {exp}', ja:'有効期限 {exp}', zh:'有效期 {exp}', th:'หมดอายุ {exp}', vi:'Hết hạn {exp}', es:'Caduca {exp}', ru:'Срок действия истекает {exp}'},
    v238GoPass:{ko:'여권 등록 · 열기', en:'Add · open passport', ja:'パスポート登録・開く', zh:'登记·打开护照', th:'ลงทะเบียน · เปิดพาสปอร์ต', vi:'Đăng ký · mở hộ chiếu', es:'Registrar · abrir pasaporte', ru:'Добавить · открыть паспорт'},
    v238GoTicket:{ko:'항공권 등록 · 열기', en:'Add · open ticket', ja:'航空券の登録・開く', zh:'登记·打开机票', th:'ลงทะเบียน · เปิดตั๋ว', vi:'Đăng ký · mở vé', es:'Registrar · abrir billete', ru:'Добавить · открытый билет'},
    v238GoHotel:{ko:'숙소 등록 · 열기', en:'Add · open hotel', ja:'宿の登録・開く', zh:'登记·打开住宿', th:'ลงทะเบียน · เปิดที่พัก', vi:'Đăng ký · mở khách sạn', es:'Registrar · abrir hotel', ru:'Добавить · открыть отель'},
    v238GoEntry:{ko:'입국 QR 등록 · 열기', en:'Add · open arrival QR', ja:'入国QRの登録・開く', zh:'登记·打开入境QR', th:'ลงทะเบียน · เปิด QR เข้าเมือง', vi:'Đăng ký · mở QR nhập cảnh', es:'Registrar · abrir QR de entrada', ru:'Добавить · открыть QR-код прибытия'},
    v238GoVisa:{ko:'비자 · 전자허가 열기', en:'Open visa · e-permit', ja:'ビザ・電子許可を開く', zh:'打开签证·电子许可', th:'เปิดวีซ่า · e-permit', vi:'Mở visa · giấy phép điện tử', es:'Abrir visa · e-permiso', ru:'Открытая виза · электронное разрешение'},
    v238VisaMark:{ko:'확인 완료로 표시', en:'Mark as checked', ja:'確認済みにする', zh:'标记为已确认', th:'ทำเครื่องหมายว่าตรวจแล้ว', vi:'Đánh dấu đã kiểm tra', es:'Marcar como revisado', ru:'Отметить как отмеченное'},
    v238VisaUnmark:{ko:'↺ 확인 완료 해제', en:'↺ Undo checked', ja:'↺ 確認済みを解除', zh:'↺ 取消已确认', th:'↺ ยกเลิกว่าตรวจแล้ว', vi:'↺ Bỏ đánh dấu', es:'↺ Quitar confirmado', ru:'↺ Отменить отмечено'},
    v238VisaChecked:{ko:'확인 완료로 표시했어요', en:'Marked as checked', ja:'確認済みにしました', zh:'已标记为确认完成', th:'ทำเครื่องหมายว่าตรวจแล้ว', vi:'Đã đánh dấu kiểm tra xong', es:'Marcado como revisado', ru:'Отмечено как проверенное'},
    v238VisaUnchecked:{ko:'확인 완료를 해제했어요', en:'Checked mark removed', ja:'確認済みを解除しました', zh:'已取消确认完成', th:'ยกเลิกเครื่องหมายว่าตรวจแล้ว', vi:'Đã bỏ đánh dấu kiểm tra', es:'Marca de revisado quitada', ru:'Флажок удален'},
    v238VisaDoneSum:{ko:'{flag} 여권 기준 비자·전자허가 확인 완료', en:'Checked visa · e-permit for a {flag} passport', ja:'{flag} パスポートのビザ・電子許可を確認済み', zh:'{flag} 护照的签证·电子许可已确认', th:'ตรวจวีซ่า · e-permit สำหรับพาสปอร์ต {flag} แล้ว', vi:'Đã kiểm tra visa · giấy phép điện tử cho hộ chiếu {flag}', es:'Visa · e-permiso revisado para pasaporte {flag}', ru:'Проверенная виза · электронное разрешение на паспорт {flag}'},
    v238VisaTodoSum:{ko:'{flag} 여권 기준 · 나라별 비자·전자허가를 확인해 보세요', en:'For a {flag} passport · check the visa · e-permit for each country', ja:'{flag} パスポート基準 · 国ごとのビザ・電子許可を確認しましょう', zh:'{flag} 护照基准 · 请确认各国签证·电子许可', th:'สำหรับพาสปอร์ต {flag} · ตรวจวีซ่า · e-permit ของแต่ละประเทศ', vi:'Theo hộ chiếu {flag} · hãy kiểm tra visa · giấy phép điện tử từng nước', es:'Para pasaporte {flag} · revisa la visa · e-permiso de cada país', ru:'Для паспорта {flag} · проверьте визу · электронное разрешение для каждой страны'},

    /* ---- 🔰 초보자용 AI 연결 화면 ---- */
    ai238Head:{ko:'어떻게 시작할까요?', en:'How would you like to start?', ja:'どのように始めますか？', zh:'想怎么开始？', th:'จะเริ่มอย่างไรดี?', vi:'Bạn muốn bắt đầu thế nào?', es:'¿Cómo quieres empezar?', ru:'Как бы вы хотели начать?'},
    ai238TrialT:{ko:'3일 무료 체험으로 바로 시작', en:'Start right away with a 3-day free trial', ja:'3日間の無料体験ですぐ始める', zh:'用3天免费试用直接开始', th:'เริ่มเลยด้วยทดลองฟรี 3 วัน', vi:'Bắt đầu ngay với 3 ngày dùng thử miễn phí', es:'Empieza ya con 3 días de prueba gratis', ru:'Начните прямо сейчас с 3-дневной бесплатной пробной версии'},
    ai238TrialD:{ko:'별도 설정 없이 지금 바로 AI 기능을 무료로 써요', en:'Use AI right now for free — no setup needed', ja:'設定なしで今すぐAI機能を無料で使えます', zh:'无需设置，现在就能免费用AI功能', th:'ใช้ฟีเจอร์ AI ฟรีได้ทันทีโดยไม่ต้องตั้งค่า', vi:'Dùng tính năng AI miễn phí ngay, không cần cài đặt', es:'Usa las funciones de IA gratis ahora mismo, sin configurar nada', ru:'Используйте AI прямо сейчас бесплатно — настройка не требуется'},
    ai238TrialLockedD:{ko:'3일 체험이 끝났어요 · 아래 🔑 구글 무료 키를 연결하면 계속 무료로 쓸 수 있어요', en:'Your 3-day trial has ended · connect a free 🔑 Google key below to keep using it free', ja:'3日間の体験が終わりました · 下の🔑無料Googleキーをつなぐと無料で続けられます', zh:'3天试用已结束 · 在下方连接🔑谷歌免费密钥即可继续免费用', th:'ทดลอง 3 วันสิ้นสุดแล้ว · เชื่อมต่อ 🔑 คีย์ Google ฟรีด้านล่างเพื่อใช้ฟรีต่อไป', vi:'Đã hết 3 ngày dùng thử · kết nối 🔑 khóa Google miễn phí bên dưới để tiếp tục miễn phí', es:'La prueba de 3 días terminó · conecta una 🔑 clave gratuita de Google abajo para seguir gratis', ru:'Ваш трехдневный пробный период закончился · подключите бесплатный 🔑 ключ Google ниже, чтобы продолжать пользоваться им бесплатно.'},
    ai238KeyT:{ko:'내 구글 무료 AI 연결하기 (계속 무료)', en:'Connect my free Google AI (free forever)', ja:'無料のGoogle AIをつなぐ（ずっと無料）', zh:'连接我的谷歌免费AI（一直免费）', th:'เชื่อมต่อ AI Google ฟรีของฉัน (ฟรีต่อเนื่อง)', vi:'Kết nối AI Google miễn phí của tôi (miễn phí tiếp)', es:'Conectar mi IA gratis de Google (gratis siempre)', ru:'Подключите мой бесплатный Google AI (бесплатно навсегда)'},
    ai238KeyD:{ko:'구글 무료 열쇠(1분 발급)를 넣으면 3일 뒤에도 계속 무료로 쓸 수 있어요', en:'Add a free Google key (takes 1 minute) and keep using it free after 3 days', ja:'無料のGoogleキー（1分で発行）を入れれば3日後も無料で使い続けられます', zh:'填入谷歌免费密钥（1分钟领取），3天后也能继续免费用', th:'ใส่คีย์ Google ฟรี (ขอได้ใน 1 นาที) แล้วใช้ฟรีต่อหลัง 3 วัน', vi:'Nhập khóa Google miễn phí (lấy trong 1 phút) để tiếp tục dùng miễn phí sau 3 ngày', es:'Pon una clave gratuita de Google (1 minuto) y sigue gratis después de 3 días', ru:'Добавьте бесплатный ключ Google (займет 1 минуту) и продолжайте использовать его бесплатно в течение 3 дней.'},
    ai238GetKey:{ko:'구글 무료 키 받으러 가기 (1분)', en:'Get a free Google key (1 min)', ja:'無料Googleキーを受け取りに行く（1分）', zh:'去领取谷歌免费密钥（1分钟）', th:'ไปรับคีย์ Google ฟรี (1 นาที)', vi:'Nhận khóa Google miễn phí (1 phút)', es:'Obtener una clave gratis de Google (1 min)', ru:'Получите бесплатный ключ Google (1 минута)'},
    /* v285: [취소] / [확인] 두 버튼 */
    ai238Cancel:{ko:'취소', en:'Cancel', ja:'キャンセル', zh:'取消', th:'ยกเลิก', vi:'Hủy', es:'Cancelar', ru:'Отмена'},
    ai238Ok:{ko:'확인', en:'OK', ja:'確認', zh:'确认', th:'ตกลง', vi:'OK', es:'Aceptar', ru:'ХОРОШО'},
    /* v299: 「1. 무료 키 받기」 옆 [확인] → [받기] */
    ai286Get:{ko:'받기', en:'Get', ja:'取得', zh:'获取', th:'รับ', vi:'Nhận', es:'Obtener', ru:'Получать'},
    /* v286: 「어떻게 시작할까요?」 #ai238KeyPane 단계 헤더 — 1. 무료 키 받기 · 2. 붙여넣기 */
    ai286SecGet:{ko:'1. 무료 키 받기', en:'1. Get free key', ja:'1. 無料キーを取得', zh:'1. 领取免费密钥', th:'1. รับคีย์ฟรี', vi:'1. Nhận khóa miễn phí', es:'1. Obtener clave gratis', ru:'1. Получите бесплатный ключ'},
    ai286SecPaste:{ko:'2. 붙여넣기', en:'2. Paste', ja:'2. 貼り付け', zh:'2. 粘贴', th:'2. วาง', vi:'2. Dán', es:'2. Pegar', ru:'2. Вставить'},
    aiConnectPasted:{ko:'붙여넣었어요 · 연결 확인을 눌러 주세요', en:'Pasted · now tap Check', ja:'貼り付けました · 接続確認を押してください', zh:'已粘贴 · 请点检查连接', th:'วางแล้ว · แตะตรวจสอบการเชื่อมต่อ', vi:'Đã dán · hãy nhấn Kiểm tra kết nối', es:'Pegado · ahora toca Comprobar conexión', ru:'Вставлено · теперь нажмите «Проверить»'},
    aiConnectPasteFail:{ko:'붙여넣기가 안 됐어요 · 키를 길게 눌러 붙여넣어 주세요', en:'Could not paste · long-press the field to paste', ja:'貼り付けできません · 欄を長押しして貼り付けてください', zh:'粘贴失败 · 请长按输入框粘贴', th:'วางไม่ได้ · กดค้างที่ช่องแล้ววาง', vi:'Không dán được · nhấn giữ ô rồi dán', es:'No se pudo pegar · mantén pulsado el campo para pegar', ru:'Не удалось вставить · нажмите и удерживайте поле, чтобы вставить'},
    ai238Step1:{ko:'구글 로그인', en:'Sign in to Google', ja:'Googleにログイン', zh:'登录谷歌', th:'เข้าสู่ระบบ Google', vi:'Đăng nhập Google', es:'Inicia sesión en Google', ru:'Войдите в Google'},
    ai238Step2:{ko:'파란 버튼 [API 키 만들기] 클릭', en:'Click the blue [Create API key] button', ja:'青い［APIキーを作成］ボタンを押す', zh:'点击蓝色按钮 [创建API密钥]', th:'กดปุ่มสีน้ำเงิน [สร้างคีย์ API]', vi:'Bấm nút xanh [Tạo khóa API]', es:'Pulsa el botón azul [Crear clave de API]', ru:'Нажмите синюю кнопку [Создать ключ API]'},
    ai238Step3:{ko:'복사한 키를 아래 칸에 붙여넣고 [확인] 한 번이면 끝나요', en:'Paste the copied key below and tap [Check] once — done', ja:'コピーしたキーを下の欄に貼り付けて［確認］を1回押せば完了', zh:'把复制的密钥粘贴到下方输入框，点一次 [确认] 即可', th:'วางคีย์ที่คัดลอกไว้ในช่องด้านล่างแล้วกด [ตรวจสอบ] ครั้งเดียวก็เสร็จ', vi:'Dán khóa đã sao chép vào ô bên dưới rồi bấm [Kiểm tra] một lần là xong', es:'Pega la clave copiada abajo y pulsa [Comprobar] una vez y listo', ru:'Вставьте скопированный ключ ниже и один раз нажмите [Проверить] — готово.'},
    ai238AdvToggle:{ko:'고급 설정 (개발자용) ▾', en:'Advanced settings (for developers) ▾', ja:'詳細設定（開発者向け）▾', zh:'高级设置（开发者用）▾', th:'ตั้งค่าขั้นสูง (สำหรับนักพัฒนา) ▾', vi:'Cài đặt nâng cao (cho nhà phát triển) ▾', es:'Ajustes avanzados (para desarrolladores) ▾', ru:'Расширенные настройки (для разработчиков) ▾'},
    ai238AdvToggleOpen:{ko:'고급 설정 (개발자용) ▴', en:'Advanced settings (for developers) ▴', ja:'詳細設定（開発者向け）▴', zh:'高级设置（开发者用）▴', th:'ตั้งค่าขั้นสูง (สำหรับนักพัฒนา) ▴', vi:'Cài đặt nâng cao (cho nhà phát triển) ▴', es:'Ajustes avanzados (para desarrolladores) ▴', ru:'Расширенные настройки (для разработчиков) ▴'},
    ai238AdvHint:{ko:'보통은 안 눌러도 돼요 · 다른 AI(Cloudflare)를 직접 쓸 때만 열어요', en:'You normally do not need this · open only to use another AI (Cloudflare) directly', ja:'普段は押さなくて大丈夫 · 別のAI（Cloudflare）を直接使うときだけ開きます', zh:'通常不用点 · 只在想直接用其他AI（Cloudflare）时打开', th:'ปกติไม่ต้องกด · เปิดเฉพาะตอนจะใช้ AI อื่น (Cloudflare) โดยตรง', vi:'Thường không cần bấm · chỉ mở khi muốn dùng AI khác (Cloudflare) trực tiếp', es:'Normalmente no hace falta · ábrelo solo para usar directamente otra IA (Cloudflare)', ru:'Обычно вам это не нужно · открывать только для непосредственного использования другого AI (Cloudflare)'},
    ai238TrialPicked:{ko:'3일 무료 체험으로 시작할게요 · 지금 바로 AI 기능을 써 보세요', en:'Starting with the 3-day free trial · try the AI features now', ja:'3日間の無料体験で始めます · 今すぐAI機能を使ってみましょう', zh:'用3天免费试用开始 · 现在就试试AI功能吧', th:'เริ่มด้วยทดลองฟรี 3 วัน · ลองใช้ฟีเจอร์ AI ได้เลย', vi:'Bắt đầu với 3 ngày dùng thử miễn phí · dùng thử tính năng AI ngay', es:'Empezamos con 3 días de prueba gratis · prueba ya las funciones de IA', ru:'Начиная с трехдневной бесплатной пробной версии · попробуйте функции искусственного интеллекта прямо сейчас'},
    ai238TrialLockedToast:{ko:'3일 무료 체험이 끝났어요 · 🔑 내 구글 무료 AI 연결하기를 눌러 주세요', en:'The 3-day free trial has ended · tap 🔑 Connect my free Google AI', ja:'3日間の無料体験が終わりました · 🔑 無料のGoogle AIをつなぐを押してください', zh:'3天免费试用已结束 · 请点 🔑 连接我的谷歌免费AI', th:'ทดลองฟรี 3 วันสิ้นสุดแล้ว · กด 🔑 เชื่อมต่อ AI Google ฟรีของฉัน', vi:'Đã hết 3 ngày dùng thử · hãy bấm 🔑 Kết nối AI Google miễn phí của tôi', es:'La prueba gratis de 3 días terminó · pulsa 🔑 Conectar mi IA gratis de Google', ru:'Трехдневная бесплатная пробная версия закончилась · нажмите 🔑 Подключите мой бесплатный Google AI.'},
    /* v290: 📋 1~5 연속 등록 하단 버튼 · 여권번호 마스킹 */
    v290Close:{ko:'닫기', en:'Close', ja:'閉じる', zh:'关闭', th:'ปิด', vi:'Đóng', es:'Cerrar', ru:'Закрывать'},
    v290Next:{ko:'다음 →', en:'Next →', ja:'次へ →', zh:'下一步 →', th:'ถัดไป →', vi:'Tiếp theo →', es:'Siguiente →', ru:'Далее →'},
    v290Done:{ko:'완료', en:'Done', ja:'完了', zh:'完成', th:'เสร็จสิ้น', vi:'Hoàn tất', es:'Listo', ru:'Сделанный'},
    /* v291: 📋 붙여넣기 — 빈 클립보드 / 키 형식 아님 구분 안내 */
    v291ClipEmpty:{ko:'클립보드가 비어 있어요 · 키를 복사한 뒤 다시 눌러 주세요', en:'The clipboard is empty · copy the key and tap again', ja:'クリップボードが空です · キーをコピーしてからもう一度押してください', zh:'剪贴板是空的 · 请复制密钥后再点一次', th:'คลิปบอร์ดว่างอยู่ · คัดลอกคีย์แล้วแตะใหม่อีกครั้ง', vi:'Bảng nhớ tạm đang trống · hãy sao chép khóa rồi bấm lại', es:'El portapapeles está vacío · copia la clave y pulsa de nuevo', ru:'Буфер обмена пуст · скопируйте ключ и нажмите еще раз'},
    v291ClipNotKey:{ko:'클립보드에 있는 글자가 키 형식이 아니에요 · Gemini API 키(AIza…)를 복사해 주세요', en:'The clipboard text is not a key · copy the Gemini API key (AIza…)', ja:'クリップボードの文字はキーの形式ではありません · Gemini API キー（AIza…）をコピーしてください', zh:'剪贴板里的文字不是密钥格式 · 请复制 Gemini API 密钥（AIza…）', th:'ข้อความในคลิปบอร์ดไม่ใช่รูปแบบคีย์ · คัดลอกคีย์ Gemini API (AIza…)', vi:'Văn bản trong bảng nhớ tạm không đúng định dạng khóa · hãy sao chép khóa Gemini API (AIza…)', es:'El texto del portapapeles no tiene formato de clave · copia la clave de Gemini API (AIza…)', ru:'Текст буфера обмена не является ключом · скопируйте ключ Gemini API (AIza…)'},
    /* v296: 📋 붙여넣기 읽기 실패 원인별 안내 — 포커스 없음 / 타임아웃 / 오류 (모두 길게 눌러 붙여넣기 안내 포함) */
    v291ClipNoFocus:{ko:'지금은 클립보드를 읽을 수 없어요 · 입력칸을 길게 눌러 붙여넣어 주세요', en:'Cannot read the clipboard right now · press and hold the input field to paste', ja:'今はクリップボードを読めません · 入力欄を長押しして貼り付けてください', zh:'现在无法读取剪贴板 · 请长按输入框粘贴', th:'อ่านคลิปบอร์ดไม่ได้ในตอนนี้ · กดค้างที่ช่องกรอกเพื่อวาง', vi:'Không thể đọc bảng nhớ tạm lúc này · nhấn giữ ô nhập để dán', es:'No se puede leer el portapapeles ahora · mantén pulsado el campo para pegar', ru:'Невозможно прочитать буфер обмена прямо сейчас · нажмите и удерживайте поле ввода, чтобы вставить'},
    v291ClipTimeout:{ko:'클립보드를 읽는 데 시간이 너무 걸렸어요 · 입력칸을 길게 눌러 붙여넣어 주세요', en:'Reading the clipboard took too long · press and hold the input field to paste', ja:'クリップボードの読み込みに時間がかかりすぎました · 入力欄を長押しして貼り付けてください', zh:'读取剪贴板超时 · 请长按输入框粘贴', th:'อ่านคลิปบอร์ดใช้เวลานานเกินไป · กดค้างที่ช่องกรอกเพื่อวาง', vi:'Đọc bảng nhớ tạm quá lâu · nhấn giữ ô nhập để dán', es:'La lectura del portapapeles tardó demasiado · mantén pulsado el campo para pegar', ru:'Чтение буфера обмена заняло слишком много времени · нажмите и удерживайте поле ввода, чтобы вставить'},
    v291ClipError:{ko:'클립보드를 읽지 못했어요 · 입력칸을 길게 눌러 붙여넣어 주세요', en:'Could not read the clipboard · press and hold the input field to paste', ja:'クリップボードを読めませんでした · 入力欄を長押しして貼り付けてください', zh:'无法读取剪贴板 · 请长按输入框粘贴', th:'อ่านคลิปบอร์ดไม่สำเร็จ · กดค้างที่ช่องกรอกเพื่อวาง', vi:'Không đọc được bảng nhớ tạm · nhấn giữ ô nhập để dán', es:'No se pudo leer el portapapeles · mantén pulsado el campo para pegar', ru:'Не удалось прочитать буфер обмена · нажмите и удерживайте поле ввода, чтобы вставить'},
    /* v305 비자 승인서 첨부(기기에만 저장) */
    visaDocBlock:{ko:'비자 승인서 · 전자허가 첨부 (기기에만 저장)', en:'Visa approval · e-permit attachment (saved on this device only)', ja:'ビザ承認書・電子許可の添付（この端末にのみ保存）', zh:'签证批准书·电子许可附件（仅保存在本机）', th:'แนบหนังสืออนุมัติวีซ่า · e-permit (บันทึกในเครื่องเท่านั้น)', vi:'Đính kèm thư chấp thuận visa · e-permit (chỉ lưu trên máy)', es:'Aprobación de visa · e-permiso adjunto (solo en este dispositivo)', ru:'Одобрение визы · Приложение к электронному разрешению (сохраняется только на этом устройстве)'},
    visaDocCam:{ko:'승인서 촬영', en:'Photo of approval', ja:'承認書を撮影', zh:'拍摄批准书', th:'ถ่ายภาพหนังสืออนุมัติ', vi:'Chụp thư chấp thuận', es:'Foto de la aprobación', ru:'Фото одобрения'},
    visaDocFile:{ko:'승인서 · PDF · QR 올리기', en:'Upload approval · PDF · QR', ja:'承認書・PDF・QRをアップロード', zh:'上传批准书·PDF·QR', th:'อัปโหลดหนังสืออนุมัติ · PDF · QR', vi:'Tải lên thư chấp thuận · PDF · QR', es:'Subir aprobación · PDF · QR', ru:'Загрузить одобрение · PDF · QR'},
    visaDocQr:{ko:'QR 이미지 올리기', en:'Upload QR image', ja:'QR画像をアップロード', zh:'上传QR图片', th:'อัปโหลดภาพ QR', vi:'Tải lên ảnh QR', es:'Subir imagen QR', ru:'Загрузить QR-изображение'},
    visaDocNone:{ko:'아직 올린 승인서가 없어요 · 올리면 🪪 입국·출국심사 한꺼번에 보기에 자동으로 보여요', en:'No approval uploaded yet · once uploaded it shows in 🪪 All immigration documents at once', ja:'まだ承認書がありません · 上げると🪪 入国・出国審査まとめて見るに自動で表示されます', zh:'还没有上传批准书 · 上传后会自动显示在🪪 入境·出境审查一次看中', th:'ยังไม่มีหนังสืออนุมัติ · เมื่ออัปโหลดแล้วจะแสดงใน 🪪 ดูเอกสารตรวจคนเข้าเมืองทั้งหมดพร้อมกัน', vi:'Chưa có thư chấp thuận · khi tải lên sẽ tự hiện trong 🪪 Xem toàn bộ giấy tờ nhập cảnh', es:'Aún no hay aprobación · al subirla aparecerá en 🪪 Ver todos los documentos de inmigración', ru:'Одобрение еще не загружено · после загрузки оно отображается 🪪 Все иммиграционные документы сразу'},
    visaDocLinked:{ko:'올린 승인서 {n}장 · 🪪 입국·출국심사 한꺼번에 보기에 자동 연결됨', en:'{n} approval file(s) · linked automatically to 🪪 All immigration documents at once', ja:'承認書 {n}枚 · 🪪 入国・出国審査まとめて見るに自動連携', zh:'已上传批准书 {n}张 · 已自动连接到🪪 入境·出境审查一次看', th:'หนังสืออนุมัติ {n} ไฟล์ · เชื่อมต่ออัตโนมัติกับ 🪪 ดูเอกสารตรวจคนเข้าเมืองทั้งหมด', vi:'{n} tệp chấp thuận · tự động liên kết với 🪪 Xem toàn bộ giấy tờ nhập cảnh', es:'{n} archivo(s) de aprobación · enlazado automáticamente a 🪪 Ver todos los documentos de inmigración', ru:'{n} файл(ы) одобрения · автоматически связан с 🪪 всеми иммиграционными документами одновременно'},
    visaDocSaved:{ko:'비자 승인서를 기기에만 저장하고 입국심사 보기에 연결했어요', en:'Saved the visa approval on this device only and linked it to the immigration viewer', ja:'ビザ承認書を端末にのみ保存し、入国審査ビューアに連携しました', zh:'已将签证批准书仅保存在本机，并关联到入境审查查看器', th:'บันทึกหนังสืออนุมัติวีซ่าในเครื่องเท่านั้นและเชื่อมกับตัวดูการตรวจคนเข้าเมืองแล้ว', vi:'Đã lưu thư chấp thuận visa chỉ trên máy và liên kết với trình xem nhập cảnh', es:'Aprobación de visa guardada solo en este dispositivo y enlazada al visor de inmigración', ru:'Сохранил одобрение визы только на этом устройстве и связал его с программой просмотра иммиграционной службы.'},
    visaDocFail:{ko:'파일을 읽지 못했어요 · 다시 시도해 주세요', en:'Could not read the file · please try again', ja:'ファイルを読み込めませんでした · もう一度お試しください', zh:'无法读取文件 · 请重试', th:'อ่านไฟล์ไม่ได้ · กรุณาลองอีกครั้ง', vi:'Không đọc được tệp · hãy thử lại', es:'No se pudo leer el archivo · inténtalo de nuevo', ru:'Не удалось прочитать файл · попробуйте еще раз'},
    visaDocTitle:{ko:'비자 승인서', en:'Visa approval', ja:'ビザ承認書', zh:'签证批准书', th:'หนังสืออนุมัติวีซ่า', vi:'Thư chấp thuận visa', es:'Aprobación de visa', ru:'Одобрение визы'},
    visaDocPdfCard:{ko:'PDF 비자 승인서', en:'Visa approval PDF', ja:'ビザ承認書 PDF', zh:'签证批准书 PDF', th:'หนังสืออนุมัติวีซ่า PDF', vi:'PDF thư chấp thuận visa', es:'PDF de aprobación de visa', ru:'Одобрение визы PDF'},
    visaDocPdfStored:{ko:'기기에 저장됨 · 원본 PDF', en:'Saved on device · original PDF', ja:'端末に保存済み · 元のPDF', zh:'已保存在本机 · 原始PDF', th:'บันทึกในเครื่อง · PDF ต้นฉบับ', vi:'Đã lưu trên máy · PDF gốc', es:'Guardado en el dispositivo · PDF original', ru:'Сохранено на устройстве · исходный PDF-файл'},
    visaUndoStay:{ko:'확인 완료를 해제했어요', en:'Checked mark removed', ja:'確認済みを解除しました', zh:'已取消确认完成', th:'ยกเลิกเครื่องหมายว่าตรวจแล้ว', vi:'Đã bỏ đánh dấu kiểm tra', es:'Marca de revisado quitada', ru:'Флажок удален'},
  };
  /* jb215 사전에 합친다 — 부채꼴 라벨(v215T) · 서랍(v234T)에서도 같은 키를 찾는다 */
  try{
    var __I = window.jb215 && window.jb215.i18n;
    if(__I){ for(var __k in V238_I18N){ if(Object.prototype.hasOwnProperty.call(V238_I18N, __k) && !__I[__k]) __I[__k] = V238_I18N[__k]; } }
  }catch(eI238){}
  try{ if(typeof window !== 'undefined') window.V238_I18N = V238_I18N; }catch(eI238b){}

  function uiLang(){
    var l = 'ko';
    try{ l = localStorage.getItem('ui_lang_v1') || 'ko'; }catch(e){}
    l = String(l || 'ko');
    if(l === 'zh-TW' || l === 'zh-CN' || l === 'zh_CN') l = 'zh';
    if(LANGS.indexOf(l) < 0) l = 'en';   /* v308: 내장 7개 국어 밖이면 한국어 대신 영어로 */
    return l;
  }
  function tr(k, vars){
    var row = V238_I18N[k];
    var l = uiLang();
    var s = row ? (row[l] || row.ko || row.en || '') : '';
    if(!s) s = String(k);
    if(vars){
      for(var p in vars){ if(Object.prototype.hasOwnProperty.call(vars, p)) s = s.split('{' + p + '}').join(String(vars[p])); }
    }
    return s;
  }
  function esc(x){ return String(x == null ? '' : x).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
  function tr305(k, vars){
    var row = V238_I18N[k], l = uiLang(), s = row ? (row[l] || row.ko || row.en || '') : '';
    if(!s) s = String(k);
    if(vars){ for(var p in vars){ if(Object.prototype.hasOwnProperty.call(vars, p)) s = s.split('{' + p + '}').join(String(vars[p])); } }
    return s;
  }
  function gid(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function setText(id, s){ var e = gid(id); if(e && e.textContent !== s) e.textContent = s; return e; }
  function toast238(m){ try{ if(typeof toast === 'function'){ toast(m); return; } }catch(e){} try{ if(window.v234Toast) window.v234Toast(m); }catch(e2){} }

  /* ---- 저장소 (기존 금고 meta 100% 연동) ---- */
  var META_KEY = 'jb169_vault_meta_v1';
  var PRETRIP_KEY = 'jb238_pretrip_v1';
  function readMeta(){
    try{ var raw = localStorage.getItem(META_KEY); var o = raw ? JSON.parse(raw) : null; return (o && typeof o === 'object') ? o : {}; }catch(e){ return {}; }
  }
  function readPreTrip(){
    try{ var raw = localStorage.getItem(PRETRIP_KEY); var o = raw ? JSON.parse(raw) : null; return (o && typeof o === 'object') ? o : {}; }catch(e){ return {}; }
  }
  function writePreTrip(o){ try{ localStorage.setItem(PRETRIP_KEY, JSON.stringify(o || {})); }catch(e){} }

  var NAT_ALIAS = {
    KR:['KOR','KOREA','REPUBLIC OF KOREA','대한민국','한국'], US:['USA','UNITED STATES','UNITED STATES OF AMERICA','AMERICA','미국'],
    JP:['JPN','JAPAN','일본'], CN:['CHN','CHINA','P R CHINA','PRC','중국'], TH:['THA','THAILAND','태국'], VN:['VNM','VIETNAM','VIET NAM','베트남'],
    ES:['ESP','SPAIN','스페인'], GB:['GBR','UK','UNITED KINGDOM','영국'], FR:['FRA','FRANCE','프랑스'], DE:['DEU','GERMANY','독일'],
    CA:['CAN','CANADA','캐나다'], AU:['AUS','AUSTRALIA','호주'], TW:['TWN','TAIWAN','대만'], SG:['SGP','SINGAPORE','싱가포르'],
    MY:['MYS','MALAYSIA','말레이시아'], ID:['IDN','INDONESIA','인도네시아'], PH:['PHL','PHILIPPINES','필리핀'], IN:['IND','INDIA','인도']
  };
  var NAT_FLAG = { KR:'🇰🇷', US:'🇺🇸', JP:'🇯🇵', CN:'🇨🇳', TH:'🇹🇭', VN:'🇻🇳', ES:'🇪🇸', GB:'🇬🇧', FR:'🇫🇷', DE:'🇩🇪', CA:'🇨🇦', AU:'🇦🇺', TW:'🇹🇼', SG:'🇸🇬', MY:'🇲🇾', ID:'🇮🇩', PH:'🇵🇭', IN:'🇮🇳' };
  var LANG_NAT = { ko:'KR', en:'US', ja:'JP', zh:'CN', th:'TH', vi:'VN', es:'ES', ru:'НАС' };
  function normNat(raw){
    var s = String(raw == null ? '' : raw).toUpperCase().replace(/[._\-\/,()]/g, ' ').replace(/\s+/g, ' ').trim();
    if(!s) return '';
    if(NAT_FLAG[s]) return s;
    for(var c in NAT_ALIAS){
      if(!Object.prototype.hasOwnProperty.call(NAT_ALIAS, c)) continue;
      var al = NAT_ALIAS[c];
      for(var i = 0; i < al.length; i++){
        var a = String(al[i]).toUpperCase();
        if(/^[A-Z ]+$/.test(a)){ if(s === a || s.indexOf(a) >= 0) return c; }
        else if(String(raw).indexOf(al[i]) >= 0) return c;
      }
    }
    return '';
  }
  function natText(raw){
    var c = normNat(raw);
    if(c) return { code:c, txt:NAT_FLAG[c] || '' };
    return { code:'', txt:String(raw == null ? '' : raw).trim() };
  }

  function v238State(){
    var m = readMeta();
    var p = (m.passport && typeof m.passport === 'object') ? m.passport : {};
    var t = (m.ticket && typeof m.ticket === 'object') ? m.ticket : {};
    var rt = (m.returnTicket && typeof m.returnTicket === 'object') ? m.returnTicket : {};
    var hs = (m.hotels && m.hotels.length) ? m.hotels : [];
    var ds = (m.entryDocs && m.entryDocs.length) ? m.entryDocs : [];
    var pt = readPreTrip();
    var visaDone = !!(pt.visa && pt.visa.done);

    var passDone = !!(p.no || p.exp);
    var tickDone = !!(t.flight || t.date || t.from || t.to || rt.flight || rt.date || rt.from || rt.to);
    var hotelDone = hs.length > 0;
    var entryDone = ds.length > 0;

    var pnat = natText(p.nat);
    var pb = [];
    if(pnat.txt) pb.push(pnat.txt);
    /* v290 🔒 요약 카드에는 여권번호 전체를 노출하지 않는다 — 앞 4자리 + **** (전체 번호는 여권 등록 · 열기 안에서만) */
    if(p.no){
      var pno = String(p.no).replace(/\s+/g, '');
      var pmask = (pno.length > 4) ? (pno.slice(0, 4) + '****') : (pno.slice(0, Math.min(2, pno.length)) + '****');
      pb.push(tr('v238PassNoLab', { no:pmask }));
    }
    if(p.exp) pb.push(tr('v238PassExpLab', { exp:String(p.exp) }));
    var passSum = pb.join(' · ');

    function fbit(f, pre){
      var fl = String(f.flight || '').trim(), dt = String(f.date || '').trim();
      var fr = String(f.from || '').trim(), to = String(f.to || '').trim();
      var a = [];
      if(fl) a.push(fl);
      if(fr || to) a.push((fr || '?') + '→' + (to || '?'));
      if(dt) a.push(dt);
      return a.length ? (pre + ' ' + a.join(' · ')) : '';
    }
    var tickBits = [];
    var ob = fbit(t, '🛫'); if(ob) tickBits.push(ob);
    var rb = fbit(rt, '🛬'); if(rb) tickBits.push(rb);
    var tickSum = tickBits.join('   ');

    var h0 = hs[0] || {};
    var hName = String(h0.name || h0.addr || '').trim();
    var hWhen = String(h0.date || '').trim() || (h0.day ? tr('v238Day', { n:String(h0.day) }) : '');
    var hotelSum = hName + (hWhen ? ' · ' + hWhen : '');
    if(hs.length > 1) hotelSum += ' ' + tr('v238MoreCount', { n:String(hs.length - 1) });

    var dPick = ds[0] || null;
    for(var di = 0; di < ds.length; di++){ if(String(ds[di].kind) === 'qr'){ dPick = ds[di]; break; } }
    var dTitle = String((dPick && (dPick.title || dPick.name)) || tr('v238EntryDocDefault'));
    var entrySum = dTitle + (ds.length > 1 ? (' ' + tr('v238MoreDocs', { n:String(ds.length - 1) })) : '');

    var vcode = normNat(p.nat);
    if(!vcode){ try{ var ov = String(localStorage.getItem('jb227_visa_nat_v1') || '').toUpperCase(); if(NAT_FLAG[ov]) vcode = ov; }catch(eV){} }
    if(!vcode) vcode = LANG_NAT[uiLang()] || 'US';
    var vflag = NAT_FLAG[vcode] || '🌐';
    var visaSum = visaDone ? tr('v238VisaDoneSum', { flag:vflag }) : tr('v238VisaTodoSum', { flag:vflag });

    var done = { passport:passDone, ticket:tickDone, hotel:hotelDone, entry:entryDone, visa:visaDone };
    var cnt = 0; for(var kd in done){ if(Object.prototype.hasOwnProperty.call(done, kd) && done[kd]) cnt++; }
    return { done:done, doneCount:cnt, total:5, sums:{ passport:passSum, ticket:tickSum, hotel:hotelSum, entry:entrySum, visa:visaSum } };
  }
  window.v238PreTripState = v238State;

  function badgeHtml(done){
    return done ? ('<span class="v238badge done">' + esc(tr('v238DoneBadge')) + '</span>')
                : ('<span class="v238badge todo">' + esc(tr('v238TodoBadge')) + '</span>');
  }
  function stepHtml(n, name, done, sum, todoDesc, goAct, goLabel, extra, after){
    return '<div class="v238step' + (done ? ' done' : '') + '" data-v238-step="' + n + '">'
      + '<div class="v238stepno" aria-hidden="true">' + n + '</div>'
      + '<div class="v238stepmain">'
      + '<div class="v238stephead"><span class="v238stepname">' + esc(name) + '</span>' + badgeHtml(done) + '</div>'
      + (done ? ('<p class="v238stepsum">' + esc(sum) + '</p>') : ('<p class="v238stepdesc">' + esc(todoDesc) + '</p>'))
      + '<div class="v238stepbtns"><button type="button" class="v238go" data-v238-act="' + goAct + '">' + esc(goLabel) + '</button>' + (extra || '') + '</div>'
      + (after || '') + '</div></div>';
  }

  /* v239: 5단계 카드 HTML — v238 통합 허브(#v238PreTripList)와 🧳 여행 비서 펼침 목록(#v205PrepSteps)이 함께 쓴다 */
  function v238StepsHtml(st){
    var h = '';
    h += stepHtml(1, tr('v238Step1Name'), st.done.passport, st.sums.passport, tr('v238Step1Todo'), 'passport', tr('v238GoPass'), '');
    h += stepHtml(2, tr('v238Step2Name'), st.done.ticket, st.sums.ticket, tr('v238Step2Todo'), 'ticket', tr('v238GoTicket'), '');
    h += stepHtml(3, tr('v238Step3Name'), st.done.hotel, st.sums.hotel, tr('v238Step3Todo'), 'hotel', tr('v238GoHotel'), '');
    h += stepHtml(4, tr('v238Step4Name'), st.done.entry, st.sums.entry, tr('v238Step4Todo'), 'entry', tr('v238GoEntry'), '');
    var vx = st.done.visa
      ? '<button type="button" class="v238go ghost" data-v238-act="visaUndo">' + esc(tr('v238VisaUnmark')) + '</button>'
      : '<button type="button" class="v238go ghost" data-v238-act="visaDone">' + esc(tr('v238VisaMark')) + '</button>';
    h += stepHtml(5, tr('v238Step5Name'), st.done.visa, st.sums.visa, st.sums.visa, 'visa', tr('v238GoVisa'), vx, v305VisaAttachHtml());
    return h;
  }
  /* v239: 🧳 여행 비서 펼침 목록 — 같은 5단계 · 같은 0/5 개수 · 같은 진행 막대 · 같은 data-v238-act 버튼 */
  function v238PaintInline(){
    var box = gid('v205PrepSteps');
    if(box){
      var st = v238State();
      var h = '';
      h += '<div class="v238inhead"><span class="v238intitle">' + esc(tr('v238Title')) + '</span>'
         + '<span class="v238count">' + esc(tr('v238Count', { n:String(st.doneCount) })) + '</span></div>';
      h += '<div class="v238bar"><span class="v238barfill" style="width:' + Math.round(st.doneCount * 100 / 5) + '%"></span></div>';
      h += v238StepsHtml(st);
      box.innerHTML = h;
    }
    try{ v238PaintPrepBadge(); }catch(ePB0){}
    return !!box;
  }
  window.v238PaintInline = v238PaintInline;
  window.v238StepsHtml = v238StepsHtml;
  /* v239: 🧭 여행 전 필수 등록 타일 상태 배지 — 5/5 전엔 0/5(주황) · 5/5 면 ✅ 완료(초록) */
  function v238PaintPrepBadge(){
    var b = gid('v239PrepBadge'); if(!b) return false;
    var st = v238State();
    var done = st.doneCount >= 5;
    b.textContent = done ? tr('v239PrepTileDone') : tr('v238Count', { n:String(st.doneCount) });
    try{ if(b.classList){ if(done) b.classList.add('done'); else b.classList.remove('done'); } }catch(e0){}
    var tg = gid('v205PrepToggle');
    if(tg && tg.setAttribute){
      var label = tr('v238Title').replace(/^📋\s*/, '');
      var stt = done ? tr('v239PrepTileDone') : tr('v239PrepTileNeed', { n:String(st.doneCount) });
      try{ tg.setAttribute('aria-label', label + ' · ' + stt); }catch(e1){}   /* v365 (#17): 앞 이모지 제거 */
      try{ tg.setAttribute('title', label + ' · ' + stt); }catch(e2){}
    }
    return true;
  }
  window.v238PaintPrepBadge = v238PaintPrepBadge;

  function v238PreTripPaint(){
    var list = gid('v238PreTripList'); if(!list) return false;
    var st = v238State();
    try{ v238PaintPrepBadge(); }catch(ePB1){}
    list.innerHTML = v238StepsHtml(st);
    setText('v238PreTripCount', tr('v238Count', { n:String(st.doneCount) }));
    var fill = gid('v238PreTripBarFill');
    if(fill && fill.style) fill.style.width = Math.round(st.doneCount * 100 / 5) + '%';
    var md = gid('v238PreTripModal');
    if(md){ try{ md.classList.toggle('allDone', st.doneCount >= 5); }catch(e){} }
    setText('v238PreTripTitle', tr('v238Title'));
    setText('v238PreTripSub', tr('v238Sub'));
    setText('v238PreTripFoot', tr('v238Foot'));
    setText('v238PreTripClose', tr('v238Close'));
    var bk = gid('v238PreTripBack'); if(bk){ try{ bk.setAttribute('aria-label', tr('v238BackAria')); }catch(e){} }
    try{ v238PaintInline(); }catch(eInl){}   // v239: 🧳 여행 비서 펼침 목록도 함께 최신 상태로
    return true;
  }
  window.v238PreTripPaint = v238PreTripPaint;

  window.v238PaintBanner = function(){
    var b = gid('v238PreTripBanner'); if(!b) return false;
    var st = v238State();
    var done = st.doneCount >= 5;
    var title = done ? tr('v238BannerDone') : tr('v238Banner', { n:String(st.doneCount) });
    var sub = done ? tr('v238BannerSubDone') : tr('v238BannerSub');
    var ti = gid('v238BannerTitle'), su = gid('v238BannerSub');
    if(ti) ti.textContent = title;
    if(su) su.textContent = sub;
    try{ b.classList.toggle('done', done); }catch(e){}
    try{ b.setAttribute('aria-label', title + ' · ' + sub); }catch(e){}
    return true;
  };

  window.v238PreTripOpen = function(){
    var m = gid('v238PreTripModal'); if(!m) return false;
    v290PrepStep = 0;
    v238PreTripPaint();
    m.hidden = false;
    try{ document.body.classList.add('v238Open'); }catch(e){}
    return true;
  };
  window.v238PreTripClose = function(){
    var m = gid('v238PreTripModal'); if(!m) return false;
    m.hidden = true;
    try{ document.body.classList.remove('v238Open'); }catch(e){}
    try{ window.v238PreTripRefresh(); }catch(e){}
    return true;
  };
  window.v238PreTripRefresh = function(){
    var m = gid('v238PreTripModal');
    if(m && !m.hidden){ try{ v238PreTripPaint(); }catch(e){} }
    try{ window.v238PaintBanner(); }catch(e2){}
    try{ v238PaintInline(); }catch(e3){}   // v239: 🧳 여행 비서 펼침 목록 · 타일 상태 배지도 늘 같은 상태로
    try{ v238PaintPrepBadge(); }catch(e4){}
    return true;
  };

  /* ---- 각 단계 열기 (기존 창 그대로) ---- */
  function openPassport(){
    v290PrepStep = 1;
    try{ v290SyncBars(); }catch(e0){}
    try{ if(window.jb169 && typeof window.jb169.open === 'function') return !!window.jb169.open(); }catch(e){}
    return false;
  }
  function openTicket(){
    v290PrepStep = 2;
    /* v290: 1→2 연속 등록 — 열려 있던 이전 단계 창은 닫고 넘어간다 (겹쳐서 가려지지 않게) */
    try{ var vm = gid('vaultModal'); if(vm && !vm.hidden) v290CloseModal('vaultModal'); }catch(eP0){}
    try{ var em = gid('entryModal'); if(em && !em.hidden) v290CloseModal('entryModal'); }catch(eP1){}
    var ok = false;
    try{ if(window.jb174 && typeof window.jb174.stayOpen === 'function') ok = !!window.jb174.stayOpen(); }catch(e){}
    try{ if(window.v193 && typeof window.v193.ticketFoldSet === 'function') window.v193.ticketFoldSet(true); }catch(e){}
    try{ var c = gid('vaultCardTicket'); if(c && c.scrollIntoView) c.scrollIntoView({ block:'start' }); }catch(e){}
    try{ v290SyncBars(); }catch(e0){}
    return ok;
  }
  function openHotel(){
    v290PrepStep = 3;
    try{ var vm = gid('vaultModal'); if(vm && !vm.hidden) v290CloseModal('vaultModal'); }catch(eP0){}
    try{ var em = gid('entryModal'); if(em && !em.hidden) v290CloseModal('entryModal'); }catch(eP1){}
    var ok = false;
    try{ if(window.jb174 && typeof window.jb174.stayOpen === 'function') ok = !!window.jb174.stayOpen(); }catch(e){}
    /* v299: 숙소 「직접 입력 / 수정」 위 칸은 처음 열 때 기본 접힘 */
    try{ if(window.jb176 && typeof window.jb176.foldSet === 'function') window.jb176.foldSet('hotel', false); }catch(e){}
    try{ var c = gid('vaultCardHotel'); if(c && c.scrollIntoView) c.scrollIntoView({ block:'start' }); }catch(e){}
    try{ v290SyncBars(); }catch(e0){}
    return ok;
  }
  function openEntry(){
    v290PrepStep = 4;
    try{ var vm = gid('vaultModal'); if(vm && !vm.hidden) v290CloseModal('vaultModal'); }catch(eP0){}
    try{ var sm = gid('stayModal'); if(sm && !sm.hidden) v290CloseModal('stayModal'); }catch(eP2){}
    try{ v290SyncBars(); }catch(e0){}
    try{ if(window.jb168 && typeof window.jb168.entryOpen === 'function') return !!window.jb168.entryOpen(); }catch(e){}
    return false;
  }
  function openVisa(){
    v290PrepStep = 5;
    try{ var vm = gid('vaultModal'); if(vm && !vm.hidden) v290CloseModal('vaultModal'); }catch(eP0){}
    try{ var sm = gid('stayModal'); if(sm && !sm.hidden) v290CloseModal('stayModal'); }catch(eP2){}
    try{ var em = gid('entryModal'); if(em && !em.hidden) v290CloseModal('entryModal'); }catch(eP1){}
    try{ v290SyncBars(); }catch(e0){}
    try{ if(window.jb215 && typeof window.jb215.run === 'function') return !!window.jb215.run('visa'); }catch(e){}
    return false;
  }
  var v238VisaExplicit = false;
  function markVisa(done, silent, explicit){
    /* v305: 비자 확인 완료는 사용자가 직접 눌렀을 때만(true) 체크한다 — 스와이프·자동 경로 차단 */
    if(done && !explicit && !v238VisaExplicit) return false;
    var pt = readPreTrip();
    if(!pt.visa || typeof pt.visa !== 'object') pt.visa = {};
    pt.visa.done = !!done;
    pt.visa.at = Date.now();
    try{ pt.visa.nat = normNat((readMeta().passport || {}).nat) || ''; }catch(e){}
    writePreTrip(pt);
    try{ window.v238PreTripRefresh(); }catch(e2){}
    if(!silent){
      /* v290: 저장·등록 토스트 통일 — 「저장되었습니다」 (없으면 예전 문구) */
      try{ if(typeof window.v290SavedToast === 'function') window.v290SavedToast(); else toast238(tr(done ? 'v238VisaChecked' : 'v238VisaUnchecked')); }catch(eT290){}
    }
    return true;
  }
  window.v238MarkVisa = function(done, silent){ return markVisa(done, silent, true); };
  window.v238VisaExplicitClick = function(done){ v238VisaExplicit = true; var r = false; try{ r = markVisa(!!done, !!done, true); } finally { v238VisaExplicit = false; } return r; };

  /* ==== v290 📋 여행 전 필수 등록 1→5 연속 등록 — [닫기]/[다음]/[완료] · 오른쪽→왼쪽 스와이프로 다음 단계 ==== */
  var v290PrepStep = 0;
  function v290StepOfModal(id){
    if(id === 'vaultModal') return 1;
    if(id === 'stayModal') return (v290PrepStep === 3) ? 3 : 2;
    if(id === 'entryModal') return 4;
    if(id === 'v215Tool'){ try{ if(v290PrepStep === 5 && window.jb215 && typeof window.jb215.toolCur === 'function' && window.jb215.toolCur() === 'visa') return 5; }catch(e){} return 0; }
    return 0;
  }
  function v290CloseModal(id){
    if(id === 'vaultModal'){ var b = gid('vaultCloseBtn'); if(b && b.click){ b.click(); return true; } }
    if(id === 'stayModal'){ var b2 = gid('stayCloseBtn'); if(b2 && b2.click){ b2.click(); return true; } }
    if(id === 'entryModal'){ var b3 = gid('entryCloseBtn'); if(b3 && b3.click){ b3.click(); return true; } }
    if(id === 'v215Tool'){ var b4 = gid('v225ToolBack'); if(b4 && b4.click){ b4.click(); return true; } }
    return false;
  }
  function v290CurrentModalId(){
    try{
      var t = gid('v215Tool');
      if(t && !t.hidden && v290StepOfModal('v215Tool') === 5) return 'v215Tool';
      var e1 = gid('entryModal'); if(e1 && !e1.hidden) return 'entryModal';
      var s1 = gid('stayModal'); if(s1 && !s1.hidden) return 'stayModal';
      var v1 = gid('vaultModal'); if(v1 && !v1.hidden) return 'vaultModal';
    }catch(e0){}
    return '';
  }
  window.v290PrepNext = function(step){
    var n = parseInt(step, 10) || v290StepOfModal(v290CurrentModalId()) || 1;
    /* #stayModal 은 2(항공권) · 3(숙소) 두 단계가 같이 쓴다 — 지금이 숙소 단계면 다음은 입국 QR */
    var sm = gid('stayModal');
    /* v298: #stayModal(항공권·숙소 한 창)에서는 [다음 →] 첫 탭에 바로 다음 창(입국 QR)으로 —
       항공권(2)·숙소(3)가 같은 창 안이라 한 번 더 눌러야 넘어가던 문제 수정 (숙소 모달 한정) */
    if(sm && !sm.hidden && (n === 2 || n === 3)) n = 3;
    if(n === 2 && sm && !sm.hidden && v290PrepStep === 3) n = 3;
    if(n === 1){ v290PrepStep = 2; openTicket(); }
    else if(n === 2){ v290PrepStep = 3; openHotel(); }
    else if(n === 3){ v290PrepStep = 4; openEntry(); }
    else if(n === 4){ v290PrepStep = 5; openVisa(); }
    else if(n >= 5){ window.v290PrepDone(); return true; }
    try{ v290SyncBars(); }catch(e1){}
    return true;
  };
  window.v290PrepDone = function(){
    /* 5단계 마지막 [완료] — 비자 확인 완료로 저장하고 비자 화면을 닫는다 (v305: 버튼 클릭일 때만) */
    try{ markVisa(true, true, true); }catch(e0){}
    try{ v290CloseModal('v215Tool'); }catch(e1){}
    v290PrepStep = 0;
    try{ window.v238PreTripRefresh(); }catch(e2){}
    try{ if(typeof window.v290SavedToast === 'function') window.v290SavedToast(); else toast238(tr('v238VisaChecked')); }catch(e3){}
    return true;
  };
  window.v290PrepClose = function(){
    var cur = v290CurrentModalId();
    if(!cur) return false;
    return v290CloseModal(cur);
  };
  window.v290SwipeNext = function(id){
    /* 등록 화면에서 오른쪽→왼쪽 스와이프: 비서 창으로 나가지 않고 다음 단계로 */
    var step = v290StepOfModal(id);
    if(!step) return false;
    /* v305: 5단계 비자 화면 스와이프는 창만 닫는다 — 확인 완료를 자동으로 체크하지 않는다 */
    if(step >= 5){ try{ v290CloseModal('v215Tool'); }catch(e5a){} v290PrepStep = 0; try{ window.v238PreTripRefresh(); }catch(e5b){} return true; }
    window.v290PrepNext(step);
    return true;
  };
  function v290SyncBars(){
    var nb = gid('v290NextVault'); if(nb) nb.textContent = tr('v290Next');
    var ns = gid('v290NextStay');
    if(ns){
      ns.textContent = tr('v290Next');
      try{ ns.setAttribute('data-v290-next', (v290PrepStep === 3) ? '3' : '2'); }catch(e1){}
    }
    var ne = gid('v290NextEntry'); if(ne) ne.textContent = tr('v290Next');
    var vc = gid('v290VisaClose'); if(vc) vc.textContent = tr('v290Close');
    var vd = gid('v290VisaDone'); if(vd) vd.textContent = tr('v290Done');
    window.v290SyncVisaBar();
  }
  /* 도구 창이 닫히면(v215ToolClose) — 비자 5단계 흐름 상태를 풀어 둔다 (도구 메뉴에서 바로 연 비자 창의 스와이프가 [완료] 로 오인되지 않게) */
  window.v290OnToolClosed = function(){
    try{ window.v290SyncVisaBar(); }catch(e0){}
    if(v290PrepStep === 5) v290PrepStep = 0;
    return true;
  };
  window.v290SyncVisaBar = function(){
    var bar = gid('v290VisaBar'); if(!bar) return false;
    var m = gid('v215Tool');
    var isVisa = false;
    try{ isVisa = !!(m && !m.hidden && window.jb215 && typeof window.jb215.toolCur === 'function' && window.jb215.toolCur() === 'visa'); }catch(e0){}
    bar.hidden = !isVisa;
    return isVisa;
  };
  try{ window.v290SyncBars = v290SyncBars; }catch(e290sb){}

  window.v238ApplyLang = function(){
    try{ window.v238PaintBanner(); }catch(e0){}
    try{ v238PaintInline(); }catch(eIn0){}   // v239: 🧳 여행 비서 펼침 목록 · 타일 배지도 앱 언어로 다시 그린다
    var md = gid('v238PreTripModal');
    if(md && !md.hidden){ try{ v238PreTripPaint(); }catch(e1){} }
    else {
      setText('v238PreTripTitle', tr('v238Title')); setText('v238PreTripSub', tr('v238Sub'));
      setText('v238PreTripFoot', tr('v238Foot')); setText('v238PreTripClose', tr('v238Close'));
    }
    try{ window.ai238ApplyLang(); }catch(e2){}
    try{ v290SyncBars(); }catch(e290b){}
    return true;
  };

  /* ================== 🔰 초보자용 AI 연결 화면 ================== */
  var ai238Mode = 'trial', ai238AdvOpen = false;
  function ai238KeyExists(){
    try{ if(String(localStorage.getItem('ai_key_gemini') || localStorage.getItem('gemini_key_v1') || '').trim()) return true; }catch(e){}
    try{ if(String(localStorage.getItem('ai_key_cloudflare') || '').trim() && String(localStorage.getItem('ai_cf_account_v1') || '').trim()) return true; }catch(e2){}
    return false;
  }
  /* v331 (#8): 지금 골라 둔 AI(Gemini / Cloudflare)에 키가 이미 있는지 — 화면의 #aiProviderSel 기준 */
  function ai238ProviderKeyed(){
    var p = 'gemini';
    try{
      var sel = gid('aiProviderSel');
      if(sel && sel.value) p = String(sel.value);
      else p = String(localStorage.getItem('ai_provider_v1') || 'gemini');
    }catch(e){}
    try{
      if(p === 'cloudflare') return !!(String(localStorage.getItem('ai_key_cloudflare') || '').trim() && String(localStorage.getItem('ai_cf_account_v1') || '').trim());
      return !!(String(localStorage.getItem('ai_key_gemini') || localStorage.getItem('gemini_key_v1') || '').trim());
    }catch(e2){ return false; }
  }
  function ai238TrialLocked(){
    try{ if(typeof window.jb238TrialLocked === 'function') return !!window.jb238TrialLocked(); }catch(e){}
    return false;
  }
  function ai238Paint(){
    var trialCard = gid('ai238CardTrial'), keyCard = gid('ai238CardKey');
    var locked = ai238TrialLocked();
    var tOn = (ai238Mode === 'trial') && !locked;
    if(trialCard){
      try{ trialCard.classList.toggle('on', tOn); trialCard.classList.toggle('locked', locked); trialCard.setAttribute('aria-pressed', tOn ? 'true' : 'false'); }catch(e){}
    }
    if(keyCard){
      try{ keyCard.classList.toggle('on', ai238Mode === 'key'); keyCard.setAttribute('aria-pressed', ai238Mode === 'key' ? 'true' : 'false'); }catch(e2){}
    }
    var pane = gid('ai238KeyPane'); if(pane) pane.hidden = (ai238Mode !== 'key');
    /* v331 (#8): 지금 고른 AI 에 키가 이미 연결돼 있으면 「1. 무료 키 받기」·「2. 붙여넣기」 단계는 숨긴다
       · 키가 없을 때의 기존 흐름(카드 2장 → 1·2단계)은 그대로 · 새 키는 🗑️ 내 키 지우기 / ⚙️ 설정 으로 */
    var keyed = ai238ProviderKeyed();
    var secGet = gid('v286KeySecGet'); if(secGet) secGet.hidden = keyed;
    var secPaste = gid('v286KeySecPaste'); if(secPaste) secPaste.hidden = keyed;
    /* v265: 키를 넣는 단계에서는 「확인」 한 번으로 저장·연결·닫기까지 끝난다 — 별도 「이 설정으로 시작하기」 단계는 숨긴다 */
    var doneBtn = gid('aiSettingsDoneBtn'); if(doneBtn) doneBtn.hidden = (ai238Mode === 'key');
    /* v331: 키가 이미 연결돼 1·2단계를 숨긴 상태에서는 닫기 길로 「✓ 이 설정으로 시작하기」를 보여 준다 */
    if(doneBtn && keyed && ai238Mode === 'key') doneBtn.hidden = false;
    /* v331: 초록 배너는 #aiKeyMine 한 개만 — 키 모드에서는 #aiConnStatus 의 같은 문구를 숨긴다 (중복 방지) */
    var conn = gid('aiConnStatus');
    if(conn && keyed && ai238Mode === 'key') conn.hidden = true;
    if(keyed){ try{ if(typeof window.aiSyncAutoStatus === 'function') window.aiSyncAutoStatus(); }catch(e331s){} }
    var adv = gid('ai238AdvBox'); if(adv) adv.hidden = !ai238AdvOpen;
    var tg = gid('ai238AdvToggle');
    if(tg){
      tg.textContent = tr(ai238AdvOpen ? 'ai238AdvToggleOpen' : 'ai238AdvToggle');
      try{ tg.setAttribute('aria-expanded', ai238AdvOpen ? 'true' : 'false'); }catch(e3){}
    }
    var td = gid('ai238TrialD'); if(td) td.textContent = locked ? tr('ai238TrialLockedD') : tr('ai238TrialD');
    return true;
  }
  window.ai238ApplyLang = function(){
    setText('ai238Head', tr('ai238Head'));
    setText('ai238TrialT', tr('ai238TrialT'));
    setText('ai238TrialD', tr(ai238TrialLocked() ? 'ai238TrialLockedD' : 'ai238TrialD'));
    setText('ai238KeyT', tr('ai238KeyT'));
    setText('ai238KeyD', tr('ai238KeyD'));
    setText('ai238GetKeyCancel', tr('ai238Cancel'));
    /* v299: 「1. 무료 키 받기」 옆 버튼은 [받기] — 7개 국어 */
    setText('ai238GetKeyBtn', tr('ai286Get'));
    /* v286: 1. 무료 키 받기 · 2. 붙여넣기 단계 헤더와 📋 붙여넣기 버튼 라벨 (7개 국어) */
    setText('v286KeyGetHead', tr('ai286SecGet'));
    setText('v286KeyPasteHead', tr('ai286SecPaste'));
    var v286PasteLbl = '';
    try{ v286PasteLbl = aiUiText('aiConnectPaste', '📋 붙여넣기'); }catch(eP286){}
    if(v286PasteLbl) setText('v286KeyPaste', v286PasteLbl);
    setText('ai238Step1', tr('ai238Step1'));
    setText('ai238Step2', tr('ai238Step2'));
    setText('ai238Step3', tr('ai238Step3'));
    setText('ai238AdvHint', tr('ai238AdvHint'));
    var tg = gid('ai238AdvToggle'); if(tg) tg.textContent = tr(ai238AdvOpen ? 'ai238AdvToggleOpen' : 'ai238AdvToggle');
    return true;
  };
  window.ai238Init = function(keep){
    if(!keep){
      if(ai238KeyExists()) ai238Mode = 'key';
      else if(ai238TrialLocked()) ai238Mode = 'key';
      else ai238Mode = 'trial';
      ai238AdvOpen = false;
    }
    try{ window.ai238ApplyLang(); }catch(e){}
    ai238Paint();
    return ai238Mode;
  };
  function ai238SetMode(mode){
    var m = (mode === 'key') ? 'key' : 'trial';
    if(m === 'trial'){
      if(ai238TrialLocked()){
        ai238Mode = 'key';
        ai238Paint();
        toast238(tr('ai238TrialLockedToast'));
        return ai238Mode;
      }
      /* 체험은 자동 연결(Gemini)로 — Cloudflare 를 골라 두었으면 Gemini 로 되돌린다 */
      var sel = gid('aiProviderSel');
      if(sel && String(sel.value) === 'cloudflare'){
        sel.value = 'gemini';
        try{ localStorage.setItem('ai_provider_v1', 'gemini'); }catch(e){}
        try{ if(typeof sel.dispatchEvent === 'function' && typeof Event === 'function') sel.dispatchEvent(new Event('change', { bubbles:true })); }catch(e2){}
      }
    }
    ai238Mode = m;
    ai238Paint();
    if(m === 'key'){
      var inp = gid('aiKeyInput');
      try{ if(inp && inp.focus) inp.focus(); }catch(e3){}
    } else {
      toast238(tr('ai238TrialPicked'));
    }
    return ai238Mode;
  }
  window.ai238SetMode = ai238SetMode;
  window.ai238GetMode = function(){ return ai238Mode; };

  function openKeyPage238(){
    var url = 'https://aistudio.google.com/app/apikey';
    try{ var N = window.AndroidNative; if(N && typeof N.openExternalUrl === 'function'){ N.openExternalUrl(url); return true; } }catch(e){}
    try{ var w = window.open(url, '_blank'); if(w) return true; }catch(e2){}
    try{ location.href = url; return true; }catch(e3){}
    return false;
  }
  /* v285: [취소] → 카드만 접는 게 아니라 「어떻게 시작할까요?」 화면(모달) 자체를 닫는다
     · #aiConnectModal 안으로 옮겨져 열렸으면 모달을 닫고(설정에서 열었으면 설정으로 복귀)
     · #aiModal 안 AI 설정 화면으로 열렸으면 설정 화면을 닫고 메인으로 */
  function ai238Cancel(){
    var inModal = false;
    try{ inModal = !!(typeof window.aiConnectBoxInModal === 'function' && window.aiConnectBoxInModal()); }catch(e0){}
    if(inModal){
      try{ if(typeof window.aiConnectClose === 'function'){ window.aiConnectClose(true); return true; } }catch(e1){}
      /* 브리지가 없어도 모달 자체는 반드시 닫는다 */
      try{
        var mc = gid('aiConnectModal'); if(mc) mc.hidden = true;
        var host = gid('aiConnectHost'); if(host) host.hidden = true;
        var leg = gid('aiConnectLegacy'); if(leg) leg.hidden = false;
        var bx = gid('aiSettingsBox'); if(bx) bx.hidden = true;
      }catch(e2){}
      return true;
    }
    try{ if(typeof window.aiShowMain === 'function'){ window.aiShowMain(); return true; } }catch(e3){}
    try{
      var b = gid('aiSettingsBox'); if(b) b.hidden = true;
      var mm = gid('aiMainBox'); if(mm) mm.hidden = false;
      var hint = gid('aiSetupHint'); if(hint) hint.hidden = true;
    }catch(e4){}
    return true;
  }
  /* v286: 📋 붙여넣기 — 클립보드에서 키를 읽어 #aiKeyInput 에 자동 입력 (실패 시 길게 눌러 붙여넣기 안내)
     v291: 안드로이드 AND.readClipboard() 를 1순위로 — 웹 navigator.clipboard.readText() 가 빈 문자열을
           돌려줘도 바로 네이티브로 읽는다. 빈 클립보드 / 키 형식 아님을 구분해 안내.
     v296: AND.readClipboardInfo() 우선 — {ok,text,reason} 으로 비어 있음 / 포커스 없음 / 타임아웃 / 오류를
           구분 안내하고, 읽기 실패 원인이면 "입력칸을 길게 눌러 붙여넣어 주세요" 를 함께 보여 준다.
           구형 브리지(정보 API 없음)는 기존 AND.readClipboard() → navigator.clipboard.readText() 폴백. */
  function v286KeyPaste(){
    var inp = gid('aiKeyInput');
    /* v304 P1: AND 는 index.html IIFE 안의 지역변수라 모듈에서는 항상 undefined 였다 → window.AndroidNative 를 먼저 본다 */
    var AND_REF = (typeof window !== 'undefined' && window.AndroidNative) ? window.AndroidNative : ((typeof AND !== 'undefined') ? AND : null);
    function v291PasteToast(k, dflt){
      var msg = '';
      try{ if(typeof window.v291T === 'function') msg = String(window.v291T(k) || ''); }catch(e0){ msg = ''; }
      /* v304: 번역 키가 없어 원문 키가 그대로 나오는 일 방지 — 키 문자열이면 dflt 로 */
      if(!msg || msg === k) msg = dflt;
      try{ toast238(msg); }catch(e){ try{ toast238(dflt); }catch(e2){} return dflt; }
      return msg;
    }
    function v296ReasonToast(reason){
      if(reason === 'no_focus'){ v291PasteToast('v291ClipNoFocus', '📋 지금은 클립보드를 읽을 수 없어요 · 입력칸을 길게 눌러 붙여넣어 주세요'); return; }
      if(reason === 'timeout'){ v291PasteToast('v291ClipTimeout', '📋 클립보드를 읽는 데 시간이 너무 걸렸어요 · 입력칸을 길게 눌러 붙여넣어 주세요'); return; }
      if(reason === 'exception'){ v291PasteToast('v291ClipError', '📋 클립보드를 읽지 못했어요 · 입력칸을 길게 눌러 붙여넣어 주세요'); return; }
      v291PasteToast('v291ClipEmpty', '📋 클립보드가 비어 있어요 · 키를 복사한 뒤 다시 눌러 주세요');
    }
    function applyText(t){
      var raw = String(t == null ? '' : t).trim();
      if(!inp){ toast238(tr('aiConnectPasteFail')); return false; }
      var k = (typeof v265KeyExtract === 'function') ? v265KeyExtract(t) : raw;
      if(!k){
        if(!raw) v291PasteToast('v291ClipEmpty', '📋 클립보드가 비어 있어요 · 키를 복사한 뒤 다시 눌러 주세요');
        else v291PasteToast('v291ClipNotKey', '📋 클립보드에 있는 글자가 키 형식이 아니에요 · Gemini API 키(AIza…)를 복사해 주세요');
        return false;
      }
      inp.value = k;
      try{ if(typeof Event === 'function' && inp.dispatchEvent) inp.dispatchEvent(new Event('input', { bubbles:true })); }catch(e0){}
      try{ if(typeof aiSetConnStatus === 'function') aiSetConnStatus(aiUiText('aiConnectPasted', '📋 붙여넣었어요 · 연결 확인을 눌러 주세요'), 'ok'); }catch(e1){}
      toast238(aiUiText('aiConnectPasted', '📋 붙여넣었어요 · 연결 확인을 눌러 주세요'));
      return true;
    }
    /* 1순위: 안드로이드 네이티브 클립보드 — v296 readClipboardInfo() 로 원인까지 구분 */
    var nativeText = '', nativeReason = '', infoUsed = false;
    try{
      if(AND_REF && typeof AND_REF.readClipboardInfo === 'function'){
        infoUsed = true;
        var rawInfo = AND_REF.readClipboardInfo();
        var info = rawInfo;
        if(typeof rawInfo === 'string' && rawInfo.indexOf('{') >= 0){
          try{ info = JSON.parse(rawInfo); }catch(eJP){ info = null; }
        }
        if(info && typeof info === 'object'){
          nativeReason = String(info.reason || '').trim();
          if(info.ok && info.text) nativeText = String(info.text || '');
          if(!nativeText && info.ok && !nativeReason) nativeReason = 'empty';
        }
      }
    }catch(eI){ nativeReason = 'exception'; }
    if(!nativeText && !infoUsed){
      try{ if(AND_REF && typeof AND_REF.readClipboard === 'function') nativeText = String(AND_REF.readClipboard() || ''); }catch(eN){ nativeText = ''; }
    }
    var nativeKey = '';
    try{ nativeKey = (typeof v265KeyExtract === 'function') ? v265KeyExtract(nativeText) : String(nativeText || '').trim(); }catch(eNK){ nativeKey = ''; }
    if(nativeKey){ applyText(nativeText); return true; }
    /* 2순위: 웹 클립보드 (AND 가 없거나 비었을 때만 벗어나는 폴백) */
    var webTried = false;
    try{
      if(typeof navigator !== 'undefined' && navigator && navigator.clipboard && navigator.clipboard.readText){
        webTried = true;
        navigator.clipboard.readText().then(function(t){
          var s2 = String(t == null ? '' : t).trim();
          if(!s2 && nativeText) return false;    /* 네이티브에 키 아닌 글자가 있었고 웹은 비어 있음 → 아래서 형식 안내 */
          return applyText(t);
        }, function(){
          if(nativeText) v291PasteToast('v291ClipNotKey', '📋 클립보드에 있는 글자가 키 형식이 아니에요 · Gemini API 키(AIza…)를 복사해 주세요');
          else v296ReasonToast(nativeReason);
          return false;
        });
      }
    }catch(e3){ webTried = false; }
    if(webTried) return true;
    if(nativeText){
      v291PasteToast('v291ClipNotKey', '📋 클립보드에 있는 글자가 키 형식이 아니에요 · Gemini API 키(AIza…)를 복사해 주세요');
      return false;
    }
    v296ReasonToast(nativeReason);
    return false;
  }
  try{ if(typeof window !== 'undefined'){ window.openKeyPage238 = openKeyPage238; window.ai238Cancel = ai238Cancel; window.v286KeyPaste = v286KeyPaste; } }catch(eW238){}

  /* ---- 와이어 ---- */
  (function wire238(){
    function on(id, ev, fn){ var e = gid(id); if(e && e.addEventListener) e.addEventListener(ev, fn); return e; }
    on('v238PreTripBanner', 'click', function(ev){ if(ev && ev.preventDefault) ev.preventDefault(); window.v238PreTripOpen(); });
    on('v238PreTripClose', 'click', function(){ window.v238PreTripClose(); });
    on('v238PreTripBack', 'click', function(){ window.v238PreTripClose(); });
    var md = gid('v238PreTripModal');
    if(md && md.addEventListener) md.addEventListener('click', function(e){ if(e && e.target === md) window.v238PreTripClose(); });
    document.addEventListener('keydown', function(ev){
      if(ev && ev.key === 'Escape'){ var m = gid('v238PreTripModal'); if(m && !m.hidden) window.v238PreTripClose(); }
    });
    function v238OnAct(ev){
      var n = ev && ev.target, d = 0, act = '';
      while(n && d < 7){
        try{ if(n.getAttribute){ act = String(n.getAttribute('data-v238-act') || ''); if(act) break; } }catch(e){}
        n = n.parentNode; d++;
      }
      if(!act) return;
      if(act === 'passport') openPassport();
      else if(act === 'ticket') openTicket();
      else if(act === 'hotel') openHotel();
      else if(act === 'entry') openEntry();
      else if(act === 'visa') openVisa();
      else if(act === 'visaDone') markVisa(true, false, true);
      else if(act === 'visaUndo'){ if(ev && ev.preventDefault) ev.preventDefault(); if(ev && ev.stopPropagation) ev.stopPropagation(); v305VisaUndoInPlace(); }
    }
    window.v238OnAct = v238OnAct;
    var list = gid('v238PreTripList');
    if(list && list.addEventListener) list.addEventListener('click', v238OnAct);
    /* v239: 🧳 여행 비서 펼침 목록(#v205PrepSteps)도 같은 클릭 처리 */
    var inlList = gid('v205PrepSteps');
    if(inlList && inlList.addEventListener) inlList.addEventListener('click', v238OnAct);
    /* 🔰 AI 연결 — 쉬운 말 카드 · 1분 키 가이드 · 고급 설정 토글 */
    on('ai238CardTrial', 'click', function(){ ai238SetMode('trial'); });
    on('ai238CardKey', 'click', function(){ ai238SetMode('key'); });
    on('ai238GetKeyBtn', 'click', function(){ openKeyPage238(); });
    on('ai238GetKeyCancel', 'click', function(){ ai238Cancel(); });
    on('v286KeyPaste', 'click', function(){ return v286KeyPaste(); });
    on('ai238AdvToggle', 'click', function(){ ai238AdvOpen = !ai238AdvOpen; ai238Paint(); });
    var ps = gid('aiProviderSel');
    if(ps && ps.addEventListener) ps.addEventListener('change', function(){ if(String(ps.value) === 'cloudflare'){ ai238Mode = 'key'; ai238Paint(); } });
    on('aiKeySave', 'click', function(){ setTimeout(function(){ try{ window.ai238Init(true); }catch(e){} }, 0); });
    on('aiKeyClearBtn', 'click', function(){ setTimeout(function(){ try{ window.ai238Init(); }catch(e){} }, 0); });
    try{ window.ai238Init(); }catch(e0){}
    try{ v238PaintInline(); }catch(eInl0){}   // v239: 🧳 여행 비서 펼침 목록 · 타일 상태 배지 첫 상태
    try{ window.v238PaintBanner(); }catch(eBn0){}
    try{ v290SyncBars(); }catch(e290w){}   // v290: [닫기]/[다음]/[완료] 버튼 글씨 7개 국어 · 비자 하단 바
  })();

  /* ==== v279 🛡️ 공식 사이트 · 사설 대행 바가지 · 피싱 판독 엔진 + 위치 기반 스캠 주의보 ====
     · v279InspectUrl(rawUrl[, lang]) → { valid, level:'official'|'agency'|'phishing'|'shortener'|'unknown', host, url, reasons, reasonsText, official, keyword, title, advice }
     · 공식 도메인 DB — 비자·전자입국 공식 19개 도메인 + 일반 정부 도메인(.gov · .go.kr · .go.jp · .go.th)
     · 사설 대행 키워드(esta·tdac·eta·evisa·arrival·visitjapan·k-eta·keta·etias·etravel) → 해당 국가 공식 무료/정가 사이트 바로 가기
     · 피싱 — 브랜드 typosquatting·서브도메인 위장(agoda·booking·airbnb·trip·klook·skyscanner·expedia·coupang·naver·paypal) · xn-- 퓨니코드 · IP 직접 주소 · 의심 TLD(.xyz .top .click .tk .gq .ml) · http:// 비암호화 · userinfo(@)
     · 단축 URL — bit.ly · tinyurl.com · t.co · han.gl · me2.do · is.gd · goo.gl · ow.ly · naver.me · buly.kr · url.kr
     · 3곳 통합 — ① 🪪 비자·전자입국 화면 맨 위 판독 바 ② 📷 카메라 QR(http/https) → 판독 모달(안전할 때만 열기) ③ 공유(ACTION_SEND) → window.jb279OnSharedUrl(url)
     · 위치 기반 스캠 주의보 — 세계 25개 스팟 × 7개 국어(실제 수법 + 대처법) · 챕터 2 여행자 보드 배너 · 🆘 SOS 「방금 여기서 스캠 당할 뻔했어요 (1초 제보)」
     tests/v279_scam_url_qr_and_location_alerts.py 가 이 블록을 그대로 실행해 검사한다. */
  var V279_LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  var V279_T = {"v279BarTitle": {"ko": "🛡️ 공식 사이트 · 대행 바가지 판독기", "en": "🛡️ Official site · agency overcharge checker", "ja": "🛡️ 公式サイト・代行業者ぼったくり判定", "zh": "🛡️ 官方站点·代办多收费检测", "th": "🛡️ ตรวจเว็บทางการ · นายหน้าคิดแพงเกิน", "vi": "🛡️ Kiểm tra trang chính thức · dịch vụ thu phí cao", "es": "🛡️ Verificador de sitio oficial · agencia con sobrecargo"}, "v279BarHint": {"ko": "링크를 붙여넣고 검사하면 공식 정부 사이트인지 · 사설 대행 바가지인지 · 피싱인지 0.1초 만에 알려 줘요. 📋 버튼은 클립보드의 주소를 바로 읽어요.", "en": "Paste a link and tap check — in 0.1 s it tells you whether it is an official government site, a private agency overcharge, or phishing. The 📋 button reads the address from your clipboard.", "ja": "リンクを貼り付けて検査すると、公式の政府サイトか・民間代行業者のぼったくりか・フィッシングかを0.1秒で教えます。📋 ボタンはクリップボードの住所をそのまま読み込みます。", "zh": "粘贴链接并检测，0.1秒内告知是官方政府网站、私人代办多收费还是钓鱼网站。📋 按钮直接读取剪贴板里的地址。", "th": "วางลิงก์แล้วกดตรวจ ภายใน 0.1 วินาทีจะบอกว่าเป็นเว็บราชการทางการ นายหน้าภาคเอกชนที่คิดแพงเกิน หรือเว็บฟิชชิ่ง ปุ่ม 📋 อ่านที่อยู่จากคลิปบอร์ดโดยตรง", "vi": "Dán liên kết và bấm kiểm tra — trong 0,1 giây sẽ báo đó là trang chính phủ chính thức, dịch vụ trung gian thu phí cao, hay trang lừa đảo. Nút 📋 đọc trực tiếp địa chỉ trong bảng nhớ tạm.", "es": "Pega un enlace y pulsa comprobar: en 0,1 s te dice si es un sitio oficial del gobierno, una agencia privada con sobrecargo o phishing. El botón 📋 lee la dirección del portapapeles."}, "v279BarPh": {"ko": "https:// 주소를 붙여넣으세요 (예: tdac.immigration.go.th)", "en": "Paste an https:// address (e.g. tdac.immigration.go.th)", "ja": "https:// の住所を貼り付けてください（例: tdac.immigration.go.th）", "zh": "请粘贴 https:// 地址（例如 tdac.immigration.go.th）", "th": "วางที่อยู่ https:// (เช่น tdac.immigration.go.th)", "vi": "Dán địa chỉ https:// (vd: tdac.immigration.go.th)", "es": "Pega una dirección https:// (ej. tdac.immigration.go.th)"}, "v279BarBtn": {"ko": "📋 복사한 주소 검사", "en": "📋 Check copied address", "ja": "📋 コピーした住所を検査", "zh": "📋 检测复制的地址", "th": "📋 ตรวจที่อยู่ที่คัดลอกไว้", "vi": "📋 Kiểm tra địa chỉ đã sao chép", "es": "📋 Comprobar dirección copiada"}, "v279NeedUrl": {"ko": "검사할 주소가 없어요 — 주소를 붙여넣거나 복사해 주세요", "en": "No address to check — paste or copy one first", "ja": "検査する住所がありません — 住所を貼り付けるかコピーしてください", "zh": "没有要检测的地址 — 请先粘贴或复制地址", "th": "ไม่มีที่อยู่ให้ตรวจ — วางหรือคัดลอกที่อยู่ก่อน", "vi": "Không có địa chỉ để kiểm tra — hãy dán hoặc sao chép địa chỉ", "es": "No hay dirección que comprobar — pega o copia una primero"}, "v279LevelOfficial": {"ko": "✅ 공식 정부/인증 사이트", "en": "✅ Official government / verified site", "ja": "✅ 公式の政府・認証サイト", "zh": "✅ 官方政府/认证网站", "th": "✅ เว็บราชการ/ทางการที่ยืนยันแล้ว", "vi": "✅ Trang chính thức của chính phủ / đã xác minh", "es": "✅ Sitio oficial del gobierno / verificado"}, "v279LevelAgency": {"ko": "⚠️ 사설 대행 바가지 의심", "en": "⚠️ Suspected private agency overcharge", "ja": "⚠️ 民間代行業者・ぼったくり疑い", "zh": "⚠️ 疑似私人代办多收费", "th": "⚠️ สงสัยเป็นนายหน้าภาคเอกชนเก็บแพงเกิน", "vi": "⚠️ Nghi ngờ dịch vụ trung gian tư nhân thu phí cao", "es": "⚠️ Sospecha de agencia privada con sobrecargo"}, "v279LevelPhishing": {"ko": "🚨 피싱/위험 사이트 의심", "en": "🚨 Suspected phishing / dangerous site", "ja": "🚨 フィッシング・危険なサイトの疑い", "zh": "🚨 疑似钓鱼/危险网站", "th": "🚨 สงสัยเป็นเว็บฟิชชิ่ง/อันตราย", "vi": "🚨 Nghi ngờ trang lừa đảo / nguy hiểm", "es": "🚨 Sospecha de sitio de phishing / peligroso"}, "v279LevelShortener": {"ko": "🔍 단축 URL 주의", "en": "🔍 Shortened URL — be careful", "ja": "🔍 短縮URLに注意", "zh": "🔍 短链接需谨慎", "th": "🔍 ระวังลิงก์ย่อ", "vi": "🔍 Cẩn thận liên kết rút gọn", "es": "🔍 Cuidado con la URL acortada"}, "v279LevelUnknown": {"ko": "🔍 일반 링크", "en": "🔍 General link", "ja": "🔍 一般のリンク", "zh": "🔍 普通链接", "th": "🔍 ลิงก์ทั่วไป", "vi": "🔍 Liên kết thông thường", "es": "🔍 Enlace general"}, "v279LevelInvalid": {"ko": "❓ 주소를 확인할 수 없어요", "en": "❓ Cannot read this address", "ja": "❓ 住所を確認できません", "zh": "❓ 无法识别该地址", "th": "❓ อ่านที่อยู่ไม่ได้", "vi": "❓ Không đọc được địa chỉ", "es": "❓ No se puede leer esta dirección"}, "v279AdvOfficial": {"ko": "공식 정부/인증 도메인으로 확인됐어요 — 안내된 공식 절차대로 신청·결제해도 안전해요.", "en": "Confirmed as an official government / verified domain — it is safe to apply or pay through its official process.", "ja": "公式の政府・認証ドメインと確認できました — 案内された公式手続きで申請・支払いして大丈夫です。", "zh": "已确认为官方政府/认证域名 — 可按官方流程放心申请和支付。", "th": "ยืนยันแล้วว่าเป็นโดเมนราชการ/ทางการ — สมัครหรือชำระเงินตามขั้นตอนทางการได้อย่างปลอดภัย", "vi": "Đã xác nhận là tên miền chính phủ / chính thức — an tâm nộp đơn và thanh toán theo quy trình chính thức.", "es": "Confirmado como dominio oficial del gobierno / verificado: puedes solicitar y pagar por su proceso oficial con seguridad."}, "v279AdvHttpOfficial": {"ko": "다만 http:// 비암호화 주소예요 — 가능하면 https:// 로 시작하는 주소를 쓰세요.", "en": "Note: it uses unencrypted http:// — use the https:// address when available.", "ja": "ただし http:// の暗号化なし住所です — 可能なら https:// の住所を使ってください。", "zh": "不过这是未加密的 http:// 地址 — 请尽量使用 https:// 地址。", "th": "แต่เป็นที่อยู่ http:// ที่ไม่เข้ารหัส — ควรใช้ที่อยู่ https:// แทน", "vi": "Tuy nhiên đây là địa chỉ http:// không mã hóa — hãy dùng địa chỉ https:// nếu có.", "es": "Aunque usa http:// sin cifrar: utiliza la dirección https:// cuando esté disponible."}, "v279AdvAgency": {"ko": "사설 대행 사이트로 보여요 — 공식 사이트는 무료이거나 정가예요. 아래 공식 사이트 버튼으로 직접 신청하세요.", "en": "Looks like a private agency site — the official site is free or at the standard fee. Apply directly via the official button below.", "ja": "民間代行業者のサイトのようです — 公式サイトは無料か正規料金です。下の公式サイトボタンから直接申請してください。", "zh": "看起来是私人代办网站 — 官方网站免费或按标准收费。请用下方官方按钮直接申请。", "th": "ดูเหมือนเป็นเว็บของนายหน้าภาคเอกชน — เว็บทางการฟรีหรือคิดราคาปกติ กรุณาสมัครผ่านปุ่มเว็บทางการด้านล่าง", "vi": "Có vẻ là trang của dịch vụ trung gian tư nhân — trang chính thức miễn phí hoặc đúng giá. Hãy nộp trực tiếp qua nút trang chính thức bên dưới.", "es": "Parece un sitio de agencia privada: el sitio oficial es gratis o tiene la tarifa estándar. Solicítalo directamente con el botón oficial de abajo."}, "v279AdvPhishing": {"ko": "위험 신호가 있어요 — 열지 말고 개인정보·여권번호·카드번호를 입력하지 마세요.", "en": "Danger signs found — do not open it or enter personal data, passport numbers or card numbers.", "ja": "危険な兆候があります — 開かず、個人情報・パスポート番号・カード番号を入力しないでください。", "zh": "发现危险信号 — 请不要打开，也不要输入个人信息、护照号或卡号。", "th": "พบสัญญาณอันตราย — อย่าเปิดและอย่าใส่ข้อมูลส่วนตัว เลขพาสปอร์ต หรือเลขบัตร", "vi": "Có dấu hiệu nguy hiểm — đừng mở và đừng nhập thông tin cá nhân, số hộ chiếu hay số thẻ.", "es": "Señales de riesgo detectadas: no lo abras ni introduzcas datos personales, de pasaporte o de tarjeta."}, "v279AdvShortener": {"ko": "단축 URL이에요 — 실제 목적지를 알 수 없어요. 누가 보냈는지 확인하고, 공식 주소를 직접 입력해 여세요.", "en": "This is a shortened URL — the real destination is hidden. Check who sent it and open the official address directly instead.", "ja": "短縮URLです — 実際の行き先が分かりません。誰から届いたか確認し、公式住所を直接入力して開いてください。", "zh": "这是短链接 — 无法看出真实目的地。请确认是谁发来的，并直接输入官方地址打开。", "th": "นี่คือลิงก์ย่อ — ไม่รู้ปลายทางจริง ตรวจสอบว่าใครส่งมา แล้วพิมพ์ที่อยู่ทางการเองแทน", "vi": "Đây là liên kết rút gọn — không thấy đích thực. Hãy kiểm tra ai gửi và tự nhập địa chỉ chính thức để mở.", "es": "Es una URL acortada: no se ve el destino real. Comprueba quién la envió y abre directamente la dirección oficial."}, "v279AdvUnknown": {"ko": "공식 정부 사이트가 아니에요 — 비자·입국 신청은 나라 공식 정부 주소(.gov·.go.kr 등)에서만 하세요.", "en": "Not an official government site — apply for visas and arrivals only on the country’s official government address (.gov, .go.kr, etc.).", "ja": "公式の政府サイトではありません — ビザ・入国の申請は国の公式政府住所（.gov・.go.kr など）だけで行ってください。", "zh": "不是官方政府网站 — 签证和入境申请请只在国家官方政府地址（.gov、.go.kr 等）办理。", "th": "ไม่ใช่เว็บราชการทางการ — สมัครวีซ่าหรือขาเข้าเฉพาะที่อยู่ราชการของประเทศ (.gov, .go.kr ฯลฯ) เท่านั้น", "vi": "Không phải trang chính phủ chính thức — chỉ xin visa và khai nhập cảnh tại địa chỉ chính phủ chính thức của nước đó (.gov, .go.kr, v.v.).", "es": "No es un sitio oficial del gobierno: solicita visados y entradas solo en la dirección oficial del país (.gov, .go.kr, etc.)."}, "v279AdvInvalid": {"ko": "주소 형식을 알 수 없어요 — http:// 또는 https:// 로 시작하는 주소를 붙여넣어 주세요.", "en": "Cannot read this address — paste a link that starts with http:// or https://.", "ja": "住所の形式が分かりません — http:// または https:// で始まる住所を貼り付けてください。", "zh": "无法识别地址格式 — 请粘贴以 http:// 或 https:// 开头的地址。", "th": "อ่านรูปแบบที่อยู่ไม่ได้ — วางลิงก์ที่ขึ้นต้นด้วย http:// หรือ https://", "vi": "Không đọc được định dạng địa chỉ — hãy dán liên kết bắt đầu bằng http:// hoặc https://.", "es": "No se puede leer el formato: pega un enlace que empiece por http:// o https://."}, "v279AdvScheme": {"ko": "http·https 웹 주소만 검사할 수 있어요 — 앱 전용 주소나 자바스크립트 링크는 열지 마세요.", "en": "Only http/https web addresses can be checked — do not open app-only schemes or javascript links.", "ja": "http・https のウェブ住所だけ検査できます — アプリ専用の住所や javascript リンクは開かないでください。", "zh": "只能检测 http/https 网页地址 — 请勿打开应用专用地址或 javascript 链接。", "th": "ตรวจได้เฉพาะที่อยู่เว็บ http/https — อย่าเปิดลิงก์เฉพาะแอปหรือ javascript", "vi": "Chỉ kiểm tra được địa chỉ web http/https — đừng mở liên kết riêng ứng dụng hay javascript.", "es": "Solo se pueden comprobar direcciones web http/https: no abras esquemas solo de app ni enlaces javascript."}, "v279RsnIp": {"ko": "IP 주소(숫자)를 직접 적은 주소예요 — 정식 사이트는 도메인 이름을 써요", "en": "The address is a raw IP number — real services use a domain name", "ja": "IPアドレス（数字）をそのまま書いた住所です — 正式なサイトはドメイン名を使います", "zh": "地址直接写了 IP 数字 — 正规网站使用域名", "th": "ที่อยู่เป็นตัวเลข IP โดยตรง — เว็บจริงใช้ชื่อโดเมน", "vi": "Địa chỉ ghi trực tiếp số IP — trang thật dùng tên miền", "es": "La dirección es una IP numérica: los sitios reales usan un nombre de dominio"}, "v279RsnPuny": {"ko": "xn-- 퓨니코드(비슷한 글자로 위장한 국제 도메인)", "en": "xn-- punycode (international domain disguised with look-alike letters)", "ja": "xn-- のプニコード（似た文字で偽装した国際ドメイン）", "zh": "xn-- 域名编码（用相似字母伪装的国际域名）", "th": "xn-- punycode (โดเมนสากลที่ปลอมด้วยตัวอักษรคล้ายกัน)", "vi": "xn-- punycode (tên miền quốc tế ngụy trang bằng chữ giống nhau)", "es": "punycode xn-- (dominio internacional disfrazado con letras parecidas)"}, "v279RsnUser": {"ko": "‘@’로 실제 주소를 숨긴 링크", "en": "Link hiding its real address with an “@”", "ja": "「@」で実際の住所を隠したリンク", "zh": "用“@”隐藏真实地址的链接", "th": "ลิงก์ที่ซ่อนที่อยู่จริงด้วย “@”", "vi": "Liên kết giấu địa chỉ thật bằng “@”", "es": "Enlace que oculta su dirección real con “@”"}, "v279RsnBrand": {"ko": "‘{b}’ 공식 주소({o})가 아닌 유사 도메인이에요", "en": "A look-alike domain, not the official “{b}” address ({o})", "ja": "「{b}」の公式住所（{o}）ではない類似ドメインです", "zh": "不是“{b}”官方地址（{o}）的仿冒域名", "th": "โดเมนคล้ายกัน ไม่ใช่ที่อยู่ “{b}” ทางการ ({o})", "vi": "Tên miền giống nhưng không phải địa chỉ “{b}” chính thức ({o})", "es": "Dominio parecido, no la dirección oficial de “{b}” ({o})"}, "v279RsnTld": {"ko": "의심스러운 최상위 도메인({t})", "en": "Suspicious top-level domain ({t})", "ja": "疑わしいトップレベルドメイン（{t}）", "zh": "可疑的顶级域名（{t}）", "th": "โดเมนระดับบนที่น่าสงสัย ({t})", "vi": "Tên miền cấp cao nhất đáng ngờ ({t})", "es": "Dominio de nivel superior sospechoso ({t})"}, "v279RsnHttp": {"ko": "http:// 비암호화 주소 — 입력한 정보를 그대로 볼 수 있어요", "en": "Unencrypted http:// address — what you type can be read in transit", "ja": "http:// の暗号化なし住所 — 入力した情報がそのまま見られます", "zh": "未加密的 http:// 地址 — 你输入的信息可被直接看到", "th": "ที่อยู่ http:// ไม่เข้ารหัส — ข้อมูลที่กรอกมองเห็นได้ระหว่างทาง", "vi": "Địa chỉ http:// không mã hóa — thông tin bạn nhập có thể bị đọc.", "es": "Dirección http:// sin cifrar: lo que escribes puede verse en tránsito"}, "v279RsnShort": {"ko": "단축 URL({h}) — 실제 목적지를 숨겨요", "en": "Shortened URL ({h}) — hides the real destination", "ja": "短縮URL（{h}）— 実際の行き先を隠します", "zh": "短链接（{h}）— 隐藏真实目的地", "th": "ลิงก์ย่อ ({h}) — ซ่อนปลายทางจริง", "vi": "Liên kết rút gọn ({h}) — giấu đích thực", "es": "URL acortada ({h}): oculta el destino real"}, "v279RsnAgency": {"ko": "‘{k}’ 사설 대행 키워드가 들어간 비공식 도메인이에요", "en": "An unofficial domain using the “{k}” agency keyword", "ja": "「{k}」の代行業者キーワードが入った非公式ドメインです", "zh": "含有“{k}”代办关键词的非官方域名", "th": "โดเมนไม่เป็นทางการที่มีคำว่า “{k}” ของนายหน้า", "vi": "Tên miền không chính thức chứa từ khóa dịch vụ “{k}”", "es": "Dominio no oficial con la palabra clave de agencia “{k}”"}, "v279RsnOfficial": {"ko": "공식 도메인 확인: {h}", "en": "Official domain confirmed: {h}", "ja": "公式ドメイン確認: {h}", "zh": "已确认官方域名：{h}", "th": "ยืนยันโดเมนทางการ: {h}", "vi": "Đã xác nhận tên miền chính thức: {h}", "es": "Dominio oficial confirmado: {h}"}, "v279RsnGov": {"ko": "정부 도메인({t}) 확인", "en": "Government domain ({t}) confirmed", "ja": "政府ドメイン（{t}）を確認", "zh": "已确认政府域名（{t}）", "th": "ยืนยันโดเมนราชการ ({t})", "vi": "Đã xác nhận tên miền chính phủ ({t})", "es": "Dominio de gobierno ({t}) confirmado"}, "v279RsnUnknown": {"ko": "공식 정부 도메인(.gov·.go.kr 등)이 아니에요", "en": "Not an official government domain (.gov, .go.kr, etc.)", "ja": "公式の政府ドメイン（.gov・.go.kr など）ではありません", "zh": "不是官方政府域名（.gov、.go.kr 等）", "th": "ไม่ใช่โดเมนราชการทางการ (.gov, .go.kr ฯลฯ)", "vi": "Không phải tên miền chính phủ chính thức (.gov, .go.kr, v.v.)", "es": "No es un dominio oficial del gobierno (.gov, .go.kr, etc.)"}, "v279RsnInvalid": {"ko": "주소를 해석할 수 없어요", "en": "Could not parse this address", "ja": "住所を解釈できません", "zh": "无法解析该地址", "th": "แยกวิเคราะห์ที่อยู่ไม่ได้", "vi": "Không phân tích được địa chỉ", "es": "No se pudo analizar la dirección"}, "v279OfficialGo": {"ko": "{form} 공식 사이트 바로 가기", "en": "Go to the official {form} site", "ja": "{form} 公式サイトへ", "zh": "前往 {form} 官方网站", "th": "ไปเว็บ {form} ทางการ", "vi": "Đến trang {form} chính thức", "es": "Ir al sitio oficial de {form}"}, "v279OpenOfficial": {"ko": "공식 사이트 열기", "en": "Open official site", "ja": "公式サイトを開く", "zh": "打开官方网站", "th": "เปิดเว็บทางการ", "vi": "Mở trang chính thức", "es": "Abrir sitio oficial"}, "v279OpenAnyway": {"ko": "그래도 열기 (주의)", "en": "Open anyway (caution)", "ja": "それでも開く（注意）", "zh": "仍然打开（注意）", "th": "เปิดอยู่ดี (ระวัง)", "vi": "Vẫn mở (cẩn thận)", "es": "Abrir de todos modos (cuidado)"}, "v279Close": {"ko": "닫기", "en": "Close", "ja": "閉じる", "zh": "关闭", "th": "ปิด", "vi": "Đóng", "es": "Cerrar"}, "v279VerdictTitle": {"ko": "🛡️ 주소 판독 결과", "en": "🛡️ Link check result", "ja": "🛡️ 住所判定結果", "zh": "🛡️ 地址检测结果", "th": "🛡️ ผลตรวจที่อยู่", "vi": "🛡️ Kết quả kiểm tra địa chỉ", "es": "🛡️ Resultado de la comprobación"}, "v279FromQr": {"ko": "📷 카메라로 읽은 QR 링크예요 — 바로 열지 않고 먼저 검사했어요", "en": "📷 This link came from a QR code read by the camera — it was checked first instead of opening right away", "ja": "📷 カメラで読み取ったQRのリンクです — すぐに開かず先に検査しました", "zh": "📷 这是相机读取的二维码链接 — 先检测再决定是否打开", "th": "📷 นี่คือลิงก์จาก QR ที่กล้องอ่านได้ — ตรวจก่อนโดยไม่เปิดทันที", "vi": "📷 Đây là liên kết từ mã QR camera đọc được — đã kiểm tra trước thay vì mở ngay", "es": "📷 Este enlace viene de un código QR leído por la cámara: se comprobó antes de abrirlo"}, "v279FromShare": {"ko": "📤 다른 앱에서 공유한 링크예요", "en": "📤 A link shared from another app", "ja": "📤 他のアプリから共有されたリンクです", "zh": "📤 从其他应用分享的链接", "th": "📤 ลิงก์ที่แชร์มาจากแอปอื่น", "vi": "📤 Liên kết được chia sẻ từ ứng dụng khác", "es": "📤 Enlace compartido desde otra app"}, "v279FromVisa": {"ko": "🪪 비자·전자입국 화면에서 검사한 링크예요", "en": "🪪 Link checked from the Visa · e-Arrival screen", "ja": "🪪 ビザ・電子入国画面で検査したリンクです", "zh": "🪪 在签证·电子入境画面检测的链接", "th": "🪪 ลิงก์ที่ตรวจจากหน้าวีซ่า·ขาเข้าอิเล็กทรอนิกส์", "vi": "🪪 Liên kết kiểm tra từ màn hình Visa · Khai nhập cảnh", "es": "🪪 Enlace comprobado desde la pantalla Visa · Entrada electrónica"}, "v279ScamTitle": {"ko": "📍 이 근처 스캠 주의보", "en": "📍 Scam alerts near here", "ja": "📍 この近くの詐欺注意報", "zh": "📍 附近诈骗警示", "th": "📍 แจ้งเตือนมิจฉาชีพใกล้ที่นี่", "vi": "📍 Cảnh báo lừa đảo gần đây", "es": "📍 Alertas de estafas cerca de aquí"}, "v279ScamReports": {"ko": "제보 {n}건", "en": "{n} reports", "ja": "通報 {n}件", "zh": "举报 {n}条", "th": "รายงาน {n} ครั้ง", "vi": "{n} báo cáo", "es": "{n} reportes"}, "v279ScamBreak": {"ko": "기본 {b}건 + 내 제보 {u}건", "en": "{b} base + {u} yours", "ja": "基本 {b}件＋自分の通報 {u}件", "zh": "基础 {b} 条 + 我的举报 {u} 条", "th": "พื้นฐาน {b} + ของฉัน {u}", "vi": "Cơ bản {b} + của bạn {u}", "es": "Base {b} + tuyos {u}"}, "v279ScamTip": {"ko": "대처법", "en": "How to avoid", "ja": "対処法", "zh": "应对方法", "th": "วิธีรับมือ", "vi": "Cách phòng tránh", "es": "Cómo evitarlo"}, "v279ScamAuto": {"ko": "🛰️ 자동 (현재 위치)", "en": "🛰️ Auto (current location)", "ja": "🛰️ 自動（現在地）", "zh": "🛰️ 自动（当前位置）", "th": "🛰️ อัตโนมัติ (ตำแหน่งปัจจุบัน)", "vi": "🛰️ Tự động (vị trí hiện tại)", "es": "🛰️ Automático (ubicación actual)"}, "v279ScamPick": {"ko": "도시 선택", "en": "Choose a city", "ja": "都市を選ぶ", "zh": "选择城市", "th": "เลือกเมือง", "vi": "Chọn thành phố", "es": "Elegir ciudad"}, "v279ScamNone": {"ko": "이 근처에 등록된 스캠 주의보가 없어요 — 도시를 골라 주세요", "en": "No scam alert registered near here — please choose a city", "ja": "この近くに登録された詐欺注意報はありません — 都市を選んでください", "zh": "附近没有登记的诈骗警示 — 请选择城市", "th": "ยังไม่มีแจ้งเตือนมิจฉาชีพใกล้ที่นี่ — กรุณาเลือกเมือง", "vi": "Chưa có cảnh báo lừa đảo gần đây — hãy chọn thành phố", "es": "No hay alertas de estafa registradas cerca — elige una ciudad"}, "v279ScamNear": {"ko": "🛰️ 현재 위치 기준", "en": "🛰️ Based on your location", "ja": "🛰️ 現在地基準", "zh": "🛰️ 按当前位置", "th": "🛰️ ตามตำแหน่งปัจจุบัน", "vi": "🛰️ Theo vị trí hiện tại", "es": "🛰️ Según tu ubicación"}, "v279ScamCitySrc": {"ko": "🏙️ 선택한 도시 기준", "en": "🏙️ Based on the chosen city", "ja": "🏙️ 選んだ都市基準", "zh": "🏙️ 按所选城市", "th": "🏙️ ตามเมืองที่เลือก", "vi": "🏙️ Theo thành phố đã chọn", "es": "🏙️ Según la ciudad elegida"}, "v279ScamPlaceSrc": {"ko": "📍 현재 장소 기준", "en": "📍 Based on the current place", "ja": "📍 現在の場所基準", "zh": "📍 按当前地点", "th": "📍 ตามสถานที่ปัจจุบัน", "vi": "📍 Theo địa điểm hiện tại", "es": "📍 Según el lugar actual"}, "v279ScamCountrySrc": {"ko": "🌍 현재 나라 기준", "en": "🌍 Based on your country", "ja": "🌍 現在の国基準", "zh": "🌍 按当前国家", "th": "🌍 ตามประเทศปัจจุบัน", "vi": "🌍 Theo quốc gia hiện tại", "es": "🌍 Según tu país"}, "v279SosBtn": {"ko": "⚠️ 방금 여기서 스캠 당할 뻔했어요 (1초 제보)", "en": "⚠️ Just avoided a scam here (1-sec report)", "ja": "⚠️ さっきここで詐欺に遭いかけました（1秒通報）", "zh": "⚠️ 刚才差点在这里被骗（1秒举报）", "th": "⚠️ เมื่อกี้เกือบโดนมิจฉาชีพที่นี่ (รายงาน 1 วินาที)", "vi": "⚠️ Vừa suýt bị lừa ở đây (báo cáo 1 giây)", "es": "⚠️ Casi me estafan aquí hace un momento (aviso en 1 s)"}, "v279SosNote": {"ko": "📍 {spot} · 제보 {n}건", "en": "📍 {spot} · {n} reports", "ja": "📍 {spot} · 通報 {n}件", "zh": "📍 {spot} · 举报 {n}条", "th": "📍 {spot} · รายงาน {n} ครั้ง", "vi": "📍 {spot} · {n} báo cáo", "es": "📍 {spot} · {n} reportes"}, "v279SosNoteNone": {"ko": "⚠️ 근처 스팟을 찾을 수 없어요 — 위치를 확인하거나 도시를 골라 주세요", "en": "⚠️ No nearby spot found — check your location or choose a city", "ja": "⚠️ 近くのスポットが見つかりません — 位置を確認するか都市を選んでください", "zh": "⚠️ 找不到附近的地点 — 请检查位置或选择城市", "th": "⚠️ ไม่พบจุดใกล้เคียง — ตรวจตำแหน่งหรือเลือกเมือง", "vi": "⚠️ Không tìm thấy điểm gần đây — kiểm tra vị trí hoặc chọn thành phố", "es": "⚠️ No se encontró un punto cercano: revisa tu ubicación o elige una ciudad"}, "v279Reported": {"ko": "✅ 제보했어요 · 이 근처 제보 {n}건", "en": "✅ Reported · {n} reports near here", "ja": "✅ 通報しました · この近くの通報 {n}件", "zh": "✅ 已举报 · 附近举报 {n}条", "th": "✅ รายงานแล้ว · ใกล้ที่นี่ {n} ครั้ง", "vi": "✅ Đã báo cáo · gần đây {n} báo cáo", "es": "✅ Reportado · {n} reportes cerca de aquí"}, "v279PostTitle": {"ko": "⚠️ 스캠 1초 제보", "en": "⚠️ 1-sec scam report", "ja": "⚠️ 詐欺1秒通報", "zh": "⚠️ 诈骗1秒举报", "th": "⚠️ รายงานมิจฉาชีพ 1 วินาที", "vi": "⚠️ Báo cáo lừa đảo 1 giây", "es": "⚠️ Aviso de estafa en 1 s"}, "v279PostBody": {"ko": "방금 {spot} 근처에서 스캠을 당할 뻔했어요. 여행자 여러분 조심하세요!", "en": "Just avoided a scam near {spot}. Fellow travelers, be careful!", "ja": "さっき{spot}の近くで詐欺に遭いかけました。旅行者のみなさん気をつけて！", "zh": "刚才在{spot}附近差点被骗。各位旅行者请小心！", "th": "เมื่อกี้เกือบโดนมิจฉาชีพใกล้ {spot} นักเดินทางระวังกันด้วยนะ!", "vi": "Vừa suýt bị lừa gần {spot}. Các du khách hãy cẩn thận!", "es": "Casi me estafan cerca de {spot}. ¡Viajeros, tened cuidado!"}, "v281HubName": {"ko": "🛡️ 스캠 · 안심 가격 체크", "en": "🛡️ Scam · fair price check", "ja": "🛡️ 詐欺・安心価格チェック", "zh": "🛡️ 诈骗·安心价格检查", "th": "🛡️ ตรวจมิจฉาชีพ · ตรวจสอบราคายุติธรรม", "vi": "🛡️ Kiểm tra lừa đảo · kiểm tra giá hợp lý", "es": "🛡️ Verificador de estafas · verificación de precio justo"}, "v281HubTitle": {"ko": "🛡️ 스캠 · 안심 가격 체크", "en": "🛡️ All-in-one scam · fair price check", "ja": "🛡️ 詐欺・安心価格チェック統合", "zh": "🛡️ 诈骗·安心价格检查综合", "th": "🛡️ ตรวจมิจฉาชีพ · ตรวจสอบราคายุติธรรม รวมในที่เดียว", "vi": "🛡️ Kiểm tra lừa đảo · kiểm tra giá hợp lý tất cả trong một", "es": "🛡️ Verificador integral de estafas · verificación de precio justo"}, "v281HubSub": {"ko": "🧳 준비 · 안전 — 가격 바가지 · 공식 사이트/QR · 주변 스캠 주의보를 한곳에서", "en": "🧳 Prep · safety — price rip-offs, official sites/QR and nearby scam alerts in one place", "ja": "🧳 準備・安全 — 価格ぼったくり・公式サイト/QR・周辺の詐欺注意を一か所で", "zh": "🧳 准备·安全 — 价格宰客、官方网站/QR、周边诈骗提醒集中一处", "th": "🧳 เตรียมตัว·ความปลอดภัย — ราคาโดนโก่ง · เว็บทางการ/QR · คำเตือนมิจฉาชีพใกล้ตัว ในที่เดียว", "vi": "🧳 Chuẩn bị·an toàn — giá hớ, trang chính thức/QR và cảnh báo lừa đảo gần đây tại một nơi", "es": "🧳 Preparar·seguridad — precios abusivos, sitios oficiales/QR y alertas de estafas cercanas en un solo lugar"}, "v281TabPrice": {"ko": "🧾 가격·영수증 체크", "en": "🧾 Price·receipt check", "ja": "🧾 価格・レシートチェック", "zh": "🧾 价格·收据检查", "th": "🧾 ตรวจราคา·ใบเสร็จ", "vi": "🧾 Kiểm tra giá·hóa đơn", "es": "🧾 Verificación de precio·recibo"}, "v281TabUrl": {"ko": "🔗 사이트·QR 판독", "en": "🔗 Site·QR check", "ja": "🔗 サイト・QR判定", "zh": "🔗 网站·QR检测", "th": "🔗 ตรวจเว็บ·QR", "vi": "🔗 Kiểm tra trang·QR", "es": "🔗 Sitio·QR"}, "v281TabSpot": {"ko": "📍 주변 스캠 주의보", "en": "📍 Nearby scam alerts", "ja": "📍 周辺の詐欺注意", "zh": "📍 周边诈骗提醒", "th": "📍 คำเตือนมิจฉาชีพใกล้ตัว", "vi": "📍 Cảnh báo lừa đảo gần đây", "es": "📍 Alertas de estafa cercanas"}, "v281PriceLead": {"ko": "물건·가격표·메뉴판·영수증을 찍거나 가격을 글로 적으면 현지 평균 시세와 비교해 🟢 적정 / 🟡 약간 비쌈 / 🔴 바가지 주의 로 바로 판정해요.", "en": "Snap a price tag, menu or receipt — or type the price — and it compares with the local going rate: 🟢 Fair / 🟡 A bit high / 🔴 Rip-off warning.", "ja": "品物・値札・メニュー・レシートを撮るか価格を入力すると、現地の相場と比べて 🟢 適正 / 🟡 やや高い / 🔴 ぼったくり注意 とすぐ判定します。", "zh": "拍下价签、菜单或收据，或输入价格，就会与当地平均行情比较并立即判定：🟢 合理 / 🟡 略贵 / 🔴 宰客警告。", "th": "ถ่ายป้ายราคา เมนู หรือใบเสร็จ หรือพิมพ์ราคา แล้วเทียบกับราคากลางท้องถิ่นทันที: 🟢 เหมาะสม / 🟡 แพงไปหน่อย / 🔴 ระวังโดนโก่ง", "vi": "Chụp bảng giá, thực đơn hay hóa đơn — hoặc nhập giá — rồi so với giá trung bình địa phương: 🟢 Hợp lý / 🟡 Hơi cao / 🔴 Cảnh báo giá hớ", "es": "Haz una foto del precio, menú o recibo — o escribe el precio — y lo compara con la tarifa local: 🟢 Justo / 🟡 Algo caro / 🔴 Cuidado, abuso"}, "v281PriceOpenPrice": {"ko": "💸 가격 판정 열기 (사진 · 가격 입력)", "en": "💸 Open price check (photo · type price)", "ja": "💸 価格判定を開く（写真・価格入力）", "zh": "💸 打开价格判断（拍照·输入价格）", "th": "💸 เปิดตรวจราคา (ถ่ายรูป · พิมพ์ราคา)", "vi": "💸 Mở kiểm tra giá (ảnh · nhập giá)", "es": "💸 Abrir comprobación de precio (foto · escribir precio)"}, "v281PriceOpenCheck": {"ko": "🍽️ 주문 메뉴 · 영수증 대조 열기", "en": "🍽️ Open order · receipt match", "ja": "🍽️ 注文メニュー・レシート照合を開く", "zh": "🍽️ 打开点单·收据核对", "th": "🍽️ เปิดตรวจเมนูที่สั่ง · ใบเสร็จ", "vi": "🍽️ Mở đối chiếu gọi món · hóa đơn", "es": "🍽️ Abrir cotejo pedido · recibo"}, "v281PriceHint": {"ko": "두 버튼 모두 June bee의 💸 안심 가격 체크를 열어요 · 사진 찍기 · 앨범 · 말로 묻기도 그대로 써요.", "en": "Both buttons open June bee’s 💸 rip-off checker — photo, album and voice input work as before.", "ja": "どちらも June bee の 💸 ぼったくり判定を開きます — 写真・アルバム・音声入力はそのまま使えます。", "zh": "两个按钮都会打开 June bee 的 💸 宰客判断 — 拍照、相册和语音输入照常使用。", "th": "ทั้งสองปุ่มเปิด 💸 ตรวจราคาโดนโก่ง ของ June bee — ถ่ายรูป แกลเลอรี และพูดถามใช้ได้เหมือนเดิม", "vi": "Cả hai nút đều mở 💸 kiểm tra giá hớ của June bee — chụp ảnh, thư viện và hỏi bằng giọng nói vẫn như cũ.", "es": "Ambos botones abren el 💸 detector de abusos de June bee: foto, galería y voz funcionan igual que antes."}, "v281UrlLead": {"ko": "비자·전자입국 대행 사이트나 광고 링크를 붙여넣으면 0.1초 만에 판정해요. 카메라로 QR을 찍거나 다른 앱에서 주소를 공유해도 바로 검사해요.", "en": "Paste an agency visa/e-arrival link or an ad link and get a verdict in 0.1 s. Scanning a QR with the camera or sharing an address from another app checks it right away too.", "ja": "ビザ・電子入国の代行業者サイトや広告リンクを貼り付けると0.1秒で判定します。カメラでQRを読み取ったり、他のアプリから住所を共有してもすぐ検査します。", "zh": "粘贴签证·电子入境代办网站或广告链接，0.1秒内判定。用相机扫描QR或从其他应用分享地址也会立即检测。", "th": "วางลิงก์เว็บนายหน้าวีซ่า/เข้าเมืองอิเล็กทรอนิกส์หรือลิงก์โฆษณา แล้วตรวจได้ใน 0.1 วินาที สแกน QR ด้วยกล้องหรือแชร์ลิงก์จากแอปอื่นก็ตรวจทันที", "vi": "Dán liên kết dịch vụ làm visa/e-arrival hoặc quảng cáo để kiểm tra trong 0,1 giây. Quét QR bằng camera hoặc chia sẻ địa chỉ từ ứng dụng khác cũng được kiểm tra ngay.", "es": "Pega un enlace de agencia de visado/e-llegada o de anuncio y obtén el veredicto en 0,1 s. Escanear un QR con la cámara o compartir una dirección desde otra app también lo revisa al instante."}, "v281UrlPh": {"ko": "https:// 주소를 붙여넣으세요 (예: tdac.immigration.go.th)", "en": "Paste an https:// address (e.g. tdac.immigration.go.th)", "ja": "https:// アドレスを貼り付けてください（例: tdac.immigration.go.th）", "zh": "请粘贴 https:// 地址（例：tdac.immigration.go.th）", "th": "วางที่อยู่ https:// (เช่น tdac.immigration.go.th)", "vi": "Dán địa chỉ https:// (vd: tdac.immigration.go.th)", "es": "Pega una dirección https:// (ej.: tdac.immigration.go.th)"}, "v281UrlInspect": {"ko": "🔍 검사", "en": "🔍 Check", "ja": "🔍 検査", "zh": "🔍 检测", "th": "🔍 ตรวจ", "vi": "🔍 Kiểm tra", "es": "🔍 Revisar"}, "v281UrlClip": {"ko": "📋 복사한 주소 검사", "en": "📋 Check copied address", "ja": "📋 コピーした住所を検査", "zh": "📋 检测复制的地址", "th": "📋 ตรวจที่อยู่ที่คัดลอก", "vi": "📋 Kiểm tra địa chỉ đã sao chép", "es": "📋 Revisar dirección copiada"}, "v281UrlQr": {"ko": "📷 QR 사진 찍기", "en": "📷 Scan QR photo", "ja": "📷 QR写真を撮る", "zh": "📷 拍QR照片", "th": "📷 ถ่ายรูป QR", "vi": "📷 Chụp ảnh QR", "es": "📷 Tomar foto de QR"}, "v281UrlVisa": {"ko": "🪪 비자·전자입국 화면 열기", "en": "🪪 Open visa · e-arrival", "ja": "🪪 ビザ・電子入国画面を開く", "zh": "🪪 打开签证·电子入境", "th": "🪪 เปิดหน้าวีซ่า · เข้าเมืองออนไลน์", "vi": "🪪 Mở màn hình visa · nhập cảnh điện tử", "es": "🪪 Abrir visa · llegada electrónica"}, "v281UrlShareHint": {"ko": "📤 다른 앱에서 주소를 공유할 때 June bee를 고르면 자동으로 판독 모달이 떠요.", "en": "📤 Share an address from another app and pick June bee — the verdict pops up automatically.", "ja": "📤 他のアプリから住所を共有するとき June bee を選ぶと、判定モーダルが自動で開きます。", "zh": "📤 从其他应用分享地址时选择 June bee，检测窗口会自动弹出。", "th": "📤 เมื่อแชร์ที่อยู่จากแอปอื่นแล้วเลือก June bee หน้าต่างผลตรวจจะเด้งขึ้นอัตโนมัติ", "vi": "📤 Khi chia sẻ địa chỉ từ ứng dụng khác và chọn June bee, cửa sổ kết quả sẽ tự bật lên.", "es": "📤 Al compartir una dirección desde otra app y elegir June bee, el resultado aparece automáticamente."}, "v281SpotLead": {"ko": "지금 내 위치 · 고른 도시 기준으로 실제 스캠 제보 수와 수법 · 대처법을 보여 줘요. 당했다면 1초 제보로 다른 여행자에게 알려 주세요.", "en": "Shows real scam reports, tricks and tips for where you are or the city you chose. If it happened to you, tell other travellers with a 1-second report.", "ja": "今の位置・選んだ都市基準で実際の詐欺通報数と手口・対処法を表示します。遭ったら1秒通報で他の旅行者に知らせましょう。", "zh": "按当前位置或所选城市显示真实诈骗举报数、手法与应对法。遇到了就用1秒举报告诉其他旅客。", "th": "แสดงจำนวนรายงานมิจฉาชีพจริง กลวิธี และวิธีรับมือตามตำแหน่งปัจจุบันหรือเมืองที่เลือก ถ้าโดนแล้วกดรายงาน 1 วินาทีเพื่อบอกนักเดินทางคนอื่น", "vi": "Hiển thị số báo cáo lừa đảo thật, thủ đoạn và cách xử lý theo vị trí hiện tại hoặc thành phố đã chọn. Nếu đã gặp, hãy báo cáo 1 giây để chia sẻ với du khách khác.", "es": "Muestra reportes reales de estafas, trucos y consejos según tu ubicación o la ciudad elegida. Si te pasó, avisa a otros viajeros con un reporte de 1 segundo."}, "v281SpotMore": {"ko": "📍 위치를 바꾸면 주변 스팟이 자동으로 바뀌어요 · 도시를 직접 골라도 돼요", "en": "📍 Moving your location switches the nearby spot automatically · you can also pick a city", "ja": "📍 位置を変えると周辺スポットが自動で切り替わります · 都市を直接選ぶこともできます", "zh": "📍 改变位置后周边地点会自动切换 · 也可以直接选择城市", "th": "📍 เปลี่ยนตำแหน่งแล้วจุดใกล้เคียงจะเปลี่ยนอัตโนมัติ · เลือกเมืองเองได้ด้วย", "vi": "📍 Đổi vị trí thì điểm gần đây sẽ tự đổi · cũng có thể tự chọn thành phố", "es": "📍 Al cambiar de ubicación, el punto cercano cambia solo · también puedes elegir una ciudad"}, "v281SpotBoard": {"ko": "🌏 여행자 커뮤니티 보드에서 더 보기", "en": "🌏 See more on the traveller board", "ja": "🌏 旅行者コミュニティボードでもっと見る", "zh": "🌏 在旅行者社区看板查看更多", "th": "🌏 ดูเพิ่มเติมบนกระดานนักเดินทาง", "vi": "🌏 Xem thêm trên bảng du khách", "es": "🌏 Ver más en el tablón de viajeros"}, "v281VisaRelLab": {"ko": "🧳 준비 · 안전 관련 판독기", "en": "🧳 Prep · safety related checkers", "ja": "🧳 準備・安全 関連の判定", "zh": "🧳 准备·安全 相关检测", "th": "🧳 เตรียมตัว·ความปลอดภัย ตัวตรวจที่เกี่ยวข้อง", "vi": "🧳 Chuẩn bị·an toàn — công cụ kiểm tra liên quan", "es": "🧳 Preparar·seguridad — verificadores relacionados"}, "v281Close": {"ko": "✕ 닫기", "en": "✕ Close", "ja": "✕ 閉じる", "zh": "✕ 关闭", "th": "✕ ปิด", "vi": "✕ Đóng", "es": "✕ Cerrar"}};
  (function(){ try{ if(typeof V215_I18N !== 'undefined' && V215_I18N){ for(var k in V279_T){ if(Object.prototype.hasOwnProperty.call(V279_T, k) && !V215_I18N[k]) V215_I18N[k] = V279_T[k]; } } }catch(eM){} })();
  var V279_OFFICIAL = [{"id": "us_esta", "domains": ["esta.cbp.dhs.gov"], "flag": "🇺🇸", "form": "ESTA", "url": "https://esta.cbp.dhs.gov/"}, {"id": "th_tdac", "domains": ["tdac.immigration.go.th"], "flag": "🇹🇭", "form": "TDAC", "url": "https://tdac.immigration.go.th/"}, {"id": "jp_vjw", "domains": ["vjw.digital.go.jp", "vjw-lp.digital.go.jp"], "flag": "🇯🇵", "form": "Visit Japan Web", "url": "https://vjw-lp.digital.go.jp/"}, {"id": "kr_keta", "domains": ["k-eta.go.kr"], "flag": "🇰🇷", "form": "K-ETA", "url": "https://www.k-eta.go.kr/"}, {"id": "uk_gov", "domains": ["gov.uk"], "flag": "🇬🇧", "form": "GOV.UK", "url": "https://www.gov.uk/"}, {"id": "ca_gov", "domains": ["canada.ca"], "flag": "🇨🇦", "form": "Canada.ca", "url": "https://www.canada.ca/"}, {"id": "eu_etias", "domains": ["travel-europe.europa.eu"], "flag": "🇪🇺", "form": "ETIAS", "url": "https://travel-europe.europa.eu/etias_en"}, {"id": "vn_evisa", "domains": ["evisa.gov.vn"], "flag": "🇻🇳", "form": "e-Visa", "url": "https://evisa.gov.vn/"}, {"id": "ph_etravel", "domains": ["etravel.gov.ph"], "flag": "🇵🇭", "form": "eTravel", "url": "https://etravel.gov.ph/"}, {"id": "sg_arrival", "domains": ["eservices.ica.gov.sg"], "flag": "🇸🇬", "form": "SG Arrival Card", "url": "https://eservices.ica.gov.sg/sgarrivalcard/"}, {"id": "my_mdac", "domains": ["imigresen-online.imi.gov.my"], "flag": "🇲🇾", "form": "MDAC", "url": "https://imigresen-online.imi.gov.my/mdac/main"}, {"id": "id_evisa", "domains": ["evisa.imigrasi.go.id", "ecd.beacukai.go.id"], "flag": "🇮🇩", "form": "e-Visa · e-CD", "url": "https://evisa.imigrasi.go.id/"}, {"id": "tw_arrival", "domains": ["niaspeedy.immigration.gov.tw"], "flag": "🇹🇼", "form": "TWAC", "url": "https://niaspeedy.immigration.gov.tw/webacard/"}, {"id": "in_evisa", "domains": ["indianvisaonline.gov.in"], "flag": "🇮🇳", "form": "e-Visa", "url": "https://indianvisaonline.gov.in/"}, {"id": "eg_evisa", "domains": ["visa2egypt.gov.eg"], "flag": "🇪🇬", "form": "e-Visa", "url": "https://visa2egypt.gov.eg/"}, {"id": "ke_eta", "domains": ["etakenya.go.ke"], "flag": "🇰🇪", "form": "eTA", "url": "https://www.etakenya.go.ke/"}, {"id": "lk_eta", "domains": ["srilankaevisa.lk"], "flag": "🇱🇰", "form": "ETA", "url": "https://www.srilankaevisa.lk/"}];
  var V279_TARGETS = {"us_esta": {"flag": "🇺🇸", "form": "ESTA", "url": "https://esta.cbp.dhs.gov/"}, "th_tdac": {"flag": "🇹🇭", "form": "TDAC", "url": "https://tdac.immigration.go.th/"}, "jp_vjw": {"flag": "🇯🇵", "form": "Visit Japan Web", "url": "https://vjw-lp.digital.go.jp/"}, "kr_keta": {"flag": "🇰🇷", "form": "K-ETA", "url": "https://www.k-eta.go.kr/"}, "eu_etias": {"flag": "🇪🇺", "form": "ETIAS", "url": "https://travel-europe.europa.eu/etias_en"}, "ph_etravel": {"flag": "🇵🇭", "form": "eTravel", "url": "https://etravel.gov.ph/"}, "vn_evisa": {"flag": "🇻🇳", "form": "e-Visa", "url": "https://evisa.gov.vn/"}, "id_evisa": {"flag": "🇮🇩", "form": "e-Visa", "url": "https://evisa.imigrasi.go.id/"}, "in_evisa": {"flag": "🇮🇳", "form": "e-Visa", "url": "https://indianvisaonline.gov.in/"}, "eg_evisa": {"flag": "🇪🇬", "form": "e-Visa", "url": "https://visa2egypt.gov.eg/"}, "ke_evisa": {"flag": "🇰🇪", "form": "eTA", "url": "https://www.etakenya.go.ke/"}, "lk_evisa": {"flag": "🇱🇰", "form": "ETA", "url": "https://www.srilankaevisa.lk/"}, "uk_eta": {"flag": "🇬🇧", "form": "ETA", "url": "https://www.gov.uk/eta"}, "ca_eta": {"flag": "🇨🇦", "form": "eTA", "url": "https://www.canada.ca/en/immigration-refugees-citizenship/services/visit-canada/eta.html"}, "au_eta": {"flag": "🇦🇺", "form": "ETA", "url": "https://immi.homeaffairs.gov.au/visas/getting-a-visa/visa-listing/electronic-travel-authority-601"}, "nz_nzeta": {"flag": "🇳🇿", "form": "NZeTA", "url": "https://www.immigration.govt.nz/nzeta"}, "sg_arrival": {"flag": "🇸🇬", "form": "SG Arrival Card", "url": "https://eservices.ica.gov.sg/sgarrivalcard/"}, "my_mdac": {"flag": "🇲🇾", "form": "MDAC", "url": "https://imigresen-online.imi.gov.my/mdac/main"}, "tw_arrival": {"flag": "🇹🇼", "form": "TWAC", "url": "https://niaspeedy.immigration.gov.tw/webacard/"}, "kr_arrival": {"flag": "🇰🇷", "form": "e-Arrival Card", "url": "https://www.e-arrivalcard.go.kr/"}, "id_cd": {"flag": "🇮🇩", "form": "e-CD", "url": "https://ecd.beacukai.go.id/"}};
  var V279_GOV_SUFFIX = ['.gov', '.go.kr', '.go.jp', '.go.th'];
  var V279_SHORTENERS = ['bit.ly', 'tinyurl.com', 't.co', 'han.gl', 'me2.do', 'is.gd', 'goo.gl', 'ow.ly', 'naver.me', 'buly.kr', 'url.kr'];
  var V279_BAD_TLD = ['xyz', 'top', 'click', 'tk', 'gq', 'ml'];
  var V279_BRANDS = [
    { k:'agoda', d:['agoda.com'] }, { k:'booking', d:['booking.com'] }, { k:'airbnb', d:['airbnb.com'] },
    { k:'trip', d:['trip.com'] }, { k:'klook', d:['klook.com'] }, { k:'skyscanner', d:['skyscanner.net', 'skyscanner.com', 'skyscanner.co.kr'] },
    { k:'expedia', d:['expedia.com'] }, { k:'coupang', d:['coupang.com'] }, { k:'naver', d:['naver.com'] }, { k:'paypal', d:['paypal.com'] }
  ];
  /* 사설 대행 키워드 — 앞의 구체적인 것부터 */
  var V279_AGENCY_KEYS = [
    { kw:'visitjapan', re:/(?:^|[^a-z])visit[-_.]?japan(?:[^a-z]|$)|(?:^|[^a-z])vjw(?:[^a-z]|$)/, target:'jp_vjw' },
    { kw:'k-eta', re:/(?:^|[^a-z])k[-_.]?eta(?:[^a-z]|$)|k[-_.]?eta[-_.]?(?:visa|kr|korea|apply|online|fee)/, target:'kr_keta' },
    { kw:'etias', re:/etias/, target:'eu_etias' },
    { kw:'etravel', re:/e[-_.]?travel/, target:'ph_etravel' },
    { kw:'evisa', re:/e[-_.]?visa/, target:'evisa' },
    { kw:'tdac', re:/tdac/, target:'th_tdac' },
    { kw:'esta', re:/(?:^|[^a-z])esta(?:[^a-z]|$)|esta[-_.]?(?:us|usa|travel|apply|online|fee|visa)/, target:'us_esta' },
    { kw:'arrival', re:/arrival/, target:'arrival' },
    { kw:'eta', re:/(?:^|[^a-z])e[-_.]?ta(?:[^a-z]|$)|eta[-_.]?(?:uk|us|ca|au|nz|lk|ke|visa|travel|apply|online|fee|canada|australia|kenya)|(?:uk|canada|australia|kenya|sri|lanka|nz|newzealand)[-_.]?eta/, target:'eta' }
  ];
  var V279_SPOTS = [{"id": "bkk-grand", "cc": "TH", "lat": 13.75, "lon": 100.4913, "r": 4, "base": 58, "n": {"ko": "방콕 왕궁·카오산", "en": "Bangkok Grand Palace · Khao San", "ja": "バンコク 王宮・カオサン", "zh": "曼谷大皇宫·考山路", "th": "กรุงเทพฯ พระบรมมหาราชวัง·ข้าวสาร", "vi": "Bangkok Cung điện Hoàng gia · Khao San", "es": "Bangkok Gran Palacio · Khao San"}, "scam": {"ko": "‘왕궁은 오늘 휴장’이라며 툭툭으로 보석상·재봉점 투어에 데려가고, 인력거·툭툭 요금을 나중에 바가지로 부릅니다.", "en": "A “Grand Palace is closed today” story leads you by tuk-tuk to gem shops and tailors, then the ride fare is inflated.", "ja": "「王宮は今日休み」と言ってトゥクトゥクで宝石店や仕立て屋へ連れて行き、後で料金をぼったくります。", "zh": "谎称“大皇宫今天关门”，用嘟嘟车拉去宝石店和裁缝店，之后再漫天要价车费。", "th": "อ้างว่า “พระบรมมหาราชวังปิดวันนี้” แล้วพานั่งตุ๊กตุ๊กไปร้านจิวเวลรี่และร้านตัดเสื้อ จากนั้นเรียกค่าโดยสารแพงเกินจริง", "vi": "Dùng chiêu “Hôm nay Cung điện đóng cửa” rồi chở bằng tuk-tuk đến tiệm trang sức, tiệm may, sau đó hét giá cao hơn.", "es": "Con la excusa de que “el Gran Palacio está cerrado hoy” te llevan en tuk-tuk a joyerías y sastrerías, y luego cobran una tarifa inflada."}, "fix": {"ko": "공식 매표소에서만 표를 사고 ‘오늘 문 닫았어요’는 무시하세요. 탈 것 요금은 타기 전에 확인하세요.", "en": "Buy tickets only at the official booth and ignore “closed today” claims. Agree on the fare before you ride.", "ja": "切符は公式窓口だけで買い、「今日は休み」は無視。乗る前に料金を確認しましょう。", "zh": "只在官方售票处买票，别信“今天关门”。上车前先谈好价钱。", "th": "ซื้อตั๋วที่ช่องขายทางการเท่านั้น อย่าเชื่อ “ปิดวันนี้” ตกลงราคาก่อนขึ้นรถ", "vi": "Chỉ mua vé tại quầy chính thức, bỏ qua câu “hôm nay đóng cửa”. Thỏa thuận giá trước khi lên xe.", "es": "Compra entradas solo en la taquilla oficial e ignora el “hoy está cerrado”. Acuerda la tarifa antes de subir."}}, {"id": "bkk-khaosan", "cc": "TH", "lat": 13.7589, "lon": 100.4974, "r": 2.5, "base": 41, "n": {"ko": "방콕 카오산 로드", "en": "Bangkok Khao San Road", "ja": "バンコク カオサン通り", "zh": "曼谷考山路", "th": "กรุงเทพฯ ถนนข้าวสาร", "vi": "Bangkok Đường Khao San", "es": "Bangkok Calle Khao San"}, "scam": {"ko": "카드 단말기를 복제(스키밍)해 결제 후 부정 청구, ‘1잔 무료’ 유인 후 술값·바 페인을 과다 청구하고 취한 관광객 소지품을 노립니다.", "en": "Card skimming at bars, a “free drink” lure followed by inflated drink and bar-fine bills, and thefts from tipsy tourists.", "ja": "カード端末のスキミング、『1杯無料』に誘ってから飲み代・バーファインを高額請求、酔った観光客の持ち物を狙います。", "zh": "酒吧刷卡机侧录盗刷，用“免费一杯”引人入店后把酒水和吧台费抬高，并盯上喝醉游客的随身物品。", "th": "สแกนบัตรปลอมที่บาร์ หลอก “ฟรี 1 แก้ว” แล้วบวกค่าดื่มและค่า bar fine แพงเกินจริง และขโมยของนักท่องเที่ยวที่เมา", "vi": "Quẹt thẻ sao chép tại quán bar, chiêu “miễn phí 1 ly” rồi tính giá đồ uống và phí bar cao ngất, nhắm đồ của du khách say.", "es": "Clonación de tarjetas en bares, el anzuelo de la “copa gratis” con facturas infladas de bebidas y multas de bar, y robos a turistas ebrios."}, "fix": {"ko": "카드는 가려진 곳에서만 쓰고 금액·단말기 확인, 모르는 사람이 산 음료는 받지 마세요.", "en": "Use cards only in plain view and check the amount and reader; never accept a drink bought by a stranger.", "ja": "カードは見える所で使い金額と端末を確認、知らない人が奢る飲み物は断りましょう。", "zh": "刷卡要在看得见的地方并核对金额和机器，别喝陌生人请的饮料。", "th": "ใช้บัตรในที่มองเห็น ตรวจยอดและเครื่องรูด อย่ารับเครื่องดื่มที่คนแปลกหน้าซื้อให้", "vi": "Chỉ quẹt thẻ ở nơi nhìn thấy rõ, kiểm tra số tiền và máy quẹt; đừng nhận đồ uống người lạ mời.", "es": "Paga con tarjeta a la vista y revisa el importe y el datáfono; no aceptes bebidas invitadas por desconocidos."}}, {"id": "bkk-sukhumvit", "cc": "TH", "lat": 13.74, "lon": 100.555, "r": 4, "base": 36, "n": {"ko": "방콕 수쿰빗·나나", "en": "Bangkok Sukhumvit · Nana", "ja": "バンコク スクンビット・ナナ", "zh": "曼谷素坤逸·娜娜", "th": "กรุงเทพฯ สุขุมวิท·นานา", "vi": "Bangkok Sukhumvit · Nana", "es": "Bangkok Sukhumvit · Nana"}, "scam": {"ko": "술집 호객에 따라 들어간 뒤 ‘바 페인’·서비스 요금을 과다 청구, 택시 미터기를 켜지 않고 흥정 요금을 부릅니다.", "en": "Being lured into bars that add inflated “bar fine” and service charges, and taxis that refuse the meter and quote flat high fares.", "ja": "客引きの店で高額なバーファイン・サービス料を請求され、タクシーがメーターを使わず高額の交渉料金を吹っかけます。", "zh": "被拉进酒吧后强加高额吧台费和服务费，出租车不开计价器、直接报高价。", "th": "ถูกชักชวนเข้าบาร์แล้วคิดค่า bar fine และค่าบริการแพงเกินจริง รถแท็กซี่ไม่เปิดมิเตอร์และเรียกเหมาราคาสูง", "vi": "Bị dụ vào quán bar rồi thu phí bar fine và phí dịch vụ cao ngất; taxi không bật đồng hồ mà hét giá.", "es": "Te atraen a bares que añaden cargos inflados de “bar fine” y servicio, y taxis que no ponen el taxímetro y piden tarifas altas."}, "fix": {"ko": "가격표 있는 곳만 가고, 택시는 Grab/Bolt 같은 호출 앱이나 미터기 켜달라고 요청하세요.", "en": "Go only to places with clear price lists, and use ride-hailing apps like Grab/Bolt or insist on the meter.", "ja": "値段表のある店だけにし、タクシーはGrab・Boltなどの配車アプリかメーター使用を頼みましょう。", "zh": "只去有价格表的店，打车用 Grab/Bolt 等软件或要求打开计价器。", "th": "เลือกเข้าร้านที่มีป้ายราคา ใช้แอปเรียกรถ Grab/Bolt หรือขอให้เปิดมิเตอร์", "vi": "Chỉ vào nơi có bảng giá rõ ràng, gọi xe qua ứng dụng Grab/Bolt hoặc yêu cầu bật đồng hồ.", "es": "Entra solo en lugares con lista de precios clara y usa apps como Grab/Bolt o pide el taxímetro."}}, {"id": "chiangmai-oldcity", "cc": "TH", "lat": 18.7877, "lon": 98.9935, "r": 6, "base": 24, "n": {"ko": "치앙마이 구시가·나이트바자", "en": "Chiang Mai Old City · Night Bazaar", "ja": "チェンマイ旧市街・ナイトバザール", "zh": "清迈古城·夜市", "th": "เชียงใหม่ เมืองเก่า·ไนท์บาซาร์", "vi": "Chiang Mai Phố cổ · Chợ đêm", "es": "Chiang Mai Ciudad vieja · Mercado nocturno"}, "scam": {"ko": "오토바이 대여 후 기스·사고를 이유로 과다 배상 요구, 밤시장 가격 부풀리기, ‘무료’ 투어 유인 후 쇼핑 강매.", "en": "Motorbike rentals demanding inflated damage fees, night-market prices marked up, and “free” tours that push shop commissions.", "ja": "バイクレンタルで傷・事故を理由に高額な賠償を請求、夜市の値段つり上げ、『無料』ツアーでの土産店強制立ち寄り。", "zh": "摩托车租赁以划痕·事故为由索要高额赔偿，夜市哄抬价格，“免费”旅游拉去购物店。", "th": "เช่ามอเตอร์ไซค์แล้วเรียกค่าเสียหายแพงเกินเหตุเพราะรอยขีดข่วนหรืออุบัติเหตุ ตลาดกลางคืนราคาบวกสูง ทัวร์ “ฟรี” ที่บังคับเข้าช้อป", "vi": "Thuê xe máy rồi đòi bồi thường trầy xước, tai nạn với giá cao; chợ đêm thổi giá; tour “miễn phí” ép vào cửa hàng.", "es": "Alquiler de moto con recargo exagerado por rayones o accidentes, precios inflados en el mercado nocturno y tours “gratis” que obligan a comprar."}, "fix": {"ko": "대여 전 차량을 360도 사진·영상으로 남기고 계약서를 확인하세요. 밤시장은 흥정, 투어는 정식 사무소에서.", "en": "Film the vehicle all around before renting and read the contract. Bargain at the market and book tours at licensed offices.", "ja": "レンタル前に車両をぐるりと写真・動画で残し契約書を確認。夜市は値切って、ツアーは正規の事務所で。", "zh": "租车前给车辆拍一圈照片·视频并看清合同。夜市要砍价，旅游找正规旅行社。", "th": "ถ่ายภาพและวิดีโอรถรอบคันก่อนเช่าและอ่านสัญญา ที่ตลาดต้องต่อราคา จองทัวร์ที่สำนักงานถูกกฎหมาย", "vi": "Quay phim, chụp ảnh xe 360 độ trước khi thuê và đọc kỹ hợp đồng. Ở chợ hãy mặc cả, đặt tour tại văn phòng chính thức.", "es": "Graba y fotografía el vehículo por todos lados antes de alquilarlo y lee el contrato. Regatea en el mercado y reserva tours en oficinas legales."}}, {"id": "phuket-patong", "cc": "TH", "lat": 7.896, "lon": 98.2966, "r": 6, "base": 33, "n": {"ko": "푸켓 빠통", "en": "Phuket Patong", "ja": "プーケット パトン", "zh": "普吉芭东", "th": "ภูเก็ต ป่าตอง", "vi": "Phuket Patong", "es": "Phuket Patong"}, "scam": {"ko": "제트스키 대여 후 고의 기스·파손을 이유로 과다 배상 청구, 택시·툭툭 요금 바가지, 밤거리 소매치기.", "en": "Jet-ski rentals claiming deliberate scratches or damage for huge compensation, tuk-tuk fare rip-offs, and pickpockets at night.", "ja": "ジェットスキーレンタルで故意の傷・破損を理由に高額請求、タクシー・トゥクトゥクのぼったくり、夜道のスリ。", "zh": "水上摩托退还时借口故意划痕·损坏索要高额赔偿，出租车·嘟嘟车漫天要价，夜间扒手。", "th": "เช่าเจ็ตสกีแล้วอ้างรอยขีดข่วนหรือความเสียหายโดยเจตนาเพื่อเรียกค่าเสียหายแพง ตุ๊กตุ๊กคิดแพง และล้วงกระเป๋ายามค่ำ", "vi": "Thuê mô tô nước rồi vu trầy xước, hỏng hóc để đòi bồi thường cao; tuk-tuk hét giá; móc túi ban đêm.", "es": "Alquiler de motos de agua con supuestos rayones para cobrar indemnizaciones enormes, tuk-tuks con tarifas abusivas y carteristas de noche."}, "fix": {"ko": "대여 전 제트스키를 영상으로 찍고 보험을 확인하세요. 이동은 Grab·호텔 택시, 밤엔 가방을 몸 앞에.", "en": "Record the jet-ski before riding and check the insurance. Use Grab or hotel taxis, and keep bags in front at night.", "ja": "乗る前にジェットスキーを動画で撮り保険を確認。移動はGrabかホテルのタクシー、夜はカバンを体の前に。", "zh": "租前拍视频并确认保险。出行用 Grab 或酒店出租车，晚上把包放在身前。", "th": "อัดวิดีโอเจ็ตสกีก่อนใช้และตรวจสอบประกัน ใช้ Grab หรือแท็กซี่โรงแรม ตอนกลางคืนถือกระเป๋าไว้ด้านหน้า", "vi": "Quay video mô tô nước trước khi thuê và kiểm tra bảo hiểm. Di chuyển bằng Grab hoặc taxi khách sạn, ban đêm giữ đồ phía trước.", "es": "Graba en vídeo la moto de agua antes de usarla y comprueba el seguro. Muévete en Grab o taxi del hotel y de noche lleva la mochila delante."}}, {"id": "paris-eiffel", "cc": "FR", "lat": 48.8584, "lon": 2.2945, "r": 2, "base": 52, "n": {"ko": "파리 에펠탑", "en": "Paris Eiffel Tower", "ja": "パリ エッフェル塔", "zh": "巴黎埃菲尔铁塔", "th": "ปารีส หอไอเฟล", "vi": "Paris Tháp Eiffel", "es": "París Torre Eiffel"}, "scam": {"ko": "‘반지 주웠어요’ 하며 서류 서명·기부를 요구, ‘사진 찍어 줄게’ 하며 휴대폰·가방을 들고 달아납니다.", "en": "A “found this gold ring” story leads to petition signatures or donations, and a “let me take your photo” offer ends with your phone or bag snatched.", "ja": "「金の指輪を拾った」と署名・寄付を求めたり、「写真を撮ってあげる」と言ってスマホ・カバンを持ち去ったりします。", "zh": "有人以“捡到金戒指”为由要求签名或捐款，也有“帮你拍照”后拿着手机·包跑掉的人。", "th": "อ้าง “เก็บแหวนทองได้” แล้วขอให้เซ็นชื่อหรือบริจาค หรืออ้าง “ถ่ายรูปให้” แล้วคว้ามือถือหรือกระเป๋าหนี", "vi": "Chiêu “nhặt được nhẫn vàng” để xin chữ ký, quyên góp, hoặc “chụp ảnh giúp” rồi cầm điện thoại, túi chạy mất.", "es": "Te cuentan que “encontraron un anillo de oro” para pedir firmas o donaciones, o te ofrecen “hacerte una foto” y huyen con el móvil o la mochila."}, "fix": {"ko": "서류·설문은 무시하고, 소지품은 몸 앞쪽에. 사진 부탁은 같은 관광객에게만 하세요.", "en": "Ignore petitions and clipboards and keep valuables in front of you. Ask a fellow tourist for photos.", "ja": "署名・アンケートは無視し、持ち物は体の前に。写真は同じ観光客にお願いしましょう。", "zh": "无视签名·问卷，随身物品放在身前。拍照请找其他游客。", "th": "อย่าเซ็นเอกสารหรือตอบแบบสอบถาม เก็บของไว้ด้านหน้า ขอให้นักท่องเที่ยวคนอื่นถ่ายรูปให้", "vi": "Bỏ qua giấy tờ, bảng ký tên; để đồ phía trước. Nhờ chính du khách khác chụp ảnh.", "es": "Ignora papeles y encuestas y lleva las cosas delante. Pide a otro turista que te haga la foto."}}, {"id": "paris-montmartre", "cc": "FR", "lat": 48.8867, "lon": 2.3431, "r": 2, "base": 44, "n": {"ko": "파리 몽마르트르", "en": "Paris Montmartre", "ja": "パリ モンマルトル", "zh": "巴黎蒙马特", "th": "ปารีส มงมาร์ต", "vi": "Paris Montmartre", "es": "París Montmartre"}, "scam": {"ko": "손목에 끈 팔찌를 채워 놓고 돈을 요구, 초상화를 그려 준 뒤 2배를 청구, 계단에서 소매치기.", "en": "“Friendship bracelets” tied on your wrist and then charged for, portraits priced double afterward, and pickpockets on the steps.", "ja": "腕に紐のブレスレットを付けてから代金を請求、似顔絵のあとに2倍の値段を請求、階段でのスリ。", "zh": "给手腕套上绳编手链后强收钱，画完肖像后要两倍价钱，台阶上有扒手。", "th": "เอาสายเชือกผูกข้อมือแล้วเรียกเงิน วาดภาพให้แล้วคิดราคาสองเท่า และล้วงกระเป๋าบนบันได", "vi": "Buộc vòng tay vào cổ tay rồi đòi tiền, vẽ chân dung xong đòi gấp đôi, móc túi trên bậc thang.", "es": "Te atan pulseras de hilo en la muñeca y luego las cobran, cobran el doble tras el retrato y hay carteristas en las escaleras."}, "fix": {"ko": "손을 내밀지 말고 ‘No’ 하며 지나가세요. 초상화·팔찌는 가격을 먼저 확인하고, 가방 지퍼는 앞쪽에.", "en": "Keep your hands in and walk on saying “No”. Confirm the price first for portraits or bracelets, and wear bags with zips in front.", "ja": "手を出さず「No」と言って通り抜けましょう。似顔絵・ブレスレットは先に値段を確認し、カバンのファスナーは前に。", "zh": "别伸手，说“No”走过去。肖像画·手链先问价，包拉链朝前。", "th": "อย่ายื่นมือไป แล้วพูด “No” แล้วเดินผ่าน ตรวจราคาก่อนสำหรับภาพวาดหรือสร้อย และหันซิปกระเป๋าไปด้านหน้า", "vi": "Đừng đưa tay ra, nói “No” rồi đi tiếp. Hỏi giá trước với tranh chân dung hay vòng tay, và quay khóa kéo ra phía trước.", "es": "No extiendas la mano y sigue caminando con un “No”. Pregunta el precio antes por retratos o pulseras y lleva la cremallera hacia delante."}}, {"id": "paris-louvre", "cc": "FR", "lat": 48.8606, "lon": 2.3376, "r": 2.5, "base": 31, "n": {"ko": "파리 루브르·샹젤리제", "en": "Paris Louvre · Champs-Élysées", "ja": "パリ ルーヴル・シャンゼリゼ", "zh": "巴黎卢浮宫·香榭丽舍", "th": "ปารีส ลูฟวร์·ช็องゼลิเซ", "vi": "Paris Louvre · Champs-Élysées", "es": "París Louvre · Campos Elíseos"}, "scam": {"ko": "설문·자선 모금·‘금반지’ 유인으로 주의를 돌린 뒤 가방·휴대폰을 노리는 소매치기 다발.", "en": "Petition, charity and “gold ring” distractions while pickpockets go for bags and phones.", "ja": "アンケート・募金・「金の指輪」で気をそらし、カバン・スマホを狙うスリが多発。", "zh": "以问卷、募捐、“金戒指”引开注意，趁机扒走包和手机的扒手多发。", "th": "ใช้แบบสอบถาม การบริจาค หรือ “แหวนทอง” ดึงความสนใจ แล้วขโมยกระเป๋าหรือมือถือ", "vi": "Chiêu bảng hỏi, quyên góp, “nhẫn vàng” đánh lạc hướng để móc túi, lấy túi xách và điện thoại.", "es": "Encuestas, caridad y la “sortija de oro” para distraerte mientras los carteristas van a por bolsos y móviles."}, "fix": {"ko": "사람이 말을 걸면 지갑·휴대폰부터 먼저 챙기고, 가방은 몸 앞으로 옮겨 메세요.", "en": "When someone talks to you, check your wallet and phone first and move your bag to the front.", "ja": "声をかけられたら先に財布・スマホを確認し、カバンは前に回しましょう。", "zh": "有人搭话时先看钱包和手机，把包挪到身前。", "th": "ถ้ามีคนเข้ามาคุย ให้เช็กกระเป๋าเงินและมือถือก่อน แล้วย้ายกระเป๋ามาไว้ด้านหน้า", "vi": "Khi có người bắt chuyện, hãy kiểm tra ví và điện thoại trước, đeo túi ra phía trước.", "es": "Si alguien te habla, comprueba primero cartera y móvil y pásate la mochila al frente."}}, {"id": "rome-termini", "cc": "IT", "lat": 41.901, "lon": 12.501, "r": 1.5, "base": 47, "n": {"ko": "로마 테르미니역", "en": "Rome Termini Station", "ja": "ローマ テルミニ駅", "zh": "罗马特米尼车站", "th": "โรม สถานี Termini", "vi": "Rome Ga Termini", "es": "Roma Estación Termini"}, "scam": {"ko": "가짜 경찰이 ‘신분증 검사’라며 지갑을 열게 하고, ‘짐 들어드릴게’ 하며 가방을 들고 달아나며, 자판기 잔돈을 노립니다.", "en": "Fake police ask to inspect your wallet, “helpers” grab your luggage and run, and machines short-change you.", "ja": "偽警察が「身分証検査」と言って財布を開けさせ、「荷物を持ちます」とカバンを持ち逃げ、券売機の小銭も狙われます。", "zh": "假警察说要“检查证件”让你打开钱包，“帮你拿行李”的人拎着包就跑，售票机也会少找零钱。", "th": "ตำรวจปลอมบอก “ขอดูบัตร” แล้วให้เปิดกระเป๋าเงิน คนที่อ้าง “ช่วยยกกระเป๋า” ถือกระเป๋าวิ่งหนี และเครื่องจำหน่ายตั๋วทอนเงินขาด", "vi": "Cảnh sát giả đòi “kiểm tra giấy tờ” để moi ví, kẻ “xách đồ giúp” ôm túi chạy mất, máy bán vé trả thiếu tiền thừa.", "es": "Falsos policías que “revisan” tu cartera, “ayudantes” que huyen con tu maleta y máquinas que devuelven menos cambio."}, "fix": {"ko": "경찰은 정식 제복과 소속을 확인하세요. 짐은 절대 맡기지 말고, 가방을 몸 앞으로 두세요.", "en": "Check that police wear a proper uniform and ID. Never hand over luggage and keep your bag in front.", "ja": "警察は正式な制服と所属を確認。荷物は絶対に預けず、カバンは前に。", "zh": "确认警察的正式制服和所属单位。行李绝不要交给别人，包放在身前。", "th": "ตรวจสอบว่าตำรวจใส่เครื่องแบบจริงและสังกัดไหน อย่าให้ใครถือกระเป๋าเด็ดขาด และเก็บกระเป๋าไว้ด้านหน้า", "vi": "Kiểm tra cảnh sát có đồng phục và giấy tờ đúng không. Tuyệt đối không giao hành lý cho người lạ, giữ túi phía trước.", "es": "Comprueba que la policía lleve uniforme y placa. Nunca entregues el equipaje y lleva el bolso delante."}}, {"id": "rome-colosseum", "cc": "IT", "lat": 41.8902, "lon": 12.4922, "r": 1.5, "base": 38, "n": {"ko": "로마 콜로세움", "en": "Rome Colosseum", "ja": "ローマ コロッセオ", "zh": "罗马斗兽场", "th": "โรม โคลอสเซียม", "vi": "Rome Đấu trường Colosseum", "es": "Roma Coliseo"}, "scam": {"ko": "검투사·로마 병사 코스튬과 사진을 찍은 뒤 고액을 요구, ‘무료’ 투어·줄서기 티켓으로 바가지를 씌웁니다.", "en": "Gladiator and Roman soldier cosplayers demand high fees after a photo, and “free” tour or skip-the-line ticket hustlers overcharge.", "ja": "剣闘士・ローマ兵のコスチュームと写真を撮った後に高額請求、「無料」ツアー・列スキップ券でのぼったくり。", "zh": "和角斗士·罗马士兵装扮的人拍照后被要高额费用，“免费”旅游·免排队票也来宰客。", "th": "ถ่ายรูปกับคนแต่งชุดกลาดิเอเตอร์หรือทหารโรมันแล้วเรียกเงินแพง ทัวร์ “ฟรี” หรือตั๋วข้ามคิวก็นายหน้ากินเกิน", "vi": "Chụp ảnh với người mặc trang phục đấu sĩ, lính La Mã rồi bị đòi phí cao; tour “miễn phí”, vé không xếp hàng cũng bị đội giá.", "es": "Gladiadores y soldados romanos te cobran caro tras la foto, y los “tours gratis” o entradas sin cola aplican sobrecargos."}, "fix": {"ko": "사진 전에 요금을 꼭 확인하고, 입장권은 공식 사이트·매표소에서만 사세요.", "en": "Confirm the price before any photo and buy tickets only from the official site or ticket office.", "ja": "写真の前に料金を確認し、入場券は公式サイトか窓口だけから買いましょう。", "zh": "拍照前先确认价格，门票只在官网或售票处买。", "th": "ถามราคาก่อนถ่ายรูปทุกครั้ง และซื้อตั๋วจากเว็บทางการหรือช่องขายตั๋วเท่านั้น", "vi": "Hỏi giá trước khi chụp ảnh và chỉ mua vé ở trang chính thức hoặc quầy bán vé.", "es": "Confirma el precio antes de cualquier foto y compra entradas solo en la web o taquilla oficiales."}}, {"id": "tokyo-shinjuku", "cc": "JP", "lat": 35.6938, "lon": 139.7034, "r": 3, "base": 29, "n": {"ko": "도쿄 신주쿠", "en": "Tokyo Shinjuku", "ja": "東京 新宿", "zh": "东京新宿", "th": "โตเกียว ชินจูกุ", "vi": "Tokyo Shinjuku", "es": "Tokio Shinjuku"}, "scam": {"ko": "길에서 ‘우리 바 한잔’ 권하는 카부쿠초·호스트바·사설 술집에서 가격표 없는 과다 요금, 사진 금지 함정.", "en": "Street touts inviting you for “a drink at our bar” in Kabukicho, host bars and private bars with no prices and inflated bills, plus “no photo” traps.", "ja": "路上で「うちの店で一杯」と誘う歌舞伎町・ホストバー・無許可の飲み屋の値段なし高額請求、撮影禁止の罠。", "zh": "在街上拉客“来我们店喝一杯”的歌舞伎町·男公关店·私设酒吧价格不明还乱收费，还有“禁止拍照”的陷阱。", "th": "หนุ่มหล่อหรือคน店家ที่ชักชวน “ไปดื่มที่ร้านเราซิ” ในคาบุกิโจ เฮาส์ตบาร์ ร้านเหล้าจัดตั้งราคาแพงไม่มีป้าย และกับดักห้ามถ่ายรูป", "vi": "Người mời chào “ghé quán tôi một ly” ở Kabukicho, quán host bar, quán nhậu không niêm yết giá và bẫy “cấm chụp hình”.", "es": "Señuelos callejeros de “una copa en nuestro bar” en Kabukicho, host bars y bares privados sin precios con facturas infladas, y trampas de “no fotos”."}, "fix": {"ko": "길에서 부르는 유인은 무시하고, 가격표가 보이는 곳만 들어가세요. 입구 안내판의 요금을 확인하세요.", "en": "Ignore street invitations and enter only places with visible prices; read the fee board at the entrance.", "ja": "路上の誘いは無視し、値段表が見える店だけに。入口の案内板の料金を確認しましょう。", "zh": "无视街上的拉客，只进有价格表的店，看清入口告示板上的收费。", "th": "อย่าสนใจคนที่มาชักชวนข้างถนน เข้าร้านที่มีป้ายราคาแสดงชัดเจน และอ่านป้ายค่าใช้จ่ายหน้าประตู", "vi": "Bỏ qua lời mời ngoài đường, chỉ vào nơi có bảng giá rõ ràng; đọc bảng phí ở cửa ra vào.", "es": "Ignora las invitaciones callejeras y entra solo donde veas los precios; lee el tablón de tarifas en la entrada."}}, {"id": "tokyo-shibuya", "cc": "JP", "lat": 35.6595, "lon": 139.7005, "r": 2.5, "base": 26, "n": {"ko": "도쿄 시부야", "en": "Tokyo Shibuya", "ja": "東京 渋谷", "zh": "东京涩谷", "th": "โตเกียว ชิบูย่า", "vi": "Tokyo Shibuya", "es": "Tokio Shibuya"}, "scam": {"ko": "‘무료 선물’ 응대에 유인해 가입·결제를 유도, 환전소가 높은 수수료를 숨기고, 사람 많은 개찰구에서 소매치기를 노립니다.", "en": "“Free gift” stands luring you into sign-ups or payments, exchange kiosks hiding high fees, and pickpockets at crowded ticket gates.", "ja": "「無料プレゼント」で誘って登録・決済させ、両替所が高い手数料を隠し、混雑した改札でのスリ。", "zh": "“免费礼物”摊位诱导注册·付款，换钱所隐瞒高额手续费，拥挤闸机口有扒手。", "th": "แผง “ของขวัญฟรี” หลอกให้สมัครหรือจ่ายเงิน ร้านแลกเงินที่ซ่อนค่าธรรมเนียมสูง และล้วงกระเป๋าตรงประตูตรวจตั๋วที่คนเยอะ", "vi": "Booth “quà tặng miễn phí” dụ đăng ký hoặc thanh toán; quầy đổi tiền giấu phí cao; móc túi ở cổng soát vé đông người.", "es": "Puestos de “regalo gratis” que te llevan a registrarte o pagar, casas de cambio que esconden comisiones altas y carteristas en los tornos llenos."}, "fix": {"ko": "‘무료’라며 붙잡는 응대는 거절하고, 환전은 공항·은행에서. 가방은 몸 앞쪽에 두세요.", "en": "Decline anyone grabbing you with “free” offers, exchange money at airports or banks, and keep bags in front.", "ja": "「無料」と引き止める勧誘は断り、両替は空港・銀行で。カバンは前に。", "zh": "拒绝以“免费”为由拉人的推销，换钱去机场或银行，包放在身前。", "th": "ปฏิเสธคนที่รั้งตัวด้วยข้อเสนอ “ฟรี” แลกเงินที่สนามบินหรือธนาคาร และเก็บกระเป๋าไว้ด้านหน้า", "vi": "Từ chối người chèo kéo bằng lời “miễn phí”, đổi tiền ở sân bay hoặc ngân hàng, giữ túi phía trước.", "es": "Rechaza a quien te retenga con ofertas “gratis”, cambia dinero en aeropuertos o bancos y lleva la mochila delante."}}, {"id": "osaka-dotonbori", "cc": "JP", "lat": 34.6687, "lon": 135.5013, "r": 2.5, "base": 34, "n": {"ko": "오사카 도톤보리", "en": "Osaka Dotonbori", "ja": "大阪 道頓堀", "zh": "大阪道顿堀", "th": "โอซาก้า โดทงโบริ", "vi": "Osaka Dotonbori", "es": "Osaka Dotonbori"}, "scam": {"ko": "호객하는 클럽·술집에서 ‘1인 1음료’·서비스 요금을 나중에 추가해 고액 청구, 가격 없는 노점.", "en": "Touted clubs and bars add “one drink minimum” and service charges later, and street stalls without posted prices.", "ja": "客引きのクラブ・飲み屋で後から「1人1ドリンク」・サービス料を加えて高額請求、値段のない屋台。", "zh": "拉客的俱乐部·酒吧事后加收“每人一杯”·服务费，还有没标价的摊位。", "th": "คลับหรือร้านเหล้าที่มาชักชวนเพิ่มค่า “1 คน 1 เครื่องดื่ม” และค่าบริการทีหลังจนแพง และแผงลอยที่ไม่ติดราคา", "vi": "Club, quán bar chèo kéo thêm phí “mỗi người 1 ly” và phí dịch vụ sau đó; hàng rong không ghi giá.", "es": "Clubes y bares que atraen y luego añaden “consumición mínima” y cargos de servicio, y puestos sin precios."}, "fix": {"ko": "호객은 무시하고, 가격·세금·서비스 요금이 적힌 가게만 이용하세요.", "en": "Ignore touts and use only places that show prices, tax and service charges.", "ja": "客引きは無視し、価格・税・サービス料が書かれた店だけを利用しましょう。", "zh": "无视拉客，只去写明价格、税费和服务费的店。", "th": "อย่าสนใจคนชักชวน เลือกร้านที่มีป้ายราคา ภาษี และค่าบริการชัดเจน", "vi": "Bỏ qua người chèo kéo, chỉ dùng nơi có ghi rõ giá, thuế và phí dịch vụ.", "es": "Ignora a los captadores y usa solo locales que muestren precios, impuestos y cargo por servicio."}}, {"id": "hanoi-hoankiem", "cc": "VN", "lat": 21.0287, "lon": 105.8523, "r": 3, "base": 39, "n": {"ko": "하노이 호안끼엠", "en": "Hanoi Hoan Kiem", "ja": "ハノイ ホアンキエム", "zh": "河内还剑湖", "th": "ฮานอย หอคีม", "vi": "Hà Nội Hồ Hoàn Kiếm", "es": "Hanói Hoan Kiem"}, "scam": {"ko": "택시가 미터기를 켜지 않고 흥정 요금을 부르고, 가격 없는 노점·맥주집이 ‘스티커 가격’으로 과다 청구합니다.", "en": "Taxis refuse the meter and demand flat fares, and stalls or beer bars without prices charge “sticker prices” far above normal.", "ja": "タクシーがメーターを使わず交渉料金を吹っかけ、値段のない屋台・ビアガーデンが「ステッカー価格」で高額請求します。", "zh": "出租车不开计价器直接要价，没标价的摊贩·啤酒屋按“贴纸价”多收费。", "th": "แท็กซี่ไม่เปิดมิเตอร์และเรียกเหมาราคาสูง แผงลอยหรือร้านเบียร์ที่ไม่มีป้ายราคาคิด “ราคาสติกเกอร์” แพงเกินจริง", "vi": "Taxi không bật đồng hồ mà hét giá; hàng rong, quán bia không niêm yết tính “giá dán” cao ngất.", "es": "Taxis que no ponen el taxímetro y piden tarifas fijas, y puestos o bares sin precios que cobran “precios de pegatina” muy por encima."}, "fix": {"ko": "Grab 앱이나 미터기를 켜 달라고 요청하고, 주문 전에 가격을 확인하세요. 메뉴판 사진을 남기면 좋아요.", "en": "Use Grab or ask for the meter, and confirm prices before ordering. A photo of the menu helps.", "ja": "Grabアプリかメーターを頼み、注文前に値段を確認。メニューの写真を残すと安心です。", "zh": "用 Grab 软件或要求打表，点单前先确认价格，拍下菜单更好。", "th": "ใช้ Grab หรือขอให้เปิดมิเตอร์ และถามราคาก่อนสั่ง ถ่ายรูปเมนูไว้ด้วยจะดี", "vi": "Dùng Grab hoặc yêu cầu bật đồng hồ, xác nhận giá trước khi gọi. Chụp ảnh thực đơn để lưu.", "es": "Usa Grab o pide taxímetro y confirma los precios antes de pedir. Conviene fotografiar la carta."}}, {"id": "hcmc-benthanh", "cc": "VN", "lat": 10.7725, "lon": 106.698, "r": 3, "base": 35, "n": {"ko": "호치민 벤탄시장", "en": "Ho Chi Minh Ben Thanh Market", "ja": "ホーチミン ベンタイン市場", "zh": "胡志明槟城市场", "th": "โฮจิมินห์ ตลาดเบ๋นถั่ญ", "vi": "TP.HCM Chợ Bến Thành", "es": "Ciudad Ho Chi Minh Mercado Ben Thanh"}, "scam": {"ko": "시장·노점 첫 가격이 2~3배, ‘잔돈 없다’며 거스름돈을 덜 주고, 가짜 택시가 요금을 바가지로 부릅니다.", "en": "First prices at markets and stalls are 2–3 times higher, “no change” short-changes you, and fake taxis overcharge.", "ja": "市場・露店の最初の値段は2〜3倍、「お釣りがない」とごまかされ、偽タクシーのぼったくりも。", "zh": "市场·摊位开价就是两三倍，以“没零钱”少找钱，假出租车也会宰客。", "th": "ราคาแรกในตลาดและแผงลอยสูงเกิน 2-3 เท่า อ้าง “ไม่มีเงินทอน” แล้วทอนขาด และแท็กซี่ปลอมเรียกแพง", "vi": "Giá ban đầu ở chợ, hàng rong cao gấp 2–3 lần, viện cớ “không có tiền lẻ” để thối thiếu, taxi giả hét giá.", "es": "El primer precio en mercados y puestos es 2–3 veces mayor, dicen “no hay cambio” para devolverte menos y los taxis falsos cobran de más."}, "fix": {"ko": "흥정은 필수, 받은 잔돈은 그 자리에서 세고, 택시는 Grab·정식 회사(Mai Linh·Vinasun)를 이용하세요.", "en": "Bargain every time, count your change on the spot, and take Grab or licensed taxis like Mai Linh or Vinasun.", "ja": "値切りは必須、お釣りはその場で数え、タクシーはGrabか正規会社（Mai Linh・Vinasun）を。", "zh": "一定要砍价，找零当场数清，打车用 Grab 或正规公司（Mai Linh·Vinasun）。", "th": "ต้องต่อราคา นับเงินทอนทันทีที่ได้รับ และใช้ Grab หรือแท็กซี่บริษัทจริง (Mai Linh·Vinasun)", "vi": "Mặc cả là bắt buộc, đếm tiền thừa ngay tại chỗ, đi taxi Grab hoặc hãng chính thức (Mai Linh, Vinasun).", "es": "Regatea siempre, cuenta el cambio en el sitio y toma Grab o taxis de compañías legales (Mai Linh, Vinasun)."}}, {"id": "bali-kuta", "cc": "ID", "lat": -8.718, "lon": 115.168, "r": 6, "base": 42, "n": {"ko": "발리 꾸따", "en": "Bali Kuta", "ja": "バリ クタ", "zh": "巴厘岛库塔", "th": "บาหลี กูตา", "vi": "Bali Kuta", "es": "Bali Kuta"}, "scam": {"ko": "‘고환율’ 환전소가 수수료를 숨기거나 돈을 세다 일부를 훔치고, 스쿠터 대여 후 흠집 배상을 과다하게 요구합니다.", "en": "“High rate” exchange kiosks hide fees or skim notes while counting, and scooter rentals demand inflated damage payments.", "ja": "「高レート」両替所が手数料を隠したり数えるふりして抜き取り、スクーター返却後の傷で高額賠償を請求します。", "zh": "“高汇率”换钱所隐瞒手续费或数钱时抽走几张，摩托车租赁后借口划痕要高额赔偿。", "th": "ร้านแลกเงิน “เรตสูง” ซ่อนค่าธรรมเนียมหรือแอบดึงธนบัตรตอนนับ และร้านเช่าสกู๊ตเตอร์เรียกค่าเสียหายรอยขีดข่วนแพงเกินจริง", "vi": "Quầy đổi tiền “tỷ giá cao” giấu phí hoặc rút bớt tiền khi đếm, thuê xe máy rồi đòi bồi thường trầy xước cao.", "es": "Cambios de “tipo alto” que esconden comisiones o escamotean billetes al contar, y alquileres de scooter con recargos exagerados por rayones."}, "fix": {"ko": "정식 환전소에서 직접 두 번 세고, 대여 전 스쿠터를 사진·영상으로 남기세요.", "en": "Use licensed exchange offices and count the money twice yourself; film the scooter before renting it.", "ja": "正規の両替所で自分で二度数え、レンタル前にスクーターを写真・動画で残しましょう。", "zh": "在正规换钱所自己数两遍，租车前给摩托车拍照·录像。", "th": "แลกเงินที่ร้านถูกกฎหมายแล้วนับเองสองรอบ และถ่ายรูป·วิดีโอสกู๊ตเตอร์ก่อนเช่า", "vi": "Đổi tiền ở quầy chính thức và tự đếm hai lần; quay phim, chụp ảnh xe trước khi thuê.", "es": "Cambia en oficinas legales y cuenta el dinero dos veces; graba y fotografía el scooter antes de alquilarlo."}}, {"id": "prague-oldtown", "cc": "CZ", "lat": 50.0875, "lon": 14.4213, "r": 3, "base": 37, "n": {"ko": "프라하 구시가", "en": "Prague Old Town", "ja": "プラハ 旧市街", "zh": "布拉格老城", "th": "ปราก เมืองเก่า", "vi": "Praha Phố cổ", "es": "Praga Ciudad Vieja"}, "scam": {"ko": "‘0% 수수료’ 환전소가 낮은 환율로 손해를 보게 하고, 택시 바가지, 광장 ‘무료’ 공연 후 음료비를 강매합니다.", "en": "“0% commission” exchanges give poor rates, taxis overcharge, and “free” square performances end with forced drink bills.", "ja": "「手数料0%」両替所の低いレート、タクシーのぼったくり、広場の「無料」公演後の飲み物強制購入。", "zh": "“0手续费”换钱所用低汇率让你吃亏，出租车宰客，广场“免费”表演后强收饮料费。", "th": "ร้านแลกเงิน “ไม่มีค่าธรรมเนียม” ให้เรตต่ำ แท็กซี่คิดแพง และการแสดง “ฟรี” กลางจัตุรัสที่บังคับขายเครื่องดื่มหลังโชว์", "vi": "Quầy đổi “0% phí” cho tỷ giá thấp, taxi hét giá, biểu diễn “miễn phí” ở quảng trường rồi ép trả tiền đồ uống.", "es": "Cambios “sin comisión” con tipo bajo, taxis que cobran de más y espectáculos “gratis” en la plaza que acaban con consumiciones obligadas."}, "fix": {"ko": "환전 전에 ‘받는 금액’을 확인하고, 택시는 Bolt·Uber를 쓰며, 공연은 무료라도 음료 가격을 먼저 물으세요.", "en": "Check the amount you will receive before exchanging, use Bolt or Uber, and ask the drink price before any “free” show.", "ja": "両替前に「受け取る金額」を確認し、タクシーはBolt・Uberを。公演は無料でも飲み物の値段を先に聞きましょう。", "zh": "换钱前确认“拿到多少钱”，打车用 Bolt·Uber，看“免费”表演也先问饮料价格。", "th": "ถามจำนวนเงินที่จะได้รับก่อนแลก ใช้ Bolt หรือ Uber และถามราคาเครื่องดื่มก่อนดูการแสดง “ฟรี”", "vi": "Hỏi số tiền sẽ nhận trước khi đổi, dùng Bolt hoặc Uber, và hỏi giá đồ uống trước buổi diễn “miễn phí”.", "es": "Comprueba cuánto vas a recibir antes de cambiar, usa Bolt o Uber y pregunta el precio de la bebida antes de un espectáculo “gratis”."}}, {"id": "london-westminster", "cc": "GB", "lat": 51.5007, "lon": -0.1246, "r": 2.5, "base": 32, "n": {"ko": "런던 웨스트민스터·빅벤", "en": "London Westminster · Big Ben", "ja": "ロンドン ウェストミンスター・ビッグベン", "zh": "伦敦威斯敏斯特·大本钟", "th": "ลอนดอน เวสต์มินสเตอร์·บิ๊กเบน", "vi": "London Westminster · Big Ben", "es": "Londres Westminster · Big Ben"}, "scam": {"ko": "관광지·지하철 소매치기, 가짜 ‘왕실 티켓’ 재판매, ‘무료’ 명소 투어라며 바가지를 씌웁니다.", "en": "Pickpockets at sights and on the Tube, fake “royal” ticket resales, and “free” sightseeing tours that overcharge.", "ja": "観光地・地下鉄でのスリ、偽の「王室チケット」転売、「無料」観光ツアーのぼったくり。", "zh": "景点·地铁扒手，假“王室门票”倒卖，“免费”景点游也来宰客。", "th": "ล้วงกระเป๋าที่แหล่งท่องเที่ยวและรถไฟใต้ดิน ตั๋ว “หลวง” ปลอมที่ขายต่อ และทัวร์ “ฟรี” ที่คิดแพงเกิน", "vi": "Móc túi ở điểm tham quan và tàu điện ngầm, bán lại vé “hoàng gia” giả, tour “miễn phí” thu phí cao.", "es": "Carteristas en monumentos y en el metro, reventa de falsas entradas “reales” y tours “gratis” con sobrecargo."}, "fix": {"ko": "티켓은 공식 사이트에서만 사고, 지하철은 콘택트리스 카드·Oyster를 쓰며, 가방은 몸 앞에 두세요.", "en": "Buy tickets only on official sites, use contactless or Oyster on the Tube, and keep bags in front.", "ja": "チケットは公式サイトだけで買い、地下鉄はコンタクトレスカード・Oysterを使い、カバンは前に。", "zh": "门票只在官网买，地铁用感应卡·Oyster，包放在身前。", "th": "ซื้อตั๋วจากเว็บทางการเท่านั้น ใช้บัตรแตะจ่ายหรือ Oyster บนรถไฟใต้ดิน และเก็บกระเป๋าไว้ด้านหน้า", "vi": "Chỉ mua vé trên trang chính thức, đi tàu điện bằng thẻ chạm hoặc Oyster, giữ túi phía trước.", "es": "Compra entradas solo en webs oficiales, usa tarjeta contactless u Oyster en el metro y lleva la mochila delante."}}, {"id": "nyc-timessquare", "cc": "US", "lat": 40.758, "lon": -73.9855, "r": 2, "base": 49, "n": {"ko": "뉴욕 타임스퀘어", "en": "New York Times Square", "ja": "ニューヨーク タイムズスクエア", "zh": "纽约时代广场", "th": "นิวยอร์ก ไทม์สแควร์", "vi": "New York Quảng trường Times", "es": "Nueva York Times Square"}, "scam": {"ko": "코스튬 캐릭터·CD·사인 강매로 사진 후 돈을 요구, ‘무료 스탠드업 쇼’ 입장료 요구, 가짜 브로드웨이 티켓 판매.", "en": "Costumed characters, CDs and autographs push for money after photos, “free stand-up shows” demand cover charges, and fake Broadway tickets are sold.", "ja": "着ぐるみ・CD・サイン強要で写真後に金を要求、「無料スタンダップ」の入場料要求、偽ブロードウェイチケット。", "zh": "扮装角色·CD·签名强行推销后要钱，“免费脱口秀”要入场费，还有卖假百老汇票的。", "th": "คนแต่งคอสตูม ขายซีดี ลายเซ็น เรียกเงินหลังถ่ายรูป “โชว์สแตนด์อัปฟรี” เรียกค่าเข้า และขายตั๋วบรอดเวย์ปลอม", "vi": "Người mặc trang phục, bán CD, xin chữ ký đòi tiền sau khi chụp ảnh; “show miễn phí” đòi vé vào; bán vé Broadway giả.", "es": "Personajes disfrazados, CD y autógrafos que exigen dinero tras la foto, “shows de comedia gratis” que piden entrada y entradas falsas de Broadway."}, "fix": {"ko": "사진은 찍기 전에 요금을 확인하고, 호객은 무시하며, 티켓은 TKTS·극장 공식 창구에서 사세요.", "en": "Confirm fees before photos, ignore touts and buy tickets at TKTS or the official theatre box office.", "ja": "写真は撮る前に料金を確認、客引きは無視し、チケットはTKTSか劇場の公式窓口で。", "zh": "拍照前先问价，无视拉客，门票在 TKTS 或剧院官方窗口买。", "th": "ถามค่าใช้จ่ายก่อนถ่ายรูป อย่าสนใจคนชักชวน และซื้อตั๋วที่ TKTS หรือช่องขายตั๋วโรงละครทางการ", "vi": "Hỏi phí trước khi chụp ảnh, bỏ qua người chèo kéo và mua vé tại TKTS hoặc quầy chính thức của nhà hát.", "es": "Confirma el precio antes de las fotos, ignora a los captadores y compra entradas en TKTS o en la taquilla oficial del teatro."}}, {"id": "barcelona-ramblas", "cc": "ES", "lat": 41.381, "lon": 2.173, "r": 2.5, "base": 46, "n": {"ko": "바르셀로나 람블라스", "en": "Barcelona Las Ramblas", "ja": "バルセロナ ランブラス通り", "zh": "巴塞罗那兰布拉大道", "th": "บาร์เซโลนา ลา รัมบลา", "vi": "Barcelona La Rambla", "es": "Barcelona Las Ramblas"}, "scam": {"ko": "람블라스·지하철 소매치기 다발, 테라스 메뉴판의 ‘외부 좌석 추가금’, 가짜 플라멩코 티켓 호객.", "en": "Frequent pickpockets on Las Ramblas and the metro, terrace menus with “outside seating surcharges”, and touts for fake flamenco tickets.", "ja": "ランブラス通り・地下鉄でのスリ多発、テラス席の「外席追加料金」、偽フラメンコチケットの客引き。", "zh": "兰布拉大道·地铁扒手多发，露天座位菜单上的“外座附加费”，还有推销假弗拉明戈票的。", "th": "ล้วงกระเป๋าเยอะบนถนนลา รัมบลาและรถไฟใต้ดิน เมนูระเบียงมี “ค่าโต๊ะด้านนอก” เพิ่ม และคนชักชวนขายตั๋วฟลาเมนโก้ปลอม", "vi": "Móc túi nhiều trên La Rambla và tàu điện ngầm, thực đơn ban công có “phụ phí ngồi ngoài trời”, chèo kéo bán vé flamenco giả.", "es": "Carteristas frecuentes en Las Ramblas y el metro, menús de terraza con “suplemento por exterior” y captadores de entradas falsas de flamenco."}, "fix": {"ko": "가방은 몸 앞에 메고, 앉기 전에 메뉴판 가격을 확인하고, 공연 티켓은 공식 창구에서만 사세요.", "en": "Wear bags in front, check the menu prices before sitting, and buy show tickets only at official desks.", "ja": "カバンは前に、座る前にメニューの値段を確認し、公演チケットは公式窓口だけで。", "zh": "包背在身前，坐下前看清菜单价格，演出票只在官方窗口买。", "th": "สะพายกระเป๋าไว้ด้านหน้า ดูราคาเมนูก่อนนั่ง และซื้อตั๋วการแสดงที่ช่องทางการเท่านั้น", "vi": "Đeo túi phía trước, xem giá thực đơn trước khi ngồi, chỉ mua vé biểu diễn ở quầy chính thức.", "es": "Lleva las mochilas delante, mira los precios de la carta antes de sentarte y compra entradas solo en taquillas oficiales."}}, {"id": "istanbul-sultanahmet", "cc": "TR", "lat": 41.0058, "lon": 28.9768, "r": 2.5, "base": 40, "n": {"ko": "이스탄불 술탄아흐메트", "en": "Istanbul Sultanahmet", "ja": "イスタンブール スルタンアフメット", "zh": "伊斯坦布尔苏丹艾哈迈德", "th": "อิสตันบูล สุลต่านอาห์เมต", "vi": "Istanbul Sultanahmet", "es": "Estambul Sultanahmet"}, "scam": {"ko": "구두닦이·‘무료 차 한잔’으로 양탄자 가게에 데려가 고액을 요구, 택시가 미터기를 거부하고 바가지를 씌웁니다.", "en": "Shoe-shine and “free tea” invitations lead to carpet shops demanding high prices, and taxis refuse the meter and overcharge.", "ja": "靴磨き・「無料のお茶」で絨毯店へ連れて行き高額請求、タクシーがメーターを拒否してぼったくり。", "zh": "擦鞋、“免费喝茶”把人带进地毯店后要高额费用，出租车拒打表还宰客。", "th": "คนขัดรองเท้าและข้อเสนอ “ชาฟรี” พาไปร้านพรมแล้วเรียกเงินแพง แท็กซี่ไม่ยอมเปิดมิเตอร์และคิดเกิน", "vi": "Đánh giày, mời “trà miễn phí” dẫn đến tiệm thảm đòi giá cao; taxi không chịu bật đồng hồ và hét giá.", "es": "Limpia-botas e invitaciones a “un té gratis” que llevan a tiendas de alfombras con precios altos, y taxis que no ponen el taxímetro."}, "fix": {"ko": "구두닦이·차 권유는 정중히 거절하고, 가격을 먼저 확인하세요. 택시는 BiTaksi·Uber를 이용하세요.", "en": "Politely decline shoe-shines and tea offers and confirm prices first. Use BiTaksi or Uber for taxis.", "ja": "靴磨き・お茶の勧誘は丁寧に断り、値段を先に確認。タクシーはBiTaksi・Uberを。", "zh": "礼貌拒绝擦鞋·喝茶的邀请，先确认价格。打车用 BiTaksi·Uber。", "th": "ปฏิเสธคนขัดรองเท้าและข้อเสนอชาอย่างสุภาพ ตรวจราคาก่อน และใช้ BiTaksi หรือ Uber กับแท็กซี่", "vi": "Từ chối lịch sự lời mời đánh giày, uống trà; hỏi giá trước. Đi taxi bằng BiTaksi hoặc Uber.", "es": "Rechaza con educación limpiabotas e invitaciones a té y confirma los precios primero. Usa BiTaksi o Uber."}}, {"id": "cairo-giza", "cc": "EG", "lat": 29.9792, "lon": 31.1342, "r": 4, "base": 45, "n": {"ko": "카이로 피라미드", "en": "Cairo Giza Pyramids", "ja": "カイロ ギザのピラミッド", "zh": "开罗吉萨金字塔", "th": "ไคโร ปิรามิดกีซา", "vi": "Cairo Kim tự tháp Giza", "es": "El Cairo Pirámides de Giza"}, "scam": {"ko": "‘무료 낙타·마차’라며 태운 뒤 목적지를 바꾸고 추가 요금을 요구, ‘가이드가 필요하다’는 사기, 가짜 입장권 판매.", "en": "“Free camel and carriage” rides that change destination and demand extra fees, “you need a guide” scams and fake tickets.", "ja": "「無料のラクダ・馬車」と言って乗せ、行き先を変えて追加料金を要求。「ガイドが必要」詐欺や偽チケット販売も。", "zh": "说“免费骆驼·马车”让你上去后改目的地再要加价，“需要导游”的骗局，还有卖假门票的。", "th": "อ้าง “อูฐ·รถม้าฟรี” พาขึ้นแล้วเปลี่ยนปลายทางและเรียกเงินเพิ่ม หลอกว่า “ต้องมีไกด์” และขายตั๋วเข้าปลอม", "vi": "“Lạc đà, xe ngựa miễn phí” rồi đổi điểm đến và đòi thêm tiền; lừa “cần hướng dẫn viên”; bán vé giả.", "es": "Paseos “gratis” en camello y carro que cambian de destino y piden más, la estafa de “necesitas un guía” y entradas falsas."}, "fix": {"ko": "입장권은 정식 매표소에서만, 낙타·마차는 요금을 먼저 흥정하세요. 필요 없으면 ‘La, shukran(아니요, 감사합니다)’이라고 말하세요.", "en": "Buy tickets only at the official ticket office and agree on camel or carriage fares first. If you do not want it, say “La, shukran (no, thank you)”.", "ja": "入場券は公式窓口だけで、ラクダ・馬車は先に料金を交渉。いらなければ「La, shukran（いいえ、結構です）」と。", "zh": "门票只在正规售票处买，骆驼·马车先谈好价钱。不需要就说“La, shukran（不了，谢谢）”。", "th": "ซื้อตั๋วที่ช่องขายทางการเท่านั้น และต่อราคาอูฐหรือรถม้าก่อน ถ้าไม่ใช้พูดว่า “La, shukran (ไม่ ขอบคุณ)”", "vi": "Chỉ mua vé tại quầy chính thức, thỏa thuận giá lạc đà, xe ngựa trước. Không cần thì nói “La, shukran (không, cảm ơn)”.", "es": "Compra entradas solo en la taquilla oficial y acuerda antes el precio de camellos o carruajes. Si no lo quieres, di “La, shukran (no, gracias)”."}}, {"id": "kl-bukitbintang", "cc": "MY", "lat": 3.1466, "lon": 101.7106, "r": 3, "base": 27, "n": {"ko": "쿠알라룸푸르 부킷빈탕", "en": "Kuala Lumpur Bukit Bintang", "ja": "クアラルンプール ブキッビンタン", "zh": "吉隆坡武吉免登", "th": "กัวลาลัมเปอร์ บูกิตบินตัง", "vi": "Kuala Lumpur Bukit Bintang", "es": "Kuala Lumpur Bukit Bintang"}, "scam": {"ko": "택시가 미터기를 거부하고 흥정 요금을 부르며, 마사지·클럽 ‘무료 체험’ 유인 후 가격을 폭등시킵니다.", "en": "Taxis refuse the meter and quote flat fares, and massage or club “free trial” offers turn into huge bills.", "ja": "タクシーがメーターを拒否して交渉料金を吹っかけ、マッサージ・クラブの「無料体験」後に料金を吊り上げます。", "zh": "出租车拒打表直接要价，按摩·俱乐部的“免费体验”后又把价格抬得离谱。", "th": "แท็กซี่ไม่เปิดมิเตอร์และเรียกเหมาราคาสูง ข้อเสนอ “ทดลองฟรี” ของร้านนวดหรือคลับกลายเป็นบิลแพงลิ่ว", "vi": "Taxi không chịu bật đồng hồ và hét giá; “dùng thử miễn phí” ở tiệm massage hay club biến thành hóa đơn cao ngất.", "es": "Taxis que no ponen el taxímetro y piden tarifas fijas, y “pruebas gratis” de masajes o clubes que acaban en facturas enormes."}, "fix": {"ko": "Grab·AirAsia Ride를 쓰고, 가격을 먼저 확인하며, 가격 없는 유인은 거절하세요.", "en": "Use Grab or AirAsia Ride, confirm the price first and decline invitations with no listed price.", "ja": "Grab・AirAsia Rideを使い、値段を先に確認し、価格表示のない誘いは断りましょう。", "zh": "用 Grab·AirAsia Ride，先确认价格，拒绝没标价的邀请。", "th": "ใช้ Grab หรือ AirAsia Ride ตรวจราคาก่อน และปฏิเสธข้อเสนอที่ไม่มีป้ายราคา", "vi": "Dùng Grab hoặc AirAsia Ride, hỏi giá trước và từ chối lời mời không có giá niêm yết.", "es": "Usa Grab o AirAsia Ride, confirma el precio antes y rechaza invitaciones sin precio anunciado."}}, {"id": "taipei-ximending", "cc": "TW", "lat": 25.042, "lon": 121.5075, "r": 2.5, "base": 22, "n": {"ko": "타이베이 시먼딩", "en": "Taipei Ximending", "ja": "台北 西門町", "zh": "台北西门町", "th": "ไทเป ซีเหมินติง", "vi": "Đài Bắc Ximending", "es": "Taipéi Ximending"}, "scam": {"ko": "노점 ‘무료 선물’ 유인 후 강매, 택시 미터기 거부, ‘사진 찍어 줄게’ 하며 소지품을 노립니다.", "en": "Street stalls lure with “free gifts” then pressure sales, taxis refuse the meter, and “let me take your photo” offers target belongings.", "ja": "屋台の「無料プレゼント」に誘って強引に売りつけ、タクシーがメーターを拒否、「写真を撮ってあげる」と持ち物を狙います。", "zh": "摊位用“免费礼物”引人后强卖，出租车拒打表，“帮你拍照”的人还会盯上你的物品。", "th": "แผงลอยหลอกด้วย “ของขวัญฟรี” แล้วขายยัดเยียด แท็กซี่ไม่เปิดมิเตอร์ และคนที่อ้าง “ถ่ายรูปให้” ก็มองทรัพย์สินของคุณ", "vi": "Hàng rong dụ bằng “quà miễn phí” rồi ép mua, taxi không chịu bật đồng hồ, kẻ “chụp ảnh giúp” nhắm đồ đạc của bạn.", "es": "Puestos que atraen con “regalos gratis” y presionan para vender, taxis que no ponen el taxímetro y “te hago la foto” con la vista puesta en tus cosas."}, "fix": {"ko": "노점 유인은 무시하고, 택시는 미터기를 켜 달라고 요청하세요. 가방은 몸 앞에 두세요.", "en": "Ignore stall invitations, ask the taxi driver to use the meter, and keep bags in front.", "ja": "屋台の誘いは無視し、タクシーにはメーターを頼み、カバンは前に。", "zh": "无视摊位拉客，要求出租车打表，包放在身前。", "th": "อย่าสนใจคนชักชวนจากแผงลอย ขอให้แท็กซี่เปิดมิเตอร์ และเก็บกระเป๋าไว้ด้านหน้า", "vi": "Bỏ qua lời chèo kéo của hàng rong, yêu cầu taxi bật đồng hồ và giữ túi phía trước.", "es": "Ignora a los puestos, pide al taxista que ponga el taxímetro y lleva la mochila delante."}}, {"id": "madrid-sol", "cc": "ES", "lat": 40.4169, "lon": -3.7035, "r": 2, "base": 30, "n": {"ko": "마드리드 푸에르타 델 솔", "en": "Madrid Puerta del Sol", "ja": "マドリード プエルタ・デル・ソル", "zh": "马德里太阳门", "th": "มาดริด ปูเอร์ตา เดล โซล", "vi": "Madrid Puerta del Sol", "es": "Madrid Puerta del Sol"}, "scam": {"ko": "소매치기 다발, ‘무료 플라멩코’ 유인 후 음료·입장료를 과다 청구, 테라스의 숨은 추가 요금.", "en": "Frequent pickpockets, “free flamenco” lures that overcharge for drinks or entry, and hidden terrace surcharges.", "ja": "スリ多発、「無料フラメンコ」に誘って飲み物・入場料を高額請求、テラス席の隠れた追加料金。", "zh": "扒手多发，“免费弗拉明戈”引人后对饮料·门票乱收费，露天座位还有隐藏附加费。", "th": "ล้วงกระเป๋าเยอะ ข้อเสนอ “ฟลาเมนโก้ฟรี” ที่คิดค่าเครื่องดื่มหรือค่าเข้าแพง และค่าใช้จ่ายแอบแฝงของโต๊ะกลางแจ้ง", "vi": "Móc túi nhiều, “flamenco miễn phí” rồi thu quá cao tiền đồ uống, vé vào cửa, phụ phí ẩn ở bàn ngoài trời.", "es": "Carteristas frecuentes, “flamenco gratis” que luego cobra de más bebidas o entrada y suplementos ocultos en terrazas."}, "fix": {"ko": "가방은 몸 앞에 두고, 음료·입장료는 먼저 가격을 확인하세요. 테라스는 메뉴판의 추가 요금을 읽으세요.", "en": "Keep bags in front and confirm drink or entry prices first; read terrace menus for surcharges.", "ja": "カバンは前に、飲み物・入場料は先に値段を確認。テラスはメニューの追加料金を確認しましょう。", "zh": "包放在身前，饮料·门票先问价，露天座位要看清菜单上的附加费。", "th": "เก็บกระเป๋าไว้ด้านหน้า ตรวจราคาเครื่องดื่มและค่าเข้าก่อน ดูเมนูร้านโต๊ะกลางแจ้งว่ามีค่าใช้จ่ายเพิ่มไหม", "vi": "Giữ túi phía trước, hỏi giá đồ uống, vé vào cửa trước; đọc kỹ phụ phí trong thực đơn bàn ngoài trời.", "es": "Lleva las mochilas delante y confirma antes el precio de bebidas o entrada; revisa los suplementos de las terrazas en la carta."}}];
  var V279_REPORT_KEY = 'jb279_scam_reports_v1';
  var V279_CITY_KEY = 'jb279_scam_city_v1';
  var V279_LEVEL_KEY = { official:'v279LevelOfficial', agency:'v279LevelAgency', phishing:'v279LevelPhishing', shortener:'v279LevelShortener', unknown:'v279LevelUnknown' };
  var V279_ADV_KEY = { official:'v279AdvOfficial', agency:'v279AdvAgency', phishing:'v279AdvPhishing', shortener:'v279AdvShortener', unknown:'v279AdvUnknown' };

  function v279Lang(){
    try{ var l = v215UiLang(); if(V279_LANGS.indexOf(l) >= 0) return l; }catch(e){}
    return 'ko';
  }
  function v279TFor(k, l, vars){
    var row = V279_T[k];
    if(!row){ try{ if(typeof V215_I18N !== 'undefined' && V215_I18N) row = V215_I18N[k]; }catch(e){} }
    var s = row ? (row[l] || row.ko || row.en || '') : String(k);
    if(vars){ for(var p in vars){ if(Object.prototype.hasOwnProperty.call(vars, p)) s = s.split('{' + p + '}').join(String(vars[p])); } }
    return s;
  }
  function v279T(k, vars){ return v279TFor(k, v279Lang(), vars); }
  function v279PickT(row, l){
    if(!row) return '';
    if(typeof row === 'string') return row;
    return String(row[l] || row.en || row.ko || '');
  }
  function v279EscHtml(s){
    try{ if(typeof v215Esc === 'function') return v215Esc(s); }catch(e){}
    return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }
  function v279HostIs(host, d){ return host === d || (host.length > d.length && host.slice(-(d.length + 1)) === '.' + d); }
  function v279Lev(a, b){
    a = String(a || ''); b = String(b || '');
    var n = a.length, m = b.length;
    if(!n) return m; if(!m) return n;
    var prev = [], cur = [], i, j;
    for(j = 0; j <= m; j++) prev[j] = j;
    for(i = 1; i <= n; i++){
      cur[0] = i;
      for(j = 1; j <= m; j++){
        var cost = (a.charAt(i - 1) === b.charAt(j - 1)) ? 0 : 1;
        var x = prev[j] + 1, y = cur[j - 1] + 1, z = prev[j - 1] + cost;
        cur[j] = x < y ? (x < z ? x : z) : (y < z ? y : z);
      }
      for(j = 0; j <= m; j++) prev[j] = cur[j];
    }
    return prev[m];
  }
  function v279ParseUrl(raw){
    var s = String(raw == null ? '' : raw).trim();
    if(!s) return { err:'invalid', raw:s };
    s = s.replace(/^[<"'(\[]+/, '').replace(/[>"')\]]+$/, '').replace(/[\s\u3000]+/g, '');
    if(!s) return { err:'invalid', raw:s };
    var schemeM = /^([a-z][a-z0-9+.-]*):/i.exec(s);
    if(!schemeM){
      if(/^[^\s\/]+\.[a-z]{2,}(?:[:\/?#]|$)/i.test(s)) s = 'https://' + s;
      else return { err:'invalid', raw:s };
    } else if(!/^https?$/i.test(schemeM[1]) && !/^[^\s\/]+\.[a-z]{2,}/i.test(s)){
      return { err:'scheme', scheme:schemeM[1].toLowerCase(), raw:s };
    }
    var m = /^([a-z][a-z0-9+.-]*):\/\/([^\/?#]*)(.*)$/i.exec(s);
    if(!m){
      var sw = /^([a-z][a-z0-9+.-]*):/i.exec(s);
      return { err:(sw && !/^https?$/i.test(sw[1])) ? 'scheme' : 'invalid', scheme:sw ? sw[1].toLowerCase() : '', raw:s };
    }
    var scheme = m[1].toLowerCase();
    if(scheme !== 'http' && scheme !== 'https') return { err:'scheme', scheme:scheme, raw:s };
    var auth = m[2] || '', rest = m[3] || '';
    var userinfo = '';
    var at = auth.lastIndexOf('@');
    if(at >= 0){ userinfo = auth.slice(0, at); auth = auth.slice(at + 1); }
    var host = auth, port = '';
    var pm = /^(\[[^\]]+\]|[^:]+)(?::(\d+))?$/.exec(auth);
    if(pm){ host = pm[1]; port = pm[2] || ''; }
    host = String(host || '').toLowerCase().replace(/\.+$/, '');
    if(!host) return { err:'invalid', raw:s };
    return { scheme:scheme, host:host, port:port, userinfo:userinfo, path:rest, url:scheme + '://' + m[2] + rest, raw:s };
  }
  function v279OfficialByHost(host){
    for(var i = 0; i < V279_OFFICIAL.length; i++){
      var o = V279_OFFICIAL[i];
      for(var j = 0; j < o.domains.length; j++) if(v279HostIs(host, o.domains[j])) return o;
    }
    return null;
  }
  function v279IsGovSuffix(host){
    for(var i = 0; i < V279_GOV_SUFFIX.length; i++){
      var sfx = V279_GOV_SUFFIX[i];
      if(host.length > sfx.length && host.slice(-sfx.length) === sfx) return sfx;
    }
    return '';
  }
  function v279ShortenerOf(host){
    for(var i = 0; i < V279_SHORTENERS.length; i++) if(v279HostIs(host, V279_SHORTENERS[i])) return V279_SHORTENERS[i];
    return '';
  }
  function v279IsIp(host){
    var m = /^(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})$/.exec(host);
    if(m){ for(var i = 1; i <= 4; i++){ if(Number(m[i]) > 255) return false; } return true; }
    return /^\[[0-9a-f:.]+\]$/i.test(host);
  }
  function v279BadTld(host){
    var p = host.split('.');
    var tld = p[p.length - 1] || '';
    return V279_BAD_TLD.indexOf(tld) >= 0 ? tld : '';
  }
  function v279BrandSquat(host){
    var i, j, b;
    for(i = 0; i < V279_BRANDS.length; i++){
      b = V279_BRANDS[i];
      for(j = 0; j < b.d.length; j++) if(v279HostIs(host, b.d[j])) return null;   // 공식 브랜드 주소
    }
    var labels = host.split('.');
    for(i = 0; i < V279_BRANDS.length; i++){
      b = V279_BRANDS[i];
      var k = b.k;
      var li, lb, toks;
      if(k === 'trip'){
        for(li = 0; li < labels.length; li++){
          toks = labels[li].split('-');
          if(toks.indexOf('trip') >= 0) return b;
        }
        continue;
      }
      for(li = 0; li < labels.length; li++){
        lb = labels[li];
        if(lb.indexOf(k) >= 0) return b;                                   // 서브도메인·하이픈 위장 (agoda-login, myagoda)
        if(lb.length >= 4 && Math.abs(lb.length - k.length) <= 1 && v279Lev(lb, k) <= 1) return b;   // 타이포스쿼팅 (paypa1, airbmb)
      }
    }
    return null;
  }
  function v279AgencyTarget(k, hay){
    var T = V279_TARGETS;
    if(k.target === 'evisa'){
      if(/viet|(?:^|[^a-z])vn(?:[^a-z]|$)/.test(hay)) return T.vn_evisa;
      if(/indonesia|(?:^|[^a-z])id(?:[^a-z]|$)/.test(hay)) return T.id_evisa;
      if(/india|(?:^|[^a-z])in(?:[^a-z]|$)/.test(hay)) return T.in_evisa;
      if(/egypt|(?:^|[^a-z])eg(?:[^a-z]|$)/.test(hay)) return T.eg_evisa;
      if(/kenya|(?:^|[^a-z])ke(?:[^a-z]|$)/.test(hay)) return T.ke_evisa;
      if(/sri|lanka|(?:^|[^a-z])lk(?:[^a-z]|$)/.test(hay)) return T.lk_evisa;
      return T.vn_evisa;
    }
    if(k.target === 'arrival'){
      if(/thai|(?:^|[^a-z])th(?:[^a-z]|$)/.test(hay)) return T.th_tdac;
      if(/singapore|(?:^|[^a-z])sg(?:[^a-z]|$)/.test(hay)) return T.sg_arrival;
      if(/malaysia|(?:^|[^a-z])my(?:[^a-z]|$)/.test(hay)) return T.my_mdac;
      if(/philipp|(?:^|[^a-z])ph(?:[^a-z]|$)/.test(hay)) return T.ph_etravel;
      if(/japan|(?:^|[^a-z])jp(?:[^a-z]|$)/.test(hay)) return T.jp_vjw;
      if(/korea|(?:^|[^a-z])kr(?:[^a-z]|$)/.test(hay)) return T.kr_arrival;
      if(/taiwan|(?:^|[^a-z])tw(?:[^a-z]|$)/.test(hay)) return T.tw_arrival;
      if(/indonesia|(?:^|[^a-z])id(?:[^a-z]|$)/.test(hay)) return T.id_cd;
      return T.th_tdac;
    }
    if(k.target === 'eta'){
      if(/thai|(?:^|[^a-z])th(?:[^a-z]|$)/.test(hay)) return T.th_tdac;
      if(/canada|(?:^|[^a-z])ca(?:[^a-z]|$)/.test(hay)) return T.ca_eta;
      if(/australia|(?:^|[^a-z])au(?:[^a-z]|$)/.test(hay)) return T.au_eta;
      if(/newzealand|nz|new[-_.]?zealand/.test(hay)) return T.nz_nzeta;
      if(/sri|lanka|(?:^|[^a-z])lk(?:[^a-z]|$)/.test(hay)) return T.lk_evisa;
      if(/kenya|(?:^|[^a-z])ke(?:[^a-z]|$)/.test(hay)) return T.ke_evisa;
      return T.uk_eta;
    }
    return T[k.target] || null;
  }
  function v279AgencyMatch(hay){
    for(var i = 0; i < V279_AGENCY_KEYS.length; i++){
      var k = V279_AGENCY_KEYS[i];
      if(k.re.test(hay)) return { kw:k.kw, target:v279AgencyTarget(k, hay) };
    }
    return null;
  }
  /* 주소 판독 핵심 — DOM·저장소 없이 어디서든 실행할 수 있다 */
  function v279InspectUrl(rawUrl, lang){
    var l = (lang && V279_LANGS.indexOf(lang) >= 0) ? lang : v279Lang();
    var raw = String(rawUrl == null ? '' : rawUrl).trim();
    var res = { ok:false, valid:false, raw:raw, url:'', scheme:'', host:'', level:'unknown', reasons:[], reasonsText:[], keyword:'', official:null, insecure:false, title:'', advice:'' };
    var p = v279ParseUrl(raw);
    if(p.err){
      res.valid = false;
      res.scheme = p.scheme || '';
      res.reasons = [ p.err === 'scheme' ? 'scheme' : 'invalid' ];
      res.reasonsText = [ v279TFor(p.err === 'scheme' ? 'v279RsnScheme' : 'v279RsnInvalid', l) ];
      res.title = v279TFor('v279LevelInvalid', l);
      res.advice = v279TFor(p.err === 'scheme' ? 'v279AdvScheme' : 'v279AdvInvalid', l);
      return res;
    }
    res.valid = true; res.ok = true; res.url = p.url; res.scheme = p.scheme; res.host = p.host;
    var host = p.host;
    var hay = (host + String(p.path || '')).toLowerCase();
    var reasons = [], rtexts = [];
    function addR(code, key, vars){
      if(reasons.indexOf(code) >= 0) return;
      reasons.push(code);
      rtexts.push(v279TFor(key, l, vars || null));
    }
    var off = v279OfficialByHost(host);
    var gov = off ? '' : v279IsGovSuffix(host);
    if(p.scheme === 'http') res.insecure = true;
    if(v279IsIp(host)) addR('ip', 'v279RsnIp');
    if(host.indexOf('xn--') >= 0) addR('punycode', 'v279RsnPuny');
    if(p.userinfo) addR('userinfo', 'v279RsnUser');
    var sq = v279BrandSquat(host);
    if(sq) addR('brand:' + sq.k, 'v279RsnBrand', { b:sq.k, o:sq.d[0] });
    var badtld = v279BadTld(host);
    if(badtld) addR('tld:' + badtld, 'v279RsnTld', { t:'.' + badtld });
    if(p.scheme === 'http') addR('http', 'v279RsnHttp');
    if(off || gov){
      res.level = 'official';
      res.official = off
        ? { flag:off.flag, form:off.form, url:'https://' + host + (p.port ? ':' + p.port : '') + '/' }
        : { flag:'🏛️', form:'GOV', url:'https://' + host + (p.port ? ':' + p.port : '') + '/' };
      addR('official', 'v279RsnOfficial', { h:host });
      if(gov) addR('govtld', 'v279RsnGov', { t:gov });
      res.reasons = reasons; res.reasonsText = rtexts;
      res.title = v279TFor('v279LevelOfficial', l);
      res.advice = v279TFor('v279AdvOfficial', l) + (res.insecure ? ' ' + v279TFor('v279AdvHttpOfficial', l) : '');
      return res;
    }
    var phish = false, ri, rc;
    for(ri = 0; ri < reasons.length; ri++){
      rc = reasons[ri];
      if(rc === 'ip' || rc === 'punycode' || rc === 'userinfo' || rc === 'http' || rc.indexOf('brand:') === 0 || rc.indexOf('tld:') === 0) phish = true;
    }
    if(phish){
      res.level = 'phishing';
    } else {
      var short = v279ShortenerOf(host);
      if(short){
        res.level = 'shortener';
        addR('short:' + short, 'v279RsnShort', { h:short });
      } else {
        var ag = v279AgencyMatch(hay);
        if(ag){
          res.level = 'agency';
          res.keyword = ag.kw;
          var tg = ag.target;
          if(tg) res.official = { flag:tg.flag, form:tg.form, url:tg.url };
          addR('agency:' + ag.kw, 'v279RsnAgency', { k:ag.kw, form:tg ? tg.form : '' });
        } else {
          res.level = 'unknown';
          addR('unknownofficial', 'v279RsnUnknown');
        }
      }
    }
    res.reasons = reasons; res.reasonsText = rtexts;
    res.title = v279TFor(V279_LEVEL_KEY[res.level], l);
    res.advice = v279TFor(V279_ADV_KEY[res.level], l);
    return res;
  }

  /* ---- 판독 결과 카드 (비자 화면 인라인) ---- */
  var v279VisaResult = null;
  function v279VisaBarHtml(){
    var e = v279EscHtml;
    var h = '<div class="v279bar" id="v279VisaBar">'
      + '<div class="v279barHead"><b>' + e(v279T('v279BarTitle')) + '</b></div>'
      + '<p class="v215sub v279barHint">' + e(v279T('v279BarHint')) + '</p>'
      + '<div class="v279barRow">'
      + '<input id="v279VisaUrl" class="v215inp v279inp" type="url" inputmode="url" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="' + e(v279T('v279BarPh')) + '" aria-label="' + e(v279T('v279BarPh')) + '">'
      + '<button type="button" class="v215btn pri sm v279btn" data-v215-act="v279Inspect">' + e(v279T('v279BarBtn')) + '</button>'
      + '</div>'
      + '<div id="v279VisaResult" class="v279result">' + (v279VisaResult ? v279ResultCardHtml(v279VisaResult) : '') + '</div>'
      + '<div class="v281crossnav" id="v281VisaRel">'
      + '<span class="v281crossLab" data-v281-label="v281VisaRelLab">' + e(v279T('v281VisaRelLab')) + '</span>'
      + '<button type="button" class="v281crossbtn" data-v281-go="hub:price">' + e(v279T('v281TabPrice')) + '</button>'
      + '<button type="button" class="v281crossbtn" data-v281-go="hub:url">' + e(v279T('v281TabUrl')) + '</button>'
      + '<button type="button" class="v281crossbtn" data-v281-go="hub:spot">' + e(v279T('v281TabSpot')) + '</button>'
      + '</div>'
      + '</div>';
    return h;
  }
  function v279ResultCardHtml(r){
    if(!r) return '';
    var e = v279EscHtml;
    var h = '<div class="v279res ' + e(r.level) + '">';
    h += '<b class="v279resTitle">' + e(r.title) + '</b>';
    h += '<p class="v279resHost">🔗 ' + e(r.url || r.raw || '') + '</p>';
    if(r.reasonsText && r.reasonsText.length){
      h += '<ul class="v279resList">';
      for(var i = 0; i < r.reasonsText.length; i++) h += '<li>' + e(r.reasonsText[i]) + '</li>';
      h += '</ul>';
    }
    h += '<p class="v279resAdv">' + e(r.advice) + '</p>';
    if(r.official && r.official.url){
      if(r.level === 'agency'){
        h += '<button type="button" class="v215btn pri sm v279offBtn" data-v215-act="url" data-v215-val="' + e(r.official.url) + '">🟢 ' + e(v279T('v279OfficialGo', { form:r.official.form })) + ' · ' + e(r.official.url) + '</button>';
      } else if(r.level === 'official'){
        h += '<button type="button" class="v215btn pri sm v279offBtn" data-v215-act="url" data-v215-val="' + e(r.official.url) + '">✅ ' + e(v279T('v279OpenOfficial')) + ' · ' + e(r.official.url) + '</button>';
      }
    } else if(r.level === 'shortener' || r.level === 'unknown'){
      if(r.valid && r.url) h += '<button type="button" class="v215btn ghost sm v279offBtn" data-v215-act="v279Open" data-v215-val="' + e(r.url) + '">🔗 ' + e(v279T('v279OpenAnyway')) + '</button>';
    }
    h += '</div>';
    return h;
  }
  function v279VisaInspectFromInput(){
    var inp = v215El('v279VisaUrl');
    var v = inp ? String(inp.value || '').trim() : '';
    if(!v){ v215Toast(v279T('v279NeedUrl')); return false; }
    v279VisaResult = v279InspectUrl(v, v279Lang());
    var box = v215El('v279VisaResult');
    if(box){
      box.innerHTML = v279ResultCardHtml(v279VisaResult);
      try{ box.scrollIntoView({ block:'nearest' }); }catch(e){}
    }
    return true;
  }
  function v279VisaInspectClipboard(){
    var use = function(t){
      var inp = v215El('v279VisaUrl');
      if(inp && t != null && String(t).trim()) inp.value = String(t).trim();
      return v279VisaInspectFromInput();
    };
    try{
      var AND_REF = (typeof window !== 'undefined' && window.AndroidNative) ? window.AndroidNative : ((typeof AND !== 'undefined') ? AND : null);
      if(AND_REF && typeof AND_REF.readClipboard === 'function'){
        var t0 = AND_REF.readClipboard();
        if(t0 && String(t0).trim()) return use(t0);
      }
    }catch(eC){}
    try{
      if(typeof navigator !== 'undefined' && navigator.clipboard && navigator.clipboard.readText){
        navigator.clipboard.readText().then(use, function(){ v279VisaInspectFromInput(); });
        return true;
      }
    }catch(eW){}
    return v279VisaInspectFromInput();
  }

  /* ---- 판독 모달 (QR · 공유 · 비자 화면 공용) ---- */
  var v279Current = null;
  function v279ShowVerdict(url, opts){
    opts = opts || {};
    var r = v279InspectUrl(url, v279Lang());
    if(opts.lang) r = v279InspectUrl(url, opts.lang);
    v279Current = { result:r, source:opts.source || 'paste' };
    var m = v215El('v279VerdictModal');
    if(!m) return false;
    var tt = v215El('v279VerdictTitle');
    if(tt) tt.textContent = v279T('v279VerdictTitle');
    var e = v279EscHtml;
    var srcKey = ({ qr:'v279FromQr', share:'v279FromShare', visa:'v279FromVisa' })[opts.source] || '';
    var h = '';
    if(srcKey) h += '<p class="v279src">' + e(v279T(srcKey)) + '</p>';
    h += '<div class="v279res ' + e(r.level) + '">';
    h += '<b class="v279resTitle">' + e(r.title) + '</b>';
    h += '<p class="v279resHost">🔗 ' + e(r.url || r.raw || '') + '</p>';
    if(r.reasonsText && r.reasonsText.length){
      h += '<ul class="v279resList">';
      for(var i = 0; i < r.reasonsText.length; i++) h += '<li>' + e(r.reasonsText[i]) + '</li>';
      h += '</ul>';
    }
    h += '<p class="v279resAdv">' + e(r.advice) + '</p></div>';
    var body = v215El('v279VerdictBody');
    if(body) body.innerHTML = h;
    var a = '';
    if(r.level === 'official' && r.official && r.official.url){
      a += '<button type="button" class="v279mbtn pri" data-v279-act="open" data-v279-url="' + e(r.official.url) + '">✅ ' + e(v279T('v279OpenOfficial')) + '</button>';
    } else if(r.level === 'agency' && r.official && r.official.url){
      a += '<button type="button" class="v279mbtn pri" data-v279-act="open" data-v279-url="' + e(r.official.url) + '">🟢 ' + e(v279T('v279OfficialGo', { form:r.official.form })) + ' · ' + e(r.official.url) + '</button>';
    } else if((r.level === 'shortener' || r.level === 'unknown') && r.valid && r.url){
      a += '<button type="button" class="v279mbtn ghost" data-v279-act="open" data-v279-url="' + e(r.url) + '">🔗 ' + e(v279T('v279OpenAnyway')) + '</button>';
    }
    a += '<button type="button" class="v279mbtn ghost" data-v279-act="close">' + e(v279T('v279Close')) + '</button>';
    var acts = v215El('v279VerdictActions');
    if(acts) acts.innerHTML = a;
    m.hidden = false;
    return true;
  }
  function v279CloseVerdict(){
    var m = v215El('v279VerdictModal');
    if(m) m.hidden = true;
    return true;
  }

  /* ---- 📍 위치 기반 스캠 주의보 ---- */
  function v279ReportsLoad(){
    try{ var o = JSON.parse(localStorage.getItem(V279_REPORT_KEY) || '{}'); return (o && typeof o === 'object') ? o : {}; }catch(e){ return {}; }
  }
  function v279ReportsSave(o){
    try{ localStorage.setItem(V279_REPORT_KEY, JSON.stringify(o)); }catch(e){}
    return o;
  }
  function v279ReportCount(spot, rep){
    rep = rep || v279ReportsLoad();
    return (Number(spot && spot.base) || 0) + (Number(rep[spot && spot.id]) || 0);
  }
  function v279Haversine(lat1, lon1, lat2, lon2){
    var R = 6371, toRad = Math.PI / 180;
    var dLat = (lat2 - lat1) * toRad, dLon = (lon2 - lon1) * toRad;
    var a = Math.sin(dLat / 2) * Math.sin(dLat / 2)
      + Math.cos(lat1 * toRad) * Math.cos(lat2 * toRad) * Math.sin(dLon / 2) * Math.sin(dLon / 2);
    var c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
    return R * c;
  }
  function v279SpotById(id){
    var s = String(id == null ? '' : id);
    for(var i = 0; i < V279_SPOTS.length; i++) if(V279_SPOTS[i].id === s) return V279_SPOTS[i];
    return null;
  }
  function v279SpotByCc(cc){
    var c = String(cc == null ? '' : cc).toUpperCase();
    for(var i = 0; i < V279_SPOTS.length; i++) if(V279_SPOTS[i].cc === c) return V279_SPOTS[i];
    return null;
  }
  function v279SpotByName(name){
    var q = String(name == null ? '' : name).trim().toLowerCase();
    if(!q) return null;
    for(var i = 0; i < V279_SPOTS.length; i++){
      var s = V279_SPOTS[i];
      for(var j = 0; j < V279_LANGS.length; j++){
        var nm = String(s.n[V279_LANGS[j]] || '').toLowerCase();
        if(!nm) continue;
        if(q.indexOf(nm) >= 0 || nm.indexOf(q) >= 0) return s;
        var parts = nm.split(/[·•,\/\-–()]+/);
        for(var p = 0; p < parts.length; p++){
          var tk = parts[p].trim();
          if(tk.length >= 4 && q.indexOf(tk) >= 0) return s;
        }
      }
    }
    return null;
  }
  function v279FindSpot(opt){
    opt = opt || {};
    var city = opt.city;
    if(city == null){ try{ city = String(localStorage.getItem(V279_CITY_KEY) || ''); }catch(e){ city = ''; } }
    if(city && city !== 'auto'){
      var sc = v279SpotById(city);
      if(sc) return { spot:sc, src:'city' };
    }
    var pl = null;
    try{ if(typeof V218_PLACE !== 'undefined' && V218_PLACE) pl = V218_PLACE; }catch(eP){}
    if(pl && pl.lat != null && pl.lon != null && isFinite(Number(pl.lat)) && isFinite(Number(pl.lon))){
      var la = Number(pl.lat), lo = Number(pl.lon), best = null, bd = 1e9, i, d;
      for(i = 0; i < V279_SPOTS.length; i++){
        d = v279Haversine(la, lo, V279_SPOTS[i].lat, V279_SPOTS[i].lon);
        if(d < bd){ bd = d; best = V279_SPOTS[i]; }
      }
      if(best && bd <= Math.max(25, Number(best.r) || 4)) return { spot:best, src:(bd <= (Number(best.r) || 4) ? 'gps' : 'gps_far'), km:Math.round(bd * 10) / 10 };
    }
    if(pl && String(pl.name || '').trim()){
      var s2 = v279SpotByName(String(pl.name));
      if(s2) return { spot:s2, src:'place' };
    }
    try{
      var cc = (typeof v215CcNow === 'function') ? v215CcNow() : '';
      if(cc){ var s3 = v279SpotByCc(cc); if(s3) return { spot:s3, src:'country' }; }
    }catch(eC){}
    return null;
  }
  function v279PaintAlert(){
    var box = v215El('v279ScamAlert');
    if(!box) return false;
    var l = v279Lang();
    var sel = v215El('v279ScamCity');
    var cur = 'auto';
    try{ cur = String(localStorage.getItem(V279_CITY_KEY) || 'auto'); }catch(e){}
    if(!v279SpotById(cur)) cur = 'auto';
    if(sel){
      var o = '<option value="auto">' + v279EscHtml(v279T('v279ScamAuto')) + '</option>';
      for(var i = 0; i < V279_SPOTS.length; i++){
        var sp = V279_SPOTS[i];
        o += '<option value="' + v279EscHtml(sp.id) + '"' + (cur === sp.id ? ' selected' : '') + '>' + v279EscHtml(v279PickT(sp.n, l)) + '</option>';
      }
      sel.innerHTML = o;
      sel.value = cur;
      try{ sel.setAttribute('aria-label', v279T('v279ScamPick')); }catch(eA){}
    }
    var tt = v215El('v279ScamAlertTitle');
    if(tt) tt.textContent = v279T('v279ScamTitle');
    var body = v215El('v279ScamAlertBody');
    box.hidden = false;
    var f = v279FindSpot();
    if(!f){
      if(body) body.innerHTML = '<p class="v279saNone">' + v279EscHtml(v279T('v279ScamNone')) + '</p>';
      return true;
    }
    var s = f.spot;
    var rep = v279ReportsLoad();
    var u = Number(rep[s.id]) || 0;
    var total = v279ReportCount(s, rep);
    var srcLab = v279T('v279ScamCountrySrc');
    if(f.src === 'gps') srcLab = v279T('v279ScamNear') + (f.km != null ? ' · ' + f.km + 'km' : '');
    else if(f.src === 'gps_far') srcLab = v279T('v279ScamNear') + (f.km != null ? ' · ' + f.km + 'km' : '');
    else if(f.src === 'place') srcLab = v279T('v279ScamPlaceSrc');
    else if(f.src === 'city') srcLab = v279T('v279ScamCitySrc');
    var h = '<div class="v279saCard">'
      + '<div class="v279saTop"><b class="v279saName">' + v279EscHtml(v279PickT(s.n, l)) + '</b><span class="v279saCount">' + v279EscHtml(v279T('v279ScamReports', { n:total })) + '</span></div>'
      + '<p class="v279saSrc">' + v279EscHtml(srcLab) + ' · ' + v279EscHtml(v279T('v279ScamBreak', { b:(Number(s.base) || 0), u:u })) + '</p>'
      + '<p class="v279saScam"><span class="v279saTag">⚠️</span> ' + v279EscHtml(v279PickT(s.scam, l)) + '</p>'
      + '<p class="v279saFix"><span class="v279saTag">' + v279EscHtml(v279T('v279ScamTip')) + '</span> ' + v279EscHtml(v279PickT(s.fix, l)) + '</p>'
      + '<button type="button" class="v279saBtn" data-v279-report="' + v279EscHtml(s.id) + '">' + v279EscHtml(v279T('v279SosBtn')) + '</button>'
      + '</div>';
    if(body) body.innerHTML = h;
    return true;
  }
  function v279SosPaint(){
    var btn = v215El('v279SosReportBtn');
    if(btn) btn.textContent = v279T('v279SosBtn');
    var note = v215El('v279SosSpotNote');
    if(!note) return false;
    var f = v279FindSpot();
    if(f){
      var n = v279ReportCount(f.spot);
      note.textContent = v279T('v279SosNote', { spot:v279PickT(f.spot.n, v279Lang()), n:n });
      try{ note.setAttribute('data-v279-spot', f.spot.id); }catch(e){}
    } else {
      note.textContent = v279T('v279SosNoteNone');
      try{ note.removeAttribute('data-v279-spot'); }catch(e2){}
    }
    return true;
  }
  function v279SendReportAsync(s){
    try{
      if(typeof fetch !== 'function' || typeof Promise === 'undefined') return false;
      var st = null; try{ st = (typeof v276State !== 'undefined') ? v276State : null; }catch(eSt){}
      if(st && st.server === 'off') return false;
      var base = (typeof V276_COMM_URL === 'string' && V276_COMM_URL) ? V276_COMM_URL : 'https://june-bee-ai.junseongwon544.workers.dev/community';
      var uid = '', nick = '';
      try{ if(typeof v276EnsureUid === 'function') uid = v276EnsureUid(); }catch(eU){}
      try{ if(typeof v276NickLoad === 'function') nick = v276NickLoad(); }catch(eN){}
      if(!nick) nick = 'TravelBee';
      var l = v279Lang();
      var payload = {
        uid: uid, nick: nick, kind: 'board',
        city: v279PickT(s.n, l), room: '',
        title: v279T('v279PostTitle'),
        body: v279T('v279PostBody', { spot: v279PickT(s.n, l) })
      };
      var v283bu = base + '/posts';
      var pr = fetch(v283bu, { method:'POST', headers:(typeof jb283WorkerHeaders === 'function' ? jb283WorkerHeaders(v283bu, { 'Content-Type':'application/json' }) : { 'Content-Type':'application/json' }), body: JSON.stringify(payload) });
      if(pr && pr.catch) pr.catch(function(){});
      return true;
    }catch(e){ return false; }
  }
  function v279ReportScam(spotId){
    var s = spotId ? v279SpotById(spotId) : null;
    if(!s){
      var f = v279FindSpot();
      if(f) s = f.spot;
    }
    if(!s){ v215Toast(v279T('v279SosNoteNone')); return false; }
    var rep = v279ReportsLoad();
    rep[s.id] = (Number(rep[s.id]) || 0) + 1;
    v279ReportsSave(rep);
    var n = v279ReportCount(s, rep);
    v215Toast(v279T('v279Reported', { n:n }));
    try{ if(typeof navigator !== 'undefined' && navigator.vibrate) navigator.vibrate(18); }catch(eV){}
    try{ v279PaintAlert(); }catch(eP){}
    try{ v279SosPaint(); }catch(eS){}
    v279SendReportAsync(s);
    return true;
  }
  function v279ApplyLang(){
    try{ v279SosPaint(); }catch(e1){}
    try{ v279PaintAlert(); }catch(e2){}
    try{ if(typeof window !== 'undefined' && typeof window.v281ApplyLang === 'function') window.v281ApplyLang(); }catch(e3){}
    return true;
  }

  /* ---- ② 📷 카메라 QR — http(s) 주소가 잡히면 바로 열지 않고 먼저 판독 모달 ---- */
  function v279WebQrDetect(dataUrl, cb){
    try{
      if(typeof window !== 'undefined' && typeof window.BarcodeDetector === 'function' && typeof Image !== 'undefined'){
        var det = new window.BarcodeDetector({ formats:['qr_code'] });
        var img = new Image();
        img.onload = function(){
          try{
            det.detect(img).then(function(codes){
              var val = '';
              for(var i = 0; i < (codes ? codes.length : 0); i++){
                val = String(codes[i].rawValue || codes[i].displayValue || '').trim();
                if(val) break;
              }
              cb(val);
            }, function(){ cb(''); });
          }catch(e){ cb(''); }
        };
        img.onerror = function(){ cb(''); };
        img.src = dataUrl;
        return true;
      }
    }catch(e0){}
    return false;
  }
  function v279QrGate(myPhoto, dataUrl){
    return new Promise(function(resolve){
      var finished = false;
      var done = function(val){
        if(finished) return;
        finished = true;
        try{
          if(typeof photoSeq !== 'undefined' && myPhoto !== photoSeq){ resolve(false); return; }
          var s = String(val || '').trim();
          if(/^https?:\/\//i.test(s)){
            try{ if(typeof closePhotoBox === 'function') closePhotoBox(); }catch(e0){}
            v279ShowVerdict(s, { source:'qr' });
            resolve(true);
          } else resolve(false);
        }catch(e){ resolve(false); }
      };
      var tried = false;
      try{
        var AND_QR = (typeof window !== 'undefined' && window.AndroidNative) ? window.AndroidNative : ((typeof AND !== 'undefined') ? AND : null);
        if(AND_QR && typeof AND_QR.scanQr === 'function'){
          tried = true;
          AND_QR.scanQr(String(dataUrl || '')).then(function(v){ done(v); }, function(){ done(''); });
        }
      }catch(e1){ tried = false; }
      if(!tried){
        try{ if(!v279WebQrDetect(String(dataUrl || ''), done)) done(''); }catch(e2){ done(''); }
      }
      setTimeout(function(){ done(''); }, 6000);
    });
  }

  /* ---- ③ 공유(ACTION_SEND) · QR 이벤트 진입 ---- */
  try{
    if(typeof window !== 'undefined'){
      window.jb279OnSharedUrl = function(u){
        var s = String(u || '').trim();
        if(!s) return false;
        if(!/^https?:\/\//i.test(s)){
          var mm = /https?:\/\/[^\s"'<>]+/i.exec(s);
          s = mm ? mm[0] : '';
        }
        if(!s) return false;
        return v279ShowVerdict(s, { source:'share' });
      };
      window.jb279OnQrScan = function(v){
        var s = String(v || '').trim();
        if(!/^https?:\/\//i.test(s)) return false;
        return v279ShowVerdict(s, { source:'qr' });
      };
      window.jb279 = {
        inspectUrl:v279InspectUrl, showVerdict:v279ShowVerdict, closeVerdict:v279CloseVerdict,
        visaBarHtml:v279VisaBarHtml, visaInspect:v279VisaInspectFromInput, visaInspectClipboard:v279VisaInspectClipboard,
        resultCard:v279ResultCardHtml, qrGate:v279QrGate, webQrDetect:v279WebQrDetect,
        spots:V279_SPOTS, findSpot:v279FindSpot, reportScam:v279ReportScam, reportCount:v279ReportCount,
        paintAlert:v279PaintAlert, sosPaint:v279SosPaint, applyLang:v279ApplyLang,
        reportsLoad:v279ReportsLoad, haversine:v279Haversine, official:V279_OFFICIAL, targets:V279_TARGETS,
        reportKey:V279_REPORT_KEY, cityKey:V279_CITY_KEY, current:function(){ return v279Current; }
      };
      /* v305 P1: index.html 의 typeof v279* 호출이 IIFE 밖에서도 닿도록 전역 별칭 노출 */
      window.v279VisaBarHtml = v279VisaBarHtml; window.v279VisaInspectClipboard = v279VisaInspectClipboard;
      window.v279VisaInspectFromInput = v279VisaInspectFromInput; window.v279QrGate = v279QrGate;
      window.v279PaintAlert = v279PaintAlert; window.v279SosPaint = v279SosPaint; window.v279ApplyLang = v279ApplyLang;
      window.v279InspectUrl = v279InspectUrl; window.v279ShowVerdict = v279ShowVerdict; window.v279CloseVerdict = v279CloseVerdict;
    }
  }catch(eJW279){}

  /* ---- 화면 연결 ---- */
  (function v279Wire(){
    if(typeof document === 'undefined') return;
    try{
      var vm = v215El('v279VerdictModal');
      if(vm && vm.addEventListener){
        vm.addEventListener('click', function(ev){
          var n = ev && ev.target, d = 0, act = '', url = '';
          if(n === vm){ v279CloseVerdict(); return; }
          while(n && d < 10){
            try{
              if(n.getAttribute && n.getAttribute('data-v279-act')){ act = String(n.getAttribute('data-v279-act') || ''); url = String(n.getAttribute('data-v279-url') || ''); break; }
            }catch(e0){}
            n = n.parentNode; d++;
          }
          if(act === 'close'){ if(ev && ev.preventDefault) ev.preventDefault(); v279CloseVerdict(); return; }
          if(act === 'open' && url){
            if(ev && ev.preventDefault) ev.preventDefault();
            try{
              if(v279Current && v279Current.result && v279Current.result.level === 'phishing') return;
            }catch(eX){}
            v279CloseVerdict();
            try{ v215OpenUrl(url); }catch(eO){}
          }
        });
      }
      var vc = v215El('v279VerdictClose');
      if(vc && vc.addEventListener) vc.addEventListener('click', function(){ v279CloseVerdict(); });
      var sosBtn = v215El('v279SosReportBtn');
      if(sosBtn && sosBtn.addEventListener) sosBtn.addEventListener('click', function(){ try{ v279ReportScam(); }catch(eR){} });
      var sel = v215El('v279ScamCity');
      if(sel && sel.addEventListener) sel.addEventListener('change', function(){
        var v = String(sel.value || 'auto');
        try{ if(v === 'auto') localStorage.removeItem(V279_CITY_KEY); else localStorage.setItem(V279_CITY_KEY, v); }catch(e){}
        try{ v279PaintAlert(); }catch(eP){}
        try{ v279SosPaint(); }catch(eS){}
      });
      var alertBox = v215El('v279ScamAlert');
      if(alertBox && alertBox.addEventListener) alertBox.addEventListener('click', function(ev){
        var n = ev && ev.target, d = 0;
        while(n && d < 8){
          try{ if(n.getAttribute){ var rid = n.getAttribute('data-v279-report'); if(rid){ v279ReportScam(rid); return; } } }catch(e0){}
          n = n.parentNode; d++;
        }
      });
      var sc = v215El('v215ToolScroll');
      if(sc && sc.addEventListener) sc.addEventListener('keydown', function(e){
        var t = e && e.target;
        if(t && t.id === 'v279VisaUrl' && (e.key === 'Enter' || e.keyCode === 13)){
          if(e.preventDefault) e.preventDefault();
          try{ v279VisaInspectFromInput(); }catch(eK){}
        }
      });
      try{ if(typeof V178_LAYERS !== 'undefined' && V178_LAYERS && V178_LAYERS.unshift) V178_LAYERS.unshift({ id:'v279VerdictModal', close:function(){ try{ v279CloseVerdict(); }catch(e){} } }); }catch(eL){}
    }catch(eW){}
  })();
  /* ==== /v279 ==== */

  /* ================================================================
     v286 공통 — ❄️ 숨은 화면 폴링 가드 · ✨ PRO/PREMIUM 애니메이션 동기화
       · v286Hidden()  — document.hidden 이면 true · 상시 setInterval 들은 이때 일을 쉰다
       · v286PollSkip(name) — 쉰 횟수를 window.__v286PollSkips 에 남긴다 (자동 테스트용)
       · v286AnimSync() — #aiModal 이 열려 있고 화면이 보일 때만 html.v286-anim-on 을 켠다
         (PRO 금빛 광택 · PREMIUM 별 반짝은 transform·opacity 만 사용)
     ================================================================ */
  var v286PollSkips = 0;
  var v286Resume = { wx:false, lt:false };
  function v286Hidden(){
    try{ return !!(typeof document !== 'undefined' && document && document.hidden); }catch(e){ return false; }
  }
  function v286PollSkip(name){
    v286PollSkips++;
    try{ if(typeof window !== 'undefined'){ window.__v286PollSkips = v286PollSkips; window.__v286PollLast = String(name || ''); } }catch(e){}
    return true;
  }
  function v286AnimAllowed(){
    if(v286Hidden()) return false;
    var ai = null;
    try{ ai = (typeof document !== 'undefined' && document && document.getElementById) ? document.getElementById('aiModal') : null; }catch(e){ ai = null; }
    return !!(ai && !ai.hidden);
  }
  function v286AnimSync(){
    var on = v286AnimAllowed();
    try{
      var de = (typeof document !== 'undefined' && document) ? document.documentElement : null;
      if(de && de.classList){ if(on) de.classList.add('v286-anim-on'); else de.classList.remove('v286-anim-on'); }
    }catch(e){}
    try{ if(typeof window !== 'undefined') window.__v286AnimOn = !!on; }catch(e2){}
    return on;
  }
  /* 숨은 화면에서 멈추는 폴링 (안전·미디어 타이머는 일부러 그대로 둔다: v177Ticker · v220Timer SOS 추적 · v221WebTimer 사이렌 · v222BgmRampTimer · v223YtTick · v263EarPermRun) */
  function v286PauseOnHidden(){
    var h = v286Hidden();
    if(h){
      try{ if(typeof wxClockTimer !== 'undefined' && wxClockTimer){ clearInterval(wxClockTimer); wxClockTimer = null; v286Resume.wx = true; } }catch(e1){}
      try{ if(typeof ltTimer !== 'undefined' && ltTimer){ clearInterval(ltTimer); ltTimer = null; v286Resume.lt = true; } }catch(e2){}
      try{ if(typeof v242MicTimer !== 'undefined' && v242MicTimer){ clearInterval(v242MicTimer); v242MicTimer = null; v286Resume.mic = true; } }catch(e3){}
    } else {
      if(v286Resume.wx){ v286Resume.wx = false; try{ if(typeof v163WxClockStart === 'function') v163WxClockStart(); }catch(e4){} }
      if(v286Resume.lt){ v286Resume.lt = false; try{ if(typeof ltStartTimer === 'function') ltStartTimer(); }catch(e5){} }
      if(v286Resume.mic){ v286Resume.mic = false; try{ if(typeof v242MicTimerStart === 'function') v242MicTimerStart(); }catch(e6){} }
    }
    return h;
  }
  try{
    if(typeof document !== 'undefined' && document && document.addEventListener){
      document.addEventListener('visibilitychange', function(){ try{ v286PauseOnHidden(); }catch(e1){} try{ v286AnimSync(); }catch(e2){} });
    }
  }catch(eV286d){}
  try{
    if(typeof MutationObserver === 'function' && typeof document !== 'undefined' && document){
      var v286AiEl = document.getElementById('aiModal');
      if(v286AiEl){
        var v286Mo = new MutationObserver(function(){ try{ v286AnimSync(); }catch(e){} });
        v286Mo.observe(v286AiEl, { attributes:true, attributeFilter:['hidden','class','style'] });
      }
    }
  }catch(eV286m){}
  /* v286 7개 국어 라벨 — 코스 지연 배지/실시간 교통 버튼 · AI 튜터 말할 언어 토글 */
  var V286_T = {
    v286TrafficBadge:{ko:'지연 예상 · 우회 권장', en:'Possible delay · detour advised', ja:'遅延予想 · 迂回をおすすめ', zh:'可能延迟 · 建议绕行', th:'คาดว่าจะล่าช้า · แนะนำเลี่ยงเส้นทาง', vi:'Có thể trễ · nên đi đường vòng', es:'Posible retraso · se recomienda desvío', ru:'Возможна задержка · рекомендуется объезд'},
    v286TrafficBtn:{ko:'실시간 교통 보기', en:'Live traffic', ja:'リアルタイム交通を見る', zh:'查看实时交通', th:'ดูการจราจรสด', vi:'Xem giao thông trực tiếp', es:'Ver tráfico en vivo', ru:'Живой трафик'},
    v286CallLangLab:{ko:'말할 언어', en:'Speak in', ja:'話す言語', zh:'说话语言', th:'ภาษาที่พูด', vi:'Ngôn ngữ nói', es:'Hablar en', ru:'Говори на'},
    v286CallLangNative:{ko:'모국어', en:'Native', ja:'母語', zh:'母语', th:'ภาษาแม่', vi:'Tiếng mẹ đẻ', es:'Lengua materna', ru:'Родной'},
    v286CallLangPractice:{ko:'연습 언어', en:'Practice', ja:'練習言語', zh:'练习语言', th:'ภาษาฝึก', vi:'Ngôn ngữ luyện tập', es:'Idioma de práctica', ru:'Упражняться'}
  };
  (function(){ if(typeof V215_I18N === 'undefined' || !V215_I18N) return; for(var k in V286_T){ if(Object.prototype.hasOwnProperty.call(V286_T, k) && !V215_I18N[k]) V215_I18N[k] = V286_T[k]; } })();
  function v286ApplyLang(){
    try{ if(typeof v286CallLangSync === 'function') v286CallLangSync(); }catch(e1){}
    return v286AnimSync();
  }
  try{
    if(typeof window !== 'undefined'){
      window.v286Hidden = v286Hidden; window.v286PollSkip = v286PollSkip;
      window.v286AnimAllowed = v286AnimAllowed; window.v286AnimSync = v286AnimSync;
      window.v286PauseOnHidden = v286PauseOnHidden;
      window.jb286 = { hidden:v286Hidden, animSync:v286AnimSync, animAllowed:v286AnimAllowed, pollSkips:function(){ return v286PollSkips; }, callLangMode:v286CallLangMode, callLangSet:v286CallLangSet, callRecogLang:v286CallRecogLang, liveModels:v286LiveModelList, sseExtract:v286SseExtractText };
    }
  }catch(eW286){}
  /* ==== /v286 ==== */

  /* ================================================================
     v305 🌐 비자 승인서 · 캡처 · PDF · QR 첨부 (기기에만 저장)
       · 5단계 🌐 비자·전자허가 카드 안에서 업로드 → 🪪 입국·출국심사 한꺼번에 보기(entryDocs)로 자동 연결
       · ↺ 확인 완료 해제는 #v238PreTripModal / #v205PrepPanel 을 닫지 않고 그 자리에서 다시 그린다
     ================================================================ */
  var v305VisaBound = false;
  function v305VisaDocs(){
    try{
      var m = JSON.parse(localStorage.getItem(META_KEY) || '{}') || {};
      var ds = (m.entryDocs && m.entryDocs.length) ? m.entryDocs : [], out = [];
      for(var i = 0; i < ds.length; i++){ if(ds[i] && ds[i].visa) out.push(ds[i]); }
      return out;
    }catch(e){ return []; }
  }
  function v305VisaAttachHtml(){
    var ds = v305VisaDocs();
    var h = '<div class="v305visabox" id="v305VisaBox">';
    h += '<p class="v305vtitle">' + esc(tr305('visaDocBlock')) + '</p>';
    h += '<div class="v305vbtns">';
    h += '<button type="button" class="v305vb" data-v305-visa="cam">' + esc(tr305('visaDocCam')) + '</button>';
    h += '<button type="button" class="v305vb" data-v305-visa="file">' + esc(tr305('visaDocFile')) + '</button>';
    h += '<button type="button" class="v305vb" data-v305-visa="qr">' + esc(tr305('visaDocQr')) + '</button>';
    h += '</div>';
    if(ds.length){
      h += '<ul class="v305vlist">';
      for(var i = 0; i < ds.length; i++){
        h += '<li><span class="v305vnm">📎 ' + esc(String(ds[i].title || ds[i].name || tr305('visaDocTitle'))) + '</span>'
          + '<button type="button" class="v305vdel" data-v305-visa-del="' + esc(String(ds[i].id)) + '" aria-label="' + esc(tr305('v290Close')) + '">🗑</button></li>';
      }
      h += '</ul>';
      h += '<p class="v305vlinked">' + esc(tr305('visaDocLinked', { n:String(ds.length) })) + '</p>';
    } else {
      h += '<p class="v305vn">' + esc(tr305('visaDocNone')) + '</p>';
    }
    h += '</div>';
    return h;
  }
  function v305VisaTag(id, title){
    if(!id) return false;
    try{
      var m = JSON.parse(localStorage.getItem(META_KEY) || '{}') || {};
      if(!m.entryDocs || typeof m.entryDocs.length !== 'number') m.entryDocs = [];
      for(var i = 0; i < m.entryDocs.length; i++){
        if(String(m.entryDocs[i].id) === String(id)){
          m.entryDocs[i].title = title; m.entryDocs[i].visa = true;
          m.entryDocs[i].updatedAt = (typeof Date !== 'undefined' && Date.now) ? Date.now() : 0;
          break;
        }
      }
      m.updatedAt = (typeof Date !== 'undefined' && Date.now) ? Date.now() : 0;
      localStorage.setItem(META_KEY, JSON.stringify(m));
    }catch(e){}
    try{ if(window.jb171 && typeof window.jb171.paintEntryDocs === 'function') window.jb171.paintEntryDocs(); }catch(e2){}
    try{ if(window.jb171 && typeof window.jb171.viewerIsOpen === 'function' && window.jb171.viewerIsOpen() && typeof window.jb171.viewerPaint === 'function') window.jb171.viewerPaint(); }catch(e3){}
    return true;
  }
  function v305VisaPdfCard(name){
    try{
      if(typeof document === 'undefined' || !document.createElement) return '';
      var cv = document.createElement('canvas'); cv.width = 800; cv.height = 1120;
      var cx = cv.getContext ? cv.getContext('2d') : null; if(!cx) return '';
      cx.fillStyle = '#FFF8EC'; cx.fillRect(0, 0, 800, 1120);
      cx.strokeStyle = '#FF7A1A'; cx.lineWidth = 10; cx.strokeRect(20, 20, 760, 1080);
      cx.fillStyle = '#FF7A1A'; cx.font = 'bold 96px sans-serif'; cx.textAlign = 'center';
      cx.fillText('🌐', 400, 300);
      cx.fillStyle = '#3a2410'; cx.font = 'bold 44px sans-serif';
      cx.fillText(tr305('visaDocPdfCard'), 400, 420);
      cx.font = 'bold 30px sans-serif'; cx.fillStyle = '#8a5a2b';
      cx.fillText(String(name || 'visa.pdf').slice(0, 42), 400, 500);
      cx.font = 'bold 28px sans-serif'; cx.fillStyle = '#15803d';
      cx.fillText(tr305('visaDocPdfStored'), 400, 580);
      return String(cv.toDataURL('image/png') || '');
    }catch(e){ return ''; }
  }
  function v305VisaHandle(file, mode){
    if(!file) return false;
    var name = String(file.name || '');
    var isPdf = (String(file.type || '').toLowerCase().indexOf('pdf') >= 0) || /\.pdf$/i.test(name);
    var jb = window.jb171, j169 = window.jb169;
    if(!jb || typeof jb.entryAdd !== 'function' || !j169 || typeof j169.readFile !== 'function'){ toast238(tr305('visaDocFail')); return false; }
    j169.readFile(file, function(dataUrl){
      if(!dataUrl){ toast238(tr305('visaDocFail')); return; }
      var title = tr305('visaDocTitle') + (name ? (' · ' + name) : '');
      if(isPdf){
        var card = v305VisaPdfCard(name);
        var idp = jb.entryAdd(card || dataUrl, title, card ? 'image/png' : 'application/pdf');
        try{ if(idp && j169.idb && typeof j169.idb.put === 'function') j169.idb.put('visadoc:' + idp, { dataUrl:dataUrl, name:name, mime:'application/pdf' }); }catch(e0){}
        v305VisaTag(idp, title);
      } else {
        var nm = (mode === 'qr' ? 'QR ' : '') + (name || 'visa');
        var id2 = jb.entryAdd(dataUrl, nm, String(file.type || 'image/jpeg'));
        v305VisaTag(id2, (mode === 'qr' ? '🔲 ' : '') + title);
      }
      toast238(tr305('visaDocSaved'));
      try{ if(window.v290SavedToast) window.v290SavedToast(); }catch(eS){}
      try{ if(window.v238PreTripRefresh) window.v238PreTripRefresh(); }catch(e1){}
      try{ v238PaintInline(); }catch(e2){}
      if(typeof window !== 'undefined' && window.console && console.log){ try{ console.log('v305 visa linked', title); }catch(e3){} }
    });
    return true;
  }
  function v305VisaUndoInPlace(){
    var md = gid('v238PreTripModal'), pf = gid('v205PrepFolder'), pp = gid('v205PrepPanel');
    var wasModal = !!(md && !md.hidden);
    var wasPanel = !!(pp && pp.classList && pp.classList.contains('open'));
    markVisa(false, true);
    if(wasModal && md){
      try{ md.hidden = false; v238PreTripPaint(); }catch(e0){}
    }
    if(wasPanel && pp){
      try{ pp.classList.add('open'); pp.setAttribute('aria-hidden', 'false'); }catch(e1){}
      try{ if(pf) pf.classList.add('open'); }catch(e2){}
      try{ v238PaintInline(); }catch(e3){}
    }
    try{ toast238(tr305('visaUndoStay')); }catch(e4){}
    return true;
  }
  function v305VisaCss(){
    try{
      if(typeof document === 'undefined' || gid('v305pStyle')) return false;
      var st = document.createElement('style'); st.id = 'v305pStyle';
      st.textContent = '.v305visabox{margin:8px 0 2px;padding:9px 10px;border:1.5px dashed #2FA36B;border-radius:12px;background:#ECFDF5;color:#0f2a1e}'
        + 'html[data-theme="dark"] .v305visabox{background:#14342a;color:#e6f6ee;border-color:#34c38a}'
        + '.v305vtitle{margin:0 0 6px;font-size:12px;font-weight:900}'
        + '.v305vbtns{display:flex;flex-wrap:wrap;gap:5px}'
        + '.v305vb{flex:1 1 110px;min-height:38px;padding:5px 8px;border:1.5px solid #2FA36B;border-radius:10px;background:#fff;color:#166534;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer;line-height:1.25}'
        + 'html[data-theme="dark"] .v305vb{background:#1d4335;color:#d1fae5;border-color:#34c38a}'
        + '.v305vlist{list-style:none;margin:6px 0 0;padding:0}'
        + '.v305vlist li{display:flex;align-items:center;gap:6px;padding:4px 0;font-size:12px;font-weight:800}'
        + '.v305vnm{flex:1 1 auto;min-width:0;overflow-wrap:anywhere}'
        + '.v305vdel{flex:0 0 auto;min-height:32px;padding:0 8px;border:1px solid rgba(220,38,38,.45);border-radius:9px;background:rgba(220,38,38,.08);color:#b91c1c;cursor:pointer}'
        + '.v305vn,.v305vlinked{margin:6px 0 0;font-size:11px;font-weight:800;line-height:1.45}'
        + '.v305vlinked{color:#15803d}'
        + 'html[data-theme="dark"] .v305vlinked{color:#86efac}';
      (document.head || document.documentElement).appendChild(st);
      return true;
    }catch(e){ return false; }
  }
  function v305VisaWire(){
    if(v305VisaBound || typeof document === 'undefined' || !document.addEventListener) return false;
    v305VisaBound = true;
    v305VisaCss();
    function mkInput(id, accept, capture){
      try{
        var inp = gid(id); if(inp) return inp;
        inp = document.createElement('input'); inp.type = 'file'; inp.id = id; inp.accept = accept; inp.hidden = true;
        if(capture) inp.setAttribute('capture', capture);
        inp.setAttribute('data-v305-visa-in', id);
        document.body.appendChild(inp);
        inp.addEventListener('change', function(){
          var f = inp.files && inp.files[0];
          try{ inp.value = ''; }catch(e0){}
          if(!f) return;
          var mode = (id === 'v305VisaCamInput') ? 'cam' : ((id === 'v305VisaQrInput') ? 'qr' : 'file');
          v305VisaHandle(f, mode);
        });
        return inp;
      }catch(e){ return null; }
    }
    mkInput('v305VisaCamInput', 'image/*', 'environment');
    mkInput('v305VisaFileInput', 'image/*,application/pdf', '');
    mkInput('v305VisaQrInput', 'image/*', '');
    document.addEventListener('click', function(ev){
      var n = ev && ev.target, d = 0;
      while(n && d < 8){
        try{
          if(n.getAttribute){
            var act = n.getAttribute('data-v305-visa');
            if(act){
              if(ev && ev.preventDefault) ev.preventDefault();
              var id = (act === 'cam') ? 'v305VisaCamInput' : ((act === 'qr') ? 'v305VisaQrInput' : 'v305VisaFileInput');
              var inp = gid(id) || mkInput(id, (act === 'file') ? 'image/*,application/pdf' : 'image/*', (act === 'cam') ? 'environment' : '');
              if(inp){ try{ inp.value = ''; }catch(e0){} inp.click(); }
              return;
            }
            var del = n.getAttribute('data-v305-visa-del');
            if(del != null && del !== ''){
              if(ev && ev.preventDefault) ev.preventDefault(); if(ev && ev.stopPropagation) ev.stopPropagation();
              try{ if(window.jb171 && typeof window.jb171.entryDel === 'function') window.jb171.entryDel(del); }catch(e1){}
              try{ if(window.v238PreTripRefresh) window.v238PreTripRefresh(); }catch(e2){}
              try{ v238PaintInline(); }catch(e3){}
              return;
            }
          }
        }catch(e4){}
        n = n.parentNode; d++;
      }
    }, false);
    return true;
  }
  try{ v305VisaWire(); }catch(eW305v){}
  try{
    if(typeof window !== 'undefined'){
      window.v305VisaAttachHtml = v305VisaAttachHtml;
      window.v305VisaDocs = v305VisaDocs;
      window.v305VisaTag = v305VisaTag;
      window.v305VisaHandle = v305VisaHandle;
      window.v305VisaUndoInPlace = v305VisaUndoInPlace;
      window.v305VisaPdfCard = v305VisaPdfCard;
    }
  }catch(eX305v){}

})();

try{ if(typeof window !== "undefined"){ window.jb290Loaded && window.jb290Loaded("prep"); } }catch(e){}
