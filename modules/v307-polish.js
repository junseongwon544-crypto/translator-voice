/* =====================================================================
   v307 ✨ June bee v307 통합 폴리시 — index.html 크기 한도(4,290,000B) 때문에
     모든 새 UI/동작을 이 모듈 하나로 모았다. index.html 은 이 스크립트를 읽기만 한다.

   A. v306OpenUrl chat 외부 열기(modules/v281-hub.js) · AI 코스 92% 멈춤(v305-coursefix: index.html)
   B. 📔 커뮤니티 블로그형 목록 + 상단 ✏️ 글쓰기 · 상태바 safe-area · 🧳 비서 탭 여백
      · 🗑️ 내 글 삭제(+ DELETE /community/posts/:id 훅) · 💬 현지 Q&A 전체 공개 + 지역 필터 칩
   C. 📸 여행 사진 일기 — 글자 탭 → 크롬 없는 포스트카드 전체 화면(탭/뒤로 닫기)
      · PNG 저장/공유(캔버스 렌더 · AndroidNative.savePngToGallery / shareImage · navigator.share)
      · 기내(機內) (機內) 괄호 중복 제거 · 저장 일기 개별 🗑️ 삭제
   D. 🏥 약국·긴급번호 고정 💊 라이브 약국 버튼 · v294WikiFetch 3단계 폴백 + 빈 값 캐시 금지
      · 🎯 맞춤 스팟 / 🏨 추천 숙소 TOP 5 / 📖 코스 책자 무료 사진 + 📷 구글 사진 보기 + 라이트박스
      · 🏨 호텔 fail/empty/nokey 캐시 금지 + 🔄 다시 시도 + 1박 예산 칩 6개
      · 📦 현지 택배 공식 웹 조회 1순위 + 지역 제한 안내 + tel: 고객센터
      · 💸 바가지 판독기 2026 물가·일반 식당 기준 + 🔴 평균보다 많이 비쌈(7개 국어) + 참고용 안내
      · 📖 AI 여행 코스 책자 −/+ 컨트롤(+ 3선택 시트) · 유료 티켓만 표시 · 미니 폴라로이드 칩
      · #v288CourseShareModal z-index 2200 + 업로드 중… + 성공 시에만 닫기
      · 🌧️ 지금 비/눈이 오고 있어요 문구(index.html + v160-i18n 키)
      · 🚬 공항 흡연실 공식 링크(모듈) + V215_AIRPORTS BKK 정정(modules/jb215-data.js)
   E. 🎧 핸즈프리 모드 캡슐 알약 일체화(아이콘+LED만 · 7개 국어 aria) · 주머니↔자동 대화 분리
      · 재시작 토스트 억제 · TTS 재생 중 마이크 재시작 가드 · #dialogBtn 탭 가드
      · 🆘 음성 SOS '살려'>=2 또는 'helpme'>=2 · 15초 윈도우 (index.html)
   ===================================================================== */
