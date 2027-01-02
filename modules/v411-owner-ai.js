/* =====================================================================
   v411 June bee (1.0.211 / 411) — 오너 AI 도우미 3종
   ---------------------------------------------------------------------
   · ① 118-7번 가격표·메뉴판 사진 → 메뉴명·가격·소요시간 자동 입력
        · 오너 모드 [2. 섹션 · 품목] 탭에 [메뉴판 사진 스캔] 버튼 (#v411MenuScanBtn)
        · 사진을 여러 장 이어서 추가(다중 페이지 누적 스캔) → 후보 리스트에 계속 쌓임
        · AI 비전 경로: 개인 Gemini 키(BYOK · v382 directCall) 우선 → 없으면 기존 워커 AI 프록시
          (v382 workerCall · june-bee-ai 워커 루트 · 새 엔드포인트를 지어내지 않음) → 실패 시 안전 안내 + 직접 추가
          · 모델이 JSON 이 아니면 텍스트 파싱 폴백(한 줄 메뉴명 + 가격 + 소요시간/시간)
        · 후보 리스트: 체크박스 탭 순서대로 1, 2, 3 ... 번호 배지 · 위/아래 버튼 · 드래그로 순서 변경
        · 반영 전 이름·가격·소요시간 수정 · 제외(✕) 가능
        · [선택 품목 추가] 버튼을 누른 뒤에만 체크 번호순으로 정렬되어 현재 섹션 품목에 추가(최대 40개)
        · 추가 후에는 [섹션 · 품목 저장]을 눌러야 서버에 반영됨
   · ② 118-2번 고객 요청 메모 핵심 요약·하이라이트 (API 0원 · 로컬 규칙 요약)
        · 오너 예약 현황 카드(.v389Bk) · 오너 예약 수신함 카드(.v381OwnerBk) · 예약방 카드(.v381CardRow)의
          요청 메모(memo / note / request)에서 핵심 키워드 추출:
          강도(약/중/강) · 부위 · 알레르기 · 인원 변경 · 시간 변경 · 주의 · 요청
        · 키워드를 색 강조(mark.v411Hl)하고 요약 배지(.v411MemoSum)를 메모 바로 아래에 표시
        · 7개 국어 배지 라벨 (ko/en/ja/zh/th/vi/es)
   · ③ 118-9번 하루 요약 브리핑 (API 0원 · 로컬 계산)
        · 예약 현황 상단 요약 1줄(#v389Summary) 아래에 [하루 브리핑] 버튼 (#v411BriefBtn)
        · 모달: 오늘 총 건수 · 승인 · 대기 · 취소 · 노쇼 · 완료 · 거절 · 예상 매출(승인+완료 · 현장 결제)
        · 통화가 여러 개면 통화별 합계, 견적(quoteOnly) 예약은 매출에서 제외하고 건수만 안내
   ---------------------------------------------------------------------
   · ES5 · index.html 무증가 — v347-gems.js 끝 v411-loader 가 v410-ai.js 다음에 불러온다.
   · 신규 API: window.jb411
   · 결제 없음 · 서버 쓰기 없음(섹션 품목은 기존 [섹션 · 품목 저장] 흐름 그대로)
   ===================================================================== */
