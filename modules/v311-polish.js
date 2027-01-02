/* =====================================================================
   v311 ✨ June bee v311 — 메뉴판 속도 · 맛집 후기 자동 채우기 · 미슐랭 사진 ·
     주변 맛집 레스토랑/카페(4.3) · AI 쇼핑 뒤로가기/배지/링크 · 하단 바로가기
     (🚕 고정 + 2칸 커스텀) · 성능 로그 배지 완전 숨김
   index.html 한도(4,290,000B) 때문에 모든 새 UI/동작을 이 모듈 하나에 모은다.
   index.html 에는 최소 훅(메뉴 스트림 onDelta · 메뉴 640px 옵션 · 주변 맛집 픽커 · 로더)만 있다.
   ===================================================================== */
(function(){
  'use strict';
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  var V311_T = {
    menuStreamHead:{ko:'⚡ 번역되는 대로 바로 보기', en:'⚡ Live translation', ja:'⚡ 翻訳され次第表示', zh:'⚡ 翻译即显', th:'⚡ แสดงทันทีที่แปลเสร็จ', vi:'⚡ Dịch đến đâu hiện đến đó', es:'⚡ Traducción en vivo', ru:'⚡ Живой перевод'},
    menuStreamCount:{ko:'{n}개', en:'{n} items', ja:'{n}品', zh:'{n}道', th:'{n} รายการ', vi:'{n} món', es:'{n} platos', ru:'{n} предметов'},
    foodFindBtn:{ko:'🔍 지도에서 찾기', en:'🔍 Find on map', ja:'🔍 地図で探す', zh:'🔍 在地图上查找', th:'🔍 ค้นหาในแผนที่', vi:'🔍 Tìm trên bản đồ', es:'🔍 Buscar en el mapa', ru:'🔍 Найти на карте'},
    foodPasteBtn:{ko:'📋 공유 붙여넣기', en:'📋 Paste share', ja:'📋 共有を貼り付け', zh:'📋 粘贴分享', th:'📋 วางข้อความแชร์', vi:'📋 Dán chia sẻ', es:'📋 Pegar compartido', ru:'📋 Вставить поделиться'},
    foodFinding:{ko:'🔍 가게를 찾고 있어요…', en:'🔍 Looking for the place…', ja:'🔍 お店を探しています…', zh:'🔍 正在查找店铺…', th:'🔍 กำลังค้นหาร้าน…', vi:'🔍 Đang tìm quán…', es:'🔍 Buscando el lugar…', ru:'🔍Ищем место…'},
    foodFindNone:{ko:'가게를 찾지 못했어요 · 다른 이름으로 해 보거나 구글 지도 공유를 붙여넣어 보세요', en:'Not found · try another name or paste a Google Maps share', ja:'見つかりません · 別の名前で試すか Google マップの共有を貼り付けてください', zh:'未找到 · 请换个名字或粘贴谷歌地图分享', th:'ไม่พบร้าน · ลองชื่ออื่นหรือวางข้อความแชร์ Google Maps', vi:'Không tìm thấy · thử tên khác hoặc dán nội dung chia sẻ Google Maps', es:'No encontrado · prueba otro nombre o pega un compartido de Google Maps', ru:'Не найден · попробуйте другое имя или вставьте ссылку на Google Maps.'},
    foodFindFail:{ko:'지도 검색에 연결하지 못했어요 · 구글 지도 공유를 붙여넣어 보세요', en:'Map search failed · paste a Google Maps share instead', ja:'地図検索に接続できません · Google マップの共有を貼り付けてください', zh:'地图搜索连接失败 · 请粘贴谷歌地图分享', th:'เชื่อมต่อค้นหาแผนที่ไม่ได้ · ลองวางข้อความแชร์ Google Maps', vi:'Không kết nối được tìm kiếm bản đồ · hãy dán nội dung chia sẻ Google Maps', es:'No se pudo conectar la búsqueda · pega un compartido de Google Maps', ru:'Не удалось выполнить поиск по карте · Вместо этого вставьте общий ресурс Google Maps.'},
    foodNeedShop:{ko:'가게명을 먼저 적어 주세요', en:'Type the place name first', ja:'お店の名前を先に入力してください', zh:'请先输入店名', th:'กรอกชื่อร้านก่อน', vi:'Hãy nhập tên quán trước', es:'Escribe primero el nombre del lugar', ru:'Сначала введите название места'},
    foodFilled:{ko:'📍 가게 정보를 채웠어요', en:'📍 Filled in the place details', ja:'📍 お店の情報を入れました', zh:'📍 已填入店铺信息', th:'📍 เติมข้อมูลร้านแล้ว', vi:'📍 Đã điền thông tin quán', es:'📍 Datos del lugar rellenados', ru:'📍 Заполнили данные о месте'},
    foodPasteHint:{ko:'구글 지도에서 공유한 글을 구글맵 칸에 붙여넣어 주세요', en:'Paste the Google Maps share text into the Google Maps field', ja:'Google マップの共有文を Google マップ欄に貼り付けてください', zh:'请把谷歌地图分享文本粘贴到谷歌地图栏', th:'วางข้อความแชร์ Google Maps ลงในช่อง Google Maps', vi:'Hãy dán nội dung chia sẻ Google Maps vào ô Google Maps', es:'Pega el texto compartido de Google Maps en el campo de Google Maps', ru:'Вставьте текст общего доступа к Картам Google в поле Карты Google.'},
    foodPasteFail:{ko:'붙여넣지 못했어요 · 구글맵 칸을 길게 눌러 붙여넣어 주세요', en:'Could not paste · long-press the Google Maps field to paste', ja:'貼り付けできません · Google マップ欄を長押しして貼り付けてください', zh:'无法粘贴 · 请长按谷歌地图栏粘贴', th:'วางไม่ได้ · กดช่อง Google Maps ค้างแล้ววาง', vi:'Không dán được · nhấn giữ ô Google Maps rồi dán', es:'No se pudo pegar · mantén pulsado el campo de Google Maps', ru:'Не удалось вставить · нажмите и удерживайте поле Google Maps, чтобы вставить'},
    foodPasted:{ko:'📋 가게 정보를 읽었어요', en:'📋 Read the place details', ja:'📋 お店の情報を読み取りました', zh:'📋 已读取店铺信息', th:'📋 อ่านข้อมูลร้านแล้ว', vi:'📋 Đã đọc thông tin quán', es:'📋 Datos del lugar leídos', ru:'📋 Прочитайте подробности о месте'},
    nearbyTitle:{ko:'🍜 주변 맛집', en:'🍜 Nearby food', ja:'🍜 近くのグルメ', zh:'🍜 附近美食', th:'🍜 ร้านอร่อยใกล้ๆ', vi:'🍜 Quán ngon gần đây', es:'🍜 Comida cercana', ru:'🍜 Еда рядом'},
    nearbyHint:{ko:'오늘의 숙소(또는 내 위치) 기준 · ⭐ 평점 4.3점 이상 · 고르면 구글 지도가 바로 열려요', en:'Based on today\'s hotel (or your location) · ⭐ rating 4.3+ · opens Google Maps right away', ja:'今日の宿（または現在地）基準 · ⭐ 評価4.3以上 · 選ぶと Google マップがすぐ開きます', zh:'以今天住宿（或当前位置）为基准 · ⭐ 评分4.3以上 · 选择后立即打开谷歌地图', th:'อิงที่พักวันนี้ (หรือตำแหน่งของคุณ) · ⭐ คะแนน 4.3 ขึ้นไป · เลือกแล้วเปิด Google Maps ทันที', vi:'Dựa trên khách sạn hôm nay (hoặc vị trí của bạn) · ⭐ đánh giá 4.3 trở lên · chọn là mở Google Maps ngay', es:'Según el alojamiento de hoy (o tu ubicación) · ⭐ valoración 4.3+ · se abre Google Maps al instante', ru:'На основе сегодняшнего отеля (или вашего местоположения) · ⭐ рейтинг 4,3+ · сразу открывает Google Maps'},
    nearbyRest:{ko:'🍽️ 레스토랑', en:'🍽️ Restaurants', ja:'🍽️ レストラン', zh:'🍽️ 餐厅', th:'🍽️ ร้านอาหาร', vi:'🍽️ Nhà hàng', es:'🍽️ Restaurantes', ru:'🍽️ Рестораны'},
    nearbyCafe:{ko:'☕ 카페', en:'☕ Cafes', ja:'☕ カフェ', zh:'☕ 咖啡馆', th:'☕ คาเฟ่', vi:'☕ Quán cà phê', es:'☕ Cafeterías', ru:'☕ Кафе'},
    nearbyRating:{ko:'⭐ 평점 4.3점 이상', en:'⭐ Rating 4.3+', ja:'⭐ 評価4.3以上', zh:'⭐ 评分4.3以上', th:'⭐ คะแนน 4.3 ขึ้นไป', vi:'⭐ Đánh giá 4.3 trở lên', es:'⭐ Valoración 4.3+', ru:'⭐ Рейтинг 4.3+'},
    nearbyLocating:{ko:'📍 위치를 확인하고 있어요…', en:'📍 Checking your location…', ja:'📍 位置を確認しています…', zh:'📍 正在确认位置…', th:'📍 กำลังตรวจตำแหน่ง…', vi:'📍 Đang kiểm tra vị trí…', es:'📍 Comprobando tu ubicación…', ru:'📍Проверяем ваше местоположение…'},
    nearbyNoLoc:{ko:'📍 위치를 못 잡았어요 · 지도에서 내 위치를 눌러 주세요', en:'📍 Could not get your location · tap the location button on the map', ja:'📍 位置を取得できません · 地図で現在地を押してください', zh:'📍 无法获取位置 · 请在地图上点击我的位置', th:'📍 ไม่พบตำแหน่ง · กดปุ่มตำแหน่งในแผนที่', vi:'📍 Không lấy được vị trí · nhấn nút vị trí trên bản đồ', es:'📍 No se obtuvo tu ubicación · pulsa el botón de ubicación en el mapa', ru:'📍 Не удалось определить ваше местоположение · нажмите кнопку местоположения на карте.'},
    nearbyClose:{ko:'✕ 닫기', en:'✕ Close', ja:'✕ 閉じる', zh:'✕ 关闭', th:'✕ ปิด', vi:'✕ Đóng', es:'✕ Cerrar', ru:'✕ Закрыть'},
    priceUnknown:{ko:'⚪ 가격 미확인', en:'⚪ Price unknown', ja:'⚪ 価格不明', zh:'⚪ 价格未知', th:'⚪ ไม่ทราบราคา', vi:'⚪ Chưa rõ giá', es:'⚪ Precio desconocido', ru:'⚪ Цена неизвестна.'},
    liveLinkOpen:{ko:'🔗 링크 열기 · 쇼핑몰 바로가기', en:'🔗 Open links · shops', ja:'🔗 リンクを開く・ショップ', zh:'🔗 打开链接 · 购物网站', th:'🔗 เปิดลิงก์ · ร้านค้า', vi:'🔗 Mở liên kết · cửa hàng', es:'🔗 Abrir enlaces · tiendas', ru:'🔗 Открыть ссылки · магазины'},
    shopReturnHint:{ko:'🔗 쇼핑몰에서 ← 뒤로 돌아오면 AI 쇼핑 결과 화면 그대로 이어져요', en:'🔗 Press ← Back from the shop to return to the same AI shopping result', ja:'🔗 ショップから ← 戻ると AI ショッピング結果画面にそのまま戻ります', zh:'🔗 从商城按 ← 返回即可回到原 AI 购物结果画面', th:'🔗 กด ← กลับจากร้านค้า จะกลับมาที่หน้าผลลัพธ์ AI ช้อปปิ้งเดิม', vi:'🔗 Nhấn ← quay lại từ cửa hàng để về đúng màn hình kết quả AI mua sắm', es:'🔗 Pulsa ← atrás en la tienda para volver a la misma pantalla de compras IA', ru:'🔗 Нажмите ← Назад из магазина, чтобы вернуться к тому же результату покупок с помощью ИИ.'},
    shopReturned:{ko:'🛍️ AI 쇼핑 화면으로 돌아왔어요', en:'🛍️ Back to your AI shopping result', ja:'🛍️ AI ショッピング画面に戻りました', zh:'🛍️ 已回到 AI 购物画面', th:'🛍️ กลับมาที่หน้าผลลัพธ์ AI ช้อปปิ้งแล้ว', vi:'🛍️ Đã trở lại màn hình AI mua sắm', es:'🛍️ De vuelta a tu compra IA', ru:'🛍️ Вернитесь к результатам покупок с помощью ИИ.'},
    micCredit:{ko:'📷 Wikimedia Commons', en:'📷 Wikimedia Commons', ja:'📷 Wikimedia Commons', zh:'📷 Wikimedia Commons', th:'📷 Wikimedia Commons', vi:'📷 Wikimedia Commons', es:'📷 Wikimedia Commons', ru:'📷 Викисклад'},
    dockPickTitle:{ko:'바로가기 고르기', en:'Choose shortcuts', ja:'ショートカットを選ぶ', zh:'选择快捷方式', th:'เลือกทางลัด', vi:'Chọn lối tắt', es:'Elegir accesos directos', ru:'Выберите ярлыки'},
    v380DockTr:{ko:'번역', en:'Translate', ja:'翻訳', zh:'翻译', th:'แปล', vi:'Dịch', es:'Traducir', ru:'Переводить'},
    v380DockChat:{ko:'AI 대화', en:'AI chat', ja:'AI会話', zh:'AI 对话', th:'คุยกับ AI', vi:'Trò chuyện AI', es:'Charla IA', ru:'AI чат'},
    v380DockLens:{ko:'AI 렌즈', en:'AI lens', ja:'AIレンズ', zh:'AI 镜头', th:'เลนส์ AI', vi:'Ống kính AI', es:'Lente IA', ru:'AI-объектив'},
    v383DockPhoto:{ko:'사진 번역', en:'Photo translate', ja:'写真翻訳', zh:'照片翻译', th:'แปลจากรูป', vi:'Dịch ảnh', es:'Traducir foto', ru:'Фото перевести'},
    dockReplaced:{ko:'바로가기를 바꿨어요', en:'Shortcut replaced', ja:'ショートカットを入れ替えました', zh:'已替换快捷方式', th:'เปลี่ยนทางลัดแล้ว', vi:'Đã thay lối tắt', es:'Acceso directo reemplazado', ru:'Ярлык заменен'},
    dockPickHint:{ko:'사진 번역 · AI 대화는 고정이에요 · 나머지 3칸은 바꿀 수 있어요 (총 5개) · 넣은 걸 누르면 빠지고, 꽉 찼을 때 다른 걸 누르면 바로 바뀌어요 · 도크를 꾹 누르면 편집 창이 열려요 · 꾹 눌러 끌면 순서가 바뀌어요', en:'Photo translate and AI chat are fixed · the other 3 slots can be changed (5 in total) · tap an added one to remove; when full, tapping another replaces it · long-press the dock to open this editor · long-press and drag to reorder', ja:'写真翻訳・AI会話は固定です · 残り3枠は変更できます（合計5個）· 入っているものを押すと外れ、満杯のとき別のものを押すと入れ替わります · ドックを長押しすると編集が開きます · 長押しドラッグで並び替え', zh:'照片翻译·AI 对话固定 · 其余 3 格可更换（共 5 个）· 点已加入的会移除，已满时点别的会直接替换 · 长按底部栏打开编辑 · 长按拖动可排序', th:'แปลจากรูป · คุยกับ AI ตายตัว · อีก 3 ช่องเปลี่ยนได้ (ทั้งหมด 5 ช่อง) · แตะที่ใส่แล้วเพื่อเอาออก ถ้าเต็มแล้วแตะอื่นจะเปลี่ยนให้ทันที · กดค้างที่แถบล่างเพื่อเปิดหน้าต่างแก้ไข · กดค้างแล้วลากเพื่อจัดลำดับ', vi:'Dịch ảnh · Trò chuyện AI cố định · 3 ô còn lại có thể đổi (tổng 5 ô) · nhấn ô đã thêm để bỏ; khi đầy, nhấn ô khác sẽ thay ngay · nhấn giữ thanh dưới để mở chỉnh sửa · nhấn giữ kéo để đổi thứ tự', es:'Traducir foto y Charla IA son fijos · los otros 3 accesos se pueden cambiar (5 en total) · toca uno añadido para quitarlo; si está lleno, tocar otro lo reemplaza · mantén pulsada la barra para abrir el editor · mantén pulsado y arrastra para reordenar', ru:'Исправлены фотоперевод и AI-чат · остальные 3 слота можно изменить (всего 5) · коснитесь добавленного, чтобы удалить его; когда он заполнен, нажатие другого заменяет его · нажмите и удерживайте док-станцию, чтобы открыть этот редактор · нажмите и удерживайте и перетащите, чтобы изменить порядок'},
    dockFixed:{ko:'🚕 택시 부르기 (고정)', en:'🚕 Call a taxi (fixed)', ja:'🚕 タクシー呼出（固定）', zh:'🚕 叫出租车（固定）', th:'🚕 เรียกแท็กซี่ (ตายตัว)', vi:'🚕 Gọi taxi (cố định)', es:'🚕 Pedir taxi (fijo)', ru:'🚕 Вызов такси (фиксировано)'},
    dockFull:{ko:'바로가기는 3칸까지 넣을 수 있어요 · 꾹 누르면 편집 창이 열려요', en:'You can add up to 3 shortcuts · long-press the dock to edit', ja:'ショートカットは3枠までです · 長押しで編集できます', zh:'快捷方式最多 3 格 · 长按可编辑', th:'ทางลัดเพิ่มได้สูงสุด 3 ช่อง · กดค้างเพื่อแก้ไข', vi:'Tối đa 3 ô lối tắt · nhấn giữ để chỉnh sửa', es:'Máximo 3 accesos directos · mantén pulsado para editar', ru:'Вы можете добавить до трех ярлыков · для редактирования нажмите и удерживайте док-станцию.'},
    dockRemoved:{ko:'바로가기에서 뺐어요', en:'Removed from shortcuts', ja:'ショートカットから外しました', zh:'已从快捷方式移除', th:'เอาออกจากทางลัดแล้ว', vi:'Đã bỏ khỏi lối tắt', es:'Quitado de los accesos directos', ru:'Удален из ярлыков'},
    dockMoved:{ko:'📍 위치를 옮겼어요', en:'📍 Moved', ja:'📍 位置を移動しました', zh:'📍 已移动位置', th:'📍 ย้ายตำแหน่งแล้ว', vi:'📍 Đã di chuyển', es:'📍 Movido', ru:'📍 Переехал'},
    dockTaxiLocked:{ko:'🚕 택시는 고정이라 뺄 수 없어요', en:'🚕 Taxi is fixed and cannot be removed', ja:'🚕 タクシーは固定なので外せません', zh:'🚕 出租车固定，无法移除', th:'🚕 แท็กซี่ตายตัว ลบไม่ได้', vi:'🚕 Taxi cố định không thể bỏ', es:'🚕 El taxi es fijo y no se puede quitar', ru:'🚕 Такси фиксировано и не подлежит удалению'},
    dockTaxi:{ko:'🚕 택시 부르기', en:'🚕 Call a taxi', ja:'🚕 タクシー呼出', zh:'🚕 叫出租车', th:'🚕 เรียกแท็กซี่', vi:'🚕 Gọi taxi', es:'🚕 Pedir taxi', ru:'🚕 Вызовите такси'},
    bubbleOn:{ko:'🫧 플로팅 대기 아이콘 (다른 앱 위에서도 띄우기) · 켜짐', en:'🫧 Floating waiting icon (show over other apps) · ON', ja:'🫧 フローティング待機アイコン（他のアプリの上にも表示） · オン', zh:'🫧 悬浮待机图标（在其他应用上也显示） · 已开启', th:'🫧 ไอคอนลอยรอ (แสดงเหนือแอปอื่น) · เปิด', vi:'🫧 Biểu tượng nổi chờ (hiện trên ứng dụng khác) · Bật', es:'🫧 Icono flotante de espera (sobre otras apps) · Activado', ru:'🫧 Плавающий значок ожидания (показывается поверх других приложений) · ВКЛ.'},
    bubbleOff:{ko:'🫧 플로팅 대기 아이콘 (다른 앱 위에서도 띄우기) · 꺼짐', en:'🫧 Floating waiting icon (show over other apps) · OFF', ja:'🫧 フローティング待機アイコン（他のアプリの上にも表示） · オフ', zh:'🫧 悬浮待机图标（在其他应用上也显示） · 已关闭', th:'🫧 ไอคอนลอยรอ (แสดงเหนือแอปอื่น) · ปิด', vi:'🫧 Biểu tượng nổi chờ (hiện trên ứng dụng khác) · Tắt', es:'🫧 Icono flotante de espera (sobre otras apps) · Desactivado', ru:'🫧 Плавающий значок ожидания (показывается поверх других приложений) · ВЫКЛ.'},
    bubblePerm:{ko:'🫧 플로팅 대기 아이콘 (다른 앱 위에서도 띄우기) · 권한 필요', en:'🫧 Floating waiting icon (show over other apps) · Permission needed', ja:'🫧 フローティング待機アイコン（他のアプリの上にも表示） · 権限が必要', zh:'🫧 悬浮待机图标（在其他应用上也显示） · 需要权限', th:'🫧 ไอคอนลอยรอ (แสดงเหนือแอปอื่น) · ต้องให้สิทธิ์', vi:'🫧 Biểu tượng nổi chờ (hiện trên ứng dụng khác) · Cần quyền', es:'🫧 Icono flotante de espera (sobre otras apps) · Falta permiso', ru:'🫧 Плавающий значок ожидания (показывается поверх других приложений) · Требуется разрешение'},
    bubbleDesc:{ko:'다른 앱을 쓰거나 홈 화면에 있어도 작은 벌 아이콘이 떠 있어요 · 누르면 June Bee로 돌아와요', en:'A small bee icon floats while you use other apps or the home screen · tap it to come back to June Bee', ja:'他のアプリやホーム画面でも小さな蜂アイコンが浮きます · 押すと June Bee に戻ります', zh:'使用其他应用或主屏幕时也会浮着小蜜蜂图标 · 点击即可回到 June Bee', th:'ไอคอนผึ้งเล็กจะลอยอยู่แม้ใช้แอปอื่นหรือหน้าจอหลัก · แตะเพื่อกลับ June Bee', vi:'Biểu tượng ong nhỏ nổi khi dùng ứng dụng khác hoặc màn hình chính · chạm để quay lại June Bee', es:'Un pequeño icono de abeja flota al usar otras apps o la pantalla de inicio · tócalo para volver a June Bee', ru:'Маленький значок пчелы плавает, пока вы используете другие приложения или главный экран; коснитесь его, чтобы вернуться в June Bee.'},
    bubbleDescPerm:{ko:'다른 앱 위에 표시 권한이 꺼져 있어요 · 눌러서 권한을 허용하면 돌아올 때 바로 떠요', en:'Overlay permission is off · tap to allow it and the icon will appear as soon as you return', ja:'他のアプリの上に表示する権限がオフです · 押して許可すると戻ったときにすぐ表示されます', zh:'“在其他应用上显示”权限已关闭 · 点击允许后，返回时会立即显示', th:'สิทธิ์แสดงเหนือแอปอื่นปิดอยู่ · แตะเพื่ออนุญาต แล้วกลับมาจะแสดงทันที', vi:'Quyền hiển thị trên ứng dụng khác đang tắt · chạm để cấp quyền, quay lại là hiện ngay', es:'El permiso para mostrar sobre otras apps está apagado · tócalo para permitirlo y aparecerá al volver', ru:'Разрешение наложения отключено · коснитесь, чтобы разрешить его, и значок появится, как только вы вернетесь.'},
    bubbleToastPerm:{ko:'다른 앱 위에 표시 권한을 허용하고 돌아오면 자동으로 켜져요', en:'Allow the display-over-other-apps permission and it will turn on when you return', ja:'他のアプリの上に表示する権限を許可して戻ると自動でオンになります', zh:'允许“在其他应用上显示”权限并返回后会自动开启', th:'อนุญาตสิทธิ์แสดงเหนือแอปอื่นแล้วกลับมาจะเปิดให้อัตโนมัติ', vi:'Hãy cho phép quyền hiển thị trên ứng dụng khác rồi quay lại, nó sẽ tự bật', es:'Permite el permiso para mostrar sobre otras apps y se activará al volver', ru:'Разрешите разрешение отображения поверх других приложений, и оно включится, когда вы вернетесь.'},
    bubbleToastOn:{ko:'🫧 플로팅 아이콘을 켰어요', en:'🫧 Floating icon turned on', ja:'🫧 フローティングアイコンをオンにしました', zh:'🫧 已开启悬浮图标', th:'🫧 เปิดไอคอนลอยแล้ว', vi:'🫧 Đã bật biểu tượng nổi', es:'🫧 Icono flotante activado', ru:'🫧 Плавающий значок включен.'},
    bubbleToastOff:{ko:'🫧 플로팅 아이콘을 껐어요', en:'🫧 Floating icon turned off', ja:'🫧 フローティングアイコンをオフにしました', zh:'🫧 已关闭悬浮图标', th:'🫧 ปิดไอคอนลอยแล้ว', vi:'🫧 Đã tắt biểu tượng nổi', es:'🫧 Icono flotante desactivado', ru:'🫧 Плавающий значок отключен.'},
    bubbleToastFixed:{ko:'🫧 플로팅 아이콘을 다시 띄웠어요', en:'🫧 Floating icon restored', ja:'🫧 フローティングアイコンを再表示しました', zh:'🫧 已重新显示悬浮图标', th:'🫧 แสดงไอคอนลอยอีกครั้งแล้ว', vi:'🫧 Đã hiện lại biểu tượng nổi', es:'🫧 Icono flotante restaurado', ru:'🫧 Восстановлен плавающий значок.'},
    bubbleWebOnly:{ko:'안드로이드 APK 전용 기능이에요', en:'This feature is for the Android app only', ja:'Android アプリ専用の機能です', zh:'这是 Android 应用专属功能', th:'ฟีเจอร์นี้สำหรับแอป Android เท่านั้น', vi:'Tính năng này chỉ có trên ứng dụng Android', es:'Esta función es solo para la app de Android', ru:'Эта функция доступна только для приложения Android.'}
  };
  function v311Lang(){
    try{
      var l = String((typeof uiLang !== 'undefined' && uiLang) || (typeof localStorage !== 'undefined' && localStorage.getItem('ui_lang_v1')) || 'ko');
      if(l.indexOf('zh') === 0) l = 'zh';
      if(LANGS.indexOf(l) < 0) l = 'en';
      return l;
    }catch(e){ return 'ko'; }
  }
  function v311T(k, vars){
    var row = V311_T[k] || {};
    var s = String(row[v311Lang()] || row.en || row.ko || k);
    if(vars){ for(var x in vars){ if(Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); } }
    return s;
  }
  function v311Esc(s){ return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/\"/g, '&quot;'); }
  function v311El(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function v311On(el, ev, fn, opt){ try{ if(el && el.addEventListener) el.addEventListener(ev, fn, opt); }catch(e){} }
  function v311Toast(m){
    var msg = String(m == null ? '' : m).trim(); if(!msg) return false;
    try{ if(typeof window.v234Toast === 'function'){ window.v234Toast(msg); return true; } }catch(e0){}
    try{ if(typeof toast === 'function'){ toast(msg); return true; } }catch(e1){}
    try{
      var t = v311El('toast'); if(!t) return false;
      t.textContent = msg; t.classList.add('on'); clearTimeout(t._t311);
      t._t311 = setTimeout(function(){ try{ t.classList.remove('on'); }catch(e){ } }, 2300);
      return true;
    }catch(e3){ return false; }
  }
  function v311OpenUrl(u){
    var s = String(u || ''); if(!s) return false;
    try{ if(window.jb215 && typeof window.jb215.openUrl === 'function') return !!window.jb215.openUrl(s); }catch(e0){}
    try{ if(typeof window.AndroidNative !== 'undefined' && window.AndroidNative && typeof window.AndroidNative.openExternalUrl === 'function' && window.AndroidNative.openExternalUrl(s)) return true; }catch(e1){}
    try{ if(typeof window.open === 'function' && window.open(s, '_blank')) return true; }catch(e2){}
    try{ location.href = s; return true; }catch(e3){ return false; }
  }
  function v311ClipboardRead(){
    if(!(navigator && navigator.clipboard && typeof navigator.clipboard.readText === 'function')) return Promise.reject(new Error('no'));
    return navigator.clipboard.readText();
  }
  function v311Text(el){ return el ? String(el.textContent == null ? '' : el.textContent) : ''; }
  function v311Val(id){ var e = v311El(id); return e ? String(e.value == null ? '' : e.value) : ''; }
  function v311SetVal(id, v){ var e = v311El(id); if(e){ try{ e.value = String(v == null ? '' : v); }catch(e1){} } }

  /* ===================== 폴백 SVG 일러스트 (미슐랭 사진 깨짐 방지) ===================== */
  var V311_SVG_PLATE = (function(){
    var svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 220">'
      + '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1e293b"/><stop offset="1" stop-color="#0f172a"/></linearGradient>'
      + '<radialGradient id="p" cx="50%" cy="45%" r="60%"><stop offset="0" stop-color="#fef3c7"/><stop offset="1" stop-color="#f59e0b"/></radialGradient></defs>'
      + '<rect width="400" height="220" fill="url(#g)"/>'
      + '<circle cx="200" cy="118" r="78" fill="rgba(255,255,255,.10)"/>'
      + '<circle cx="200" cy="118" r="58" fill="url(#p)" opacity=".92"/>'
      + '<circle cx="200" cy="118" r="40" fill="rgba(15,23,42,.28)"/>'
      + '<path d="M112 76v54c0 9 6 14 12 14s12-5 12-14V76M124 76v38" stroke="#fde68a" stroke-width="5" fill="none" stroke-linecap="round"/>'
      + '<path d="M288 76v86M288 76c-10 10-10 30 0 42M288 76c10 10 10 30 0 42" stroke="#fde68a" stroke-width="5" fill="none" stroke-linecap="round"/>'
      + '<path d="M170 58c-8-10 8-16 0-28M200 52c-8-10 8-16 0-28M230 58c-8-10 8-16 0-28" stroke="#fbbf24" stroke-width="4" fill="none" stroke-linecap="round" opacity=".7"/>'
      + '<text x="200" y="205" text-anchor="middle" font-family="system-ui,sans-serif" font-size="13" font-weight="700" fill="#cbd5e1">June bee 🐝</text>'
      + '</svg>';
    return 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
  })();

  /* ===================== 미슐랭 대표 사진 (Wikimedia Commons · 무료 라이선스) ===================== */
  var V311_MI_BASE = 'https://upload.wikimedia.org/wikipedia/commons/thumb/';
  var V311_MI_PHOTOS = {
    padthai: { url: V311_MI_BASE + '3/39/Phat_Thai_kung_Chang_Khien_street_stall.jpg/500px-Phat_Thai_kung_Chang_Khien_street_stall.jpg', page: 'https://commons.wikimedia.org/wiki/File:Phat_Thai_kung_Chang_Khien_street_stall.jpg', lic: 'CC BY-SA 3.0', artist: 'Takeaway' },
    sushi:   { url: V311_MI_BASE + '4/48/Sushi_Plate_in_Organic_Sushi_Prague_4.jpg/500px-Sushi_Plate_in_Organic_Sushi_Prague_4.jpg', page: 'https://commons.wikimedia.org/wiki/File:Sushi_Plate_in_Organic_Sushi_Prague_4.jpg', lic: 'CC0', artist: 'Mojmir Churavy' },
    ramen:   { url: V311_MI_BASE + '1/11/Ramen_4.jpg/500px-Ramen_4.jpg', page: 'https://commons.wikimedia.org/wiki/File:Ramen_4.jpg', lic: 'CC BY-SA 4.0', artist: 'Rahat Been Farooqi' },
    pizza:   { url: V311_MI_BASE + 'd/d4/Margherita_Originale.JPG/500px-Margherita_Originale.JPG', page: 'https://commons.wikimedia.org/wiki/File:Margherita_Originale.JPG', lic: 'CC BY-SA 3.0', artist: 'Mario56' },
    pasta:   { url: V311_MI_BASE + '4/48/A_plate_of_red_sauce_pasta.jpg/500px-A_plate_of_red_sauce_pasta.jpg', page: 'https://commons.wikimedia.org/wiki/File:A_plate_of_red_sauce_pasta.jpg', lic: 'CC BY-SA 4.0', artist: 'Rocky Masum' },
    curry:   { url: V311_MI_BASE + 'e/e5/Thai_green_chicken_curry_and_roti.jpg/500px-Thai_green_chicken_curry_and_roti.jpg', page: 'https://commons.wikimedia.org/wiki/File:Thai_green_chicken_curry_and_roti.jpg', lic: 'CC BY-SA 3.0', artist: 'Takeaway' },
    dimsum:  { url: V311_MI_BASE + '7/77/Three_dim_sum_in_steamer_basket.jpg/500px-Three_dim_sum_in_steamer_basket.jpg', page: 'https://commons.wikimedia.org/wiki/File:Three_dim_sum_in_steamer_basket.jpg', lic: 'CC0', artist: 'Mshuang2' },
    steak:   { url: V311_MI_BASE + '6/62/Skirt_steak_grilled_arrachera_style.jpg/500px-Skirt_steak_grilled_arrachera_style.jpg', page: 'https://commons.wikimedia.org/wiki/File:Skirt_steak_grilled_arrachera_style.jpg', lic: 'CC BY-SA 3.0', artist: 'Wikiuser100' },
    seafood: { url: V311_MI_BASE + '8/8a/Seafood_and_fish_dish.jpg/500px-Seafood_and_fish_dish.jpg', page: 'https://commons.wikimedia.org/wiki/File:Seafood_and_fish_dish.jpg', lic: 'CC BY-SA 4.0', artist: 'Luca.favorido' },
    dessert: { url: V311_MI_BASE + 'e/ef/Piece_of_chocolate_cake_on_a_white_plate_decorated_with_chocolate_sauce.jpg/500px-Piece_of_chocolate_cake_on_a_white_plate_decorated_with_chocolate_sauce.jpg', page: 'https://commons.wikimedia.org/wiki/File:Piece_of_chocolate_cake_on_a_white_plate_decorated_with_chocolate_sauce.jpg', lic: 'CC0', artist: 'Daria Yakovleva' },
    cafe:    { url: V311_MI_BASE + '7/76/Cup_of_coffee_with_latte_art_2016.jpg/500px-Cup_of_coffee_with_latte_art_2016.jpg', page: 'https://commons.wikimedia.org/wiki/File:Cup_of_coffee_with_latte_art_2016.jpg', lic: 'CC BY-SA 4.0', artist: 'Abdulrohmatt' },
    french:  { url: V311_MI_BASE + '9/91/Saltimbocca_at_French_restaurant_in_Tokyo.jpg/500px-Saltimbocca_at_French_restaurant_in_Tokyo.jpg', page: 'https://commons.wikimedia.org/wiki/File:Saltimbocca_at_French_restaurant_in_Tokyo.jpg', lic: 'CC0', artist: 'Syced' },
    korean:  { url: V311_MI_BASE + 'f/fe/Bibimbap_with_egg.jpg/500px-Bibimbap_with_egg.jpg', page: 'https://commons.wikimedia.org/wiki/File:Bibimbap_with_egg.jpg', lic: 'CC BY-SA 4.0', artist: 'Cjkennedy15' },
    noodle:  { url: V311_MI_BASE + 'c/c4/Thai_noodle_soup%2C_Khao_Yai%2C_Thailand.jpg/500px-Thai_noodle_soup%2C_Khao_Yai%2C_Thailand.jpg', page: 'https://commons.wikimedia.org/wiki/File:Thai_noodle_soup,_Khao_Yai,_Thailand.jpg', lic: 'CC BY 4.0', artist: 'Vyacheslav Argenberg' },
    taco:    { url: V311_MI_BASE + '4/4e/Tacos_on_a_plate.jpg/500px-Tacos_on_a_plate.jpg', page: 'https://commons.wikimedia.org/wiki/File:Tacos_on_a_plate.jpg', lic: 'Public domain', artist: 'Evgeny Krivosheev' },
    bakery:  { url: V311_MI_BASE + 'd/dc/Croissants_au_beurre_%2818953292873%29.jpg/500px-Croissants_au_beurre_%2818953292873%29.jpg', page: 'https://commons.wikimedia.org/wiki/File:Croissants_au_beurre_(18953292873).jpg', lic: 'CC0', artist: 'Herry Wibisono' },
    salad:   { url: V311_MI_BASE + '1/15/Salad_at_French_restaurant_in_Tokyo.jpg/500px-Salad_at_French_restaurant_in_Tokyo.jpg', page: 'https://commons.wikimedia.org/wiki/File:Salad_at_French_restaurant_in_Tokyo.jpg', lic: 'CC0', artist: 'Syced' },
    plate:   { url: V311_MI_BASE + 'e/ed/Plate_of_food_at_Maurice%27s_Gourmet_BBQ.jpg/500px-Plate_of_food_at_Maurice%27s_Gourmet_BBQ.jpg', page: 'https://commons.wikimedia.org/wiki/File:Plate_of_food_at_Maurice%27s_Gourmet_BBQ.jpg', lic: 'CC BY-SA 2.0', artist: 'Nathan Cardozo' }
  };
  var V311_MI_RULES = [
    ['padthai', /pad\s?thai|팟타이|パッタイ|ผัดไทย|泰式炒河粉|phat thai/i],
    ['sushi',   /sushi|스시|초밥|寿司|すし|スシ/i],
    ['ramen',   /ramen|라멘|라면|ラーメン|拉麺|拉面/i],
    ['pizza',   /pizza|피자|ピザ|披萨|pizzeria/i],
    ['pasta',   /pasta|spaghetti|파스타|パスタ|意大利面|spaghett/i],
    ['curry',   /curry|카레|커리|カレー|咖喱|แกง|kare/i],
    ['dimsum',  /dim\s?sum|딤섬|小籠包|小笼包|点心|點心|dumpling|만두|餃子|饺子|bao/i],
    ['pho',     /pho\b|퍼\b|フォー|河粉|phở/i],
    ['noodle',  /noodle|국수|우동|そば|라우드|面条|麵|ก๋วยเตี๋ยว|บะหมี่|mì|fideo/i],
    ['steak',   /steak|grill|bbq|바비큐|구이|스테이크|ステーキ|焼肉|焼き鳥|烤肉|牛排|ชาบู|ปิ้งย่าง|parrilla|asado/i],
    ['seafood', /seafood|해산물|シーフード|海鮮|海鲜|ซีฟู้ด|ปลา|cangrejo|marisco/i],
    ['dessert', /dessert|cake|tiramisu|디저트|케이크|甜点|スイーツ|ขนม|bánh ngọt|postre|gelato|ice cream/i],
    ['cafe',    /cafe|café|coffee|espresso|latte|카페|커피|コーヒー|カフェ|咖啡|กาแฟ|cà phê|cafetería/i],
    ['bakery',  /bakery|boulangerie|croissant|bread|베이커리|빵|パン|面包|เบเกอรี่|panadería/i],
    ['french',  /french|français|프렌치|フレンチ|法餐|法國|pháp/i],
    ['korean',  /korean|한식|한국|韓国|韩国|한정식|bibimbap|비빔밥/i],
    ['taco',    /taco|tacos|mexican|멕시코|タコス|墨西哥|taquería/i],
    ['salad',   /salad|샐러드|サラダ|沙拉|สลัด|ensalada/i],
    ['seafood', /fish|생선|회\b|sashimi|사시미|刺身/i]
  ];
  function v311MichelinPhoto(text){
    var s = String(text == null ? '' : text);
    for(var i = 0; i < V311_MI_RULES.length; i++){
      try{ if(V311_MI_RULES[i][1].test(s)){ var k = V311_MI_RULES[i][0]; var p = V311_MI_PHOTOS[k]; return { key:k, url:p.url, page:p.page, lic:p.lic, artist:p.artist }; } }catch(e){}
    }
    var d = V311_MI_PHOTOS.plate;
    return { key:'plate', url:d.url, page:d.page, lic:d.lic, artist:d.artist };
  }

  /* ===================== 순수 함수: 메뉴 스트림 파서 ===================== */
  function v311ParseMenuStream(full){
    var res = { head:false, rows:[], partial:null, count:0 };
    var s = String(full == null ? '' : full).replace(/\r/g, '');
    var at = s.indexOf('[MENU]');
    if(at < 0) return res;
    res.head = true;
    s = s.slice(at + 6);
    var lines = s.split('\n');
    var tail = lines.pop();
    function mk(l){
      var p = String(l).split('|');
      var nat = String(p[0] == null ? '' : p[0]).trim();
      if(!nat) return null;
      if(nat.charAt(0) === '[' || nat.charAt(0) === '{' || nat.indexOf('```') === 0) return null;
      return { native:nat, ko:String(p[1] == null ? '' : p[1]).trim(), price:String(p[2] == null ? '' : p[2]).trim(),
               flag:String(p[3] == null ? '' : p[3]).trim().toUpperCase(), typical:String(p[4] == null ? '' : p[4]).trim() };
    }
    for(var i = 0; i < lines.length; i++){
      var ln = String(lines[i] == null ? '' : lines[i]).trim();
      if(!ln) continue;
      if(ln.charAt(0) === '[' || ln.charAt(0) === '{' || ln.indexOf('```') === 0) continue;
      var row = mk(ln);
      if(row) res.rows.push(row);
    }
    var t = String(tail == null ? '' : tail).trim();
    if(t && t.charAt(0) !== '[' && t.charAt(0) !== '{' && t.indexOf('```') < 0 && t.indexOf('|') >= 0){
      var pr = mk(t);
      if(pr){ pr.partial = true; res.partial = pr; }
    }
    res.count = res.rows.length;
    return res;
  }

  /* ===================== 순수 함수: 주변 맛집 ===================== */
  var V311_NEARBY_MIN_RATING = 4.3;
  var V311_NEARBY_KW = {
    restaurant: { ko:'레스토랑', en:'restaurant', ja:'レストラン', zh:'餐厅', th:'ร้านอาหาร', vi:'nhà hàng', es:'restaurante', ru:'ресторан' },
    cafe:       { ko:'카페', en:'cafe', ja:'カフェ', zh:'咖啡馆', th:'คาเฟ่', vi:'quán cà phê', es:'cafetería', ru:'кафе' }
  };
  function v311NearbyKind(kind){ return String(kind || '').toLowerCase() === 'cafe' ? 'cafe' : 'restaurant'; }
  function v311NearbyKeyword(kind, lang){
    var k = v311NearbyKind(kind), l = String(lang || v311Lang());
    if(l.indexOf('zh') === 0) l = 'zh';
    var row = V311_NEARBY_KW[k];
    return row[l] || row.en || row.ko;
  }
  function v311NearbyUrl(kind, lang, lat, lon, city){
    var kw = v311NearbyKeyword(kind, lang);
    var la = Number(lat), lo = Number(lon);
    var okLat = isFinite(la) && Math.abs(la) <= 90 && !(la === 0 && lo === 0);
    var okLon = isFinite(lo) && Math.abs(lo) <= 180;
    var q = kw;
    if(!(okLat && okLon) && city) q = kw + ' ' + String(city).trim();
    var enc = encodeURIComponent(q).replace(/%20/g, '+');
    var base = 'https://www.google.com/maps/search/' + enc;
    if(okLat && okLon) return base + '/@' + la.toFixed(5) + ',' + lo.toFixed(5) + ',15z';
    return base;
  }

  /* ===================== 순수 함수: 구글 지도 공유 텍스트/URL 파서 ===================== */
  var V311_CITIES = [
    { key:'bangkok', names:['bangkok','방콕','กรุงเทพ','กรุงเทพมหานคร','曼谷','バンコク'], d:{ko:'방콕',en:'Bangkok',ja:'バンコク',zh:'曼谷',th:'กรุงเทพฯ',vi:'Bangkok',es:'Bangkok', ru:'Бангкок'} },
    { key:'chiangmai', names:['chiang mai','chiangmai','치앙마이','เชียงใหม่','清迈','チェンマイ'], d:{ko:'치앙마이',en:'Chiang Mai',ja:'チェンマイ',zh:'清迈',th:'เชียงใหม่',vi:'Chiang Mai',es:'Chiang Mai', ru:'Чиангмай'} },
    { key:'phuket', names:['phuket','푸껫','푸켓','ภูเก็ต','普吉','プーケット'], d:{ko:'푸껫',en:'Phuket',ja:'プーケット',zh:'普吉',th:'ภูเก็ต',vi:'Phuket',es:'Phuket', ru:'Пхукет'} },
    { key:'pattaya', names:['pattaya','파타야','พัทยา','芭提雅','パタヤ'], d:{ko:'파타야',en:'Pattaya',ja:'パタヤ',zh:'芭提雅',th:'พัทยา',vi:'Pattaya',es:'Pattaya', ru:'Паттайя'} },
    { key:'tokyo', names:['tokyo','도쿄','東京','东京','โตเกียว'], d:{ko:'도쿄',en:'Tokyo',ja:'東京',zh:'东京',th:'โตเกียว',vi:'Tokyo',es:'Tokio', ru:'Токио'} },
    { key:'osaka', names:['osaka','오사카','大阪','โอซาก้า'], d:{ko:'오사카',en:'Osaka',ja:'大阪',zh:'大阪',th:'โอซาก้า',vi:'Osaka',es:'Osaka', ru:'Осака'} },
    { key:'fukuoka', names:['fukuoka','후쿠오카','福岡','福冈','ฟุกุโอกะ'], d:{ko:'후쿠오카',en:'Fukuoka',ja:'福岡',zh:'福冈',th:'ฟุกุโอกะ',vi:'Fukuoka',es:'Fukuoka', ru:'Фукуока'} },
    { key:'sapporo', names:['sapporo','삿포로','札幌','ซัปโปโร'], d:{ko:'삿포로',en:'Sapporo',ja:'札幌',zh:'札幌',th:'ซัปโปโร',vi:'Sapporo',es:'Sapporo', ru:'Саппоро'} },
    { key:'okinawa', names:['okinawa','오키나와','沖縄','冲绳','โอกินาวา'], d:{ko:'오키나와',en:'Okinawa',ja:'沖縄',zh:'冲绳',th:'โอกินาวา',vi:'Okinawa',es:'Okinawa', ru:'Окинава'} },
    { key:'seoul', names:['seoul','서울','ソウル','首尔','โซล'], d:{ko:'서울',en:'Seoul',ja:'ソウル',zh:'首尔',th:'โซล',vi:'Seoul',es:'Seúl', ru:'Сеул'} },
    { key:'busan', names:['busan','부산','プサン','釜山','ปูซาน'], d:{ko:'부산',en:'Busan',ja:'プサン',zh:'釜山',th:'ปูซาน',vi:'Busan',es:'Busan', ru:'Пусан'} },
    { key:'taipei', names:['taipei','타이베이','台北','ไทเป'], d:{ko:'타이베이',en:'Taipei',ja:'台北',zh:'台北',th:'ไทเป',vi:'Đài Bắc',es:'Taipéi', ru:'Тайбэй'} },
    { key:'singapore', names:['singapore','싱가포르','新加坡','シンガポール','สิงคโปร์'], d:{ko:'싱가포르',en:'Singapore',ja:'シンガポール',zh:'新加坡',th:'สิงคโปร์',vi:'Singapore',es:'Singapur', ru:'Сингапур'} },
    { key:'hanoi', names:['hanoi','하노이','河内','ハノイ','ฮานอย'], d:{ko:'하노이',en:'Hanoi',ja:'ハノイ',zh:'河内',th:'ฮานอย',vi:'Hà Nội',es:'Hanói', ru:'Ханой'} },
    { key:'danang', names:['da nang','danang','다낭','岘港','ダナン','ดานัง'], d:{ko:'다낭',en:'Da Nang',ja:'ダナン',zh:'岘港',th:'ดานัง',vi:'Đà Nẵng',es:'Da Nang', ru:'Дананг'} },
    { key:'hochiminh', names:['ho chi minh','hochiminh','호치민','胡志明','ホーチミン','โฮจิมินห์'], d:{ko:'호치민',en:'Ho Chi Minh',ja:'ホーチミン',zh:'胡志明',th:'โฮจิมินห์',vi:'TP. Hồ Chí Minh',es:'Ciudad Ho Chi Minh', ru:'Хо Ши Мин'} },
    { key:'kualalumpur', names:['kuala lumpur','kualalumpur','쿠알라룸푸르','吉隆坡','กัวลาลัมเปอร์'], d:{ko:'쿠알라룸푸르',en:'Kuala Lumpur',ja:'クアラルンプール',zh:'吉隆坡',th:'กัวลาลัมเปอร์',vi:'Kuala Lumpur',es:'Kuala Lumpur', ru:'Куала-Лумпур'} },
    { key:'manila', names:['manila','마닐라','马尼拉','マニラ','มะนิลา'], d:{ko:'마닐라',en:'Manila',ja:'マニラ',zh:'马尼拉',th:'มะนิลา',vi:'Manila',es:'Manila', ru:'Манила'} },
    { key:'bali', names:['bali','발리','巴厘岛','バリ','บาหลี'], d:{ko:'발리',en:'Bali',ja:'バリ',zh:'巴厘岛',th:'บาหลี',vi:'Bali',es:'Bali', ru:'Бали'} },
    { key:'paris', names:['paris','파리','巴黎','パリ','ปารีส'], d:{ko:'파리',en:'Paris',ja:'パリ',zh:'巴黎',th:'ปารีส',vi:'Paris',es:'París', ru:'Париж'} },
    { key:'london', names:['london','런던','伦敦','ロンドン','ลอนดอน'], d:{ko:'런던',en:'London',ja:'ロンドン',zh:'伦敦',th:'ลอนดอน',vi:'London',es:'Londres', ru:'Лондон'} },
    { key:'newyork', names:['new york','newyork','뉴욕','纽约','ニューヨーク','นิวยอร์ก'], d:{ko:'뉴욕',en:'New York',ja:'ニューヨーク',zh:'纽约',th:'นิวยอร์ก',vi:'New York',es:'Nueva York', ru:'Нью-Йорк'} },
    { key:'guam', names:['guam','괌','关岛','グアム','กวม'], d:{ko:'괌',en:'Guam',ja:'グアム',zh:'关岛',th:'กวม',vi:'Guam',es:'Guam', ru:'Гуам'} },
    { key:'hongkong', names:['hong kong','hongkong','홍콩','香港','ホンコン','ฮ่องกง'], d:{ko:'홍콩',en:'Hong Kong',ja:'香港',zh:'香港',th:'ฮ่องกง',vi:'Hồng Kông',es:'Hong Kong', ru:'Гонконг'} },
    { key:'macau', names:['macau','macao','마카오','澳门','マカオ','มาเก๊า'], d:{ko:'마카오',en:'Macau',ja:'マカオ',zh:'澳门',th:'มาเก๊า',vi:'Ma Cao',es:'Macao', ru:'Макао'} }
  ];
  function v311CityFromText(text, lang){
    var low = String(text == null ? '' : text).toLowerCase();
    if(!low) return '';
    var l = String(lang || v311Lang()); if(l.indexOf('zh') === 0) l = 'zh';
    for(var i = 0; i < V311_CITIES.length; i++){
      var g = V311_CITIES[i];
      for(var j = 0; j < g.names.length; j++){
        if(g.names[j].length >= 2 && low.indexOf(g.names[j].toLowerCase()) >= 0) return g.d[l] || g.d.en || g.d.ko;
      }
    }
    return '';
  }
  function v311DecodePart(s){ try{ return decodeURIComponent(String(s || '').replace(/\+/g, ' ')).trim(); }catch(e){ return String(s || '').replace(/\+/g, ' ').trim(); } }
  function v311ParseGoogleShare(text){
    var raw = String(text == null ? '' : text).trim();
    var out = { shop:'', city:'', mapUrl:'', lat:null, lon:null, url:'', source:'', short:false };
    if(!raw) return out;
    /* 1) URL 추출 (지도 링크 우선) */
    var urls = raw.match(/https?:\/\/[^\s"'<>]+/g) || [];
    var url = '';
    for(var i = 0; i < urls.length; i++){
      if(/google\.[^\/]*\/maps|maps\.google|maps\.app\.goo\.gl|goo\.gl\/maps/i.test(urls[i])){ url = urls[i].replace(/[)\],.]+$/, ''); break; }
    }
    if(!url && urls.length) url = urls[0].replace(/[)\],.]+$/, '');
    out.url = url;
    if(url){
      out.mapUrl = /^https?:\/\//i.test(url) ? url : '';
      if(/maps\.app\.goo\.gl|goo\.gl\/maps/i.test(url)) out.short = true;
      /* place/<name> */
      var mPl = url.match(/\/maps\/place\/([^\/@?]+)/i);
      if(mPl){ var nm = v311DecodePart(mPl[1]); if(nm && nm !== 'search') out.shop = nm; }
      /* /search/<query> or ?q= / query= */
      if(!out.shop){
        var mS = url.match(/\/maps\/search\/([^\/@?]+)/i);
        if(mS){ var qs = v311DecodePart(mS[1]); if(qs && !/^https?:/i.test(qs)) out.shop = qs; }
      }
      if(!out.shop){
        var mQ = url.match(/[?&](?:q|query)=([^&#]+)/i);
        if(mQ){ var qv = v311DecodePart(mQ[1]); if(qv && !/^-?\d+\.\d+\s*,\s*-?\d+\.\d+$/.test(qv)) out.shop = qv; }
      }
      /* 좌표: @lat,lon · !3dlat!4dlon · query=lat,lon */
      var mAt = url.match(/@(-?\d{1,2}\.\d+),(-?\d{1,3}\.\d+)/);
      if(mAt){ out.lat = parseFloat(mAt[1]); out.lon = parseFloat(mAt[2]); }
      if(out.lat == null){
        var m3 = url.match(/!3d(-?\d{1,2}\.\d+)!4d(-?\d{1,3}\.\d+)/);
        if(m3){ out.lat = parseFloat(m3[1]); out.lon = parseFloat(m3[2]); }
      }
      if(out.lat == null){
        var mC = url.match(/(?:[?&](?:q|query)=|center=)(-?\d{1,2}\.\d+)(?:,|%2C|\s+)(-?\d{1,3}\.\d+)/i);
        if(mC){ out.lat = parseFloat(mC[1]); out.lon = parseFloat(mC[2]); }
      }
    }
    /* 2) 공유 텍스트 본문 — URL 을 뺀 나머지 줄 */
    var rest = raw.replace(/https?:\/\/[^\s"'<>]+/g, '\n');
    var lines = rest.split(/\r?\n/).map(function(x){ return String(x || '').replace(/^[\s•·📍📌🔗]+/, '').trim(); }).filter(function(x){ return !!x; });
    /* 주소/평점/잡음 줄 거르기 */
    function looksAddress(s){
      return /^[〒\d]/.test(s) || /\d+\s*(?:chome|丁目|번길|road|rd\.?|st\.?|street|avenue|ave\.?|blvd|gai|ถนน|đường|calle)/i.test(s) || /(?:시|도|구|동|읍|면|로|길)\s*\d/i.test(s) || /(?:Japan|Thailand|Korea|Vietnam|Taiwan|China|日本|泰国|한국|대한민국)/i.test(s) || /〒/.test(s);
    }
    function looksNoise(s){
      return /^(google maps|maps|share|shared|공유|지도|レビュー|リビュー|口コミ|리뷰|review|reviews)$/i.test(s) || /^https?:/i.test(s) || /^[\d.]+[★☆\s]*$/.test(s) || /^\(\d+\)$/.test(s);
    }
    if(!out.shop){
      for(var li = 0; li < lines.length; li++){
        var ln = lines[li];
        if(looksNoise(ln)) continue;
        if(looksAddress(ln)) continue;
        if(ln.length > 80) continue;
        out.shop = ln; break;
      }
    }
    /* 3) 도시 — 전체 텍스트에서 찾기 */
    out.city = v311CityFromText(raw, v311Lang());
    /* 4) shop 이 '좌표'만 있거나 비면 텍스트 첫 줄로 보완 */
    if(!out.shop && out.lat != null){
      /* 좌표만 있으면 가게명은 비워 두고 링크만 채운다 */
    }
    out.source = out.shop ? 'share' : (out.mapUrl ? 'url' : '');
    return out;
  }
  function v311GoogleMapLinkForPlace(name, city, lat, lon){
    var la = Number(lat), lo = Number(lon);
    if(isFinite(la) && isFinite(lo) && Math.abs(la) <= 90 && Math.abs(lo) <= 180 && !(la === 0 && lo === 0)){
      return 'https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(String(la) + ',' + String(lo));
    }
    var q = String(name || '').trim() + (city ? (' ' + String(city).trim()) : '');
    return 'https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(q.trim());
  }

  /* ===================== 순수 함수: 가격 배지 · 하단 바로가기 ===================== */
  function v311PriceBadge(hasPrice, verdict){
    if(!hasPrice) return { show:true, kind:'unknown', key:'priceUnknown' };
    var v = String(verdict || '').toLowerCase();
    if(v !== 'red' && v !== 'green' && v !== 'yellow') return { show:false, kind:'', key:'' };
    return { show:true, kind:v, key:(v === 'red' ? 'liveVerdictRed' : (v === 'green' ? 'liveVerdictGreen' : 'liveVerdictYellow')) };
  }
  /* v383: 도크 5칸 최종 — [사진 번역] [AI 대화] 고정 + 커스텀 3칸(기본 AI 렌즈 · 택시 · 전체 도구) = 5개가 한 줄에 꽉 참 */
  var V311_DOCK_FIXED = ['photoTr', 'aiChat'];
  var V311_DOCK_MAX = 3;
  var V311_DOCK_DEF = ['lens', 'taxi', 'alltools'];
  var V311_DOCK_IDS = ['lens', 'taxi', 'alltools', 'airport', 'prep', 'live', 'diary', 'call', 'viewer', 'transit', 'fx', 'sos', 'nearby', 'michelin',
    /* v328: 🌏 커뮤니티 아이콘 7개를 바로가기 ＋ 목록에도 추가 */
    'cShare', 'cBoard', 'cQa', 'cMeet', 'cBest', 'cDeals', 'cFood'];
  function v311DockValid(id){ return V311_DOCK_IDS.indexOf(String(id || '')) >= 0; }
  function v311DockNormalize(arr, rawExists){
    if(!rawExists) return V311_DOCK_DEF.slice();
    var out = [];
    if(Object.prototype.toString.call(arr) === '[object Array]'){
      for(var i = 0; i < arr.length; i++){
        var id = String(arr[i] || '');
        if(!v311DockValid(id)) continue;
        if(out.indexOf(id) >= 0) continue;
        if(out.length >= V311_DOCK_MAX) break;
        out.push(id);
      }
    }
    return out;
  }

  /* ===================== window.v311Pure 노출 (단독 실행·검사용) ===================== */
  try{
    if(typeof window !== 'undefined'){
      window.v311Pure = {
        parseMenuStream: v311ParseMenuStream,
        parseGoogleShare: v311ParseGoogleShare,
        googleMapLinkForPlace: v311GoogleMapLinkForPlace,
        nearbyKind: v311NearbyKind, nearbyKeyword: v311NearbyKeyword, nearbyUrl: v311NearbyUrl,
        nearbyMinRating: function(){ return V311_NEARBY_MIN_RATING; },
        michelinPhoto: v311MichelinPhoto,
        priceBadge: v311PriceBadge,
        dockNormalize: v311DockNormalize,
        dockFixed: V311_DOCK_FIXED.slice(), dockMax: V311_DOCK_MAX, dockDefaults: V311_DOCK_DEF.slice(), dockDecorate: v311DecorateDock,
        svgPlate: V311_SVG_PLATE,
        photoKeys: (function(){ var a = []; for(var k in V311_MI_PHOTOS){ if(Object.prototype.hasOwnProperty.call(V311_MI_PHOTOS, k)) a.push(k); } return a; })()
      };
    }
  }catch(eP311){}

  /* ===================== CSS ===================== */
  function v311InjectCss(){
    if(v311El('v311Style')) return true;
    var css = ''
      /* 메뉴 스트림 미리보기 */
      + '#v311MenuStream{display:block;margin:0 0 10px;padding:10px 11px 8px;border-radius:16px;background:rgba(15,23,42,.86);border:1px solid rgba(250,204,21,.42);color:#f8fafc;box-shadow:0 8px 22px rgba(0,0,0,.28);position:relative}'
      + '#v311MenuStream .v311msHead{display:flex;align-items:center;justify-content:space-between;gap:8px;font-size:12.5px;font-weight:900;color:#fde68a;margin:0 0 6px;line-height:1.3}'
      + '#v311MenuStream .v311msCnt{font-size:11px;font-weight:800;color:#fef9c3;white-space:nowrap}'
      + '#v311MenuStream .v311msRow{display:flex;align-items:flex-start;gap:8px;padding:5px 0;border-top:1px dashed rgba(255,255,255,.14);animation:v311msIn .18s ease both}'
      + '#v311MenuStream .v311msRow:first-of-type{border-top:0}'
      + '#v311MenuStream .v311msBody{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;gap:1px}'
      + '#v311MenuStream .v311msNat{font-size:14.5px;font-weight:900;line-height:1.3;overflow-wrap:anywhere}'
      + '#v311MenuStream .v311msKo{font-size:12.5px;font-weight:800;color:#cbd5e1;line-height:1.35;overflow-wrap:anywhere}'
      + '#v311MenuStream .v311msR{flex:0 0 auto;display:flex;align-items:center;gap:5px;white-space:nowrap}'
      + '#v311MenuStream .v311msPr{font-size:12.5px;font-weight:900;color:#fde68a}'
      + '#v311MenuStream .v311msDot{font-size:10.5px;line-height:1}'
      + '#v311MenuStream .v311msRow.partial{opacity:.62}'
      + '@keyframes v311msIn{from{opacity:0;transform:translateY(4px)}to{opacity:1;transform:none}}'
      + '@media (prefers-reduced-motion:reduce){#v311MenuStream .v311msRow{animation:none}}'
      /* 맛집 후기 지도 자동 채우기 */
      + '.v311fRow{display:flex;gap:6px;flex-wrap:wrap;margin:0}'
      + '.v311fBtn{flex:1 1 0;min-width:0;min-height:38px;padding:7px 9px;border:1.5px solid var(--accent);border-radius:11px;background:var(--soft);color:var(--accent-ink);font-family:inherit;font-size:12px;font-weight:900;line-height:1.25;cursor:pointer;white-space:nowrap}'
      + '.v311fBtn.ghost{border-style:dashed;background:var(--bg);color:var(--sub)}'
      + '.v311fBtn:active{filter:brightness(.96)}'
      + '.v311fSug{display:flex;flex-direction:column;gap:5px;margin:2px 0 0;padding:6px;border:1.5px solid var(--line);border-radius:12px;background:var(--bg)}'
      + '.v311fSug[hidden]{display:none !important}'
      + '.v311fSugItem{display:flex;flex-direction:column;gap:1px;width:100%;text-align:left;min-height:40px;padding:6px 9px;border:1.5px solid var(--line);border-radius:10px;background:var(--card);color:var(--ink);font-family:inherit;cursor:pointer}'
      + '.v311fSugItem b{font-size:12.5px;font-weight:900;line-height:1.3}'
      + '.v311fSugItem span{font-size:10.5px;font-weight:700;color:var(--sub);line-height:1.3;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}'
      + '.v311fSugItem:active{filter:brightness(.96)}'
      + '.v311fBusy{font-size:11.5px;font-weight:800;color:var(--sub);padding:4px 2px}'
      /* 미슐랭 카드 사진 */
      + '.v311miWrap{position:relative;margin:0 0 8px;border-radius:12px;overflow:hidden;background:#0f172a;border:1px solid rgba(217,119,6,.25)}'
      + '.v311miWrap img{display:block;width:100%;height:136px;object-fit:cover;background:#0f172a}'
      + '.v311miWrap img.v311miFallback{object-fit:contain;height:126px;background:#0f172a}'
      + '.v311miCredit{position:absolute;right:5px;bottom:5px;max-width:70%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;padding:2px 6px;border-radius:999px;background:rgba(15,23,42,.72);color:#e2e8f0;font-size:8.5px;font-weight:800;text-decoration:none;line-height:1.3}'
      /* AI 쇼핑 카드 — 링크 열기 버튼 시인성 + 가격 미확인 배지 + */
      + '#v217LiveCard .v217vrow .v217linkbtn{display:flex !important;align-items:center !important;justify-content:center !important;gap:6px !important;width:100% !important;min-height:40px !important;padding:8px 12px !important;border:1.5px solid rgba(147,197,253,.65) !important;border-radius:12px !important;background:rgba(37,99,235,.32) !important;color:#fff !important;font-size:13.5px !important;font-weight:900 !important;text-decoration:none !important;cursor:pointer}'
      + '#v217LiveCard .v217vrow .v217linkbtn::after{content:"▾";font-size:11px;opacity:.9}'
      + '#v217LiveCard .v217vrow .v217linkbtn[aria-expanded="false"]::after{content:"▸"}'
      + '#v217LiveCard .v217vrow .v217linkbtn:active{filter:brightness(1.15)}'
      + '#v217LiveCard .v311badgeUnknown{background:rgba(148,163,184,.30) !important;color:#e2e8f0 !important;border-color:rgba(255,255,255,.28) !important}'
      + '#v217LiveCard .v311shopLink{display:flex;align-items:center;justify-content:space-between;gap:8px;width:100%;min-height:42px;margin:6px 0 0;padding:8px 12px;border-radius:12px;border:1.5px solid rgba(250,204,21,.55);background:rgba(180,83,9,.34);color:#fff7d6;font-family:inherit;font-size:13px;font-weight:900;cursor:pointer}'
      /* 주변 맛집 소분류 시트 */
      + '#v311NearbyModal .v311nbBtn{display:flex !important;align-items:center !important;justify-content:center !important;gap:8px !important;font-size:16.5px !important;min-height:60px !important}'
      + '#v311NearbyModal .v311nbBtn small{font-size:11px !important;font-weight:800;opacity:.8}'
      + '#v311NearbyModal .v311nbBar{display:flex;padding:8px 0 0}'
      + '#v311NearbyModal .v311nbBar button{flex:1 1 auto;min-height:48px;border:1.5px solid var(--line);border-radius:13px;background:var(--bg);color:var(--ink);font-family:inherit;font-size:14px;font-weight:900;cursor:pointer}'
      /* 하단 바로가기 도크 — 고정 택시 + 2칸 커스텀 */
      + '#v269QuickRow .v311dockFixed{position:relative}'
      + '#v269QuickRow .v311dockFixed .v311dockLock{position:absolute;right:6px;top:4px;font-size:9px;line-height:1;opacity:.72;pointer-events:none}'
      + '#v311DockPickerNote{margin:0 0 8px;font-size:11px;font-weight:800;color:var(--sub);line-height:1.4}'
      + '.v269ptile.v311fixedTile{opacity:.62;cursor:default}'
      /* 여행 비서 성능 로그 배지 완전 숨김 */
      + '#v293PerfBadge,#v293PerfBadge.on{display:none !important;visibility:hidden !important;opacity:0 !important;pointer-events:none !important;height:0 !important;width:0 !important;overflow:hidden !important}'
      /* v311 steering: 여행자 커뮤니티 상단 '오늘의 숙소 기준' 박스/버튼 줄 제거 */
      + '#v291CommBaseBar{display:none !important;visibility:hidden !important;height:0 !important;max-height:0 !important;margin:0 !important;padding:0 !important;border:0 !important;overflow:hidden !important}'
      /* v311 steering: 커뮤니티 아이콘 그리드·크기·여백을 여행 비서와 동일하게(4열 · 78px · 36px · gap 8px · 440px) */
      + '#v276Grid{grid-template-columns:repeat(4,minmax(0,1fr)) !important;gap:8px !important;max-width:440px !important;width:100% !important;margin:0 auto 10px !important;align-items:start !important}'
      + '#v276Grid .v276item{gap:6px;padding:2px 0;font-size:12.5px}'
      + '#v276Grid .v276ico{width:78px;height:78px;font-size:36px}'
      + '#v276Grid .v276lab{font-size:12.5px;line-height:1.18}'
      + '#v276Grid .v276soonBadge{right:calc(50% - 39px);top:2px}'
      + '@media (max-width:380px){#v276Grid .v276ico{width:70px;height:70px;font-size:34px}#v276Grid .v276lab{font-size:10.5px}#v276Grid .v276soonBadge{right:calc(50% - 35px)}}'
      /* 플로팅 아이콘 권한 필요 상태 표시 */
      + '#floatingBubbleBtn.v311bubbleNeed{border-color:#f59e0b !important;background:rgba(245,158,11,.18) !important;color:#92400e !important}'
      + 'html[data-theme="dark"] #floatingBubbleBtn.v311bubbleNeed{color:#fcd34d !important}';

    var st = document.createElement('style');
    st.id = 'v311Style';
    st.textContent = css;
    (document.head || document.documentElement).appendChild(st);
    return true;
  }

  /* ===================== 1. 메뉴판 스트리밍 미리보기 ===================== */
  var V311_STREAM = { full:'', rows:[], partial:null };
  function v311RemoveMenuStream(){
    var box = v311El('v311MenuStream');
    if(box && box.parentNode) { try{ box.parentNode.removeChild(box); }catch(e){} }
    V311_STREAM.full = ''; V311_STREAM.rows = []; V311_STREAM.partial = null;
  }
  function v311MenuStreamVisible(){
    var m = v311El('menuFullModal');
    return !!(m && !m.hidden);
  }
  function v311PaintMenuStream(parsed){
    if(!v311MenuStreamVisible()) return false;
    var root = v311El('menuFullScroll');
    if(!root) return false;
    var box = v311El('v311MenuStream');
    if(!box){
      box = document.createElement('div'); box.id = 'v311MenuStream';
      box.setAttribute('role', 'status'); box.setAttribute('aria-live', 'polite');
      root.insertBefore(box, root.firstChild);
    }
    var rows = parsed.rows || [], partial = parsed.partial || null;
    var total = rows.length + (partial ? 1 : 0);
    var h = '<div class="v311msHead"><span>' + v311Esc(v311T('menuStreamHead')) + '</span><span class="v311msCnt">' + v311Esc(v311T('menuStreamCount', { n:total })) + '</span></div>';
    for(var i = 0; i < rows.length; i++) h += v311StreamRowHtml(rows[i], false);
    if(partial) h += v311StreamRowHtml(partial, true);
    box.innerHTML = h;
    return true;
  }
  function v311StreamRowHtml(it, isPartial){
    var dot = '';
    var fl = String(it.flag || '').toUpperCase();
    if(fl === 'OK') dot = '<span class="v311msDot" aria-label="OK">🟢</span>';
    else if(fl === 'HIGH') dot = '<span class="v311msDot" aria-label="HIGH">🟡</span>';
    else if(fl === 'RIPOFF') dot = '<span class="v311msDot" aria-label="RIPOFF">🔴</span>';
    var price = String(it.price || '').trim();
    return '<div class="v311msRow' + (isPartial ? ' partial' : '') + '">'
      + '<div class="v311msBody"><span class="v311msNat">' + v311Esc(it.native || '') + '</span>'
      + (it.ko ? ('<span class="v311msKo">' + v311Esc(it.ko) + '</span>') : '')
      + '</div>'
      + '<div class="v311msR">' + (price ? ('<span class="v311msPr">' + v311Esc(price) + '</span>') : '') + dot + '</div>'
      + '</div>';
  }
  function v311MenuDelta(fullRaw, delta){
    var full = String(fullRaw == null ? '' : fullRaw);
    if(V311_STREAM.full && full.length >= V311_STREAM.full.length && full.slice(0, Math.min(24, V311_STREAM.full.length)) === V311_STREAM.full.slice(0, Math.min(24, V311_STREAM.full.length))){
      /* 같은 스트림 계속 */
    } else {
      V311_STREAM.rows = []; V311_STREAM.partial = null;
    }
    V311_STREAM.full = full;
    var p = v311ParseMenuStream(full);
    if(!p.head) return false;
    V311_STREAM.rows = p.rows; V311_STREAM.partial = p.partial;
    return v311PaintMenuStream(p);
  }
  function v311StartMenuStreamWatch(){
    try{
      var list = v311El('menuFullList');
      if(list && typeof MutationObserver === 'function'){
        var mo = new MutationObserver(function(){
          try{
            if(!v311El('v311MenuStream')) return;
            if(list.querySelector && (list.querySelector('.mfrow') || list.querySelector('.v193retry'))) v311RemoveMenuStream();
            else if(!list.querySelector('.mfload')) v311RemoveMenuStream();
          }catch(e){}
        });
        mo.observe(list, { childList:true, subtree:true });
      }
      var mm = v311El('menuFullModal');
      if(mm && typeof MutationObserver === 'function'){
        var mo2 = new MutationObserver(function(){ try{ if(mm.hidden) v311RemoveMenuStream(); }catch(e){} });
        mo2.observe(mm, { attributes:true, attributeFilter:['hidden'] });
      }
    }catch(e){}
  }
  function v311MenuOpts(){
    return { maxDim: 640, quality: 0.72, maxChars: 220000 };
  }

  /* ===================== 2. 🍽️ 맛집 후기 — 0원 가게 정보 자동 채우기 ===================== */
  var V311_FOOD = { seq:0, sugg:[] };
  function v311EnsureFoodAutoUI(){
    var form = v311El('v285FoodForm');
    if(!form || v311El('v311FoodAutoRow')) return false;
    var row = document.createElement('div');
    row.className = 'v311fRow'; row.id = 'v311FoodAutoRow';
    row.innerHTML = '<button type="button" class="v311fBtn" id="v311FoodSearchBtn"></button>'
      + '<button type="button" class="v311fBtn ghost" id="v311FoodPasteBtn"></button>';
    var frow = form.querySelector('.v285Frow');
    if(frow && frow.parentNode) frow.parentNode.insertBefore(row, frow.nextSibling);
    else form.insertBefore(row, form.firstChild);
    var sug = document.createElement('div');
    sug.className = 'v311fSug'; sug.id = 'v311FoodSuggest'; sug.hidden = true;
    if(row.parentNode) row.parentNode.insertBefore(sug, row.nextSibling);
    /* 이벤트 */
    v311On(v311El('v311FoodSearchBtn'), 'click', function(){ v311FoodSearch(); });
    v311On(v311El('v311FoodPasteBtn'), 'click', function(){ v311FoodPasteClick(); });
    v311On(v311El('v285FoodShop'), 'keydown', function(ev){ try{ if(ev && (ev.key === 'Enter' || ev.keyCode === 13)){ ev.preventDefault(); v311FoodSearch(); } }catch(e){} });
    v311On(v311El('v285FoodMap'), 'paste', function(){ setTimeout(function(){ v311FoodParseFromMapInput(); }, 30); });
    v311On(v311El('v285FoodMap'), 'input', function(){ v311FoodParseFromMapInput(); });
    v311On(v311El('v285FoodShop'), 'paste', function(ev){
      try{
        var txt = (ev && ev.clipboardData && ev.clipboardData.getData) ? ev.clipboardData.getData('text') : '';
        if(txt && (txt.indexOf('http') >= 0 || txt.indexOf('\n') >= 0)){ setTimeout(function(){ v311ApplyGoogleShare(txt); }, 20); }
      }catch(e){}
    });
    v311FoodPaintLabels();
    return true;
  }
  function v311FoodPaintLabels(){
    var b1 = v311El('v311FoodSearchBtn'); if(b1) b1.textContent = v311T('foodFindBtn');
    var b2 = v311El('v311FoodPasteBtn'); if(b2) b2.textContent = v311T('foodPasteBtn');
  }
  function v311FoodHideSug(){ var s = v311El('v311FoodSuggest'); if(s){ s.hidden = true; s.innerHTML = ''; } V311_FOOD.sugg = []; }
  function v311FoodShowSug(items){
    var s = v311El('v311FoodSuggest'); if(!s) return;
    V311_FOOD.sugg = items || [];
    if(!V311_FOOD.sugg.length){ s.hidden = true; s.innerHTML = ''; return; }
    var h = '';
    for(var i = 0; i < V311_FOOD.sugg.length; i++){
      var it = V311_FOOD.sugg[i];
      h += '<button type="button" class="v311fSugItem" data-v311-sug="' + i + '"><b>' + v311Esc(it.name || '') + '</b><span>' + v311Esc(it.city || it.addr || '') + '</span></button>';
    }
    s.innerHTML = h; s.hidden = false;
  }
  function v311FoodSuggestMsg(msg){
    var s = v311El('v311FoodSuggest'); if(!s) return;
    s.innerHTML = '<div class="v311fBusy">' + v311Esc(msg || '') + '</div>'; s.hidden = false;
  }
  function v311FoodSearch(){
    var shop = v311Val('v285FoodShop').trim(), city = v311Val('v285FoodCity').trim();
    if(!shop){ v311Toast(v311T('foodNeedShop')); return false; }
    var q = shop + (city && city !== shop ? (', ' + city) : '');
    var seq = ++V311_FOOD.seq;
    v311FoodSuggestMsg(v311T('foodFinding'));
    var url = 'https://nominatim.openstreetmap.org/search?format=jsonv2&addressdetails=1&limit=5&q=' + encodeURIComponent(q)
      + '&accept-language=' + encodeURIComponent(v311Lang() === 'zh' ? 'zh-CN' : v311Lang());
    if(typeof fetch !== 'function'){ v311FoodHideSug(); v311Toast(v311T('foodFindFail')); return false; }
    try{
      fetch(url, { method:'GET', headers:{ 'Accept':'application/json' } }).then(function(r){ return r ? r.json() : null; }).then(function(arr){
        if(seq !== V311_FOOD.seq) return;
        if(!arr || !arr.length){ v311FoodHideSug(); v311Toast(v311T('foodFindNone')); return; }
        var out = [];
        for(var i = 0; i < arr.length && i < 5; i++){
          var o = arr[i] || {}, ad = o.address || {};
          var nm = String(o.name || (String(o.display_name || '').split(',')[0]) || '').trim();
          var cty = String(ad.city || ad.town || ad.village || ad.municipality || ad.county || ad.state || '').trim();
          var addr = String(o.display_name || '').trim();
          out.push({ name:nm || shop, city:cty, addr:addr, lat:parseFloat(o.lat), lon:parseFloat(o.lon) });
        }
        v311FoodShowSug(out);
      }, function(){ if(seq !== V311_FOOD.seq) return; v311FoodHideSug(); v311Toast(v311T('foodFindFail')); });
      return true;
    }catch(e){ v311FoodHideSug(); v311Toast(v311T('foodFindFail')); return false; }
  }
  function v311ChooseSuggest(idx){
    var it = V311_FOOD.sugg[idx]; if(!it) return false;
    if(it.name) v311SetVal('v285FoodShop', it.name);
    if(it.city) v311SetVal('v285FoodCity', it.city);
    v311SetVal('v285FoodMap', v311GoogleMapLinkForPlace(it.name, it.city, it.lat, it.lon));
    v311FoodHideSug();
    v311Toast(v311T('foodFilled'));
    return true;
  }
  function v311FoodPasteClick(){
    if(navigator && navigator.clipboard && typeof navigator.clipboard.readText === 'function'){
      v311ClipboardRead().then(function(txt){
        var ok = v311ApplyGoogleShare(txt);
        if(!ok){ v311Toast(v311T('foodPasteHint')); var m = v311El('v285FoodMap'); if(m) try{ m.focus(); }catch(e){} }
      }, function(){ v311Toast(v311T('foodPasteHint')); var m = v311El('v285FoodMap'); if(m) try{ m.focus(); }catch(e){} });
    } else {
      v311Toast(v311T('foodPasteHint')); var m2 = v311El('v285FoodMap'); if(m2) try{ m2.focus(); }catch(e){}
    }
    return true;
  }
  function v311ApplyGoogleShare(text){
    var r = v311ParseGoogleShare(text);
    if(!r || (!r.shop && !r.city && !r.mapUrl)) return false;
    if(r.shop) v311SetVal('v285FoodShop', r.shop);
    if(r.city) v311SetVal('v285FoodCity', r.city);
    if(r.mapUrl) v311SetVal('v285FoodMap', r.mapUrl);
    v311FoodHideSug();
    v311Toast(v311T('foodPasted'));
    return true;
  }
  function v311FoodParseFromMapInput(){
    var v = v311Val('v285FoodMap').trim();
    if(!v) return;
    if(v.indexOf('http') >= 0 || v.indexOf('\n') >= 0 || v.indexOf('maps') >= 0){
      var r = v311ParseGoogleShare(v);
      if(r && (r.shop || r.city)){
        if(r.shop) v311SetVal('v285FoodShop', r.shop);
        if(r.city) v311SetVal('v285FoodCity', r.city);
        if(r.mapUrl) v311SetVal('v285FoodMap', r.mapUrl);
        v311FoodHideSug();
      }
    }
  }
  function v311StartFoodAuto(){
    try{ v311EnsureFoodAutoUI(); }catch(e){}
    var sug = v311El('v311FoodSuggest');
    if(sug && !sug.__v311wired){
      sug.__v311wired = true;
      v311On(sug, 'click', function(ev){
        var n = ev && ev.target, d = 0;
        while(n && d < 5){
          try{ if(n.getAttribute && n.getAttribute('data-v311-sug') != null){ v311ChooseSuggest(Number(n.getAttribute('data-v311-sug')) || 0); return; } }catch(e){}
          n = n.parentNode; d++;
        }
      });
    }
    var modal = v311El('v285FoodModal');
    if(modal && !modal.__v311obs && typeof MutationObserver === 'function'){
      modal.__v311obs = true;
      var mo = new MutationObserver(function(){
        try{
          if(!modal.hidden){ v311EnsureFoodAutoUI(); v311FoodPaintLabels(); }
          else v311FoodHideSug();
        }catch(e){}
      });
      mo.observe(modal, { attributes:true, attributeFilter:['hidden'] });
    }
  }

  /* ===================== 3. ⭐ 미슐랭 카드 — 무료 대표 사진 1장 (lazy + onerror SVG) ===================== */
  var V311_MICH_BUSY = false;
  function v311MichDecorate(){
    var list = v311El('v216MichList'); if(!list || V311_MICH_BUSY) return 0;
    var cards = list.querySelectorAll ? list.querySelectorAll('.v216miCard') : [];
    if(!cards || !cards.length) return 0;
    V311_MICH_BUSY = true;
    var n = 0;
    try{
      for(var i = 0; i < cards.length; i++){
        var card = cards[i];
        if(!card || (card.querySelector && card.querySelector('.v311miWrap'))) continue;
        var txt = v311Text(card);
        var ph = v311MichelinPhoto(txt);
        var wrap = document.createElement('div');
        wrap.className = 'v311miWrap';
        var img = document.createElement('img');
        img.setAttribute('loading', 'lazy');
        img.setAttribute('decoding', 'async');
        img.setAttribute('data-v311-mi-img', ph.key);
        img.alt = '';
        img.title = v311T('micCredit') + ' · ' + ph.artist + ' · ' + ph.lic;
        img.onerror = function(){
          try{ this.onerror = null; this.src = V311_SVG_PLATE; this.className = 'v311miFallback'; }catch(e){}
        };
        img.src = ph.url;
        wrap.appendChild(img);
        var cr = document.createElement('a');
        cr.className = 'v311miCredit';
        cr.textContent = v311T('micCredit');
        cr.title = ph.artist + ' · ' + ph.lic;
        try{ cr.href = ph.page; cr.target = '_blank'; cr.rel = 'noopener noreferrer'; }catch(eC){}
        cr.onclick = function(ev){ try{ ev.stopPropagation(); ev.preventDefault(); }catch(eP){} v311OpenUrl(this.href); };
        wrap.appendChild(cr);
        try{ card.insertBefore(wrap, card.firstChild); }catch(eI){ card.appendChild(wrap); }
        n++;
      }
    }catch(e){}
    V311_MICH_BUSY = false;
    return n;
  }
  function v311StartMichPhoto(){
    try{ v311MichDecorate(); }catch(e){}
    var list = v311El('v216MichList');
    if(list && typeof MutationObserver === 'function' && !list.__v311obs){
      list.__v311obs = true;
      var mo = new MutationObserver(function(){ try{ if(!V311_MICH_BUSY) v311MichDecorate(); }catch(e){} });
      mo.observe(list, { childList:true, subtree:false });
    }
    var tool = v311El('v215Tool');
    if(tool && typeof MutationObserver === 'function' && !tool.__v311obs){
      tool.__v311obs = true;
      var mo2 = new MutationObserver(function(){ try{ v311MichDecorate(); }catch(e){} });
      mo2.observe(tool, { attributes:true, attributeFilter:['hidden'] });
    }
  }

  /* ===================== 4. 🍜 주변 맛집 — 레스토랑/카페 · 4.3 · 깔끔한 검색어 ===================== */
  function v311EnsureNearbyModal(){
    if(v311El('v311NearbyModal')) return true;
    var d = document.createElement('div');
    d.id = 'v311NearbyModal'; d.className = 'p169sheet'; d.hidden = true;
    d.innerHTML = '<div class="p169sheetcard" role="dialog" aria-modal="true" aria-labelledby="v311NearbyTitle">'
      + '<div class="p169sheethead"><h3 id="v311NearbyTitle">🍜 주변 맛집</h3><button type="button" id="v311NearbyCloseTop" aria-label="✕">✕</button></div>'
      + '<p class="p168hint" id="v311NearbyHint"></p>'
      + '<button type="button" class="p169bigbtn v311nbBtn" id="v311NearbyRest" data-v311-near="restaurant"></button>'
      + '<button type="button" class="p169bigbtn v311nbBtn" id="v311NearbyCafe" data-v311-near="cafe"></button>'
      + '<p class="p168tip" id="v311NearbyNote"></p>'
      + '<div class="v311nbBar"><button type="button" id="v311NearbyCloseBtn"></button></div>'
      + '</div>';
    document.body.appendChild(d);
    v311On(v311El('v311NearbyCloseTop'), 'click', v311NearbyClose);
    v311On(v311El('v311NearbyCloseBtn'), 'click', v311NearbyClose);
    v311On(d, 'click', function(ev){ if(ev && ev.target === d) v311NearbyClose(); });
    v311On(v311El('v311NearbyRest'), 'click', function(){ v311NearbyGo('restaurant'); });
    v311On(v311El('v311NearbyCafe'), 'click', function(){ v311NearbyGo('cafe'); });
    return true;
  }
  function v311NearbyPaint(){
    var tx = v311El('v311NearbyTitle'); if(tx) tx.textContent = v311T('nearbyTitle');
    var hn = v311El('v311NearbyHint'); if(hn) hn.textContent = v311T('nearbyHint');
    var br = v311El('v311NearbyRest'); if(br) br.innerHTML = v311Esc(v311T('nearbyRest')) + ' <small>' + v311Esc(v311T('nearbyRating')) + '</small>';
    var bc = v311El('v311NearbyCafe'); if(bc) bc.innerHTML = v311Esc(v311T('nearbyCafe')) + ' <small>' + v311Esc(v311T('nearbyRating')) + '</small>';
    var bl = v311El('v311NearbyCloseBtn'); if(bl) bl.textContent = v311T('nearbyClose');
    var ct = v311El('v311NearbyCloseTop'); if(ct){ ct.textContent = '✕'; ct.setAttribute('aria-label', v311T('nearbyClose')); }
  }
  function v311NearbyOpen(){
    v311EnsureNearbyModal(); v311NearbyPaint();
    var m = v311El('v311NearbyModal'); if(!m) return false;
    var nt = v311El('v311NearbyNote'); if(nt) nt.textContent = '';
    m.hidden = false;
    try{ document.body.classList.add('placesOpen'); }catch(e){}
    return true;
  }
  function v311NearbyClose(){
    var m = v311El('v311NearbyModal'); if(m) m.hidden = true;
    try{ document.body.classList.remove('placesOpen'); }catch(e){}
    return true;
  }
  function v311NearbyGps(cb){
    try{
      if(window.jb169 && typeof window.jb169.geolocate === 'function'){
        window.jb169.geolocate(function(pos){
          if(pos && isFinite(Number(pos.lat)) && isFinite(Number(pos.lon))) cb({ lat:Number(pos.lat), lon:Number(pos.lon), city:'', src:'gps' });
          else cb({ lat:null, lon:null, city:'', src:'' });
        });
        return;
      }
    }catch(e){}
    cb({ lat:null, lon:null, city:'', src:'' });
  }
  function v311NearbyBase(cb){
    var hb = null; try{ hb = (typeof window.v291HotelBase === 'function') ? window.v291HotelBase() : null; }catch(e){ hb = null; }
    if(hb){
      var la = Number(hb.lat), lo = Number(hb.lon);
      if(hb.lat != null && hb.lon != null && isFinite(la) && isFinite(lo)) return cb({ lat:la, lon:lo, city:(hb.city || ''), src:'hotel' });
      if(hb.addr && typeof window.jbTaxiGeocode === 'function'){
        try{
          window.jbTaxiGeocode(String(hb.addr), function(g){
            if(g && isFinite(Number(g.lat)) && isFinite(Number(g.lon))) cb({ lat:Number(g.lat), lon:Number(g.lon), city:(hb.city || ''), src:'hotel' });
            else if(hb.city) cb({ lat:null, lon:null, city:hb.city, src:'hotel' });
            else v311NearbyGps(cb);
          });
          return;
        }catch(e2){}
      }
      if(hb.city) return cb({ lat:null, lon:null, city:hb.city, src:'hotel' });
    }
    v311NearbyGps(cb);
  }
  function v311NearbyGo(kind){
    var k = v311NearbyKind(kind);
    var nt = v311El('v311NearbyNote'); if(nt) nt.textContent = v311T('nearbyLocating');
    var opened = false;
    function go(base){
      if(opened) return; opened = true;
      var url = v311NearbyUrl(k, v311Lang(), base && base.lat, base && base.lon, base && base.city);
      if(nt) nt.textContent = (!base || (base.lat == null && !base.city)) ? v311T('nearbyNoLoc') : '';
      var ok = false;
      try{ ok = v311OpenUrl(url); }catch(e){ ok = false; }
      if(ok) v311NearbyClose();
      return ok;
    }
    /* 호텔 기준이 즉시 있으면 바로, 아니면 조금 늦으면 위치 확인 안내 */
    try{
      v311NearbyBase(function(base){ go(base); });
    }catch(e){ go(null); }
    return true;
  }
  function v311StartNearby(){
    try{ v311EnsureNearbyModal(); }catch(e){}
    /* placesModal 의 맛집 버튼 → 소분류 선택 시트로 교체 */
    try{
      var fbtn = v311El('placesFoodBtn');
      if(fbtn && !fbtn.__v311rep){
        fbtn.__v311rep = true;
        var c = fbtn.cloneNode(true);
        c.textContent = v311T('nearbyTitle') + ' · ' + v311T('nearbyRating');
        c.id = 'placesFoodBtn';
        fbtn.parentNode.replaceChild(c, fbtn);
        v311On(c, 'click', function(){ try{ if(typeof window.v169PlacesClose === 'function') window.v169PlacesClose(); }catch(e){} try{ var pm = v311El('placesModal'); if(pm) pm.hidden = true; }catch(e1){} v311NearbyOpen(); });
      }
      var hint = v311El('placesHint');
      if(hint && hint.textContent && hint.textContent.indexOf('4.5') >= 0) hint.textContent = hint.textContent.replace(/4\.5/g, '4.3');
      var fbtn2 = v311El('placesFoodBtn'); if(fbtn2) fbtn2.textContent = (v311T('nearbyRest') + ' / ' + v311T('nearbyCafe') + ' · ' + v311T('nearbyRating'));
    }catch(e2){}
    /* window.jb169.placesOpen('food') 도 소분류 시트로 */
    try{
      if(window.jb169 && typeof window.jb169.placesOpen === 'function' && !window.jb169.__v311wrapped){
        var orig = window.jb169.placesOpen;
        window.jb169.placesOpen = function(kind){
          var k = String(kind || '').toLowerCase();
          if(k === 'hotel') return orig.call(window.jb169, kind);
          return v311NearbyOpen();
        };
        window.jb169.__v311wrapped = true;
      }
    }catch(e3){}
  }
  try{ if(typeof window !== 'undefined') window.jb311NearbyPick = function(){ try{ return v311NearbyOpen(); }catch(e){ return false; } }; }catch(eWN){}

  /* ===================== 5. 🛍️ AI 쇼핑 — 결과 화면 유지·복원 · 배지 · 링크 ===================== */
  var V311_SHOP = { snap:null, armed:false, busy:false, liveStream:null, returnShown:0 };
  function v311ShopRawJson(d){
    if(!d) return '';
    var o = { product:String(d.product || ''), price:(d.priceNum != null ? d.priceNum : null), currency:String(d.cur || ''), text:String(d.text || '') };
    if(d.hasVerdict && d.verdict) o.verdict = String(d.verdict);
    try{ return JSON.stringify(o); }catch(e){ return ''; }
  }
  function v311ShopCloneData(d){
    if(!d) return null;
    return { product:d.product || '', priceNum:(d.priceNum != null ? d.priceNum : null), cur:d.cur || '', verdict:d.verdict || '',
             hasVerdict:!!d.hasVerdict, text:d.text || '', query:d.query || '' };
  }
  function v311ShopSnapshot(){
    try{
      var live = v311El('liveFullModal'); if(!live || live.hidden) return null;
      var card = v311El('v217LiveCard'); if(!card || card.hidden) return null;
      var st = (window.jb217 && window.jb217.live && typeof window.jb217.live.state === 'function') ? window.jb217.live.state() : null;
      if(!st || !st.mode || !st.data) return null;
      var tx = v311El('liveFullText');
      var sc = v311El('liveFullScroll');
      var snap = {
        mode: String(st.mode), linksOpen: !!st.linksOpen,
        text: tx ? String(tx.textContent || '') : '',
        textHidden: tx ? !!tx.hidden : true,
        scrollTop: sc ? (Number(sc.scrollTop) || 0) : 0,
        raw: v311ShopRawJson(st.data), data: v311ShopCloneData(st.data),
        preview: st.preview ? { state:st.preview.state, data:(st.preview.data ? { title:st.preview.data.title, thumb:st.preview.data.thumb, snippet:st.preview.data.snippet, price:st.preview.data.price, url:st.preview.data.url } : null) } : null,
        cardHtml: card.innerHTML,
        liveMode: (window.jb215 && typeof window.jb215.liveModeNow === 'function') ? String(window.jb215.liveModeNow() || '') : '',
        at: (new Date()).getTime()
      };
      return snap;
    }catch(e){ return null; }
  }
  function v311StopModuleStream(){
    try{ if(V311_SHOP.liveStream && V311_SHOP.liveStream.getTracks) V311_SHOP.liveStream.getTracks().forEach(function(t){ try{ t.stop(); }catch(e){} }); }catch(e){}
    V311_SHOP.liveStream = null;
  }
  function v311StartModuleStream(){
    try{
      if(!(navigator && navigator.mediaDevices && navigator.mediaDevices.getUserMedia)) return false;
      v311StopModuleStream();
      var p = navigator.mediaDevices.getUserMedia({ video:{ facingMode:{ ideal:'environment' } }, audio:false });
      Promise.resolve(p).then(function(stream){
        V311_SHOP.liveStream = stream;
        var fv = v311El('liveFullVideo');
        if(fv){ try{ fv.srcObject = stream; if(fv.play) fv.play().catch(function(){}); }catch(e){} }
      }, function(){});
      return true;
    }catch(e){ return false; }
  }
  function v311ShopOpenLink(url, title){
    var u = String(url || '').trim(); if(!u) return false;
    var snap = v311ShopSnapshot();
    if(snap){ V311_SHOP.snap = snap; V311_SHOP.armed = true; V311_SHOP.returnShown = 0; }
    try{ if(typeof window.jbAffConvertShoppingUrl === 'function'){ var cu = window.jbAffConvertShoppingUrl(u, { source:'live_open', title:String(title || ''), shopping:true }); if(typeof cu === 'string' && cu) u = cu; } }catch(e0){}
    var inApp = false;
    try{
      var br = window.AndroidBridge || null;
      var lang = (function(){ try{ var c = String((typeof uiLang !== 'undefined' && uiLang) || 'ko').toLowerCase(); if(c.indexOf('zh') === 0) return 'zh-CN'; return c; }catch(e){ return 'ko'; } })();
      if(br && typeof br.openShopBrowser === 'function'){ if(br.openShopBrowser(u, String(title || ''), lang)) inApp = true; }
      if(!inApp && window.AndroidNative && typeof window.AndroidNative.openInAppBrowser === 'function'){ if(window.AndroidNative.openInAppBrowser(u, String(title || ''))) inApp = true; }
    }catch(e1){}
    if(!inApp){
      try{ if(window.open){ window.open(u, '_blank'); inApp = true; } }catch(e2){}
      if(!inApp){ try{ location.href = u; inApp = true; }catch(e3){} }
      v311Toast(v311T('shopReturnHint'));
    }
    return inApp;
  }
  function v311ShopRestore(force){
    if(!V311_SHOP.snap) return false;
    if(!force && !V311_SHOP.armed) return false;
    var snap = V311_SHOP.snap;
    V311_SHOP.armed = false; V311_SHOP.snap = null;
    var live = v311El('liveFullModal'); if(!live) return false;
    var card = v311El('v217LiveCard');
    /* 아직 화면이 그대로면(인앱 대화상자처럼 앱이 안 멈춘 경우) 손대지 않는다 */
    if(!live.hidden && card && !card.hidden && card.innerHTML === snap.cardHtml){
      v311ShopPolishCard();
      return true;
    }
    try{ window.__jb215LiveMode = snap.mode; }catch(e0){}
    live.hidden = false;
    try{ document.body.classList.add('liveFullOpen'); }catch(e1){}
    var tx = v311El('liveFullText'), hint = v311El('liveFullHint');
    if(tx){ tx.textContent = snap.text; tx.hidden = !snap.text; }
    if(hint) hint.hidden = !!snap.text;
    var ring = v311El('liveFullRing'); if(ring) ring.hidden = true;
    /* 카드 상태 복원: liveTake 로 내부 상태까지 되살린다 */
    var restored = false;
    try{
      if(window.jb217 && typeof window.jb217.liveTake === 'function' && snap.raw){
        var lt = window.jb217.liveTake(snap.raw, snap.text || '');
        if(lt && snap.text) { if(tx){ tx.textContent = snap.text; tx.hidden = false; } if(hint) hint.hidden = true; }
        restored = true;
      }
    }catch(e2){ restored = false; }
    if(restored){
      try{
        var st = window.jb217 && window.jb217.live && window.jb217.live.state ? window.jb217.live.state() : null;
        if(st){
          st.linksOpen = snap.linksOpen;
          if(snap.preview && snap.preview.state === 'ok') st.preview = snap.preview;
          else if(snap.preview && snap.preview.state === 'loading') st.preview = null;
        }
        if(window.jb217 && typeof window.jb217.liveCardPaint === 'function') window.jb217.liveCardPaint();
      }catch(e3){}
    } else if(card){
      try{ card.innerHTML = snap.cardHtml; card.hidden = false; }catch(e4){}
    }
    v311ShopPolishCard();
    var sc = v311El('liveFullScroll'); if(sc){ try{ sc.scrollTop = snap.scrollTop || 0; }catch(e5){} }
    v311StartModuleStream();
    var now = (new Date()).getTime();
    if(now - (V311_SHOP.returnShown || 0) > 800){ V311_SHOP.returnShown = now; v311Toast(v311T('shopReturned')); }
    return true;
  }
  try{ if(typeof window !== 'undefined') window.jb311AfterLinkReturn = function(){ try{ return v311ShopRestore(true); }catch(e){ return false; } }; }catch(eWR){}

  function v311ShopBuildLinksEl(q){
    var el = document.createElement('div'); el.className = 'v217links'; el.id = 'v217Links';
    var head = '현지 최저가 검색';
    try{ if(window.jb215 && typeof window.jb215.t === 'function'){ var h0 = window.jb215.t('liveBuyLinksH'); if(h0) head = h0; } }catch(e0){}
    var ph = document.createElement('p'); ph.className = 'v217sub'; ph.style.margin = '0 0 4px'; ph.textContent = head;
    el.appendChild(ph);
    var lks = [];
    try{ if(window.jb217 && typeof window.jb217.mallLinks === 'function') lks = window.jb217.mallLinks(q) || []; }catch(e1){ lks = []; }
    for(var i = 0; i < lks.length; i++){
      var b = document.createElement('button'); b.type = 'button'; b.className = 'v217mall';
      b.setAttribute('data-v217-act', 'url'); b.setAttribute('data-v217-url', lks[i].url || lks[i].u || '');
      var nm = lks[i].name || lks[i].n || '';
      var s1 = document.createElement('span');
      /* v366: 몰 아이콘 이모지 → 브랜드 배지(18px 인라인 SVG · 아마존 a+미소 화살표 등) */
      try{ if(window.jb366Aff && typeof window.jb366Aff.mallBadge === 'function') s1.innerHTML = window.jb366Aff.mallBadge(nm); }catch(eB){}
      s1.appendChild(document.createTextNode(nm));
      var s2 = document.createElement('span'); s2.style.marginLeft = 'auto'; s2.style.fontSize = '11px'; s2.textContent = '↗';
      b.appendChild(s1); b.appendChild(s2);
      el.appendChild(b);
    }
    return el;
  }
  function v311ShopPolishCard(){
    if(V311_SHOP.busy) return false;
    var card = v311El('v217LiveCard');
    if(!card || card.hidden || !card.querySelector) return false;
    V311_SHOP.busy = true;
    try{
      var res = card.querySelector('.v217res');
      if(!res) return false;
      /* 5-2) 가격표를 못 읽었으면 🟡 보통 수준 대신 ⚪ 가격 미확인 */
      var hasPrice = !!res.querySelector('.v217price') || !!res.querySelector('.v217conv');
      var badge = res.querySelector('.v217badge');
      if(badge && !hasPrice){
        if(badge.className !== 'v217badge v311badgeUnknown' || badge.textContent !== v311T('priceUnknown')){
          badge.className = 'v217badge v311badgeUnknown';
          badge.textContent = v311T('priceUnknown');
        }
      } else if(badge && hasPrice){
        if(badge.className.indexOf('v311badgeUnknown') >= 0){ try{ window.jb217.liveCardPaint(); }catch(eRp){} }
      }
      /* 5-4) 쇼핑 모드 — 아래 네이버 쇼핑/쿠팡 버튼이 항상 보이게 */
      var prodEl = res.querySelector('.v217prod');
      var prod = prodEl ? String(prodEl.textContent || '').trim() : '';
      var st = (window.jb217 && window.jb217.live && typeof window.jb217.live.state === 'function') ? window.jb217.live.state() : null;
      var q = prod;
      if(st && st.data && st.data.query) q = String(st.data.query).trim() || q;
      var isShop = false;
      try{ isShop = (st && st.mode === 'shop') || (res.querySelector('#v217LensBtn') != null); }catch(eS0){}
      if(isShop && q){
        var btn = res.querySelector('.v217linkbtn');
        if(!btn){
          var row = document.createElement('div'); row.className = 'v217vrow';
          btn = document.createElement('button'); btn.type = 'button'; btn.className = 'v217linkbtn';
          btn.setAttribute('data-v217-act', 'links'); btn.setAttribute('aria-expanded', 'true');
          row.appendChild(btn);
          var lens = res.querySelector('#v217LensBtn');
          var pv = res.querySelector('#v217LivePreview');
          if(lens) res.insertBefore(row, lens);
          else if(pv) res.insertBefore(row, pv);
          else res.appendChild(row);
        }
        var links = res.querySelector('#v217Links');
        if(!links){
          links = v311ShopBuildLinksEl(q);
          var prow = btn.parentNode;
          if(prow && prow.parentNode) prow.parentNode.insertBefore(links, prow.nextSibling);
          else res.appendChild(links);
        }
        links.hidden = false;
        if(btn.textContent !== v311T('liveLinkOpen')) btn.textContent = v311T('liveLinkOpen');
        btn.setAttribute('aria-expanded', 'true');
        try{ if(st) st.linksOpen = true; }catch(eS1){}
      }
    }catch(e){}
    V311_SHOP.busy = false;
    return true;
  }
  function v311ShopClickCapture(ev){
    var n = ev && ev.target, d = 0, btn = null;
    while(n && d < 12){
      try{ if(n.getAttribute){ var a = n.getAttribute('data-v217-act'); if(a){ btn = n; break; } } }catch(e0){}
      n = n.parentNode; d++;
    }
    if(!btn) return;
    /* #v217LiveCard 안의 클릭만 */
    var inCard = false, p = btn;
    for(var i = 0; i < 12 && p; i++){ if(p.id === 'v217LiveCard'){ inCard = true; break; } p = p.parentNode; }
    if(!inCard) return;
    var act = String(btn.getAttribute('data-v217-act') || '');
    if(act === 'links'){
      try{ ev.preventDefault(); ev.stopPropagation(); if(ev.stopImmediatePropagation) ev.stopImmediatePropagation(); }catch(e1){}
      var card = v311El('v217LiveCard');
      var res = card ? card.querySelector('.v217res') : null;
      var links = res ? res.querySelector('#v217Links') : null;
      var show = !(links && !links.hidden);
      if(show){
        if(!links && res){
          var prod = res.querySelector('.v217prod') ? String(res.querySelector('.v217prod').textContent || '').trim() : '';
          var st = (window.jb217 && window.jb217.live && window.jb217.live.state) ? window.jb217.live.state() : null;
          var q = (st && st.data && st.data.query) ? st.data.query : prod;
          if(q){ links = v311ShopBuildLinksEl(q); var row = btn.parentNode; row.parentNode.insertBefore(links, row.nextSibling); }
        }
        if(links) links.hidden = false;
      } else if(links){ links.hidden = true; }
      btn.setAttribute('aria-expanded', show ? 'true' : 'false');
      try{ var st2 = window.jb217.live.state(); if(st2) st2.linksOpen = show; }catch(e2){}
      return;
    }
    if(act === 'url' || act === 'pvopen'){
      try{ ev.preventDefault(); ev.stopPropagation(); if(ev.stopImmediatePropagation) ev.stopImmediatePropagation(); }catch(e3){}
      var u = String(btn.getAttribute('data-v217-url') || '');
      var st3 = (window.jb217 && window.jb217.live && window.jb217.live.state) ? window.jb217.live.state() : null;
      var ttl = (st3 && st3.data && st3.data.product) ? st3.data.product : '🛍️';
      v311ShopOpenLink(u, ttl);
      return;
    }
  }
  function v311StartShop(){
    try{ if(window.jb215 && window.jb215.i18n){ window.jb215.i18n.liveLinkOpen = { ko:V311_T.liveLinkOpen.ko, en:V311_T.liveLinkOpen.en, ja:V311_T.liveLinkOpen.ja, zh:V311_T.liveLinkOpen.zh, th:V311_T.liveLinkOpen.th, vi:V311_T.liveLinkOpen.vi, es:V311_T.liveLinkOpen.es }; } }catch(e0){}
    try{
      if(typeof document !== 'undefined' && document.addEventListener){
        document.addEventListener('click', v311ShopClickCapture, true);
        document.addEventListener('visibilitychange', function(){
          try{
            if(!document.hidden) setTimeout(function(){ try{ v311ShopRestore(false); }catch(e){} }, 160);
          }catch(e){}
        });
      }
      v311On(window, 'focus', function(){ setTimeout(function(){ try{ v311ShopRestore(false); }catch(e){} }, 200); });
      v311On(window, 'pageshow', function(){ setTimeout(function(){ try{ v311ShopRestore(false); }catch(e){} }, 200); });
    }catch(e1){}
    var card = v311El('v217LiveCard');
    if(card && typeof MutationObserver === 'function' && !card.__v311obs){
      card.__v311obs = true;
      var liveCardTmr = 0;
      var mo = new MutationObserver(function(){
        if(typeof v313Hidden === 'function' && v313Hidden('v311LiveCard')) return;
        if(liveCardTmr) clearTimeout(liveCardTmr);
        liveCardTmr = setTimeout(function(){ liveCardTmr = 0; try{ if(!V311_SHOP.busy) v311ShopPolishCard(); }catch(e){} }, 80);
      });
      mo.observe(card, { childList:true, subtree:true });
    }
    /* 라이브 끄기/새 라이브 시작 → 스냅샷 정리 + 모듈 카메라 스트림 정지 */
    try{
      document.addEventListener('click', function(ev){
        var n = ev && ev.target, d = 0;
        while(n && d < 6){
          try{ if(n.id === 'liveFullCloseBtn' || n.id === 'aiLiveBtn'){ V311_SHOP.snap = null; V311_SHOP.armed = false; v311StopModuleStream(); break; } }catch(e){} n = n.parentNode; d++;
        }
      }, true);
    }catch(e2){}
    try{
      var live = v311El('liveFullModal');
      if(live && typeof MutationObserver === 'function' && !live.__v311obs){
        live.__v311obs = true;
        var mo2 = new MutationObserver(function(){ try{ if(live.hidden && !V311_SHOP.armed) v311StopModuleStream(); }catch(e){} });
        mo2.observe(live, { attributes:true, attributeFilter:['hidden'] });
      }
    }catch(e3){}
    try{ v311ShopPolishCard(); }catch(e4){}
  }

  /* ===================== 6. 번역기 하단 바로가기 — 🚕 고정 + 2칸 커스텀 ===================== */
  var V311_DOCK_KEY = 'jb311_dock_v1';
  var V311_DOCK_OLD_KEY = 'jb287_quick_row_v1';
  var V311_DOCK_META = {
    /* v380: 고정 2칸(번역 · AI 대화) + 커스텀 기본값(AI 렌즈 · 택시) */
    photoTr:{ico:'📷', k:'v383DockPhoto'}, translate:{ico:'🌐', k:'v380DockTr'}, aiChat:{ico:'💬', k:'v380DockChat'}, lens:{ico:'🔍', k:'v380DockLens'}, taxi:{ico:'🚕', k:'dockTaxi'},
    alltools:{ico:'🧰', k:'v240AllTools'}, airport:{ico:'🛫', k:'q_airport'}, prep:{ico:'🧳', k:'v273PrepLab'},
    live:{ico:'🎥', k:'v234Live'}, diary:{ico:'📸', k:'v265DiaryLab'}, call:{ico:'🗣️', k:'v265CallLab'},
    viewer:{ico:'🪪', k:'v180ViewLab'}, transit:{ico:'🚇', k:'v210Transit'}, fx:{ico:'💱', k:'q_fx'},
    sos:{ico:'🆘', k:'v234Sos'}, nearby:{ico:'🍽️', k:'q_restNearby'}, michelin:{ico:'⭐', k:'q_michelin'},
    /* v328: 🌏 커뮤니티 퀵앱 — ＋ 목록에 넣고 누르면 커뮤니티 패널을 연다 (v328 모듈) */
    cShare:{ico:'📔', k:'v276Book'}, cBoard:{ico:'🗣️', k:'v276Board'}, cQa:{ico:'💬', k:'v276Qa'}, cMeet:{ico:'🤝', k:'v276Meet'},
    cBest:{ico:'🏆', k:'v276Best'}, cDeals:{ico:'🎁', k:'v276Deals'}, cFood:{ico:'🍽️', k:'v285FoodTitle'}
  };
  var V311_DOCK_ITEM_ORDER = ['lens', 'taxi', 'fx', 'sos', 'airport', 'prep', 'alltools', 'transit', 'diary', 'call', 'viewer', 'live', 'nearby', 'michelin', 'cShare', 'cBoard', 'cQa', 'cMeet', 'cBest', 'cDeals', 'cFood'];
  var V311_DOCK_BUSY = false;
  function v311DockLabel(id){
    if(id === 'photoTr') return v311T('v383DockPhoto');
    if(id === 'translate') return v311T('v380DockTr');
    if(id === 'aiChat') return v311T('v380DockChat');
    if(id === 'lens') return v311T('v380DockLens');
    if(id === 'taxi') return v311T('dockTaxi');
    var m = V311_DOCK_META[id]; if(!m) return id;
    var t = '';
    try{ if(window.jb215 && typeof window.jb215.t === 'function') t = window.jb215.t(m.k); }catch(e){}
    if(t && t !== m.k) return String(t);
    var fb = { alltools:{ko:'전체 도구',en:'All tools',ja:'全ツール',zh:'全部工具',th:'เครื่องมือทั้งหมด',vi:'Tất cả công cụ',es:'Todas las herramientas', ru:'Все инструменты'},
      airport:{ko:'공항 혼잡도',en:'Airport congestion',ja:'空港混雑度',zh:'机场拥挤度',th:'ความแออัดสนามบิน',vi:'Độ đông sân bay',es:'Congestión aeropuerto', ru:'Перегруженность аэропорта'},
      prep:{ko:'출국준비서류',en:'Departure docs',ja:'出国準備書類',zh:'出境文件',th:'เอกสารก่อนออก',vi:'Giấy tờ xuất cảnh',es:'Docs de salida', ru:'Документы для выезда'},
      live:{ko:'라이브',en:'Live',ja:'ライブ',zh:'实时',th:'ไลฟ์',vi:'Trực tiếp',es:'En vivo', ru:'Жить'},
      diary:{ko:'여행 일기',en:'Trip diary',ja:'旅日記',zh:'旅行日记',th:'ไดอารี่ทริป',vi:'Nhật ký du lịch',es:'Diario de viaje', ru:'Дневник поездки'},
      call:{ko:'AI 통화',en:'AI call',ja:'AI通話',zh:'AI通话',th:'โทร AI',vi:'Gọi AI',es:'Llamada IA', ru:'AI-вызов'},
      viewer:{ko:'입국심사 보기',en:'Arrival docs',ja:'入国審査',zh:'入境审查',th:'เอกสารเข้าเมือง',vi:'Giấy nhập cảnh',es:'Docs de entrada', ru:'Документы о прибытии'},
      transit:{ko:'대중교통',en:'Transit',ja:'公共交通',zh:'公共交通',th:'ขนส่งสาธารณะ',vi:'Giao thông công cộng',es:'Transporte', ru:'Транзит'},
      fx:{ko:'환율',en:'Currency',ja:'為替',zh:'汇率',th:'อัตราแลกเปลี่ยน',vi:'Tỷ giá',es:'Divisa', ru:'Валюта'},
      sos:{ko:'SOS',en:'SOS',ja:'SOS',zh:'SOS',th:'SOS',vi:'SOS',es:'SOS', ru:'SOS'},
      nearby:{ko:'주변 맛집',en:'Nearby food',ja:'近くのグルメ',zh:'附近美食',th:'ร้านอร่อยใกล้ๆ',vi:'Quán gần đây',es:'Comida cercana', ru:'Еда поблизости'},
      michelin:{ko:'미슐랭 가이드',en:'Michelin Guide',ja:'ミシュランガイド',zh:'米其林指南',th:'Michelin Guide',vi:'Michelin Guide',es:'Guía Michelin', ru:'Гид Мишлен'},
      cShare:{ko:'일기·코스 공유',en:'Diary & course share',ja:'日記・コース共有',zh:'日记·路线分享',th:'แชร์ไดอารี่·เส้นทาง',vi:'Chia sẻ nhật ký·lộ trình',es:'Diario·rutas', ru:'Дневник и обмен курсами'},
      cBoard:{ko:'자유게시판',en:'Free board',ja:'自由掲示板',zh:'自由讨论区',th:'กระดานพูดคุยเสรี',vi:'Bảng tự do',es:'Tablón libre', ru:'Бесплатная доска'},
      cQa:{ko:'현지 Q&A',en:'Local Q&A',ja:'現地Q&A',zh:'当地问答',th:'ถาม-ตอบในพื้นที่',vi:'Hỏi đáp địa phương',es:'Preguntas locales', ru:'Местные вопросы и ответы'},
      cMeet:{ko:'동행·번개',en:'Meetups',ja:'同行・出会い',zh:'同行·约伴',th:'เดินทางด้วยกัน',vi:'Đồng hành',es:'Compañeros', ru:'Встречи'},
      cBest:{ko:'베스트 여행기',en:'Best trip logs',ja:'ベスト旅行記',zh:'精选游记',th:'บันทึกทริปยอดนิยม',vi:'Nhật ký hay nhất',es:'Mejores diarios', ru:'Лучшие журналы поездок'},
      cDeals:{ko:'제휴 특가',en:'Partner deals',ja:'提携お得情報',zh:'合作优惠',th:'ดีลพาร์ตเนอร์',vi:'Ưu đãi đối tác',es:'Ofertas aliadas', ru:'Партнерские предложения'},
      cFood:{ko:'맛집 후기',en:'Food reviews',ja:'グルメ口コミ',zh:'美食评价',th:'รีวิวร้านอร่อย',vi:'Đánh giá quán ngon',es:'Reseñas de comida', ru:'Обзоры еды'} };
    var row = fb[id] || {}; return row[v311Lang()] || row.en || row.ko || id;
  }
  function v311DockSave(arr){ try{ localStorage.setItem(V311_DOCK_KEY, JSON.stringify(arr || [])); localStorage.setItem('jb383_dock_mig_v1', '1'); }catch(e){} }
  function v311DockLoad(){
    try{
      var raw = localStorage.getItem(V311_DOCK_KEY);
      if(raw != null){
        var a = JSON.parse(raw);
        /* v380: 예전 기본값(['alltools','airport'] — v311 가 처음 실행 때 자동 저장)은 새 기본값(AI 렌즈 · 택시)으로 한 번만 옮긴다.
           사용자가 직접 바꿔 저장해 둔 값은 그대로 유지한다. */
        try{
          if(Object.prototype.toString.call(a) === '[object Array]' && a.length === 2 && String(a[0]) === 'alltools' && String(a[1]) === 'airport' && localStorage.getItem('jb380_dock_mig_v1') !== '1'){
            localStorage.setItem('jb380_dock_mig_v1', '1');
            localStorage.setItem('jb383_dock_mig_v1', '1');
            var nd = V311_DOCK_DEF.slice(); v311DockSave(nd); return nd;
          }
        }catch(eMig){}
        /* v383: v380 기본값(['lens','taxi'])만 새 5칸 기본값(['lens','taxi','alltools'])으로 한 번만 옮긴다. 직접 바꾼 값은 그대로 둔다. */
        try{
          if(Object.prototype.toString.call(a) === '[object Array]' && a.length === 2 && String(a[0]) === 'lens' && String(a[1]) === 'taxi' && localStorage.getItem('jb383_dock_mig_v1') !== '1'){
            localStorage.setItem('jb383_dock_mig_v1', '1');
            var nd3 = V311_DOCK_DEF.slice(); v311DockSave(nd3); return nd3;
          }
        }catch(eMig3){}
        return v311DockNormalize(a, true);
      }
    }catch(e){}
    var old = null, hadOld = false;
    try{ var r2 = localStorage.getItem(V311_DOCK_OLD_KEY); if(r2 != null){ hadOld = true; old = JSON.parse(r2); } }catch(e2){}
    var mig = v311DockNormalize(old, hadOld);
    v311DockSave(mig);
    return mig;
  }
  function v311DockSig(arr){ return (arr || []).join(','); }
  function v311DockRender(){
    var row = v311El('v269QuickRow'); if(!row) return false;
    var arr = v311DockLoad();
    var sig = 'v383|' + v311DockSig(arr);
    var cur = row.getAttribute ? row.getAttribute('data-v311-sig') : '';
    if(cur === sig && row.querySelector && row.querySelector('.v311dockFixed')) return true;
    V311_DOCK_BUSY = true;
    try{
      var h = '';
      /* v383 5칸: [사진 번역] [AI 대화] [커스텀 1] [커스텀 2] [커스텀 3] — 텍스트 라벨 없이 아이콘만 · 커스텀이 3칸보다 적을 때만 빈 ＋ 슬롯 */
      for(var f = 0; f < V311_DOCK_FIXED.length; f++){
        var fid = V311_DOCK_FIXED[f], fm = V311_DOCK_META[fid] || { ico:'' };
        var flab = v311DockLabel(fid);
        h += '<button type="button" class="v269qbtn v311dockFixed" data-v269-run="' + v311Esc(fid) + '" data-v311-fixed="1" data-v380-fixed="' + v311Esc(fid) + '" aria-label="' + v311Esc(flab) + '" title="' + v311Esc(flab) + '"><span class="v269qico v273i-' + v311Esc(fid) + '" aria-hidden="true" data-v374-tile="1">' + fm.ico + '</span></button>';
      }
      for(var i = 0; i < arr.length; i++){
        var id = arr[i], m = V311_DOCK_META[id]; if(!m) continue;
        var lab = v311DockLabel(id);
        h += '<button type="button" class="v269qbtn" data-v269-run="' + v311Esc(id) + '" data-v311-custom="1" aria-label="' + v311Esc(lab) + '" title="' + v311Esc(lab) + '"><span class="v269qico v273i-' + v311Esc(id) + '" aria-hidden="true" data-v374-tile="1">' + m.ico + '</span></button>';
      }
      /* 커스텀이 3칸보다 적으면 남은 자리에 점선/반투명 빈 ＋ 슬롯 — 누르면 기능 추가·교체 선택기
         꽉 찼을 때는 ＋ 대신 아무 칸이나 꾹 누르면(v383) 편집 선택기가 열린다 */
      if(arr.length < V311_DOCK_MAX){
        var la = v311T('dockPickTitle');
        h += '<button type="button" class="v269qbtn" id="v269AddBtn" aria-label="' + v311Esc(la) + '" title="' + v311Esc(la) + '"><span class="v269qico v273i-add" id="v380DockPlus" aria-hidden="true" data-v374-tile="1">＋</span></button>';
      }
      row.innerHTML = h;
      try{ row.setAttribute('data-v311-sig', sig); }catch(eS){}
      try{ if(typeof v311DecorateDock === 'function') v311DecorateDock(); }catch(eD){}
    }catch(e){}
    V311_DOCK_BUSY = false;
    return true;
  }
  /* v380: 도크 아이콘 — 번역(translate) · AI 대화(꿀벌 캐릭터 PNG + 말풍선) · AI 렌즈(lens) · ＋(점선 슬롯) */
  function v311DecorateDock(){
    var row = v311El('v269QuickRow'); if(!row || !row.querySelector) return false;
    var icons = window.jb372Icons;
    function tileSvg(g){ try{ return icons && typeof icons.svg === 'function' ? icons.svg(g) : ''; }catch(e){ return ''; } }
    var tr = row.querySelector('[data-v269-run="photoTr"] .v269qico');
    if(tr && tr.getAttribute('data-v380-ico') !== 'cam'){
      var s1 = tileSvg('camera');
      if(s1){ tr.innerHTML = '<span class="v372tile">' + s1 + '</span>'; tr.setAttribute('data-v380-ico', 'cam'); }
    }
    var ch = row.querySelector('[data-v269-run="aiChat"] .v269qico');
    if(ch && ch.getAttribute('data-v380-ico') !== 'bee'){
      ch.innerHTML = '<span class="v372tile v380tileBee"><img class="v380beeImg" src="ai-chat-bee.png" alt="" draggable="false"></span>';
      ch.setAttribute('data-v380-ico', 'bee');
    }
    /* 커스텀 칸(기본 AI 렌즈 · 택시, 사용자가 바꾼 기능까지) — v372 아이콘 세트로 통일 */
    var cust = row.querySelectorAll('.v269qbtn[data-v311-custom] .v269qico');
    for(var ci = 0; ci < cust.length; ci++){
      var cq = cust[ci], cbtn = cq.parentNode;
      var cid = cbtn && cbtn.getAttribute ? String(cbtn.getAttribute('data-v269-run') || '') : '';
      if(cid === 'aiChat' || cid === 'photoTr' || cid === 'translate') continue;
      if(cq.getAttribute('data-v380-ico') === '1') continue;
      var s3 = tileSvg(cid === 'lens' ? 'lens' : cid);
      if(s3){ cq.innerHTML = '<span class="v372tile">' + s3 + '</span>'; cq.setAttribute('data-v380-ico', '1'); }
    }
    var pl = row.querySelector('#v380DockPlus');
    if(pl && pl.getAttribute('data-v380-ico') !== 'plus'){ pl.textContent = '＋'; pl.setAttribute('data-v380-ico', 'plus'); }
    return true;
  }
  function v311DockPickerPaint(){
    var grid = v311El('v269PickerGrid'); if(!grid) return false;
    var arr = v311DockLoad();
    var h = '';
    for(var fx = 0; fx < V311_DOCK_FIXED.length; fx++){
      var fid2 = V311_DOCK_FIXED[fx], fm2 = V311_DOCK_META[fid2] || { ico:'' };
      h += '<button type="button" class="v269ptile v311fixedTile" data-v311-fixedtile="' + v311Esc(fid2) + '" aria-disabled="true"><span class="v269qico v273i-' + v311Esc(fid2) + '" aria-hidden="true">' + fm2.ico + '</span><span class="v269qtilelab">' + v311Esc(v311DockLabel(fid2)) + ' (고정)</span></button>';
    }
    for(var i = 0; i < V311_DOCK_ITEM_ORDER.length; i++){
      var id = V311_DOCK_ITEM_ORDER[i], m = V311_DOCK_META[id]; if(!m) continue;
      var on = arr.indexOf(id) >= 0, full = !on && arr.length >= V311_DOCK_MAX;
      h += '<button type="button" class="v269ptile' + (on ? ' on' : '') + (full ? ' dis' : '') + '" data-v311-dockpick="' + id + '" aria-pressed="' + (on ? 'true' : 'false') + '"><span class="v269qico v273i-' + id + '" aria-hidden="true">' + m.ico + '</span><span class="v269qtilelab">' + v311Esc(v311DockLabel(id)) + '</span></button>';
    }
    grid.innerHTML = h;
    return true;
  }
  function v311DockPickerOpen(){
    var m = v311El('v269Picker'); if(!m) return false;
    var t = v311El('v269PickerTitle'); if(t) t.textContent = v311T('dockPickTitle');
    var hint = v311El('v269PickerHint'); if(hint){ hint.textContent = v311T('dockPickHint'); hint.hidden = false; }
    v311DockPickerPaint(); m.hidden = false;
    return true;
  }
  function v311DockToggle(id){
    if(V311_DOCK_FIXED.indexOf(id) >= 0) return false;
    if(!v311DockValid(id)) return false;
    var arr = v311DockLoad(), i = arr.indexOf(id);
    if(i >= 0){ arr.splice(i, 1); v311DockSave(arr); v311DockRender(); v311DockPickerPaint(); v311Toast(v311T('dockRemoved')); return true; }
    /* v380: 2칸이 꽉 찼으면 ＋ 칸 바로 왼쪽(마지막 칸)을 새 기능으로 바로 교체 */
    if(arr.length >= V311_DOCK_MAX){ arr[arr.length - 1] = id; v311DockSave(arr); v311DockRender(); v311DockPickerPaint(); v311Toast(v311T('dockReplaced')); return true; }
    arr.push(id); v311DockSave(arr); v311DockRender(); v311DockPickerPaint(); return true;
  }
  function v311DockRemove(id){
    if(V311_DOCK_FIXED.indexOf(id) >= 0) return false;
    var arr = v311DockLoad(), i = arr.indexOf(id);
    if(i < 0) return false;
    arr.splice(i, 1); v311DockSave(arr); v311DockRender(); v311DockPickerPaint();
    v311Toast(v311T('dockRemoved'));
    return true;
  }
  function v311StartDock(){
    v311DockRender();
    var row = v311El('v269QuickRow');
    if(row && typeof MutationObserver === 'function' && !row.__v311obs){
      row.__v311obs = true;
      var mo = new MutationObserver(function(){ try{ if(!V311_DOCK_BUSY) v311DockRender(); }catch(e){} });
      mo.observe(row, { childList:true });
    }
    if(typeof document !== 'undefined' && document.addEventListener && !window.__v311dockclick){
      window.__v311dockclick = true;
      var V311_DOCK_SUPPRESS_UNTIL = 0;
      /* 캡처: ＋버튼 → 우리 피커 · 택시/커스텀 pointerdown → 내부 드래그 차단 + 우리 드래그 */
      document.addEventListener('click', function(ev){
        var n = ev && ev.target, d = 0, addBtn = null, rowEl = null;
        while(n && d < 8){
          try{ if(n.id === 'v269AddBtn') addBtn = n; if(n.id === 'v269QuickRow'){ rowEl = n; break; } }catch(e){} n = n.parentNode; d++;
        }
        if(!rowEl) return;
        if(addBtn){
          try{ ev.preventDefault(); ev.stopPropagation(); if(ev.stopImmediatePropagation) ev.stopImmediatePropagation(); }catch(e1){}
          v311DockPickerOpen(); return;
        }
        var now = (new Date()).getTime();
        if(now < V311_DOCK_SUPPRESS_UNTIL){
          try{ ev.preventDefault(); ev.stopPropagation(); if(ev.stopImmediatePropagation) ev.stopImmediatePropagation(); }catch(e2){}
          return;
        }
      }, true);
      var dockDrag = null;
      document.addEventListener('pointerdown', function(ev){
        if(ev && ev.button != null && ev.button !== 0) return;
        var n = ev && ev.target, d = 0, btn = null, rowEl = null;
        while(n && d < 8){
          try{ if(n.id === 'v269QuickRow'){ rowEl = n; break; } if(n.getAttribute && n.getAttribute('data-v269-run') != null && n.className && String(n.className).indexOf('v269qbtn') >= 0) btn = n; }catch(e){}
          n = n.parentNode; d++;
        }
        if(!rowEl || !btn) return;
        try{ ev.stopPropagation(); }catch(e1){}
        var id = String(btn.getAttribute('data-v269-run') || '');
        var isFixed = !!btn.getAttribute('data-v311-fixed');
        if(isFixed){
          dockDrag = { fixed:true, id:id, x:Number(ev.clientX) || 0, y:Number(ev.clientY) || 0, t:null, armed:false, moved:false, el:btn };
          try{ dockDrag.t = setTimeout(function(){ if(!dockDrag || !dockDrag.fixed) return; dockDrag.armed = true; try{ if(window.v234Haptic) window.v234Haptic(12); }catch(eH3){} }, 420); }catch(e2){}
          return;
        }
        dockDrag = { id:id, el:btn, x:Number(ev.clientX) || 0, y:Number(ev.clientY) || 0, t:null, armed:false, moved:false };
        try{ dockDrag.t = setTimeout(function(){ if(!dockDrag) return; dockDrag.armed = true; try{ btn.classList.add('v269arm'); }catch(e3){} try{ if(window.v234Haptic) window.v234Haptic(12); }catch(e4){} }, 380); }catch(e5){}
      }, true);
      window.addEventListener('pointermove', function(ev){
        if(!dockDrag) return;
        var dx = (Number(ev.clientX) || 0) - dockDrag.x, dy = (Number(ev.clientY) || 0) - dockDrag.y;
        if(!dockDrag.armed){ if(Math.abs(dx) + Math.abs(dy) > 14){ try{ clearTimeout(dockDrag.t); }catch(e){} dockDrag = null; } return; }
        dockDrag.moved = true;
        if(!dockDrag.fixed){ try{ dockDrag.el.classList.add('v269dragging'); dockDrag.el.style.transform = 'translate(' + dx + 'px,' + dy + 'px) scale(.94)'; dockDrag.el.style.opacity = '0.8'; }catch(e){} }
      });
      function dockEnd(ev){
        if(!dockDrag) return;
        try{ clearTimeout(dockDrag.t); }catch(e){}
        var d0 = dockDrag; dockDrag = null;
        try{ d0.el.classList.remove('v269arm'); d0.el.classList.remove('v269dragging'); d0.el.style.transform = ''; d0.el.style.opacity = ''; }catch(e2){}
        /* v383: 꾹 눌렀다가 끌지 않고 떼면 편집(바로가기 고르기) 창을 연다 — 꽉 차서 ＋ 가 없어도 언제든 편집 */
        if(d0.armed && !d0.moved){
          V311_DOCK_SUPPRESS_UNTIL = (new Date()).getTime() + 420;
          try{ window.__v311DockSuppressUntil = V311_DOCK_SUPPRESS_UNTIL; }catch(eX0){}
          try{ if(window.v234Haptic) window.v234Haptic(10); }catch(eH4){}
          v311DockPickerOpen();
          return;
        }
        if(d0.fixed) return;
        if(d0.armed && d0.moved){
          V311_DOCK_SUPPRESS_UNTIL = (new Date()).getTime() + 420;
          try{ window.__v311DockSuppressUntil = V311_DOCK_SUPPRESS_UNTIL; }catch(eX1){}
          var endX = ((ev && ev.clientX != null) ? Number(ev.clientX) : d0.x);
          var endY = ((ev && ev.clientY != null) ? Number(ev.clientY) : d0.y);
          /* v328: 꾹 눌러 끌면 순서를 자유롭게 이동(가장 가까운 슬롯) · 바로가기 바 위·아래로 크게 벗어나면 빼기 */
          var rr = (row && row.getBoundingClientRect) ? row.getBoundingClientRect() : null;
          var outY = rr ? (endY < rr.top - 34 || endY > rr.bottom + 34) : (Math.abs(endY - d0.y) >= 90);
          if(outY){ v311DockRemove(d0.id); return; }
          var arr = v311DockLoad();
          var from = arr.indexOf(d0.id);
          if(from >= 0){
            var btns = row.querySelectorAll ? row.querySelectorAll('.v269qbtn[data-v311-custom]') : [];
            var target = from, bestD = Infinity;
            for(var bi = 0; bi < btns.length; bi++){
              var br = btns[bi].getBoundingClientRect ? btns[bi].getBoundingClientRect() : null; if(!br) continue;
              var dist = Math.abs(endX - (br.left + br.width / 2)) + Math.abs(endY - (br.top + br.height / 2)) * 0.25;
              if(dist < bestD){ bestD = dist; target = arr.indexOf(String(btns[bi].getAttribute('data-v269-run') || '')); }
            }
            if(target >= 0 && target !== from){
              arr.splice(from, 1);
              arr.splice(target, 0, d0.id);
              v311DockSave(arr);
              v311DockRender();
              v311Toast(v311T('dockMoved'));
            }
          }
        }
      }
      window.addEventListener('pointerup', dockEnd);
      window.addEventListener('pointercancel', dockEnd);
      /* 피커 타일 클릭 */
      var pk = v311El('v269Picker');
      if(pk){
        pk.addEventListener('click', function(ev){
          var t = ev && ev.target, d = 0, tile = null;
          while(t && d < 8){
            try{ if(t.getAttribute && t.getAttribute('data-v311-dockpick') != null){ tile = t; break; }
              if(t.getAttribute && t.getAttribute('data-v311-fixedtile')){ return; } }catch(e){}
            t = t.parentNode; d++;
          }
          if(tile){ try{ ev.preventDefault(); ev.stopPropagation(); if(ev.stopImmediatePropagation) ev.stopImmediatePropagation(); }catch(e1){} v311DockToggle(String(tile.getAttribute('data-v311-dockpick') || '')); }
        }, true);
      }
    }
  }

  /* ===================== 7. 성능 로그 배지 완전 숨김 ===================== */
  function v311HidePerf(){
    try{ localStorage.setItem('jb293_perf_on', '0'); }catch(e){}
    var b = v311El('v293PerfBadge');
    if(b){
      try{ b.classList.remove('on'); }catch(e1){}
      try{ b.hidden = true; }catch(e2){}
      try{ b.setAttribute('aria-hidden', 'true'); }catch(e3){}
    }
    try{
      if(window.v293Perf){
        window.v293Perf.show = function(){ return false; };
        window.v293Perf.enabled = function(){ return false; };
      }
      window.v293PerfEnable = function(){ return false; };
    }catch(e4){}
    if(b && typeof MutationObserver === 'function' && !b.__v311obs){
      b.__v311obs = true;
      var mo = new MutationObserver(function(){
        try{ if(b.classList.contains('on')) b.classList.remove('on'); if(!b.hidden) b.hidden = true; }catch(e){}
      });
      mo.observe(b, { attributes:true, attributeFilter:['class', 'hidden'] });
    }
  }

  /* ===================== 8. 여행자 커뮤니티 — 상단 '오늘의 숙소 기준' 박스 제거 ===================== */
  function v311HideCommBaseBar(){
    try{
      var box = v311El('v291CommBaseBar');
      if(box){
        try{ if(!box.hidden) box.hidden = true; }catch(e0){}
        try{ if(box.innerHTML) box.innerHTML = ''; }catch(e1){}
        try{ box.setAttribute('aria-hidden', 'true'); }catch(e2){}
      }
    }catch(e){}
    return true;
  }
  function v311StartCommClean(){
    v311HideCommBaseBar();
    try{
      var box = v311El('v291CommBaseBar');
      if(box && typeof MutationObserver === 'function' && !box.__v311obs){
        box.__v311obs = true;
        var cmt = 0; var mo = new MutationObserver(function(){ if(cmt) return; cmt = setTimeout(function(){ cmt = 0; try{ mo.disconnect(); }catch(eD){} try{ v311HideCommBaseBar(); }catch(e){} try{ mo.observe(box, { childList:true, subtree:true, attributes:true, attributeFilter:['hidden'] }); }catch(eO){} }, 120); });
        mo.observe(box, { childList:true, subtree:true, attributes:true, attributeFilter:['hidden'] });
      }
      var cm = v311El('v276CommModal');
      if(cm && typeof MutationObserver === 'function' && !cm.__v311obs2){
        cm.__v311obs2 = true;
        var mo2 = new MutationObserver(function(){ try{ if(!cm.hidden) v311HideCommBaseBar(); }catch(e){} });
        mo2.observe(cm, { attributes:true, attributeFilter:['hidden'] });
      }
    }catch(e3){}
  }

  /* ===================== 9. 플로팅 대기 아이콘 — 실제 상태(권한·실행) 동기화 ===================== */
  function v311BubbleState(){
    var out = { avail:false, pref:false, perm:false, running:false, eff:false };
    try{
      var N = window.AndroidNative, B = window.AndroidBridge;
      out.avail = !!(N && N.ok && B && typeof B.setFloatingBubbleEnabled === 'function');
      if(B){
        if(typeof B.isFloatingBubbleEnabled === 'function') out.pref = !!B.isFloatingBubbleEnabled();
        if(typeof B.hasFloatingBubblePermission === 'function') out.perm = !!B.hasFloatingBubblePermission();
        if(typeof B.isFloatingBubbleRunning === 'function'){ try{ out.running = !!B.isFloatingBubbleRunning(); }catch(e0){} }
        else out.running = out.pref && out.perm;
      }
    }catch(e){}
    out.eff = out.pref && out.perm;
    return out;
  }
  var V311_BUBBLE_PAINTING = false;
  function v311BubblePaint(){
    if(V311_BUBBLE_PAINTING) return '';
    var b = v311El('floatingBubbleBtn'); if(!b) return '';
    var st = v311BubbleState(); if(!st.avail) return '';
    V311_BUBBLE_PAINTING = true;
    try{
      var mode = !st.pref ? 'off' : (st.perm ? 'on' : 'perm');
      try{
        var wantOn = (mode === 'on'), wantNeed = (mode === 'perm');
        if(b.classList.contains('on') !== wantOn) b.classList.toggle('on', wantOn);
        if(b.classList.contains('v311bubbleNeed') !== wantNeed) b.classList.toggle('v311bubbleNeed', wantNeed);
      }catch(e){}
      var txt = mode === 'on' ? v311T('bubbleOn') : (mode === 'perm' ? v311T('bubblePerm') : v311T('bubbleOff'));
      if(b.textContent !== txt) b.textContent = txt;
      var desc = v311El('floatingBubbleDesc');
      if(desc){ var d2 = mode === 'perm' ? v311T('bubbleDescPerm') : v311T('bubbleDesc'); if(desc.textContent !== d2) desc.textContent = d2; }
      try{
        if(b.getAttribute('data-v311-bubble') !== mode) b.setAttribute('data-v311-bubble', mode);
        var ap = mode === 'on' ? 'true' : 'false';
        if(b.getAttribute('aria-pressed') !== ap) b.setAttribute('aria-pressed', ap);
      }catch(e2){}
      return mode;
    }finally{ V311_BUBBLE_PAINTING = false; }
  }
  function v311BubbleToggle(ev){
    if(ev){ try{ ev.preventDefault(); ev.stopPropagation(); if(ev.stopImmediatePropagation) ev.stopImmediatePropagation(); }catch(e0){} }
    var st = v311BubbleState();
    if(!st.avail){ v311Toast(v311T('bubbleWebOnly')); return false; }
    var B = window.AndroidBridge;
    try{
      if(st.pref && !st.perm){
        /* 권한이 없으면 끄지 않고 권한 설정 화면으로 보낸다 */
        try{ B.setFloatingBubbleEnabled(true); }catch(e1){}
        v311Toast(v311T('bubbleToastPerm'));
      } else if(!st.pref){
        try{ localStorage.setItem('v178_float_on_v1', '1'); }catch(e2){}
        try{ B.setFloatingBubbleEnabled(true); }catch(e3){}
        var st2 = v311BubbleState();
        v311Toast(st2.perm ? v311T('bubbleToastOn') : v311T('bubbleToastPerm'));
      } else if(st.pref && st.perm && !st.running){
        /* 저장값은 켜짐인데 실제로 안 떠 있으면 끄지 않고 다시 띄운다 */
        try{ localStorage.setItem('v178_float_on_v1', '1'); }catch(e4){}
        try{ B.setFloatingBubbleEnabled(true); }catch(e5){}
        v311Toast(v311T('bubbleToastFixed'));
      } else {
        try{ localStorage.setItem('v178_float_on_v1', '0'); }catch(e6){}
        try{ B.setFloatingBubbleEnabled(false); }catch(e7){}
        v311Toast(v311T('bubbleToastOff'));
      }
    }catch(e8){}
    setTimeout(function(){ try{ v311BubblePaint(); }catch(e){} }, 80);
    setTimeout(function(){ try{ v311BubblePaint(); }catch(e){} }, 800);
    return true;
  }
  function v311StartBubbleSync(){
    try{
      window.jb171 = window.jb171 || {};
      window.jb171.bubblePaint = v311BubblePaint;
      window.jb171.bubbleToggle = v311BubbleToggle;
      var b = v311El('floatingBubbleBtn');
      if(b && !b.__v311bobs){
        b.__v311bobs = true;
        v311BubblePaint();
        if(typeof MutationObserver === 'function'){
          var bTmr = 0;
          var mo = new MutationObserver(function(){
            if(V311_BUBBLE_PAINTING || bTmr) return;
            bTmr = setTimeout(function(){
              bTmr = 0;
              try{ mo.disconnect(); }catch(eD){}
              try{ v311BubblePaint(); }catch(e){}
              try{ mo.observe(b, { childList:true, characterData:true, subtree:true, attributes:true, attributeFilter:['class'] }); }catch(eO){}
            }, 80);
          });
          mo.observe(b, { childList:true, characterData:true, subtree:true, attributes:true, attributeFilter:['class'] });
        }
      }
      if(typeof document !== 'undefined' && document.addEventListener && !window.__v311bubbleclick){
        window.__v311bubbleclick = true;
        document.addEventListener('click', function(ev){
          var n = ev && ev.target, d = 0;
          while(n && d < 5){ try{ if(n.id === 'floatingBubbleBtn'){ v311BubbleToggle(ev); return; } }catch(e){} n = n.parentNode; d++; }
        }, true);
        document.addEventListener('visibilitychange', function(){ if(!document.hidden) setTimeout(function(){ try{ v311BubblePaint(); }catch(e){} }, 260); });
      }
      v311On(window, 'focus', function(){ setTimeout(function(){ try{ v311BubblePaint(); }catch(e){} }, 260); });
    }catch(e){}
  }

  /* ===================== 초기화 ===================== */
  function v311ApplyLangAll(){
    try{ v311FoodPaintLabels(); }catch(e0){}
    try{ if(v311El('v311NearbyModal') && !v311El('v311NearbyModal').hidden) v311NearbyPaint(); }catch(e1){}
    try{ v311ShopPolishCard(); }catch(e2){}
    try{ V311_DOCK_BUSY = false; var row = v311El('v269QuickRow'); if(row && row.removeAttribute) row.removeAttribute('data-v311-sig'); v311DockRender(); }catch(e3){}
    try{ var pp = v311El('v269Picker'); if(pp && !pp.hidden) v311DockPickerPaint(); }catch(e4){}
    try{ v311BubblePaint(); }catch(e5){}
    try{ v311HideCommBaseBar(); }catch(e6){}
  }
  function v311Init(){
    try{ v311InjectCss(); }catch(e0){}
    try{ v311StartMenuStreamWatch(); }catch(e1){}
    try{ v311StartFoodAuto(); }catch(e2){}
    try{ v311StartMichPhoto(); }catch(e3){}
    try{ v311StartNearby(); }catch(e4){}
    try{ v311StartShop(); }catch(e5){}
    try{ v311StartDock(); }catch(e6){}
    try{ v311HidePerf(); }catch(e7){}
    try{ v311StartCommClean(); }catch(e7a){}
    try{ v311StartBubbleSync(); }catch(e7b){}
    /* 늦게 뜨는 화면 보정 */
    try{
      setTimeout(function(){
        try{ v311EnsureFoodAutoUI(); }catch(e){}
        try{ v311StartNearby(); }catch(e){}
        try{ v311DockRender(); }catch(e){}
        try{ v311HidePerf(); }catch(e){}
        try{ v311MichDecorate(); }catch(e){}
        try{ v311HideCommBaseBar(); }catch(e){}
        try{ v311BubblePaint(); }catch(e){}
      }, 900);
      setTimeout(function(){
        try{ v311EnsureFoodAutoUI(); }catch(e){}
        try{ v311StartNearby(); }catch(e){}
        try{ v311DockRender(); }catch(e){}
        try{ v311HidePerf(); }catch(e){}
        try{ v311HideCommBaseBar(); }catch(e){}
        try{ v311BubblePaint(); }catch(e){}
      }, 2200);
    }catch(e8){}
    var lastLang = v311Lang();
    try{
      setInterval(function(){
        if(typeof v313Hidden === 'function' && v313Hidden('v311Poll')) return;
        try{
          if(v311Lang() !== lastLang){ lastLang = v311Lang(); v311ApplyLangAll(); }
          if(v311El('v293PerfBadge')) v311HidePerf();
          try{ v311HideCommBaseBar(); }catch(eC){}
          var fbb = v311El('floatingBubbleBtn'); if(fbb && fbb.getAttribute && fbb.getAttribute('data-v311-bubble') !== (v311BubbleState().pref ? (v311BubbleState().perm ? 'on' : 'perm') : 'off')) v311BubblePaint();
          var row = v311El('v269QuickRow');
          if(row && !V311_DOCK_BUSY && !v311El('v311NearbyModal')) { var sig = v311DockSig(v311DockLoad()); if(row.getAttribute && row.getAttribute('data-v311-sig') !== sig) v311DockRender(); }
        }catch(e){}
      }, 2500);
    }catch(e9){}
    try{
      window.v311 = {
        version:311, T:v311T, lang:v311Lang, t:v311T,
        menuDelta:v311MenuDelta, menuOpts:v311MenuOpts,
        nearbyOpen:v311NearbyOpen, nearbyClose:v311NearbyClose, nearbyGo:v311NearbyGo,
        foodSearch:v311FoodSearch, foodApplyShare:v311ApplyGoogleShare,
        shopRestore:v311ShopRestore, shopPolish:v311ShopPolishCard, shopOpenLink:v311ShopOpenLink,
        dockRender:v311DockRender, dockLoad:v311DockLoad, dockToggle:v311DockToggle, dockRemove:v311DockRemove, dockPickerOpen:v311DockPickerOpen,
        hidePerf:v311HidePerf, michDecorate:v311MichDecorate,
        hideCommBaseBar:v311HideCommBaseBar, bubbleState:v311BubbleState, bubblePaint:v311BubblePaint, bubbleToggle:v311BubbleToggle
      };
    }catch(e10){}
    try{ window.jb311MenuDelta = v311MenuDelta; window.jb311MenuOpts = v311MenuOpts; }catch(e11){}
  }
  try{
    if(typeof document === 'undefined'){ /* 단독 실행(검사) 시에는 순수 함수만 노출 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', v311Init);
    else v311Init();
  }catch(eInit){}
})();
