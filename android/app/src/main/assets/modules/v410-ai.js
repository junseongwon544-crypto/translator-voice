/* =====================================================================
   v410 June bee (1.0.210 / 410 → v412 1.0.212 / 412 패치 포함) — 오너 모드 토글 · 116번 Soft Hold UI · 사장님 AI 음성 비서 · 무터치 음성 예약 + 클룩 fallback
   · v412 ① 131번 음성 인식 오류 안내 세분화 — srError 코드별(권한 / 무음 / 네트워크 / 바쁨 / 미지원) 안내 분리 · 빈 srFinal 은 무음 안내 · stopVoice() 가 듣고 있어요 힌트를 정리(방금 찍은 오류 힌트는 유지)
   · v412 ② 132번 사장님 AI 음성 확인(TTS + 무터치) — 음성 요청 → 확인 카드 + TTS 낭독(요청 요약 + "수락을 원하시면 확인이라고 말씀해 주세요. 거절을 원하시면 취소라고 말씀해 주세요.") → 마이크 자동 재오픈 → 말로 확인/취소(7개 국어) → 자동 적용/취소 + 결과 TTS · 무음 1회 재질문 후 수동 버튼 안내 · 버튼/닫기 시 즉시 정리
   ---------------------------------------------------------------------
   · ① HoneyWay [가] 설정 시트 상단 [오너 모드] 토글 (기본값 OFF · localStorage jb410_owner_mode_on)
        · OFF: 사장님/직원 계정이어도 일반 여행자 화면 — 포스 창 · 하단 작업 표시줄 · [내 가게 관리] 등 숨김
        · ON : 기존 v408/v409 의 포스 창 · 작업 표시줄 · 오너 기능 그대로
        · window.jb410OwnerMode.isOn() 을 v400 / v402 / v389 가 게이트로 읽는다
   · ② 116번 (워커 v92 Soft Hold · autoConfirm) UI
        · 오너 [1. 기본 정보] 탭 [즉시 자동 확정] 토글 (#v410AutoConfirmBox) → PATCH /owner/shop {shopId, autoConfirm}
        · 예약 현황 카드(.v389Bk) · 내 예약 카드(.v394BkCard) · 예약방 카드에 배지
             requested/counter_proposed + holdExpiresAt : 20분 임시 자리 확보 · N분 남음 / 응답 마감 5분 전(holdReminded)
             expired (cancelReason auto_timeout_20m)   : 20분 무응답 자동 취소 + 예약방 대안 시간 칩(alternatives[])
             autoConfirmed === true                    : 자동 확정
        · 대안 시간 칩 탭 → 해당 날짜·시간으로 재예약 화면(1단계 예약 확인 시트) 이동
   · ③ 사장님 [AI] + [?] 음성 비서 (오너 모드 ON 포스 창 하단 작업 표시줄)
        · [?] 사용법 카드 5개 · [AI] 음성(네이티브 STT 브리지 / Web Speech 폴백) + 텍스트 입력
        · 로컬 규칙 파서 → 실행 전 확인 카드(변경 내용 요약 + [취소] + [적용]) → [적용] 탭에만 실제 API
             예약 시간/날짜/인원/품목/메모 변경 → POST /owner/bookings/:bookingId/modify (v92 확정 계약)
             예약 수락/거절 → POST /bookings/:id/action {action:'accept'|'reject'} (기존 계약)
             autoConfirm / heroEffectV2 / heroMood / closedDates → PATCH /owner/shop (v92 확정 계약)
   · ④ HoneyWay 상단 [음성 예약] — 로컬 파서로 지역·카테고리·날짜·시간·인원 추출
        · 입점 가게(/shops 로드 목록) 매칭 → 가게 카드 + [예약 확인하기] → v409 2단계 규정 확인 창 흐름
        · 매칭 0곳 → 클룩 공식 제휴 검색 링크 카드 fallback (기존 jb380.klook.url · AID 150406 · 링크 지어내지 않음)
   ---------------------------------------------------------------------
   · ES5 · index.html 무증가 — v347-gems.js 끝 v410-loader 가 v408-ux.js 다음에 불러온다.
   · 신규 API: window.jb410 · window.jb410OwnerMode
   · 결제 없음 · 실서버 쓰기는 [적용] 탭 이후에만
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window === 'undefined') return;
  if (window.jb410) return;

  var VERSION = 412;
  var WORKER = 'https://june-bee-ai.junseongwon544.workers.dev';
  var LS_OWNER = 'jb410_owner_mode_on';
  var LANG7 = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];

  function el(id) { try { return document.getElementById(id); } catch (e) { return null; } }
  function qs(s, r) { try { return (r || document).querySelector(s); } catch (e) { return null; } }
  function qsa(s, r) { try { return Array.prototype.slice.call((r || document).querySelectorAll(s)); } catch (e) { return []; } }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function toast(m) {
    try { if (typeof window.jb397Toast === 'function') { window.jb397Toast(m); return; } } catch (e0) { }
    try { if (typeof window.v215Toast === 'function') { window.v215Toast(m); return; } } catch (e1) { }
    try { if (window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.toast) { JB_CH3_MESSENGER.toast(m); return; } } catch (e2) { }
    try { if (typeof window.toast === 'function') { window.toast(m); return; } } catch (e3) { }
  }
  function pad2(n) { return (n < 10 ? '0' : '') + n; }
  function ymd(d) { return d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate()); }
  function addDays(d, n) { var x = new Date(d.getTime()); x.setDate(x.getDate() + n); return x; }
  function todayYmd() { return ymd(new Date()); }
  function parseYmd(s) { var p = String(s || '').split('-'); if (p.length !== 3) return null; var d = new Date(Number(p[0]), Number(p[1]) - 1, Number(p[2])); if (isNaN(d.getTime())) return null; return d; }
  function mmdd(s) { var d = parseYmd(s); return d ? pad2(d.getMonth() + 1) + '/' + pad2(d.getDate()) : String(s || ''); }

  /* =====================================================================
     7개 국어 문구 (ko/en/ja/zh/th/vi/es · 비한국어 한글 0 · 이모티콘 0)
     ===================================================================== */
  var T = {
    ownerMode: { ko: '오너 모드', en: 'Owner mode', ja: 'オーナーモード', zh: '店主模式', th: 'โหมดเจ้าของร้าน', vi: 'Chế độ chủ quán', es: 'Modo dueño', ru:'Режим владельца' },
    ownerModeDesc: { ko: '사장님·직원 계정 전용 · 끄면 일반 여행자 화면으로 보여요', en: 'For owner and staff accounts only · Turn off to see the normal traveler screen', ja: 'オーナー・スタッフのアカウント専用 · オフにすると一般の旅行者画面になります', zh: '仅限店主和员工账号 · 关闭后显示普通旅行者界面', th: 'สำหรับบัญชีเจ้าของร้านและพนักงานเท่านั้น · ปิดแล้วจะแสดงหน้าผู้เดินทางทั่วไป', vi: 'Chỉ dành cho tài khoản chủ quán và nhân viên · Tắt đi sẽ hiển thị màn hình du khách thường', es: 'Solo para cuentas de dueño y personal · Si lo apagas verás la pantalla normal de viajero', ru:'Только для учетных записей владельцев и сотрудников · Выключите, чтобы увидеть обычный экран путешественника.' },
    ownerLocked: { ko: '사장님 계정으로 로그인하면 오너 모드를 켤 수 있어요', en: 'Sign in with an owner account to turn on owner mode', ja: 'オーナーアカウントでログインするとオーナーモードをオンにできます', zh: '用店主账号登录后可以开启店主模式', th: 'เข้าสู่ระบบด้วยบัญชีเจ้าของร้านเพื่อเปิดโหมดเจ้าของร้าน', vi: 'Đăng nhập bằng tài khoản chủ quán để bật chế độ chủ quán', es: 'Inicia sesión con una cuenta de dueño para activar el modo dueño', ru:'Войдите в систему с учетной записью владельца, чтобы включить режим владельца.' },
    ownerToastOn: { ko: '오너 모드를 켰어요 · 포스 창과 작업 표시줄을 보여 드려요', en: 'Owner mode is on · Showing the POS windows and taskbar', ja: 'オーナーモードをオンにしました · レジ画面とタスクバーを表示します', zh: '已开启店主模式 · 显示收银窗口和任务栏', th: 'เปิดโหมดเจ้าของร้านแล้ว · แสดงหน้าต่างแคชเชียร์และแถบงาน', vi: 'Đã bật chế độ chủ quán · Hiển thị cửa sổ thu ngân và thanh tác vụ', es: 'Modo dueño activado · Se muestran las ventanas de caja y la barra de tareas', ru:'Режим владельца включен · Отображаются окна POS и панель задач' },
    ownerToastOff: { ko: '오너 모드를 껐어요 · 일반 여행자 화면으로 보여요', en: 'Owner mode is off · Showing the normal traveler screen', ja: 'オーナーモードをオフにしました · 一般の旅行者画面を表示します', zh: '已关闭店主模式 · 显示普通旅行者界面', th: 'ปิดโหมดเจ้าของร้านแล้ว · แสดงหน้าผู้เดินทางทั่วไป', vi: 'Đã tắt chế độ chủ quán · Hiển thị màn hình du khách thường', es: 'Modo dueño desactivado · Se muestra la pantalla normal de viajero', ru:'Режим владельца отключен · Отображается обычный экран путешественника.' },
    on: { ko: '켜짐', en: 'On', ja: 'オン', zh: '开', th: 'เปิด', vi: 'Bật', es: 'Activado', ru:'На' },
    off: { ko: '꺼짐', en: 'Off', ja: 'オフ', zh: '关', th: 'ปิด', vi: 'Tắt', es: 'Desactivado', ru:'Выключенный' },
    autoConfirm: { ko: '즉시 자동 확정', en: 'Instant auto-confirm', ja: '即時自動確定', zh: '立即自动确认', th: 'ยืนยันทันทีอัตโนมัติ', vi: 'Tự động xác nhận ngay', es: 'Confirmación automática inmediata', ru:'Мгновенное автоподтверждение' },
    autoConfirmDesc: { ko: '켜면 예약 요청이 들어오자마자 바로 확정돼요 · 끄면 20분 안에 응답해야 해요', en: 'When on, booking requests are confirmed right away · When off, you have 20 minutes to reply', ja: 'オンにすると予約リクエストがすぐに確定します · オフにすると20分以内に返答が必要です', zh: '开启后预约请求会立即确认 · 关闭后需在20分钟内回复', th: 'เปิดแล้วคำขอจองจะได้รับการยืนยันทันที · ปิดแล้วต้องตอบกลับภายใน 20 นาที', vi: 'Bật thì yêu cầu đặt chỗ được xác nhận ngay · Tắt thì phải trả lời trong 20 phút', es: 'Si está activado, las solicitudes se confirman al instante · Si está desactivado, tienes 20 minutos para responder', ru:'Если включено, запросы на бронирование подтверждаются сразу · Если выключено, у вас есть 20 минут, чтобы ответить' },
    autoConfirmOn: { ko: '즉시 자동 확정을 켰어요', en: 'Instant auto-confirm is on', ja: '即時自動確定をオンにしました', zh: '已开启立即自动确认', th: 'เปิดการยืนยันทันทีอัตโนมัติแล้ว', vi: 'Đã bật tự động xác nhận ngay', es: 'Confirmación automática inmediata activada', ru:'Мгновенное автоподтверждение включено' },
    autoConfirmOff: { ko: '즉시 자동 확정을 껐어요 · 예약 요청은 20분 안에 응답해요', en: 'Instant auto-confirm is off · Reply to requests within 20 minutes', ja: '即時自動確定をオフにしました · 予約リクエストは20分以内に返答します', zh: '已关闭立即自动确认 · 预约请求需在20分钟内回复', th: 'ปิดการยืนยันทันทีอัตโนมัติแล้ว · ตอบกลับคำขอจองภายใน 20 นาที', vi: 'Đã tắt tự động xác nhận ngay · Hãy trả lời yêu cầu trong 20 phút', es: 'Confirmación automática inmediata desactivada · Responde a las solicitudes en 20 minutos', ru:'Мгновенное автоподтверждение отключено · Ответ на запросы в течение 20 минут' },
    autoConfirmFail: { ko: '자동 확정 설정을 저장하지 못했어요', en: 'Could not save the auto-confirm setting', ja: '自動確定の設定を保存できませんでした', zh: '无法保存自动确认设置', th: 'บันทึกการตั้งค่ายืนยันอัตโนมัติไม่สำเร็จ', vi: 'Không lưu được cài đặt tự động xác nhận', es: 'No se pudo guardar el ajuste de confirmación automática', ru:'Не удалось сохранить настройку автоподтверждения.' },
    bdgHold: { ko: '20분 임시 자리 확보', en: 'Seat held for 20 min', ja: '20分仮押さえ', zh: '保留座位20分钟', th: 'กันที่นั่งไว้ 20 นาที', vi: 'Giữ chỗ 20 phút', es: 'Asiento retenido 20 min', ru:'Сидение удерживалось 20 мин.' },
    bdgHoldRemind: { ko: '응답 마감 5분 전', en: '5 min left to reply', ja: '返答締切5分前', zh: '距回复截止5分钟', th: 'เหลือ 5 นาทีในการตอบกลับ', vi: 'Còn 5 phút để trả lời', es: 'Quedan 5 min para responder', ru:'на ответ осталось 5 минут' },
    bdgHoldMin: { ko: '{n}분 남음', en: '{n} min left', ja: '残り{n}分', zh: '剩余{n}分钟', th: 'เหลือ {n} นาที', vi: 'Còn {n} phút', es: 'Quedan {n} min', ru:'{n} осталось минута' },
    bdgExpired: { ko: '20분 무응답 자동 취소', en: 'Auto-cancelled after 20 min', ja: '20分無応答で自動キャンセル', zh: '20分钟无回复自动取消', th: 'ยกเลิกอัตโนมัติหลังไม่ตอบ 20 นาที', vi: 'Tự động hủy sau 20 phút không phản hồi', es: 'Cancelada automáticamente tras 20 min sin respuesta', ru:'Автоматически отменяется через 20 минут' },
    bdgAuto: { ko: '자동 확정', en: 'Auto-confirmed', ja: '自動確定', zh: '自动确认', th: 'ยืนยันอัตโนมัติ', vi: 'Tự động xác nhận', es: 'Confirmada automáticamente', ru:'Автоматически подтверждено' },
    bdgAlt: { ko: '대안 시간', en: 'Other times', ja: '代わりの時間', zh: '其他时间', th: 'เวลาอื่น', vi: 'Giờ khác', es: 'Otros horarios', ru:'В другое время' },
    bdgModified: { ko: '예약 변경됨', en: 'Booking changed', ja: '予約変更済み', zh: '预约已修改', th: 'แก้ไขการจองแล้ว', vi: 'Đã thay đổi lịch hẹn', es: 'Reserva modificada', ru:'Бронирование изменено' },
    aiTitle: { ko: '사장님 음성 비서', en: 'Owner voice assistant', ja: 'オーナー音声アシスタント', zh: '店主语音助手', th: 'ผู้ช่วยเสียงเจ้าของร้าน', vi: 'Trợ lý giọng nói chủ quán', es: 'Asistente de voz del dueño', ru:'Голосовой помощник владельца' },
    aiSub: { ko: '말하거나 입력하면 바꿀 내용을 먼저 보여 드려요 · [적용]을 눌러야 바뀌어요', en: 'Say or type a command and we show the change first · Tap Apply to make it happen', ja: '話すか入力すると変更内容を先に表示します · [適用]を押すと変更されます', zh: '说话或输入后会先显示要改的内容 · 按[应用]才会改动', th: 'พูดหรือพิมพ์แล้วจะแสดงสิ่งที่จะเปลี่ยนแปลงก่อน · ต้องกด [ใช้งาน] ก่อนจึงจะเปลี่ยน', vi: 'Nói hoặc nhập rồi chúng tôi sẽ hiện thay đổi trước · Nhấn [Áp dụng] mới thực hiện', es: 'Habla o escribe y te mostramos el cambio primero · Pulsa [Aplicar] para hacerlo', ru:'Скажите или введите команду, и мы сначала покажем изменение · Нажмите «Применить», чтобы оно произошло.' },
    aiPh: { ko: '예: 오늘 오후 3시 예약 4시로 바꿔 줘', en: 'e.g. Move today 3 PM booking to 4 PM', ja: '例: 今日の午後3時の予約を4時に変更して', zh: '例：把今天下午3点的预约改成4点', th: 'เช่น เปลี่ยนการจองวันนี้บ่าย 3 โมงเป็น 4 โมง', vi: 'Ví dụ: Đổi lịch hẹn 3 giờ chiều hôm nay sang 4 giờ', es: 'Ej.: Cambia la reserva de hoy a las 3 p. m. a las 4 p. m.', ru:'например Перенести сегодняшнее бронирование с 15:00 на 16:00.' },
    aiMic: { ko: '말하기', en: 'Speak', ja: '話す', zh: '说话', th: 'พูด', vi: 'Nói', es: 'Hablar', ru:'Говорить' },
    aiListening: { ko: '듣고 있어요 · 말씀해 주세요', en: 'Listening · Please speak', ja: '聞いています · 話してください', zh: '正在听 · 请说', th: 'กำลังฟัง · พูดได้เลย', vi: 'Đang nghe · Mời bạn nói', es: 'Escuchando · Habla por favor', ru:'Аудирование · Пожалуйста, говорите' },
    aiSend: { ko: '확인', en: 'Check', ja: '確認', zh: '确认', th: 'ตรวจสอบ', vi: 'Kiểm tra', es: 'Comprobar', ru:'Проверять' },
    aiExamplesTitle: { ko: '이렇게 말해 보세요', en: 'Try saying', ja: 'こんなふうに話してみてください', zh: '可以这样说', th: 'ลองพูดแบบนี้', vi: 'Thử nói như sau', es: 'Prueba a decir', ru:'Попробуйте сказать' },
    aiEx1: { ko: '오늘 오후 3시 예약 4시로 바꿔 줘', en: 'Move the 3 PM booking today to 4 PM', ja: '今日の午後3時の予約を4時に変更して', zh: '把今天下午3点的预约改成4点', th: 'เปลี่ยนการจองวันนี้บ่าย 3 โมงเป็น 4 โมง', vi: 'Đổi lịch hẹn 3 giờ chiều hôm nay sang 4 giờ', es: 'Cambia la reserva de hoy a las 3 p. m. a las 4 p. m.', ru:'Перенесите бронирование сегодня с 15:00 на 16:00.' },
    aiEx2: { ko: '내일 휴무 처리해 줘', en: 'Mark tomorrow as closed', ja: '明日を休業にして', zh: '把明天设为休息日', th: 'ตั้งพรุ่งนี้เป็นวันหยุด', vi: 'Đánh dấu ngày mai nghỉ', es: 'Marca mañana como cerrado', ru:'Отметить завтра как закрытое' },
    aiEx3: { ko: '3번 예약 수락해 줘', en: 'Accept booking number 3', ja: '3番の予約を承認して', zh: '接受第3个预约', th: 'ยอมรับการจองลำดับที่ 3', vi: 'Chấp nhận đặt chỗ số 3', es: 'Acepta la reserva número 3', ru:'Принять бронирование номер 3' },
    aiEx4: { ko: '전환 효과 커튼으로 바꿔 줘', en: 'Change the photo effect to curtain', ja: '切り替え効果をカーテンに変更して', zh: '把切换效果改成幕帘', th: 'เปลี่ยนเอฟเฟกต์เป็นม่าน', vi: 'Đổi hiệu ứng sang rèm', es: 'Cambia el efecto a cortina', ru:'Измените фотоэффект на занавес.' },
    aiEx5: { ko: '분위기 웜으로 바꿔 줘', en: 'Change the mood to warm', ja: '雰囲気をウォームに変更して', zh: '把氛围改成暖色', th: 'เปลี่ยนโทนเป็นอบอุ่น', vi: 'Đổi không khí sang ấm', es: 'Cambia el ambiente a cálido', ru:'Измените настроение на теплое' },
    aiPlanTitle: { ko: '변경 내용', en: 'Changes', ja: '変更内容', zh: '变更内容', th: 'รายการเปลี่ยนแปลง', vi: 'Nội dung thay đổi', es: 'Cambios', ru:'Изменения' },
    aiCancel: { ko: '취소', en: 'Cancel', ja: 'キャンセル', zh: '取消', th: 'ยกเลิก', vi: 'Hủy', es: 'Cancelar', ru:'Отмена' },
    aiApply: { ko: '적용', en: 'Apply', ja: '適用', zh: '应用', th: 'ใช้งาน', vi: 'Áp dụng', es: 'Aplicar', ru:'Применять' },
    aiApplied: { ko: '적용했어요', en: 'Applied', ja: '適用しました', zh: '已应用', th: 'ใช้งานแล้ว', vi: 'Đã áp dụng', es: 'Aplicado', ru:'Применяемый' },
    aiFailed: { ko: '적용하지 못했어요', en: 'Could not apply', ja: '適用できませんでした', zh: '应用失败', th: 'ใช้งานไม่สำเร็จ', vi: 'Không áp dụng được', es: 'No se pudo aplicar', ru:'Не удалось подать заявку' },
    aiNoVoice: { ko: '이 기기에서는 음성 입력을 쓸 수 없어요 · 아래에 입력해 주세요', en: 'Voice input is not available on this device · Please type below', ja: 'この端末では音声入力が使えません · 下に入力してください', zh: '此设备无法使用语音输入 · 请在下方输入', th: 'อุปกรณ์นี้ใช้การป้อนด้วยเสียงไม่ได้ · พิมพ์ด้านล่าง', vi: 'Thiết bị này không dùng được nhập bằng giọng nói · Hãy nhập bên dưới', es: 'La entrada de voz no está disponible en este dispositivo · Escribe abajo', ru:'Голосовой ввод недоступен на этом устройстве · Введите текст ниже' },
    aiMicDenied: { ko: '마이크 권한이 필요해요', en: 'Microphone permission is needed', ja: 'マイクの権限が必要です', zh: '需要麦克风权限', th: 'ต้องอนุญาตไมโครโฟน', vi: 'Cần quyền micrô', es: 'Se necesita permiso de micrófono', ru:'Требуется разрешение на микрофон' },
    aiNoSpeech: { ko: '아무 말도 들리지 않았어요 · 다시 말해 주세요', en: 'I heard nothing · Please say it again', ja: '何も聞こえませんでした · もう一度話してください', zh: '没有听到声音 · 请再说一次', th: 'ไม่ได้ยินเสียง · โปรดพูดอีกครั้ง', vi: 'Không nghe được gì · Hãy nói lại', es: 'No se oyó nada · Vuelve a hablar', ru:'Я ничего не слышал · Пожалуйста, повторите это еще раз' },
    aiNetErr: { ko: '음성 인식 연결이 불안정해요 · 다시 말해 주세요', en: 'The voice recognition connection is unstable · Please say it again', ja: '音声認識の接続が不安定です · もう一度話してください', zh: '语音识别连接不稳定 · 请再说一次', th: 'การเชื่อมต่อการรู้จำเสียงไม่เสถียร · โปรดพูดอีกครั้ง', vi: 'Kết nối nhận dạng giọng nói không ổn định · Hãy nói lại', es: 'La conexión de reconocimiento de voz es inestable · Vuelve a hablar', ru:'Соединение для распознавания голоса нестабильно · Повторите, пожалуйста.' },
    aiMicBusy: { ko: '음성 인식이 잠시 바빠요 · 잠시 후 다시 말해 주세요', en: 'Voice recognition is busy · Please try again in a moment', ja: '音声認識が一時的に混み合っています · 少し後でもう一度話してください', zh: '语音识别暂时繁忙 · 请稍后再说一次', th: 'การรู้จำเสียงไม่ว่างชั่วคราว · โปรดพูดอีกครั้งในอีกสักครู่', vi: 'Nhận dạng giọng nói đang bận · Hãy nói lại sau giây lát', es: 'El reconocimiento de voz está ocupado · Vuelve a hablar en un momento', ru:'Распознавание голоса занято · Повторите попытку через минуту.' },
    aiTtsAsk: { ko: '수락을 원하시면 확인이라고 말씀해 주세요. 거절을 원하시면 취소라고 말씀해 주세요.', en: 'Say confirm to accept, or cancel to decline.', ja: '承諾する場合は確認、お断りする場合はキャンセルとお話しください。', zh: '要接受请说确认，要拒绝请说取消。', th: 'หากต้องการยอมรับ ให้พูดว่ายืนยัน หากต้องการปฏิเสธ ให้พูดว่ายกเลิก', vi: 'Nếu muốn chấp nhận, hãy nói xác nhận. Nếu muốn từ chối, hãy nói hủy.', es: 'Di confirmar para aceptar, o cancelar para rechazar.', ru:'Скажите «Подтвердить», чтобы принять, или «Отменить», чтобы отклонить.' },
    aiVoiceWait: { ko: '말로 \'확인\' 또는 \'취소\'라고 말해 주세요', en: 'Say \'confirm\' or \'cancel\' out loud', ja: '「確認」または「キャンセル」と話してください', zh: '请说“确认”或“取消”', th: 'พูดว่า \'ยืนยัน\' หรือ \'ยกเลิก\' ออกเสียง', vi: 'Hãy nói \'xác nhận\' hoặc \'hủy\' thành tiếng', es: 'Di en voz alta \'confirmar\' o \'cancelar\'', ru:'Скажите вслух «подтвердить» или «отменить».' },
    aiCancelled: { ko: '취소했어요', en: 'Cancelled', ja: 'キャンセルしました', zh: '已取消', th: 'ยกเลิกแล้ว', vi: 'Đã hủy', es: 'Cancelado', ru:'Отменено' },
    aiTapButtons: { ko: '버튼으로 [적용] 또는 [취소]를 눌러 주세요', en: 'Tap Apply or Cancel below', ja: '下の[適用]または[キャンセル]を押してください', zh: '请按下方[应用]或[取消]', th: 'กด [ใช้งาน] หรือ [ยกเลิก] ด้านล่าง', vi: 'Hãy nhấn [Áp dụng] hoặc [Hủy] bên dưới', es: 'Pulsa Aplicar o Cancelar abajo', ru:'Нажмите «Применить» или «Отменить» ниже.' },
    aiEmpty: { ko: '무엇을 바꿀지 말하거나 입력해 주세요', en: 'Say or type what to change', ja: '何を変更するか話すか入力してください', zh: '请说出或输入要改什么', th: 'พูดหรือพิมพ์สิ่งที่จะเปลี่ยน', vi: 'Hãy nói hoặc nhập điều cần thay đổi', es: 'Di o escribe qué cambiar', ru:'Скажите или введите, что изменить' },
    aiNoUnderstand: { ko: '명령을 이해하지 못했어요 · 예시를 눌러 보세요', en: 'I did not understand · Try an example', ja: 'コマンドを理解できませんでした · 例を押してみてください', zh: '没能理解指令 · 试试示例', th: 'ไม่เข้าใจคำสั่ง · ลองกดตัวอย่าง', vi: 'Không hiểu lệnh · Hãy thử ví dụ', es: 'No entendí la orden · Prueba un ejemplo', ru:'Я не понял · Попробуйте пример' },
    aiNoBooking: { ko: '해당하는 예약을 찾지 못했어요', en: 'No matching booking found', ja: '該当する予約が見つかりません', zh: '没找到对应的预约', th: 'ไม่พบการจองที่ตรงกัน', vi: 'Không tìm thấy lịch hẹn phù hợp', es: 'No se encontró una reserva que coincida', ru:'Подходящего бронирования не найдено' },
    aiMultiBooking: { ko: '예약이 여러 건이에요 · 손님 이름이나 시간을 함께 말해 주세요', en: 'Several bookings match · Include the guest name or time', ja: '予約が複数あります · お客様の名前か時間も一緒に話してください', zh: '有多个符合条件的预约 · 请同时说出客人姓名或时间', th: 'มีการจองหลายรายการ · โปรดบอกชื่อลูกค้าหรือเวลาด้วย', vi: 'Có nhiều lịch hẹn · Hãy nói kèm tên khách hoặc giờ', es: 'Hay varias reservas · Indica también el nombre del cliente o la hora', ru:'Несколько бронирований совпадают · Укажите имя гостя или время' },
    aiBadStatus: { ko: '이 예약은 지금 상태에서는 바꿀 수 없어요', en: 'This booking cannot be changed in its current state', ja: 'この予約は現在の状態では変更できません', zh: '该预约目前的状态无法更改', th: 'การจองนี้เปลี่ยนไม่ได้ในสถานะปัจจุบัน', vi: 'Không thể thay đổi lịch hẹn ở trạng thái này', es: 'Esta reserva no se puede cambiar en su estado actual', ru:'Это бронирование не может быть изменено в его текущем состоянии.' },
    aiPlanModify: { ko: '예약 변경', en: 'Change booking', ja: '予約変更', zh: '修改预约', th: 'เปลี่ยนการจอง', vi: 'Thay đổi lịch hẹn', es: 'Cambiar reserva', ru:'Изменить бронирование' },
    aiPlanAccept: { ko: '예약 수락', en: 'Accept booking', ja: '予約を承認', zh: '接受预约', th: 'ยอมรับการจอง', vi: 'Chấp nhận lịch hẹn', es: 'Aceptar reserva', ru:'Принять бронирование' },
    aiPlanReject: { ko: '예약 거절', en: 'Reject booking', ja: '予約を拒否', zh: '拒绝预约', th: 'ปฏิเสธการจอง', vi: 'Từ chối lịch hẹn', es: 'Rechazar reserva', ru:'Отклонить бронирование' },
    aiPlanShop: { ko: '가게 설정 변경', en: 'Change shop setting', ja: '店の設定変更', zh: '修改店铺设置', th: 'เปลี่ยนการตั้งค่าร้าน', vi: 'Đổi cài đặt quán', es: 'Cambiar ajuste del negocio', ru:'Изменить настройки магазина' },
    aiPlanHoliday: { ko: '휴무 지정', en: 'Mark closed', ja: '休業を設定', zh: '设为休息日', th: 'ตั้งวันหยุด', vi: 'Đánh dấu nghỉ', es: 'Marcar cerrado', ru:'Отметить как закрытое' },
    lbDate: { ko: '날짜', en: 'Date', ja: '日付', zh: '日期', th: 'วันที่', vi: 'Ngày', es: 'Fecha', ru:'Дата' },
    lbTime: { ko: '시간', en: 'Time', ja: '時間', zh: '时间', th: 'เวลา', vi: 'Giờ', es: 'Hora', ru:'Время' },
    lbParty: { ko: '인원', en: 'Guests', ja: '人数', zh: '人数', th: 'จำนวนคน', vi: 'Số khách', es: 'Personas', ru:'Гости' },
    lbItem: { ko: '품목', en: 'Item', ja: '項目', zh: '项目', th: 'รายการ', vi: 'Mục', es: 'Artículo', ru:'Элемент' },
    lbNote: { ko: '메모', en: 'Memo', ja: 'メモ', zh: '备注', th: 'บันทึก', vi: 'Ghi chú', es: 'Nota', ru:'Памятка' },
    lbCustomer: { ko: '손님', en: 'Guest', ja: 'お客様', zh: '客人', th: 'ลูกค้า', vi: 'Khách', es: 'Cliente', ru:'Гость' },
    lbBooking: { ko: '예약', en: 'Booking', ja: '予約', zh: '预约', th: 'การจอง', vi: 'Lịch hẹn', es: 'Reserva', ru:'Бронирование' },
    partyN: { ko: '{n}명', en: '{n} guests', ja: '{n}名', zh: '{n}人', th: '{n} คน', vi: '{n} người', es: '{n} pers.', ru:'{n} гостей' },
    helpTitle: { ko: '음성 비서 사용법', en: 'Voice assistant guide', ja: '音声アシスタントの使い方', zh: '语音助手使用方法', th: 'วิธีใช้ผู้ช่วยเสียง', vi: 'Hướng dẫn trợ lý giọng nói', es: 'Guía del asistente de voz', ru:'Голосовой помощник' },
    helpNote: { ko: '실행 전에 항상 확인 카드를 보여 드려요 · [적용]을 눌러야 실제로 바뀌어요 · 결제는 하지 않아요', en: 'We always show a confirm card first · Nothing changes until you tap Apply · No payments are made', ja: '実行前に必ず確認カードを表示します · [適用]を押すと変更されます · 決済は行いません', zh: '执行前一定先显示确认卡 · 按[应用]才会真正改动 · 不会进行支付', th: 'จะแสดงการ์ดยืนยันก่อนเสมอ · ต้องกด [ใช้งาน] จึงจะเปลี่ยนจริง · ไม่มีการชำระเงิน', vi: 'Luôn hiện thẻ xác nhận trước · Phải nhấn [Áp dụng] mới thay đổi · Không thanh toán gì', es: 'Siempre mostramos una tarjeta de confirmación · Solo cambia al pulsar Aplicar · No se realiza ningún pago', ru:'Мы всегда сначала показываем карту подтверждения · Ничего не изменится, пока вы не нажмете «Применить» · Платежи не производятся' },
    close: { ko: '닫기', en: 'Close', ja: '閉じる', zh: '关闭', th: 'ปิด', vi: 'Đóng', es: 'Cerrar', ru:'Закрывать' },
    vbBtn: { ko: '음성 예약', en: 'Voice booking', ja: '音声予約', zh: '语音预约', th: 'จองด้วยเสียง', vi: 'Đặt chỗ bằng giọng nói', es: 'Reserva por voz', ru:'Голосовое бронирование' },
    vbTitle: { ko: '음성 예약', en: 'Voice booking', ja: '音声予約', zh: '语音预约', th: 'จองด้วยเสียง', vi: 'Đặt chỗ bằng giọng nói', es: 'Reserva por voz', ru:'Голосовое бронирование' },
    vbSub: { ko: '가고 싶은 곳을 말하면 입점 가게를 찾아 드려요', en: 'Say where you want to go and we will find partner shops', ja: '行きたい場所を話すと提携店を探します', zh: '说出想去的地方，帮你找入驻店铺', th: 'พูดที่ที่อยากไป แล้วจะค้นหาร้านที่เข้าร่วมให้', vi: 'Nói nơi bạn muốn đến, chúng tôi sẽ tìm quán đối tác', es: 'Di adónde quieres ir y buscaremos comercios asociados', ru:'Скажите, куда вы хотите пойти, и мы найдем магазины-партнеры.' },
    vbPh: { ko: '예: 내일 방콕 스파 2명 오후 3시 예약해 줘', en: 'e.g. Book a Bangkok spa for 2 tomorrow at 3 PM', ja: '例: 明日バンコクのスパを2名で午後3時に予約して', zh: '例：明天曼谷水疗2人下午3点预约', th: 'เช่น จองสปาที่กรุงเทพพรุ่งนี้ 2 คน บ่าย 3 โมง', vi: 'Ví dụ: Đặt spa ở Bangkok ngày mai cho 2 người lúc 3 giờ chiều', es: 'Ej.: Reserva un spa en Bangkok para 2 mañana a las 3 p. m.', ru:'например Забронируйте спа-салон в Бангкоке на двоих завтра в 15:00.' },
    vbGo: { ko: '찾기', en: 'Find', ja: '探す', zh: '查找', th: 'ค้นหา', vi: 'Tìm', es: 'Buscar', ru:'Находить' },
    vbMatchTitle: { ko: '입점 가게를 찾았어요', en: 'Partner shops found', ja: '提携店が見つかりました', zh: '找到入驻店铺了', th: 'พบร้านที่เข้าร่วมแล้ว', vi: 'Đã tìm thấy quán đối tác', es: 'Comercios asociados encontrados', ru:'Найдены магазины-партнеры' },
    vbBook: { ko: '예약 확인하기', en: 'Review booking', ja: '予約を確認する', zh: '去确认预约', th: 'ตรวจสอบการจอง', vi: 'Xem lại đặt chỗ', es: 'Revisar reserva', ru:'Обзор бронирования' },
    vbNoMatch: { ko: '조건에 맞는 입점 가게가 없어요', en: 'No partner shop matches', ja: '条件に合う提携店がありません', zh: '没有符合条件的入驻店铺', th: 'ไม่มีร้านที่เข้าร่วมตรงกับเงื่อนไข', vi: 'Không có quán đối tác phù hợp', es: 'No hay comercio asociado que coincida', ru:'Ни один магазин-партнер не соответствует' },
    vbKlook: { ko: '클룩에서 찾아보기', en: 'Search on Klook', ja: 'Klookで探す', zh: '去Klook找找', th: 'ค้นหาบน Klook', vi: 'Tìm trên Klook', es: 'Buscar en Klook', ru:'Искать на Klook' },
    vbKlookNote: { ko: '클룩 공식 제휴 링크로 이동해요', en: 'Opens the official Klook partner link', ja: 'Klook公式提携リンクを開きます', zh: '打开Klook官方合作链接', th: 'เปิดลิงก์พันธมิตร Klook อย่างเป็นทางการ', vi: 'Mở liên kết đối tác chính thức của Klook', es: 'Abre el enlace de socio oficial de Klook', ru:'Открывает официальную партнерскую ссылку Klook.' },
    vbNeed: { ko: '어디를, 언제, 몇 명인지 말해 주세요 · 예: 내일 방콕 스파 2명 오후 3시', en: 'Tell us where, when and how many · e.g. Bangkok spa, 2 people, tomorrow 3 PM', ja: 'どこで・いつ・何人かを話してください · 例: 明日バンコクのスパ2名午後3時', zh: '请说清去哪、什么时候、几个人 · 例：明天曼谷水疗2人下午3点', th: 'บอกว่าที่ไหน เมื่อไร กี่คน · เช่น สปากรุงเทพพรุ่งนี้ 2 คน บ่าย 3 โมง', vi: 'Hãy nói ở đâu, khi nào, mấy người · Ví dụ: spa Bangkok, 2 người, ngày mai 3 giờ chiều', es: 'Di dónde, cuándo y cuántas personas · Ej.: spa en Bangkok, 2 personas, mañana a las 3 p. m.', ru:'Сообщите нам где, когда и сколько · например. Спа в Бангкоке, 2 человека, завтра в 15:00.' },
    vbGoShop: { ko: '예약 화면으로 이동했어요', en: 'Opening the booking screen', ja: '予約画面に移動しました', zh: '已进入预约界面', th: 'กำลังไปที่หน้าจอง', vi: 'Đã chuyển đến màn hình đặt chỗ', es: 'Abriendo la pantalla de reserva', ru:'Открытие экрана бронирования' },
    vbSearching: { ko: '찾는 중…', en: 'Searching…', ja: '探しています…', zh: '查找中…', th: 'กำลังค้นหา…', vi: 'Đang tìm…', es: 'Buscando…', ru:'Идет поиск…' }
  };

  function uiLang() {
    var lg = '';
    try { lg = String(localStorage.getItem('ui_lang_v1') || ''); } catch (e0) { }
    lg = lg.toLowerCase();
    if (lg.indexOf('-') > 0) lg = lg.split('-')[0];
    for (var i = 0; i < LANG7.length; i++) if (LANG7[i] === lg) return lg;
    return 'ko';
  }
  function tr(key, vars) {
    var row = T[key];
    var s = row ? (row[uiLang()] || row.ko || '') : String(key || '');
    if (vars) { for (var k in vars) { if (Object.prototype.hasOwnProperty.call(vars, k)) s = s.replace('{' + k + '}', String(vars[k])); } }
    return s;
  }

  /* =====================================================================
     상태 · 공통
     ===================================================================== */
  var S = {
    started: false, ownerOn: false,
    aiOpen: false, helpOpen: false, voiceOpen: false,
    listening: false, listenMode: '', rec: null, nativeOn: false, partial: '', listenErr: '',
    plan: null, applying: false, lastResult: '',
    voiceFlow: false, awaitConfirm: false, confirmTried: 0, speaking: false, ttsTimer: 0, ttsTok: 0, lastTts: '', ttsLog: [],
    vbParsed: null, vbMatches: null, vbFallbackUrl: '', vbLoading: false, vbBusy: false,
    sweepAt: 0, lastBadgeSig: ''
  };

  function apiBase() {
    try { if (window.jb381 && window.jb381.API_BASE) return String(window.jb381.API_BASE).replace(/\/+$/, ''); } catch (e0) { }
    try { if (window.jb381 && window.jb381.WORKER_ROOT) return String(window.jb381.WORKER_ROOT).replace(/\/+$/, ''); } catch (e1) { }
    return WORKER;
  }
  function sessionToken() {
    var t = '';
    try { if (window.jb367Auth && typeof window.jb367Auth.session === 'function') t = String(window.jb367Auth.session() || ''); } catch (e0) { }
    if (!t) { try { t = String(window.JB_CH3_SESSION || ''); } catch (e1) { } }
    if (!t) { try { t = String(localStorage.getItem('jb_ch3_session') || localStorage.getItem('jb_ch3_session_v1') || ''); } catch (e2) { } }
    return t;
  }
  function appToken() {
    try { if (window.JB_APP_TOKEN) return String(window.JB_APP_TOKEN); } catch (e0) { }
    try { if (window.AndroidBridge && typeof window.AndroidBridge.appToken === 'function') return String(window.AndroidBridge.appToken() || ''); } catch (e1) { }
    return '';
  }
  function headers() {
    var h = { 'Accept': 'application/json', 'Content-Type': 'application/json' };
    var tk = sessionToken(); if (tk) h['Authorization'] = 'Bearer ' + tk;
    var at = appToken(); if (at) h['X-JB-App-Token'] = at;
    return h;
  }
  function fetchJson(method, path, body) {
    var url = apiBase() + path;
    if (typeof fetch !== 'function') return Promise.resolve({ ok: false, status: 0, error: 'network' });
    try {
      return fetch(url, { method: method, headers: headers(), body: body === undefined ? undefined : JSON.stringify(body) }).then(function (res) {
        var st = (res && res.status) || 0;
        return res.text().then(function (tx) {
          var j = null; try { j = tx ? JSON.parse(tx) : null; } catch (e0) { j = null; }
          if (st >= 200 && st < 300 && (!j || j.ok !== false)) return { ok: true, status: st, data: j || {} };
          return { ok: false, status: st, error: (j && j.error) || ('http_' + st), detail: (j && j.detail) || '', field: (j && j.field) || '' };
        }, function () { return { ok: false, status: st, error: 'http_' + st }; });
      }, function () { return { ok: false, status: 0, error: 'network' }; });
    } catch (e1) { return Promise.resolve({ ok: false, status: 0, error: 'network' }); }
  }
  function O381() { try { return window.jb381 || null; } catch (e) { return null; } }
  function OState() { try { var j = O381(); return (j && j.owner && j.owner.state) ? j.owner.state() : null; } catch (e) { return null; } }
  function W389() { try { return (window.jb389OwnerWin && window.jb389OwnerWin.state) ? window.jb389OwnerWin.state() : null; } catch (e) { return null; } }
  function R381() { try { var j = O381(); return (j && j.book && j.book.state) ? j.book.state() : null; } catch (e) { return null; } }

  /* =====================================================================
     CSS
     ===================================================================== */
  function injectCss() {
    try {
      if (el('v410Css')) return;
      var st = document.createElement('style'); st.id = 'v410Css';
      st.textContent =
        /* ① 오너 모드 OFF — 안전망: 포스 창 · 작업 표시줄 · 오너 전용 버튼 숨김 */
        'html.v410OwnerOff #v402Dock,html.v410OwnerOff #v400HwWin,html.v410OwnerOff #v400ChatWin,html.v410OwnerOff #v400HwPill,html.v410OwnerOff #v400ChatPill,html.v410OwnerOff #v389Win,html.v410OwnerOff #v389Pill,html.v410OwnerOff #v396OwnerFab,html.v410OwnerOff #v381OwnerEntry{display:none !important}' +
        /* ① [가] 시트 상단 [오너 모드] 토글 */
        '.v410OwnerRow{display:flex;align-items:center;gap:10px;width:100%;padding:10px 12px;margin:0 0 10px;border-radius:14px;border:1.5px solid #E3CF92;background:#FFF9E6;box-sizing:border-box;text-align:left}' +
        'html[data-theme="dark"] .v410OwnerRow{background:#2A2A1E;border-color:#7A6A2A}' +
        '.v410OwnerRow .v410OwnerTxt{flex:1;min-width:0;display:flex;flex-direction:column;gap:2px}' +
        '.v410OwnerRow .v410OwnerTxt b{font-size:14px;font-weight:900;color:#2B2110;line-height:1.2}' +
        'html[data-theme="dark"] .v410OwnerRow .v410OwnerTxt b{color:#FDE68A}' +
        '.v410OwnerRow .v410OwnerTxt small{display:block;font-size:11px;font-weight:700;color:#7A6A45;line-height:1.35;word-break:keep-all}' +
        'html[data-theme="dark"] .v410OwnerRow .v410OwnerTxt small{color:#C7B98A}' +
        '.v410Switch{flex:none;position:relative;width:52px;height:30px;border-radius:999px;border:0;background:#CBD5E1;cursor:pointer;padding:0;transition:background .15s}' +
        '.v410Switch::after{content:"";position:absolute;top:3px;left:3px;width:24px;height:24px;border-radius:50%;background:#fff;box-shadow:0 1px 4px rgba(0,0,0,.25);transition:left .15s}' +
        '.v410Switch[aria-checked="true"]{background:#16A34A}' +
        '.v410Switch[aria-checked="true"]::after{left:25px}' +
        '.v410Switch:disabled{opacity:.5;cursor:default}' +
        '.v410OwnerRow.v410Locked{background:rgba(128,128,128,.08);border-color:rgba(128,128,128,.25)}' +
        /* ② [즉시 자동 확정] 토글 박스 */
        '.v410AcBox{display:flex;align-items:center;gap:10px;padding:12px;margin:8px 0 4px;border-radius:14px;border:1.5px solid #E3CF92;background:#FFF9E6;box-sizing:border-box}' +
        'html[data-theme="dark"] .v410AcBox{background:#2A2A1E;border-color:#7A6A2A}' +
        '.v410AcBox .v410AcTxt{flex:1;min-width:0;display:flex;flex-direction:column;gap:2px}' +
        '.v410AcBox .v410AcTxt b{font-size:14px;font-weight:900;color:#2B2110;line-height:1.2}' +
        'html[data-theme="dark"] .v410AcBox .v410AcTxt b{color:#FDE68A}' +
        '.v410AcBox .v410AcTxt small{display:block;font-size:11px;font-weight:700;color:#7A6A45;line-height:1.35;word-break:keep-all}' +
        'html[data-theme="dark"] .v410AcBox .v410AcTxt small{color:#C7B98A}' +
        /* ② 상태 배지 */
        '.v410BkBadges{display:flex;flex-wrap:wrap;gap:5px;padding:4px 10px 6px}' +
        '.v410Bdg{display:inline-flex;align-items:center;gap:4px;min-height:22px;padding:1px 8px;border-radius:999px;font-size:11px;font-weight:900;line-height:1.2;border:1px solid;white-space:nowrap}' +
        '.v410Bdg.hold{background:#EFF6FF;color:#1D4ED8;border-color:#93C5FD}' +
        '.v410Bdg.hold.remind{background:#FEF3C7;color:#92400E;border-color:#F59E0B;border-width:1.5px}' +
        '.v410Bdg.exp{background:#FEE2E2;color:#991B1B;border-color:#FCA5A5}' +
        '.v410Bdg.auto{background:#DCFCE7;color:#166534;border-color:#86EFAC}' +
        '.v410Bdg.mod{background:#EDE9FE;color:#5B21B6;border-color:#C4B5FD}' +
        'html[data-theme="dark"] .v410Bdg.hold{background:#172554;color:#BFDBFE;border-color:#1E40AF}' +
        'html[data-theme="dark"] .v410Bdg.hold.remind{background:#451A03;color:#FDE68A;border-color:#B45309}' +
        'html[data-theme="dark"] .v410Bdg.exp{background:#450A0A;color:#FECACA;border-color:#991B1B}' +
        'html[data-theme="dark"] .v410Bdg.auto{background:#052E16;color:#BBF7D0;border-color:#166534}' +
        'html[data-theme="dark"] .v410Bdg.mod{background:#2E1065;color:#DDD6FE;border-color:#6D28D9}' +
        '.v410RoomCard{margin:6px 10px 8px;padding:10px 12px;border-radius:14px;border:1.5px solid #FCA5A5;background:#FEF2F2;box-sizing:border-box}' +
        'html[data-theme="dark"] .v410RoomCard{background:#2A1215;border-color:#991B1B}' +
        '.v410RoomCard b.v410RoomTtl{display:block;font-size:12.5px;font-weight:900;color:#991B1B;margin-bottom:4px}' +
        'html[data-theme="dark"] .v410RoomCard b.v410RoomTtl{color:#FCA5A5}' +
        '.v410AltRow{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}' +
        '.v410AltChip{min-height:34px;padding:0 11px;border-radius:999px;border:1.5px solid #2563EB;background:#fff;color:#1D4ED8;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer;white-space:nowrap}' +
        'html[data-theme="dark"] .v410AltChip{background:#172554;color:#BFDBFE;border-color:#3B82F6}' +
        '.v410AltChip:active{transform:scale(.97)}' +
        /* ③ 작업 표시줄 [AI] [?] 버튼 */
        '#v410DockAI,#v410DockHelp{flex:0 0 auto}' +
        '#v410DockAI{background:linear-gradient(135deg,#7C3AED,#4F46E5);color:#fff;border-color:#4C1D95}' +
        '#v410DockHelp{background:#fff;color:#1F2937;border-color:#94A3B8;font-size:15px;min-width:42px;padding:0 10px}' +
        'html[data-theme="dark"] #v410DockHelp{background:#1C2028;color:#FDE68A;border-color:#475569}' +
        '@media (max-width:949px){#v410DockAI::before{content:"AI";font-size:14px}' +
        '#v410DockHelp::before{content:"?";font-size:16px}' +
        '#v410DockAI .v404Lb,#v410DockHelp .v404Lb{display:none !important}}' +
        /* 시트 공통 */
        '.v410Sheet{position:fixed;inset:0;z-index:100140;display:flex;align-items:flex-end;justify-content:center;background:rgba(10,12,16,.5)}' +
        '.v410Sheet[hidden]{display:none !important}' +
        '.v410Card{width:100%;max-width:480px;max-height:88dvh;overflow-y:auto;background:#fff;color:#111318;border-radius:20px 20px 0 0;padding:14px 14px calc(16px + env(safe-area-inset-bottom,0px));display:flex;flex-direction:column;gap:9px;box-sizing:border-box;font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif}' +
        'html[data-theme="dark"] .v410Card{background:#1C2028;color:#F2F4F8}' +
        '.v410Head{display:flex;align-items:center;gap:8px}' +
        '.v410Head b{flex:1;min-width:0;font-size:16px;font-weight:900;line-height:1.25}' +
        '.v410Head .v410X{flex:none;width:36px;height:36px;border:0;border-radius:10px;background:rgba(128,128,128,.14);color:inherit;font-family:inherit;font-size:16px;font-weight:900;cursor:pointer}' +
        '.v410Sub{margin:0;font-size:12px;font-weight:700;color:#64748B;line-height:1.45;word-break:keep-all}' +
        'html[data-theme="dark"] .v410Sub{color:#AAB3C2}' +
        '.v410InRow{display:flex;gap:6px;align-items:center}' +
        '.v410In{flex:1;min-width:0;height:46px;padding:0 12px;border-radius:13px;border:1.5px solid rgba(128,128,128,.35);background:#fff;color:inherit;font-family:inherit;font-size:14px;font-weight:700;box-sizing:border-box}' +
        'html[data-theme="dark"] .v410In{background:#141821;border-color:#3B4252}' +
        '.v410MicBtn{flex:none;min-height:46px;padding:0 12px;border-radius:13px;border:1.5px solid #7C3AED;background:#F5F3FF;color:#5B21B6;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer;white-space:nowrap}' +
        'html[data-theme="dark"] .v410MicBtn{background:#2E1065;color:#DDD6FE;border-color:#8B5CF6}' +
        '.v410MicBtn.on{background:#7C3AED;color:#fff}' +
        '.v410GoBtn{flex:none;min-height:46px;padding:0 14px;border-radius:13px;border:1.5px solid #2B2110;background:linear-gradient(135deg,#FFD43B,#F5B301);color:#2B1D00;font-family:inherit;font-size:13.5px;font-weight:900;cursor:pointer;white-space:nowrap}' +
        '.v410Hint{margin:0;font-size:12px;font-weight:800;color:#475569;line-height:1.4}' +
        'html[data-theme="dark"] .v410Hint{color:#B9C0CC}' +
        '.v410Hint.err{color:#C81E1E}' +
        '.v410Chips{display:flex;flex-wrap:wrap;gap:6px}' +
        '.v410Chip{min-height:34px;padding:0 11px;border-radius:999px;border:1px solid rgba(128,128,128,.35);background:rgba(128,128,128,.07);color:inherit;font-family:inherit;font-size:12px;font-weight:800;cursor:pointer;text-align:left}' +
        '.v410HelpCard{display:flex;align-items:center;gap:8px;padding:10px 12px;border-radius:13px;border:1.5px solid #E3CF92;background:#FFF9E6;font-size:13px;font-weight:800;line-height:1.4;color:#2B2110;word-break:keep-all}' +
        'html[data-theme="dark"] .v410HelpCard{background:#2A2A1E;border-color:#7A6A2A;color:#FDE68A}' +
        '.v410HelpCard em{flex:none;font-style:normal;font-size:11px;font-weight:900;color:#A16207}' +
        '.v410PlanCard{border:1.5px solid #7C3AED;border-radius:15px;padding:11px 12px;background:#F8F5FF;display:flex;flex-direction:column;gap:6px;box-sizing:border-box}' +
        'html[data-theme="dark"] .v410PlanCard{background:#211A3A;border-color:#8B5CF6}' +
        '.v410PlanCard[hidden]{display:none !important}' +
        '.v410PlanCard>b{font-size:13.5px;font-weight:900;color:#4C1D95}' +
        'html[data-theme="dark"] .v410PlanCard>b{color:#DDD6FE}' +
        '.v410PlanRow{display:flex;gap:8px;font-size:12.5px;font-weight:800;line-height:1.45}' +
        '.v410PlanRow span{flex:none;min-width:56px;color:#6B7280}' +
        '.v410PlanRow b{flex:1;min-width:0;word-break:keep-all}' +
        '.v410PlanApi{font-size:10.5px;font-weight:700;color:#7C3AED;word-break:break-all}' +
        '.v410PlanBtns{display:flex;gap:8px;margin-top:4px}' +
        '.v410PlanBtns button{flex:1 1 0;min-height:44px;border-radius:12px;border:1.5px solid rgba(128,128,128,.35);background:#fff;color:inherit;font-family:inherit;font-size:14px;font-weight:900;cursor:pointer}' +
        'html[data-theme="dark"] .v410PlanBtns button{background:#1C2028}' +
        '.v410PlanBtns button.v410Apply{background:linear-gradient(135deg,#7C3AED,#4F46E5);border-color:#4C1D95;color:#fff}' +
        '.v410PlanBtns button:disabled{opacity:.55;cursor:default}' +
        '.v410ShopCard{border:1.5px solid rgba(128,128,128,.28);border-radius:15px;padding:10px 12px;display:flex;flex-direction:column;gap:5px;background:#fff;box-sizing:border-box}' +
        'html[data-theme="dark"] .v410ShopCard{background:#161A22}' +
        '.v410ShopCard .v410ShopTop{display:flex;align-items:center;gap:8px}' +
        '.v410ShopCard .v410ShopTop b{flex:1;min-width:0;font-size:14px;font-weight:900;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
        '.v410ShopCard .v410ShopTop em{flex:none;font-style:normal;font-size:10.5px;font-weight:900;padding:1px 7px;border-radius:999px;background:#EFF6FF;color:#1D4ED8}' +
        '.v410ShopMeta{font-size:12px;font-weight:700;color:#64748B;line-height:1.4}' +
        'html[data-theme="dark"] .v410ShopMeta{color:#AAB3C2}' +
        '.v410ShopCard .v410BookBtn{align-self:flex-start;min-height:38px;padding:0 14px;border-radius:11px;border:1.5px solid #2B2110;background:linear-gradient(135deg,#FFD43B,#F5B301);color:#2B1D00;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
        '.v410KlookCard{border:1.5px solid #FF5722;border-radius:15px;padding:12px;display:flex;flex-direction:column;gap:6px;background:#FFF7F2;box-sizing:border-box}' +
        'html[data-theme="dark"] .v410KlookCard{background:#2A1710}' +
        '.v410KlookCard b{font-size:14px;font-weight:900;color:#C2410C}' +
        'html[data-theme="dark"] .v410KlookCard b{color:#FDBA74}' +
        '.v410KlookCard p{margin:0;font-size:12px;font-weight:700;color:#7C2D12;line-height:1.4}' +
        'html[data-theme="dark"] .v410KlookCard p{color:#FDBA74}' +
        '.v410KlookGo{align-self:flex-start;min-height:40px;padding:0 14px;border-radius:11px;border:1.5px solid #FF5722;background:linear-gradient(135deg,#FF8A50,#FF5722);color:#fff;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}' +
        '.v410KlookNote{margin:0;font-size:10.5px;font-weight:700;color:#9A3412}' +
        'html[data-theme="dark"] .v410KlookNote{color:#FDBA74}' +
        /* ④ HoneyWay [음성 예약] 버튼 */
        '#v410VoiceBookBtn{flex:none;display:inline-flex;align-items:center;gap:4px;min-height:34px;padding:0 10px;border-radius:999px;border:1.5px solid #7C3AED;background:#F5F3FF;color:#5B21B6;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer;white-space:nowrap}' +
        'html[data-theme="dark"] #v410VoiceBookBtn{background:#2E1065;color:#DDD6FE;border-color:#8B5CF6}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* =====================================================================
     ① 오너 모드 토글 (기본 OFF)
     ===================================================================== */
  function readOwnerOn() { try { return localStorage.getItem(LS_OWNER) === '1'; } catch (e) { return false; } }
  /* v420 ① 142번 보강 : 일반 유저 기본 OFF 유지 · 제휴 업체·직원 계정(isOwnerAccount)은 localStorage 최초(null)일 때 자동 ON.
     이후 수동 ON/OFF 값 '1'/'0' 을 기억하고, 비동기 인증이 끝난 뒤 sweep 마다 재평가한다. */
  function autoOwnerOn() {
    var raw = null;
    try { raw = localStorage.getItem(LS_OWNER); } catch (e0) { return false; }
    if (raw === '1' || raw === '0') return false;
    if (S.ownerOn) return false;
    var ok = false;
    try { ok = isOwnerAccount(); } catch (e1) { ok = false; }
    if (!ok) return false;
    try { localStorage.setItem(LS_OWNER, '1'); } catch (e2) { }
    S.ownerOn = true; applyRoot();
    try { updateOwnerToggleRow(); } catch (e3) { }
    try { enableOwnerUi(); } catch (e4) { }
    try { sweep(); } catch (e5) { }
    return true;
  }
  function isOwnerAccount() {
    try { var j = O381(); if (j && j.sector && j.sector.isAuthed && j.sector.isAuthed()) return true; } catch (e0) { }
    try { if (window.jb400OwnerPip && window.jb400OwnerPip.isAuthed && window.jb400OwnerPip.isAuthed()) return true; } catch (e1) { }
    try { var O = OState(); if (O && ((O.shops && O.shops.length) || O.step === 'home')) return true; } catch (e2) { }
    return false;
  }
  function applyRoot() {
    try {
      var root = document.documentElement;
      if (S.ownerOn) { if (root.classList) root.classList.remove('v410OwnerOff'); } else { if (root.classList) root.classList.add('v410OwnerOff'); }
      root.setAttribute('data-v410-owner', S.ownerOn ? '1' : '0');
    } catch (e) { }
  }
  function closeOwnerUi() {
    try { var p = window.jb400OwnerPip; if (p && p.state) { var st = p.state(); if (st) { if (st.hw) st.hw.state = 'closed'; if (st.chat) st.chat.state = 'closed'; } if (p.applyLayout) p.applyLayout(); } } catch (e0) { }
    try { var om = el('v381OwnerModal'); if (om && !om.hidden) { var j = O381(); if (j && j.sector && j.sector.switchTo) j.sector.switchTo('user'); else om.hidden = true; } } catch (e1) { }
    try { var w = window.jb389OwnerWin; if (w && w.checkAuth) w.checkAuth(true); if (w && w.applyWinLayout) w.applyWinLayout(); } catch (e2) { }
    try { var t = window.jb402TabletDesktop; if (t && t.state) { var ts = t.state(); if (ts && ts.split && t.exitSplit) t.exitSplit(true); } if (t && t.sync) t.sync(); } catch (e3) { }
    try { var p2 = window.jb400OwnerPip; if (p2 && p2.ownerMode && p2.ownerMode.setOptOut) p2.ownerMode.setOptOut(true); } catch (e4) { }
    /* v416 ④: 오너 모드 OFF 즉시 일반 유저 모드로 — BeeChat 이 열려 있으면 닫아 하단 5칸 도크가 있는 유저 홈을 보여 주고,
       BeeChat 하단 탭은 HoneyWay(자동 예약)를 기본으로 되돌려 두어 다음에 열면 HoneyWay 첫 화면이 나오게 한다 */
    try {
      var stCh = (window.JB_CH3_MESSENGER && JB_CH3_MESSENGER.getState) ? JB_CH3_MESSENGER.getState() : null;
      if (stCh) { stCh.tab = 'autoreserve'; stCh.view = 'tabs'; stCh.roomId = null; stCh.sheet = null; }
    } catch (e5) { }
    try { var app5 = el('ch3App'); if (app5 && !app5.hidden && typeof window.jbCloseMessenger === 'function') window.jbCloseMessenger(); } catch (e6) { }
    try { var jr = O381(); if (jr && jr.book && jr.book.state) { var R0 = jr.book.state(); if (R0) { R0.view = 'shops'; R0.shop = null; R0.msg = ''; R0.err = ''; } } } catch (e7) { }
    try { var ux = window.jb406Ux; if (ux && ux.tick) ux.tick(); } catch (e8) { }
    try { var t3 = window.jb402TabletDesktop; if (t3 && t3.sync) t3.sync(); } catch (e9) { }
  }
  function enableOwnerUi() {
    try { var p = window.jb400OwnerPip; if (p && p.ownerMode && p.ownerMode.setOptOut) p.ownerMode.setOptOut(false); } catch (e0) { }
    try { var p1 = window.jb400OwnerPip; if (p1 && p1.openHoney) p1.openHoney(); } catch (e1) { }
    try { var p2 = window.jb400OwnerPip; if (p2 && p2.ownerMode && p2.ownerMode.defaultOn) p2.ownerMode.defaultOn(); } catch (e2) { }
    try { var p3 = window.jb400OwnerPip; if (p3 && p3.applyLayout) p3.applyLayout(); if (p3 && p3.render) p3.render(true); } catch (e3) { }
    try { var w = window.jb389OwnerWin; if (w && w.checkAuth) w.checkAuth(true); } catch (e4) { }
    try { var t = window.jb402TabletDesktop; if (t && t.sync) t.sync(); } catch (e5) { }
  }
  function setOwnerOn(on) {
    on = !!on;
    var was = S.ownerOn;
    /* v420 142: 이미 같은 상태면 UI를 다시 열지 않는다 (자동 ON 후 중복 호출로 오너 설정 창이 튀어나오는 것 방지) */
    if (on === was) { try { localStorage.setItem(LS_OWNER, on ? '1' : '0'); } catch (eSame) { } applyRoot(); try { updateOwnerToggleRow(); } catch (eSame2) { } return S.ownerOn; }
    S.ownerOn = on;
    try { localStorage.setItem(LS_OWNER, on ? '1' : '0'); } catch (e0) { }
    applyRoot();
    if (on) { if (!was || true) enableOwnerUi(); }
    else { closeOwnerUi(); }
    updateOwnerToggleRow();
    if (on) toast(tr('ownerToastOn')); else toast(tr('ownerToastOff'));
    sweep();
    return S.ownerOn;
  }
  function toggleOwnerMode() { return setOwnerOn(!S.ownerOn); }

  function updateOwnerToggleRow() {
    var row = el('v410OwnerToggleRow'); if (!row) return;
    var authed = isOwnerAccount();
    var sw = el('v410OwnerToggle');
    var b = qs('.v410OwnerTxt b', row), sm = qs('.v410OwnerTxt small', row);
    try { if (b) b.textContent = tr('ownerMode'); } catch (e0) { }
    try { if (sm) sm.textContent = authed ? tr('ownerModeDesc') : tr('ownerLocked'); } catch (e1) { }
    try { if (sw) { sw.setAttribute('aria-checked', S.ownerOn ? 'true' : 'false'); sw.disabled = !authed; sw.setAttribute('aria-label', tr('ownerMode') + ' ' + (S.ownerOn ? tr('on') : tr('off'))); } } catch (e2) { }
    try { if (row.classList) { if (authed) row.classList.remove('v410Locked'); else row.classList.add('v410Locked'); } } catch (e3) { }
    try { var st = el('v410OwnerState'); if (st) st.textContent = S.ownerOn ? tr('on') : tr('off'); } catch (e4) { }
  }
  function ensureOwnerToggleRow() {
    try {
      var sh = el('v396FontSheet'); if (!sh || sh.hidden) return;
      var card = qs('.v396FontSheetCard', sh); if (!card) return;
      var row = el('v410OwnerToggleRow');
      if (!row) {
        row = document.createElement('div');
        row.id = 'v410OwnerToggleRow'; row.className = 'v410OwnerRow';
        row.setAttribute('role', 'group'); row.setAttribute('aria-label', tr('ownerMode'));
        row.innerHTML = '<span class="v410OwnerTxt"><b id="v410OwnerName">' + esc(tr('ownerMode')) + '</b><small id="v410OwnerDesc"></small></span>' +
          '<span id="v410OwnerState" style="font-size:11px;font-weight:900;color:#7A6A45"></span>' +
          '<button type="button" class="v410Switch" id="v410OwnerToggle" data-v410="ownerToggle" role="switch" aria-checked="false" aria-label="' + esc(tr('ownerMode')) + '"></button>';
        card.insertBefore(row, card.firstChild);
      }
      updateOwnerToggleRow();
    } catch (e) { }
  }

  /* =====================================================================
     ② 116번 — [즉시 자동 확정] 토글 · Soft Hold / 만료 / 자동 확정 배지 · 대안 시간 칩
     ===================================================================== */
  function ownerShopId() {
    var O = OState();
    if (O) { if (O.form && O.form.shopId) return String(O.form.shopId); if (O.shop && O.shop.shopId) return String(O.shop.shopId); if (O.shops && O.shops.length) return String(O.shops[0].shopId || ''); }
    var W = W389(); if (W && W.shopId) return String(W.shopId);
    try { if (window.jb389OwnerWin && jb389OwnerWin.state) return String(jb389OwnerWin.state().shopId || ''); } catch (e0) { }
    return '';
  }
  function autoConfirmValue() {
    var O = OState();
    if (O) {
      if (O.form && O.form.autoConfirm !== undefined) return O.form.autoConfirm === true || O.form.autoConfirm === 'true';
      if (O.shop && O.shop.autoConfirm !== undefined) return O.shop.autoConfirm === true || O.shop.autoConfirm === 'true';
    }
    var sid = ownerShopId(); var W = W389();
    if (W && W.shop && String(W.shop.shopId) === sid) return W.shop.autoConfirm === true || W.shop.autoConfirm === 'true';
    return false;
  }
  function updateAutoConfirmToggle() {
    var sw = el('v410AutoConfirmToggle'); if (!sw) return;
    var v = autoConfirmValue();
    try { sw.setAttribute('aria-checked', v ? 'true' : 'false'); sw.setAttribute('aria-label', tr('autoConfirm') + ' ' + (v ? tr('on') : tr('off'))); } catch (e0) { }
    try { var st = el('v410AutoConfirmState'); if (st) st.textContent = v ? tr('on') : tr('off'); } catch (e1) { }
  }
  function ensureAutoConfirmBox() {
    try {
      var om = el('v381OwnerModal'); if (!om || om.hidden) return;
      var body = el('v381OwnerBody'); if (!body || body.getAttribute('data-tab') !== 'basic') return;
      if (el('v410AutoConfirmBox')) { updateAutoConfirmToggle(); return; }
      var anchor = el('v393BizNote') || el('v393BizSeg') || el('v381PhotoGrid');
      var box = document.createElement('div');
      box.id = 'v410AutoConfirmBox'; box.className = 'v410AcBox';
      box.setAttribute('role', 'group'); box.setAttribute('aria-label', tr('autoConfirm'));
      box.innerHTML = '<span class="v410AcTxt"><b id="v410AutoConfirmName">' + esc(tr('autoConfirm')) + '</b><small id="v410AutoConfirmDesc">' + esc(tr('autoConfirmDesc')) + '</small></span>' +
        '<span id="v410AutoConfirmState" style="font-size:11px;font-weight:900;color:#7A6A45"></span>' +
        '<button type="button" class="v410Switch" id="v410AutoConfirmToggle" data-v410="autoConfirmToggle" role="switch" aria-checked="false" aria-label="' + esc(tr('autoConfirm')) + '"></button>';
      if (anchor && anchor.parentNode === body) { if (anchor.nextSibling) body.insertBefore(box, anchor.nextSibling); else body.appendChild(box); }
      else { body.insertBefore(box, body.firstChild); }
      updateAutoConfirmToggle();
    } catch (e) { }
  }
  function setAutoConfirm(next) {
    var sid = ownerShopId(); if (!sid) { toast(tr('autoConfirmFail')); return Promise.resolve(false); }
    next = !!next;
    var body = { shopId: sid, autoConfirm: next };
    return fetchJson('PATCH', '/owner/shop', body).then(function (r) {
      if (r && r.ok) {
        var O = OState();
        if (O) {
          if (O.form) O.form.autoConfirm = next;
          if (O.shop) O.shop.autoConfirm = next;
          if (O.shops) for (var i = 0; i < O.shops.length; i++) if (O.shops[i] && String(O.shops[i].shopId) === sid) O.shops[i].autoConfirm = next;
        }
        var W = W389(); if (W && W.shop && String(W.shop.shopId) === sid) W.shop.autoConfirm = next;
        try { var u = R381(); if (u && Array.isArray(u.shops)) for (var k = 0; k < u.shops.length; k++) if (u.shops[k] && String(u.shops[k].shopId) === sid) u.shops[k].autoConfirm = next; } catch (e0) { }
        updateAutoConfirmToggle();
        toast(next ? tr('autoConfirmOn') : tr('autoConfirmOff'));
        try { if (O && window.jb381 && jb381.owner && jb381.owner.render && O.step === 'home') jb381.owner.render(); } catch (e1) { }
        return true;
      }
      updateAutoConfirmToggle();
      toast(tr('autoConfirmFail'));
      return false;
    }, function () { updateAutoConfirmToggle(); toast(tr('autoConfirmFail')); return false; });
  }

  function holdMinutesLeft(b) {
    var exp = Number(b && b.holdExpiresAt) || 0;
    if (!exp) return -1;
    var left = Math.ceil((exp - Date.now()) / 60000);
    return left < 0 ? 0 : left;
  }
  function badgeListFor(b) {
    var out = []; if (!b) return out;
    var st = String(b.status || '');
    if (b.autoConfirmed === true) out.push({ k: 'autoConfirm', cls: 'auto', txt: tr('bdgAuto') });
    if ((st === 'requested' || st === 'counter_proposed') && Number(b.holdExpiresAt) > 0) {
      var left = holdMinutesLeft(b);
      var rem = tr('bdgHoldRemind') + ' · ' + tr('bdgHoldMin', { n: left });
      var hold = tr('bdgHold') + ' · ' + tr('bdgHoldMin', { n: left });
      if (b.holdReminded === true || left <= 5) out.push({ k: 'holdRemind', cls: 'hold remind', txt: rem });
      else out.push({ k: 'hold', cls: 'hold', txt: hold });
    }
    if (st === 'expired') out.push({ k: 'expired', cls: 'exp', txt: tr('bdgExpired') });
    return out;
  }
  function badgesHtml(list) {
    var h = '';
    for (var i = 0; i < list.length; i++) h += '<span class="v410Bdg ' + list[i].cls + '" data-v410-badge="' + esc(list[i].k) + '">' + esc(list[i].txt) + '</span>';
    return h;
  }
  function boxSig(html) { return html; }
  function setBadgeBox(parent, boxClass, insertBeforeNode, html, id) {
    var box = null;
    try { var kids = parent.children || []; for (var i = 0; i < kids.length; i++) if (kids[i].className && String(kids[i].className).indexOf('v410BkBadges') >= 0) { box = kids[i]; break; } } catch (e0) { }
    if (!html) { if (box && box.parentNode === parent) parent.removeChild(box); return; }
    if (!box) {
      box = document.createElement('div'); box.className = 'v410BkBadges'; box.setAttribute('data-v410-for', String(id || ''));
      if (insertBeforeNode && insertBeforeNode.parentNode === parent) parent.insertBefore(box, insertBeforeNode.nextSibling);
      else parent.insertBefore(box, parent.firstChild);
    }
    var sg = box.getAttribute('data-sig');
    if (sg !== html) { box.innerHTML = html; box.setAttribute('data-sig', html); }
  }
  function applyOwnerBadges() {
    try {
      var w = window.jb389OwnerWin; if (!w || !w.state) return;
      var W = w.state(); if (!W || !W.owner) return;
      var map = {}; var arr = W.bookings || [];
      for (var i = 0; i < arr.length; i++) if (arr[i] && arr[i].bookingId) map[String(arr[i].bookingId)] = arr[i];
      var win = el('v389Win'); if (!win || win.hidden) return;
      var cards = qsa('.v389Bk[data-v389-bk]', win);
      for (var c = 0; c < cards.length; c++) {
        var id = cards[c].getAttribute('data-v389-bk'); var b = map[id]; if (!b) continue;
        var list = badgeListFor(b);
        var html = badgesHtml(list);
        var top = qs('.v389BkTop', cards[c]);
        setBadgeBox(cards[c], 'v410BkBadges', top || null, html, id);
      }
    } catch (e) { }
  }
  function applyMineBadges() {
    try {
      var R = R381(); if (!R || !Array.isArray(R.mine)) return;
      var map = {}; for (var i = 0; i < R.mine.length; i++) if (R.mine[i] && R.mine[i].bookingId) map[String(R.mine[i].bookingId)] = R.mine[i];
      var cards = qsa('.v394BkCard[data-bk]');
      for (var c = 0; c < cards.length; c++) {
        var id = cards[c].getAttribute('data-bk'); var b = map[id]; if (!b) continue;
        var html = badgesHtml(badgeListFor(b));
        var main = qs('.v394BkMain', cards[c]);
        setBadgeBox(cards[c], 'v410BkBadges', main || null, html, id);
      }
    } catch (e) { }
  }

  /* ---- 예약방 카드 보강 ---- */
  function roomMsgNode(scroll, m) {
    if (!m) return null;
    try {
      if (m.id) { var n = scroll.querySelector('[data-mid="' + String(m.id).replace(/"/g, '') + '"]'); if (n) return n; }
    } catch (e0) { }
    return null;
  }
  function applyRoomAugment() {
    try {
      var rm = el('v381RoomModal'); if (!rm || rm.hidden) return;
      var j = O381(); var RS = (j && j.room && j.room.state) ? j.room.state() : null; if (!RS) return;
      var msgs = RS.messages || [];
      var scroll = el('v393RoomScroll'); if (!scroll) return;
      for (var i = 0; i < msgs.length; i++) {
        var m = msgs[i] || {}; var type = String(m.type || '');
        if (type === 'booking_auto_cancel') augmentAutoCancel(scroll, m, RS);
        else if (type === 'booking_hold_reminder') augmentHoldReminder(scroll, m);
        else if (type === 'booking_modify') augmentModify(scroll, m);
      }
      /* 자동 확정 카드 배지 */
      for (var k = 0; k < msgs.length; k++) {
        var mm = msgs[k] || {};
        if (String(mm.type || '') === 'booking_confirm' && mm.card && mm.card.autoConfirmed === true) {
          var no = String(mm.card.bookingNo || '');
          var boxes = qsa('.v381CardBox.booking_confirm', scroll);
          for (var b2 = 0; b2 < boxes.length; b2++) {
            var head = qs('.v381CardBoxHead', boxes[b2]); if (!head) continue;
            var span = qs('span', head); var ht = span ? String(span.textContent || '') : '';
            if (no && ht && ht !== no) continue;
            if (qs('.v410Bdg[data-v410-badge="autoConfirm"]', head)) continue;
            var sp = document.createElement('span'); sp.className = 'v410Bdg auto'; sp.setAttribute('data-v410-badge', 'autoConfirm'); sp.textContent = tr('bdgAuto');
            sp.style.marginLeft = '6px';
            head.appendChild(sp);
            break;
          }
        }
      }
    } catch (e) { }
  }
  function augmentAutoCancel(scroll, m) {
    var id = String(m.id || ('ac_' + (m.card && m.card.bookingId) || ''));
    var sel = id ? ('[data-v410-room="' + id.replace(/"/g, '') + '"]') : '';
    if (sel && scroll.querySelector(sel)) return;
    var node = roomMsgNode(scroll, m);
    var card = m.card || {};
    var alts = Array.isArray(card.alternatives) ? card.alternatives : [];
    var shopId = (card.shopId || (m.card && m.card.shopId) || ''); 
    try { var j = O381(); var RS = j && j.room && j.room.state ? j.room.state() : null; if (!shopId && RS && RS.booking) shopId = String(RS.booking.shopId || ''); } catch (e0) { }
    var h = '<div class="v410RoomCard" data-v410-room="' + esc(id) + '" data-v410-roomtype="booking_auto_cancel">' +
      '<b class="v410RoomTtl">' + esc(tr('bdgExpired')) + '</b>' +
      '<div style="display:flex;flex-wrap:wrap;gap:5px">' + badgesHtml([{ k: 'expired', cls: 'exp', txt: tr('bdgExpired') }]) + '</div>';
    if (alts.length) {
      h += '<div class="v410AltRow" data-v410-alts="' + alts.length + '">';
      h += '<span style="font-size:11px;font-weight:900;color:#64748B;align-self:center">' + esc(tr('bdgAlt')) + '</span>';
      for (var i = 0; i < alts.length && i < 3; i++) {
        var a = alts[i] || {};
        h += '<button type="button" class="v410AltChip" data-v410="altChip" data-shop="' + esc(shopId) + '" data-date="' + esc(a.date || '') + '" data-time="' + esc(a.time || '') + '" data-party="' + esc(String(card.partySize || 2)) + '">' +
          esc(mmdd(a.date)) + ' ' + esc(a.time || '') + '</button>';
      }
      h += '</div>';
    }
    h += '</div>';
    var holder = document.createElement('div'); holder.innerHTML = h;
    var cardEl = holder.firstChild;
    if (node && node.parentNode) { if (node.nextSibling) node.parentNode.insertBefore(cardEl, node.nextSibling); else node.parentNode.appendChild(cardEl); }
    else scroll.appendChild(cardEl);
  }
  function augmentHoldReminder(scroll, m) {
    var id = String(m.id || ('hr_' + (m.card && m.card.bookingId) || ''));
    var sel = '[data-v410-room="' + id.replace(/"/g, '') + '"]';
    if (scroll.querySelector(sel)) return;
    var node = roomMsgNode(scroll, m);
    var elx = document.createElement('div');
    elx.className = 'v410RoomCard'; elx.setAttribute('data-v410-room', id); elx.setAttribute('data-v410-roomtype', 'booking_hold_reminder');
    elx.style.borderColor = '#F59E0B'; elx.style.background = '#FFFBEB';
    elx.innerHTML = '<b class="v410RoomTtl" style="color:#92400E">' + esc(tr('bdgHoldRemind')) + '</b>' + badgesHtml([{ k: 'holdRemind', cls: 'hold remind', txt: tr('bdgHoldRemind') }]);
    if (node && node.parentNode) { if (node.nextSibling) node.parentNode.insertBefore(elx, node.nextSibling); else node.parentNode.appendChild(elx); }
    else scroll.appendChild(elx);
  }
  function augmentModify(scroll, m) {
    var id = String(m.id || ('md_' + (m.card && m.card.bookingId) || ''));
    var sel = '[data-v410-room="' + id.replace(/"/g, '') + '"]';
    if (scroll.querySelector(sel)) return;
    var node = roomMsgNode(scroll, m);
    var card = m.card || {}; var prev = card.previous || {};
    var rows = '';
    if (prev.time && card.time && prev.time !== card.time) rows += '<div class="v410PlanRow"><span>' + esc(tr('lbTime')) + '</span><b>' + esc(prev.time) + ' → ' + esc(card.time) + '</b></div>';
    if (prev.date && card.date && prev.date !== card.date) rows += '<div class="v410PlanRow"><span>' + esc(tr('lbDate')) + '</span><b>' + esc(prev.date) + ' → ' + esc(card.date) + '</b></div>';
    if (prev.partySize && card.partySize && String(prev.partySize) !== String(card.partySize)) rows += '<div class="v410PlanRow"><span>' + esc(tr('lbParty')) + '</span><b>' + esc(String(prev.partySize)) + ' → ' + esc(String(card.partySize)) + '</b></div>';
    if (prev.itemName && card.itemName && prev.itemName !== card.itemName) rows += '<div class="v410PlanRow"><span>' + esc(tr('lbItem')) + '</span><b>' + esc(prev.itemName) + ' → ' + esc(card.itemName) + '</b></div>';
    var elx = document.createElement('div');
    elx.className = 'v410RoomCard'; elx.setAttribute('data-v410-room', id); elx.setAttribute('data-v410-roomtype', 'booking_modify');
    elx.style.borderColor = '#C4B5FD'; elx.style.background = '#F5F3FF';
    elx.innerHTML = '<b class="v410RoomTtl" style="color:#5B21B6">' + esc(tr('bdgModified')) + '</b>' + rows;
    if (node && node.parentNode) { if (node.nextSibling) node.parentNode.insertBefore(elx, node.nextSibling); else node.parentNode.appendChild(elx); }
    else scroll.appendChild(elx);
  }

  /* ---- 대안 시간 칩 → 재예약 화면(1단계 예약 확인 시트) ---- */
  function ensureShopsThen(cb) {
    var R = R381(); if (!R) { cb(false); return; }
    if (Array.isArray(R.shops) && R.shops.length) { cb(true); return; }
    try { if (window.jb381 && jb381.book && jb381.book.refresh) jb381.book.refresh(); } catch (e0) { }
    var tries = 0;
    (function wait() {
      var RR = R381();
      if (RR && Array.isArray(RR.shops) && RR.shops.length) { cb(true); return; }
      tries++; if (tries > 40) { cb(false); return; }
      setTimeout(wait, 120);
    })();
  }
  function rebookAt(shopId, date, time, party) {
    if (!shopId) { toast(tr('aiNoBooking')); return false; }
    ensureShopsThen(function (ok) {
      if (!ok) { toast(tr('aiNoBooking')); return; }
      var R = R381(); if (!R) return;
      try { if (window.jb381 && jb381.book.openShop) jb381.book.openShop(shopId); } catch (e0) { }
      var tries = 0;
      (function wait() {
        var RR = R381();
        if (RR && RR.shop && String(RR.shop.shopId) === String(shopId) && RR.days) {
          if (date && /^\d{4}-\d{2}-\d{2}$/.test(date)) RR.date = date;
          if (party) RR.party = Number(party) || RR.party;
          if (time) RR.time = time;
          try { jb381.book.paint(); } catch (e1) { }
          try { if (window.jb394 && jb394.startFromDetail) { if (window.jb394 && jb394.beforeSubmit) { /* no-op */ } jb394.startFromDetail(RR); toast(tr('vbGoShop')); } } catch (e2) { }
          return;
        }
        tries++; if (tries > 45) { toast(tr('vbGoShop')); return; }
        setTimeout(wait, 120);
      })();
    });
    return true;
  }

  /* =====================================================================
     ⑨ 로컬 규칙 파서 (날짜·시간·인원·메모)
     ===================================================================== */
  function validTimeHM(h, m) { return h >= 0 && h <= 23 && m >= 0 && m <= 59; }
  function hm(h, m) { return pad2(h) + ':' + pad2(m); }
  function isPmMarker(mk) { mk = String(mk || '').toLowerCase(); return /^(오후|pm|chiều|b่าย|tarde|de la tarde)$/.test(mk); }
  function isAmMarker(mk) { mk = String(mk || '').toLowerCase(); return /^(오전|am|sáng|เช้า|de la mañana)$/.test(mk); }

  function findTimeTokens(s) {
    var out = []; var m;
    var R1 = /(오전|오후|am|pm|เช้า|บ่าย|sáng|chiều|de la mañana|de la tarde|tarde)\s*\.?\s*(\d{1,2})(?:\s*(?:시|:|時|点|點|giờ|h))?(?:\s*(\d{1,2})\s*(?:분|分))?/gi;
    while ((m = R1.exec(s)) !== null) {
      var h = Number(m[2]) || 0; var mm = Number(m[3]) || 0;
      if (isPmMarker(m[1]) && h < 12) h += 12;
      if (isAmMarker(m[1]) && h === 12) h = 0;
      if (!validTimeHM(h, mm)) continue;
      out.push({ idx: m.index, end: m.index + m[0].length, hhmm: hm(h, mm), raw: m[0] });
    }
    var R2 = /(\d{1,2})\s*:\s*(\d{1,2})/g;
    while ((m = R2.exec(s)) !== null) {
      var h2 = Number(m[1]), m2 = Number(m[2]); if (!validTimeHM(h2, m2)) continue;
      out.push({ idx: m.index, end: m.index + m[0].length, hhmm: hm(h2, m2), raw: m[0] });
    }
    var R3 = /(\d{1,2})\s*(?:시|時|点|點|giờ)(?:\s*(\d{1,2})\s*(?:분|分))?/g;
    while ((m = R3.exec(s)) !== null) {
      var h3 = Number(m[1]) || 0; var m3 = Number(m[2]) || 0;
      if (h3 >= 1 && h3 <= 7) h3 += 12;
      if (!validTimeHM(h3, m3)) continue;
      out.push({ idx: m.index, end: m.index + m[0].length, hhmm: hm(h3, m3), raw: m[0] });
    }
    var R4 = /(\d{1,2})\s*(am|pm)\b/gi;
    while ((m = R4.exec(s)) !== null) {
      var h4 = Number(m[1]) || 0; if (/pm/i.test(m[2]) && h4 < 12) h4 += 12; if (/am/i.test(m[2]) && h4 === 12) h4 = 0;
      if (!validTimeHM(h4, 0)) continue;
      out.push({ idx: m.index, end: m.index + m[0].length, hhmm: hm(h4, 0), raw: m[0] });
    }
    out.sort(function (a, b) { return a.idx - b.idx; });
    var merged = [];
    for (var i = 0; i < out.length; i++) { if (merged.length && out[i].idx < merged[merged.length - 1].end) continue; merged.push(out[i]); }
    /* after : 토큰 뒤 "로/으로" 감지 */
    for (var k = 0; k < merged.length; k++) {
      var rest = s.slice(merged[k].end, merged[k].end + 6);
      merged[k].isTarget = /^\s*(로|으로)/.test(rest);
    }
    return merged;
  }
  function findParty(s) {
    var m = s.match(/(\d{1,2})\s*(?:명|인\b|people|persons?|pax|guests?|คน|người|personas)/i);
    if (!m) return 0;
    var n = Number(m[1]) || 0; if (n < 1 || n > 50) return 0;
    return n;
  }
  function resolveDateToken(tok, base) {
    var t = String(tok || '').trim(); var tl = t.toLowerCase();
    var today = new Date(base.getFullYear(), base.getMonth(), base.getDate());
    if (/^오늘$/.test(t) || tl === 'today' || t === 'วันนี้' || tl === 'hôm nay' || tl === 'hoy') return ymd(today);
    if (/^내일$/.test(t) || tl === 'tomorrow' || t === 'พรุ่งนี้' || tl === 'ngày mai' || tl === 'mañana') return ymd(addDays(today, 1));
    if (/^모레$/.test(t) || tl === 'day after tomorrow') return ymd(addDays(today, 2));
    var m = t.match(/^(\d{4})[-./](\d{1,2})[-./](\d{1,2})$/);
    if (m) { var d = new Date(Number(m[1]), Number(m[2]) - 1, Number(m[3])); if (!isNaN(d.getTime())) return ymd(d); return ''; }
    m = t.match(/^(\d{1,2})\s*월\s*(\d{1,2})\s*일$/);
    if (m) {
      var y = today.getFullYear(); var d2 = new Date(y, Number(m[1]) - 1, Number(m[2]));
      if (isNaN(d2.getTime())) return '';
      if (d2.getTime() < today.getTime()) d2 = new Date(y + 1, Number(m[1]) - 1, Number(m[2]));
      return ymd(d2);
    }
    m = t.match(/^([월화수목금토일])요일$/);
    if (m) {
      var map = { '일': 0, '월': 1, '화': 2, '수': 3, '목': 4, '금': 5, '토': 6 };
      var target = map[m[1]]; var diff = (target - today.getDay() + 7) % 7;
      return ymd(addDays(today, diff));
    }
    return '';
  }
  function findDateTokens(s) {
    var out = []; var m;
    var re = /(\d{4}[-./]\d{1,2}[-./]\d{1,2}|\d{1,2}\s*월\s*\d{1,2}\s*일|[월화수목금토일]요일|오늘|내일|모레|\btoday\b|\btomorrow\b|day after tomorrow|วันนี้|พรุ่งนี้|hôm nay|ngày mai|\bhoy\b|\bmañana\b)/gi;
    while ((m = re.exec(s)) !== null) {
      var ds = resolveDateToken(m[0], new Date());
      if (ds) out.push({ idx: m.index, end: m.index + m[0].length, date: ds, raw: m[0] });
    }
    for (var k = 0; k < out.length; k++) { var rest = s.slice(out[k].end, out[k].end + 6); out[k].isTarget = /^\s*(로|으로)/.test(rest); }
    return out;
  }
  function extractNote(s) {
    var m = s.match(/메모\s*[:：]?\s*(.+)$/);
    if (m) {
      var v = String(m[1]).trim().replace(/\s*(라고|이라고|로|으로)?\s*(남겨|적어|추가|해|하)?\s*(줘|주세요|줄래)?\s*$/g, '').replace(/^["'“”]|["'“”]$/g, '').trim();
      if (v) return v.slice(0, 200);
    }
    m = s.match(/(.+?)\s*(?:라고|이라고)\s*메모/);
    if (m) { var v2 = String(m[1]).replace(/^.*?(?:에|으로|로)\s*/, '').replace(/^["'“”]|["'“”]$/g, '').trim(); if (v2) return v2.slice(0, 200); }
    m = s.match(/(?:note|memo)\s*[:：]\s*(.+)$/i);
    if (m) return String(m[1]).trim().slice(0, 200);
    return '';
  }

  /* =====================================================================
     ③ 사장님 AI 음성 비서 — 명령 파싱
     ===================================================================== */
  var FX_MAP = [
    ['fade_zoom', ['페이드 줌', '페이드줌', '페이드 + 줌', 'fade_zoom', 'fade zoom']],
    ['fade', ['페이드']],
    ['slide_x', ['가로 슬라이드', 'slide_x']],
    ['slide_y', ['세로 슬라이드', 'slide_y']],
    ['zoom_cut', ['줌 컷', 'zoom_cut']],
    ['pan_kb', ['패닝', 'pan_kb']],
    ['card_stack', ['카드 스택', 'card_stack']],
    ['blur_fade', ['블러 페이드', 'blur_fade']],
    ['wipe', ['와이프']],
    ['flip', ['플립']],
    ['random', ['랜덤', 'random']],
    ['none', ['없음']],
    ['curtain', ['커튼', 'curtain']],
    ['iris', ['아이리스', 'iris']],
    ['diag_wipe', ['대각선 와이프', '대각선', 'diag_wipe']],
    ['rot_zoom', ['회전 줌', 'rot_zoom']],
    ['vslide', ['수직 슬라이드', 'vslide']]
  ];
  var MOOD_MAP = [
    ['default', ['기본', 'default']],
    ['bright', ['화사', 'bright']],
    ['flash', ['플래시', 'flash']],
    ['blackfade', ['블랙 페이드', 'blackfade']],
    ['glow', ['글로우', 'glow']],
    ['warm', ['웜', '따뜻', 'warm']],
    ['cool', ['쿨', '시원', 'cool']],
    ['dark', ['어둡', '다크', 'dark']],
    ['mono', ['흑백', 'mono']]
  ];
  function findFx(s) {
    for (var i = 0; i < FX_MAP.length; i++) { var labs = FX_MAP[i][1]; for (var k = 0; k < labs.length; k++) if (s.indexOf(labs[k]) >= 0) return FX_MAP[i][0]; }
    return '';
  }
  function findMood(s) {
    for (var i = 0; i < MOOD_MAP.length; i++) { var labs = MOOD_MAP[i][1]; for (var k = 0; k < labs.length; k++) if (s.indexOf(labs[k]) >= 0) return MOOD_MAP[i][0]; }
    return '';
  }
  function ownerBookingsAll() {
    var W = W389(); var list = (W && Array.isArray(W.bookings) && W.bookings.length) ? W.bookings : null;
    if (!list) { var O = OState(); if (O && Array.isArray(O.bookings) && O.bookings.length) list = O.bookings; }
    if (!list) { var O2 = OState(); if (O2 && Array.isArray(O2.bookings)) list = O2.bookings; }
    return (list || []).slice();
  }
  function bkName(b) { return String((b && b.userCard && (b.userCard.name || b.userCard.nickname)) || (b && b.userName) || ''); }
  function sortBk(list) {
    return list.slice().sort(function (a, b) {
      var da = String(a.date || ''), db = String(b.date || '');
      if (da !== db) return da < db ? -1 : 1;
      var ta = String(a.time || ''), tb = String(b.time || '');
      if (ta !== tb) return ta < tb ? -1 : 1;
      return (Number(a.createdAt) || 0) - (Number(b.createdAt) || 0);
    });
  }
  function pickBooking(s, opts) {
    opts = opts || {};
    var allowed = opts.statuses || ['requested', 'counter_proposed', 'approved'];
    var all = ownerBookingsAll();
    var open = [];
    for (var i = 0; i < all.length; i++) if (all[i] && allowed.indexOf(String(all[i].status || '')) >= 0) open.push(all[i]);
    var sorted = sortBk(open);
    var chosen = null, how = '';
    /* 1) N번 예약 */
    var m = s.match(/(\d{1,2})\s*번\s*(?:예약|건)?/);
    if (m) {
      var n = Number(m[1]) || 0;
      if (n >= 1 && n <= sorted.length) { chosen = sorted[n - 1]; how = 'index'; }
      if (!chosen) return { err: 'aiNoBooking' };
    }
    if (!chosen) {
      /* 2) 이름 */
      var byName = [];
      for (var a = 0; a < open.length; a++) { var nm = bkName(open[a]).replace(/\s+/g, ''); if (nm && s.replace(/\s+/g, '').indexOf(nm.toLowerCase()) >= 0) byName.push(open[a]); }
      if (byName.length === 1) { chosen = byName[0]; how = 'name'; }
      else if (byName.length > 1) return { err: 'aiMultiBooking' };
    }
    if (!chosen) {
      /* 3) 예약번호 / ID */
      var byNo = [];
      for (var b = 0; b < open.length; b++) {
        var no = String(open[b].bookingNo || '').toLowerCase(), id = String(open[b].bookingId || '').toLowerCase();
        if ((no && no.length >= 4 && s.indexOf(no) >= 0) || (id && s.indexOf(id) >= 0)) byNo.push(open[b]);
      }
      if (byNo.length === 1) { chosen = byNo[0]; how = 'no'; }
      else if (byNo.length > 1) return { err: 'aiMultiBooking' };
    }
    if (!chosen && opts.time) {
      var byT = [];
      for (var c = 0; c < open.length; c++) {
        if (String(open[c].time || '') !== opts.time) continue;
        if (opts.date && String(open[c].date || '') !== opts.date) continue;
        byT.push(open[c]);
      }
      if (byT.length === 1) { chosen = byT[0]; how = 'time'; }
      else if (byT.length > 1) return { err: 'aiMultiBooking' };
    }
    if (!chosen && open.length === 1 && !opts.time) { chosen = open[0]; how = 'only'; }
    if (!chosen) return { err: 'aiNoBooking' };
    return { booking: chosen, how: how, list: sorted };
  }
  function shopItems() {
    var O = OState(); var out = [];
    var sh = (O && (O.form || O.shop)) || (W389() && W389().shop) || null;
    if (!sh) return out;
    var secs = Array.isArray(sh.sections) ? sh.sections : [];
    for (var i = 0; i < secs.length; i++) {
      var its = (secs[i] && secs[i].items) || [];
      for (var k = 0; k < its.length; k++) if (its[k]) out.push({ sectionId: secs[i].id, itemId: its[k].id, name: String(its[k].name || '') });
    }
    return out;
  }
  function basePlan(intent, title) { return { ok: false, intent: intent, title: title, err: '', rows: [], api: null, apiLabel: '' }; }

  function parseCommand(text) {
    var raw = String(text == null ? '' : text).trim();
    var s = raw.toLowerCase();
    var res = { raw: raw, ok: false, intent: '', err: '', title: '', rows: [], api: null, apiLabel: '', action: '', bookingId: '', changes: {} };
    if (!raw) { res.err = 'aiEmpty'; return res; }
    var sid = ownerShopId();
    var O = OState(); var f = (O && (O.form || O.shop)) || null;

    /* ---- 가게 설정: 자동 확정 ---- */
    if (/자동\s*확정|자동확정|auto\s*confirm|autoConfirm|ยืนยันอัตโนมัติ|tự động xác nhận|confirmación automática|自動確定|自动确认/i.test(raw)) {
      var cur = autoConfirmValue();
      var next = !cur;
      if (/꺼|off|disable|해제|중지|ปิด|tắt|desactivar|關|关/i.test(raw)) next = false;
      else if (/켜|on|enable|활성|เปิด|bật|activar|開|开/i.test(raw)) next = true;
      res.intent = 'shop'; res.ok = true; res.title = tr('aiPlanShop');
      res.changes = { autoConfirm: next };
      res.rows.push({ k: tr('autoConfirm'), v: (next ? tr('on') : tr('off')) });
      res.api = { method: 'PATCH', path: '/owner/shop', body: { shopId: sid, autoConfirm: next } };
      res.apiLabel = 'PATCH /owner/shop · autoConfirm=' + (next ? 'true' : 'false');
      return res;
    }
    /* ---- 가게 설정: heroEffectV2 ---- */
    if (/전환\s*효과|사진\s*효과|효과|effect|เอฟเฟกต์|hiệu ứng|efecto|効果|效果/i.test(raw) && !/휴무|수락|거절/.test(raw)) {
      var fx = findFx(s);
      if (fx) {
        res.intent = 'shop'; res.ok = true; res.title = tr('aiPlanShop'); res.changes = { heroEffectV2: fx };
        res.rows.push({ k: 'heroEffectV2', v: fx });
        res.api = { method: 'PATCH', path: '/owner/shop', body: { shopId: sid, heroEffectV2: fx } };
        res.apiLabel = 'PATCH /owner/shop · heroEffectV2=' + fx;
        return res;
      }
    }
    /* ---- 가게 설정: heroMood ---- */
    if (/분위기|밝기|무드|mood|โทน|không khí|ambiente|雰囲気|氛围/i.test(raw)) {
      var md = findMood(s);
      if (md) {
        res.intent = 'shop'; res.ok = true; res.title = tr('aiPlanShop'); res.changes = { heroMood: md };
        res.rows.push({ k: 'heroMood', v: md });
        res.api = { method: 'PATCH', path: '/owner/shop', body: { shopId: sid, heroMood: md } };
        res.apiLabel = 'PATCH /owner/shop · heroMood=' + md;
        return res;
      }
    }
    /* ---- 휴무 지정 (closedDates) ---- */
    if (/휴무|휴일|쉬는\s*날|closed|holiday|หยุด|nghỉ|cerrado|descanso|休業|休息/i.test(raw)) {
      var dts = findDateTokens(raw);
      var targetDate = todayYmd();
      for (var di = 0; di < dts.length; di++) { if (dts[di].isTarget) targetDate = dts[di].date; }
      if (dts.length && !dts.some(function (x) { return x.isTarget; })) targetDate = dts[dts.length - 1].date;
      var curClosed = [];
      if (f && Array.isArray(f.closedDates)) curClosed = f.closedDates.slice();
      else { var Wc = W389(); if (Wc && Wc.shop && Array.isArray(Wc.shop.closedDates)) curClosed = Wc.shop.closedDates.slice(); }
      var nextClosed = curClosed.slice();
      if (nextClosed.indexOf(targetDate) < 0) nextClosed.push(targetDate);
      nextClosed.sort();
      res.intent = 'shop'; res.ok = true; res.title = tr('aiPlanHoliday'); res.changes = { closedDates: nextClosed };
      res.rows.push({ k: tr('lbDate'), v: targetDate });
      res.rows.push({ k: tr('aiPlanHoliday'), v: nextClosed.join(', ') });
      res.api = { method: 'PATCH', path: '/owner/shop', body: { shopId: sid, closedDates: nextClosed } };
      res.apiLabel = 'PATCH /owner/shop · closedDates=[' + nextClosed.join(',') + ']';
      return res;
    }

    /* ---- 예약 수락 / 거절 ---- */
    var times = findTimeTokens(raw);
    var dates = findDateTokens(raw);
    var wantReject = /거절|안\s*돼|불가|reject|decline|拒否|拒绝|ปฏิเสธ|từ chối|rechazar/i.test(raw);
    var wantAccept = /수락|승인|받아|확정해|accept|approve|承認|接受|ยอมรับ|chấp nhận|aceptar/i.test(raw);
    if (wantReject || wantAccept) {
      var srcTime = times.length ? times[0].hhmm : '';
      var srcDate = dates.length ? dates[0].date : '';
      var pk = pickBooking(s, { statuses: ['requested', 'counter_proposed'], time: srcTime, date: srcDate });
      if (pk.err) { res.err = pk.err; return res; }
      var b = pk.booking;
      res.intent = wantReject ? 'reject' : 'accept'; res.ok = true; res.action = res.intent;
      res.title = wantReject ? tr('aiPlanReject') : tr('aiPlanAccept');
      res.bookingId = String(b.bookingId || '');
      res.bookingName = bkName(b);
      res.rows.push({ k: tr('lbCustomer'), v: (bkName(b) || tr('lbCustomer')) + (b.bookingNo ? ' · ' + b.bookingNo : '') });
      res.rows.push({ k: tr('lbBooking'), v: String(b.date || '') + ' ' + String(b.time || '') + ' · ' + tr('partyN', { n: Number(b.partySize) || 1 }) });
      res.rows.push({ k: tr('aiPlanTitle'), v: wantReject ? tr('aiPlanReject') : tr('aiPlanAccept') });
      res.api = { method: 'POST', path: '/bookings/' + encodeURIComponent(String(b.bookingId || '')) + '/action', body: { action: res.intent } };
      res.apiLabel = 'POST /bookings/' + String(b.bookingId || '') + '/action · ' + res.intent;
      return res;
    }

    /* ---- 예약 변경 ---- */
    var hasVerb = /바꿔|바꾸|변경|옮겨|옮기|미뤄|미루|당겨|앞당|늦춰|수정|이동|change|move|reschedule|shift|modify|変更|改|เปลี่ยน|đổi|dời|cambiar|มาช้า|เลื่อน/i.test(raw);
    var noteTxt = extractNote(raw);
    var partyN = findParty(raw);
    /* 목표 시간: 뒤에 로/으로 붙은 토큰, 없으면 마지막 토큰 (2개 이상일 때) */
    var newTime = '', srcT = '';
    if (times.length) {
      var tgt = null;
      for (var ti = 0; ti < times.length; ti++) if (times[ti].isTarget) tgt = times[ti];
      if (!tgt) { if (times.length >= 2) { tgt = times[times.length - 1]; } else if (hasVerb && !wantAccept) { tgt = times[0]; } }
      if (tgt) { newTime = tgt.hhmm; for (var tj = 0; tj < times.length; tj++) if (times[tj] !== tgt) { srcT = times[tj].hhmm; break; } }
      else { srcT = times[0].hhmm; }
    }
    var newDate = '', srcD = '';
    if (dates.length) {
      var tdt = null;
      for (var dd = 0; dd < dates.length; dd++) if (dates[dd].isTarget) tdt = dates[dd];
      if (!tdt) { if (dates.length >= 2) tdt = dates[dates.length - 1]; else tdt = dates[0]; }
      newDate = tdt.date;
      for (var dk = 0; dk < dates.length; dk++) if (dates[dk].date !== newDate) { srcD = dates[dk].date; break; }
    }
    var itemPick = null;
    var items = shopItems();
    for (var ii = 0; ii < items.length; ii++) {
      var nm = items[ii].name; if (!nm) continue;
      var firstTok = nm.split(/\s+/)[0];
      if (raw.indexOf(nm) >= 0 || (firstTok && firstTok.length >= 2 && raw.indexOf(firstTok) >= 0)) { itemPick = items[ii]; break; }
    }
    var wantsModify = newTime || newDate || (partyN && hasVerb) || noteTxt || itemPick;
    if (hasVerb || wantsModify) {
      var pickOpts = { statuses: ['requested', 'counter_proposed', 'approved'] };
      if (srcT) pickOpts.time = srcT; if (srcD) pickOpts.date = srcD;
      var pk2 = pickBooking(s, pickOpts);
      if (pk2.err) {
        /* 시간 토큰이 원본 시간일 수 있으니(예: "오늘 오후 3시 예약 4시로") srcT 로 다시 시도 */
        if (pk2.err === 'aiNoBooking' && srcT) { pk2 = pickBooking(s, { statuses: ['requested', 'counter_proposed', 'approved'], time: srcT, date: srcD || newDate }); }
        if (pk2.err) { res.err = pk2.err; return res; }
      }
      var bb = pk2.booking;
      if (['requested', 'counter_proposed', 'approved'].indexOf(String(bb.status || '')) < 0) { res.err = 'aiBadStatus'; return res; }
      var body = {}; var rows = [];
      rows.push({ k: tr('lbCustomer'), v: (bkName(bb) || tr('lbCustomer')) + (bb.bookingNo ? ' · ' + bb.bookingNo : '') });
      rows.push({ k: tr('lbBooking'), v: String(bb.date || '') + ' ' + String(bb.time || '') + ' · ' + tr('partyN', { n: Number(bb.partySize) || 1 }) });
      if (newTime && newTime !== String(bb.time || '')) { body.time = newTime; rows.push({ k: tr('lbTime'), v: String(bb.time || '') + ' → ' + newTime }); }
      if (newDate && newDate !== String(bb.date || '')) { body.date = newDate; rows.push({ k: tr('lbDate'), v: String(bb.date || '') + ' → ' + newDate }); }
      if (partyN && String(partyN) !== String(bb.partySize || '')) { body.partySize = partyN; rows.push({ k: tr('lbParty'), v: String(bb.partySize || 1) + ' → ' + partyN }); }
      if (itemPick && String(itemPick.itemId) !== String(bb.itemId || '')) { body.sectionId = itemPick.sectionId; body.itemId = itemPick.itemId; rows.push({ k: tr('lbItem'), v: String(bb.itemName || '') + ' → ' + itemPick.name }); }
      if (noteTxt) { body.note = noteTxt; rows.push({ k: tr('lbNote'), v: noteTxt }); }
      if (!body.time && !body.date && body.partySize === undefined && !body.itemId && body.note === undefined) { res.err = 'aiNoUnderstand'; return res; }
      res.intent = 'modify'; res.ok = true; res.title = tr('aiPlanModify'); res.bookingId = String(bb.bookingId || '');
      res.bookingName = bkName(bb); res.changes = body; res.rows = rows;
      res.api = { method: 'POST', path: '/owner/bookings/' + encodeURIComponent(String(bb.bookingId || '')) + '/modify', body: body };
      res.apiLabel = 'POST /owner/bookings/' + String(bb.bookingId || '') + '/modify';
      return res;
    }
    res.err = 'aiNoUnderstand';
    return res;
  }

  /* =====================================================================
     ③ AI 시트 · 사용법 시트 · 확인 카드 · 적용
     ===================================================================== */
  function injectSheets() {
    try {
      if (!el('v410AiSheet')) {
        var sh = document.createElement('div'); sh.id = 'v410AiSheet'; sh.className = 'v410Sheet'; sh.hidden = true;
        sh.innerHTML = '<div class="v410Card" role="dialog" aria-modal="true" aria-labelledby="v410AiTitle">' +
          '<div class="v410Head"><b id="v410AiTitle"></b><button type="button" class="v410X v418AiHelp" id="v418AiHelp" data-v410="dockHelp" aria-label="도움말" title="도움말">?</button><button type="button" class="v410X" id="v410AiClose" data-v410="aiClose" aria-label="닫기">✕</button></div>' +
          '<p class="v410Sub" id="v410AiSub"></p>' +
          '<div class="v410InRow"><input type="text" class="v410In" id="v410AiIn" autocomplete="off"><button type="button" class="v410MicBtn" id="v410AiMic" data-v410="aiMic"></button><button type="button" class="v410GoBtn" id="v410AiSend" data-v410="aiSend"></button></div>' +
          '<p class="v410Hint" id="v410AiHint" hidden></p>' +
          '<div class="v410Chips" id="v410AiExamples"></div>' +
          '<div class="v410PlanCard" id="v410AiPlan" hidden>' +
          '<b id="v410AiPlanTitle"></b><div id="v410AiPlanRows"></div><div class="v410PlanApi" id="v410AiPlanApi"></div>' +
          '<div class="v410PlanBtns"><button type="button" id="v410AiCancel" data-v410="aiCancel"></button><button type="button" class="v410Apply" id="v410AiApply" data-v410="aiApply"></button></div></div>' +
          '<p class="v410Hint" id="v410AiResult" hidden></p>' +
          '</div>';
        (document.body || document.documentElement).appendChild(sh);
      }
      if (!el('v410HelpSheet')) {
        var hs = document.createElement('div'); hs.id = 'v410HelpSheet'; hs.className = 'v410Sheet'; hs.hidden = true;
        hs.innerHTML = '<div class="v410Card" role="dialog" aria-modal="true" aria-labelledby="v410HelpTitle">' +
          '<div class="v410Head"><b id="v410HelpTitle"></b><button type="button" class="v410X" id="v410HelpClose" data-v410="helpClose" aria-label="닫기">✕</button></div>' +
          '<div id="v410HelpCards"></div><p class="v410Sub" id="v410HelpNote"></p>' +
          '<button type="button" class="v381BtnSm" id="v410HelpClose2" data-v410="helpClose" style="width:100%;min-height:44px"></button></div>';
        (document.body || document.documentElement).appendChild(hs);
      }
      if (!el('v410VoiceSheet')) {
        var vs = document.createElement('div'); vs.id = 'v410VoiceSheet'; vs.className = 'v410Sheet'; vs.hidden = true;
        vs.innerHTML = '<div class="v410Card" role="dialog" aria-modal="true" aria-labelledby="v410VoiceTitle">' +
          '<div class="v410Head"><b id="v410VoiceTitle"></b><button type="button" class="v410X" id="v410VoiceClose" data-v410="voiceClose" aria-label="닫기">✕</button></div>' +
          '<p class="v410Sub" id="v410VoiceSub"></p>' +
          '<div class="v410InRow"><input type="text" class="v410In" id="v410VoiceIn" autocomplete="off"><button type="button" class="v410MicBtn" id="v410VoiceMic" data-v410="voiceMic"></button><button type="button" class="v410GoBtn" id="v410VoiceGo" data-v410="voiceGo"></button></div>' +
          '<p class="v410Hint" id="v410VoiceHint" hidden></p>' +
          '<div id="v410VoiceResult"></div>' +
          '<button type="button" class="v381BtnSm" id="v410VoiceClose2" data-v410="voiceClose" style="width:100%;min-height:40px"></button></div>';
        (document.body || document.documentElement).appendChild(vs);
      }
      refreshSheetTexts();
    } catch (e) { }
  }
  function refreshSheetTexts() {
    function setT(id, txt) { var n = el(id); if (n) n.textContent = txt; }
    setT('v410AiTitle', tr('aiTitle')); setT('v410AiSub', tr('aiSub')); setT('v410AiSend', tr('aiSend'));
    var mic = el('v410AiMic'); if (mic) mic.textContent = S.listening && S.listenMode === 'ai' ? tr('aiListening') : tr('aiMic');
    var av = el('v410AiIn'); if (av && av.setAttribute) av.setAttribute('placeholder', tr('aiPh'));
    setT('v410AiCancel', tr('aiCancel')); setT('v410AiApply', tr('aiApply'));
    setT('v410AiPlanTitle', tr('aiPlanTitle'));
    setT('v410HelpTitle', tr('helpTitle')); setT('v410HelpNote', tr('helpNote')); setT('v410HelpClose2', tr('close'));
    var hc = el('v410HelpCards');
    if (hc) {
      var ex = ['aiEx1', 'aiEx2', 'aiEx3', 'aiEx4', 'aiEx5']; var h = '';
      for (var i = 0; i < ex.length; i++) h += '<div class="v410HelpCard" data-v410-help="' + (i + 1) + '"><em>' + (i + 1) + '</em><span>' + esc(tr(ex[i])) + '</span></div>';
      hc.innerHTML = h;
    }
    var ae = el('v410AiExamples');
    if (ae) {
      var ex2 = ['aiEx1', 'aiEx2', 'aiEx3', 'aiEx4', 'aiEx5']; var h2 = '';
      for (var k = 0; k < ex2.length; k++) h2 += '<button type="button" class="v410Chip" data-v410="aiEx" data-idx="' + k + '">' + esc(tr(ex2[k])) + '</button>';
      ae.innerHTML = h2;
    }
    setT('v410VoiceTitle', tr('vbTitle')); setT('v410VoiceSub', tr('vbSub')); setT('v410VoiceGo', tr('vbGo')); setT('v410VoiceClose2', tr('close'));
    var vin = el('v410VoiceIn'); if (vin && vin.setAttribute) vin.setAttribute('placeholder', tr('vbPh'));
    var vm = el('v410VoiceMic'); if (vm) vm.textContent = S.listening && S.listenMode === 'voice' ? tr('aiListening') : tr('aiMic');
    var sw = el('v410OwnerToggle'); if (sw && sw.setAttribute) sw.setAttribute('aria-label', tr('ownerMode'));
    var acs = el('v410AutoConfirmToggle'); if (acs && acs.setAttribute) acs.setAttribute('aria-label', tr('autoConfirm'));
    setT('v410AutoConfirmName', tr('autoConfirm')); setT('v410AutoConfirmDesc', tr('autoConfirmDesc'));
    updateOwnerToggleRow(); updateAutoConfirmToggle();
    refreshVoiceResult();
  }
  function setHint(id, txt, isErr) {
    var n = el(id); if (!n) return;
    if (!txt) { n.hidden = true; n.textContent = ''; return; }
    n.hidden = false; n.textContent = txt;
    if (isErr) { if (n.classList) n.classList.add('err'); } else { if (n.classList) n.classList.remove('err'); }
  }
  function openAiSheet() {
    injectSheets();
    S.aiOpen = true;
    var sh = el('v410AiSheet'); if (sh) sh.hidden = false;
    setHint('v410AiHint', '');
    var res = el('v410AiResult'); if (res) res.hidden = true;
    refreshSheetTexts();
    try { setTimeout(function () { var i = el('v410AiIn'); if (i && i.focus) i.focus(); }, 60); } catch (e) { }
    return true;
  }
  function closeAiSheet() { S.aiOpen = false; voiceCleanup(); stopVoice(); var sh = el('v410AiSheet'); if (sh) sh.hidden = true; }
  function openHelpSheet() { injectSheets(); S.helpOpen = true; refreshSheetTexts(); var sh = el('v410HelpSheet'); if (sh) sh.hidden = false; return true; }
  function closeHelpSheet() { S.helpOpen = false; var sh = el('v410HelpSheet'); if (sh) sh.hidden = true; }
  function openVoiceSheet() { injectSheets(); S.voiceOpen = true; refreshSheetTexts(); setHint('v410VoiceHint', ''); var sh = el('v410VoiceSheet'); if (sh) sh.hidden = false; return true; }
  function closeVoiceSheet() { S.voiceOpen = false; stopVoice(); var sh = el('v410VoiceSheet'); if (sh) sh.hidden = true; }

  function showPlan(plan) {
    S.plan = plan || null;
    var card = el('v410AiPlan'); if (!card) return;
    var res = el('v410AiResult'); if (res) res.hidden = true;
    if (!plan || !plan.ok) {
      card.hidden = true;
      if (plan && plan.err) setHint('v410AiHint', tr(plan.err), true);
      else if (!plan) setHint('v410AiHint', '');
      if (S.voiceFlow && plan && plan.err) {
        /* v412: 음성 요청이 실패한 경우에도 짧게 음성으로 안내 */
        S.voiceFlow = false; S.awaitConfirm = false; S.confirmTried = 0;
        speakTts(tr(plan.err), null);
      }
      return;
    }
    setHint('v410AiHint', '');
    card.hidden = false;
    var t = el('v410AiPlanTitle'); if (t) t.textContent = tr('aiPlanTitle') + (plan.title ? ' · ' + plan.title : '');
    var rows = el('v410AiPlanRows'); var h = '';
    for (var i = 0; i < (plan.rows || []).length; i++) h += '<div class="v410PlanRow"><span>' + esc(plan.rows[i].k) + '</span><b>' + esc(plan.rows[i].v) + '</b></div>';
    if (rows) rows.innerHTML = h;
    var api = el('v410AiPlanApi'); if (api) api.textContent = plan.apiLabel || '';
    var ap = el('v410AiApply'); if (ap) ap.disabled = false;
    /* v412 132번: 음성으로 들어온 요청이면 확인 카드와 함께 TTS로 요약 + 확인/취소 질문을 읽고 마이크를 다시 연다 */
    if (S.voiceFlow) startPlanVoice(plan);
  }
  function runAiCommand(text, fromVoice) {
    var fv = !!fromVoice;
    voiceCleanup();
    S.voiceFlow = fv;
    var plan = parseCommand(text);
    showPlan(plan);
    return plan;
  }
  function applyPlan(plan) {
    plan = plan || S.plan;
    if (!plan || !plan.ok || !plan.api || S.applying) return Promise.resolve({ ok: false });
    S.applying = true;
    var ap = el('v410AiApply'); if (ap) ap.disabled = true;
    var api = plan.api;
    return fetchJson(api.method, api.path, api.body).then(function (r) {
      S.applying = false;
      if (ap) ap.disabled = false;
      var resEl = el('v410AiResult');
      if (r && r.ok) {
        S.lastResult = 'ok';
        afterPlanApplied(plan, r);
        if (resEl) { resEl.hidden = false; resEl.textContent = tr('aiApplied') + ' · ' + (plan.apiLabel || ''); if (resEl.classList) resEl.classList.remove('err'); }
        toast(tr('aiApplied') + ' · ' + (plan.title || ''));
        return { ok: true, res: r };
      }
      S.lastResult = 'fail';
      var em = tr('aiFailed') + ' · ' + String((r && (r.error || r.detail || r.status)) || '');
      if (resEl) { resEl.hidden = false; resEl.textContent = em; if (resEl.classList) resEl.classList.add('err'); }
      toast(tr('aiFailed'));
      return { ok: false, res: r };
    }, function () {
      S.applying = false; if (ap) ap.disabled = false;
      var resEl2 = el('v410AiResult'); if (resEl2) { resEl2.hidden = false; resEl2.textContent = tr('aiFailed'); }
      toast(tr('aiFailed'));
      return { ok: false };
    });
  }
  function afterPlanApplied(plan, r) {
    var data = (r && r.data) || {};
    var bk = data.booking || null;
    try {
      var W = W389();
      if (W && Array.isArray(W.bookings)) {
        for (var i = 0; i < W.bookings.length; i++) {
          var b = W.bookings[i]; if (!b || String(b.bookingId) !== String(plan.bookingId)) continue;
          if (plan.intent === 'modify' && bk) { for (var k in bk) if (Object.prototype.hasOwnProperty.call(bk, k)) b[k] = bk[k]; }
          else if (plan.intent === 'modify') { for (var k2 in plan.changes) if (Object.prototype.hasOwnProperty.call(plan.changes, k2)) b[k2] = plan.changes[k2]; }
          else if (plan.intent === 'accept') { b.status = 'approved'; if (bk) for (var k3 in bk) if (Object.prototype.hasOwnProperty.call(bk, k3)) b[k3] = bk[k3]; }
          else if (plan.intent === 'reject') { b.status = 'rejected'; }
        }
      }
    } catch (e0) { }
    try {
      var O = OState();
      if (plan.intent === 'shop' && O) {
        var patch = plan.api.body || {};
        for (var pk in patch) {
          if (pk === 'shopId') continue;
          if (O.form) O.form[pk] = patch[pk];
          if (O.shop) O.shop[pk] = patch[pk];
          if (O.shops) for (var s = 0; s < O.shops.length; s++) if (O.shops[s] && String(O.shops[s].shopId) === String(ownerShopId())) O.shops[s][pk] = patch[pk];
        }
        try { if (window.jb381 && jb381.owner && jb381.owner.render && O.step === 'home') jb381.owner.render(); } catch (e1) { }
      }
    } catch (e2) { }
    try { if (window.jb389OwnerWin && window.jb389OwnerWin.refreshBookings) window.jb389OwnerWin.refreshBookings(); } catch (e3) { }
    try { if (window.jb389OwnerWin && window.jb389OwnerWin._render) window.jb389OwnerWin._render(); } catch (e4) { }
    sweep();
  }

  /* =====================================================================
     ③④ 음성 입력 브리지 (네이티브 STT 1순위 · Web Speech 폴백 · 텍스트 항상 가능)
     ===================================================================== */
  function langTag() {
    var lg = uiLang();
    var map = { ko: 'ko-KR', en: 'en-US', ja: 'ja-JP', zh: 'zh-CN', th: 'th-TH', vi: 'vi-VN', es: 'es-ES', ru:'ru-US' };
    return map[lg] || 'ko-KR';
  }
  function nativeBridge() {
    try { var B = window.AndroidBridge; if (B && typeof B.startListening === 'function') return B; } catch (e0) { }
    try { var N = window.AndroidNative; if (N && typeof N.startListening === 'function') return N; } catch (e1) { }
    return null;
  }
  function onNative(ev, fn) {
    try { if (typeof window.__jbOn === 'function') { window.__jbOn(ev, fn); return; } } catch (e0) { }
    try { window.addEventListener('android:' + ev, function (e) { try { fn((e && e.detail) || {}); } catch (x) { } }); } catch (e1) { }
  }
  /* ---- v412 ① 131번: 음성 인식 오류 코드별 안내 ---- */
  function srErrKey(code) {
    var c = String(code == null ? '' : code).toLowerCase();
    if (/service-not-allowed/.test(c)) return 'aiNoVoice';
    if (/not-allowed|permission/.test(c)) return 'aiMicDenied';
    if (/no-speech|no_speech|nomatch|timeout|(^|[^0-9])7([^0-9]|$)/.test(c)) return 'aiNoSpeech';
    if (/network|(^|[^0-9])2([^0-9]|$)|(^|[^0-9])1([^0-9]|$)/.test(c)) return 'aiNetErr';
    if (/busy|(^|[^0-9])8([^0-9]|$)/.test(c)) return 'aiMicBusy';
    return 'aiMicBusy';
  }
  function hintIdForMode(mode) { return mode === 'voice' ? 'v410VoiceHint' : 'v410AiHint'; }
  function clearListeningHint(id) {
    var n = el(id); if (!n || n.hidden) return;
    var tx = String(n.textContent || '');
    if (tx === tr('aiListening') || tx === tr('aiVoiceWait')) setHint(id, '', false);
  }
  function srFail(code) {
    var key = srErrKey(code);
    var hid = hintIdForMode(S.listenMode);
    stopVoice();
    if (S.awaitConfirm && S.plan && S.plan.ok) { confirmRetryOrGiveUp(key === 'aiNoSpeech' ? 'aiNoSpeech' : ''); return key; }
    setHint(hid, tr(key), true);
    if (key !== 'aiNoSpeech') toast(tr(key));
    return key;
  }
  function srEmpty() {
    var hid = hintIdForMode(S.listenMode);
    if (S.awaitConfirm && S.plan && S.plan.ok) { confirmRetryOrGiveUp('aiNoSpeech'); return 'aiNoSpeech'; }
    setHint(hid, tr('aiNoSpeech'), true);
    return 'aiNoSpeech';
  }
  var nativeWired = false;
  function wireNative() {
    if (nativeWired) return; nativeWired = true;
    onNative('srPartial', function (d) { if (!S.nativeOn) return; var tx = String((d && d.text) || '').trim(); if (tx) { S.partial = tx; if (!S.awaitConfirm) setInputText(S.listenMode, tx); } });
    onNative('srFinal', function (d) {
      if (!S.nativeOn) return;
      var tx = String((d && d.text) || S.partial || '').trim();
      stopVoice();
      if (tx) onVoiceFinal(tx);
      else srEmpty();
    });
    onNative('srError', function (d) {
      if (!S.nativeOn) return;
      var code = String((d && (d.code || d.error)) || 'other');
      srFail(code);
    });
    onNative('srEnd', function () {
      if (!S.nativeOn) return;
      var tx = String(S.partial || '').trim();
      stopVoice();
      if (tx) onVoiceFinal(tx);
      else srEmpty();
    });
  }
  function setInputText(mode, txt) {
    var id = mode === 'voice' ? 'v410VoiceIn' : 'v410AiIn';
    var n = el(id); if (n) { try { n.value = String(txt || ''); } catch (e) { } }
  }
  function stopVoice() {
    var wasNative = S.nativeOn;
    S.listening = false; S.nativeOn = false;
    try { if (S.rec && S.rec.stop) S.rec.stop(); } catch (e0) { }
    if (wasNative) {
      try { var B = nativeBridge(); if (B && B.stopListening) B.stopListening(); } catch (e1) { }
      try { var B2 = nativeBridge(); if (B2 && B2.setBeechatVoiceBasic) B2.setBeechatVoiceBasic(false); } catch (e2) { }
    }
    S.rec = null;
    var m1 = el('v410AiMic'); if (m1) { m1.textContent = tr('aiMic'); if (m1.classList) m1.classList.remove('on'); }
    var m2 = el('v410VoiceMic'); if (m2) { m2.textContent = tr('aiMic'); if (m2.classList) m2.classList.remove('on'); }
    /* v412 131번: 듣고 있어요 힌트를 정리한다 — 방금 찍은 오류 힌트(err)는 그대로 둔다 */
    clearListeningHint('v410AiHint');
    clearListeningHint('v410VoiceHint');
  }
  function startVoice(mode) {
    S.listenMode = mode || 'ai';
    if (S.listening) { stopVoice(); return true; }
    if (mode === 'voice' && S.awaitConfirm) voiceCleanup();
    if (S.speaking) stopTtsAll();
    var hintId = hintIdForMode(mode);
    var waitTxt = (S.awaitConfirm && mode !== 'voice') ? tr('aiVoiceWait') : tr('aiListening');
    var NB = nativeBridge();
    if (NB) {
      try {
        wireNative();
        S.nativeOn = true; S.listening = true; S.partial = ''; S.rec = null;
        try { if (NB.setBeechatVoiceBasic) NB.setBeechatVoiceBasic(true); } catch (e0) { }
        NB.startListening(langTag(), false, true);
        var mb = el(mode === 'voice' ? 'v410VoiceMic' : 'v410AiMic'); if (mb) { mb.textContent = tr('aiListening'); if (mb.classList) mb.classList.add('on'); }
        setHint(hintId, waitTxt, false);
        return true;
      } catch (e1) { S.nativeOn = false; S.listening = false; }
    }
    var SRec = window.SpeechRecognition || window.webkitSpeechRecognition || null;
    if (!SRec) { toast(tr('aiNoVoice')); setHint(hintId, tr('aiNoVoice'), true); return false; }
    try {
      var r = new SRec();
      try { r.lang = langTag(); } catch (e2) { }
      try { r.interimResults = true; } catch (e3) { }
      try { r.continuous = false; } catch (e4) { }
      r.onresult = function (ev) {
        try {
          var fin = '', inter = '';
          var n = (ev && ev.results && ev.results.length) || 0;
          for (var i = (ev && ev.resultIndex) || 0; i < n; i++) { var res = ev.results[i]; if (!res) continue; var tx = (res[0] && res[0].transcript) || ''; if (res.isFinal) fin += tx; else inter += tx; }
          var got = String(fin || inter || '').trim();
          if (got) { S.partial = got; if (!S.awaitConfirm) setInputText(S.listenMode, got); }
          if (String(fin).trim()) { var say = String(fin).trim(); stopVoice(); onVoiceFinal(say); }
        } catch (e5) { }
      };
      r.onerror = function (ev) { if (!S.listening) return; var code = (ev && (ev.error || ev.code)) || ''; srFail(code); };
      r.onend = function () {
        if (!S.listening) return;
        var tx = String(S.partial || '').trim();
        stopVoice();
        if (tx) onVoiceFinal(tx); else srEmpty();
      };
      S.rec = r; S.listening = true; S.partial = '';
      var mb2 = el(mode === 'voice' ? 'v410VoiceMic' : 'v410AiMic'); if (mb2) { mb2.textContent = tr('aiListening'); if (mb2.classList) mb2.classList.add('on'); }
      setHint(hintId, waitTxt, false);
      r.start();
      return true;
    } catch (e6) { S.listening = false; toast(tr('aiNoVoice')); setHint(hintId, tr('aiNoVoice'), true); return false; }
  }
  function onVoiceFinal(text) {
    var tx = String(text == null ? '' : text).trim(); if (!tx) return;
    /* v412 132번: 확인 대기 중이면 말로 확인/취소를 받아 자동으로 적용/취소 */
    if (S.awaitConfirm && S.plan && S.plan.ok) { handleConfirmReply(tx); return; }
    if (S.listenMode === 'voice') {
      setInputText('voice', tx);
      runVoiceBooking(tx);
    } else {
      setInputText('ai', tx);
      runAiCommand(tx, true);
    }
  }

  /* =====================================================================
     v412 ② 132번 — TTS 낭독 + 말로 확인/취소 (무터치)
     경로: AndroidNative.speak(4인자 완료 콜백) → AndroidBridge.speak(글자 수 안전 타이머) → speechSynthesis(onend/onerror + 안전 타이머)
     ===================================================================== */
  function stopTtsAll() {
    S.ttsTok++;
    if (S.ttsTimer) { try { clearTimeout(S.ttsTimer); } catch (e0) { } S.ttsTimer = 0; }
    S.speaking = false;
    try { if (window.speechSynthesis && typeof window.speechSynthesis.cancel === 'function') window.speechSynthesis.cancel(); } catch (e1) { }
    try { var N = window.AndroidNative; if (N && typeof N.stopSpeech === 'function') N.stopSpeech(); } catch (e2) { }
    try { var N2 = window.AndroidNative; if (N2 && typeof N2.stopSpeak === 'function') N2.stopSpeak(); } catch (e2b) { }
    try { var B = window.AndroidBridge; if (B && typeof B.stopSpeaking === 'function') B.stopSpeaking(); } catch (e3) { }
    try { var B2 = window.AndroidBridge; if (B2 && typeof B2.stopSpeak === 'function') B2.stopSpeak(); } catch (e3b) { }
    try { var B3 = window.AndroidBridge; if (B3 && typeof B3.ttsStop === 'function') B3.ttsStop(); } catch (e3c) { }
  }
  function speakTts(text, onDone) {
    var say = String(text == null ? '' : text).replace(/\s+/g, ' ').trim();
    if (!say) { if (onDone) { try { onDone(false); } catch (e0) { } } return false; }
    stopTtsAll();
    var tok = S.ttsTok;
    S.lastTts = say; S.speaking = true;
    S.ttsLog.push({ text: say.length > 300 ? say.slice(0, 300) : say, at: Date.now() });
    if (S.ttsLog.length > 20) S.ttsLog.shift();
    try { window.__jb410Tts = { text: say, at: Date.now() }; } catch (eW0) { }
    var finished = false;
    function finish(ok) {
      if (finished) return; finished = true;
      if (tok !== S.ttsTok) return;
      if (S.ttsTimer) { try { clearTimeout(S.ttsTimer); } catch (eT) { } S.ttsTimer = 0; }
      S.speaking = false;
      if (onDone) { try { onDone(ok !== false); } catch (eC) { } }
    }
    var lang = langTag();
    /* ① AndroidNative.speak(문장, 언어, onDone, 덕킹) — ttsDone 이벤트로 완료 */
    var N = null; try { N = window.AndroidNative; } catch (e1) { }
    if (N && N.ok && typeof N.speak === 'function') {
      var sync = true, syncRes = null;
      try {
        N.speak(say, lang, function (ok) {
          if (sync) { syncRes = !!ok; return; }
          finish(ok !== false);
        }, true);
      } catch (eN) { syncRes = false; }
      sync = false;
      if (syncRes === null) {
        var g1 = Math.max(4000, Math.min(20000, say.length * 260)) + 800;
        S.ttsTimer = setTimeout(function () { finish(true); }, g1);
        return true;
      }
    }
    /* ② AndroidBridge.speak(문장, 언어, 덕킹) — 완료 콜백 없는 브리지 → 글자 수 기반 안전 타이머 */
    var B = null; try { B = window.AndroidBridge; } catch (e2) { }
    if (B && typeof B.speak === 'function') {
      var rid = '';
      try { rid = B.speak(say, lang, true); } catch (eB1) { try { rid = B.speak(say, lang); } catch (eB2) { rid = ''; } }
      if (rid !== '' && rid !== undefined && rid !== null) {
        var ms = Math.max(1500, Math.min(12000, say.length * 200 + 800));
        S.ttsTimer = setTimeout(function () { finish(true); }, ms);
        return true;
      }
    }
    /* ③ 웹 speechSynthesis — onend/onerror + 안전 타이머 */
    try {
      if (window.speechSynthesis && typeof window.SpeechSynthesisUtterance !== 'undefined') {
        var u = new window.SpeechSynthesisUtterance(say);
        u.lang = lang; u.rate = 1; u.pitch = 1;
        u.onend = function () { finish(true); };
        u.onerror = function () { finish(false); };
        try { if (typeof window.speechSynthesis.cancel === 'function') window.speechSynthesis.cancel(); } catch (eC) { }
        window.speechSynthesis.speak(u);
        var wms = Math.max(2000, Math.min(15000, say.length * 180 + 1200));
        S.ttsTimer = setTimeout(function () { finish(true); }, wms);
        return true;
      }
    } catch (eW) { }
    S.speaking = false;
    if (onDone) { try { onDone(false); } catch (eD) { } }
    return false;
  }
  function voiceCleanup() {
    stopTtsAll();
    S.awaitConfirm = false; S.voiceFlow = false; S.confirmTried = 0;
    if (S.listening) stopVoice();
  }
  function planSpeechText(plan) {
    if (!plan || !plan.ok) return (plan && plan.err) ? tr(plan.err) : '';
    var parts = [];
    if (plan.title) parts.push(String(plan.title));
    var rows = plan.rows || [];
    for (var i = 0; i < rows.length && i < 5; i++) {
      var r = rows[i] || {};
      var k = String(r.k || ''), v = String(r.v || '');
      if (!v) continue;
      if (k === tr('aiPlanTitle')) continue;
      v = v.replace(/\s*→\s*/g, ', ');
      parts.push((k ? k + ' ' : '') + v);
    }
    var body = parts.join('. ');
    return (body ? body + '. ' : '') + tr('aiTtsAsk');
  }
  function startPlanVoice(plan) {
    if (!S.voiceFlow || !plan || !plan.ok) return false;
    S.awaitConfirm = true; S.confirmTried = 0; S.partial = '';
    setHint('v410AiHint', tr('aiVoiceWait'), false);
    speakTts(planSpeechText(plan), function () { reopenMicAfterTts(); });
    return true;
  }
  function reopenMicAfterTts() {
    if (!S.awaitConfirm || !S.aiOpen || !S.plan || !S.plan.ok) return false;
    if (S.listening) return true;
    return startVoice('ai');
  }
  /* ---- 7개 국어 긍정/부정 판별 ---- */
  var CONF_POS = [
    '확인', '적용', '수락', '승인', '오케이', '좋아', '해줘', '맞아', '그래',
    '=응', '=네', '=예', '=어', '=넵', '=넹',
    'confirm', '=yes', '=yeah', '=yep', '=ok', '=okay', 'apply', 'accept', 'approve', 'sure', 'correct',
    '確認', 'はい', 'ええ', 'オーケー', 'いいよ', 'お願い', '承諾', '了解', '=うん',
    '确认', '好的', '可以', '接受', '同意', '没错', '=是', '=好', '=行', '=对',
    'ยืนยัน', 'ใช่', 'ครับ', 'ค่ะ', 'โอเค', 'ได้', 'ตกลง', 'ยอมรับ',
    'xác nhận', '=vâng', '=có', '=được', 'đồng ý', '=ừ',
    'confirmar', '=sí', '=si', '=vale', 'aceptar', 'de acuerdo', '=claro', 'correcto', 'hazlo'
  ];
  var CONF_NEG = [
    '취소', '아니', '아뇨', '그만', '안해', '안돼', '거절', '말고', '하지마', '하지 마', '싫어', '안할래',
    'cancel', 'decline', 'reject', 'nevermind', '=no', '=nope', '=stop', '=dont', "don't", 'not now', '=never',
    'キャンセル', 'いいえ', 'いや', 'やめ', 'だめ', '拒否', 'しない', '不要', 'けっこう', '=ない',
    '取消', '不要', '不是', '不行', '拒绝', '算了', '不好', '不可以', '不用', '不了',
    'ยกเลิก', 'ไม่', 'หยุด', 'ไม่ต้อง', 'ไม่ใช่',
    'hủy', 'huỷ', 'không', 'thôi', 'từ chối', '=dừng', '=thoi', '=khong',
    'cancelar', 'nunca', 'detener', 'rechazar'
  ];
  function normSpeech(s) {
    var x = String(s == null ? '' : s).toLowerCase();
    try { if (x.normalize) x = x.normalize('NFD'); } catch (e0) { }
    x = x.replace(/[\u0300-\u036f]/g, '');
    x = x.replace(/[\s.,!?~。、！？，·…"'“”‘’()\[\]{}:;\/\\\-]/g, '');
    return x;
  }
  function confirmVerdict(text) {
    var raw = String(text == null ? '' : text).toLowerCase();
    var toks = raw.split(/[\s.,!?~。、！？，·…"'“”‘’()\[\]{}:;\/\\\-]+/);
    var normToks = [];
    for (var t = 0; t < toks.length; t++) { var nt = normSpeech(toks[t]); if (nt) normToks.push(nt); }
    var compact = normSpeech(raw);
    function hit(list) {
      for (var i = 0; i < list.length; i++) {
        var e = list[i]; var exact = e.charAt(0) === '=';
        var kn = normSpeech(exact ? e.slice(1) : e);
        if (!kn) continue;
        if (exact) {
          for (var k = 0; k < normToks.length; k++) if (normToks[k] === kn) return true;
        } else if (compact.indexOf(kn) >= 0) return true;
      }
      return false;
    }
    if (hit(CONF_NEG)) return 'neg';
    if (hit(CONF_POS)) return 'pos';
    return '';
  }
  function handleConfirmReply(text) {
    var v = confirmVerdict(text);
    var plan = S.plan;
    if (!plan || !plan.ok) { S.awaitConfirm = false; return v; }
    if (v === 'neg') {
      S.awaitConfirm = false; S.voiceFlow = false; S.confirmTried = 0; S.plan = null;
      var card = el('v410AiPlan'); if (card) card.hidden = true;
      setHint('v410AiHint', '');
      speakTts(tr('aiCancelled'), null);
      return 'neg';
    }
    if (v === 'pos') {
      S.awaitConfirm = false; S.voiceFlow = false; S.confirmTried = 0;
      setHint('v410AiHint', '');
      applyPlan(plan).then(function (r) {
        speakTts(tr((r && r.ok) ? 'aiApplied' : 'aiFailed'), null);
      });
      return 'pos';
    }
    confirmRetryOrGiveUp('');
    return '';
  }
  function confirmRetryOrGiveUp(reasonKey) {
    if (!S.awaitConfirm || !S.plan || !S.plan.ok) return false;
    stopTtsAll();
    if (S.listening) stopVoice();
    if (S.confirmTried < 1) {
      S.confirmTried++;
      setHint('v410AiHint', tr('aiVoiceWait'), false);
      var say = (reasonKey ? tr(reasonKey) + ' ' : '') + tr('aiTtsAsk');
      speakTts(say, function () { reopenMicAfterTts(); });
      return true;
    }
    /* 두 번째 실패 — 무한 재질문 금지: 확인 대기만 끄고 수동 버튼을 안내 */
    S.awaitConfirm = false; S.voiceFlow = false;
    setHint('v410AiHint', tr('aiTapButtons'), false);
    return false;
  }

  /* =====================================================================
     ④ 무터치 음성 예약 + 클룩 제휴 링크 fallback
     ===================================================================== */
  var REGION_GROUPS = [
    ['방콕', ['방콕', 'bangkok', 'bkk', 'กรุงเทพ', 'กรุงเทพฯ']],
    ['파타야', ['파타야', 'pattaya', 'พัทยา']],
    ['치앙마이', ['치앙마이', 'chiang mai', 'chiangmai', 'เชียงใหม่']],
    ['푸켓', ['푸켓', 'phuket', 'ภูเก็ต']],
    ['다낭', ['다낭', 'da nang', 'danang', 'đà nẵng']],
    ['나트랑', ['나트랑', 'nha trang', 'nhatrang']],
    ['호치민', ['호치민', '호찌민', 'ho chi minh', 'hồ chí minh', '사이공', 'saigon', 'sài gòn']],
    ['하노이', ['하노이', 'hanoi', 'hà nội']],
    ['세부', ['세부', 'cebu']],
    ['발리', ['발리', 'bali']],
    ['도쿄', ['도쿄', 'tokyo', '東京', 'とうきょう']],
    ['오사카', ['오사카', 'osaka', '大阪']],
    ['후쿠오카', ['후쿠오카', 'fukuoka', '福岡']],
    ['교토', ['교토', 'kyoto', '京都']],
    ['싱가포르', ['싱가포르', 'singapore', 'สิงคโปร์']],
    ['타이베이', ['타이베이', 'taipei', '台北']],
    ['홍콩', ['홍콩', 'hong kong', 'hongkong', '香港']],
    ['서울', ['서울', 'seoul']],
    ['제주', ['제주', 'jeju']],
    ['쿠알라룸푸르', ['쿠알라룸푸르', 'kuala lumpur', 'kl']],
    ['마닐라', ['마닐라', 'manila']]
  ];
  var CAT_WORDS = [
    ['massage', /마사지|스파|사우나|massage|spa|sauna|นวด|สปา|mát xa/i],
    ['beauty', /네일|뷰티|미용|속눈썹|헤어|nail|beauty|salon|เล็บ|ความงาม|làm đẹp/i],
    ['food', /맛집|식당|음식|카페|레스토랑|밥|food|restaurant|cafe|dining|ร้านอาหาร|카페|nhà hàng|quán ăn|comida/i],
    ['hotel', /호텔|숙소|리조트|hotel|resort|stay|โรงแรม|khách sạn/i],
    ['tour', /투어|티켓|tour|ticket|ทัวร์|บัตร|du lịch/i],
    ['tattoo', /타투|문신|tattoo|รอยสัก|xăm/i],
    ['suit', /정장|양복|suit|สูท|vest/i],
    ['activity', /액티비티|activity|กิจกรรม|hoạt động/i]
  ];
  function regionAliases(region) {
    for (var i = 0; i < REGION_GROUPS.length; i++) if (REGION_GROUPS[i][0] === region) return REGION_GROUPS[i][1];
    return [String(region || '').toLowerCase()];
  }
  function parseBookingQuery(text) {
    var raw = String(text == null ? '' : text).trim();
    var s = raw.toLowerCase();
    var out = { raw: raw, date: '', time: '', party: 0, region: '', category: '' };
    var dts = findDateTokens(raw); if (dts.length) out.date = dts[dts.length - 1].date;
    var tms = findTimeTokens(raw); if (tms.length) out.time = tms[tms.length - 1].hhmm;
    out.party = findParty(raw);
    for (var i = 0; i < REGION_GROUPS.length; i++) {
      var al = REGION_GROUPS[i][1];
      for (var k = 0; k < al.length; k++) { if (al[k].length >= 2 && s.indexOf(String(al[k]).toLowerCase()) >= 0) { out.region = REGION_GROUPS[i][0]; break; } }
      if (out.region) break;
    }
    for (var c = 0; c < CAT_WORDS.length; c++) { if (CAT_WORDS[c][1].test(s)) { out.category = CAT_WORDS[c][0]; break; } }
    return out;
  }
  function shopRegionMatch(sh, region) {
    if (!region) return true;
    var al = regionAliases(region);
    var hay = (String(sh.name || '') + ' ' + String(sh.region || '') + ' ' + String(sh.city || '') + ' ' + String(sh.country || '')).toLowerCase();
    for (var i = 0; i < al.length; i++) if (hay.indexOf(String(al[i]).toLowerCase()) >= 0) return true;
    return false;
  }
  function shopCatMatch(sh, cat) {
    if (!cat) return true;
    var sc = String(sh.category || '').toLowerCase();
    if (sc === cat) return true;
    if (cat === 'food' && (sc === 'restaurant' || sc === 'cafe')) return true;
    if (cat === 'massage' && sc === 'spa') return true;
    return false;
  }
  function matchShops(parsed) {
    var R = R381();
    var list = (R && Array.isArray(R.shops)) ? R.shops : null;
    if (!list) return { loading: true, list: [], total: 0 };
    var out = [];
    for (var i = 0; i < list.length; i++) {
      var sh = list[i]; if (!sh) continue;
      if (!parsed.category && !parsed.region) continue;
      if (!shopCatMatch(sh, parsed.category)) continue;
      if (!shopRegionMatch(sh, parsed.region)) continue;
      out.push(sh);
    }
    return { loading: false, list: out.slice(0, 4), total: out.length };
  }
  function klookQuery(parsed) {
    var catK = { massage: '마사지 스파', beauty: '뷰티 네일', food: '맛집 카페', hotel: '호텔', tour: '투어 티켓', tattoo: '타투', suit: '맞춤정장', activity: '액티비티' };
    var r = parsed.region || '';
    var c = catK[parsed.category] || '투어 티켓';
    return (r ? r + ' ' : '') + c;
  }
  function klookUrl(q) {
    try { if (window.jb380 && window.jb380.klook && typeof window.jb380.klook.url === 'function') { var u = window.jb380.klook.url(q); if (u && u.indexOf('klook.com') >= 0 && u.indexOf('aid=') >= 0) return u; } } catch (e0) { }
    return 'https://www.klook.com/ko/search/result/?query=' + encodeURIComponent(q) + '&aid=150406';
  }
  function openExtUrl(u) {
    var url = String(u || ''); if (!url) return false;
    try { if (window.jb215 && typeof window.jb215.openUrl === 'function') { window.jb215.openUrl(url); return true; } } catch (e0) { }
    try { if (window.AndroidBridge && typeof window.AndroidBridge.openExternal === 'function') { window.AndroidBridge.openExternal(url); return true; } } catch (e1) { }
    try { window.open(url, '_blank'); return true; } catch (e2) { }
    try { location.href = url; return true; } catch (e3) { }
    return false;
  }
  function refreshVoiceResult() {
    var res = el('v410VoiceResult'); if (!res) return;
    var parsed = S.vbParsed;
    if (!parsed) { res.innerHTML = ''; return; }
    var h = '';
    if (S.vbLoading) { h = '<p class="v410Hint">' + esc(tr('vbSearching')) + '</p>'; res.innerHTML = h; return; }
    var m = S.vbMatches;
    if (m && m.list && m.list.length) {
      h += '<p class="v410Hint" id="v410VoiceMatchTitle" style="margin-bottom:6px">' + esc(tr('vbMatchTitle')) + ' · ' + m.list.length + '</p>';
      for (var i = 0; i < m.list.length; i++) {
        var sh = m.list[i];
        var meta = [sh.region || sh.city || '', String(sh.category || '')].filter(function (x) { return !!x; }).join(' · ');
        var when = [];
        if (parsed.date) when.push(parsed.date);
        if (parsed.time) when.push(parsed.time);
        if (parsed.party) when.push(parsed.party + tr('lbParty'));
        h += '<div class="v410ShopCard" data-v410-shop="' + esc(sh.shopId) + '">' +
          '<div class="v410ShopTop"><b>' + esc(sh.name || '') + '</b><em>' + esc(String(sh.category || '')) + '</em></div>' +
          '<div class="v410ShopMeta">' + esc(meta) + (when.length ? ' · ' + esc(when.join(' ')) : '') + '</div>' +
          '<button type="button" class="v410BookBtn" data-v410="vbBook" data-shop="' + esc(sh.shopId) + '">' + esc(tr('vbBook')) + '</button></div>';
      }
    } else {
      h += '<div class="v410KlookCard" id="v410KlookCard" data-v410-klook="1">' +
        '<b>' + esc(tr('vbNoMatch')) + '</b>' +
        '<p>' + esc((parsed.region || '') + ' ' + (parsed.category || '') + (parsed.date ? ' · ' + parsed.date : '') + (parsed.time ? ' ' + parsed.time : '') + (parsed.party ? ' · ' + parsed.party + tr('lbParty') : '')) + '</p>' +
        '<button type="button" class="v410KlookGo" id="v410KlookGo" data-v410="klookGo" data-url="' + esc(S.vbFallbackUrl || '') + '">' + esc(tr('vbKlook')) + '</button>' +
        '<p class="v410KlookNote">' + esc(tr('vbKlookNote')) + '</p></div>';
    }
    res.innerHTML = h;
  }
  function runVoiceBooking(text) {
    var parsed = parseBookingQuery(text);
    if (!parsed.category && !parsed.region) { setHint('v410VoiceHint', tr('vbNeed'), true); return { ok: false, err: 'need' }; }
    S.vbParsed = parsed; S.vbMatches = null; S.vbFallbackUrl = klookUrl(klookQuery(parsed)); S.vbLoading = false;
    setHint('v410VoiceHint', '');
    ensureShopsThen(function (ok) {
      if (!ok) { S.vbMatches = { list: [], total: 0 }; S.vbLoading = false; refreshVoiceResult(); return; }
      S.vbMatches = matchShops(parsed);
      S.vbLoading = false;
      refreshVoiceResult();
    });
    var m0 = matchShops(parsed);
    if (!m0.loading) { S.vbMatches = m0; refreshVoiceResult(); }
    else { S.vbLoading = true; refreshVoiceResult(); }
    return { ok: true, parsed: parsed };
  }
  function openMatchedShop(shopId, parsed) {
    parsed = parsed || S.vbParsed || { date: '', time: '', party: 0 };
    closeVoiceSheet();
    try { if (typeof window.jbOpenMessenger === 'function') window.jbOpenMessenger({ tab: 'autoreserve' }); } catch (e0) { }
    ensureShopsThen(function (ok) {
      if (!ok) { toast(tr('aiNoBooking')); return; }
      try { if (window.jb381 && jb381.book && jb381.book.openShop) jb381.book.openShop(shopId); } catch (e1) { }
      var tries = 0;
      (function wait() {
        var RR = R381();
        if (RR && RR.shop && String(RR.shop.shopId) === String(shopId) && RR.days) {
          var secs = (RR.shop.sections || []).filter(function (x) { return x && x.enabled !== false; });
          var secPick = null; for (var i = 0; i < secs.length; i++) { if ((secs[i].items || []).length) { secPick = secs[i]; break; } }
          if (!RR.itemId && secPick && secPick.items && secPick.items.length) RR.itemId = secPick.items[0].id;
          if (parsed.date) RR.date = parsed.date;
          if (parsed.time) RR.time = parsed.time;
          if (parsed.party) RR.party = parsed.party;
          RR.note = '';
          try { jb381.book.paint(); } catch (e2) { }
          try { if (window.jb394 && jb394.startFromDetail) { jb394.startFromDetail(RR); toast(tr('vbGoShop')); } } catch (e3) { }
          sweep();
          return;
        }
        tries++; if (tries > 50) { toast(tr('vbGoShop')); return; }
        setTimeout(wait, 120);
      })();
    });
    return true;
  }

  /* =====================================================================
     DOM 주입 — 작업 표시줄 [AI] [?] · HoneyWay [음성 예약] · 시트
     ===================================================================== */
  function ensureDockButtons() {
    try {
      var dock = el('v402Dock'); if (!dock || dock.hidden) return;
      var ai = el('v410DockAI'), hp = el('v410DockHelp');
      var toggle = el('v408DockToggle');
      if (!ai) {
        ai = document.createElement('button'); ai.type = 'button'; ai.id = 'v410DockAI'; ai.className = 'v402DockBtn v410DockAI';
        ai.setAttribute('data-v410', 'dockAI'); ai.setAttribute('data-ic', 'AI'); ai.setAttribute('aria-label', tr('aiTitle')); ai.title = tr('aiTitle');
        ai.innerHTML = '<span class="v404Lb">AI</span>';
        if (toggle && toggle.parentNode === dock) dock.insertBefore(ai, toggle); else dock.appendChild(ai);
      }
      /* v418 ⑤(137번): 하단 바 ? 버튼 → 사장님 AI 시트 안쪽 ? 버튼(#v418AiHelp)으로 이동 */
      if (hp && hp.parentNode) hp.parentNode.removeChild(hp);
    } catch (e) { }
  }
  function ensureVoiceBookBtn() {
    try {
      var head = el('v392HomeHead'); if (!head) return;
      if (el('v410VoiceBookBtn')) return;
      var b = document.createElement('button'); b.type = 'button'; b.id = 'v410VoiceBookBtn'; b.setAttribute('data-v410', 'voiceBook');
      b.setAttribute('aria-label', tr('vbBtn')); b.title = tr('vbBtn');
      b.textContent = tr('vbBtn');
      var fq = el('v396FontQuickBtn');
      if (fq && fq.parentNode === head) head.insertBefore(b, fq); else head.appendChild(b);
    } catch (e) { }
  }
  function sweep() {
    S.sweepAt = Date.now();
    try { autoOwnerOn(); } catch (eA0) { }
    applyRoot();
    try { ensureDockButtons(); } catch (e0) { }
    try { ensureVoiceBookBtn(); } catch (e1) { }
    try { ensureOwnerToggleRow(); } catch (e2) { }
    try { ensureAutoConfirmBox(); } catch (e3) { }
    try { applyOwnerBadges(); } catch (e4) { }
    try { applyMineBadges(); } catch (e5) { }
    try { applyRoomAugment(); } catch (e6) { }
    if (!S.ownerOn) { enforceOffSoft(); }
  }
  function enforceOffSoft() {
    try { var p = window.jb400OwnerPip; if (p && p.state) { var st = p.state(); if (st && ((st.hw && st.hw.state !== 'closed') || (st.chat && st.chat.state !== 'closed'))) { if (st.hw) st.hw.state = 'closed'; if (st.chat) st.chat.state = 'closed'; if (p.applyLayout) p.applyLayout(); } } } catch (e0) { }
    try { var om = el('v381OwnerModal'); if (om && !om.hidden) { var j = O381(); if (j && j.sector && j.sector.switchTo) j.sector.switchTo('user'); } } catch (e1) { }
  }

  /* =====================================================================
     이벤트
     ===================================================================== */
  function onDocClick(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      var n = null; try { n = tg.closest('[data-v410]'); } catch (e0) { }
      if (!n) {
        /* 시트 바깥 탭 → 닫기 */
        if (tg.id === 'v410AiSheet') { closeAiSheet(); return; }
        if (tg.id === 'v410HelpSheet') { closeHelpSheet(); return; }
        if (tg.id === 'v410VoiceSheet') { closeVoiceSheet(); return; }
        return;
      }
      var act = String(n.getAttribute('data-v410') || '');
      try { ev.preventDefault(); } catch (e1) { }
      try { ev.stopPropagation(); } catch (e2) { }
      if (act === 'ownerToggle') {
        if (!isOwnerAccount()) { toast(tr('ownerLocked')); return; }
        toggleOwnerMode(); return;
      }
      if (act === 'autoConfirmToggle') { setAutoConfirm(!autoConfirmValue()); return; }
      if (act === 'dockAI') { openAiSheet(); return; }
      if (act === 'dockHelp') { openHelpSheet(); return; }
      if (act === 'aiClose') { closeAiSheet(); return; }
      if (act === 'helpClose') { closeHelpSheet(); return; }
      if (act === 'voiceClose') { closeVoiceSheet(); return; }
      if (act === 'aiMic') { startVoice('ai'); return; }
      if (act === 'voiceMic') { startVoice('voice'); return; }
      if (act === 'aiSend') {
        var inp = el('v410AiIn'); var tx = inp ? String(inp.value || '').trim() : '';
        if (!tx) { setHint('v410AiHint', tr('aiEmpty'), true); return; }
        runAiCommand(tx); return;
      }
      if (act === 'aiEx') {
        var idx = Number(n.getAttribute('data-idx')); var exKey = ['aiEx1', 'aiEx2', 'aiEx3', 'aiEx4', 'aiEx5'][idx] || '';
        setInputText('ai', tr(exKey)); runAiCommand(tr(exKey)); return;
      }
      if (act === 'aiCancel') { voiceCleanup(); S.plan = null; showPlan(null); setHint('v410AiHint', ''); var card = el('v410AiPlan'); if (card) card.hidden = true; return; }
      if (act === 'aiApply') {
        var wasVoiceApply = !!(S.voiceFlow || S.awaitConfirm);
        voiceCleanup();
        applyPlan(S.plan).then(function (r) { if (wasVoiceApply) speakTts(tr((r && r.ok) ? 'aiApplied' : 'aiFailed'), null); });
        return;
      }
      if (act === 'voiceBook') { openVoiceSheet(); return; }
      if (act === 'voiceGo') {
        var vi = el('v410VoiceIn'); var vtx = vi ? String(vi.value || '').trim() : '';
        if (!vtx) { setHint('v410VoiceHint', tr('vbNeed'), true); return; }
        runVoiceBooking(vtx); return;
      }
      if (act === 'vbBook') { openMatchedShop(String(n.getAttribute('data-shop') || ''), S.vbParsed); return; }
      if (act === 'klookGo') { openExtUrl(String(n.getAttribute('data-url') || S.vbFallbackUrl || '')); return; }
      if (act === 'altChip') {
        var shop = String(n.getAttribute('data-shop') || ''); var dt = String(n.getAttribute('data-date') || ''); var tm = String(n.getAttribute('data-time') || ''); var pt = Number(n.getAttribute('data-party') || 2);
        try { var j = O381(); if (j && j.room && j.room.close) j.room.close(); } catch (e3) { }
        try { if (typeof window.jbOpenMessenger === 'function') window.jbOpenMessenger({ tab: 'autoreserve' }); } catch (e4) { }
        rebookAt(shop, dt, tm, pt);
        return;
      }
    } catch (e) { }
  }
  function onDocKey(ev) {
    try {
      if (!ev || (ev.key !== 'Enter' && ev.keyCode !== 13)) return;
      var tg = ev.target; if (!tg) return;
      if (tg.id === 'v410AiIn') { var tx = String(tg.value || '').trim(); if (tx) runAiCommand(tx); }
      else if (tg.id === 'v410VoiceIn') { var vtx = String(tg.value || '').trim(); if (vtx) runVoiceBooking(vtx); }
    } catch (e) { }
  }

  /* =====================================================================
     초기화
     ===================================================================== */
  function init() {
    if (S.started) return; S.started = true;
    S.ownerOn = readOwnerOn();
    applyRoot();
    try { injectCss(); } catch (e0) { }
    try { injectSheets(); } catch (e1) { }
    try { document.addEventListener('click', onDocClick, true); } catch (e2) { }
    try { document.addEventListener('keydown', onDocKey, false); } catch (e3) { }
    try { setInterval(function () { if (document.hidden) return; sweep(); }, 400); } catch (e4) { }
    try { setTimeout(sweep, 60); } catch (e5) { }
    try { setTimeout(sweep, 900); } catch (e6) { }
    try { setTimeout(sweep, 2200); } catch (e7) { }
  }

  /* =====================================================================
     내보내기
     ===================================================================== */
  window.jb410OwnerMode = {
    LS: LS_OWNER,
    isOn: function () { return !!S.ownerOn; },
    setOn: setOwnerOn, toggle: toggleOwnerMode,
    isOwnerAccount: isOwnerAccount, autoOwnerOn: autoOwnerOn
  };
  window.jb410 = {
    version: VERSION, LS_OWNER: LS_OWNER, LANG7: LANG7, T: T,
    tr: tr, uiLang: uiLang,
    state: function () { return S; },
    isOwnerOn: function () { return !!S.ownerOn; }, setOwnerOn: setOwnerOn, toggleOwnerMode: toggleOwnerMode,
    isOwnerAccount: isOwnerAccount,
    ensureOwnerToggleRow: ensureOwnerToggleRow,
    autoConfirmValue: autoConfirmValue, setAutoConfirm: setAutoConfirm,
    badgeListFor: badgeListFor, holdMinutesLeft: holdMinutesLeft, applyBadges: function () { applyOwnerBadges(); applyMineBadges(); applyRoomAugment(); },
    openAiSheet: openAiSheet, closeAiSheet: closeAiSheet, openHelpSheet: openHelpSheet, closeHelpSheet: closeHelpSheet,
    parseCommand: parseCommand, runAiCommand: runAiCommand, showPlan: showPlan, applyPlan: applyPlan,
    openVoiceSheet: openVoiceSheet, closeVoiceSheet: closeVoiceSheet, parseBookingQuery: parseBookingQuery, matchShops: matchShops,
    runVoiceBooking: runVoiceBooking, openMatchedShop: openMatchedShop, klookQuery: klookQuery, klookUrl: klookUrl,
    rebookAt: rebookAt,
    parse: { findTimeTokens: findTimeTokens, findDateTokens: findDateTokens, findParty: findParty, extractNote: extractNote, findFx: findFx, findMood: findMood },
    _voiceFinal: function (text, mode) { S.listenMode = mode || 'ai'; stopVoice(); onVoiceFinal(text); },
    _voice: {
      speak: speakTts, stop: stopTtsAll, cleanup: voiceCleanup, verdict: confirmVerdict, srErrKey: srErrKey, planSpeech: planSpeechText,
      state: function () { return { speaking: S.speaking, lastTts: S.lastTts, ttsLog: S.ttsLog.slice(), awaitConfirm: S.awaitConfirm, voiceFlow: S.voiceFlow, confirmTried: S.confirmTried, listening: S.listening, listenMode: S.listenMode, partial: S.partial }; }
    },
    _sweep: sweep
  };

  try {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  } catch (eI) { }
})();