(function () {
  'use strict';
  if (typeof window === 'undefined') return;
  if (window.jb411) return;

  var VERSION = 411;
  var LANG7 = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  var CURS = ['THB', 'KRW', 'USD', 'JPY', 'CNY', 'VND', 'EUR'];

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
  function todayYmd() { return ymd(new Date()); }
  function comma(n) { var x = Math.round(Number(n) || 0); return String(x).replace(/\B(?=(\d{3})+(?!\d))/g, ','); }
  function hex6() { var s = ''; for (var i = 0; i < 6; i++) s += '0123456789abcdef'.charAt(Math.floor(Math.random() * 16)); return s; }
  function hasOwn(o, k) { return !!o && Object.prototype.hasOwnProperty.call(o, k); }

  /* =====================================================================
     7개 국어 문구 (ko/en/ja/zh/th/vi/es · 비한국어 한글 0 · 이모티콘 0)
     ===================================================================== */
  var T = {
    scanBtn: { ko: '메뉴판 사진 스캔', en: 'Scan menu photo', ja: 'メニュー表の写真スキャン', zh: '扫描菜单照片', th: 'สแกนรูปเมนู', vi: 'Quét ảnh thực đơn', es: 'Escanear foto de la carta', ru:'Сканировать фотографию меню' },
    scanTitle: { ko: '메뉴판 사진 스캔', en: 'Scan menu photo', ja: 'メニュー表の写真スキャン', zh: '扫描菜单照片', th: 'สแกนรูปเมนู', vi: 'Quét ảnh thực đơn', es: 'Escanear foto de la carta', ru:'Сканировать фотографию меню' },
    scanSub: { ko: '가격표·메뉴판 사진을 여러 장 찍어 올리면 메뉴명·가격·소요 시간을 읽어 후보로 모아 드려요', en: 'Add several photos of a menu or price list and we read the names, prices and durations into a candidate list', ja: 'メニュー表や価格表の写真を何枚か追加すると、メニュー名・価格・所要時間を読み取って候補にまとめます', zh: '连续添加多张菜单、价目表照片，我们会读出菜品名称、价格和所需时间并整理成候选', th: 'เพิ่มรูปเมนูหรือตารางราคาหลายใบ แล้วเราจะอ่านชื่อเมนู ราคา และระยะเวลาเป็นรายการตัวเลือก', vi: 'Thêm nhiều ảnh thực đơn hoặc bảng giá, chúng tôi sẽ đọc tên món, giá và thời lượng thành danh sách ứng viên', es: 'Añade varias fotos de la carta o lista de precios y leemos nombres, precios y duraciones en una lista de candidatos', ru:'Добавьте несколько фотографий меню или прайс-листа, и мы читаем названия, цены и продолжительность в списке кандидатов.' },
    scanPick: { ko: '사진 추가 · 촬영', en: 'Add photo · Camera', ja: '写真を追加・撮影', zh: '添加照片 · 拍摄', th: 'เพิ่มรูปถ่าย · ถ่ายภาพ', vi: 'Thêm ảnh · Chụp ảnh', es: 'Añadir foto · Cámara', ru:'Добавить фото · Камера' },
    scanManual: { ko: '＋ 직접 추가', en: '＋ Add manually', ja: '＋ 手動で追加', zh: '＋ 手动添加', th: '＋ เพิ่มเอง', vi: '＋ Thêm thủ công', es: '+ Añadir a mano', ru:'＋ Добавить вручную' },
    scanEmpty: { ko: '아직 후보가 없어요 · 사진을 추가해 주세요', en: 'No candidates yet · Please add a photo', ja: '候補がまだありません · 写真を追加してください', zh: '还没有候选 · 请添加照片', th: 'ยังไม่มีตัวเลือก · โปรดเพิ่มรูปภาพ', vi: 'Chưa có ứng viên · Hãy thêm ảnh', es: 'Aún no hay candidatos · Añade una foto', ru:'Кандидатов пока нет · Пожалуйста, добавьте фото' },
    scanTally: { ko: '스캔한 사진 {p}장 · 메뉴 후보 {n}개', en: 'Photos scanned {p} · Menu candidates {n}', ja: 'スキャンした写真 {p}枚 · メニュー候補 {n}件', zh: '已扫描照片 {p} 张 · 菜单候选 {n} 个', th: 'รูปที่สแกน {p} ใบ · ตัวเลือกเมนู {n} รายการ', vi: 'Ảnh đã quét {p} · Ứng viên thực đơn {n}', es: 'Fotos escaneadas {p} · Candidatos {n}', ru:'Фотографии отсканированы {p} · Кандидаты в меню {n}' },
    scanPageScanning: { ko: '{i}장 · 읽는 중', en: 'Photo {i} · Reading', ja: '{i}枚目 · 読み取り中', zh: '第{i}张 · 读取中', th: 'รูปที่ {i} · กำลังอ่าน', vi: 'Ảnh {i} · Đang đọc', es: 'Foto {i} · Leyendo', ru:'Фото {i} · Чтение' },
    scanPageDone: { ko: '{i}장 · {n}개', en: 'Photo {i} · {n}', ja: '{i}枚目 · {n}件', zh: '第{i}张 · {n}个', th: 'รูปที่ {i} · {n}', vi: 'Ảnh {i} · {n}', es: 'Foto {i} · {n}', ru:'Фото {i} · {n}' },
    scanPageFail: { ko: '{i}장 · 읽지 못함', en: 'Photo {i} · Failed', ja: '{i}枚目 · 読み取り失敗', zh: '第{i}张 · 读取失败', th: 'รูปที่ {i} · อ่านไม่ได้', vi: 'Ảnh {i} · Không đọc được', es: 'Foto {i} · Falló', ru:'Фото {i} · Не удалось' },
    scanNoSec: { ko: '먼저 섹션을 하나 만들어 주세요', en: 'Please create a section first', ja: '先にセクションを1つ作ってください', zh: '请先创建一个分组', th: 'กรุณาสร้างหมวดก่อนหนึ่งรายการ', vi: 'Hãy tạo một nhóm trước', es: 'Primero crea una sección', ru:'Пожалуйста, сначала создайте раздел' },
    scanNoneSel: { ko: '추가할 품목을 하나 이상 체크해 주세요', en: 'Check at least one item to add', ja: '追加する項目を1つ以上チェックしてください', zh: '请至少勾选一个要添加的项目', th: 'กรุณาติ๊กอย่างน้อยหนึ่งรายการที่จะเพิ่ม', vi: 'Hãy tích ít nhất một mục để thêm', es: 'Marca al menos un elemento para añadir', ru:'Отметьте хотя бы один элемент, чтобы добавить' },
    scanApplied: { ko: '선택한 {n}개 품목을 이 섹션에 넣었어요 · [섹션 · 품목 저장]을 눌러야 서버에 반영돼요', en: 'Added {n} selected items to this section · Tap Save in Sections and Items to keep them', ja: '選んだ{n}件の項目をこのセクションに入れました · セクションと項目を保存を押すと反映されます', zh: '已把选中的 {n} 个项目加入该分组 · 按下保存分组和项目后才会生效', th: 'เพิ่ม {n} รายการที่เลือกไว้ในหมวดนี้แล้ว · ต้องกดบันทึกหมวดและรายการจึงจะบันทึกจริง', vi: 'Đã thêm {n} mục đã chọn vào nhóm này · Nhấn Lưu nhóm và mục để lưu lại', es: 'Se añadieron {n} elementos seleccionados a esta sección · Pulsa Guardar sección y elementos para guardarlos', ru:'В этот раздел добавлено {n} выбранных элементов · Нажмите «Сохранить» в разделах и элементах, чтобы сохранить их.' },
    scanFull: { ko: '이 섹션은 품목이 가득 찼어요 · 최대 40개까지 넣을 수 있어요', en: 'This section is full · Up to 40 items are allowed', ja: 'このセクションは項目がいっぱいです · 最大40件までです', zh: '该分组的项目已满 · 最多可添加 40 个', th: 'หมวดนี้มีรายการเต็มแล้ว · ใส่ได้สูงสุด 40 รายการ', vi: 'Nhóm này đã đầy mục · Tối đa 40 mục', es: 'Esta sección está llena · Se permiten hasta 40 elementos', ru:'Этот раздел заполнен · Разрешается до 40 позиций' },
    scanFailNoKey: { ko: '사진을 읽지 못했어요 · 개인 Gemini 키를 연결하거나 아래 직접 추가로 넣어 주세요', en: 'Could not read the photo · Connect your own Gemini key or add the item manually below', ja: '写真を読み取れませんでした · ご自身のGeminiキーを接続するか、下の手動追加で入れてください', zh: '没能读取照片 · 请连接你的 Gemini 密钥或在下方手动添加', th: 'อ่านรูปไม่สำเร็จ · โปรดเชื่อมคีย์ Gemini ของคุณหรือเพิ่มเองด้านล่าง', vi: 'Không đọc được ảnh · Hãy kết nối khóa Gemini của bạn hoặc thêm thủ công bên dưới', es: 'No se pudo leer la foto · Conecta tu clave de Gemini o añade el elemento a mano abajo', ru:'Не удалось прочитать фото · Подключите собственный ключ Gemini или добавьте элемент вручную ниже' },
    scanFailNet: { ko: '사진을 읽지 못했어요 · 잠시 뒤 다시 시도해 주세요', en: 'Could not read the photo · Please try again in a moment', ja: '写真を読み取れませんでした · 少し時間をおいてもう一度お試しください', zh: '没能读取照片 · 请稍后再试', th: 'อ่านรูปไม่สำเร็จ · โปรดลองอีกครั้งในอีกสักครู่', vi: 'Không đọc được ảnh · Hãy thử lại sau giây lát', es: 'No se pudo leer la foto · Inténtalo de nuevo en un momento', ru:'Не удалось прочитать фотографию · Повторите попытку через минуту.' },
    scanNoItems: { ko: '사진에서 메뉴를 찾지 못했어요 · 다른 사진으로 다시 시도해 주세요', en: 'No menu items were found in the photo · Try another photo', ja: '写真からメニューが見つかりませんでした · 別の写真でもう一度お試しください', zh: '照片里没找到菜单 · 请换一张照片再试', th: 'ไม่พบเมนูในรูป · โปรดลองรูปอื่น', vi: 'Không tìm thấy món nào trong ảnh · Hãy thử ảnh khác', es: 'No se encontraron platos en la foto · Prueba con otra foto', ru:'На фотографии не найдено ни одного пункта меню · Попробуйте другую фотографию' },
    scanDupSkip: { ko: '이미 있는 메뉴 {n}개는 건너뛰었어요', en: 'Skipped {n} items that were already in the list', ja: 'すでにあるメニュー{n}件はスキップしました', zh: '已跳过已存在的 {n} 个菜单', th: 'ข้ามเมนูที่มีอยู่แล้ว {n} รายการ', vi: 'Đã bỏ qua {n} món đã có trong danh sách', es: 'Se omitieron {n} platos que ya estaban', ru:'Пропущено {n} элементов, которые уже были в списке.' },
    scanHint: { ko: '후보를 체크하면 체크한 순서대로 1, 2, 3 번호가 붙어요 · 위아래로 옮겨 순서를 바꿀 수 있어요', en: 'Checking a candidate gives it numbers 1, 2, 3 in the order you check · Move up or down to change the order', ja: '候補にチェックすると、チェックした順に1、2、3の番号が付きます · 上下に動かして順番を変えられます', zh: '勾选候选后会按勾选顺序标上 1、2、3 编号 · 可上下移动来调整顺序', th: 'ติ๊กตัวเลือกแล้วจะได้เลข 1, 2, 3 ตามลำดับที่ติ๊ก · ย้ายขึ้นลงเพื่อเปลี่ยนลำดับได้', vi: 'Tích ứng viên sẽ được đánh số 1, 2, 3 theo thứ tự tích · Chuyển lên xuống để đổi thứ tự', es: 'Al marcar un candidato recibe los números 1, 2, 3 en el orden en que lo marcas · Sube o baja para cambiar el orden', ru:'При проверке кандидата ему присваиваются номера 1, 2, 3 в том порядке, в котором вы проверяете · Переместитесь вверх или вниз, чтобы изменить порядок.' },
    scanTarget: { ko: '추가할 섹션: {name}', en: 'Section to add: {name}', ja: '追加するセクション: {name}', zh: '要添加的分组：{name}', th: 'หมวดที่จะเพิ่ม: {name}', vi: 'Nhóm sẽ thêm: {name}', es: 'Sección a añadir: {name}', ru:'Добавляемый раздел: {name}' },
    scanCur: { ko: '통화', en: 'Currency', ja: '通貨', zh: '货币', th: 'สกุลเงิน', vi: 'Tiền tệ', es: 'Moneda', ru:'Валюта' },
    candName: { ko: '품목명', en: 'Item name', ja: '項目名', zh: '项目名称', th: 'ชื่อรายการ', vi: 'Tên mục', es: 'Nombre', ru:'Название предмета' },
    candDur: { ko: '소요(분)', en: 'Minutes', ja: '所要(分)', zh: '所需(分钟)', th: 'เวลา(นาที)', vi: 'Phút', es: 'Minutos', ru:'Минуты' },
    candPrice: { ko: '가격', en: 'Price', ja: '価格', zh: '价格', th: 'ราคา', vi: 'Giá', es: 'Precio', ru:'Цена' },
    scanApply: { ko: '선택 품목 추가', en: 'Add selected items', ja: '選択した項目を追加', zh: '添加所选项目', th: 'เพิ่มรายการที่เลือก', vi: 'Thêm mục đã chọn', es: 'Añadir seleccionados', ru:'Добавить выбранные элементы' },
    scanCancel: { ko: '취소', en: 'Cancel', ja: 'キャンセル', zh: '取消', th: 'ยกเลิก', vi: 'Hủy', es: 'Cancelar', ru:'Отмена' },
    close: { ko: '닫기', en: 'Close', ja: '閉じる', zh: '关闭', th: 'ปิด', vi: 'Đóng', es: 'Cerrar', ru:'Закрывать' },
    scanRemove: { ko: '제외', en: 'Remove', ja: '除外', zh: '移除', th: 'เอาออก', vi: 'Bỏ ra', es: 'Quitar', ru:'Удалять' },
    scanMoveUp: { ko: '위로 이동', en: 'Move up', ja: '上へ移動', zh: '上移', th: 'เลื่อนขึ้น', vi: 'Chuyển lên', es: 'Subir', ru:'Вверх' },
    scanMoveDown: { ko: '아래로 이동', en: 'Move down', ja: '下へ移動', zh: '下移', th: 'เลื่อนลง', vi: 'Chuyển xuống', es: 'Bajar', ru:'Двигаться вниз' },
    scanNamePh: { ko: '예: 타이 마사지 60분', en: 'e.g. Thai massage 60 min', ja: '例: タイ古式マッサージ 60分', zh: '例：泰式按摩 60分钟', th: 'เช่น นวดไทย 60 นาที', vi: 'Ví dụ: Massage Thái 60 phút', es: 'Ej.: Masaje tailandés 60 min', ru:'например Тайский массаж 60 мин.' },
    scanBadName: { ko: '이름 없는 품목이 있어요 · 이름을 채우거나 체크를 풀어 주세요', en: 'Some items have no name · Fill in the name or uncheck them', ja: '名前のない項目があります · 名前を入れるかチェックを外してください', zh: '有没填名称的项目 · 请填写名称或取消勾选', th: 'มีรายการที่ไม่มีชื่อ · โปรดใส่ชื่อหรือเอาติ๊กออก', vi: 'Có mục chưa có tên · Hãy điền tên hoặc bỏ tích', es: 'Hay elementos sin nombre · Escribe el nombre o desmárcalos', ru:'У некоторых элементов нет названия · Введите имя или снимите флажки.' },
    scanCheck: { ko: '품목 선택', en: 'Select item', ja: '項目を選択', zh: '选择项目', th: 'เลือกรายการ', vi: 'Chọn mục', es: 'Seleccionar', ru:'Выберите элемент' },
    scanWorkerNote: { ko: '개인 Gemini 키가 없으면 앱 서버의 AI로 읽고, 실패하면 직접 추가할 수 있어요', en: 'Without your own Gemini key we read with the app server AI, and you can add items manually if it fails', ja: 'ご自身のGeminiキーがない場合はアプリサーバーのAIで読み取り、失敗したら手動で追加できます', zh: '没有 Gemini 密钥时用应用服务器的 AI 读取，失败后可手动添加', th: 'หากไม่มีคีย์ Gemini ของคุณ ระบบจะอ่านด้วย AI ของเซิร์ฟเวอร์แอป และหากไม่สำเร็จสามารถเพิ่มเองได้', vi: 'Nếu không có khóa Gemini của bạn, ứng dụng sẽ đọc bằng AI của máy chủ, và nếu thất bại bạn có thể thêm thủ công', es: 'Sin tu clave de Gemini leemos con la IA del servidor de la app, y si falla puedes añadir elementos a mano', ru:'Без вашего собственного ключа Gemini мы читаем с помощью ИИ сервера приложений, и вы можете добавлять элементы вручную, если это не удается.' },
    memoTtl: { ko: '요청 메모 핵심', en: 'Request note key points', ja: 'リクエストメモ要点', zh: '请求备注要点', th: 'สรุปบันทึกคำขอ', vi: 'Điểm chính ghi chú yêu cầu', es: 'Puntos clave de la nota', ru:'Запросить ключевые моменты' },
    memoStrength: { ko: '강도', en: 'Strength', ja: '強さ', zh: '力度', th: 'ระดับ', vi: 'Độ mạnh', es: 'Intensidad', ru:'Сила' },
    stLow: { ko: '약', en: 'Low', ja: '弱', zh: '轻', th: 'เบา', vi: 'Nhẹ', es: 'Suave', ru:'Низкий' },
    stMid: { ko: '중', en: 'Medium', ja: '中', zh: '中', th: 'กลาง', vi: 'Vừa', es: 'Media', ru:'Середина' },
    stHigh: { ko: '강', en: 'Strong', ja: '強', zh: '强', th: 'แรง', vi: 'Mạnh', es: 'Fuerte', ru:'Сильный' },
    memoPart: { ko: '부위', en: 'Body part', ja: '部位', zh: '部位', th: 'บริเวณ', vi: 'Vùng', es: 'Zona', ru:'Часть тела' },
    partShoulder: { ko: '어깨', en: 'Shoulder', ja: '肩', zh: '肩', th: 'ไหล่', vi: 'Vai', es: 'Hombro', ru:'Плечо' },
    partNeck: { ko: '목', en: 'Neck', ja: '首', zh: '颈部', th: 'คอ', vi: 'Cổ', es: 'Cuello', ru:'Шея' },
    partBack: { ko: '등', en: 'Back', ja: '背中', zh: '背部', th: 'หลัง', vi: 'Lưng', es: 'Espalda', ru:'Назад' },
    partWaist: { ko: '허리', en: 'Waist', ja: '腰', zh: '腰部', th: 'เอว', vi: 'Thắt lưng', es: 'Cintura', ru:'Талия' },
    partLeg: { ko: '다리', en: 'Legs', ja: '脚', zh: '腿', th: 'ขา', vi: 'Chân', es: 'Piernas', ru:'Ноги' },
    partFoot: { ko: '발', en: 'Feet', ja: '足', zh: '足', th: 'เท้า', vi: 'Bàn chân', es: 'Pies', ru:'Ноги' },
    partArm: { ko: '팔', en: 'Arms', ja: '腕', zh: '手臂', th: 'แขน', vi: 'Tay', es: 'Brazos', ru:'Оружие' },
    partHand: { ko: '손', en: 'Hands', ja: '手', zh: '手', th: 'มือ', vi: 'Bàn tay', es: 'Manos', ru:'Руки' },
    partHead: { ko: '머리', en: 'Head', ja: '頭', zh: '头', th: 'หัว', vi: 'Đầu', es: 'Cabeza', ru:'Голова' },
    partKnee: { ko: '무릎', en: 'Knee', ja: '膝', zh: '膝盖', th: 'เข่า', vi: 'Đầu gối', es: 'Rodilla', ru:'Колено' },
    partCalf: { ko: '종아리', en: 'Calf', ja: 'ふくらはぎ', zh: '小腿', th: 'น่อง', vi: 'Bắp chân', es: 'Pantorrilla', ru:'Теленок' },
    partFace: { ko: '얼굴', en: 'Face', ja: '顔', zh: '脸', th: 'หน้า', vi: 'Mặt', es: 'Cara', ru:'Лицо' },
    partAbdomen: { ko: '복부', en: 'Abdomen', ja: 'お腹', zh: '腹部', th: 'ท้อง', vi: 'Bụng', es: 'Abdomen', ru:'Живот' },
    partFull: { ko: '전신', en: 'Full body', ja: '全身', zh: '全身', th: 'ทั้งตัว', vi: 'Toàn thân', es: 'Cuerpo completo', ru:'Полное тело' },
    memoAllergy: { ko: '알레르기', en: 'Allergy', ja: 'アレルギー', zh: '过敏', th: 'แพ้', vi: 'Dị ứng', es: 'Alergia', ru:'Аллергия' },
    memoParty: { ko: '인원 변경', en: 'Party change', ja: '人数変更', zh: '人数变更', th: 'เปลี่ยนจำนวนคน', vi: 'Đổi số người', es: 'Cambio de personas', ru:'Смена партии' },
    memoTime: { ko: '시간 변경', en: 'Time change', ja: '時間変更', zh: '时间变更', th: 'เปลี่ยนเวลา', vi: 'Đổi giờ', es: 'Cambio de hora', ru:'Изменение времени' },
    memoCaution: { ko: '주의', en: 'Caution', ja: '注意', zh: '注意', th: 'ข้อควรระวัง', vi: 'Lưu ý', es: 'Precaución', ru:'Осторожность' },
    memoRequest: { ko: '요청', en: 'Request', ja: 'ご要望', zh: '要求', th: 'คำขอ', vi: 'Yêu cầu', es: 'Petición', ru:'Запрос' },
    briefBtn: { ko: '하루 브리핑', en: 'Daily briefing', ja: '1日のブリーフィング', zh: '每日简报', th: 'สรุปประจำวัน', vi: 'Tóm tắt trong ngày', es: 'Resumen del día', ru:'Ежедневный брифинг' },
    briefTitle: { ko: '하루 브리핑', en: 'Daily briefing', ja: '1日のブリーフィング', zh: '每日简报', th: 'สรุปประจำวัน', vi: 'Tóm tắt trong ngày', es: 'Resumen del día', ru:'Ежедневный брифинг' },
    briefSub: { ko: '{date} 예약을 한눈에 정리했어요 · 기기에서 바로 계산해 요금이 들지 않아요', en: 'A quick look at bookings for {date} · Calculated on your device at no cost', ja: '{date}の予約をひと目でまとめました · 端末内で計算するので料金はかかりません', zh: '一眼看清 {date} 的预约 · 在设备上直接计算，不产生费用', th: 'สรุปการจองวันที่ {date} ให้ดูง่าย ๆ · คำนวณในเครื่องจึงไม่มีค่าใช้จ่าย', vi: 'Tổng hợp nhanh đặt chỗ ngày {date} · Tính ngay trên máy nên không tốn phí', es: 'Un vistazo rápido a las reservas del {date} · Se calcula en el dispositivo sin coste', ru:'Краткий обзор бронирований на {date} · Рассчитывается на вашем устройстве бесплатно.' },
    brTotal: { ko: '총 건수', en: 'Total', ja: '合計件数', zh: '总件数', th: 'ทั้งหมด', vi: 'Tổng số', es: 'Total', ru:'Общий' },
    brApproved: { ko: '승인', en: 'Approved', ja: '承認', zh: '已批准', th: 'อนุมัติ', vi: 'Đã duyệt', es: 'Aprobadas', ru:'Одобренный' },
    brPending: { ko: '대기', en: 'Pending', ja: '待ち', zh: '待处理', th: 'รอ', vi: 'Đang chờ', es: 'Pendientes', ru:'В ожидании' },
    brCancelled: { ko: '취소', en: 'Cancelled', ja: 'キャンセル', zh: '已取消', th: 'ยกเลิก', vi: 'Đã hủy', es: 'Canceladas', ru:'Отменено' },
    brNoShow: { ko: '노쇼', en: 'No-show', ja: '無断キャンセル', zh: '未到店', th: 'ไม่มา', vi: 'Vắng mặt', es: 'No presentadas', ru:'Неявка' },
    brCompleted: { ko: '완료', en: 'Completed', ja: '完了', zh: '已完成', th: 'เสร็จแล้ว', vi: 'Hoàn tất', es: 'Completadas', ru:'Завершенный' },
    brRejected: { ko: '거절', en: 'Rejected', ja: '拒否', zh: '已拒绝', th: 'ปฏิเสธ', vi: 'Từ chối', es: 'Rechazadas', ru:'Отклоненный' },
    brRevenue: { ko: '예상 매출', en: 'Expected revenue', ja: '予想売上', zh: '预计营业额', th: 'รายได้คาดการณ์', vi: 'Doanh thu dự kiến', es: 'Ingresos previstos', ru:'Ожидаемый доход' },
    brRevenueNote: { ko: '승인·완료된 예약의 금액을 합쳤어요 · 현장 결제 기준이고 견적 예약은 빼요', en: 'Sum of approved and completed bookings · Based on pay on site and excluding quote-only bookings', ja: '承認・完了した予約の金額を合計しました · 現地払い基準で見積もりの予約は除きます', zh: '已合计已批准和已完成预约的金额 · 按现场支付计算，不含仅报价的预约', th: 'รวมยอดของการจองที่อนุมัติและเสร็จแล้ว · คิดตามการชำระที่ร้านและไม่รวมรายการที่ขอใบเสนอราคา', vi: 'Tổng tiền các đặt chỗ đã duyệt và hoàn tất · Tính theo thanh toán tại quán, không gồm mục chỉ báo giá', es: 'Suma de las reservas aprobadas y completadas · Según pago en el local, sin las de solo presupuesto', ru:'Сумма утвержденных и завершенных бронирований · На основе оплаты на месте, за исключением бронирований по предварительному расчету.' },
    brUnit: { ko: '{n}건', en: '{n}', ja: '{n}件', zh: '{n} 件', th: '{n} รายการ', vi: '{n}', es: '{n}', ru:'{n}' },
    brToday: { ko: '오늘', en: 'Today', ja: '今日', zh: '今天', th: 'วันนี้', vi: 'Hôm nay', es: 'Hoy', ru:'Сегодня' },
    brEmpty: { ko: '이 날은 예약이 없어요', en: 'No bookings on this day', ja: 'この日の予約はありません', zh: '这一天没有预约', th: 'วันนี้ไม่มีการจอง', vi: 'Ngày này không có đặt chỗ', es: 'No hay reservas este día', ru:'На этот день заказов нет' },
    brQuote: { ko: '견적 예약 {n}건은 매출에서 뺐어요', en: 'Quote-only bookings ({n}) are excluded from revenue', ja: '見積もり予約{n}件は売上から除外しました', zh: '仅报价的 {n} 个预约未计入营业额', th: 'รายการขอใบเสนอราคา {n} รายการไม่รวมในรายได้', vi: 'Đã loại {n} đặt chỗ chỉ báo giá khỏi doanh thu', es: 'Se excluyeron {n} reservas de solo presupuesto', ru:'Бронирования только по ценам ({n}) исключены из дохода.' },
    brClose: { ko: '확인', en: 'OK', ja: '確認', zh: '确认', th: 'ตกลง', vi: 'Xác nhận', es: 'Entendido', ru:'ХОРОШО' }
  };

  function uiLang() {
    var lg = '';
    try { lg = String(localStorage.getItem('ui_lang_v1') || ''); } catch (e0) { }
    if (!lg) { try { lg = String(window.JB_LANG || ''); } catch (e1) { } }
    lg = lg.toLowerCase();
    if (lg === 'kr') lg = 'ko';
    if (lg.indexOf('-') > 0) lg = lg.split('-')[0];
    if (lg.indexOf('_') > 0) lg = lg.split('_')[0];
    for (var i = 0; i < LANG7.length; i++) if (LANG7[i] === lg) return lg;
    return 'ko';
  }
  function tr(key, vars) {
    var row = T[key];
    var s = row ? (row[uiLang()] || row.ko || '') : String(key || '');
    if (vars) { for (var k in vars) { if (hasOwn(vars, k)) s = s.replace('{' + k + '}', String(vars[k])); } }
    return s;
  }

  /* =====================================================================
     상태 · 공통
     ===================================================================== */
  var S = {
    started: false, sweepAt: 0,
    scan: {
      open: false, pages: [], cands: [], seq: 0, pgSeq: 0, candSeq: 0,
      currency: 'THB', secId: '', secName: '', hint: '', hintErr: false, dragId: ''
    },
    brief: { open: false, date: '' }
  };

  function O381() { try { return window.jb381 || null; } catch (e) { return null; } }
  function OState() { try { var j = O381(); return (j && j.owner && j.owner.state) ? j.owner.state() : null; } catch (e) { return null; } }
  function W389() { try { return (window.jb389OwnerWin && window.jb389OwnerWin.state) ? window.jb389OwnerWin.state() : null; } catch (e) { return null; } }
  function isStaffLocked() {
    try { var j = O381(); if (j && j.owner && j.owner.isStaffLocked && j.owner.isStaffLocked()) return true; } catch (e0) { }
    return false;
  }

  /* =====================================================================
     CSS
     ===================================================================== */
  function injectCss() {
    try {
      if (el('v411Css')) return;
      var st = document.createElement('style'); st.id = 'v411Css';
      st.textContent =
        /* 118-7 [메뉴판 사진 스캔] 버튼 */
        '.v411MenuScanBtn{display:flex;width:100%;align-items:center;justify-content:center;min-height:46px;margin:8px 0 2px;padding:0 14px;border-radius:13px;border:1.5px dashed #7C3AED;background:#F5F3FF;color:#5B21B6;font-family:inherit;font-size:13.5px;font-weight:900;cursor:pointer;box-sizing:border-box}' +
        'html[data-theme="dark"] .v411MenuScanBtn{background:#2E1065;color:#DDD6FE;border-color:#8B5CF6}' +
        '.v411MenuScanBtn:active{transform:scale(.99)}' +
        /* 시트 공통 */
        '.v411Sheet{position:fixed;inset:0;z-index:100160;display:flex;align-items:flex-end;justify-content:center;background:rgba(10,12,16,.5)}' +
        '.v411Sheet[hidden]{display:none !important}' +
        '.v411Card{width:100%;max-width:520px;max-height:90dvh;overflow-y:auto;background:#fff;color:#111318;border-radius:20px 20px 0 0;padding:14px 14px calc(16px + env(safe-area-inset-bottom,0px));display:flex;flex-direction:column;gap:9px;box-sizing:border-box;font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif}' +
        'html[data-theme="dark"] .v411Card{background:#1C2028;color:#F2F4F8}' +
        '.v411Head{display:flex;align-items:center;gap:8px}' +
        '.v411Head b{flex:1;min-width:0;font-size:16px;font-weight:900;line-height:1.25}' +
        '.v411Head .v411X{flex:none;width:36px;height:36px;border:0;border-radius:10px;background:rgba(128,128,128,.14);color:inherit;font-family:inherit;font-size:18px;font-weight:900;cursor:pointer;line-height:1}' +
        '.v411Sub{margin:0;font-size:12px;font-weight:700;color:#64748B;line-height:1.45;word-break:keep-all}' +
        'html[data-theme="dark"] .v411Sub{color:#AAB3C2}' +
        '.v411Row{display:flex;gap:6px;align-items:center;flex-wrap:wrap}' +
        '.v411AddBtn{flex:1 1 auto;min-height:46px;padding:0 12px;border-radius:13px;border:1.5px solid #7C3AED;background:#F5F3FF;color:#5B21B6;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer;white-space:nowrap}' +
        'html[data-theme="dark"] .v411AddBtn{background:#2E1065;color:#DDD6FE;border-color:#8B5CF6}' +
        '.v411Sel{flex:none;height:46px;padding:0 8px;border-radius:13px;border:1.5px solid rgba(128,128,128,.35);background:#fff;color:inherit;font-family:inherit;font-size:13px;font-weight:900}' +
        'html[data-theme="dark"] .v411Sel{background:#141821;border-color:#3B4252}' +
        '.v411Pages{display:flex;flex-wrap:wrap;gap:5px}' +
        '.v411Page{display:inline-flex;align-items:center;min-height:24px;padding:1px 8px;border-radius:999px;font-size:11px;font-weight:900;border:1px solid rgba(128,128,128,.3);background:rgba(128,128,128,.07)}' +
        '.v411Page[data-status="done"]{background:#DCFCE7;color:#166534;border-color:#86EFAC}' +
        '.v411Page[data-status="fail"]{background:#FEE2E2;color:#991B1B;border-color:#FCA5A5}' +
        '.v411Page[data-status="scanning"]{background:#EFF6FF;color:#1D4ED8;border-color:#93C5FD}' +
        'html[data-theme="dark"] .v411Page[data-status="done"]{background:#052E16;color:#BBF7D0;border-color:#166534}' +
        'html[data-theme="dark"] .v411Page[data-status="fail"]{background:#450A0A;color:#FECACA;border-color:#991B1B}' +
        'html[data-theme="dark"] .v411Page[data-status="scanning"]{background:#172554;color:#BFDBFE;border-color:#1E40AF}' +
        '.v411Tally{margin:0;font-size:12px;font-weight:800;color:#475569}' +
        'html[data-theme="dark"] .v411Tally{color:#B9C0CC}' +
        '.v411Cands{display:flex;flex-direction:column;gap:6px}' +
        '.v411Empty{padding:14px 10px;border:1.5px dashed rgba(128,128,128,.35);border-radius:13px;text-align:center;font-size:12.5px;font-weight:800;color:#64748B}' +
        '.v411Cand{display:flex;gap:7px;align-items:flex-start;padding:8px;border-radius:14px;border:1.5px solid rgba(128,128,128,.28);background:#FCFCFD;box-sizing:border-box}' +
        'html[data-theme="dark"] .v411Cand{background:#161A22;border-color:#333D4E}' +
        '.v411Cand.on{border-color:#7C3AED;background:#FAF7FF}' +
        'html[data-theme="dark"] .v411Cand.on{background:#211A3A;border-color:#8B5CF6}' +
        '.v411Cand.drag{opacity:.45}' +
        '.v411Cand.over{border-color:#F59E0B;border-style:dashed}' +
        '.v411ChkWrap{flex:none;display:flex;flex-direction:column;align-items:center;gap:4px;padding-top:2px;cursor:pointer}' +
        '.v411Chk{width:22px;height:22px;margin:0;accent-color:#7C3AED;cursor:pointer}' +
        '.v411Num{display:inline-flex;align-items:center;justify-content:center;min-width:24px;height:24px;padding:0 4px;border-radius:999px;font-size:12px;font-weight:900;box-sizing:border-box;color:transparent;border:1px solid rgba(128,128,128,.25);background:rgba(128,128,128,.07)}' +
        '.v411Num.on{color:#fff;background:linear-gradient(135deg,#7C3AED,#4F46E5);border-color:#4C1D95}' +
        '.v411CandMid{flex:1;min-width:0;display:flex;flex-direction:column;gap:5px}' +
        '.v411Name{width:100%;height:40px;padding:0 10px;border-radius:11px;border:1.5px solid rgba(128,128,128,.3);background:#fff;color:inherit;font-family:inherit;font-size:13.5px;font-weight:800;box-sizing:border-box}' +
        'html[data-theme="dark"] .v411Name,html[data-theme="dark"] .v411NumIn{background:#141821;border-color:#3B4252}' +
        '.v411CandNums{display:flex;gap:5px}' +
        '.v411NumFld{flex:1 1 0;min-width:0;display:flex;flex-direction:column;gap:2px;font-size:10.5px;font-weight:900;color:#64748B}' +
        'html[data-theme="dark"] .v411NumFld{color:#AAB3C2}' +
        '.v411NumIn{width:100%;height:38px;padding:0 8px;border-radius:10px;border:1.5px solid rgba(128,128,128,.3);background:#fff;color:inherit;font-family:inherit;font-size:13px;font-weight:800;box-sizing:border-box}' +
        '.v411Ops{flex:none;display:flex;flex-direction:column;gap:3px}' +
        '.v411Op{width:34px;height:30px;border-radius:9px;border:1px solid rgba(128,128,128,.32);background:#fff;color:inherit;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer;padding:0;line-height:1}' +
        'html[data-theme="dark"] .v411Op{background:#1C2028}' +
        '.v411Op.del{color:#B91C1C;border-color:#FCA5A5}' +
        'html[data-theme="dark"] .v411Op.del{color:#FCA5A5;border-color:#7F1D1D}' +
        '.v411ManualBtn{align-self:flex-start;min-height:38px;padding:0 12px;border-radius:11px;border:1.5px dashed rgba(128,128,128,.45);background:transparent;color:inherit;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer}' +
        '.v411Hint{margin:0;font-size:11.5px;font-weight:800;color:#475569;line-height:1.45;word-break:keep-all}' +
        'html[data-theme="dark"] .v411Hint{color:#B9C0CC}' +
        '.v411Hint.err{color:#C81E1E}' +
        '.v411Foot{display:flex;gap:8px;margin-top:2px}' +
        '.v411Btn{flex:1 1 0;min-height:48px;border-radius:13px;border:1.5px solid rgba(128,128,128,.35);background:#fff;color:inherit;font-family:inherit;font-size:14px;font-weight:900;cursor:pointer}' +
        'html[data-theme="dark"] .v411Btn{background:#1C2028}' +
        '.v411Btn.pri{background:linear-gradient(135deg,#7C3AED,#4F46E5);border-color:#4C1D95;color:#fff}' +
        '.v411Btn:disabled{opacity:.5;cursor:default}' +
        /* 118-2 요청 메모 핵심 요약 · 하이라이트 */
        '.v411Hl{background:#FDE68A;color:#3B2A00;border-radius:4px;padding:0 2px;font-weight:900}' +
        'html[data-theme="dark"] .v411Hl{background:#854D0E;color:#FEF9C3}' +
        '.v411MemoSum{display:flex;flex-wrap:wrap;gap:5px;align-items:center;padding:6px 8px;margin:4px 0 6px;border-radius:11px;border:1.5px solid #E3CF92;background:#FFFBEA;box-sizing:border-box}' +
        'html[data-theme="dark"] .v411MemoSum{background:#2A2A1E;border-color:#7A6A2A}' +
        '.v411MemoTtl{font-size:10.5px;font-weight:900;color:#A16207;margin-right:2px;white-space:nowrap}' +
        'html[data-theme="dark"] .v411MemoTtl{color:#FDE68A}' +
        '.v411MemBdg{display:inline-flex;align-items:center;min-height:22px;padding:1px 8px;border-radius:999px;font-size:11px;font-weight:900;line-height:1.2;border:1px solid;white-space:nowrap}' +
        '.v411MemBdg.k-strength{background:#EFF6FF;color:#1D4ED8;border-color:#93C5FD}' +
        '.v411MemBdg.k-strength.v-high{background:#FEE2E2;color:#991B1B;border-color:#FCA5A5}' +
        '.v411MemBdg.k-strength.v-mid{background:#FEF3C7;color:#92400E;border-color:#F59E0B}' +
        '.v411MemBdg.k-part{background:#DCFCE7;color:#166534;border-color:#86EFAC}' +
        '.v411MemBdg.k-allergy{background:#FEE2E2;color:#991B1B;border-color:#FCA5A5}' +
        '.v411MemBdg.k-party,.v411MemBdg.k-time{background:#EDE9FE;color:#5B21B6;border-color:#C4B5FD}' +
        '.v411MemBdg.k-caution{background:#FFEDD5;color:#9A3412;border-color:#FDBA74}' +
        '.v411MemBdg.k-request{background:#CCFBF1;color:#115E59;border-color:#5EEAD4}' +
        'html[data-theme="dark"] .v411MemBdg.k-strength{background:#172554;color:#BFDBFE;border-color:#1E40AF}' +
        'html[data-theme="dark"] .v411MemBdg.k-strength.v-high{background:#450A0A;color:#FECACA;border-color:#991B1B}' +
        'html[data-theme="dark"] .v411MemBdg.k-strength.v-mid{background:#451A03;color:#FDE68A;border-color:#B45309}' +
        'html[data-theme="dark"] .v411MemBdg.k-part{background:#052E16;color:#BBF7D0;border-color:#166534}' +
        'html[data-theme="dark"] .v411MemBdg.k-allergy{background:#450A0A;color:#FECACA;border-color:#991B1B}' +
        'html[data-theme="dark"] .v411MemBdg.k-party,html[data-theme="dark"] .v411MemBdg.k-time{background:#2E1065;color:#DDD6FE;border-color:#6D28D9}' +
        'html[data-theme="dark"] .v411MemBdg.k-caution{background:#431407;color:#FED7AA;border-color:#9A3412}' +
        'html[data-theme="dark"] .v411MemBdg.k-request{background:#042F2E;color:#99F6E4;border-color:#115E59}' +
        /* 118-9 하루 브리핑 */
        '.v411BriefRow{margin:0 0 7px}' +
        '.v411BriefBtn{display:inline-flex;align-items:center;gap:4px;min-height:38px;padding:0 14px;border-radius:999px;border:1.5px solid #7C3AED;background:#F5F3FF;color:#5B21B6;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer;white-space:nowrap}' +
        'html[data-theme="dark"] .v411BriefBtn{background:#2E1065;color:#DDD6FE;border-color:#8B5CF6}' +
        '.v411BriefGrid{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}' +
        '.v411BriefStat{display:flex;flex-direction:column;gap:2px;padding:10px 8px;border-radius:13px;border:1.5px solid rgba(128,128,128,.25);background:#F8FAFC;box-sizing:border-box;text-align:center}' +
        'html[data-theme="dark"] .v411BriefStat{background:#161A22;border-color:#333D4E}' +
        '.v411BriefStat span{font-size:11px;font-weight:900;color:#64748B;line-height:1.2}' +
        'html[data-theme="dark"] .v411BriefStat span{color:#AAB3C2}' +
        '.v411BriefStat b{font-size:19px;font-weight:900;line-height:1.15}' +
        '.v411BriefStat.rev{grid-column:1 / -1;background:linear-gradient(135deg,#FFF8DD,#FFEC9E);border-color:#E6B422;color:#4A3506}' +
        'html[data-theme="dark"] .v411BriefStat.rev{background:#2A2308;border-color:#B8860B;color:#FDE68A}' +
        '.v411BriefStat.rev span{color:#7A6A45}' +
        'html[data-theme="dark"] .v411BriefStat.rev span{color:#C7B98A}' +
        '.v411BriefStat.rev b{font-size:22px}' +
        '.v411BriefNote{margin:0;font-size:11px;font-weight:800;color:#64748B;line-height:1.45;word-break:keep-all}' +
        'html[data-theme="dark"] .v411BriefNote{color:#AAB3C2}' +
        '.v411BriefMisc{margin:0;font-size:11.5px;font-weight:800;color:#475569}' +
        'html[data-theme="dark"] .v411BriefMisc{color:#B9C0CC}';
      (document.head || document.documentElement).appendChild(st);
    } catch (e) { }
  }

  /* =====================================================================
     시트 뼈대 (한 번만 생성)
     ===================================================================== */
  function curOptions(sel) {
    var h = '';
    for (var i = 0; i < CURS.length; i++) h += '<option value="' + CURS[i] + '"' + (CURS[i] === sel ? ' selected' : '') + '>' + CURS[i] + '</option>';
    return h;
  }
  function injectSheets() {
    try {
      if (!el('v411ScanSheet')) {
        var d1 = document.createElement('div');
        d1.id = 'v411ScanSheet'; d1.className = 'v411Sheet'; d1.hidden = true;
        d1.innerHTML = '<div class="v411Card" id="v411ScanCard" role="dialog" aria-modal="true" aria-labelledby="v411ScanTitle">' +
          '<div class="v411Head"><b id="v411ScanTitle"></b><button type="button" class="v411X" id="v411ScanClose" data-v411="scanClose">×</button></div>' +
          '<p class="v411Sub" id="v411ScanSub"></p>' +
          '<div class="v411Row">' +
            '<button type="button" class="v411AddBtn" id="v411ScanPickBtn" data-v411="scanPick"></button>' +
            '<select id="v411ScanCur" class="v411Sel" aria-label=""></select>' +
            '<input type="file" id="v411ScanFile" accept="image/*" multiple style="display:none">' +
          '</div>' +
          '<div class="v411Pages" id="v411ScanPages"></div>' +
          '<p class="v411Tally" id="v411ScanTally"></p>' +
          '<div class="v411Cands" id="v411CandList"></div>' +
          '<button type="button" class="v411ManualBtn" id="v411CandAddBtn" data-v411="candManual"></button>' +
          '<p class="v411Hint" id="v411ScanHint"></p>' +
          '<div class="v411Foot">' +
            '<button type="button" class="v411Btn" id="v411ScanCancelBtn" data-v411="scanClose"></button>' +
            '<button type="button" class="v411Btn pri" id="v411ScanApplyBtn" data-v411="scanApply"></button>' +
          '</div>' +
        '</div>';
        (document.body || document.documentElement).appendChild(d1);
      }
      if (!el('v411BriefSheet')) {
        var d2 = document.createElement('div');
        d2.id = 'v411BriefSheet'; d2.className = 'v411Sheet'; d2.hidden = true;
        d2.innerHTML = '<div class="v411Card" id="v411BriefCard" role="dialog" aria-modal="true" aria-labelledby="v411BriefTitle">' +
          '<div class="v411Head"><b id="v411BriefTitle"></b><button type="button" class="v411X" id="v411BriefClose" data-v411="briefClose">×</button></div>' +
          '<p class="v411Sub" id="v411BriefSub"></p>' +
          '<div id="v411BriefBody"></div>' +
          '<div class="v411Foot"><button type="button" class="v411Btn pri" id="v411BriefOk" data-v411="briefClose"></button></div>' +
        '</div>';
        (document.body || document.documentElement).appendChild(d2);
      }
      var sel = el('v411ScanCur');
      if (sel && !sel.options.length) sel.innerHTML = curOptions(S.scan.currency);
    } catch (e) { }
  }

  /* =====================================================================
     118-7 — 메뉴판 사진 스캔 (다중 페이지 누적 · 체크 번호순 정렬 · 순서 조정)
     ===================================================================== */
  function findCand(id) {
    var a = S.scan.cands;
    for (var i = 0; i < a.length; i++) if (a[i].id === String(id)) return a[i];
    return null;
  }
  function idxCand(id) {
    var a = S.scan.cands;
    for (var i = 0; i < a.length; i++) if (a[i].id === String(id)) return i;
    return -1;
  }
  function resequence() {
    var a = S.scan.cands, arr = [];
    for (var i = 0; i < a.length; i++) if (a[i].checked && a[i].order > 0) arr.push(a[i]);
    arr.sort(function (x, y) { return x.order - y.order; });
    for (var k = 0; k < arr.length; k++) arr[k].order = k + 1;
  }
  function candCheck(id, checked) {
    var c = findCand(id); if (!c) return;
    c.checked = !!checked;
    if (c.checked) {
      var mx = 0, a = S.scan.cands;
      for (var i = 0; i < a.length; i++) if (a[i].checked && a[i].order > mx) mx = a[i].order;
      c.order = mx + 1;
    } else {
      c.order = 0; resequence();
    }
  }
  function swapCands(i, j) {
    var a = S.scan.cands;
    var t = a[i]; a[i] = a[j]; a[j] = t;
    if (a[i].checked && a[j].checked && a[i].order > 0 && a[j].order > 0) {
      var o = a[i].order; a[i].order = a[j].order; a[j].order = o;
    }
  }
  function candMove(id, dir) {
    var i = idxCand(id); if (i < 0) return false;
    var j = dir < 0 ? i - 1 : i + 1;
    if (j < 0 || j >= S.scan.cands.length) return false;
    swapCands(i, j);
    renderScanSheet();
    return true;
  }
  function candMoveTo(id, targetId) {
    var i = idxCand(id), t = idxCand(targetId);
    if (i < 0 || t < 0 || i === t) return false;
    var step = i < t ? 1 : -1;
    while (i !== t) { var ni = i + step; swapCands(i, ni); i = ni; }
    renderScanSheet();
    return true;
  }
  function candRemove(id) {
    var i = idxCand(id); if (i < 0) return false;
    S.scan.cands.splice(i, 1);
    resequence();
    renderScanSheet();
    return true;
  }
  function normCur(v) {
    var s = String(v == null ? '' : v).trim().toUpperCase();
    for (var i = 0; i < CURS.length; i++) if (CURS[i] === s) return s;
    return '';
  }
  function inferCur(tok) {
    var s = String(tok == null ? '' : tok);
    if (/฿|밧|บาท|THB/i.test(s)) return 'THB';
    if (/원|KRW/i.test(s)) return 'KRW';
    if (/\$|USD/i.test(s)) return 'USD';
    if (/¥|円|JPY/i.test(s)) return 'JPY';
    if (/VND|đ|₫/i.test(s)) return 'VND';
    if (/€|EUR/i.test(s)) return 'EUR';
    if (/元|CNY|RMB/i.test(s)) return 'CNY';
    return '';
  }
  function normItems(arr, defCur) {
    var out = [];
    if (!arr || !arr.length) return out;
    for (var i = 0; i < arr.length && out.length < 80; i++) {
      var it = arr[i] || {};
      var nm = String(it.name == null ? '' : it.name).replace(/\s+/g, ' ').trim().slice(0, 60);
      if (!nm) continue;
      var pr = Number(it.price);
      if (!isFinite(pr) || pr < 0) pr = 0;
      pr = Math.round(pr); if (pr > 100000000) pr = 100000000;
      var du = Number(it.durationMin);
      if (!isFinite(du) || du < 0) du = 0;
      du = Math.min(1440, Math.floor(du));
      var cur = normCur(it.currency) || normCur(defCur) || 'THB';
      out.push({ name: nm, price: pr, durationMin: du, currency: cur });
    }
    return out;
  }
  function parseLooseJson(raw) {
    var s = String(raw == null ? '' : raw).replace(/```(?:json)?/gi, '').trim();
    var a = s.indexOf('{'), b = s.lastIndexOf('}');
    var a2 = s.indexOf('['), b2 = s.lastIndexOf(']');
    if (a2 >= 0 && b2 > a2 && (a < 0 || a2 < a)) { s = s.slice(a2, b2 + 1); }
    else if (a >= 0 && b > a) { s = s.slice(a, b + 1); }
    try { var o = JSON.parse(s); if (o && typeof o === 'object') return o; } catch (e0) { }
    try { var o2 = JSON.parse(s.replace(/,\s*([}\]])/g, '$1')); if (o2 && typeof o2 === 'object') return o2; } catch (e1) { }
    return null;
  }
  function parseMenuJson(text) {
    var o = parseLooseJson(text);
    if (!o) return null;
    var arr = null;
    if (Object.prototype.toString.call(o) === '[object Array]') arr = o;
    else if (o.items && Object.prototype.toString.call(o.items) === '[object Array]') arr = o.items;
    else if (o.menus && Object.prototype.toString.call(o.menus) === '[object Array]') arr = o.menus;
    else if (o.dishes && Object.prototype.toString.call(o.dishes) === '[object Array]') arr = o.dishes;
    else if (o.menu && Object.prototype.toString.call(o.menu) === '[object Array]') arr = o.menu;
    if (!arr) return null;
    var out = [];
    for (var i = 0; i < arr.length; i++) {
      var it = arr[i] || {};
      var it2 = {};
      it2.name = it.name != null ? it.name : (it.menu != null ? it.menu : (it.title != null ? it.title : (it.item != null ? it.item : '')));
      var pr = it.price != null ? it.price : (it.amount != null ? it.amount : (it.cost != null ? it.cost : 0));
      if (typeof pr === 'string') pr = pr.replace(/[^\d.\-]/g, '');
      it2.price = pr;
      var du = 0;
      if (it.durationMin != null) du = it.durationMin;
      else if (it.duration != null) du = it.duration;
      else if (it.minutes != null) du = it.minutes;
      else if (it.time != null) du = it.time;
      if (typeof du === 'string') {
        var mh = du.match(/(\d+(?:\.\d+)?)\s*(시간|hours?|hrs?|h\b|時間|ชั่วโมง|giờ|horas?)/i);
        if (mh) du = Number(mh[1]) * 60;
        else { var mm = du.match(/(\d+(?:\.\d+)?)/); du = mm ? Number(mm[1]) : 0; }
      }
      it2.durationMin = du;
      it2.currency = it.currency || it.cur || '';
      out.push(it2);
    }
    return out;
  }
  function parseMenuText(text) {
    var lines = String(text == null ? '' : text).split(/\r?\n/);
    var out = [];
    for (var i = 0; i < lines.length && out.length < 80; i++) {
      var ln = String(lines[i] || '').replace(/^[\s\-•·*▪◦]+/, '').replace(/\s+/g, ' ').trim();
      if (!ln || ln.length < 2) continue;
      if (/^[{}\[\]"]/.test(ln)) continue;
      var cur = '';
      var dur = 0;
      var durRe = /(\d{1,3}(?:\.\d+)?)\s*(분|min|mins|minute|minutes|分|นาที|phút|minutos)/i;
      var m = ln.match(durRe);
      if (m) { dur = Math.floor(Number(m[1]) || 0); ln = ln.replace(m[0], ' '); }
      else {
        var hre = /(\d{1,2}(?:\.\d+)?)\s*(시간|hours?|hrs?|時間|ชั่วโมง|giờ|horas?)/i;
        var mh = ln.match(hre);
        if (mh) { dur = Math.round((Number(mh[1]) || 0) * 60); ln = ln.replace(mh[0], ' '); }
      }
      var price = 0;
      var pre = ln.match(/(฿|₩|\$|€|¥|₫)\s*(\d[\d,]{0,9})/);
      if (pre) {
        price = Number(String(pre[2]).replace(/,/g, '')) || 0;
        cur = inferCur(pre[1]);
        ln = ln.replace(pre[0], ' ');
      } else {
        var post = ln.match(/(\d[\d,]{1,9})\s*(원|밧|บาท|THB|KRW|USD|JPY|CNY|RMB|VND|EUR|€|円|元|달러|đ|₫)?/i);
        if (post) {
          price = Number(String(post[1]).replace(/,/g, '')) || 0;
          cur = inferCur(post[2] || '');
          ln = ln.replace(post[0], ' ');
        }
      }
      var nm = ln.replace(/[|:：\-–—]+/g, ' ').replace(/\(\s*\)/g, ' ').replace(/\s+/g, ' ').trim();
      if (nm.length < 2) continue;
      if (!price && !dur) continue;
      out.push({ name: nm.slice(0, 60), price: price, durationMin: dur, currency: cur });
    }
    return out;
  }
  function parseScanText(text, defCur) {
    var arr = parseMenuJson(text);
    if (!arr) arr = parseMenuText(text);
    return normItems(arr, defCur);
  }
  function scanPrompt() {
    return 'You are reading a photo of a shop menu or price list. Extract every menu item you can see.\n'
      + 'Return ONLY one JSON object in this exact shape: {"items":[{"name":"menu name as written","price":400,"durationMin":60,"currency":"THB"}]}\n'
      + 'Rules:\n'
      + '- name: keep the original language exactly as printed on the menu. Do not translate.\n'
      + '- price: a number only, no currency symbols. If there is no price, use 0.\n'
      + '- durationMin: minutes as a number. Convert 1시간 to 60, 90분 to 90, 60 min to 60. If none is written, use 0.\n'
      + '- currency: 3-letter code if you can tell (THB, KRW, USD, JPY, CNY, VND, EUR), else "".\n'
      + '- Skip section headings and lines without a name. Never add text outside the JSON.';
  }
  function callVision(prompt, b64) {
    var byok = null; try { byok = window.jb382Byok || null; } catch (e0) { byok = null; }
    var hasKey = false;
    try { hasKey = !!(byok && typeof byok.hasKey === 'function' && byok.hasKey()); } catch (e1) { hasKey = false; }
    if (hasKey && byok && typeof byok.directCall === 'function') {
      var pk = null; try { pk = byok.personalProvider(); } catch (e2) { pk = null; }
      if (pk) {
        return byok.directCall(prompt, b64, { maxTokens: 1400, timeoutMs: 25000 }, pk).then(function (res) {
          return String((res && res.text) || '');
        }, function (err) {
          var e = new Error('byok_failed'); e.kind = 'byok'; e.detail = String((err && err.apiMessage) || ''); throw e;
        });
      }
    }
    if (byok && typeof byok.workerCall === 'function') {
      return byok.workerCall(prompt, b64, { maxTokens: 1400, timeoutMs: 25000 }).then(function (text) {
        return String(text || '');
      }, function () {
        var e2 = new Error('worker_failed'); e2.kind = hasKey ? 'byok' : 'worker'; throw e2;
      });
    }
    var e3 = new Error('no_route'); e3.kind = 'nokey'; return Promise.reject(e3);
  }
  function scanMenuImage(dataUrl) {
    var b64 = String(dataUrl || '').replace(/^data:[^,]*,/, '').replace(/\s+/g, '');
    if (!b64) { var e0 = new Error('no_image'); e0.kind = 'net'; return Promise.reject(e0); }
    return callVision(scanPrompt(), b64).then(function (text) {
      var items = parseScanText(text, S.scan.currency);
      if (!items.length) { var e1 = new Error('no_items'); e1.kind = 'no_items'; throw e1; }
      return items;
    });
  }
  function dupKey(it) { return String(it.name || '').toLowerCase().replace(/\s+/g, ' ') + '|' + String(Number(it.price) || 0) + '|' + String(Number(it.durationMin) || 0); }
  function addCand(it, pageId) {
    var key = dupKey(it), a = S.scan.cands;
    for (var i = 0; i < a.length; i++) if (dupKey(a[i]) === key) return false;
    S.scan.cands.push({
      id: 'c_' + (++S.scan.candSeq), name: it.name, price: it.price, durationMin: it.durationMin,
      currency: it.currency || S.scan.currency || 'THB', checked: false, order: 0, page: pageId || ''
    });
    return true;
  }
  function addScanPage(dataUrl) {
    var src = String(dataUrl || '');
    if (!src) return null;
    if (src.indexOf('data:') !== 0) src = 'data:image/jpeg;base64,' + src;
    injectSheets();
    var p = { id: 'pg_' + (++S.scan.pgSeq), status: 'scanning', count: 0, dup: 0, err: '' };
    S.scan.pages.push(p);
    if (S.scan.open) { S.scan.hint = ''; S.scan.hintErr = false; renderScanSheet(); }
    scanMenuImage(src).then(function (items) {
      var added = 0, dup = 0;
      for (var i = 0; i < items.length; i++) { if (addCand(items[i], p.id)) added++; else dup++; }
      p.status = 'done'; p.count = added; p.dup = dup;
      if (S.scan.open) {
        if (added > 0) { S.scan.hint = ''; S.scan.hintErr = false; }
        renderScanSheet();
      }
    }, function (err) {
      p.status = 'fail'; p.err = (err && err.kind) || 'fail';
      if (S.scan.open) { renderScanSheet(); }
    });
    return p.id;
  }
  function prepareImage(dataUrl, cb) {
    try {
      if (typeof Image === 'undefined' || typeof document === 'undefined') { cb(dataUrl); return; }
      var img = new Image();
      img.onload = function () {
        try {
          var w = img.naturalWidth || img.width, h = img.naturalHeight || img.height;
          if (!w || !h) { cb(dataUrl); return; }
          var sc = Math.min(1, 1400 / Math.max(w, h));
          var cw = Math.max(1, Math.round(w * sc)), ch = Math.max(1, Math.round(h * sc));
          var cv = document.createElement('canvas'); cv.width = cw; cv.height = ch;
          var ctx = cv.getContext('2d'); if (!ctx) { cb(dataUrl); return; }
          ctx.drawImage(img, 0, 0, cw, ch);
          var out = cv.toDataURL('image/jpeg', 0.84);
          cb(out && out.indexOf('data:image') === 0 ? out : dataUrl);
        } catch (e1) { cb(dataUrl); }
      };
      img.onerror = function () { cb(dataUrl); };
      img.src = dataUrl;
    } catch (e2) { cb(dataUrl); }
  }
  function handleFiles(files) {
    if (!files || !files.length) return;
    var arr = []; for (var i = 0; i < files.length; i++) arr.push(files[i]);
    var urls = new Array(arr.length), done = 0, flushed = false;
    function flush() {
      if (flushed || done < arr.length) return; flushed = true;
      (function next(k) {
        if (k >= arr.length) return;
        if (!urls[k]) { next(k + 1); return; }
        prepareImage(urls[k], function (du) { addScanPage(du); next(k + 1); });
      })(0);
    }
    for (var k = 0; k < arr.length; k++) {
      (function (idx, file) {
        try {
          var rd = new FileReader();
          rd.onload = function () { urls[idx] = String(rd.result || ''); done++; flush(); };
          rd.onerror = function () { urls[idx] = ''; done++; flush(); };
          rd.readAsDataURL(file);
        } catch (e0) { urls[idx] = ''; done++; flush(); }
      })(k, arr[k]);
    }
  }
  function setScanHint(msg, isErr) {
    S.scan.hint = String(msg || ''); S.scan.hintErr = !!isErr;
    var h = el('v411ScanHint');
    if (h) { h.textContent = S.scan.hint; h.className = 'v411Hint' + (S.scan.hintErr ? ' err' : ''); }
  }
  function resetScanState() {
    S.scan.pages = []; S.scan.cands = []; S.scan.seq = 0; S.scan.pgSeq = 0; S.scan.candSeq = 0;
    S.scan.hint = ''; S.scan.hintErr = false; S.scan.dragId = '';
  }
  function openScanSheet() {
    var O = OState();
    if (!O || O.step !== 'home' || !O.form) { toast(tr('scanNoSec')); return false; }
    var secs = O.form.sections || []; var sec = secs[O.secIdx];
    if (!sec) { toast(tr('scanNoSec')); return false; }
    if (isStaffLocked()) { toast(tr('scanNoSec')); return false; }
    injectSheets();
    resetScanState();
    S.scan.secId = String(sec.id || ''); S.scan.secName = String(sec.name || '');
    var defCur = 'THB';
    if (Array.isArray(sec.items) && sec.items.length && normCur(sec.items[0].currency)) defCur = normCur(sec.items[0].currency);
    S.scan.currency = defCur;
    var sel = el('v411ScanCur'); if (sel) sel.innerHTML = curOptions(defCur);
    S.scan.open = true;
    var sh = el('v411ScanSheet'); if (sh) sh.hidden = false;
    renderScanSheet();
    return true;
  }
  function closeScanSheet() {
    S.scan.open = false; S.scan.dragId = '';
    var sh = el('v411ScanSheet'); if (sh) sh.hidden = true;
  }
  function setCurrency(v) {
    var c = normCur(v); if (!c) return;
    S.scan.currency = c;
    for (var i = 0; i < S.scan.cands.length; i++) S.scan.cands[i].currency = c;
    renderScanSheet();
  }
  function addManualCand() {
    S.scan.cands.push({
      id: 'c_' + (++S.scan.candSeq), name: '', price: 0, durationMin: 60,
      currency: S.scan.currency || 'THB', checked: true, order: 0, page: 'manual'
    });
    var mx = 0, a = S.scan.cands;
    for (var i = 0; i < a.length; i++) if (a[i].checked && a[i] !== a[a.length - 1] && a[i].order > mx) mx = a[i].order;
    a[a.length - 1].order = mx + 1;
    S.scan.hint = ''; S.scan.hintErr = false;
    renderScanSheet();
    try { var inp = qs('#v411CandList .v411Cand[data-id="' + a[a.length - 1].id + '"] .v411Name'); if (inp) inp.focus(); } catch (e0) { }
  }
  function scanTargetSec() {
    var O = OState(); if (!O || !O.form) return null;
    var secs = O.form.sections || [];
    if (S.scan.secId) { for (var i = 0; i < secs.length; i++) if (String(secs[i].id) === String(S.scan.secId)) return secs[i]; }
    return secs[O.secIdx] || null;
  }
  function reRenderOwnerSections() {
    try {
      var chip = qs('#v381SecChips .v381SecChip.on');
      if (chip) { chip.click(); return; }
    } catch (e0) { }
    try { var j = O381(); if (j && j.owner && j.owner.render) j.owner.render(); } catch (e1) { }
    try { sweep(); } catch (e2) { }
  }
  function applyScan() {
    var sec = scanTargetSec();
    if (!sec) { setScanHint(tr('scanNoSec'), true); return 0; }
    var sel = [], a = S.scan.cands;
    for (var i = 0; i < a.length; i++) if (a[i].checked) sel.push(a[i]);
    sel.sort(function (x, y) { return (Number(x.order) || 0) - (Number(y.order) || 0); });
    if (!sel.length) { setScanHint(tr('scanNoneSel'), true); return 0; }
    if (!Array.isArray(sec.items)) sec.items = [];
    var room = 40 - sec.items.length;
    if (room <= 0) { setScanHint(tr('scanFull'), true); return 0; }
    var norm = [];
    for (var k = 0; k < sel.length; k++) {
      var nm = String(sel[k].name == null ? '' : sel[k].name).replace(/\s+/g, ' ').trim().slice(0, 60);
      if (!nm) { setScanHint(tr('scanBadName'), true); return 0; }
      norm.push({ name: nm, price: Math.max(0, Math.round(Number(sel[k].price) || 0)), durationMin: Math.max(0, Math.min(1440, Math.floor(Number(sel[k].durationMin) || 0))), currency: normCur(sel[k].currency) || normCur(S.scan.currency) || 'THB' });
    }
    var added = 0;
    for (var n = 0; n < norm.length && added < room; n++) {
      sec.items.push({ id: 'itm_' + hex6(), name: norm[n].name, durationMin: norm[n].durationMin, price: norm[n].price, currency: norm[n].currency, quoteOnly: false, description: '' });
      added++;
    }
    try { if (OState() && OState().form) OState().form.sections[OState().secIdx] = sec; } catch (e3) { }
    closeScanSheet();
    reRenderOwnerSections();
    toast(tr('scanApplied', { n: added }));
    return added;
  }
  function pageChipText(p, idx) {
    if (p.status === 'scanning') return tr('scanPageScanning', { i: idx + 1 });
    if (p.status === 'done') return tr('scanPageDone', { i: idx + 1, n: p.count });
    return tr('scanPageFail', { i: idx + 1 });
  }
  function candListHtml() {
    var a = S.scan.cands;
    if (!a.length) return '<div class="v411Empty" id="v411CandEmpty">' + esc(tr('scanEmpty')) + '</div>';
    var h = '';
    for (var i = 0; i < a.length; i++) {
      var c = a[i];
      var num = (c.checked && c.order > 0) ? c.order : 0;
      h += '<div class="v411Cand' + (c.checked ? ' on' : '') + '" data-v411-cand="' + esc(c.id) + '" data-id="' + esc(c.id) + '" data-order="' + String(num) + '" draggable="true">' +
        '<label class="v411ChkWrap"><input type="checkbox" class="v411Chk" data-v411-chk="' + esc(c.id) + '"' + (c.checked ? ' checked' : '') + ' aria-label="' + esc(tr('scanCheck')) + '"><span class="v411Num' + (num > 0 ? ' on' : '') + '" data-v411-num="' + esc(c.id) + '" aria-hidden="true">' + (num > 0 ? String(num) : '') + '</span></label>' +
        '<div class="v411CandMid">' +
          '<input type="text" class="v411Name" data-v411-f="name" data-id="' + esc(c.id) + '" maxlength="60" value="' + esc(c.name) + '" placeholder="' + esc(tr('scanNamePh')) + '" aria-label="' + esc(tr('candName')) + '">' +
          '<div class="v411CandNums">' +
            '<label class="v411NumFld"><span>' + esc(tr('candDur')) + '</span><input type="number" class="v411NumIn v411Dur" data-v411-f="durationMin" data-id="' + esc(c.id) + '" min="0" max="1440" inputmode="numeric" value="' + String(c.durationMin || 0) + '"></label>' +
            '<label class="v411NumFld"><span>' + esc(tr('candPrice')) + ' (' + esc(c.currency) + ')</span><input type="number" class="v411NumIn v411Price" data-v411-f="price" data-id="' + esc(c.id) + '" min="0" inputmode="numeric" value="' + String(c.price || 0) + '"></label>' +
          '</div>' +
        '</div>' +
        '<div class="v411Ops">' +
          '<button type="button" class="v411Op" data-v411="candUp" data-id="' + esc(c.id) + '" aria-label="' + esc(tr('scanMoveUp')) + '" title="' + esc(tr('scanMoveUp')) + '">▲</button>' +
          '<button type="button" class="v411Op" data-v411="candDown" data-id="' + esc(c.id) + '" aria-label="' + esc(tr('scanMoveDown')) + '" title="' + esc(tr('scanMoveDown')) + '">▼</button>' +
          '<button type="button" class="v411Op del" data-v411="candDel" data-id="' + esc(c.id) + '" aria-label="' + esc(tr('scanRemove')) + '" title="' + esc(tr('scanRemove')) + '">×</button>' +
        '</div>' +
      '</div>';
    }
    return h;
  }
  function renderScanSheet() {
    var sh = el('v411ScanSheet'); if (!sh || sh.hidden) return;
    var cardEl = el('v411ScanCard');
    var keepScroll = cardEl ? cardEl.scrollTop : 0;
    var t = el('v411ScanTitle'); if (t) t.textContent = tr('scanTitle');
    var cl = el('v411ScanClose'); if (cl) cl.setAttribute('aria-label', tr('close'));
    var sub = el('v411ScanSub');
    if (sub) sub.textContent = tr('scanSub') + (S.scan.secName ? ' · ' + tr('scanTarget', { name: S.scan.secName }) : '');
    var pk = el('v411ScanPickBtn'); if (pk) pk.textContent = tr('scanPick');
    var cur = el('v411ScanCur'); if (cur) { cur.setAttribute('aria-label', tr('scanCur')); try { cur.value = S.scan.currency; } catch (e0) { } }
    var pgs = el('v411ScanPages');
    if (pgs) {
      var ph = '';
      for (var i = 0; i < S.scan.pages.length; i++) {
        var p = S.scan.pages[i];
        ph += '<span class="v411Page" data-v411-page="' + esc(p.id) + '" data-status="' + esc(p.status) + '">' + esc(pageChipText(p, i)) + '</span>';
      }
      pgs.innerHTML = ph;
    }
    var tal = el('v411ScanTally');
    if (tal) tal.textContent = tr('scanTally', { p: S.scan.pages.length, n: S.scan.cands.length });
    var list = el('v411CandList'); if (list) list.innerHTML = candListHtml();
    var mb = el('v411CandAddBtn'); if (mb) mb.textContent = tr('scanManual');
    var hint = el('v411ScanHint');
    if (hint) {
      var htxt = S.scan.hint;
      if (!htxt) {
        var lastFail = null;
        for (var k = S.scan.pages.length - 1; k >= 0; k--) if (S.scan.pages[k].status === 'fail') { lastFail = S.scan.pages[k]; break; }
        if (lastFail) {
          htxt = lastFail.err === 'no_items' ? tr('scanNoItems') : (lastFail.err === 'byok' || lastFail.err === 'nokey' ? tr('scanFailNoKey') : tr('scanFailNet'));
          S.scan.hintErr = true;
        } else if (!S.scan.cands.length) htxt = tr('scanWorkerNote');
        else htxt = tr('scanHint');
      }
      hint.textContent = htxt; hint.className = 'v411Hint' + (S.scan.hintErr ? ' err' : '');
    }
    var cancel = el('v411ScanCancelBtn'); if (cancel) cancel.textContent = tr('scanCancel');
    var ap = el('v411ScanApplyBtn'); if (ap) ap.textContent = tr('scanApply');
    if (cardEl && keepScroll) { try { cardEl.scrollTop = keepScroll; } catch (e1) { } }
  }

  /* =====================================================================
     118-2 — 고객 요청 메모 핵심 요약 · 하이라이트 (로컬 규칙 · API 0원)
     ===================================================================== */
  function memoOfBooking(b) {
    if (!b) return '';
    var v = b.memo != null && String(b.memo).trim() ? b.memo : (b.note != null && String(b.note).trim() ? b.note : (b.request != null && String(b.request).trim() ? b.request : ''));
    return String(v == null ? '' : v).replace(/\s+/g, ' ').trim();
  }
  var MEMO_PARTS = [
    { v: 'shoulder', key: 'partShoulder', re: /(어깨|shoulder|肩|ไหล่|vai|hombro)/i },
    { v: 'neck', key: 'partNeck', re: /(목이|목을|목에|목도|목쪽|목\s*주변|뒷목|목덜미|neck|首|คอ|cổ|cuello)/i },
    { v: 'back', key: 'partBack', re: /(등이|등을|등에|등쪽|등살|윗등|등\s*마사지|back|背中|หลัง|lưng|espalda)/i },
    { v: 'waist', key: 'partWaist', re: /(허리|waist|lower\s*back|腰|เอว|cintura)/i },
    { v: 'leg', key: 'partLeg', re: /(다리|legs?\b|脚|ขา|chân|piernas?)/i },
    { v: 'foot', key: 'partFoot', re: /(발이|발을|발에|발도|발목|발바닥|발\s*마사지|feet|foot|足|เท้า|bàn chân|pies?)/i },
    { v: 'arm', key: 'partArm', re: /(팔이|팔을|팔에|팔도|팔뚝|arm|腕|แขน|tay|brazos?)/i },
    { v: 'hand', key: 'partHand', re: /(손이|손을|손에|손도|손목|손가락|손바닥|hands?\b|手|มือ|bàn tay|manos?)/i },
    { v: 'head', key: 'partHead', re: /(머리|head|頭|หัว|đầu|cabeza)/i },
    { v: 'knee', key: 'partKnee', re: /(무릎|knee|膝|เข่า|đầu gối|rodilla)/i },
    { v: 'calf', key: 'partCalf', re: /(종아리|calf|ふくらはぎ|น่อง|bắp chân|pantorrilla)/i },
    { v: 'face', key: 'partFace', re: /(얼굴|face|顔|หน้า|mặt|cara)/i },
    { v: 'abdomen', key: 'partAbdomen', re: /(복부|배가|배를|배에|뱃살|abdomen|belly|stomach|腹|ท้อง|bụng|vientre)/i },
    { v: 'full', key: 'partFull', re: /(전신|full\s*body|全身|ทั้งตัว|toàn thân|cuerpo completo)/i }
  ];
  var R_ST_HI = /(강하게|강한|강도\s*강|강력|세게|센\s*편|strong|firm|hard|強め|強く|แรงมาก|แรง|mạnh|fuerte)/i;
  var R_ST_MID = /(중간|보통|중정도|중으로|medium|moderate|normal|普通|ปานกลาง|vừa|medio)/i;
  var R_ST_LOW = /(약하게|약한|약도|약으로|부드럽게|순하게|soft|gentle|light|弱め|เบา|nhẹ|suave)/i;
  var R_ALLERGY = /(알레르기|알러지|allerg|アレルギー|过敏|แพ้|dị ứng|alergia|호두|아몬드|땅콩|라텍스|꽃가루|오일\s*(이|을|에)?\s*(안|못|빼)|향료|젤\s*(안|빼)|마취\s*(안|못))/i;
  var R_PARTY = /(\d+\s*(명|인|people|persons?|pax|guests?|人|คน|người|personas?))/i;
  var R_PARTY_CHG = /(인원|party|group\s*size|人数|จำนวนคน|số khách)/i;
  var R_CHG_WORD = /(변경|바꿔|바꾸|바뀌|추가|늘려|늘리|줄여|줄이|더\s*오|으로|로요|more|extra|add|change|instead|fewer|increase|decrease|変更|追加|增加|เปลี่ยน|เพิ่ม|đổi|thêm|cambiar|añadir|más)/i;
  var R_PARTY2 = /(\d+\s*(명|人|คน|người|people|guests?|persons?)\s*(으로|로|더|추가|변경)|인원\s*(변경|추가|조정|바뀜)|party\s*(of|change)|change\s*to\s*\d+\s*(people|guests|pax)|add\s*\d+\s*(people|guests?|persons?|pax))/i;
  var R_TIME = /(\d{1,2}\s*:\s*\d{2}|\d{1,2}\s*(시|時|点|點|giờ)|(오전|오후)\s*\d|(am|pm)\s*\d|\d\s*(am|pm))/i;
  var R_TIME_CHG = /((오전|오후)\s*\d{1,2}\s*시?\s*(로|으로)|(\d{1,2}\s*시)\s*(로|으로)\s*(변경|바꿔|옮겨|부탁|해)|시간\s*(변경|조정|늦|당김)|time\s*(change|to)|change\s*(the\s*)?time|move\s*(it\s*)?to\s*\d|late|earlier|later|delay|reschedul|지각|늦어요|늦게|늦을|당겨|일찍|変更|遅れ|遅刻|迟到|เลื่อน|ช้า|trễ|đổi giờ|más tarde|adelantar|cambiar\s*la\s*hora)/i;
  var R_CAUTION = /(임산부|고혈압|저혈압|당뇨|심장|수술|상처|붓기|염증|어지럼|피부가\s*약|민감|아이\s*동반|유아|신장|신체\s*제한|pregnant|hypertension|diabetes|surgery|wound|injur|sensitive|dizz|child|kid|medical\s*condition|妊娠|高血圧|糖尿病|傷|敏感|孩子|ตั้งครรภ์|เบาหวาน|บาดเจ็บ|mang thai|tiểu đường|vết thương|nhạy cảm|embaraz|hipertensi|diabetes|herida|sensible)/i;
  var R_REQUEST = /(조용|커플|창가|흡연|금연|주차|이동식|개인실|개인\s*룸|단독|첫\s*방문|초보|여성|남성|부탁|요청|please|quiet|couple|window|smok|parking|private|first\s*time|female|male|request|お願い|静か|個室|请|安静|กรุณา|เงียบ|ขอ|vui lòng|yên tĩnh|por favor|silenci|solicit)/i;

  function collectMatches(re, text) {
    var out = [];
    try {
      var g = new RegExp(re.source, re.ignoreCase ? 'gi' : 'g');
      var m; var guard = 0;
      while ((m = g.exec(text)) !== null && guard < 40) {
        guard++;
        var s = String(m[0] || '').trim();
        if (s && s.length <= 24) out.push(s);
        if (g.lastIndex === m.index) g.lastIndex++;
      }
    } catch (e0) { }
    return out;
  }
  function summarizeMemo(text) {
    var tx = String(text == null ? '' : text).replace(/\s+/g, ' ').trim();
    var out = { text: tx, badges: [], keywords: [], strength: '' };
    if (!tx) return out;
    var kw = [];
    function addKw(s) { var t = String(s || '').trim(); if (t && kw.indexOf(t) < 0) kw.push(t); }
    function addBadge(k, v, label) {
      for (var i = 0; i < out.badges.length; i++) if (out.badges[i].k === k && out.badges[i].v === v) return;
      out.badges.push({ k: k, v: v || '', label: label });
    }
    /* 강도 */
    var st = '';
    if (R_ST_HI.test(tx)) st = 'high'; else if (R_ST_MID.test(tx)) st = 'mid'; else if (R_ST_LOW.test(tx)) st = 'low';
    if (st) {
      out.strength = st;
      var stKey = st === 'high' ? 'stHigh' : (st === 'mid' ? 'stMid' : 'stLow');
      addBadge('strength', st, tr('memoStrength') + ' ' + tr(stKey));
      var rSt = st === 'high' ? R_ST_HI : (st === 'mid' ? R_ST_MID : R_ST_LOW);
      var mSt = collectMatches(rSt, tx); for (var i0 = 0; i0 < mSt.length; i0++) addKw(mSt[i0]);
    }
    /* 부위 */
    for (var p = 0; p < MEMO_PARTS.length; p++) {
      if (MEMO_PARTS[p].re.test(tx)) {
        addBadge('part', MEMO_PARTS[p].v, tr('memoPart') + ' · ' + tr(MEMO_PARTS[p].key));
        var mp = collectMatches(MEMO_PARTS[p].re, tx); for (var i1 = 0; i1 < mp.length; i1++) addKw(mp[i1]);
      }
    }
    /* 알레르기 */
    if (R_ALLERGY.test(tx)) {
      addBadge('allergy', '1', tr('memoAllergy'));
      var ma = collectMatches(R_ALLERGY, tx); for (var i2 = 0; i2 < ma.length; i2++) addKw(ma[i2]);
    }
    /* 인원 변경 */
    if (R_PARTY2.test(tx) || (R_PARTY.test(tx) && R_CHG_WORD.test(tx))) {
      addBadge('party', '1', tr('memoParty'));
      var m1 = collectMatches(R_PARTY2, tx); for (var i3 = 0; i3 < m1.length; i3++) addKw(m1[i3]);
      var m2 = collectMatches(R_PARTY, tx); for (var i4 = 0; i4 < m2.length; i4++) addKw(m2[i4]);
    }
    /* 시간 변경 */
    if (R_TIME_CHG.test(tx) || (R_TIME.test(tx) && R_CHG_WORD.test(tx) && !R_PARTY.test(tx))) {
      addBadge('time', '1', tr('memoTime'));
      var mt = collectMatches(R_TIME_CHG, tx); for (var i5 = 0; i5 < mt.length; i5++) addKw(mt[i5]);
      var mt2 = collectMatches(R_TIME, tx); for (var i6 = 0; i6 < mt2.length; i6++) addKw(mt2[i6]);
    }
    /* 주의 */
    if (R_CAUTION.test(tx)) {
      addBadge('caution', '1', tr('memoCaution'));
      var mc = collectMatches(R_CAUTION, tx); for (var i7 = 0; i7 < mc.length; i7++) addKw(mc[i7]);
    }
    /* 요청 */
    if (R_REQUEST.test(tx)) {
      addBadge('request', '1', tr('memoRequest'));
      var mr = collectMatches(R_REQUEST, tx); for (var i8 = 0; i8 < mr.length; i8++) addKw(mr[i8]);
    }
    kw.sort(function (a, b) { return b.length - a.length; });
    out.keywords = kw;
    return out;
  }
  function highlightHtml(text, keywords) {
    var h = esc(text);
    if (!keywords || !keywords.length) return h;
    for (var i = 0; i < keywords.length; i++) {
      var k = esc(keywords[i]);
      if (!k) continue;
      h = h.split(k).join('<mark class="v411Hl">' + k + '</mark>');
    }
    return h;
  }
  function memoBadgeHtml(b) {
    return '<span class="v411MemBdg k-' + esc(b.k) + (b.v ? ' v-' + esc(b.v) : '') + '" data-v411-k="' + esc(b.k) + '" data-v411-v="' + esc(b.v || '') + '">' + esc(b.label) + '</span>';
  }
  function memoSumHtml(sm, key, sig) {
    var h = '<div class="v411MemoSum" data-v411-memo="' + esc(key) + '" data-sig="' + esc(sig) + '" data-count="' + String(sm.badges.length) + '">' +
      '<span class="v411MemoTtl">' + esc(tr('memoTtl')) + '</span>';
    for (var i = 0; i < sm.badges.length; i++) h += memoBadgeHtml(sm.badges[i]);
    h += '</div>';
    return h;
  }
  function augmentMemoCard(card, memo, lineSel, key, lg, lineCls) {
    if (!card) return;
    var oldSum = qs('.v411MemoSum[data-v411-memo]', card);
    var oldIns = qs('.v411MemoLine[data-v411-memo]', card);
    if (!memo) {
      if (oldSum && oldSum.parentNode) oldSum.parentNode.removeChild(oldSum);
      if (oldIns && oldIns.parentNode) oldIns.parentNode.removeChild(oldIns);
      return;
    }
    var lines = qsa(lineSel, card), line = null;
    for (var i = 0; i < lines.length; i++) {
      var tx = String(lines[i].textContent || '');
      if (tx.indexOf('요청 메모') >= 0 || tx.indexOf(memo) >= 0) { line = lines[i]; break; }
    }
    var sm = summarizeMemo(memo);
    if (!sm.badges.length) {
      if (oldSum && oldSum.parentNode) oldSum.parentNode.removeChild(oldSum);
      return;
    }
    var sig = lg + '|' + memo + '|' + sm.badges.length;
    if (oldSum && oldSum.getAttribute('data-sig') === sig && line && line.getAttribute('data-v411-hlsig') === sig) return;
    if (!line) {
      /* 메모 표시 줄이 없는 카드(note · request 필드만 있는 예약) → 요청 메모 줄을 새로 넣는다 */
      if (oldIns && oldIns.parentNode) oldIns.parentNode.removeChild(oldIns);
      line = document.createElement('div');
      line.className = String(lineCls || '') + ' v411MemoLine';
      line.setAttribute('data-v411-memo', key);
      line.setAttribute('data-v411-ins', '1');
      var acts = null;
      try { acts = qs('.v389BkActs', card) || qs('.v381BkActs', card); } catch (eA) { acts = null; }
      if (acts && acts.parentNode === card) card.insertBefore(line, acts);
      else card.appendChild(line);
      line.textContent = '요청 메모: ' + memo;
    }
    var ltxt = String(line.textContent || '');
    var lead = '';
    var m = ltxt.match(/^(요청 메모\s*[:·]?\s*)/);
    if (m) lead = m[1];
    var bodyTx = (lead && ltxt.indexOf(lead) === 0) ? ltxt.slice(lead.length) : memo;
    if (ltxt.indexOf(memo) < 0) bodyTx = memo;
    try { line.innerHTML = esc(lead) + highlightHtml(bodyTx, sm.keywords); } catch (e0) { }
    line.setAttribute('data-v411-hlsig', sig);
    if (oldSum && oldSum.parentNode) oldSum.parentNode.removeChild(oldSum);
    try {
      var holder = document.createElement('div'); holder.innerHTML = memoSumHtml(sm, key, sig);
      var sumEl = holder.firstChild;
      if (line.nextSibling) line.parentNode.insertBefore(sumEl, line.nextSibling); else line.parentNode.appendChild(sumEl);
    } catch (e1) { }
  }
  function applyMemoHighlights() {
    var lg = uiLang();
    try {
      var W = W389();
      if (W && W.owner) {
        var win = el('v389Win');
        if (win && !win.hidden) {
          var map = {}, arr = W.bookings || [];
          for (var i = 0; i < arr.length; i++) if (arr[i] && arr[i].bookingId) map[String(arr[i].bookingId)] = arr[i];
          var cards = qsa('.v389Bk[data-v389-bk]', win);
          for (var c = 0; c < cards.length; c++) {
            var id = cards[c].getAttribute('data-v389-bk'); var b = map[id];
            if (!b) continue;
            augmentMemoCard(cards[c], memoOfBooking(b), '.v389BkLine', 'bk_' + id, lg, 'v389BkLine');
          }
        }
      }
    } catch (e0) { }
    try {
      var O = OState();
      if (O && O.step === 'home' && O.tab === 'inbox') {
        var om = el('v381OwnerModal');
        if (om && !om.hidden) {
          var map2 = {}, arr2 = O.bookings || [];
          for (var j = 0; j < arr2.length; j++) if (arr2[j] && arr2[j].bookingId) map2[String(arr2[j].bookingId)] = arr2[j];
          var cards2 = qsa('.v381OwnerBk[data-bk]', om);
          for (var c2 = 0; c2 < cards2.length; c2++) {
            var id2 = cards2[c2].getAttribute('data-bk'); var b2 = map2[id2];
            if (!b2) continue;
            augmentMemoCard(cards2[c2], memoOfBooking(b2), '.v381BkNote', 'inb_' + id2, lg, 'v381BkNote');
          }
        }
      }
    } catch (e1) { }
    try {
      var rm = el('v381RoomModal');
      if (rm && !rm.hidden) {
        var rows = qsa('.v381CardRow', rm);
        for (var r = 0; r < rows.length; r++) {
          var row = rows[r]; var rtx = String(row.textContent || '');
          if (rtx.indexOf('요청 메모') < 0) continue;
          var memo2 = rtx.replace(/^.*?요청 메모\s*[·:]\s*/, '').trim();
          if (!memo2) continue;
          var sm2 = summarizeMemo(memo2);
          if (!sm2.badges.length) continue;
          var sig2 = lg + '|' + memo2 + '|' + sm2.badges.length;
          if (row.getAttribute('data-v411-hlsig') === sig2) continue;
          var nxt = row.nextSibling;
          if (nxt && nxt.className && String(nxt.className).indexOf('v411MemoSum') >= 0 && nxt.parentNode) nxt.parentNode.removeChild(nxt);
          try { row.innerHTML = esc('요청 메모 · ') + highlightHtml(memo2, sm2.keywords); } catch (e2) { }
          row.setAttribute('data-v411-hlsig', sig2);
          try {
            var holder2 = document.createElement('div'); holder2.innerHTML = memoSumHtml(sm2, 'room_' + r, sig2);
            if (row.nextSibling) row.parentNode.insertBefore(holder2.firstChild, row.nextSibling); else row.parentNode.appendChild(holder2.firstChild);
          } catch (e3) { }
        }
      }
    } catch (e4) { }
  }

  /* =====================================================================
     118-9 — 하루 요약 브리핑 (로컬 계산 · API 0원)
     ===================================================================== */
  function computeDailyBriefing(bookings, dateStr) {
    var out = { date: String(dateStr || ''), total: 0, approved: 0, pending: 0, cancelled: 0, noShow: 0, completed: 0, rejected: 0, revenue: 0, currency: '', currencies: [], byCurrency: {}, quoteCount: 0 };
    if (!bookings || !bookings.length) return out;
    for (var i = 0; i < bookings.length; i++) {
      var b = bookings[i];
      if (!b || String(b.date || '') !== String(dateStr || '')) continue;
      out.total++;
      var st = String(b.status || '');
      var isNoShow = (st === 'no_show' || b.noShow === true || b.noShow === 'true');
      if (isNoShow) out.noShow++;
      else if (st === 'approved') out.approved++;
      else if (st === 'requested' || st === 'counter_proposed' || st === 'cancel_requested') out.pending++;
      else if (st === 'completed') out.completed++;
      else if (st === 'cancelled' || st === 'expired') out.cancelled++;
      else if (st === 'rejected') out.rejected++;
      if (!isNoShow && (st === 'approved' || st === 'completed')) {
        if (b.quoteOnly === true || b.quoteOnly === 'true') { out.quoteCount++; continue; }
        var amt = Math.round(Number(b.totalPrice) || 0);
        if (amt > 0) {
          var cur = String(b.currency || 'THB').toUpperCase();
          out.byCurrency[cur] = (out.byCurrency[cur] || 0) + amt;
        }
      }
    }
    var curs = [];
    for (var k in out.byCurrency) if (hasOwn(out.byCurrency, k)) curs.push(k);
    curs.sort();
    out.currencies = curs;
    out.currency = curs.length ? curs[0] : '';
    out.revenue = curs.length ? out.byCurrency[curs[0]] : 0;
    return out;
  }
  function revenueText(br) {
    if (!br || !br.currencies || !br.currencies.length) return '0';
    var parts = [];
    for (var i = 0; i < br.currencies.length; i++) {
      var c = br.currencies[i];
      parts.push(comma(br.byCurrency[c]) + ' ' + c);
    }
    return parts.join(' + ');
  }
  function briefDateLabel(ds) {
    var t = todayYmd();
    if (ds === t) return tr('brToday') + ' · ' + ds;
    return ds;
  }
  function ensureBriefBtn() {
    try {
      var win = el('v389Win'); if (!win || win.hidden) return;
      var sum = el('v389Summary'); if (!sum) return;
      /* v420 146번: 혼자 한 줄 차지하던 [하루 브리핑 ▸] 를 맨 위 파란 제목줄(#v389Tbar) 옆으로 올려 1줄 삭제 */
      var tbar = el('v389Tbar');
      var oldRow = el('v411BriefRow'); if (oldRow && oldRow.parentNode) oldRow.parentNode.removeChild(oldRow);
      var b = el('v411BriefBtn');
      if (!b) {
        b = document.createElement('button'); b.type = 'button'; b.className = 'v411BriefBtn v420BriefInBar'; b.id = 'v411BriefBtn'; b.setAttribute('data-v411', 'briefOpen');
      }
      if (tbar) {
        if (b.parentNode !== tbar) {
          b.className = 'v411BriefBtn v420BriefInBar';
          b.style.cssText = 'flex:none;min-height:26px;padding:0 9px;border-radius:999px;border:1.5px solid #7C3AED;background:#F5F3FF;color:#5B21B6;font-family:inherit;font-size:10.5px;font-weight:900;white-space:nowrap;cursor:pointer';
          var sp = qs('.v389Tsp', tbar);
          if (sp && sp.parentNode === tbar) tbar.insertBefore(b, sp); else tbar.appendChild(b);
        }
      }
      if (b) { var lb = tr('briefBtn') + ' ▸'; if (b.textContent !== lb) b.textContent = lb; }
    } catch (e) { }
  }
  function openBriefSheet() {
    var W = W389(); if (!W || !W.owner) return false;
    injectSheets();
    var ds = W.dateSel || todayYmd();
    S.brief.date = ds;
    var br = computeDailyBriefing(W.bookings || [], ds);
    var t = el('v411BriefTitle'); if (t) t.textContent = tr('briefTitle');
    var cl = el('v411BriefClose'); if (cl) cl.setAttribute('aria-label', tr('close'));
    var sub = el('v411BriefSub'); if (sub) sub.textContent = tr('briefSub', { date: briefDateLabel(ds) });
    var body = el('v411BriefBody');
    if (body) {
      var h = '<div class="v411BriefGrid">';
      h += '<div class="v411BriefStat" data-v411-br="total"><span>' + esc(tr('brTotal')) + '</span><b>' + esc(tr('brUnit', { n: br.total })) + '</b></div>';
      h += '<div class="v411BriefStat" data-v411-br="approved"><span>' + esc(tr('brApproved')) + '</span><b>' + esc(tr('brUnit', { n: br.approved })) + '</b></div>';
      h += '<div class="v411BriefStat" data-v411-br="pending"><span>' + esc(tr('brPending')) + '</span><b>' + esc(tr('brUnit', { n: br.pending })) + '</b></div>';
      h += '<div class="v411BriefStat" data-v411-br="cancelled"><span>' + esc(tr('brCancelled')) + '</span><b>' + esc(tr('brUnit', { n: br.cancelled })) + '</b></div>';
      h += '<div class="v411BriefStat" data-v411-br="noShow"><span>' + esc(tr('brNoShow')) + '</span><b>' + esc(tr('brUnit', { n: br.noShow })) + '</b></div>';
      h += '<div class="v411BriefStat" data-v411-br="completed"><span>' + esc(tr('brCompleted')) + '</span><b>' + esc(tr('brUnit', { n: br.completed })) + '</b></div>';
      h += '<div class="v411BriefStat rev" data-v411-br="revenue"><span>' + esc(tr('brRevenue')) + '</span><b>' + esc(revenueText(br)) + '</b></div>';
      h += '</div>';
      h += '<p class="v411BriefNote" style="margin-top:8px">' + esc(tr('brRevenueNote')) + '</p>';
      h += '<p class="v411BriefMisc" data-v411-br="misc"><b>' + esc(tr('brRejected') + ' ' + tr('brUnit', { n: br.rejected }) + (br.quoteCount ? ' · ' + tr('brQuote', { n: br.quoteCount }) : '')) + '</b></p>';
      if (!br.total) h += '<p class="v411BriefNote" style="margin-top:4px">' + esc(tr('brEmpty')) + '</p>';
      body.innerHTML = h;
    }
    var ok = el('v411BriefOk'); if (ok) ok.textContent = tr('brClose');
    S.brief.open = true;
    var sh = el('v411BriefSheet'); if (sh) sh.hidden = false;
    return true;
  }
  function closeBriefSheet() {
    S.brief.open = false;
    var sh = el('v411BriefSheet'); if (sh) sh.hidden = true;
  }

  /* =====================================================================
     118-7 버튼 — 오너 모드 [2. 섹션 · 품목] 탭에 [메뉴판 사진 스캔] 삽입
     ===================================================================== */
  function ensureScanButton() {
    try {
      var om = el('v381OwnerModal'); if (!om || om.hidden) return;
      var O = OState(); if (!O || O.step !== 'home' || O.tab !== 'sections') return;
      if (isStaffLocked()) return;
      var btn = el('v411MenuScanBtn');
      if (!btn) {
        btn = document.createElement('button');
        btn.type = 'button'; btn.id = 'v411MenuScanBtn'; btn.className = 'v381BtnSm v411MenuScanBtn';
        btn.setAttribute('data-v411', 'scanOpen');
        var save = el('v381OSecSave');
        var rf = el('v381RecFillBtn');
        var row2 = null;
        if (save) { var sp = save.parentNode; if (sp && sp.className && String(sp.className).indexOf('v381Row2') >= 0) row2 = sp; }
        if (row2 && row2.parentNode) row2.parentNode.insertBefore(btn, row2);
        else if (rf && rf.parentNode) rf.parentNode.insertBefore(btn, rf);
        else if (om.querySelector('.v381Sheet')) om.querySelector('.v381Sheet').appendChild(btn);
        else return;
      }
      var lb = tr('scanBtn');
      if (btn.textContent !== lb) btn.textContent = lb;
    } catch (e) { }
  }
  function sweep() {
    S.sweepAt = Date.now();
    try { ensureScanButton(); } catch (e0) { }
    try { ensureBriefBtn(); } catch (e1) { }
    try { applyMemoHighlights(); } catch (e2) { }
  }

  /* =====================================================================
     이벤트
     ===================================================================== */
  function onDocClick(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      var n = null; try { n = tg.closest('[data-v411]'); } catch (e0) { }
      if (!n) {
        if (tg.id === 'v411ScanSheet') { closeScanSheet(); return; }
        if (tg.id === 'v411BriefSheet') { closeBriefSheet(); return; }
        return;
      }
      var act = String(n.getAttribute('data-v411') || '');
      try { ev.preventDefault(); } catch (e1) { }
      try { ev.stopPropagation(); } catch (e2) { }
      try { if (ev.stopImmediatePropagation) ev.stopImmediatePropagation(); } catch (e3) { }
      if (act === 'scanOpen') { openScanSheet(); return; }
      if (act === 'scanClose') { closeScanSheet(); return; }
      if (act === 'scanPick') { var f = el('v411ScanFile'); if (f) { try { f.click(); } catch (e4) { } } return; }
      if (act === 'scanApply') { applyScan(); return; }
      if (act === 'candManual') { addManualCand(); return; }
      if (act === 'candUp') { candMove(n.getAttribute('data-id') || '', -1); return; }
      if (act === 'candDown') { candMove(n.getAttribute('data-id') || '', 1); return; }
      if (act === 'candDel') { candRemove(n.getAttribute('data-id') || ''); return; }
      if (act === 'briefOpen') { openBriefSheet(); return; }
      if (act === 'briefClose') { closeBriefSheet(); return; }
    } catch (e) { }
  }
  function onDocChange(ev) {
    try {
      var tg = ev && ev.target; if (!tg) return;
      if (tg.id === 'v411ScanFile') { handleFiles(tg.files); try { tg.value = ''; } catch (e0) { } return; }
      if (tg.id === 'v411ScanCur') { setCurrency(tg.value); return; }
      var chk = tg.getAttribute ? tg.getAttribute('data-v411-chk') : '';
      if (chk) { candCheck(chk, !!tg.checked); S.scan.hint = ''; S.scan.hintErr = false; renderScanSheet(); return; }
      var fld = tg.getAttribute ? tg.getAttribute('data-v411-f') : '';
      if (fld) { applyCandField(tg, fld); return; }
    } catch (e) { }
  }
  function onDocInput(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.getAttribute) return;
      var fld = tg.getAttribute('data-v411-f') || '';
      if (fld) applyCandField(tg, fld);
    } catch (e) { }
  }
  function applyCandField(tg, fld) {
    var id = tg.getAttribute('data-id'); var c = findCand(id); if (!c) return;
    if (fld === 'name') c.name = String(tg.value || '').slice(0, 60);
    else if (fld === 'price') { var pv = Number(tg.value); c.price = (!isFinite(pv) || pv < 0) ? 0 : Math.round(pv); }
    else if (fld === 'durationMin') { var dv = Number(tg.value); c.durationMin = (!isFinite(dv) || dv < 0) ? 0 : Math.min(1440, Math.floor(dv)); }
  }
  function onDocKey(ev) {
    try {
      if (!ev || (ev.key !== 'Escape' && ev.keyCode !== 27)) return;
      if (S.scan.open) { closeScanSheet(); }
      else if (S.brief.open) { closeBriefSheet(); }
    } catch (e) { }
  }
  function onDragStart(ev) {
    try {
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      var card = tg.closest('.v411Cand[data-id]'); if (!card) return;
      S.scan.dragId = String(card.getAttribute('data-id') || '');
      try { card.className = card.className + ' drag'; } catch (e0) { }
      if (ev.dataTransfer) { try { ev.dataTransfer.effectAllowed = 'move'; ev.dataTransfer.setData('text/plain', S.scan.dragId); } catch (e1) { } }
    } catch (e) { }
  }
  function onDragOver(ev) {
    try {
      if (!S.scan.dragId) return;
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      var card = tg.closest('.v411Cand[data-id]'); if (!card) return;
      try { ev.preventDefault(); } catch (e0) { }
      if (ev.dataTransfer) { try { ev.dataTransfer.dropEffect = 'move'; } catch (e1) { } }
    } catch (e) { }
  }
  function onDrop(ev) {
    try {
      if (!S.scan.dragId) return;
      var tg = ev && ev.target; if (!tg || !tg.closest) return;
      var card = tg.closest('.v411Cand[data-id]'); if (!card) return;
      try { ev.preventDefault(); } catch (e0) { }
      var from = S.scan.dragId, to = String(card.getAttribute('data-id') || '');
      S.scan.dragId = '';
      if (from && to && from !== to) candMoveTo(from, to); else renderScanSheet();
    } catch (e) { }
  }
  function onDragEnd() {
    try {
      S.scan.dragId = '';
      var ds = qsa('.v411Cand.drag, .v411Cand.over');
      for (var i = 0; i < ds.length; i++) ds[i].className = String(ds[i].className).replace(/\s*drag\b|\s*over\b/g, '');
    } catch (e) { }
  }

  /* =====================================================================
     초기화
     ===================================================================== */
  function init() {
    if (S.started) return; S.started = true;
    try { injectCss(); } catch (e0) { }
    try { injectSheets(); } catch (e1) { }
    try { document.addEventListener('click', onDocClick, true); } catch (e2) { }
    try { document.addEventListener('change', onDocChange, true); } catch (e3) { }
    try { document.addEventListener('input', onDocInput, true); } catch (e4) { }
    try { document.addEventListener('keydown', onDocKey, true); } catch (e5) { }
    try { document.addEventListener('dragstart', onDragStart, false); } catch (e6) { }
    try { document.addEventListener('dragover', onDragOver, false); } catch (e7) { }
    try { document.addEventListener('drop', onDrop, false); } catch (e8) { }
    try { document.addEventListener('dragend', onDragEnd, false); } catch (e9) { }
    try { setInterval(function () { if (document.hidden) return; sweep(); }, 400); } catch (e10) { }
    try { setTimeout(sweep, 60); } catch (e11) { }
    try { setTimeout(sweep, 900); } catch (e12) { }
    try { setTimeout(sweep, 2200); } catch (e13) { }
  }

  /* =====================================================================
     내보내기
     ===================================================================== */
  window.jb411 = {
    version: VERSION, LANG7: LANG7, T: T, tr: tr, uiLang: uiLang,
    state: function () { return S; },
    scan: {
      open: openScanSheet, close: closeScanSheet,
      addImage: addScanPage, addImageDataUrl: addScanPage,
      check: candCheck, move: candMove, moveTo: candMoveTo, remove: candRemove,
      currency: setCurrency, manual: addManualCand, apply: applyScan,
      prompt: scanPrompt
    },
    parseMenuJson: parseMenuJson, parseMenuText: parseMenuText, parseScanText: parseScanText,
    memoOfBooking: memoOfBooking, summarizeMemo: summarizeMemo, highlightHtml: highlightHtml,
    computeDailyBriefing: computeDailyBriefing, revenueText: revenueText,
    openBriefSheet: openBriefSheet, closeBriefSheet: closeBriefSheet,
    applyMemoHighlights: applyMemoHighlights,
    _sweep: sweep, _vision: callVision, _renderScan: renderScanSheet
  };

  try {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  } catch (eI) { }
})();