(function(){
  'use strict';
  var LANGS = ['ko', 'en', 'ja', 'zh', 'th', 'vi', 'es'];
  var V307_T = {
    write:{ko:'글쓰기', en:'Write', ja:'投稿', zh:'发帖', th:'เขียน', vi:'Viết bài', es:'Escribir', ru:'Писать'},
    cancel:{ko:'취소', en:'Cancel', ja:'キャンセル', zh:'取消', th:'ยกเลิก', vi:'Hủy', es:'Cancelar', ru:'Отмена'},
    del:{ko:'삭제', en:'Delete', ja:'削除', zh:'删除', th:'ลบ', vi:'Xóa', es:'Eliminar', ru:'Удалить'},
    delConfirmTitle:{ko:'이 글을 삭제할까요?', en:'Delete this post?', ja:'この投稿を削除しますか？', zh:'要删除这篇帖子吗？', th:'ลบโพสต์นี้หรือไม่?', vi:'Xóa bài đăng này?', es:'¿Eliminar esta publicación?', ru:'Удалить этот пост?'},
    delConfirmBody:{ko:'삭제한 글은 되돌릴 수 없어요.', en:'Deleted posts cannot be restored.', ja:'削除した投稿は元に戻せません。', zh:'删除后无法恢复。', th:'โพสต์ที่ลบแล้วจะกู้คืนไม่ได้', vi:'Bài đã xóa không thể khôi phục.', es:'Las publicaciones eliminadas no se pueden recuperar.', ru:'Удаленные посты не подлежат восстановлению.'},
    delDone:{ko:'삭제했어요', en:'Deleted', ja:'削除しました', zh:'已删除', th:'ลบแล้ว', vi:'Đã xóa', es:'Eliminado', ru:'Удалено'},
    delServerPending:{ko:'서버 삭제 기능은 준비 중이에요 — 내 기기에서만 지웠어요', en:'Server delete is not ready yet — removed on this device only', ja:'サーバー削除は準備中です — この端末からのみ削除しました', zh:'服务器删除功能尚未准备好 — 仅在此设备上移除了', th:'ระบบลบบนเซิร์ฟเวอร์ยังไม่พร้อม — ลบเฉพาะในเครื่องนี้แล้ว', vi:'Tính năng xóa trên máy chủ chưa sẵn sàng — chỉ xóa trên thiết bị này', es:'La opción de borrar en el servidor aún no está lista — se eliminó solo en este dispositivo', ru:'Удаление сервера еще не готово — удалено только на этом устройстве.'},
    delFail:{ko:'삭제하지 못했어요', en:'Could not delete', ja:'削除できませんでした', zh:'删除失败', th:'ลบไม่สำเร็จ', vi:'Không thể xóa', es:'No se pudo eliminar', ru:'Не удалось удалить'},
    qaAll:{ko:'전체', en:'All', ja:'すべて', zh:'全部', th:'ทั้งหมด', vi:'Tất cả', es:'Todos', ru:'Все'},
    retry:{ko:'다시 시도', en:'Retry', ja:'再試行', zh:'重试', th:'ลองอีกครั้ง', vi:'Thử lại', es:'Reintentar', ru:'Повторить попытку'},
    photoGoogle:{ko:'구글 사진 보기', en:'View Google photos', ja:'Google 写真を見る', zh:'查看谷歌照片', th:'ดูรูป Google', vi:'Xem ảnh Google', es:'Ver fotos de Google', ru:'Посмотреть фотографии Google'},
    priceNote:{ko:'※ 참고용 가격 비교예요 · 실제 가격은 장소·시간에 따라 달라요', en:'※ For reference only · actual prices vary by place and time', ja:'※ 参考用の価格比較です · 実際の価格は場所・時間により異なります', zh:'※ 仅供参考的价格比较 · 实际价格因地点和时间而异', th:'※ ใช้เป็นข้อมูลอ้างอิงเท่านั้น · ราคาจริงขึ้นอยู่กับสถานที่และเวลา', vi:'※ Chỉ mang tính tham khảo · giá thực tế thay đổi theo địa điểm và thời gian', es:'※ Solo como referencia · el precio real varía según el lugar y la hora', ru:'※ Только для справки · фактические цены зависят от места и времени.'},
    ripSoft:{ko:'평균보다 많이 비쌈', en:'Well above average', ja:'平均よりかなり高い', zh:'比平均贵很多', th:'แพงกว่าค่าเฉลี่ยมาก', vi:'Đắt hơn mức trung bình nhiều', es:'Bastante por encima de la media', ru:'Намного выше среднего'},
    ripGuide:{ko:'평균보다 많이 비쌈 — 보통 시세보다 꽤 비싸요', en:'Well above average — quite pricey vs. the usual rate', ja:'平均よりかなり高い — 相場よりだいぶ高い', zh:'比平均贵很多 — 明显高于通常价格', th:'แพงกว่าค่าเฉลี่ยมาก — แพงกว่าปกติอยู่มาก', vi:'Đắt hơn mức trung bình nhiều — cao hơn giá thường khá nhiều', es:'Bastante por encima de la media — mucho más caro de lo habitual', ru:'Намного выше среднего — довольно дорого по сравнению с обычным тарифом.'},
    livePharm:{ko:'라이브 약국', en:'Live Pharmacy', ja:'ライブ薬局', zh:'实时药店', th:'ร้านยาสด', vi:'Nhà thuốc trực tiếp', es:'Farmacia en vivo', ru:'Живая Аптека'},
    livePharmSub:{ko:'증상·약 사진·음성으로 바로 상담', en:'Ask with symptoms, medicine photos or voice', ja:'症状・薬の写真・音声ですぐ相談', zh:'用症状、药品照片、语音直接咨询', th:'ปรึกษาได้ทันทีด้วยอาการ รูปยา หรือเสียง', vi:'Tư vấn ngay bằng triệu chứng, ảnh thuốc hoặc giọng nói', es:'Consulta por síntomas, fotos del medicamento o voz', ru:'Спросите о симптомах, фотографиях лекарств или голосом.'},
    parcelWeb:{ko:'공식 웹 배송 조회', en:'Official web tracking', ja:'公式サイトで追跡', zh:'官方网页查询', th:'ติดตามพัสดุบนเว็บทางการ', vi:'Tra cứu trên trang chính thức', es:'Seguimiento web oficial', ru:'Официальное веб-отслеживание'},
    parcelRegion:{ko:'※ 배송 앱은 국가 제한으로 설치가 안 될 수 있어요 — 공식 웹 조회를 먼저 써 보세요', en:'※ Delivery apps may be region-locked in the Play Store — try the official web tracking first', ja:'※ 配送アプリは国制限でインストールできない場合があります — 公式サイトの追跡を先にお試しください', zh:'※ 配送应用可能因地区限制无法安装 — 请先试用官方网页查询', th:'※ แอปขนส่งอาจติดข้อจำกัดประเทศจนติดตั้งไม่ได้ — ลองใช้เว็บทางการก่อน', vi:'※ Ứng dụng giao hàng có thể bị giới hạn vùng — hãy thử tra cứu trên web chính thức trước', es:'※ Las apps de envío pueden tener restricción regional — prueba primero el seguimiento web oficial', ru:'※ Приложения для доставки могут быть заблокированы в Play Store в зависимости от региона — сначала попробуйте официальное веб-отслеживание.'},
    parcelCall:{ko:'고객센터', en:'Customer service', ja:'カスタマーセンター', zh:'客服中心', th:'ศูนย์บริการลูกค้า', vi:'Chăm sóc khách hàng', es:'Atención al cliente', ru:'Обслуживание клиентов'},
    addSheetTitle:{ko:'장소 추가', en:'Add a place', ja:'場所を追加', zh:'添加地点', th:'เพิ่มสถานที่', vi:'Thêm địa điểm', es:'Añadir un lugar', ru:'Добавить место'},
    addManual:{ko:'이름만 적고 바로 추가', en:'Type the name and add', ja:'名前だけ書いてすぐ追加', zh:'只写名字立即添加', th:'พิมพ์แค่ชื่อแล้วเพิ่มเลย', vi:'Chỉ cần nhập tên là thêm ngay', es:'Escribe el nombre y añade', ru:'Введите имя и добавьте'},
    addMap:{ko:'구글 지도에서 찾기', en:'Find on Google Maps', ja:'Google マップで探す', zh:'在谷歌地图上查找', th:'ค้นหาใน Google Maps', vi:'Tìm trên Google Maps', es:'Buscar en Google Maps', ru:'Найти на Google Картах'},
    addMapSub:{ko:'지도에서 찾은 곳을 공유하면 June bee로 담을 수 있어요', en:'Share a place from Maps to June bee to add it', ja:'地図で見つけた場所を共有すると June bee に追加できます', zh:'从地图分享地点即可添加到 June bee', th:'แชร์สถานที่จากแผนที่มา June bee เพื่อเพิ่ม', vi:'Chia sẻ địa điểm từ Maps vào June bee để thêm', es:'Comparte un lugar desde Maps a June bee para añadirlo', ru:'Поделитесь местом из Карт в June Bee, чтобы добавить его.'},
    addNear:{ko:'주변 추천 받기', en:'Nearby suggestions', ja:'周辺のおすすめ', zh:'周边推荐', th:'แนะนำรอบ ๆ', vi:'Gợi ý quanh đây', es:'Sugerencias cercanas', ru:'Предложения поблизости'},
    addNearSub:{ko:'주변 3곳 중 톡 골라 넣기', en:'Pick one of 3 nearby places', ja:'近くの3か所から選んで追加', zh:'从附近3处中挑选添加', th:'เลือกเพิ่มจาก 3 แห่งใกล้ ๆ', vi:'Chọn thêm từ 3 địa điểm gần đây', es:'Elige uno de 3 lugares cercanos', ru:'Выберите одно из 3 близлежащих мест'},
    addNearLoading:{ko:'주변 장소를 찾고 있어요…', en:'Looking for nearby places…', ja:'周辺の場所を探しています…', zh:'正在查找附近地点…', th:'กำลังค้นหาสถานที่ใกล้ ๆ…', vi:'Đang tìm địa điểm gần đây…', es:'Buscando lugares cercanos…', ru:'Ищем места поблизости…'},
    addNearFail:{ko:'주변 추천을 찾지 못했어요 · 직접 입력해 주세요', en:'No nearby suggestions found · please add manually', ja:'周辺のおすすめが見つかりません · 手動で入力してください', zh:'没有找到周边推荐 · 请手动输入', th:'ไม่พบคำแนะนำใกล้ ๆ · กรุณากรอกเอง', vi:'Không tìm thấy gợi ý gần đây · hãy nhập tay', es:'No se encontraron sugerencias cercanas · añádelo manualmente', ru:'Предложений поблизости не найдено · добавьте вручную'},
    courseRemoved:{ko:'장소를 뺐어요', en:'Place removed', ja:'場所を外しました', zh:'已移除地点', th:'นำสถานที่ออกแล้ว', vi:'Đã bỏ địa điểm', es:'Lugar eliminado', ru:'Место удалено'},
    courseAdded:{ko:'장소를 넣었어요', en:'Place added', ja:'場所を追加しました', zh:'已添加地点', th:'เพิ่มสถานที่แล้ว', vi:'Đã thêm địa điểm', es:'Lugar añadido', ru:'Место добавлено'},
    uploadNow:{ko:'업로드 중…', en:'Uploading…', ja:'アップロード中…', zh:'上传中…', th:'กำลังอัปโหลด…', vi:'Đang tải lên…', es:'Subiendo…', ru:'Загрузка…'},
    uploadDone:{ko:'커뮤니티에 저장되었습니다!', en:'Saved to the community!', ja:'コミュニティに保存しました！', zh:'已保存到社区！', th:'บันทึกไปยังชุมชนแล้ว!', vi:'Đã lưu lên cộng đồng!', es:'Guardado en la comunidad!', ru:'Сохранено в сообществе!'},
    uploadFail:{ko:'업로드하지 못했어요', en:'Could not upload', ja:'アップロードできませんでした', zh:'上传失败', th:'อัปโหลดไม่สำเร็จ', vi:'Không thể tải lên', es:'No se pudo subir', ru:'Не удалось загрузить'},
    uploadNoNet:{ko:'인터넷 연결을 확인해 주세요', en:'Check your internet connection', ja:'インターネット接続を確認してください', zh:'请检查网络连接', th:'กรุณาตรวจสอบการเชื่อมต่ออินเทอร์เน็ต', vi:'Hãy kiểm tra kết nối mạng', es:'Comprueba tu conexión a internet', ru:'Проверьте подключение к Интернету'},
    uploadNeedTitle:{ko:'코스 제목을 적어 주세요', en:'Please enter a course title', ja:'コースタイトルを入力してください', zh:'请填写路线标题', th:'กรุณาใส่ชื่อเส้นทาง', vi:'Hãy nhập tên lộ trình', es:'Escribe un título para el recorrido', ru:'Пожалуйста, введите название курса'},
    modePhone:{ko:'일반 모드', en:'Normal mode', ja:'通常モード', zh:'普通模式', th:'โหมดปกติ', vi:'Chế độ thường', es:'Modo normal', ru:'Обычный режим'},
    modePocket:{ko:'주머니 모드', en:'Pocket mode', ja:'ポケットモード', zh:'口袋模式', th:'โหมดกระเป๋า', vi:'Chế độ túi áo', es:'Modo bolsillo', ru:'Карманный режим'},
    modeAria:{ko:'듣는 방법 — 일반 모드 / 주머니 모드', en:'Microphone mode — Normal / Pocket', ja:'マイクの方法 — 通常 / ポケット', zh:'收音方式 — 普通 / 口袋', th:'วิธีรับเสียง — ปกติ / กระเป๋า', vi:'Cách thu âm — Thường / Túi áo', es:'Modo de micrófono — Normal / Bolsillo', ru:'Режим микрофона — Обычный/Карманный'},
    pocketNoBt:{ko:'블루투스 이어폰이 연결돼 있지 않아 일반 모드로 바꿨어요', en:'No Bluetooth earbuds connected — switched to Normal mode', ja:'Bluetoothイヤホンが接続されていないため通常モードに切り替えました', zh:'未连接蓝牙耳机 — 已切换到普通模式', th:'ไม่ได้เชื่อมต่อหูฟัง Bluetooth — เปลี่ยนเป็นโหมดปกติแล้ว', vi:'Chưa kết nối tai nghe Bluetooth — đã chuyển sang chế độ thường', es:'No hay auriculares Bluetooth conectados — cambiado a modo normal', ru:'Наушники Bluetooth не подключены — переключено в обычный режим.'},
    pcSave:{ko:'이미지 저장', en:'Save image', ja:'画像を保存', zh:'保存图片', th:'บันทึกรูปภาพ', vi:'Lưu ảnh', es:'Guardar imagen', ru:'Сохранить изображение'},
    pcShare:{ko:'공유', en:'Share', ja:'共有', zh:'分享', th:'แชร์', vi:'Chia sẻ', es:'Compartir', ru:'Делиться'},
    pcSaved:{ko:'사진첩에 저장했어요', en:'Saved to your gallery', ja:'ギャラリーに保存しました', zh:'已保存到相册', th:'บันทึกลงอัลบั้มแล้ว', vi:'Đã lưu vào thư viện ảnh', es:'Guardado en la galería', ru:'Сохранено в вашей галерее.'},
    pcSaveFail:{ko:'저장하지 못했어요', en:'Could not save', ja:'保存できませんでした', zh:'保存失败', th:'บันทึกไม่สำเร็จ', vi:'Không thể lưu', es:'No se pudo guardar', ru:'Не удалось сохранить'},
    pcShared:{ko:'공유 창을 열었어요', en:'Share panel opened', ja:'共有パネルを開きました', zh:'已打开分享窗口', th:'เปิดหน้าต่างแชร์แล้ว', vi:'Đã mở bảng chia sẻ', es:'Panel de compartir abierto', ru:'Панель общего доступа открыта'},
    pcShareFail:{ko:'공유할 수 없어요', en:'Cannot share', ja:'共有できません', zh:'无法分享', th:'ไม่สามารถแชร์ได้', vi:'Không thể chia sẻ', es:'No se puede compartir', ru:'Не могу поделиться'},
    pcHint:{ko:'화면을 누르면 닫혀요', en:'Tap anywhere to close', ja:'画面をタップすると閉じます', zh:'点按任意处关闭', th:'แตะที่ใดก็ได้เพื่อปิด', vi:'Chạm vào đâu cũng được để đóng', es:'Toca en cualquier lugar para cerrar', ru:'Нажмите в любом месте, чтобы закрыть'},
    diaryDelConfirm:{ko:'이 일기를 삭제할까요?', en:'Delete this diary?', ja:'この日記を削除しますか？', zh:'要删除这篇日记吗？', th:'ลบบันทึกนี้หรือไม่?', vi:'Xóa nhật ký này?', es:'¿Eliminar este diario?', ru:'Удалить этот дневник?'},
    diaryDeleted:{ko:'일기를 삭제했어요', en:'Diary deleted', ja:'日記を削除しました', zh:'已删除日记', th:'ลบบันทึกแล้ว', vi:'Đã xóa nhật ký', es:'Diario eliminado', ru:'Дневник удален'},
    officialLink:{ko:'공항 공식 안내 보기', en:'Official airport guide', ja:'空港公式案内を見る', zh:'查看机场官方指南', th:'ดูประกาศทางการของสนามบิน', vi:'Xem hướng dẫn chính thức của sân bay', es:'Guía oficial del aeropuerto', ru:'Официальный путеводитель по аэропорту'},
    detailBack:{ko:'← 뒤로', en:'← Back', ja:'← 戻る', zh:'← 返回', th:'← กลับ', vi:'← Quay lại', es:'← Atrás', ru:'← Назад'},
    detailCommentCnt:{ko:'댓글 {n}', en:'Comments {n}', ja:'コメント {n}', zh:'评论 {n}', th:'ความคิดเห็น {n}', vi:'Bình luận {n}', es:'Comentarios {n}', ru:'Комментарии {n}'},
    detailLikeCnt:{ko:'좋아요 {n}', en:'Likes {n}', ja:'いいね {n}', zh:'点赞 {n}', th:'ถูกใจ {n}', vi:'Thích {n}', es:'Me gusta {n}', ru:'Нравится {n}'},
    budgetAll:{ko:'전체', en:'All', ja:'すべて', zh:'全部', th:'ทั้งหมด', vi:'Tất cả', es:'Todos', ru:'Все'},
    budget1:{ko:'~3만', en:'≤30k', ja:'~3万', zh:'3万以下', th:'≤30k', vi:'≤30k', es:'≤30 mil', ru:'≤30 тыс.'},
    budget2:{ko:'3~5만', en:'30–50k', ja:'3~5万', zh:'3~5万', th:'30–50k', vi:'30–50k', es:'30–50 mil', ru:'30–50 тыс.'},
    budget3:{ko:'5~10만', en:'50–100k', ja:'5~10万', zh:'5~10万', th:'50–100k', vi:'50–100k', es:'50–100 mil', ru:'50–100 тыс.'},
    budget4:{ko:'10~20만', en:'100–200k', ja:'10~20万', zh:'10~20万', th:'100–200k', vi:'100–200k', es:'100–200 mil', ru:'100–200 тыс.'},
    budget5:{ko:'20만+', en:'200k+', ja:'20万+', zh:'20万以上', th:'200k+', vi:'200k+', es:'200 mil+', ru:'200 тыс.+'}
  };
  function v307Lang(){
    var l = 'ko';
    try{ l = String(localStorage.getItem('ui_lang_v1') || 'ko'); }catch(e){}
    if(l === 'zh-TW' || l === 'zh-CN' || l === 'zh_CN') l = 'zh';
    if(LANGS.indexOf(l) < 0) l = 'en';   /* v308: 내장 7개 국어 밖이면 영어로 */
    return l;
  }
  function v307T(k, vars){
    var row = V307_T[k] || {}, l = v307Lang(), s = row[l];
    if(s == null || s === '') s = row.ko || k;
    if(vars){ for(var p in vars){ if(Object.prototype.hasOwnProperty.call(vars, p)) s = s.split('{' + p + '}').join(String(vars[p])); } }
    return s;
  }
  function v307Esc(x){ return String(x == null ? '' : x).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function v307El(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function v307Toast(m){
    try{ if(typeof window.v234Toast === 'function'){ window.v234Toast(m); return true; } }catch(e0){}
    try{ if(typeof window.toast === 'function'){ window.toast(m); return true; } }catch(e1){}
    try{
      var t = v307El('toast');
      if(t){ t.textContent = String(m || ''); t.classList.add('on'); clearTimeout(t._t); t._t = setTimeout(function(){ try{ t.classList.remove('on'); }catch(e2){} }, 2000); return true; }
    }catch(e3){}
    return false;
  }
  function v307Closest(node, sel){
    var n = node, d = 0;
    while(n && d < 14){
      try{
        if(n.nodeType === 1){
          if(n.msMatchesSelector ? n.msMatchesSelector(sel) : (n.matches ? n.matches(sel) : false)) return n;
        }
      }catch(e){}
      n = n.parentNode; d++;
    }
    return null;
  }
  function v307On(el, ev, fn, opt){
    try{ if(el && el.addEventListener) el.addEventListener(ev, fn, opt || false); }catch(e){}
  }
  function v307Time(ms){ var d = new Date(Number(ms) || 0); return isFinite(d.getTime()) ? (d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2)) : ''; }
  function v307TodayKey(){ var d = new Date(); return d.getFullYear() + ('0' + (d.getMonth() + 1)).slice(-2) + ('0' + d.getDate()).slice(-2); }

  /* ===================== 0. 스타일 주입 ===================== */
  var V307_CSS = ''
    /* B. 커뮤니티 상태바 여백 · 왼쪽 비서 탭 여백 */
    + '#v276CommModal .procard{padding-top:calc(16px + env(safe-area-inset-top)) !important}'
    + '#v276CommModal .v276panel{padding-left:18px;padding-right:18px;box-sizing:border-box}'
    + '#v276CommModal .v276ph{flex-wrap:wrap}'
    + '.v307writeBtn{flex:0 0 auto;margin-left:auto;min-height:36px;padding:5px 12px;border:0;border-radius:999px;background:linear-gradient(135deg,#FF7A1A,#FF9A3D);color:#fff;font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer;box-shadow:0 3px 10px rgba(255,122,26,.28)}'
    + '.v307writeBtn.on{background:var(--fill);color:var(--ink);box-shadow:none}'
    /* 블로그형 목록 행 */
    + '.v276post.v307row{padding:10px 12px;cursor:pointer}'
    + '.v276post.v307row .v276postBody,.v276post.v307row .v276postMe,.v276post.v307row .v276postActs,.v276post.v307row .v276replies,.v276post.v307row .v276replyBox{display:none !important}'
    + '.v307rowMeta{display:flex;align-items:center;align-items:flex-start;gap:6px;flex-wrap:wrap;font-size:11.5px;font-weight:800;color:var(--sub);line-height:1.3}'
    + '.v307rowMeta .v288AiBadge{margin-right:2px}'
    + '.v307kdel{display:inline-flex;align-items:center;gap:3px;min-height:32px;padding:4px 9px;border:1.5px solid #fca5a5;border-radius:999px;background:#fef2f2;color:#b91c1c;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer}'
    + 'html[data-theme="dark"] .v307kdel{background:rgba(153,27,27,.3);border-color:rgba(252,165,165,.5);color:#fecaca}'
    /* Q&A 지역 필터 칩 */
    + '#v307QaChips{display:flex;gap:6px;flex-wrap:wrap;margin:2px 0 4px}'
    + '.v307qchip{min-height:32px;padding:5px 11px;border:1.5px solid var(--line);border-radius:999px;background:var(--card);color:var(--sub);font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer;white-space:nowrap}'
    + '.v307qchip.on{border-color:var(--accent);background:var(--soft);color:var(--accent-ink)}'
    /* 공통 시트/모달 */
    + '.v307modal{position:fixed;inset:0;z-index:2300;display:flex;align-items:center;justify-content:center;background:rgba(8,12,22,.5);padding:calc(10px + env(safe-area-inset-top)) 10px calc(10px + env(safe-area-inset-bottom));box-sizing:border-box}'
    + '.v307modal[hidden]{display:none !important}'
    + '.v307sheet{width:min(520px,100%);max-height:100%;overflow-y:auto;background:var(--card);border:1.5px solid var(--line);border-radius:18px;padding:14px;box-sizing:border-box;box-shadow:0 20px 50px rgba(8,12,22,.35)}'
    + '.v307sheetTop{display:flex;align-items:center;gap:8px;margin:0 0 10px}'
    + '.v307sheetTop b{flex:1 1 auto;min-width:0;font-size:15px;font-weight:900;color:var(--ink)}'
    + '.v307sheetX{flex:0 0 auto;min-width:36px;min-height:36px;border:1.5px solid var(--line);border-radius:999px;background:var(--bg);color:var(--ink);font-weight:900;cursor:pointer}'
    + '.v307btn{display:flex;align-items:center;justify-content:center;gap:6px;width:100%;min-height:46px;margin:8px 0 0;padding:9px 12px;border:0;border-radius:13px;background:var(--accent);color:#fff;font-family:inherit;font-size:13.5px;font-weight:900;cursor:pointer}'
    + '.v307btn.ghost{background:var(--bg);border:1.5px solid var(--line);color:var(--ink)}'
    + '.v307btn.danger{background:#dc2626;color:#fff}'
    + '.v307btn:disabled{opacity:.55;cursor:default}'
    + '.v307opt{display:flex;flex-direction:column;align-items:flex-start;gap:2px;width:100%;margin:8px 0 0;padding:11px 12px;border:1.5px solid var(--line);border-radius:14px;background:var(--bg);color:var(--ink);font-family:inherit;text-align:left;cursor:pointer}'
    + '.v307opt b{font-size:13.5px;font-weight:900}'
    + '.v307opt small{font-size:11px;font-weight:700;color:var(--sub);line-height:1.4}'
    + '.v307opt.nearPick{border-color:var(--accent);background:var(--soft)}'
    + '.v307sub{font-size:12px;font-weight:700;color:var(--sub);line-height:1.45;margin:0}'
    + '.v307sheet textarea,.v307sheet input[type=text]{width:100%;box-sizing:border-box;min-height:44px;padding:10px 12px;border:1.5px solid var(--line);border-radius:12px;background:var(--bg);color:var(--ink);font-family:inherit;font-size:13.5px;font-weight:700}'
    /* v307 상세 보기: 커뮤니티 글 전체 화면 */
    + '#v307PostDetail{align-items:stretch;justify-content:center;padding:calc(8px + env(safe-area-inset-top)) 8px calc(8px + env(safe-area-inset-bottom))}'
    + '#v307PostDetail .v307sheet{padding:0;display:flex;flex-direction:column}'
    + '#v307DetailTop{flex:0 0 auto;display:flex;align-items:center;gap:8px;padding:10px 12px;border-bottom:1px solid var(--line);background:var(--soft);border-radius:18px 18px 0 0}'
    + '#v307DetailTop b{flex:1 1 auto;min-width:0;font-size:14.5px;font-weight:900;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}'
    + '#v307DetailBody{flex:1 1 auto;min-height:0;overflow-y:auto;padding:12px 14px calc(20px + env(safe-area-inset-bottom));box-sizing:border-box}'
    + '#v307DetailBody .v276post{border:0;box-shadow:none;background:transparent;padding:0;margin:0}'
    + '#v307DetailBody .v276postTtl{font-size:17px}'
    + '#v307DetailBody .v276postBody{font-size:14px}'
    /* C. 여행 사진 일기 포스트카드 */
    + '#v307Postcard{position:fixed;inset:0;z-index:2700;background:#fffdf4;overflow-y:auto;display:flex;flex-direction:column;align-items:center;padding:calc(14px + env(safe-area-inset-top)) 10px calc(96px + env(safe-area-inset-bottom));box-sizing:border-box;-webkit-tap-highlight-color:transparent}'
    + '#v307Postcard[hidden]{display:none !important}'
    + '#v307Postcard .v307pcWrap{width:100%;max-width:520px}'
    + '#v307Postcard .v283scrap{margin:0 0 12px;padding-top:30px;padding-bottom:24px;font-size:19px}'
    + '#v307Postcard .v283scrapHead{min-height:92px;margin-bottom:6px}'
    + '#v307Postcard .v283ticket{top:12px}'
    + '#v307Postcard .v265dBody{font-size:19px;line-height:33px}'
    + '#v307Postcard .v307pcHint{font-size:11px;font-weight:800;color:#8a7a66;text-align:center;margin:6px 0 0}'
    + '#v307PcBar{position:fixed;left:0;right:0;bottom:0;z-index:2701;display:flex;gap:8px;justify-content:center;padding:10px 12px calc(10px + env(safe-area-inset-bottom));background:linear-gradient(0deg,rgba(255,253,244,.98) 60%,rgba(255,253,244,0))}'
    + '#v307PcBar button{flex:1 1 0;max-width:210px;min-height:46px;border:0;border-radius:14px;background:linear-gradient(135deg,#FF7A1A,#FF9A3D);color:#fff;font-family:inherit;font-size:13.5px;font-weight:900;cursor:pointer;box-shadow:0 5px 14px rgba(255,122,26,.3)}'
    + '#v307PcBar button.ghost{background:var(--card);color:var(--ink);border:1.5px solid var(--line);box-shadow:none}'
    /* 저장한 일기 삭제 버튼 */
    + '.v265dSavedRow{display:flex;align-items:stretch;gap:6px}'
    + '.v307diaryDel{flex:0 0 auto;min-width:42px;min-height:42px;border:1.5px solid #fca5a5;border-radius:12px;background:#fef2f2;color:#b91c1c;font-size:16px;font-weight:900;cursor:pointer}'
    /* D. 무료 사진 썸네일 · 구글 사진 보기 · 호텔 예산 칩 */
    + '.v307thumb{display:block;flex:0 0 auto;width:100%;max-height:170px;margin:0 0 8px;padding:0;border:0;border-radius:12px;overflow:hidden;background:#e5e7eb;cursor:zoom-in}'
    + '.v307thumb img{display:block;width:100%;max-height:170px;object-fit:cover}'
    + '.v307gimg{display:inline-flex;align-items:center;gap:4px;margin:0 0 8px;padding:6px 10px;border:1.5px solid var(--line);border-radius:999px;background:var(--bg);color:var(--ink);font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer}'
    + '.v307gimgMini{flex:0 0 auto;display:inline-flex;align-items:center;justify-content:center;min-width:38px;min-height:38px;padding:0 6px;border:1.5px solid var(--line);border-radius:10px;background:var(--bg);color:var(--ink);font-size:14px;cursor:pointer}'
    + '#v307HotelBudget{display:flex;gap:6px;flex-wrap:wrap;margin:10px 0 0}'
    + '.v307bchip{min-height:32px;padding:5px 10px;border:1.5px solid var(--line);border-radius:999px;background:var(--card);color:var(--sub);font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer;white-space:nowrap}'
    + '.v307bchip.on{border-color:var(--accent);background:var(--soft);color:var(--accent-ink)}'
    + '.v307retryBtn{display:inline-flex;align-items:center;justify-content:center;gap:4px;margin:4px 0 10px;padding:8px 14px;border:1.5px solid var(--accent);border-radius:999px;background:var(--soft);color:var(--accent-ink);font-family:inherit;font-size:12.5px;font-weight:900;cursor:pointer}'
    /* 약국 라이브 버튼 */
    + '#v307LivePharmWrap{position:sticky;top:0;z-index:5;margin:0 0 10px;padding:8px;border-radius:16px;background:linear-gradient(135deg,#ffe4e6,#fff7ed);border:1.5px solid #fda4af;box-shadow:0 4px 14px rgba(225,29,72,.12)}'
    + '#v307LivePharmBtn{display:flex;align-items:center;justify-content:center;gap:6px;width:100%;min-height:48px;border:0;border-radius:13px;background:linear-gradient(135deg,#e11d48,#fb7185);color:#fff;font-family:inherit;font-size:15px;font-weight:900;cursor:pointer}'
    + '#v307LivePharmSub{margin:4px 0 0;text-align:center;font-size:11px;font-weight:800;color:#9f1239}'
    + 'html[data-theme="dark"] #v307LivePharmWrap{background:rgba(136,19,55,.35);border-color:rgba(253,164,175,.45)}'
    + 'html[data-theme="dark"] #v307LivePharmSub{color:#fecdd3}'
    /* 바가지 판독기 참고용 안내 */
    + '#v307RipNote{margin:10px 0 0;padding:8px 10px;border:1.5px dashed var(--line);border-radius:12px;background:var(--soft);color:var(--sub);font-size:11px;font-weight:800;line-height:1.45;text-align:center;word-break:keep-all}'
    /* 책자 −/+ · 미니 폴라로이드 칩 */
    + '.v307minus,.v307plus{flex:0 0 auto;display:inline-flex;align-items:center;justify-content:center;width:34px;height:34px;padding:0;border:1.5px solid var(--line);border-radius:10px;background:var(--bg);color:var(--ink);font-family:inherit;font-size:19px;font-weight:900;line-height:1;cursor:pointer}'
    + '.v307minus{border-color:#fca5a5;color:#b91c1c;background:#fef2f2}'
    + '.v307plus{border-color:#fdba74;color:#c2410c;background:#fff7ed;margin-left:4px}'
    + '.v307polaRow{display:flex;gap:12px;overflow-x:auto;padding:14px 8px 8px;margin:2px 0 4px;-webkit-overflow-scrolling:touch}'
    + '.v307polaChip{position:relative;flex:0 0 auto;width:64px;padding:4px 4px 7px;border:0;border-radius:3px;background:#fff;box-shadow:0 5px 12px rgba(0,0,0,.22);cursor:pointer;transform:rotate(var(--v307r,0deg));-webkit-tap-highlight-color:transparent}'
    + '.v307polaChip:nth-child(5n+1){--v307r:-4deg}'
    + '.v307polaChip:nth-child(5n+2){--v307r:3deg}'
    + '.v307polaChip:nth-child(5n+3){--v307r:-2deg}'
    + '.v307polaChip:nth-child(5n+4){--v307r:4deg}'
    + '.v307polaChip:nth-child(5n+5){--v307r:-3deg}'
    + '.v307polaChip img{display:block;width:100%;height:48px;object-fit:cover;border-radius:1px;background:#e5e7eb}'
    + '.v307polaEmo{display:flex;align-items:center;justify-content:center;width:100%;height:48px;font-size:25px;line-height:1;border-radius:2px;background:linear-gradient(135deg,#ffedd5,#dbeafe)}'
    + 'html[data-theme="dark"] .v307polaEmo{background:linear-gradient(135deg,#3b2a15,#1e293b)}'
    + '.v307polaNum{position:absolute;left:-5px;top:-5px;display:flex;align-items:center;justify-content:center;width:18px;height:18px;border-radius:50%;background:#ea580c;color:#fff;font-size:10px;font-weight:900;line-height:1;box-shadow:0 2px 5px rgba(0,0,0,.25)}'
    + '.v307polaName{display:block;margin-top:3px;font-size:8.5px;font-weight:800;color:#57534e;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:56px}'
    /* v288 업로드 시트 z-index — 책자(#v256BookOverlay 1700) 위 */
    + '#v288CourseShareModal{z-index:2200 !important}'
    /* E. 핸즈프리 모드 캡슐 알약 — [🎧 핸즈프리 모드][●📱] 일체형 */
    + '#v222ModeRow{gap:6px}'
    + '#v222ModeRow #v221EarBtn{border-top-right-radius:0 !important;border-bottom-right-radius:0 !important}'
    + '#v222ModeRow #v304EarModeBtn{border-top-left-radius:0 !important;border-bottom-left-radius:0 !important;margin-left:-10px !important;padding:6px 10px !important;min-width:48px !important}'
    + '#v222ModeRow #v304EarModeLab{display:inline-block;max-width:none !important;overflow:visible !important;font-size:15px !important;line-height:1 !important}'
    + '.v307hid{display:none !important}'
    + '/* ==== /v307 ==== */';
  function v307InjectCss(){
    try{
      if(document.getElementById('v307Css')) return;
      var st = document.createElement('style'); st.id = 'v307Css'; st.textContent = V307_CSS;
      (document.head || document.documentElement).appendChild(st);
    }catch(e){}
  }

  /* ===================== A/D. v294WikiFetch 3단계 폴백 ===================== */
  var V307_WIKI_KEY = 'jb294_wiki_photo_v1';
  var V307_WIKI_TTL = 30 * 24 * 3600 * 1000;
  var v307WikiMem = null;
  var v307WikiBusy = {};
  function v307WikiStore(){
    if(v307WikiMem) return v307WikiMem;
    v307WikiMem = {};
    try{ var raw = localStorage.getItem(V307_WIKI_KEY); if(raw){ var j = JSON.parse(raw); if(j && typeof j === 'object') v307WikiMem = j; } }catch(e){}
    return v307WikiMem;
  }
  function v307WikiCacheGet(key){
    try{
      var st = v307WikiStore(), e = st[key];
      if(!e) return undefined;
      var u = String(e.u == null ? '' : e.u);
      if(!u){ delete st[key]; try{ localStorage.setItem(V307_WIKI_KEY, JSON.stringify(st)); }catch(e1){} return undefined; }   /* v307: 빈 결과는 캐시하지 않는다 */
      if(e.ts && (Date.now() - e.ts) > V307_WIKI_TTL){ delete st[key]; return undefined; }
      return u;
    }catch(e0){ return undefined; }
  }
  function v307WikiCacheSet(key, url){
    try{
      var u = String(url || '');
      if(!u) return false;   /* v307: "" 영구 캐시 금지 */
      var st = v307WikiStore();
      st[key] = { u:u, ts:Date.now() };
      var ks = Object.keys(st);
      if(ks.length > 300){ ks.sort(function(a, b){ return (st[a].ts || 0) - (st[b].ts || 0); }); for(var i = 0; i < ks.length - 300; i++) delete st[ks[i]]; }
      localStorage.setItem(V307_WIKI_KEY, JSON.stringify(st));
      return true;
    }catch(e0){ return false; }
  }
  function v307WikiKey(name, dest){ return String(name == null ? '' : name).trim().toLowerCase() + '|' + String(dest == null ? '' : dest).trim().toLowerCase(); }
  function v307WikiQuery(name, dest){
    var q = String(name == null ? '' : name).trim();
    var d = String(dest == null ? '' : dest).trim();
    if(d && q.toLowerCase().indexOf(d.toLowerCase()) < 0) q += ' ' + d;
    return q;
  }
  function v307WikiStages(name, dest){
    var q = v307WikiQuery(name, dest); if(!q) return [];
    var e = encodeURIComponent(q);
    return [
      { type:'wiki', url:'https://en.wikipedia.org/w/api.php?action=query&generator=search&gsrsearch=' + e + '&gsrlimit=3&prop=pageimages&piprop=thumbnail&pithumbsize=480&format=json&origin=*' },
      { type:'wiki', url:'https://ko.wikipedia.org/w/api.php?action=query&generator=search&gsrsearch=' + e + '&gsrlimit=3&prop=pageimages&piprop=thumbnail&pithumbsize=480&format=json&origin=*' },
      { type:'commons', url:'https://commons.wikimedia.org/w/api.php?action=query&generator=search&gsrnamespace=6&gsrsearch=' + e + '&gsrlimit=3&prop=imageinfo&iiprop=url&iiurlwidth=480&format=json&origin=*' }
    ];
  }
  function v307WikiPick(st, j){
    try{
      if(!j || !j.query || !j.query.pages) return '';
      var pg = j.query.pages, ks = Object.keys(pg);
      if(st.type === 'commons'){
        for(var i = 0; i < ks.length; i++){
          var p = pg[ks[i]];
          var ii = p && p.imageinfo && p.imageinfo[0];
          var tu = ii ? String(ii.thumburl || ii.url || '') : '';
          if(/^https:\/\//i.test(tu)) return tu;
        }
        return '';
      }
      /* 페이지가 여러 개면 index(검색순)가 가장 앞선 썸네일 있는 페이지를 고른다 */
      var best = '', bestIdx = 1e9;
      for(var k = 0; k < ks.length; k++){
        var pp = pg[ks[k]];
        var th = pp && pp.thumbnail && pp.thumbnail.source ? String(pp.thumbnail.source) : '';
        if(/^https:\/\//i.test(th)){
          var ix = (typeof pp.index === 'number') ? pp.index : 999;
          if(ix < bestIdx){ bestIdx = ix; best = th; }
        }
      }
      return best;
    }catch(e){ return ''; }
  }
  /* v307WikiFetch(name, dest, cb) — en.wikipedia → ko.wikipedia → commons.wikimedia 3단계. 빈 결과는 캐시하지 않음 */
  function v307WikiFetch(name, dest, cb){
    var key = v307WikiKey(name, dest);
    var hit = v307WikiCacheGet(key);
    if(hit !== undefined){ try{ cb(hit, true); }catch(e0){} return false; }
    if(typeof fetch !== 'function'){ try{ cb('', false); }catch(e1){} return false; }
    var stages = v307WikiStages(name, dest);
    if(!stages.length){ try{ cb('', false); }catch(e2){} return false; }
    if(v307WikiBusy[key]){ v307WikiBusy[key].push(cb); return true; }
    v307WikiBusy[key] = [cb];
    var idx = 0, done = false;
    function finish(url){
      if(done) return; done = true;
      var q = v307WikiBusy[key] || []; delete v307WikiBusy[key];
      if(url) v307WikiCacheSet(key, url);
      for(var i = 0; i < q.length; i++){ try{ q[i](String(url || ''), false); }catch(e3){} }
    }
    function next(){
      if(idx >= stages.length){ finish(''); return; }
      var st = stages[idx++];
      var ctrl = null, tmr = null, settled = false;
      function step(val){
        if(settled) return; settled = true;
        try{ if(tmr){ clearTimeout(tmr); tmr = null; } }catch(e4){}
        if(val){ finish(val); return; }
        next();
      }
      try{
        if(typeof AbortController !== 'undefined'){ ctrl = new AbortController(); tmr = setTimeout(function(){ try{ ctrl.abort(); }catch(e5){} step(''); }, 5000); }
        else tmr = setTimeout(function(){ step(''); }, 5000);
      }catch(e6){ tmr = setTimeout(function(){ step(''); }, 5000); }
      try{
        var opts = { method:'GET', headers:{ 'Accept':'application/json' } };
        if(ctrl) opts.signal = ctrl.signal;
        Promise.resolve(fetch(st.url, opts)).then(function(r){ return (r && r.ok) ? r.json() : null; }).then(function(j){
          step(v307WikiPick(st, j));
        }, function(){ step(''); });
      }catch(e7){ step(''); }
    }
    next();
    return true;
  }
  try{ window.v307WikiFetch = v307WikiFetch; }catch(eW307w){ }

  /* ===================== D. 바가지 판독기 프롬프트(2026 물가·일반 식당 기준) ===================== */
  function v307Year(){ try{ return String((new Date()).getFullYear()); }catch(e){ return '2026'; } }
  function v307RipoffPrompt(langName, q){
    var yr = v307Year();
    var s = 'You are a fair-price checker helping a traveler abroad decide whether a price is fair in ' + yr + '.\\n'
      + 'Compare the price in the photo, or the price the traveler wrote, with what ordinary local restaurants, shops and markets normally charge for the same thing here in ' + yr + '.\\n'
      + 'Important: prices have risen recently. Do NOT compare against the cheapest street-stall or wholesale low-end price — use the typical price at a normal, ordinary local restaurant or store.\\n'
      + 'Answer in ' + langName + '.\\n'
      + 'Start your answer with exactly one of these three verdicts as a single emoji: 🟢 (fair price) / 🟡 (a bit pricey) / 🔴 (well above average)\\n'
      + 'Then in at most 2 short lines: the usual local price range in the local currency, and one line on what to do (buy, bargain or walk away).\\n'
      + 'No greeting, no markdown, no code fence. Never invent a price you cannot see — if the price is missing, ask for it in one line instead of a verdict.';
    var t = String(q == null ? '' : q).trim();
    if(t) s += '\\nThe traveler says: ' + t;
    return s;
  }
  try{ window.v307RipoffPrompt = v307RipoffPrompt; }catch(eW307r){ }

  /* ===================== D. 호텔 1박 예산 칩 + 프롬프트 주입 ===================== */
  var v307Budget = '';
  var V307_BUDGETS = [
    { id:'', k:'budgetAll', en:'any budget (no limit)' },
    { id:'30000', k:'budget1', en:'at most 30,000 KRW (about US$22) per night' },
    { id:'30000-50000', k:'budget2', en:'30,000–50,000 KRW (about US$22–37) per night' },
    { id:'50000-100000', k:'budget3', en:'50,000–100,000 KRW (about US$37–74) per night' },
    { id:'100000-200000', k:'budget4', en:'100,000–200,000 KRW (about US$74–148) per night' },
    { id:'200000-', k:'budget5', en:'200,000 KRW (about US$148) or more per night — comfortable luxury stays' }
  ];
  function v307BudgetDef(id){
    for(var i = 0; i < V307_BUDGETS.length; i++){ if(V307_BUDGETS[i].id === String(id == null ? '' : id)) return V307_BUDGETS[i]; }
    return null;
  }
  function v307HotelsPromptExtra(){
    var b = v307BudgetDef(v307Budget);
    if(!b || !b.id) return '';
    return ' 1-night budget filter (IMPORTANT — the traveler selected this budget): every one of the 5 hotels must have a typical nightly price ' + b.en + '. Use the local currency equivalent and keep all 5 within this budget range.';
  }
  try{ window.v307HotelsPromptExtra = v307HotelsPromptExtra; }catch(eW307b){ }
  function v307PaintBudgetChips(){
    var tabs = v307El('v218HotelTabs'); if(!tabs || !tabs.parentNode) return;
    var box = v307El('v307HotelBudget');
    if(!box){
      box = document.createElement('div'); box.id = 'v307HotelBudget'; box.setAttribute('role', 'group');
      box.setAttribute('aria-label', '1-night budget');
      if(tabs.parentNode) tabs.parentNode.appendChild(box);
    } else if(box.parentNode !== tabs.parentNode){ tabs.parentNode.appendChild(box); }
    var h = '';
    for(var i = 0; i < V307_BUDGETS.length; i++){
      var b = V307_BUDGETS[i], on = (String(b.id) === String(v307Budget));
      h += '<button type="button" class="v307bchip' + (on ? ' on' : '') + '" data-v307-budget="' + v307Esc(b.id) + '" aria-pressed="' + (on ? 'true' : 'false') + '">' + v307Esc(v307T(b.k)) + '</button>';
    }
    if(box.getAttribute('data-v307-sig') !== h){ box.innerHTML = h; box.setAttribute('data-v307-sig', h); }
  }
  function v307SetBudget(id){
    var d = v307BudgetDef(id); if(!d) d = V307_BUDGETS[0];
    v307Budget = d.id;
    v307PaintBudgetChips();
    try{
      var cache = window.jb218 && typeof window.jb218.hotelCache === 'function' ? window.jb218.hotelCache() : null;
      if(cache){ var ks = Object.keys(cache); for(var i = 0; i < ks.length; i++){ try{ delete cache[ks[i]]; }catch(e0){} } }
      if(window.jb218 && typeof window.jb218.runHotels === 'function') window.jb218.runHotels(window.jb218.hotelType());
    }catch(e){}
  }

  /* ===================== D. 구글 사진 보기 링크 ===================== */
  function v307GoogleImgUrl(q){
    return 'https://www.google.com/search?tbm=isch&q=' + encodeURIComponent(String(q == null ? '' : q).trim());
  }
  function v307OpenUrl(u){
    u = String(u || ''); if(!u) return false;
    try{ if(window.jb215 && typeof window.jb215.openUrl === 'function'){ if(window.jb215.openUrl(u)) return true; } }catch(e0){}
    try{ var A = window.AndroidNative; if(A && typeof A.openExternalUrl === 'function'){ if(A.openExternalUrl(u)) return true; } }catch(e1){}
    try{ if(window.open){ if(window.open(u, '_blank')) return true; } }catch(e2){}
    try{ location.href = u; return true; }catch(e3){}
    return false;
  }

  /* ===================== C. 사진 일기 — 괄호 중복 정리 · 포스트카드 · PNG ===================== */
  function v307CleanParens(s){
    var t = String(s == null ? '' : s);
    for(var i = 0; i < 3; i++){
      var n = t.replace(/\(([^()]{1,30})\)\s*\(\1\)/g, '($1)').replace(/（([^（）]{1,30})）\s*（\1）/g, '（$1）')
        .replace(/（([^（）]{1,30})）\s*\(\1\)/g, '（$1）').replace(/\(([^()]{1,30})\)\s*（\1）/g, '($1)');
      if(n === t) break;
      t = n;
    }
    return t;
  }
  function v307DedupeDiaryDom(){
    var m = v307El('v265DiaryModal'); if(!m || m.hidden) return;
    var sel = ['v265DiaryBody', 'v265DiaryDayTitle'];
    for(var i = 0; i < sel.length; i++){
      var e = v307El(sel[i]); if(!e) continue;
      var walker = document.createTreeWalker ? document.createTreeWalker(e, 4, null, false) : null;
      if(walker){
        var n, changed = false;
        while((n = walker.nextNode())){
          var c = v307CleanParens(n.nodeValue);
          if(c !== n.nodeValue){ n.nodeValue = c; changed = true; }
        }
        if(changed) return;
      } else {
        var c2 = v307CleanParens(e.textContent);
        if(c2 !== e.textContent) e.textContent = c2;
      }
    }
    var stops = m.querySelectorAll ? m.querySelectorAll('.v265dStop') : [];
    for(var k = 0; k < stops.length; k++){
      var sp = stops[k];
      var small = sp.querySelector ? sp.querySelector('small') : null;
      var nameSpan = sp.children && sp.children.length ? sp.children[sp.children.length - 1] : null;
      if(small){
        var o = String(small.textContent || '').replace(/^\s*\(|\)\s*$/g, '').trim();
        var before = small.previousSibling;
        var nmTxt = before && before.nodeType === 3 ? String(before.nodeValue || '') : '';
        if(o && nmTxt && nmTxt.indexOf('(' + o + ')') >= 0){ small.style.display = 'none'; }
      }
      var full = v307CleanParens(sp.textContent);
      if(full !== sp.textContent && nameSpan){
        /* 안전하게 이름 쪽 텍스트 노드만 정리 */
        if(nameSpan.firstChild && nameSpan.firstChild.nodeType === 3){ nameSpan.firstChild.nodeValue = v307CleanParens(nameSpan.firstChild.nodeValue); }
      }
    }
  }
  var v307PcOpen = false;
  function v307DiaryDay(){
    try{
      var m = v307El('v265DiaryModal'); if(!m) return null;
      var date = (v307El('v265DiaryDate') || {}).textContent || '';
      var title = (v307El('v265DiaryDayTitle') || {}).textContent || '';
      var body = (v307El('v265DiaryBody') || {}).textContent || '';
      var imgs = [];
      var row = v307El('v283PolaRow');
      if(row && row.querySelectorAll){ var ii = row.querySelectorAll('img'); for(var i = 0; i < ii.length; i++){ if(ii[i].src) imgs.push(ii[i].src); } }
      var route = [];
      var rt = v307El('v265DiaryRoute');
      if(rt && rt.children){ for(var k = 0; k < rt.children.length; k++){ var tx = String(rt.children[k].textContent || '').replace(/\s+/g, ' ').trim(); if(tx) route.push(tx); } }
      return { date:v307CleanParens(date), title:v307CleanParens(title), body:v307CleanParens(body), imgs:imgs, route:route };
    }catch(e){ return null; }
  }
  function v307PostcardBuild(){
    var pc = v307El('v307Postcard'); if(!pc) return null;
    var wrap = pc.querySelector ? pc.querySelector('.v307pcWrap') : null;
    if(!wrap) return null;
    wrap.innerHTML = '';
    var scrap = v307El('v283Scrap');
    if(scrap){
      var cl = scrap.cloneNode(true);
      /* 복제 안의 사진 버튼은 클릭해도 닫히게 두고, 텍스트만 정리 */
      try{
        var b = cl.querySelector('#v265DiaryBody'); if(b) b.textContent = v307CleanParens(b.textContent);
        var t = cl.querySelector('#v265DiaryDayTitle'); if(t) t.textContent = v307CleanParens(t.textContent);
        /* 복제본은 id 를 떼어 원본과 중복 id 가 되지 않게 (스타일은 클래스 기준) */
        var idd = cl.querySelectorAll ? cl.querySelectorAll('[id]') : [];
        for(var di0 = 0; di0 < idd.length; di0++){ try{ idd[di0].removeAttribute('id'); }catch(e00){} }
      }catch(e0){}
      wrap.appendChild(cl);
    }
    var hint = document.createElement('p'); hint.className = 'v307pcHint'; hint.textContent = v307T('pcHint');
    wrap.appendChild(hint);
    return pc;
  }
  function v307PostcardOpen(){
    var pc = v307El('v307Postcard');
    if(!pc){
      pc = document.createElement('div'); pc.id = 'v307Postcard'; pc.hidden = true;
      pc.innerHTML = '<div class="v307pcWrap"></div><div id="v307PcBar"><button type="button" class="ghost" id="v307PcSave"></button><button type="button" id="v307PcShare"></button></div>';
      document.body.appendChild(pc);
      v307On(pc, 'click', function(ev){
        var btn = v307Closest(ev.target, '#v307PcBar button');
        if(btn){
          try{ if(ev && ev.stopPropagation) ev.stopPropagation(); }catch(e0){}
          if(btn.id === 'v307PcSave') v307PostcardSave();
          else v307PostcardShare();
          return;
        }
        try{ if(ev && ev.stopPropagation) ev.stopPropagation(); }catch(ePcS){}
        v307PostcardClose();
      });
    }
    v307PostcardBuild();
    var sv = v307El('v307PcSave'), sh = v307El('v307PcShare');
    if(sv) sv.textContent = v307T('pcSave');
    if(sh) sh.textContent = v307T('pcShare');
    pc.hidden = false;
    v307PcOpen = true;
    try{ document.body.classList.add('v307PcOpen'); }catch(e1){}
    try{ history.pushState({ v307pc:1 }, ''); }catch(e2){}
    return true;
  }
  function v307PostcardClose(){
    if(!v307PcOpen) return false;
    var pc = v307El('v307Postcard'); if(pc) pc.hidden = true;
    v307PcOpen = false;
    try{ document.body.classList.remove('v307PcOpen'); }catch(e0){}
    return true;
  }
  function v307WrapText(ctx, text, x, y, maxW, lh){
    var paras = String(text || '').split(/\n/);
    for(var p = 0; p < paras.length; p++){
      var line = '', para = paras[p];
      if(!para){ y += lh; continue; }
      var words = para.split(/(\s+)/);
      for(var i = 0; i < words.length; i++){
        var w = words[i]; if(!w) continue;
        var test = line + w;
        if(ctx.measureText(test).width > maxW && line){ ctx.fillText(line.replace(/\s+$/, ''), x, y); y += lh; line = w.replace(/^\s+/, ''); }
        else line = test;
      }
      if(line){ ctx.fillText(line.replace(/\s+$/, ''), x, y); y += lh; }
    }
    return y;
  }
  function v307LoadImg(src){
    return new Promise(function(res){ try{ var im = new Image(); im.onload = function(){ res(im); }; im.onerror = function(){ res(null); }; im.src = src; }catch(e){ res(null); } });
  }
  function v307PostcardCanvas(cb){
    try{
      var d = v307DiaryDay(); if(!d){ cb(''); return; }
      var W = 720, pad = 34, lh = 34, fs = 22;
      var bodyLines = String(d.body || '').split(/\n/);
      var estH = 170 + Math.max(1, bodyLines.length) * 30 + Math.ceil(String(d.body || '').length / 26) * lh + (d.imgs.length ? 230 : 0) + 120;
      var H = Math.max(900, Math.min(2400, estH));
      Promise.all(d.imgs.slice(0, 3).map(v307LoadImg)).then(function(imgs){
        try{
          var cv = document.createElement('canvas'); cv.width = W; cv.height = H;
          var ctx = cv.getContext('2d');
          if(!ctx){ cb(''); return; }
          ctx.fillStyle = '#fffdf4'; ctx.fillRect(0, 0, W, H);
          /* 줄노트 */
          ctx.strokeStyle = 'rgba(96,165,250,.28)'; ctx.lineWidth = 1.5;
          for(var y = 96; y < H - 20; y += 31){ ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke(); }
          ctx.strokeStyle = 'rgba(239,98,108,.4)'; ctx.lineWidth = 2;
          ctx.beginPath(); ctx.moveTo(44, 0); ctx.lineTo(44, H); ctx.stroke();
          /* 노란 테이프 + 티켓 */
          ctx.save(); ctx.translate(W - 210, 34); ctx.rotate(0.08);
          ctx.fillStyle = '#fde68a'; ctx.fillRect(0, 0, 180, 74);
          ctx.strokeStyle = '#d9a520'; ctx.strokeRect(0, 0, 180, 74);
          ctx.fillStyle = '#7c2d12'; ctx.font = '900 13px sans-serif'; ctx.fillText('✈️ BOARDING PASS', 12, 24);
          ctx.fillStyle = '#111827'; ctx.font = '900 22px sans-serif'; ctx.fillText('TRAVEL DIARY', 12, 52);
          ctx.restore();
          /* 날짜 · 제목 */
          var y2 = 110;
          ctx.fillStyle = '#c2410c'; ctx.font = '700 22px sans-serif';
          ctx.fillText(d.date || '', pad + 24, y2); y2 += 42;
          if(d.title){
            ctx.fillStyle = '#3b2a1a'; ctx.font = '900 34px sans-serif';
            y2 = v307WrapText(ctx, d.title, pad + 24, y2, W - pad * 2 - 24, 42) + 8;
          }
          /* 폴라로이드 사진 */
          var px = pad + 20, py = y2 + 12, pw = 190, ph = 190, gap = 20, drawn = 0;
          for(var i = 0; i < imgs.length && i < 3; i++){
            var im = imgs[i]; if(!im) continue;
            var x = px + (drawn % 3) * (pw + gap);
            ctx.save(); ctx.translate(x + pw / 2, py + ph / 2); ctx.rotate((i % 2 ? 0.05 : -0.06));
            ctx.shadowColor = 'rgba(0,0,0,.25)'; ctx.shadowBlur = 12; ctx.shadowOffsetY = 5;
            ctx.fillStyle = '#fff'; ctx.fillRect(-pw / 2, -ph / 2, pw, ph + 34);
            ctx.shadowColor = 'transparent';
            var s = Math.min(pw - 16, ph - 16), iw = im.naturalWidth || im.width || 1, ih = im.naturalHeight || im.height || 1;
            var sc = Math.max(s / iw, s / ih), sw = s / sc, sh = s / sc;
            try{ ctx.drawImage(im, (iw - sw) / 2, (ih - sh) / 2, sw, sh, -pw / 2 + 8, -ph / 2 + 8, s, s); }catch(e1){}
            ctx.restore(); drawn++;
          }
          if(drawn) y2 = py + ph + 60;
          /* 본문 */
          ctx.fillStyle = '#38322a'; ctx.font = '600 ' + fs + 'px sans-serif';
          y2 = v307WrapText(ctx, d.body || '', pad + 24, y2 + 18, W - pad * 2 - 24, lh);
          /* 동선 */
          if(d.route && d.route.length){
            y2 += 16; ctx.fillStyle = '#6b5c4b'; ctx.font = '700 18px sans-serif';
            for(var r = 0; r < d.route.length && y2 < H - 30; r++){
              y2 = v307WrapText(ctx, '• ' + d.route[r], pad + 24, y2, W - pad * 2 - 24, 26);
            }
          }
          var url = '';
          try{ url = cv.toDataURL('image/png'); }catch(e2){ url = ''; }
          cb(url || '');
        }catch(e3){ cb(''); }
      }, function(){ cb(''); });
    }catch(e0){ cb(''); }
  }
  function v307PostcardSave(){
    v307PostcardCanvas(function(url){
      if(!url){ v307Toast(v307T('pcSaveFail')); return; }
      var name = 'june-bee-diary-' + v307TodayKey() + '.png';
      try{
        var A = window.AndroidNative;
        if(A && typeof A.savePngToGallery === 'function'){
          var r = String(A.savePngToGallery(url, name) || '');
          if(r.indexOf('ok:') === 0){ v307Toast(v307T('pcSaved')); return; }
          v307Toast(v307T('pcSaveFail')); return;
        }
      }catch(e0){}
      try{
        var a = document.createElement('a'); a.href = url; a.download = name; document.body.appendChild(a); a.click();
        setTimeout(function(){ try{ a.parentNode.removeChild(a); }catch(e1){} }, 100);
        v307Toast(v307T('pcSaved'));
      }catch(e2){ v307Toast(v307T('pcSaveFail')); }
    });
  }
  function v307PostcardShare(){
    var d = v307DiaryDay() || {};
    var text = ((d.title || '') + (d.date ? ' · ' + d.date : '')).trim();
    v307PostcardCanvas(function(url){
      if(!url){ v307Toast(v307T('pcShareFail')); return; }
      try{
        var A = window.AndroidNative;
        if(A && typeof A.shareImage === 'function'){
          var r = String(A.shareImage(url, text) || '');
          if(r === 'ok'){ v307Toast(v307T('pcShared')); return; }
        }
      }catch(e0){}
      try{
        if(navigator && typeof navigator.share === 'function'){
          var bin = atob(url.split(',')[1]), len = bin.length, bytes = new Uint8Array(len);
          for(var i = 0; i < len; i++) bytes[i] = bin.charCodeAt(i);
          var file = null;
          try{ file = new File([bytes], 'june-bee-diary.png', { type:'image/png' }); }catch(e1){ file = null; }
          if(file && navigator.canShare && navigator.canShare({ files:[file] })){
            navigator.share({ files:[file], text:text }).then(function(){ v307Toast(v307T('pcShared')); }, function(){});
            return;
          }
          navigator.share({ title:'June bee travel diary', text:text }).then(function(){ v307Toast(v307T('pcShared')); }, function(){});
          return;
        }
      }catch(e2){}
      /* 공유 API 가 없으면 사진첩 저장으로 대신 */
      try{
        var A2 = window.AndroidNative;
        if(A2 && typeof A2.savePngToGallery === 'function'){
          var r2 = String(A2.savePngToGallery(url, 'june-bee-diary-' + v307TodayKey() + '.png') || '');
          if(r2.indexOf('ok:') === 0){ v307Toast(v307T('pcSaved')); return; }
        }
      }catch(e3){}
      v307Toast(v307T('pcShareFail'));
    });
  }
  function v307DiarySavedDelete(id){
    try{
      var raw = localStorage.getItem('jb265_diaries_v1');
      var list = raw ? JSON.parse(raw) : [];
      if(!(list && list.length)) return false;
      var out = [];
      for(var i = 0; i < list.length; i++){ if(list[i] && String(list[i].id) !== String(id)) out.push(list[i]); }
      localStorage.setItem('jb265_diaries_v1', JSON.stringify(out));
      var box = v307El('v265DiarySaved');
      if(box){
        var items = box.querySelectorAll ? box.querySelectorAll('[data-v265-diary]') : [];
        for(var k = 0; k < items.length; k++){
          if(String(items[k].getAttribute('data-v265-diary')) === String(id)){ var row = items[k].parentNode && items[k].parentNode.classList && items[k].parentNode.classList.contains('v265dSavedRow') ? items[k].parentNode : items[k]; if(row.parentNode) row.parentNode.removeChild(row); }
        }
        if(!out.length) box.innerHTML = '<div class="v265dEmpty">' + v307Esc(v307T('diaryDeleted')) + '</div>';
      }
      v307Toast(v307T('diaryDeleted'));
      return true;
    }catch(e){ return false; }
  }
  function v307DecorateDiarySaved(){
    var box = v307El('v265DiarySaved'); if(!box) return;
    if(!box.querySelectorAll) return;
    var items = box.querySelectorAll('.v265dSavedItem[data-v265-diary]');
    for(var i = 0; i < items.length; i++){
      var it = items[i];
      if(it.getAttribute('data-v307-delrow') === '1') continue;
      it.setAttribute('data-v307-delrow', '1');
      var id = String(it.getAttribute('data-v265-diary') || '');
      var row = document.createElement('div'); row.className = 'v265dSavedRow';
      if(it.parentNode){
        it.parentNode.insertBefore(row, it); row.appendChild(it);
        var db = document.createElement('button'); db.type = 'button'; db.className = 'v307diaryDel'; db.textContent = '🗑️';
        db.setAttribute('data-v307-diarydel', id); db.setAttribute('aria-label', v307T('diaryDelConfirm')); db.title = v307T('diaryDelConfirm');
        row.appendChild(db);
      }
    }
  }

  /* ===================== C10 괄호 중복 정리 — 일기 모달 옵저버 ===================== */
  function v307StartDiaryObserver(){
    var modal = v307El('v265DiaryModal'); if(!modal || typeof MutationObserver !== 'function') return;
    /* v313 ⚡ 다이어 본문 변경 폭주 → 90ms 디바운스 · 숨은 모달/화면은 즉시 skip */
    var tmr = 0;
    var mo = new MutationObserver(function(){
      try{ if(modal.hidden) return; }catch(eH){}
      if(typeof v313Hidden === 'function' && v313Hidden('v307DiaryObs')) return;
      if(tmr) clearTimeout(tmr);
      tmr = setTimeout(function(){ tmr = 0; try{ v307DedupeDiaryDom(); v307DecorateDiarySaved(); }catch(e){} }, 90);
    });
    try{ mo.observe(modal, { childList:true, subtree:true, characterData:true, attributes:true, attributeFilter:['hidden'] }); }catch(e){}
  }

  /* ===================== B. 커뮤니티 — 블로그 목록 · 글쓰기 · 상세 · 삭제 · Q&A 칩 ===================== */
  function jb276Get(){ try{ return window.jb276 || null; }catch(e){ return null; } }
  /* v354: jb276.state(객체) 를 함수처럼 부르면 TypeError 가 try/catch 에 삼켜지던 버그 수정 */
  function jb276St(j){
    try{ var s = j && j.state; if(typeof s === 'function') return s(); if(s && typeof s === 'object') return s; }catch(e){}
    return null;
  }
  function commLocalKey(){ try{ var j = jb276Get(); return (j && j.LOCAL_KEY) || 'jb276_comm_local_v1'; }catch(e){ return 'jb276_comm_local_v1'; } }
  function commKindOfList(el){
    if(!el) return '';
    if(el.id === 'v276QaList') return 'qa';
    if(el.id === 'v276DiaryList' || el.id === 'v276BestList') return 'diary';
    if(el.id === 'v276BoardList') return 'board';
    return '';
  }
  function commListIdFor(kind){ return kind === 'qa' ? 'v276QaList' : (kind === 'diary' ? 'v276DiaryList' : 'v276BoardList'); }
  function v307MineAh(art){
    try{
      var b = art.querySelector ? art.querySelector('[data-v276-block]') : null;
      var j = jb276Get();
      var ah = b && b.getAttribute ? String(b.getAttribute('data-v276-block') || '') : '';
      return !!(ah && j && typeof j.ah === 'function' && ah === j.ah());
    }catch(e){ return false; }
  }
  function v307PostIdOf(art){
    return art && art.getAttribute ? String(art.getAttribute('data-v276-post') || '') : '';
  }
  function v307DecoratePost(art){
    if(!art || art.getAttribute('data-v307row') === '1') return;
    art.setAttribute('data-v307row', '1');
    try{ art.classList.add('v307row'); }catch(e0){}
    var id = v307PostIdOf(art);
    var likes = 0;
    try{ var lk = art.querySelector('[data-v276-like] span'); if(lk) likes = parseInt(String(lk.textContent || '0'), 10) || 0; }catch(e1){}
    var cc = 0;
    try{ var rs = art.querySelectorAll('.v276reply'); cc = rs ? rs.length : 0; }catch(e2){}
    var nick = '';
    try{ var nk = art.querySelector('.v276postMe'); nick = nk ? String(nk.textContent || '').trim() : ''; }catch(e3){}
    var meta = document.createElement('div'); meta.className = 'v307rowMeta';
    var badge = null; try{ badge = art.querySelector('.v288AiBadge'); }catch(e4){}
    var html = '';
    if(badge && badge.outerHTML) html += badge.outerHTML;
    if(nick) html += '<span>' + v307Esc(nick) + '</span>';
    html += '<span data-v307-like="1">' + v307Esc(v307T('detailLikeCnt', { n:String(likes) })) + '</span><span data-v307-cmt="1">' + v307Esc(v307T('detailCommentCnt', { n:String(cc) })) + '</span>';   /* v365 (#17): 게시글 메타 앞 이모지(👍·💬) 제거 */
    meta.innerHTML = html;
    var ttl = art.querySelector ? art.querySelector('.v276postTtl') : null;
    if(ttl && ttl.parentNode){ ttl.parentNode.insertBefore(meta, ttl.nextSibling); } else { art.appendChild(meta); }
    /* 내 글이면 🗑️ 삭제 버튼 추가 */
    if(id && v307MineAh(art)){
      var acts = art.querySelector ? art.querySelector('.v276postActs') : null;
      if(acts && !acts.querySelector('[data-v307-del]')){
        var db = document.createElement('button'); db.type = 'button'; db.className = 'v307kdel';
        db.setAttribute('data-v307-del', id); db.setAttribute('data-v307-delkind', '');
        db.textContent = v307T('del');
        acts.appendChild(db);
      }
    }
  }
  function v307DecorateFeed(list){
    if(!list || !list.querySelectorAll) return;
    var arts = list.querySelectorAll('article.v276post');
    for(var i = 0; i < arts.length; i++) v307DecoratePost(arts[i]);
    if(list.id === 'v276QaList') v307QaPaintChips();
    v307ApplyQaFilter();
  }
  /* Q&A 전체 공개 + 지역 필터 칩 */
  var v307QaCity = '';
  function v307QaSetAll(){
    try{ var j = jb276Get(); var stq = jb276St(j); if(stq){ if(!stq.cityFilterOff){ stq.cityFilterOff = true; try{ if(typeof window.v291PaintCommBar === 'function') window.v291PaintCommBar(); }catch(e0){} } } }catch(e){}
  }
  function v307QaCities(){
    var list = v307El('v276QaList'); var out = [], seen = {};
    if(!list || !list.querySelectorAll) return out;
    var arts = list.querySelectorAll('article.v276post');
    for(var i = 0; i < arts.length; i++){
      var room = arts[i].querySelector ? arts[i].querySelector('.v276postRoom') : null;
      var t = room ? String(room.textContent || '') : '';
      var m = t.match(/(?:📍|🗓️)\s*([^·]+)/);
      var c = m ? String(m[1] || '').trim() : '';
      if(!c) continue;
      var key = c.toLowerCase();
      if(!seen[key]){ seen[key] = 1; out.push(c); }
    }
    return out;
  }
  function v307QaPaintChips(){
    var panel = v307El('v276QaPanel'); if(!panel) return;
    var box = v307El('v307QaChips');
    if(!box){
      box = document.createElement('div'); box.id = 'v307QaChips';
      var list = v307El('v276QaList');
      if(list && list.parentNode) list.parentNode.insertBefore(box, list);
    }
    var cities = v307QaCities();
    var valid = false; for(var i = 0; i < cities.length; i++){ if(cities[i].toLowerCase() === v307QaCity.toLowerCase()) valid = true; }
    if(v307QaCity && !valid) v307QaCity = '';
    var h = '<button type="button" class="v307qchip' + (!v307QaCity ? ' on' : '') + '" data-v307-qacity="">' + v307Esc(v307T('qaAll')) + '</button>';
    for(var k = 0; k < cities.length && k < 12; k++){
      var c = cities[k]; var on = (c.toLowerCase() === v307QaCity.toLowerCase());
      h += '<button type="button" class="v307qchip' + (on ? ' on' : '') + '" data-v307-qacity="' + v307Esc(c) + '">' + v307Esc(c) + '</button>';   /* v365 (#17): 현지 Q&A 지역 필터 📍 제거 */
    }
    if(box.getAttribute('data-v307-sig') !== h){ box.innerHTML = h; box.setAttribute('data-v307-sig', h); }
  }
  function v307ApplyQaFilter(){
    var list = v307El('v276QaList'); if(!list || !list.querySelectorAll) return;
    var arts = list.querySelectorAll('article.v276post');
    if(!arts.length) return;
    for(var i = 0; i < arts.length; i++){
      var show = true;
      if(v307QaCity){
        var room = arts[i].querySelector ? arts[i].querySelector('.v276postRoom') : null;
        var tx = room ? String(room.textContent || '').toLowerCase() : '';
        show = tx.indexOf(v307QaCity.toLowerCase()) >= 0;
      }
      try{ arts[i].style.display = show ? '' : 'none'; }catch(e){}
    }
  }

  /* 글쓰기 버튼 + 작성칸 접기/열기 */
  var V307_COMPOSERS = {
    share: { panel:'v276SharePanel', ids:['v276DiaryMode', 'v276DiaryWarn', 'v276DiaryTitle', 'v276DiaryBody', 'v276DiaryDaily', 'v276DiaryPost'] },
    board: { panel:'v276BoardPanel', ids:['v276BoardMode', 'v276BoardWarn', 'v276BoardCity', 'v276BoardRoom', 'v276BoardTitle', 'v276BoardBody', 'v276BoardDaily', 'v276BoardPost'] },
    qa: { panel:'v276QaPanel', ids:['v276QaMode', 'v276QaWarn', 'v276QaCity', 'v276QaTitle', 'v276QaBody', 'v276QaDaily', 'v276QaPost'] }
  };
  function v307ComposerNodes(kind){
    var def = V307_COMPOSERS[kind]; var out = [];
    var panel = v307El(def.panel); if(!panel) return out;
    for(var i = 0; i < def.ids.length; i++){
      var el = v307El(def.ids[i]); if(!el) continue;
      var n = el;
      /* 입력칸은 감싸는 .v276field 체를 접는다 */
      if(n.classList && n.classList.contains('v276field')) { out.push(n); continue; }
      var p = n.parentNode;
      if(p && p.classList && p.classList.contains('v276field')) out.push(p); else out.push(n);
    }
    return out;
  }
  function v307SetComposerOpen(kind, open){
    var def = V307_COMPOSERS[kind]; var panel = v307El(def.panel); if(!panel) return;
    var nodes = v307ComposerNodes(kind);
    for(var i = 0; i < nodes.length; i++){ try{ nodes[i].style.display = open ? '' : 'none'; }catch(e){} }
    try{ if(open) panel.classList.add('v307-open'); else panel.classList.remove('v307-open'); }catch(e1){}
    var btn = v307El('v307WriteBtn-' + kind);
    if(btn){
      btn.classList.toggle('on', !!open);
      btn.textContent = open ? v307T('cancel') : v307T('write');
    }
    if(open){ try{ panel.scrollIntoView && panel.scrollIntoView({ block:'start' }); }catch(e2){} var f = nodes.length ? nodes[nodes.length - 1] : null; }
    v307WriteState[kind] = !!open;
  }
  var v307WriteState = {};
  function v307SetupComposers(){
    for(var kind in V307_COMPOSERS){
      if(!Object.prototype.hasOwnProperty.call(V307_COMPOSERS, kind)) continue;
      var def = V307_COMPOSERS[kind];
      var panel = v307El(def.panel); if(!panel) continue;
      if(v307El('v307WriteBtn-' + kind)) continue;
      v307SetComposerOpen(kind, false);
      var ph = panel.querySelector ? panel.querySelector('.v276ph') : null;
      if(!ph) continue;
      var btn = document.createElement('button'); btn.type = 'button'; btn.id = 'v307WriteBtn-' + kind; btn.className = 'v307writeBtn';
      btn.textContent = v307T('write');
      (function(kd){
        v307On(btn, 'click', function(ev){
          try{ if(ev && ev.preventDefault) ev.preventDefault(); }catch(e0){}
          try{ if(ev && ev.stopPropagation) ev.stopPropagation(); }catch(e1){}
          v307SetComposerOpen(kd, !v307WriteState[kd]);
        });
      })(kind);
      ph.appendChild(btn);
    }
  }

  /* 상세 보기 */
  var v307DetailState = { kind:'', id:'' };
  function v307EnsureDetail(){
    var ov = v307El('v307PostDetail');
    if(ov) return ov;
    ov = document.createElement('div'); ov.id = 'v307PostDetail'; ov.className = 'v307modal'; ov.hidden = true;
    ov.innerHTML = '<div class="v307sheet" role="dialog" aria-modal="true"><div id="v307DetailTop"><button type="button" class="v307sheetX" id="v307DetailBack">←</button><b id="v307DetailHead"></b><button type="button" class="v307sheetX" id="v307DetailClose">✕</button></div><div id="v307DetailBody"></div></div>';
    document.body.appendChild(ov);
    v307On(v307El('v307DetailBack'), 'click', function(){ v307DetailClose(); });
    v307On(v307El('v307DetailClose'), 'click', function(){ v307DetailClose(); });
    v307On(ov, 'click', function(ev){
      if(ev && ev.target === ov){ v307DetailClose(); return; }
      var del = v307Closest(ev.target, '[data-v307-del]');
      if(del){ try{ if(ev && ev.stopPropagation) ev.stopPropagation(); }catch(e0){} v307AskDelete(v307DetailState.kind, String(del.getAttribute('data-v307-del') || '')); return; }
      var j = jb276Get();
      var wasSend = !!v307Closest(ev.target, '[data-v276-reply-send]');
      if(j && typeof j.feedClick === 'function'){
        try{ j.feedClick(v307DetailState.kind, ev); }catch(e1){}
      }
      if(wasSend){
        /* 답글 전송 뒤 입력칸 비우기(목록 입력칸 + 상세 복제칸) — 새로고침 때 옛 글씨가 되살아나지 않게 */
        try{
          var ob = v307El('v307DetailBody'); var oi = ob ? ob.querySelector('[data-v276-reply-in]') : null; if(oi) oi.value = '';
          var ls = v307El(commListIdFor(v307DetailState.kind)); var li = ls ? ls.querySelector('[data-v276-reply-in]') : null; if(li) li.value = '';
        }catch(eS0){}
      }
      setTimeout(function(){ v307RefreshDetail(); }, 450);
      setTimeout(function(){ v307RefreshDetail(); }, 1400);
    });
    v307On(ov, 'input', function(ev){
      var inp = v307Closest(ev.target, '[data-v276-reply-in]');
      if(!inp) return;
      var id = inp.getAttribute('data-v276-reply-in');
      var list = v307El(commListIdFor(v307DetailState.kind));
      if(list && list.querySelectorAll){
        var arr = list.querySelectorAll('[data-v276-reply-in]');
        for(var i = 0; i < arr.length; i++){ if(arr[i].getAttribute('data-v276-reply-in') === id) arr[i].value = inp.value; }
      }
    });
    return ov;
  }
  function v307OpenDetail(kind, art){
    var ov = v307EnsureDetail(); if(!ov) return false;
    var id = v307PostIdOf(art);
    if(!id) return false;
    v307DetailState.kind = kind; v307DetailState.id = id;
    var body = v307El('v307DetailBody'); if(!body) return false;
    body.innerHTML = '';
    var cl = art.cloneNode(true);
    try{ cl.classList.remove('v307row'); }catch(e0){}
    var rm = cl.querySelector ? cl.querySelector('.v307rowMeta') : null; if(rm && rm.parentNode) rm.parentNode.removeChild(rm);
    var dt = cl.querySelector ? cl.querySelector('.v276postTtl') : null;
    v307El('v307DetailHead').textContent = dt ? String(dt.textContent || '') : '';
    var back = v307El('v307DetailBack'); if(back) back.textContent = v307T('detailBack');
    body.appendChild(cl);
    ov.hidden = false;
    try{ ov.setAttribute('data-v307-kind', kind); }catch(e1){}
    return true;
  }
  function v307RefreshDetail(){
    var ov = v307El('v307PostDetail'); if(!ov || ov.hidden) return;
    var kind = v307DetailState.kind, id = v307DetailState.id; if(!kind || !id) return;
    var list = v307El(commListIdFor(kind)); if(!list) return;
    var art = null;
    try{ art = list.querySelector('article.v276post[data-v276-post="' + String(id).replace(/"/g, '') + '"]'); }catch(e){}
    if(!art){ v307DetailClose(); return; }
    var body = v307El('v307DetailBody'); if(!body) return;
    var oldInp = body.querySelector ? body.querySelector('[data-v276-reply-in]') : null;
    var typed = oldInp ? String(oldInp.value || '') : '';
    var top = 0; try{ top = body.scrollTop || 0; }catch(e0){}
    body.innerHTML = '';
    var cl = art.cloneNode(true);
    try{ cl.classList.remove('v307row'); }catch(e1){}
    var rm = cl.querySelector ? cl.querySelector('.v307rowMeta') : null; if(rm && rm.parentNode) rm.parentNode.removeChild(rm);
    body.appendChild(cl);
    var ni = body.querySelector ? body.querySelector('[data-v276-reply-in]') : null;
    if(ni && typed) ni.value = typed;
    try{ body.scrollTop = top; }catch(e2){}
    var dt = cl.querySelector ? cl.querySelector('.v276postTtl') : null;
    var hd = v307El('v307DetailHead'); if(hd && dt) hd.textContent = String(dt.textContent || '');
  }
  function v307DetailClose(){
    var ov = v307El('v307PostDetail'); if(ov) ov.hidden = true;
    v307DetailState.kind = ''; v307DetailState.id = '';
    return true;
  }

  /* 삭제 확인 + DELETE 훅 */
  var v307ConfirmCb = null;
  function v307EnsureConfirm(){
    var m = v307El('v307Confirm');
    if(m) return m;
    m = document.createElement('div'); m.id = 'v307Confirm'; m.className = 'v307modal'; m.hidden = true;
    m.innerHTML = '<div class="v307sheet" role="dialog" aria-modal="true"><div class="v307sheetTop"><b id="v307ConfirmTitle"></b><button type="button" class="v307sheetX" id="v307ConfirmX">✕</button></div><p class="v307sub" id="v307ConfirmBody"></p><button type="button" class="v307btn danger" id="v307ConfirmOk"></button><button type="button" class="v307btn ghost" id="v307ConfirmNo"></button></div>';
    document.body.appendChild(m);
    v307On(v307El('v307ConfirmX'), 'click', function(){ v307ConfirmClose(); });
    v307On(v307El('v307ConfirmNo'), 'click', function(){ v307ConfirmClose(); });
    v307On(m, 'click', function(ev){ if(ev && ev.target === m) v307ConfirmClose(); });
    v307On(v307El('v307ConfirmOk'), 'click', function(){ var cb = v307ConfirmCb; v307ConfirmCb = null; v307ConfirmClose(); if(typeof cb === 'function'){ try{ cb(); }catch(e){} } });
    return m;
  }
  function v307Confirm(title, body, okText, cb){
    var m = v307EnsureConfirm();
    v307El('v307ConfirmTitle').textContent = title || '';
    v307El('v307ConfirmBody').textContent = body || '';
    var ok = v307El('v307ConfirmOk'); ok.textContent = okText || '';
    v307El('v307ConfirmNo').textContent = v307T('cancel');
    v307ConfirmCb = cb;
    m.hidden = false;
  }
  function v307ConfirmClose(){ var m = v307El('v307Confirm'); if(m) m.hidden = true; v307ConfirmCb = null; }
  function v307AskDelete(kind, id){ v307AskDeleteKind(kind, id); }
  function v307AskDeleteKind(kind, id){
    if(!id) return;
    v307Confirm(v307T('delConfirmTitle'), v307T('delConfirmBody'), v307T('del'), function(){ v307DeletePost(kind, id); });
  }
  function v307RemoveLocalPost(kind, id){
    try{
      var raw = localStorage.getItem(commLocalKey());
      var o = raw ? JSON.parse(raw) : null; if(!o || typeof o !== 'object') return false;
      var arr = (o[kind] && o[kind].length) ? o[kind] : [];
      var out = [], removed = false;
      for(var i = 0; i < arr.length; i++){ if(arr[i] && String(arr[i].id) === String(id)){ removed = true; continue; } out.push(arr[i]); }
      if(!removed) return false;
      o[kind] = out;
      localStorage.setItem(commLocalKey(), JSON.stringify(o));
      return true;
    }catch(e){ return false; }
  }
  function v307DropStateItem(kind, id){
    try{
      var j = jb276Get(); var st = jb276St(j);
      if(!st || !st.items) return;
      var arr = st.items[kind] || []; var out = [];
      for(var i = 0; i < arr.length; i++){ if(arr[i] && String(arr[i].id) !== String(id)) out.push(arr[i]); }
      st.items[kind] = out;
    }catch(e){}
  }
  function v307RepaintComm(kind){
    try{
      var j = jb276Get();
      if(!j) return;
      if(kind === 'diary'){ if(typeof j.diaryLoad === 'function') j.diaryLoad(false); else if(typeof j.paintFeed === 'function') j.paintFeed('diary'); }
      else if(typeof j.paintFeed === 'function') j.paintFeed(kind);
    }catch(e){}
  }
  function v307DeletePost(kind, id){
    if(!id || !kind) return false;
    var localRemoved = v307RemoveLocalPost(kind, id);
    var j = jb276Get();
    var serverOn = false;
    try{ var st = jb276St(j); serverOn = !!(st && (st.server === 'on' || (kind === 'diary' && st.diaryServer))); }catch(e0){}
    if(localRemoved && !serverOn){ v307DropStateItem(kind, id); v307RepaintComm(kind); v307DetailClose(); v307Toast(v307T('delDone')); return true; }
    var base = '';
    try{ base = String(j.URL || ''); }catch(e1){}
    if(!base) base = 'https://june-bee-ai.junseongwon544.workers.dev/community';
    var uid = ''; try{ uid = j.ensureUid ? String(j.ensureUid() || '') : ''; }catch(e2){}
    var url = base + '/posts/' + encodeURIComponent(String(id)) + (uid ? ('?uid=' + encodeURIComponent(uid)) : '');
    function dropAll(){ v307DropStateItem(kind, id); v307RemoveLocalPost(kind, id); v307RepaintComm(kind); v307DetailClose(); }
    if(typeof fetch !== 'function'){ dropAll(); v307Toast(localRemoved ? v307T('delDone') : v307T('delFail')); return false; }
    try{
      var headers = { 'Content-Type':'application/json', 'Accept':'application/json' };
      if(typeof window.jb283WorkerHeaders === 'function') headers = window.jb283WorkerHeaders(url, headers);
      fetch(url, { method:'DELETE', headers:headers, body:JSON.stringify({ uid:uid, authorToken:uid }) }).then(function(r){
        return r.text().then(function(tx){ var js = null; try{ js = tx ? JSON.parse(tx) : null; }catch(e){ js = null; } return { status:r.status, ok:r.ok, json:js }; });
      }).then(function(res){
        if(res && res.ok){ dropAll(); v307Toast(v307T('delDone')); return; }
        if(res && (res.status === 404 || res.status === 405)){
          /* 워커 DELETE 엔드포인트 미배포 — 이 기기에서만 지우고 안내 */
          if(localRemoved || res.status === 404){ dropAll(); }
          v307Toast(v307T('delServerPending'));
          return;
        }
        v307Toast(v307T('delFail'));
      }, function(){ v307Toast(v307T('delFail')); });
      return true;
    }catch(e3){ v307Toast(v307T('delFail')); return false; }
  }

  /* 커뮤니티 목록·패널 옵저버 */
  function v307StartCommunityObserver(){
    if(typeof MutationObserver !== 'function') return;
    var lists = ['v276DiaryList', 'v276BoardList', 'v276QaList', 'v276BestList'];
    /* v313 ⚡ 커뮤니티 모달 DOM 변경은 90ms 디바운스로 한 번만 · 숨은 모달/화면 skip */
    var mutTmr = 0;
    function onMut(){
      try{ var cm0 = v307El('v276CommModal'); if(cm0 && cm0.hidden) return; }catch(eH){}
      if(typeof v313Hidden === 'function' && v313Hidden('v307CommObs')) return;
      if(mutTmr) clearTimeout(mutTmr);
      mutTmr = setTimeout(function(){
        mutTmr = 0;
        try{
          for(var i = 0; i < lists.length; i++){ var l = v307El(lists[i]); if(l) v307DecorateFeed(l); }
          v307SetupComposers();
          try{ v307PaintBudgetChips(); }catch(e0){}
        }catch(e){}
      }, 90);
    }
    var mo = new MutationObserver(onMut);
    try{
      var cm = v307El('v276CommModal'); if(cm) mo.observe(cm, { childList:true, subtree:true });
    }catch(e1){}
    /* Q&A 패널을 열면 전체 공개(전체 도시) */
    var qa = v307El('v276QaPanel');
    if(qa) mo.observe(qa, { attributes:true, attributeFilter:['hidden'] });
    /* 클릭 위임: 글 행 → 상세 · Q&A 칩 · 글쓰기 · 삭제 */
    v307On(document, 'click', function(ev){
      var t = ev && ev.target;
      var qc = v307Closest(t, '[data-v307-qacity]');
      if(qc){ v307QaCity = String(qc.getAttribute('data-v307-qacity') || ''); v307QaPaintChips(); v307ApplyQaFilter(); return; }
      var del = v307Closest(t, '[data-v307-del]');
      if(del){ var lid = commListIdFor(''); var listEl = v307Closest(del, 'article.v276post'); var kind = 'board'; var host = v307Closest(del, '.v276feed'); kind = commKindOfList(host) || 'board'; try{ if(ev && ev.stopPropagation) ev.stopPropagation(); }catch(e0){} v307AskDeleteKind(kind, String(del.getAttribute('data-v307-del') || '')); return; }
      var row = v307Closest(t, 'article.v276post');
      if(row && !v307Closest(t, '#v307PostDetail') && !v307Closest(t, 'button') && !v307Closest(t, 'input') && !v307Closest(t, 'textarea') && !v307Closest(t, 'a')){
        var host2 = v307Closest(row, '.v276feed'); var kd = commKindOfList(host2);
        if(kd && row.getAttribute('data-v307row') === '1'){ v307OpenDetail(kd, row); }
      }
      /* Q&A 아이콘 클릭 → 전체 공개 기본 */
      if(v307Closest(t, '#v276IcoQa')){ v307QaSetAll(); setTimeout(v307QaSetAll, 60); }
    });
    /* Q&A 패널이 보이면 cityFilterOff=true 로 전체 */
    setInterval(function(){
      try{
        if(typeof v313Hidden === 'function' && v313Hidden('v307QaPoll')) return;
        var q = v307El('v276QaPanel');
        if(q && !q.hidden){ v307QaSetAll(); if(v307QaCity === '') v307ApplyQaFilter(); }
      }catch(e){}
    }, 2000);
  }

  /* ===================== D. v218 스팟 · 호텔 카드 — 무료 사진 · 다시 시도 · 예산 칩 ===================== */
  function v307ThumbBtn(url, name){
    return '<button type="button" class="v307thumb" data-v307-zoom="' + v307Esc(url) + '" data-v307-zname="' + v307Esc(name) + '" aria-label="' + v307Esc(name) + '"><img src="' + v307Esc(url) + '" alt="' + v307Esc(name) + '" loading="lazy" onerror="this.style.display=\'none\'"></button>';
  }
  function v307GoogleBtn(q){
    return '<button type="button" class="v307gimg" data-v307-gimg="' + v307Esc(q) + '">' + v307Esc(v307T('photoGoogle')) + '</button>';
  }
  function v307DecorateV218List(){
    try{
      var tool = window.jb215 && typeof window.jb215.toolCur === 'function' ? window.jb215.toolCur() : '';
      if(tool !== 'mySpots' && tool !== 'hotelTop5') return;
      var isSpot = (tool === 'mySpots');
      var listId = isSpot ? 'v218SpotList' : 'v218HotelList';
      var list = v307El(listId); if(!list || !list.querySelectorAll) return;
      var place = '';
      try{ var p = window.jb218 && window.jb218.place ? window.jb218.place() : null; place = p && p.name ? String(p.name) : ''; }catch(e0){}
      var cards = list.querySelectorAll('.' + (isSpot ? 'v218spotCard' : 'v218hotelCard'));
      for(var i = 0; i < cards.length; i++){
        var c = cards[i];
        var nb = c.querySelector ? c.querySelector('.v218name') : null;
        var nm = nb ? String(nb.textContent || '').trim() : '';
        if(!nm) continue;
        var sig = nm + '|' + place;
        if(c.getAttribute('data-v307img') === sig) continue;
        c.setAttribute('data-v307img', sig);
        (function(card, name, pl){
          v307WikiFetch(name, pl, function(url){
            try{
              var cur = v307El(listId); if(!cur || !cur.contains || !cur.contains(card)) return;
              var old = card.querySelector ? card.querySelector('.v307thumb') : null; if(old && old.parentNode) old.parentNode.removeChild(old);
              var oldg = card.querySelector ? card.querySelector('.v307gimg') : null; if(oldg && oldg.parentNode) oldg.parentNode.removeChild(oldg);
              if(url){
                var tmp = document.createElement('div'); tmp.innerHTML = v307ThumbBtn(url, name);
                var bt = tmp.firstChild;
                if(card.firstChild && card.insertBefore) card.insertBefore(bt, card.firstChild); else card.appendChild(bt);
              } else {
                var tmp2 = document.createElement('div'); tmp2.innerHTML = v307GoogleBtn(name + ' ' + pl);
                var gb = tmp2.firstChild;
                if(card.insertBefore) card.insertBefore(gb, card.firstChild); else card.appendChild(gb);
              }
            }catch(e1){}
          });
        })(c, nm, place);
      }
    }catch(e){}
  }
  function v307V218Retry(){
    try{
      var tool = window.jb215 && typeof window.jb215.toolCur === 'function' ? window.jb215.toolCur() : '';
      var j = window.jb218; if(!j) return;
      if(tool === 'mySpots'){
        var r = j.spotRes ? j.spotRes() : null;
        if(r && (r.state === 'fail' || r.state === 'empty' || r.state === 'nokey')){
          var sc = j.spotCache ? j.spotCache() : null;
          if(sc && r.key) try{ delete sc[r.key]; }catch(e0){}
          var box = v307El('v218SpotStatus');
          if(box && box.parentNode && !v307El('v307SpotRetry')){ var b = document.createElement('button'); b.type = 'button'; b.id = 'v307SpotRetry'; b.className = 'v307retryBtn'; b.textContent = v307T('retry'); v307On(b, 'click', function(){ try{ j.runSpots(j.activeTab()); }catch(e1){} }); box.parentNode.insertBefore(b, box.nextSibling); }
        }
      } else if(tool === 'hotelTop5'){
        var r2 = j.hotelRes ? j.hotelRes() : null;
        if(r2 && (r2.state === 'fail' || r2.state === 'empty' || r2.state === 'nokey')){
          var hc = j.hotelCache ? j.hotelCache() : null;
          if(hc && r2.key) try{ delete hc[r2.key]; }catch(e2){}
          var box2 = v307El('v218HotelStatus');
          if(box2 && box2.parentNode && !v307El('v307HotelRetry')){ var b2 = document.createElement('button'); b2.type = 'button'; b2.id = 'v307HotelRetry'; b2.className = 'v307retryBtn'; b2.textContent = v307T('retry'); v307On(b2, 'click', function(){ try{ j.runHotels(j.hotelType()); }catch(e3){} }); box2.parentNode.insertBefore(b2, box2.nextSibling); }
        }
      }
    }catch(e){}
  }
  function v307StartToolObserver(){
    if(typeof MutationObserver !== 'function') return;
    var sc = v307El('v215ToolScroll'); if(!sc) return;
    /* v313 ⚡ 도구 스크롤 변경 90ms 디바운스 · 숨은 도구/화면 skip */
    var tmr = 0;
    var mo = new MutationObserver(function(){
      try{ var tool0 = v307El('v215Tool'); if(tool0 && tool0.hidden) return; }catch(eH){}
      if(typeof v313Hidden === 'function' && v313Hidden('v307ToolObs')) return;
      if(tmr) clearTimeout(tmr);
      tmr = setTimeout(function(){ tmr = 0; try{ v307AfterToolPaint(); }catch(e){} }, 90);
    });
    try{ mo.observe(sc, { childList:true, subtree:true }); }catch(e){}
    v307AfterToolPaint();
  }
  function v307AfterToolPaint(){
    var tool = '';
    try{ tool = window.jb215 && typeof window.jb215.toolCur === 'function' ? window.jb215.toolCur() : ''; }catch(e0){}
    if(!tool) return;
    if(tool === 'pharmNum') v307InjectLivePharm();
    else if(tool === 'parcel') v307DecorateParcel();
    else if(tool === 'mySpots' || tool === 'hotelTop5'){ v307DecorateV218List(); v307V218Retry(); v307PaintBudgetChips(); }
    else if(tool === 'smoke') v307DecorateSmokeLinks();
    else if(tool === 'course') v307DecorateCourseResult();
    else if(tool === 'ripoff'){ /* 모달 별도 */ }
  }
  function v307InjectLivePharm(){
    var sc = v307El('v215ToolScroll'); if(!sc || v307El('v307LivePharmWrap')) return;
    var wrap = document.createElement('div'); wrap.id = 'v307LivePharmWrap';
    wrap.innerHTML = '<button type="button" id="v307LivePharmBtn">' + v307Esc(v307T('livePharm')) + '</button><p id="v307LivePharmSub">' + v307Esc(v307T('livePharmSub')) + '</p>';
    if(sc.firstChild && sc.insertBefore) sc.insertBefore(wrap, sc.firstChild); else sc.appendChild(wrap);
    v307On(v307El('v307LivePharmBtn'), 'click', function(){
      try{ if(window.jb215 && typeof window.jb215.liveMode === 'function') window.jb215.liveMode('pharm'); }catch(e0){}
      try{ if(window.jb215 && typeof window.jb215.toolClose === 'function') window.jb215.toolClose(); }catch(e1){}
    });
  }
  /* 📦 현지 택배 — 공식 웹 배송 조회 1순위 · 지역 제한 안내 · tel: 고객센터 */
  var V307_CARRIER_TEL = {
    cj:'1588-1255', epost:'1588-1300', hanjin:'1588-0011', kakaot:'1661-6000',
    yamato:'0120-01-9625', sagawa:'0120-00-7000', japanpost:'0570-046-111',
    kerry:'1217', flash:'080-094-9000', thaipost:'1545', viettelpost:'1900 8095', ghtk:'1900 6092',
    blackcat:'0800-024-564', ups:'1588-4810', fedex:'080-023-8000', usps:'1-800-275-8777',
    dhl:'1588-0000', dpd:'', sf:'95338',
    /* v308: 일본 여행자용 — 야마토 핸즈프리 영문 고객센터(8:00~21:00 · 영어) */
    airporter:'', bounce:'', luggagent:'', yamatohf:'+81368347503'
  };
  function v307DecorateParcel(){
    var sc = v307El('v215ToolScroll'); if(!sc || !sc.querySelectorAll) return;
    if(!sc.querySelector('[data-v229-parcc]')) return;   /* 택배 화면인지 확인 */
    var cards = sc.querySelectorAll('.v229appCard');
    /* 지역 제한 안내를 앱 목록 카드 맨 위에 한 번만 */
    if(!sc.querySelector('.v307parcelNote')){
      var listCard = sc.querySelector('.v229appCard'); var parent = listCard && listCard.parentNode;
      if(parent){
        var note = document.createElement('p'); note.className = 'v215sub v307parcelNote'; note.style.cssText = 'margin:0 0 8px;padding:7px 9px;border-radius:10px;background:rgba(245,158,11,.12);border:1px dashed #f59e0b;font-weight:800';
        note.textContent = v307T('parcelRegion');
        parent.insertBefore(note, listCard);
      }
    }
    for(var i = 0; i < cards.length; i++){
      var card = cards[i];
      if(card.getAttribute('data-v307-parcel') === '1') continue;
      card.setAttribute('data-v307-parcel', '1');
      var nameEl = card.querySelector('.v229appName');
      var nm = nameEl ? String(nameEl.textContent || '').replace(/^\s*\d+\.\s*/, '').trim() : '';
      var btns = card.querySelector('.v229appBtns'); if(!btns) continue;
      /* 기존 버튼들: [앱 열기][Play 스토어][배송 조회] */
      var children = btns.querySelectorAll('button');
      var track = '';
      for(var k = 0; k < children.length; k++){
        var b = children[k];
        var t = String(b.textContent || '');
        if(b.getAttribute('data-v215-act') === 'url' && (t.indexOf('배송') >= 0 || t.indexOf('조회') >= 0 || /track/i.test(t))){ track = String(b.getAttribute('data-v215-val') || ''); }
      }
      var hasAppBtn = false;
      for(var kA = 0; kA < children.length; kA++){ if(children[kA].getAttribute('data-v215-act') === 'app'){ hasAppBtn = true; break; } }
      if(hasAppBtn){
        var webBtn = document.createElement('button'); webBtn.type = 'button'; webBtn.className = 'v215btn sm pri v307parcelWeb';
        webBtn.textContent = v307T('parcelWeb');
        webBtn.setAttribute('data-v215-act', 'url'); webBtn.setAttribute('data-v215-val', track || '');
        if(track && btns.insertBefore) btns.insertBefore(webBtn, btns.firstChild); else btns.appendChild(webBtn);
      } else {
        /* v308: 웹 전용 여행자 서비스 — 기존 웹 버튼을 1순위 '공식 웹 배송 조회'로 바꾼다 */
        for(var kW = 0; kW < children.length; kW++){
          var bW = children[kW];
          if(bW.getAttribute('data-v215-act') === 'url'){
            try{ bW.className = 'v215btn sm pri v307parcelWeb'; bW.textContent = v307T('parcelWeb'); }catch(eWp){}
            break;
          }
        }
      }
      /* Play 스토어 버튼은 보조(ghost)로 내림 */
      for(var k2 = 0; k2 < children.length; k2++){
        var b2 = children[k2];
        if(String(b2.textContent || '').indexOf('Play') >= 0 || /스토어/.test(String(b2.textContent || ''))){ try{ b2.className = 'v215btn sm ghost'; }catch(e0){} }
      }
      /* 고객센터 tel: */
      var tel = '';
      var low = nm.toLowerCase();
      for(var key in V307_CARRIER_TEL){ if(!Object.prototype.hasOwnProperty.call(V307_CARRIER_TEL, key)) continue; var def=null; try{ var pa = window.jb215 && window.jb215.v229 ? window.jb215.v229.parcelApps : null; def = pa && pa[key]; }catch(e1){} if(def && nm.indexOf(String(def.n || '').slice(0, 5)) === 0 || (def && low.indexOf(String(def.n || '').toLowerCase().slice(0, 5)) === 0)){ tel = V307_CARRIER_TEL[key]; break; } }
      if(!tel){
        /* 이름 매칭 실패 시 카드 안 버튼(패키지)의 앱 이름으로 다시 시도 */
        for(var key2 in V307_CARRIER_TEL){ if(!Object.prototype.hasOwnProperty.call(V307_CARRIER_TEL, key2)) continue; var pa2 = null; try{ pa2 = window.jb215 && window.jb215.v229 ? window.jb215.v229.parcelApps : null; }catch(e2){} var dd = pa2 ? pa2[key2] : null; if(dd && nm.indexOf(String(dd.n || '')) >= 0){ tel = V307_CARRIER_TEL[key2]; break; } }
      }
      if(tel){
        var tb = document.createElement('button'); tb.type = 'button'; tb.className = 'v215btn sm ghost v307parcelTel';
        tb.textContent = v307T('parcelCall') + ' ' + tel;
        tb.setAttribute('data-v215-act', 'call'); tb.setAttribute('data-v215-val', tel);
        btns.appendChild(tb);
      }
    }
  }
  /* 🚬 공항 흡연실 — 공식 안내 링크 버튼 */
  function v307OfficialForCode(code){
    try{
      var arr = (window.V215_AIRPORTS) || [];
      for(var i = 0; i < arr.length; i++){ if(arr[i] && String(arr[i].code) === String(code) && arr[i].official) return String(arr[i].official); }
    }catch(e){}
    return '';
  }
  function v307DecorateSmokeLinks(){
    var sc = v307El('v215ToolScroll'); if(!sc || !sc.querySelectorAll) return;
    var accs = sc.querySelectorAll('details.v215acc');
    for(var i = 0; i < accs.length; i++){
      var acc = accs[i];
      if(acc.getAttribute('data-v307-off') === '1') continue;
      var tag = acc.querySelector('.v215acctxt .v215tag');
      var code = tag ? String(tag.textContent || '').trim() : '';
      var url = v307OfficialForCode(code);
      if(!url) continue;
      acc.setAttribute('data-v307-off', '1');
      var body = acc.querySelector('.v215accbody'); if(!body) continue;
      var b = document.createElement('button'); b.type = 'button'; b.className = 'v215btn sm ghost v307official';
      b.textContent = v307T('officialLink');
      b.setAttribute('data-v307-official', url);
      body.insertBefore(b, body.firstChild);
    }
  }
  /* AI 코스 결과 화면(v215)의 무료 사진 · 티켓 버튼 필터 */
  function v307FreeSpotName(nm){
    var t = String(nm || '').toLowerCase();
    var keys = ['park','공원','cafe','카페','coffee','커피','street','거리','market','시장','walk','산책','beach','해변','plaza','광장','garden','정원','fountain','분수','library','도서관','bridge','다리'];
    for(var i = 0; i < keys.length; i++){ if(t.indexOf(keys[i]) >= 0) return true; }
    return false;
  }
  function v307FilterTicketButtons(root){
    if(!root || !root.querySelectorAll) return;
    var btns = root.querySelectorAll('.v294affBtn[data-v294-kind="ticket"]');
    for(var i = 0; i < btns.length; i++){
      var b = btns[i];
      var host = v307Closest(b, '.v256stop') || v307Closest(b, '.v229stop') || b.parentNode;
      var nm = '';
      try{ var nEl = host && host.querySelector ? (host.querySelector('.v256name') || host.querySelector('.v229sname')) : null; nm = nEl ? String(nEl.textContent || '') : ''; }catch(e0){}
      var hide = v307FreeSpotName(nm);
      try{ b.style.display = hide ? 'none' : ''; }catch(e1){}
      if(!hide && !b.getAttribute('data-v307-kept')) b.setAttribute('data-v307-kept', '1');
    }
  }
  function v307DecorateCourseResult(){
    var sc = v307El('v215ToolScroll'); if(!sc) return;
    v307FilterTicketButtons(sc);
    /* 결과 화면 스팟 카드에도 wikimedia 사진은 v294PhotoHydrate 와 동일하게 못 쓰므로 — 책자에서만 사진 */
  }

  /* ===================== D. 책자 — −/+ · 3선택 시트 · 미니 폴라로이드 · 월리 사진 폴백 ===================== */
  var v307AddCtx = { day:0, si:-1 };
  function v307CourseData(){ try{ return window.jb215 && window.jb215.v229 && window.jb215.v229.courseData ? window.jb215.v229.courseData() : null; }catch(e){ return null; } }
  function v307BookDay(){ try{ return Number(window.jb215 && window.jb215.v256 && window.jb215.v256.day ? window.jb215.v256.day() : 0) || 0; }catch(e){ return 0; } }
  function v307SaveCourse(c){ try{ var key = window.jb215.v229.key || 'jb229_course_v1'; localStorage.setItem(key, JSON.stringify(c)); }catch(e){} }
  function v307BookRepaint(){ try{ if(window.jb215 && window.jb215.v256 && window.jb215.v256.bookPaint) window.jb215.v256.bookPaint(); }catch(e0){} try{ if(window.jb215 && window.jb215.v229 && window.jb215.v229.coursePaint) window.jb215.v229.coursePaint(true); }catch(e1){} }
  function v307EnsureAddSheet(){
    var m = v307El('v307AddSheet'); if(m) return m;
    m = document.createElement('div'); m.id = 'v307AddSheet'; m.className = 'v307modal'; m.hidden = true;
    m.innerHTML = '<div class="v307sheet" role="dialog" aria-modal="true"><div class="v307sheetTop"><b id="v307AddTitle"></b><button type="button" class="v307sheetX" id="v307AddX">✕</button></div>'
      + '<button type="button" class="v307opt" id="v307AddManual"><b id="v307AddManualLab"></b><small id="v307AddManualSub"></small></button>'
      + '<button type="button" class="v307opt" id="v307AddMap"><b id="v307AddMapLab"></b><small id="v307AddMapSub"></small></button>'
      + '<button type="button" class="v307opt" id="v307AddNear"><b id="v307AddNearLab"></b><small id="v307AddNearSub"></small></button>'
      + '<div id="v307AddNearList"></div></div>';
    document.body.appendChild(m);
    v307On(v307El('v307AddX'), 'click', function(){ m.hidden = true; });
    v307On(m, 'click', function(ev){ if(ev && ev.target === m) m.hidden = true; });
    v307On(v307El('v307AddManual'), 'click', function(){
      m.hidden = true;
      try{ if(window.jb215 && window.jb215.v256 && window.jb215.v256.editOpen) window.jb215.v256.editOpen(v307AddCtx.day + ':new'); }catch(e0){}
    });
    v307On(v307El('v307AddMap'), 'click', function(){
      m.hidden = true;
      var c = v307CourseData(); var dest = c ? String(c.dest || '') : '';
      var q = (v307AddCtx.title || '') + ' ' + dest;
      v307OpenUrl('https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(q.trim() || 'travel attractions'));
    });
    v307On(v307El('v307AddNear'), 'click', function(){ v307NearbySuggest(); });
    return m;
  }
  function v307OpenAddSheet(dayIdx, si, title){
    var m = v307EnsureAddSheet();
    v307AddCtx = { day:dayIdx, si:si, title:title || '' };
    v307El('v307AddTitle').textContent = v307T('addSheetTitle');
    v307El('v307AddManualLab').textContent = v307T('addManual');
    v307El('v307AddManualSub').textContent = v307T('detailBack') ? '' : '';
    v307El('v307AddMapLab').textContent = v307T('addMap');
    v307El('v307AddMapSub').textContent = v307T('addMapSub');
    v307El('v307AddNearLab').textContent = v307T('addNear');
    v307El('v307AddNearSub').textContent = v307T('addNearSub');
    v307El('v307AddNearList').innerHTML = '';
    m.hidden = false;
    return m;
  }
  function v307NearbySuggest(){
    var box = v307El('v307AddNearList'); if(!box) return;
    box.innerHTML = '<p class="v307sub" style="margin:10px 0 0">' + v307Esc(v307T('addNearLoading')) + '</p>';
    var c = v307CourseData() || {};
    var dest = String(c.dest || '').trim();
    var day = (c.days && c.days[v307AddCtx.day]) || {};
    var curStop = (day.stops && v307AddCtx.si >= 0) ? day.stops[v307AddCtx.si] : null;
    var stopName = curStop ? String(curStop.name || '').trim() : '';
    var q = (stopName || dest || '').trim();
    function fail(){ box.innerHTML = '<p class="v307sub" style="margin:10px 0 0">' + v307Esc(v307T('addNearFail')) + '</p>'; }
    if(!q || typeof fetch !== 'function'){ fail(); return; }
    var ctrl = (typeof AbortController !== 'undefined') ? new AbortController() : null;
    var tmr = setTimeout(function(){ try{ if(ctrl) ctrl.abort(); }catch(e){} }, 8000);
    function done(){ try{ clearTimeout(tmr); }catch(e){} }
    var opts = { headers:{ 'Accept':'application/json' } }; if(ctrl) opts.signal = ctrl.signal;
    fetch('https://nominatim.openstreetmap.org/search?format=jsonv2&limit=1&q=' + encodeURIComponent(q), opts)
      .then(function(r){ return r.ok ? r.json() : null; })
      .then(function(arr){
        done();
        if(!arr || !arr.length) return null;
        var lat = Number(arr[0].lat), lon = Number(arr[0].lon); if(!isFinite(lat) || !isFinite(lon)) return null;
        var url = 'https://en.wikipedia.org/w/api.php?action=query&list=geosearch&gscoord=' + encodeURIComponent(lat.toFixed(5) + '|' + lon.toFixed(5)) + '&gsradius=3500&gslimit=3&format=json&origin=*';
        return fetch(url, { headers:{ 'Accept':'application/json' } }).then(function(r2){ return r2.ok ? r2.json() : null; }).then(function(j){
          var gs = (j && j.query && j.query.geosearch) || [];
          var out = [];
          for(var i = 0; i < gs.length; i++){ var ti = String(gs[i] && gs[i].title || '').trim(); if(ti && out.indexOf(ti) < 0) out.push(ti); }
          return out;
        });
      })
      .then(function(names){
        if(!names || !names.length){ fail(); return; }
        var h = '';
        for(var i = 0; i < names.length; i++){ h += '<button type="button" class="v307opt nearPick" data-v307-near="' + v307Esc(names[i]) + '"><b>📍 ' + v307Esc(names[i]) + '</b></button>'; }
        box.innerHTML = h + '<button type="button" class="v307btn ghost" id="v307NearAgain">' + v307Esc(v307T('addNear')) + '</button>';
        var again = v307El('v307NearAgain'); if(again) v307On(again, 'click', v307NearbySuggest);
        v307On(box, 'click', function(ev){
          var b = v307Closest(ev.target, '[data-v307-near]');
          if(!b) return;
          var nm = String(b.getAttribute('data-v307-near') || '').trim(); if(!nm) return;
          v307AddStopToDay(v307AddCtx.day, v307AddCtx.si, nm);
          var m = v307El('v307AddSheet'); if(m) m.hidden = true;
        });
      })
      .catch(function(){ done(); fail(); });
  }
  function v307AddStopToDay(di, si, name){
    try{
      var c = v307CourseData(); if(!c || !c.days || !c.days[di]) return false;
      var day = c.days[di]; if(!day.stops) day.stops = [];
      var ref = (si >= 0 && day.stops[si]) ? day.stops[si] : null;
      var slot = ref && ref.slot ? ref.slot : 'afternoon';
      var slots = (window.jb215 && window.jb215.v229 && window.jb215.v229.slots) || ['morning','lunch','lunchcafe','afternoon','dinner','dinnercafe','night'];
      var ins = day.stops.length;
      for(var i = 0; i < day.stops.length; i++){
        if(ref && day.stops[i] === ref){ ins = Math.min(day.stops.length, si + 1); break; }
        if(!ref && slots.indexOf(day.stops[i].slot) > slots.indexOf(slot)){ ins = i; break; }
      }
      day.stops.splice(ins, 0, { slot:slot, time:'', name:name, addr:'', desc:'', tip:'', options:[], distKm:null, rating:'', added:true, visited:false });
      if(day.saved) day.saved = false;
      c.confirmed = false; c.updatedAt = Date.now();
      v307SaveCourse(c);
      v307BookRepaint();
      v307Toast(v307T('courseAdded'));
      return true;
    }catch(e){ return false; }
  }
  function v307DecorateBook(){
    var pg = v307El('v256BookPage'); if(!pg || pg.hidden) return;
    var ov = v307El('v256BookOverlay'); if(!ov || ov.hidden) return;
    if(!pg.querySelectorAll) return;
    /* 1) ✏️ → − / + */
    var stops = pg.querySelectorAll('.v256stop');
    for(var i = 0; i < stops.length; i++){
      var st = stops[i];
      if(st.getAttribute('data-v307ctl') === '1') continue;
      var key = String(st.getAttribute('data-v256-key') || '');
      st.setAttribute('data-v307ctl', '1');
      var right = st.querySelector('.v261right'); if(!right) continue;
      var edit = right.querySelector('.v261editBtn');
      var parts = key.split(':'); var di = parseInt(parts[0], 10) || 0, si = parseInt(parts[1], 10);
      if(edit){ try{ edit.style.display = 'none'; }catch(e0){} }
      var mb = document.createElement('button'); mb.type = 'button'; mb.className = 'v307minus'; mb.textContent = '−'; mb.setAttribute('data-v307-minus', key); mb.setAttribute('aria-label', v307T('del'));
      var pb = document.createElement('button'); pb.type = 'button'; pb.className = 'v307plus'; pb.textContent = '+'; pb.setAttribute('data-v307-plus', di + ':' + si);
      var nameEl = st.querySelector('.v256name'); var nmTxt = nameEl ? String(nameEl.textContent || '') : '';
      pb.setAttribute('data-v307-title', nmTxt);
      pb.setAttribute('aria-label', v307T('addSheetTitle'));
      if(right.insertBefore){ right.insertBefore(pb, right.firstChild); right.insertBefore(mb, pb); } else { right.appendChild(mb); right.appendChild(pb); }
    }
    /* 2) 아래 '장소 추가' 버튼도 3선택 시트로 */
    var addBtn = pg.querySelector('.v256addBtn');
    if(addBtn && addBtn.getAttribute('data-v307plus') !== '1'){
      addBtn.setAttribute('data-v307plus', v307BookDay() + ':-1');
      addBtn.setAttribute('data-v307-title', '');
    }
    /* 3) 티켓·투어 버튼 필터 */
    v307FilterTicketButtons(pg);
    /* 4) 상단 미니 폴라로이드 칩 */
    v307PaintPolaRow(pg);
    /* 5) 무료 사진 폴백 버튼 (못 찾은 썸네일) */
    v307ScanBookFallback(pg);
  }
  function v307SlotEmoji(slot){
    try{ var e = window.jb215 && window.jb215.v256 && window.jb215.v256.fixedEmoji; if(e && e[slot]) return e[slot]; }catch(e0){}
    var m = { morning:'🌅', lunch:'🍜', lunchcafe:'☕', afternoon:'🏛️', dinner:'🍽️', dinnercafe:'🍰', night:'🌙' };
    return m[slot] || '📍';
  }
  function v307PaintPolaRow(pg){
    if(!pg) return;
    var c = v307CourseData(); if(!c || !c.days) return;
    var di = v307BookDay(); var day = c.days[di]; if(!day) return;
    var stops = day.stops || []; if(!stops.length) return;
    var row = pg.querySelector('#v307PolaRow');
    if(!row){
      row = document.createElement('div'); row.id = 'v307PolaRow'; row.className = 'v307polaRow';
      var anchor = pg.querySelector('.v256line') || pg.querySelector('.v261bookActs');
      if(anchor && anchor.parentNode) anchor.parentNode.insertBefore(row, anchor); else pg.appendChild(row);
    }
    var sig = di + '|' + stops.length + '|' + (c.updatedAt || 0);
    if(row.getAttribute('data-v307-sig') === sig) return;
    row.setAttribute('data-v307-sig', sig);
    var dest = String(c.dest || '').trim();
    var h = '';
    for(var i = 0; i < stops.length && i < 9; i++){
      var s = stops[i] || {};
      var nm = '';
      try{ nm = window.jb215 && window.jb215.v256 && window.jb215.v256.stopName ? String(window.jb215.v256.stopName(s) || '') : String(s.name || ''); }catch(e0){ nm = String(s.name || ''); }
      var ph = '';
      try{ ph = window.jb215 && window.jb215.v256 && window.jb215.v256.stopPhoto ? String(window.jb215.v256.stopPhoto(s) || '') : ''; }catch(e1){}
      var inner = ph ? '<img src="' + v307Esc(ph) + '" alt="" loading="lazy">' : '<span class="v307polaEmo" data-v307-polaemo="' + i + '">' + v307SlotEmoji(s.slot) + '</span>';
      h += '<button type="button" class="v307polaChip" data-v307-pola="' + i + '" data-v307-key="' + v307Esc(di + ':' + i) + '" aria-label="' + v307Esc(nm) + '">'
        + '<span class="v307polaNum">' + (i + 1) + '</span>' + inner + '<span class="v307polaName">' + v307Esc(nm) + '</span></button>';
    }
    row.innerHTML = h;
    /* 사진 없는 칩은 무료 Wikimedia 로 채움 */
    for(var k = 0; k < stops.length && k < 9; k++){
      (function(idx){
        var s = stops[idx] || {};
        var ph0 = ''; try{ ph0 = window.jb215 && window.jb215.v256 && window.jb215.v256.stopPhoto ? String(window.jb215.v256.stopPhoto(s) || '') : ''; }catch(e2){}
        if(ph0) return;
        var nm2 = ''; try{ nm2 = window.jb215 && window.jb215.v256 && window.jb215.v256.stopName ? String(window.jb215.v256.stopName(s) || '') : String(s.name || ''); }catch(e3){ nm2 = String(s.name || ''); }
        if(!nm2) return;
        v307WikiFetch(nm2, dest, function(url){
          if(!url) return;
          try{
            var chip = row.querySelector ? row.querySelector('[data-v307-pola="' + idx + '"]') : null; if(!chip) return;
            var emo = chip.querySelector('.v307polaEmo'); if(!emo) return;
            var img = document.createElement('img'); img.src = url; img.alt = nm2; img.loading = 'lazy';
            img.onerror = function(){ try{ img.parentNode.replaceChild(emo, img); }catch(e){} };
            emo.parentNode.replaceChild(img, emo);
          }catch(e4){}
        });
      })(k);
    }
  }
  function v307ScanBookFallback(pg){
    if(!pg || !pg.querySelectorAll) return;
    var c = v307CourseData() || {}; var dest = String(c.dest || '').trim();
    var thumbs = pg.querySelectorAll('.v261thumb[data-v294-ph]');
    for(var i = 0; i < thumbs.length; i++){
      var th = thumbs[i];
      if(th.className.indexOf('hasImg') >= 0 || th.getAttribute('data-v307-gdone') === '1') continue;
      if(th.getAttribute('data-v294-ph-done') !== '1') continue;   /* 아직 요청 전 */
      var key = String(th.getAttribute('data-v294-ph') || '');
      var parts = key.split(':'); var di = parseInt(parts[0], 10), si = parseInt(parts[1], 10);
      var day = (c.days && c.days[di]) || {}; var s = (day.stops && day.stops[si]) || null;
      var nm = '';
      try{ nm = window.jb215 && window.jb215.v256 && window.jb215.v256.stopName ? String(window.jb215.v256.stopName(s) || '') : (s ? String(s.name || '') : ''); }catch(e0){}
      if(!nm) continue;
      th.setAttribute('data-v307-gdone', '1');
      (function(holder, name){
        /* 위키 결과가 빈 값이면(캐시 안 함) — 잠시 뒤 구글 사진 버튼 폴백 */
        v307WikiFetch(name, dest, function(url){
          try{
            if(url) return;  /* 사진이 있으면 원래 hydrate 가 채운다 */
            var host = holder.parentNode; if(!host) return;
            if(host.querySelector && host.querySelector('.v307gimgMini')) return;
            var gb = document.createElement('button'); gb.type = 'button'; gb.className = 'v307gimgMini';
            gb.textContent = '📷'; gb.title = v307T('photoGoogle'); gb.setAttribute('aria-label', v307T('photoGoogle'));
            gb.setAttribute('data-v307-gimg', name + ' ' + dest);
            host.insertBefore(gb, holder);
          }catch(e1){}
        });
      })(th, nm);
    }
  }
  function v307StartBookObserver(){
    if(typeof MutationObserver !== 'function') return;
    var pg = v307El('v256BookPage'); if(!pg) return;
    /* v313 ⚡ 책자 페이지 변경 100ms 디바운스 · 숨은 책자/화면 skip */
    var tmr = 0;
    var mo = new MutationObserver(function(){
      try{ var ov0 = v307El('v256BookOverlay'); if(ov0 && ov0.hidden) return; }catch(eH){}
      if(typeof v313Hidden === 'function' && v313Hidden('v307BookObs')) return;
      if(tmr) clearTimeout(tmr);
      tmr = setTimeout(function(){ tmr = 0; try{ v307DecorateBook(); }catch(e){} }, 100);
    });
    try{ mo.observe(pg, { childList:true, subtree:true }); }catch(e){}
    var ov = v307El('v256BookOverlay');
    if(ov) try{ mo.observe(ov, { attributes:true, attributeFilter:['hidden'] }); }catch(e1){}
  }

  /* ===================== D. #v288CourseShareModal — 업로드 대기 · 성공 시에만 닫기 ===================== */
  function v307PendingCourse(ttl){
    var cur = null; try{ cur = v307CourseData(); }catch(e0){}
    var saved = []; try{ saved = (window.jb215 && window.jb215.v261 && window.jb215.v261.savedLoad) ? window.jb215.v261.savedLoad() : []; }catch(e1){ saved = []; }
    function titleOf(c){ return String((c && (c.title || c.dest || '')) || '').trim(); }
    for(var i = 0; i < saved.length; i++){ if(titleOf(saved[i]) === ttl && saved[i].days && saved[i].days.length) return saved[i]; }
    if(cur && cur.days && cur.days.length){
      if(!ttl || titleOf(cur) === ttl || String(cur.dest || '').trim() === ttl) return cur;
    }
    if(cur && cur.days && cur.days.length) return cur;
    if(saved.length) return saved[0];
    return null;
  }
  function v307CourseShareSubmit(btn){
    var ttlEl = v307El('v288CourseShareTtl'), rvEl = v307El('v288CourseShareReview');
    var title = ttlEl ? String(ttlEl.value || '').replace(/\s+/g, ' ').trim() : '';
    var review = rvEl ? String(rvEl.value || '').replace(/\r/g, '').trim() : '';
    if(!title){ v307Toast(v307T('uploadNeedTitle')); return false; }
    var c = v307PendingCourse(title);
    if(!c || !c.days || !c.days.length){ v307Toast(v307T('uploadFail')); return false; }
    var j = jb276Get();
    var summary = '';
    try{ summary = window.jb288 && window.jb288.courseSummary ? window.jb288.courseSummary(c) : ''; }catch(e0){}
    if(!summary){ try{ summary = window.jb288.courseSummary ? window.jb288.courseSummary(c) : ''; }catch(e1){} }
    var body = (review ? review + '\n\n' : '') + summary;
    if(body.length > 2000) body = body.slice(0, 1997) + '…';
    var shareCode = ''; try{ shareCode = j && j.shareEncode ? j.shareEncode(c) : ''; }catch(e2){}
    var courseJson = ''; try{ courseJson = JSON.stringify(c); }catch(e3){}
    var f = { title:title, body:body, isAiCourse:true, shareCode:shareCode, courseJson:courseJson, city:String(c.dest || '').trim() };
    if(j && typeof j.validatePost === 'function'){
      var bad = j.validatePost('diary', f);
      if(bad){ try{ v307Toast(window.jb215 && window.jb215.t ? window.jb215.t(bad) : bad); }catch(e4){} return false; }
    }
    if(typeof navigator !== 'undefined' && navigator && navigator.onLine === false){ v307Toast(v307T('uploadNoNet')); return false; }
    if(typeof fetch !== 'function'){ v307Toast(v307T('uploadFail')); return false; }
    var oldTxt = btn ? String(btn.textContent || '') : '';
    if(btn){ try{ btn.disabled = true; btn.textContent = v307T('uploadNow'); }catch(e5){} }
    var base = (j && j.URL) ? String(j.URL) : 'https://june-bee-ai.junseongwon544.workers.dev/community';
    var uid = (j && j.ensureUid) ? String(j.ensureUid() || '') : '';
    var nick = (j && j.nickLoad) ? String(j.nickLoad() || '') : '';
    var url = base + '/posts';
    var headers = { 'Content-Type':'application/json', 'Accept':'application/json' };
    if(typeof window.jb283WorkerHeaders === 'function') headers = window.jb283WorkerHeaders(url, headers);
    var payload = { uid:uid, nick:nick, kind:'diary', city:f.city, room:'', title:f.title, body:f.body, isAiCourse:true, courseJson:f.courseJson, shareCode:f.shareCode };
    var settled = false;
    function restore(){ if(btn){ try{ btn.disabled = false; btn.textContent = oldTxt || '📤'; }catch(e6){} } }
    function fail(msg){ if(settled) return; settled = true; restore(); v307Toast(msg || v307T('uploadFail')); }
    function localOnly(){
      /* 워커가 아직 kind:'diary' 를 모르거나(bad_kind) 서버 연결이 안 되면 기존 v288 처럼 로컬 일기로 저장 */
      if(settled) return;
      var lr = null;
      try{ lr = (j && typeof j.localAddPost === 'function') ? j.localAddPost('diary', f) : null; }catch(eL0){ lr = null; }
      if(lr && lr.ok){
        settled = true;
        try{ var st = jb276St(j); st.diaryServer = false; }catch(eL1){}
        restore();
        try{ if(window.jb288 && window.jb288.courseShareClose) window.jb288.courseShareClose(); }catch(eL2){}
        var msg = v307T('uploadDone');
        try{ var loc = j.i18n && j.i18n.v288LocalOnly; if(loc){ msg = loc[v307Lang()] || loc.ko || msg; } }catch(eL3){}
        v307Toast(msg);
        try{ if(j.paintFeed) j.paintFeed('diary'); if(j.bestPaint) j.bestPaint(); }catch(eL4){}
        return true;
      }
      fail((lr && lr.err) ? (function(){ try{ var m2 = j.i18n && j.i18n[lr.err]; return m2 ? (m2[v307Lang()] || m2.ko) : ''; }catch(eL5){ return ''; } })() : v307T('uploadFail'));
      return false;
    }
    var tmr = setTimeout(function(){ fail(v307T('uploadFail')); }, 15000);
    try{
      fetch(url, { method:'POST', headers:headers, body:JSON.stringify(payload) }).then(function(r){
        return r.text().then(function(tx){ var js = null; try{ js = tx ? JSON.parse(tx) : null; }catch(e7){ js = null; } return { ok:r.ok, status:r.status, json:js }; });
      }).then(function(res){
        if(settled) return;
        try{ clearTimeout(tmr); }catch(e8){}
        if(res && res.ok && res.json && res.json.item){
          settled = true;
          var it = res.json.item;
          it.isAiCourse = true; it.courseJson = f.courseJson; it.shareCode = f.shareCode;
          try{
            var st = jb276St(j); st.diaryServer = true; if(!st.items.diary) st.items.diary = [];
            st.items.diary.unshift(it);
          }catch(e9){}
          restore();
          try{ if(window.jb288 && window.jb288.courseShareClose) window.jb288.courseShareClose(); }catch(e10){}
          v307Toast(v307T('uploadDone'));
          try{ if(j.diaryLoad) j.diaryLoad(false); }catch(e11){}
          return;
        }
        var err = (res && res.json && res.json.error) || '';
        if(err === 'bad_kind'){ try{ clearTimeout(tmr); }catch(eBk0){} settled = false; localOnly(); return; }
        if(err === 'daily_limit'){ try{ v307Toast(window.jb215.t('v276DailyLimit')); }catch(e12){ fail(); } restore(); settled = true; return; }
        if(err === 'pii' || err === 'filtered' || err === 'ad'){ fail(v307T('uploadFail')); return; }
        fail(v307T('uploadFail'));
      }, function(){ try{ clearTimeout(tmr); }catch(e13){} settled = false; if(!localOnly()) fail(v307T('uploadFail')); });
    }catch(e14){ try{ clearTimeout(tmr); }catch(e15){} fail(v307T('uploadFail')); }
    return true;
  }

  /* ===================== D. 바가지 판독기 문구 완화 + 참고용 안내 ===================== */
  function v307SoftenRipoffText(txt){
    var t = String(txt == null ? '' : txt);
    var soft = v307T('ripSoft');
    if(t.indexOf('🔴') >= 0 && /바가지|Rip-off|ぼったくり|宰客|โดนโก่ง|giá hớ|abuso/i.test(t)){
      t = t.replace(/🔴\s*(바가지\s*주의[^\n]*|Rip-off warning[^\n]*|ぼったくり注意[^\n]*|宰客警告[^\n]*|ระวังโดนโก่ง[^\n]*|Cảnh báo giá hớ[^\n]*|Cuidado, abuso[^\n]*)/i, soft);
    }
    return t;
  }
  function v307PaintRipNote(){
    var pane = v307El('ripoffPanePrice'); if(!pane) return;
    var st = v307El('ripoffScroll');
    if(!v307El('v307RipNote')){
      var n = document.createElement('p'); n.id = 'v307RipNote'; n.textContent = v307T('priceNote');
      if(st && st.appendChild) st.appendChild(n); else if(pane.appendChild) pane.appendChild(n);
    } else { v307El('v307RipNote').textContent = v307T('priceNote'); }
  }
  function v307StartRipoffObserver(){
    var m = v307El('ripoffModal'); if(!m) return;
    var busy = false;
    function fix(){
      var v = v307El('ripoffVerdict');
      if(v && !v.hidden){ var old = String(v.textContent || ''); var n = v307SoftenRipoffText(old); if(n !== old) v.textContent = n; }
      v307PaintRipNote();
    }
    if(typeof MutationObserver === 'function'){
      var tmr = 0;
      var mo = new MutationObserver(function(){
        try{ if(m.hidden) return; }catch(eH){}
        if(typeof v313Hidden === 'function' && v313Hidden('v307RipoffObs')) return;
        if(tmr) clearTimeout(tmr);
        tmr = setTimeout(function(){ tmr = 0; try{ fix(); }catch(e){} }, 80);
      });
      try{ mo.observe(m, { childList:true, subtree:true, attributes:true, attributeFilter:['hidden'] }); }catch(e){}
    }
    try{ fix(); }catch(e2){}
  }

  /* ===================== E. 핸즈프리 알약 · 주머니 ↔ 자동 대화 분리 · TTS 가드 ===================== */
  var v307LastPocketIcon = '';
  function v307CompactPill(){
    try{
      var btn = v307El('v304EarModeBtn'), lab = v307El('v304EarModeLab');
      if(!btn) return;
      var pocket = false;
      try{ pocket = !!(window.jb239 && window.jb239.btMicOn && window.jb239.btMicOn()); }catch(e0){}
      /* v283core: 알약 글씨(📱 일반 / 👖 주머니)는 index.html v297PaintEarMode 한 곳만 그린다 —
         여기서 '📱'/'👖' 로 덮어쓰면 두 그리기 주기가 번갈아 글씨가 깜빡인다 */
      var aria = v307T('modeAria');
      if(btn.getAttribute('data-v307-aria') !== aria){ try{ btn.setAttribute('aria-label', aria); btn.title = aria; btn.setAttribute('data-v307-aria', aria); }catch(e1){} }
    }catch(e){}
  }
  function v307SyncBtMic(){
    try{
      var earOn = !!(window.jb221 && window.jb221.earOn && window.jb221.earOn());
      var btOn = false; try{ btOn = !!(window.jb239 && window.jb239.btMicOn && window.jb239.btMicOn()); }catch(e0){}
      if(window.jb239 && typeof window.jb239.syncBtMic === 'function'){
        if(!earOn) window.jb239.syncBtMic(false);
        else window.jb239.syncBtMic(btOn);
      }
    }catch(e){}
  }
  function v307EarStartedCheck(){
    try{
      var earOn = !!(window.jb221 && window.jb221.earOn && window.jb221.earOn());
      if(!earOn) return;
      var btOn = false; try{ btOn = !!(window.jb239 && window.jb239.btMicOn && window.jb239.btMicOn()); }catch(e0){}
      if(btOn){
        var A = window.AndroidNative;
        if(A && typeof A.isBluetoothHeadphoneOn === 'function'){
          var hasBt = false; try{ hasBt = !!A.isBluetoothHeadphoneOn(); }catch(e1){ hasBt = true; }
          if(!hasBt){
            try{ window.jb239.setBtMic(false); }catch(e2){}
            v307Toast(v307T('pocketNoBt'));
          }
        }
      }
      v307SyncBtMic();
      v307CompactPill();
    }catch(e){}
  }
  function v307StartPillObserver(){
    var row = v307El('v222ModeRow');
    if(row && typeof MutationObserver === 'function'){
      /* v313 ⚡ 모드 행 변경 60ms 디바운스 · 숨은 화면 skip */
      var tmr = 0;
      var mo = new MutationObserver(function(){
        if(typeof v313Hidden === 'function' && v313Hidden('v307PillObs')) return;
        if(tmr) clearTimeout(tmr);
        tmr = setTimeout(function(){ tmr = 0; try{ v307CompactPill(); }catch(e){} }, 60);
      });
      try{ mo.observe(row, { childList:true, subtree:true, characterData:true, attributes:true, attributeFilter:['class'] }); }catch(e0){}
    }
    var btn = v307El('v304EarModeBtn');
    if(btn) v307On(btn, 'click', function(){
      setTimeout(function(){
        var pocket = false; try{ pocket = !!(window.jb239 && window.jb239.btMicOn && window.jb239.btMicOn()); }catch(e0){}
        v307Toast(v307T(pocket ? 'modePocket' : 'modePhone'));
        v307CompactPill();
        v307SyncBtMic();
      }, 60);
    });
    /* 🎧 핸즈프리 켜짐/꺼짐 변화 감지 → 네이티브 이어폰 마이크 동기화 */
    var earBtn = v307El('v221EarBtn');
    if(earBtn && typeof MutationObserver === 'function'){
      var mo2 = new MutationObserver(function(){ setTimeout(v307EarStartedCheck, 120); });
      try{ mo2.observe(earBtn, { attributes:true, attributeFilter:['class', 'aria-pressed'] }); }catch(e1){}
    }
    /* 자동 대화 모드가 켜지면 주머니(SCO) 비활성 — 이어폰 모드 OFF 일 때만 */
    var dlg = v307El('dialogBtn');
    if(dlg) v307On(dlg, 'click', function(){ setTimeout(function(){ try{ if(!(window.jb221 && window.jb221.earOn && window.jb221.earOn())) v307SyncBtMic(); }catch(e2){} }, 80); });
    try{ v307CompactPill(); v307SyncBtMic(); }catch(e3){}
  }
  /* 재시작 토스트 억제: 같은 듣기 시작 토스트 10초 안 반복 금지 (index.html switchTurnNow 가 호출) */
  var v307TurnToastAt = 0;
  try{ window.v307TurnToastBlock = function(){
    var now = Date.now();
    if(v307TurnToastAt && (now - v307TurnToastAt) < 10000) return true;
    v307TurnToastAt = now;
    return false;
  }; }catch(eTTb){}
  /* TTS 재생 중에는 마이크 재시작 대기 (index.html v156SpeakHold 가 호출) */
  try{ window.v307TtsHold = function(){
    try{
      if(window.speechSynthesis && window.speechSynthesis.speaking) return true;
      var bs = window.jbSpeakBusy;
      if(typeof bs === 'number' && bs > 0) return true;
    }catch(e){}
    return false;
  }; }catch(eTth){}
  /* #dialogBtn 탭 가드 — 안쪽 span 글씨가 바뀌며 탭(click)이 삼켜져도 stopDialog() 가 불리게 */
  function v307StartDialogGuard(){
    var btn = v307El('dialogBtn'); if(!btn || !btn.addEventListener) return;
    var downAt = 0, downId = null, moved = false, realClick = false, synth = false;
    v307On(btn, 'pointerdown', function(e){ downAt = Date.now(); downId = (e && e.pointerId != null) ? e.pointerId : 0; moved = false; realClick = false; synth = false; }, true);
    v307On(btn, 'pointermove', function(e){
      if(downId === null) return;
      try{ if(Math.abs(Number(e.movementX) || 0) + Math.abs(Number(e.movementY) || 0) > 16) moved = true; }catch(e0){}
      try{ if(e && e.clientX != null && btn.getBoundingClientRect){ var r = btn.getBoundingClientRect(); if(e.clientX < r.left - 14 || e.clientX > r.right + 14 || e.clientY < r.top - 14 || e.clientY > r.bottom + 14) moved = true; } }catch(e1){}
    }, true);
    v307On(btn, 'click', function(){ realClick = true; synth = false; }, true);
    function release(e){
      if(downId === null) return;
      var same = (e && e.pointerId != null) ? (e.pointerId === downId) : true;
      var dt = Date.now() - downAt;
      downId = null;
      if(!same || moved || dt > 900) return;
      setTimeout(function(){
        if(realClick) return;
        synth = true;
        try{ btn.click(); }catch(e2){}
      }, 280);
    }
    v307On(btn, 'pointerup', release, true);
    v307On(btn, 'pointercancel', function(){ downId = null; }, true);
  }

  /* ===================== 공통 클릭 · 이미지 확대 · 기타 위임 ===================== */
  function v307StartGlobalDelegates(){
    /* D18: #v288CourseShareModal 확인 버튼 — 원래 핸들러(즉시 닫힘)를 캡처 단계에서 가로채
       업로드 중… 표시 → 성공(res.ok + item) 시에만 courseShareClose. 실패·오프라인이면 시트를 열어 둔다 */
    v307On(document, 'click', function(ev){
      var t0 = ev && ev.target;
      var okb = v307Closest(t0, '#v288CourseShareOk');
      if(!okb) return;
      try{ if(ev.preventDefault) ev.preventDefault(); }catch(e00){}
      try{ if(ev.stopPropagation) ev.stopPropagation(); }catch(e01){}
      try{ if(ev.stopImmediatePropagation) ev.stopImmediatePropagation(); }catch(e02){}
      v307CourseShareSubmit(okb);
    }, true);
    v307On(document, 'click', function(ev){
      var t = ev && ev.target;
      /* 사진 확대 */
      var z = v307Closest(t, '[data-v307-zoom]');
      if(z){
        var u = String(z.getAttribute('data-v307-zoom') || ''); var nm = String(z.getAttribute('data-v307-zname') || '');
        try{ if(window.jb215 && window.jb215.v294 && window.jb215.v294.lightOpen){ window.jb215.v294.lightOpen(u, nm); return; } }catch(e0){}
        v307OpenUrl(u); return;
      }
      /* 구글 사진 보기 */
      var g = v307Closest(t, '[data-v307-gimg]');
      if(g){ v307OpenUrl(v307GoogleImgUrl(g.getAttribute('data-v307-gimg'))); return; }
      /* 공식 공항 안내 링크 */
      var of = v307Closest(t, '[data-v307-official]');
      if(of){ v307OpenUrl(of.getAttribute('data-v307-official')); return; }
      /* 호텔 예산 칩 */
      var bc = v307Closest(t, '[data-v307-budget]');
      if(bc){ v307SetBudget(bc.getAttribute('data-v307-budget')); return; }
      /* 책자 − / + */
      var mi = v307Closest(t, '[data-v307-minus]');
      if(mi){
        try{ ev.stopPropagation(); }catch(e1){}
        var key = String(mi.getAttribute('data-v307-minus') || '');
        try{ if(window.jb215 && window.jb215.v229 && window.jb215.v229.courseRemove){ window.jb215.v229.courseRemove(key); v307Toast(v307T('courseRemoved')); v307BookRepaint(); } }catch(e2){}
        return;
      }
      var pl = v307Closest(t, '[data-v307-plus]');
      if(pl){
        try{ ev.stopPropagation(); }catch(e3){}
        var k2 = String(pl.getAttribute('data-v307-plus') || '0:-1'); var pp = k2.split(':');
        var di = parseInt(pp[0], 10) || 0, si = parseInt(pp[1], 10);
        v307OpenAddSheet(di, isFinite(si) ? si : -1, String(pl.getAttribute('data-v307-title') || ''));
        return;
      }
      /* 미니 폴라로이드 칩 → 해당 장소로 스크롤 */
      var po = v307Closest(t, '[data-v307-pola]');
      if(po){
        var key3 = String(po.getAttribute('data-v307-key') || '');
        var pg = v307El('v256BookPage');
        var target = pg ? pg.querySelector('.v256stop[data-v256-key="' + key3.replace(/"/g, '') + '"]') : null;
        if(target){ try{ target.scrollIntoView({ behavior:'smooth', block:'center' }); }catch(e4){} }
        return;
      }
      /* 저장한 일기 삭제 */
      var dd = v307Closest(t, '[data-v307-diarydel]');
      if(dd){
        var id = String(dd.getAttribute('data-v307-diarydel') || '');
        v307Confirm(v307T('diaryDelConfirm'), v307T('delConfirmBody'), v307T('del'), function(){ v307DiarySavedDelete(id); });
        return;
      }
    }, true);
    /* 📸 여행 사진 일기 — 본문 글씨를 누르면 크롬 없는 포스트카드 */
    v307On(document, 'click', function(ev){
      var t = ev && ev.target;
      if(!v307Closest(t, '#v265DiaryBody')) return;
      if(v307Closest(t, 'button')) return;
      try{ if(ev && ev.preventDefault) ev.preventDefault(); }catch(e0){}
      v307PostcardOpen();
    });
    /* 내 글 삭제 — 목록(행)에서도 data-v307-del 클릭 처리 (위임 1번에서 잡히지만 상세 오버레이 안도 함께) */
    /* 뒤로가기/Escape 로 포스트카드 닫기 */
    v307On(window, 'keydown', function(ev){
      if(ev && (ev.key === 'Escape' || ev.keyCode === 27)){
        if(v307PcOpen){ v307PostcardClose(); return; }
        if(v307El('v307PostDetail') && !v307El('v307PostDetail').hidden){ v307DetailClose(); return; }
        if(v307El('v307AddSheet') && !v307El('v307AddSheet').hidden){ v307El('v307AddSheet').hidden = true; return; }
        if(v307El('v307Confirm') && !v307El('v307Confirm').hidden){ v307ConfirmClose(); return; }
      }
    });
    v307On(window, 'popstate', function(){ if(v307PcOpen) v307PostcardClose(); });
  }

  /* ===================== 언어 변경 반영 ===================== */
  var v307CurLang = '';
  function v307ApplyLang(){
    try{
      v307CurLang = v307Lang();
      for(var kind in V307_COMPOSERS){
        if(!Object.prototype.hasOwnProperty.call(V307_COMPOSERS, kind)) continue;
        var btn = v307El('v307WriteBtn-' + kind);
        if(btn) btn.textContent = v307WriteState[kind] ? v307T('cancel') : v307T('write');
      }
      if(v307PcOpen){
        var sv = v307El('v307PcSave'); if(sv) sv.textContent = v307T('pcSave');
        var sh = v307El('v307PcShare'); if(sh) sh.textContent = v307T('pcShare');
      }
      v307PaintRipNote();
      v307CompactPill();
      /* 이미 그려진 목록의 동적 문구 갱신 */
      var lists = ['v276DiaryList', 'v276BoardList', 'v276QaList', 'v276BestList'];
      for(var i = 0; i < lists.length; i++){
        var l = v307El(lists[i]);
        if(l && l.querySelectorAll){
          var dels = l.querySelectorAll('[data-v307-del]');
          for(var d = 0; d < dels.length; d++) dels[d].textContent = v307T('del');
        }
      }
    }catch(e){}
  }

  /* ===================== 초기화 ===================== */
  function v307Init(){
    try{ v307InjectCss(); }catch(e0){}
    try{ v307SetupComposers(); }catch(e1){}
    try{ v307StartCommunityObserver(); }catch(e2){}
    try{ v307StartDiaryObserver(); }catch(e3){}
    try{ v307StartToolObserver(); }catch(e4){}
    try{ v307StartBookObserver(); }catch(e5){}
    try{ v307StartRipoffObserver(); }catch(e6){}
    try{ v307StartPillObserver(); }catch(e7){}
    try{ v307StartDialogGuard(); }catch(e8){}
    try{ v307StartGlobalDelegates(); }catch(e9){}
    try{ v307ApplyLang(); }catch(e10){}
    /* 언어 변경 감시 (가벼운 폴링 · v313 숨은 화면 skip) */
    try{ setInterval(function(){ if(typeof v313Hidden === 'function' && v313Hidden('v307LangPoll')) return; var l = v307Lang(); if(l !== v307CurLang) v307ApplyLang(); }, 2000); }catch(e11){}
    /* ⚠️ language/lang 변경 시 일부 목록 다시 그리기 */
    try{ window.v307 = { wikiFetch:v307WikiFetch, ripoffPrompt:v307RipoffPrompt, hotelsPromptExtra:v307HotelsPromptExtra, cleanParens:v307CleanParens, postcardOpen:v307PostcardOpen, postcardClose:v307PostcardClose, deletePost:v307DeletePost, syncBtMic:v307SyncBtMic, T:v307T, budget:function(){ return v307Budget; } }; }catch(e12){}
  }
  try{
    if(typeof document !== 'undefined' && document.readyState === 'loading') document.addEventListener('DOMContentLoaded', v307Init);
    else v307Init();
  }catch(eInit){}
})();
