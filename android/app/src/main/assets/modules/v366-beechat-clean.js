/* =====================================================================
   v366 🐝 BeeChat 대청소 (#26~#34) — modules/v366-beechat-clean.js
     #26 친구 탭 카톡식 개편 보강 — 헤더 🔍 검색 · ▦ QR 버튼(리스트에서 검색칸 포커스 / Bee 친구 추가 QR) ·
         본문 ① 내 프로필 컴팩트 1줄 → ② 추천 친구(카드 우상단 ✕) → ③ 친구 목록(ch3-messenger 렌더에 반영)
     #27 친구 롱프레스 메뉴 5종 — 즐겨찾기 · 이름 변경 · 차단 · 신고 · 삭제 (숨기기 없음 · 작은 이모지 없음)
     #28 채팅/단체방 목록 롱프레스 메뉴 — 상단 고정 · 알림 끄기/켜기 · 나가기/삭제 (확인 팝업 후 제거)
         + 방 안 ⋮ 더보기(알림 끄기/켜기 · 나가기) · 텍스트 선택 차단 CSS
     #29 설정 보강 — 전체 알림 토글(네이티브 beechatSetAllNotify 연동) · 푸시 훅 차단
     #32 여행자 커뮤니티 상위 메뉴에 「자동 예약」 아이콘 1개(PRO) → 누르면 업데이트 예정 안내
     #34 말풍선 읽음 숫자 — mock 읽음 상태 시뮬레이션(1:1 1 → 0 · 단체방 2→1→0)
     · 7개 국어 문구는 JB_CH3_MESSENGER.addStrings() 로 ch3-messenger 에 넘긴다
     · index.html 무증가(v347-gems 로더가 불러온다)
   ===================================================================== */
(function(){
  'use strict';
  var VERSION = 373;
  var LANGS = ['ko','en','ja','zh','th','vi','es'];
  var LP_MS = 520;
  function lang(){
    var l = 'ko';
    try{ l = String((typeof window !== 'undefined' && window.JB_LANG) || (typeof localStorage !== 'undefined' && localStorage.getItem('ui_lang_v1')) || 'ko'); }catch(e){}
    l = String(l).toLowerCase().split(/[-_]/)[0];
    if(l === 'kr') l = 'ko';
    if(l.indexOf('zh') === 0) l = 'zh';
    if(LANGS.indexOf(l) < 0) l = 'ko';
    return l;
  }
  function L(row){ return row ? String(row[lang()] || row.en || row.ko || '') : ''; }
  var T = {
    tabAutoReserve:{ko:'자동 예약', en:'Auto booking', ja:'自動予約', zh:'自动预订', th:'จองอัตโนมัติ', vi:'Đặt tự động', es:'Reserva auto', ru:'Автоматическое бронирование'},
    autoReserveSoon:{ko:'자동 예약은 업데이트 예정이에요', en:'Auto booking is coming in a future update', ja:'自動予約は今後のアップデートで提供予定です', zh:'自动预订将在下次更新中推出', th:'จองอัตโนมัติจะเปิดในอัปเดตถัดไป', vi:'Đặt tự động sẽ có trong bản cập nhật tới', es:'La reserva automática llegará en una próxima actualización', ru:'Автоматическое бронирование появится в будущем обновлении.'},
    searchAria:{ko:'친구 검색', en:'Search friends', ja:'友だち検索', zh:'搜索好友', th:'ค้นหาเพื่อน', vi:'Tìm bạn bè', es:'Buscar amigos', ru:'Поиск друзей'},
    pushFriendRequest:{ko:'새 친구 요청', en:'New friend request', ja:'新しい友だち申請', zh:'新的好友请求', th:'คำขอเป็นเพื่อนใหม่', vi:'Lời mời kết bạn mới', es:'Nueva solicitud de amistad', ru:'Новый запрос на добавление в друзья'},
    pushFriendAccept:{ko:'친구 요청 수락', en:'Friend request accepted', ja:'友だち申請が承認されました', zh:'好友请求已接受', th:'ตอบรับคำขอเป็นเพื่อนแล้ว', vi:'Đã chấp nhận lời mời kết bạn', es:'Solicitud de amistad aceptada', ru:'Запрос на добавление в друзья принят'},
    qrAria:{ko:'내 QR·명함', en:'My QR card', ja:'マイQR・名刺', zh:'我的二维码·名片', th:'QR·นามบัตรของฉัน', vi:'QR·Danh thiếp của tôi', es:'Mi QR y tarjeta', ru:'Моя QR-карта'},
    settingsAllNotify:{ko:'전체 알림', en:'All notifications', ja:'すべての通知', zh:'全部通知', th:'การแจ้งเตือนทั้งหมด', vi:'Tất cả thông báo', es:'Todas las notificaciones', ru:'Все уведомления'},
    settingsAllNotifyOn:{ko:'새 메시지 푸시·배너 알림을 받아요', en:'You get push and banner alerts for new messages', ja:'新着メッセージのプッシュ・バナー通知を受け取ります', zh:'接收新消息推送和横幅通知', th:'รับการแจ้งเตือนแบบพุชและแบนเนอร์สำหรับข้อความใหม่', vi:'Nhận thông báo đẩy và biểu ngữ cho tin nhắn mới', es:'Recibes avisos push y de banner de nuevos mensajes', ru:'Вы получаете push-уведомления и баннеры о новых сообщениях.'},
    settingsAllNotifyOff:{ko:'모든 BeeChat 알림이 꺼져 있어요', en:'All BeeChat notifications are off', ja:'BeeChatの通知がすべてオフになっています', zh:'所有 BeeChat 通知已关闭', th:'ปิดการแจ้งเตือน BeeChat ทั้งหมดแล้ว', vi:'Tất cả thông báo BeeChat đang tắt', es:'Todas las notificaciones de BeeChat están desactivadas', ru:'Все уведомления BeeChat отключены'},
    allNotifyOnToast:{ko:'전체 알림을 켰어요', en:'All notifications turned on', ja:'すべての通知をオンにしました', zh:'已开启全部通知', th:'เปิดการแจ้งเตือนทั้งหมดแล้ว', vi:'Đã bật tất cả thông báo', es:'Notificaciones activadas', ru:'Все уведомления включены'},
    allNotifyOffToast:{ko:'전체 알림을 껐어요', en:'All notifications turned off', ja:'すべての通知をオフにしました', zh:'已关闭全部通知', th:'ปิดการแจ้งเตือนทั้งหมดแล้ว', vi:'Đã tắt tất cả thông báo', es:'Notificaciones desactivadas', ru:'Все уведомления отключены'},
    settingsMyId:{ko:'내 ID (@handle)', en:'My ID (@handle)', ja:'マイID (@handle)', zh:'我的 ID (@handle)', th:'ID ของฉัน (@handle)', vi:'ID của tôi (@handle)', es:'Mi ID (@handle)', ru:'Мой идентификатор (@handle)'},
    myIdMake:{ko:'ID 만들기', en:'Create ID', ja:'IDを作る', zh:'创建 ID', th:'สร้าง ID', vi:'Tạo ID', es:'Crear ID', ru:'Создать идентификатор'},
    myIdChange:{ko:'ID 변경', en:'Change ID', ja:'IDを変更', zh:'修改 ID', th:'เปลี่ยน ID', vi:'Đổi ID', es:'Cambiar ID', ru:'Изменить идентификатор'},
    myIdLockedNote:{ko:'ID는 한 번만 바꿀 수 있어요', en:'You can change your ID only once', ja:'IDは一度だけ変更できます', zh:'ID只能更改一次', th:'เปลี่ยน ID ได้เพียงครั้งเดียว', vi:'Bạn chỉ có thể đổi ID một lần', es:'Solo puedes cambiar tu ID una vez', ru:'Вы можете изменить свой идентификатор только один раз.'},
    settingsTicket:{ko:'통역 통화 남은 시간', en:'Interpreted call time left', ja:'通訳通話の残り時間', zh:'口译通话剩余时间', th:'เวลาสนทนาล่ามคงเหลือ', vi:'Thời gian gọi phiên dịch còn lại', es:'Tiempo restante de llamada interpretada', ru:'Осталось интерпретированное время разговора'},
    ticketMin:{ko:'{n}분', en:'{n} min', ja:'{n}分', zh:'{n} 分钟', th:'{n} นาที', vi:'{n} phút', es:'{n} min', ru:'{n} мин.'},
    ticketMinUnit:{ko:'분', en:' min', ja:'分', zh:' 分钟', th:' นาที', vi:' phút', es:' min', ru:'мин'},
    myTickets:{ko:'내 통화 티켓', en:'My call tickets', ja:'マイ通話チケット', zh:'我的通话券', th:'ตั๋วโทรของฉัน', vi:'Vé gọi của tôi', es:'Mis tickets de llamada', ru:'Мои билеты на вызов'},
    ticketBuy:{ko:'티켓 구매', en:'Buy tickets', ja:'チケット購入', zh:'购买通话券', th:'ซื้อตั๋ว', vi:'Mua vé', es:'Comprar tickets', ru:'Купить билеты'},
    ticketRemain:{ko:'남은 통화 시간', en:'Time remaining', ja:'残り通話時間', zh:'剩余通话时间', th:'เวลาที่เหลือ', vi:'Thời gian còn lại', es:'Tiempo restante', ru:'Оставшееся время'},
    ticketUsage:{ko:'사용 · 차감 내역', en:'Usage history', ja:'利用・減算履歴', zh:'使用·扣减记录', th:'ประวัติการใช้งาน', vi:'Lịch sử sử dụng', es:'Historial de uso', ru:'История использования'},
    ticketEmpty:{ko:'아직 사용 내역이 없어요', en:'No usage yet', ja:'まだ利用履歴はありません', zh:'还没有使用记录', th:'ยังไม่มีประวัติการใช้งาน', vi:'Chưa có lịch sử sử dụng', es:'Aún no hay uso', ru:'Пока не использовался'},
    ticketBuySoon:{ko:'티켓 구매는 결제 연동 후 열려요', en:'Ticket purchase opens once billing is connected', ja:'チケット購入は決済連携後に開きます', zh:'支付接入后即可购买通话券', th:'การซื้อตั๋วจะเปิดหลังเชื่อมต่อระบบชำระเงิน', vi:'Mua vé sẽ mở sau khi kết nối thanh toán', es:'La compra se abrirá al conectar el pago', ru:'Покупка билетов откроется после подключения биллинга'},
    ticketAdded:{ko:'기본 통화 티켓 120분', en:'Default call ticket 120 min', ja:'基本通話チケット 120分', zh:'基础通话券 120 分钟', th:'ตั๋วโทรเริ่มต้น 120 นาที', vi:'Vé gọi cơ bản 120 phút', es:'Ticket de llamada básico 120 min', ru:'Билет на звонок по умолчанию 120 мин.'},
    ticketUsedCall:{ko:'통역 통화 사용', en:'Interpreted call', ja:'通訳通話の利用', zh:'口译通话使用', th:'ใช้โทรล่าม', vi:'Gọi phiên dịch', es:'Llamada interpretada', ru:'Интерпретированный звонок'},
    statusLabel:{ko:'한 줄 상태 메시지', en:'One-line status', ja:'ひとことステータス', zh:'一行状态消息', th:'ข้อความสถานะหนึ่งบรรทัด', vi:'Trạng thái một dòng', es:'Estado de una línea', ru:'Однострочный статус'},
    statusPh:{ko:'한 줄 상태 메시지', en:'One-line status message', ja:'ひとことステータスメッセージ', zh:'一行状态消息', th:'ข้อความสถานะสั้นๆ', vi:'Trạng thái ngắn', es:'Estado en una línea', ru:'Однострочное сообщение о состоянии'},
    unreadAria:{ko:'{n}명이 아직 안 읽었어요', en:'{n} not read yet', ja:'{n}人がまだ読んでいません', zh:'还有 {n} 人未读', th:'ยังมีคนไม่ได้อ่าน {n} คน', vi:'Còn {n} người chưa đọc', es:'{n} aún sin leer', ru:'{n} еще не читал'},
    recDismissAria:{ko:'추천 친구 삭제', en:'Remove recommendation', ja:'おすすめから削除', zh:'删除推荐好友', th:'ลบเพื่อนที่แนะนำ', vi:'Xóa gợi ý kết bạn', es:'Quitar recomendación', ru:'Удалить рекомендацию'},
    recDismissedToast:{ko:'추천 친구를 지웠어요', en:'Recommendation removed', ja:'おすすめから削除しました', zh:'已删除推荐好友', th:'ลบเพื่อนที่แนะนำแล้ว', vi:'Đã xóa gợi ý', es:'Recomendación eliminada', ru:'Рекомендация удалена.'},
    reqDismiss:{ko:'무시', en:'Ignore', ja:'無視', zh:'忽略', th:'ไม่สนใจ', vi:'Bỏ qua', es:'Ignorar', ru:'игнорировать'},
    reqDismissedToast:{ko:'요청을 목록에서 지웠어요', en:'Request removed from the list', ja:'リクエストを一覧から削除しました', zh:'已从列表移除请求', th:'ลบคำขอออกจากรายการแล้ว', vi:'Đã xóa yêu cầu khỏi danh sách', es:'Solicitud quitada de la lista', ru:'Запрос удален из списка'},
    roomMore:{ko:'더보기', en:'More', ja:'その他', zh:'更多', th:'เพิ่มเติม', vi:'Thêm', es:'Más', ru:'Более'},
    block:{ko:'차단', en:'Block', ja:'ブロック', zh:'屏蔽', th:'บล็อก', vi:'Chặn', es:'Bloquear', ru:'Блокировать'},
    report:{ko:'신고', en:'Report', ja:'通報', zh:'举报', th:'รายงาน', vi:'Báo cáo', es:'Denunciar', ru:'Отчет'},
    favAdd:{ko:'즐겨찾기', en:'Favorites', ja:'お気に入り', zh:'收藏', th:'รายการโปรด', vi:'Yêu thích', es:'Favoritos', ru:'Избранное'},
    favRemove:{ko:'즐겨찾기 해제', en:'Remove favorite', ja:'お気に入り解除', zh:'取消收藏', th:'เลิกรายการโปรด', vi:'Bỏ yêu thích', es:'Quitar favorito', ru:'Удалить избранное'},
    nameEdit:{ko:'이름 변경', en:'Rename', ja:'名前を変更', zh:'修改名称', th:'เปลี่ยนชื่อ', vi:'Đổi tên', es:'Cambiar nombre', ru:'Переименовать'},
    nameEditSave:{ko:'저장', en:'Save', ja:'保存', zh:'保存', th:'บันทึก', vi:'Lưu', es:'Guardar', ru:'Сохранять'},
    nameEditPh:{ko:'표시할 이름 (비우면 원래 이름)', en:'Display name (empty = original)', ja:'表示名（空なら元の名前）', zh:'显示名称（留空用原名）', th:'ชื่อที่แสดง (ว่าง = ชื่อเดิม)', vi:'Tên hiển thị (trống = tên gốc)', es:'Nombre visible (vacío = original)', ru:'Отображаемое имя (пусто = исходное)'},
    favAddedToast:{ko:'즐겨찾기에 추가했어요', en:'Added to favorites', ja:'お気に入りに追加しました', zh:'已加入收藏', th:'เพิ่มในรายการโปรดแล้ว', vi:'Đã thêm vào yêu thích', es:'Añadido a favoritos', ru:'Добавлено в избранное'},
    favRemovedToast:{ko:'즐겨찾기에서 뺐어요', en:'Removed from favorites', ja:'お気に入りから外しました', zh:'已取消收藏', th:'นำออกจากรายการโปรดแล้ว', vi:'Đã bỏ khỏi yêu thích', es:'Quitado de favoritos', ru:'Удалено из избранного'},
    aliasSavedToast:{ko:'이름을 바꿨어요', en:'Name changed', ja:'名前を変更しました', zh:'已修改名称', th:'เปลี่ยนชื่อแล้ว', vi:'Đã đổi tên', es:'Nombre cambiado', ru:'Имя изменено'},
    deleteFriendTitle:{ko:'친구 삭제', en:'Delete friend', ja:'友だちを削除', zh:'删除好友', th:'ลบเพื่อน', vi:'Xóa bạn bè', es:'Eliminar amigo', ru:'Удалить друга'},
    deleteFriendDesc:{ko:'{name}님을 친구 목록에서 삭제할까요?', en:'Remove {name} from your friends?', ja:'{name}さんを友だちリストから削除しますか？', zh:'要把 {name} 从好友列表中删除吗？', th:'ลบ {name} ออกจากรายการเพื่อนไหม?', vi:'Xóa {name} khỏi danh sách bạn bè?', es:'¿Quitar a {name} de tus amigos?', ru:'Удалить {name} из друзей?'},
    friendDeletedToast:{ko:'친구를 삭제했어요', en:'Friend deleted', ja:'友だちを削除しました', zh:'已删除好友', th:'ลบเพื่อนแล้ว', vi:'Đã xóa bạn bè', es:'Amigo eliminado', ru:'Друг удален'},
    /* v379 P0: 친구 삭제 서버 동기화 안내 (7개 국어) */
    friendDelUnsupported:{ko:'서버에 친구 삭제 기능이 아직 없어요 · 업데이트 후 다시 시도해 주세요', en:'Friend deletion is not available on the server yet · please try again after the update', ja:'サーバーに友だち削除機能がまだありません · 更新後にもう一度お試しください', zh:'服务器上还没有删除好友功能 · 请更新后再试', th:'เซิร์ฟเวอร์ยังไม่มีฟีเจอร์ลบเพื่อน · โปรดลองอีกครั้งหลังอัปเดต', vi:'Máy chủ chưa có chức năng xóa bạn · vui lòng thử lại sau bản cập nhật', es:'El servidor aún no permite eliminar amigos · inténtalo tras la actualización', ru:'Удаление друзей пока недоступно на сервере · повторите попытку после обновления.'},
    friendDelNetwork:{ko:'서버에 연결하지 못했어요 · 친구를 삭제하지 못했어요', en:'Could not reach the server · friend not deleted', ja:'サーバーに接続できませんでした · 友だちを削除できませんでした', zh:'无法连接服务器 · 未能删除好友', th:'เชื่อมต่อเซิร์ฟเวอร์ไม่ได้ · ลบเพื่อนไม่สำเร็จ', vi:'Không kết nối được máy chủ · chưa xóa bạn', es:'No se pudo conectar con el servidor · amigo no eliminado', ru:'Не удалось связаться с сервером · друг не удален'},
    friendDelFail:{ko:'친구를 삭제하지 못했어요 · 잠시 후 다시 시도해 주세요', en:'Could not delete the friend · please try again', ja:'友だちを削除できませんでした · しばらくしてからもう一度お試しください', zh:'未能删除好友 · 请稍后再试', th:'ลบเพื่อนไม่สำเร็จ · โปรดลองอีกครั้ง', vi:'Không xóa được bạn · vui lòng thử lại', es:'No se pudo eliminar al amigo · inténtalo de nuevo', ru:'Не удалось удалить друга · попробуйте еще раз'},
    pinTop:{ko:'상단 고정', en:'Pin to top', ja:'上部に固定', zh:'置顶', th:'ปักหมุดด้านบน', vi:'Ghim lên đầu', es:'Fijar arriba', ru:'Закрепить вверху'},
    unpinTop:{ko:'상단 고정 해제', en:'Unpin', ja:'上部の固定を解除', zh:'取消置顶', th:'เลิกปักหมุด', vi:'Bỏ ghim', es:'Quitar fijado', ru:'Открепить'},
    pinnedToast:{ko:'상단에 고정했어요', en:'Pinned to top', ja:'上部に固定しました', zh:'已置顶', th:'ปักหมุดด้านบนแล้ว', vi:'Đã ghim lên đầu', es:'Fijado arriba', ru:'Закреплено вверху'},
    unpinnedToast:{ko:'고정을 해제했어요', en:'Unpinned', ja:'固定を解除しました', zh:'已取消置顶', th:'เลิกปักหมุดแล้ว', vi:'Đã bỏ ghim', es:'Fijado quitado', ru:'Откреплено'},
    muteRoom:{ko:'알림 끄기', en:'Mute notifications', ja:'通知をオフ', zh:'关闭通知', th:'ปิดการแจ้งเตือน', vi:'Tắt thông báo', es:'Silenciar', ru:'Отключить уведомления'},
    unmuteRoom:{ko:'알림 켜기', en:'Turn notifications on', ja:'通知をオン', zh:'开启通知', th:'เปิดการแจ้งเตือน', vi:'Bật thông báo', es:'Activar notificaciones', ru:'Включить уведомления'},
    leaveChat:{ko:'나가기', en:'Leave', ja:'退出', zh:'退出', th:'ออก', vi:'Rời đi', es:'Salir', ru:'Оставлять'},
    deleteGroup:{ko:'방 삭제', en:'Delete room', ja:'部屋を削除', zh:'删除房间', th:'ลบห้อง', vi:'Xóa phòng', es:'Eliminar sala', ru:'Удалить комнату'},
    deleteGroupDesc:{ko:'방을 삭제하면 모든 멤버의 목록에서 사라져요', en:'Deleting the room removes it for every member', ja:'部屋を削除すると全メンバーのリストから消えます', zh:'删除房间后所有成员的列表都会移除', th:'ลบห้องแล้วจะหายไปจากรายการของทุกคน', vi:'Xóa phòng sẽ biến mất khỏi danh sách của mọi thành viên', es:'Al eliminar la sala desaparece para todos los miembros', ru:'Удаление комнаты удаляет ее для всех участников.'},
    deleteChat:{ko:'삭제', en:'Delete', ja:'削除', zh:'删除', th:'ลบ', vi:'Xóa', es:'Eliminar', ru:'Удалить'},
    leaveChatTitle:{ko:'채팅방 나가기', en:'Leave chat', ja:'チャットルームを退出', zh:'退出聊天室', th:'ออกจากห้องแชท', vi:'Rời phòng chat', es:'Salir del chat', ru:'Выйти из чата'},
    leaveChatDesc:{ko:'이 채팅방에서 나갈까요?', en:'Leave this chat room?', ja:'このチャットルームから退出しますか？', zh:'要退出这个聊天室吗？', th:'ออกจากห้องแชทนี้ไหม?', vi:'Rời khỏi phòng chat này?', es:'¿Salir de esta sala de chat?', ru:'Покинуть этот чат?'},
    deleteChatTitle:{ko:'채팅방 삭제', en:'Delete chat', ja:'チャットルームを削除', zh:'删除聊天室', th:'ลบห้องแชท', vi:'Xóa phòng chat', es:'Eliminar chat', ru:'Удалить чат'},
    deleteChatDesc:{ko:'이 채팅방을 내 목록에서 삭제할까요?', en:'Delete this chat from your list?', ja:'このチャットを一覧から削除しますか？', zh:'要从列表中删除这个聊天室吗？', th:'ลบห้องแชทนี้ออกจากรายการไหม?', vi:'Xóa phòng chat này khỏi danh sách?', es:'¿Eliminar este chat de tu lista?', ru:'Удалить этот чат из своего списка?'},
    leaveDoneToast:{ko:'채팅방에서 나갔어요', en:'You left the chat', ja:'チャットルームを退出しました', zh:'已退出聊天室', th:'ออกจากห้องแชทแล้ว', vi:'Đã rời phòng chat', es:'Saliste del chat', ru:'Вы вышли из чата'},
    deleteDoneToast:{ko:'채팅방을 삭제했어요', en:'Chat deleted', ja:'チャットルームを削除しました', zh:'已删除聊天室', th:'ลบห้องแชทแล้ว', vi:'Đã xóa phòng chat', es:'Chat eliminado', ru:'Чат удален'},
    cancel:{ko:'취소', en:'Cancel', ja:'キャンセル', zh:'取消', th:'ยกเลิก', vi:'Hủy', es:'Cancelar', ru:'Отмена'},
    confirm:{ko:'확인', en:'OK', ja:'OK', zh:'确认', th:'ตกลง', vi:'OK', es:'Aceptar', ru:'ХОРОШО'},
    groupTabComm:{ko:'1. 커뮤니티', en:'1. Community', ja:'1. コミュニティ', zh:'1. 社区', th:'1. ชุมชน', vi:'1. Cộng đồng', es:'1. Comunidad', ru:'1. Сообщество'},
    groupTabMeet:{ko:'2. 동행·번개방', en:'2. Meetups & flash', ja:'2. 同行・フラッシュ', zh:'2. 结伴·快闪房', th:'2. กลุ่มเดินทาง·นัดด่วน', vi:'2. Đồng hành·hẹn gặp', es:'2. Grupos y quedadas', ru:'2. Встречи и флэш-конференции'},
    groupFreeTag:{ko:'무료', en:'Free', ja:'無料', zh:'免费', th:'ฟรี', vi:'Miễn phí', es:'Gratis', ru:'Бесплатно'},
    makeRoom:{ko:'+ 방 만들기', en:'+ New room', ja:'+ 部屋を作る', zh:'+ 创建房间', th:'+ สร้างห้อง', vi:'+ Tạo phòng', es:'+ Crear sala', ru:'+ Новая комната'},
    makeTitle:{ko:'어떤 방을 만들까요?', en:'What kind of room?', ja:'どんな部屋を作りますか？', zh:'要创建哪种房间？', th:'จะสร้างห้องแบบไหน?', vi:'Tạo loại phòng nào?', es:'¿Qué tipo de sala?', ru:'Что за комната?'},
    makeGroup:{ko:'일반 친구 단체방', en:'Friends group chat', ja:'友だちグループチャット', zh:'好友群聊', th:'แชทกลุ่มเพื่อน', vi:'Nhóm bạn bè', es:'Chat grupal de amigos', ru:'Групповой чат друзей'},
    makeGroupDesc:{ko:'친구들과 함께하는 단체 채팅방', en:'A group chat with your friends', ja:'友だちと一緒のグループチャット', zh:'和好友一起的群聊', th:'ห้องแชทกลุ่มกับเพื่อนๆ', vi:'Phòng chat nhóm cùng bạn bè', es:'Un chat grupal con tus amigos', ru:'Групповой чат с друзьями'},
    /* v379: + 방 만들기 3갈래 — 일반 친구 단체방 / 동행 / 번개 (고른 종류로 바로 열린다) */
    makeMeetKind:{ko:'동행', en:'Meetup', ja:'同行', zh:'同行', th:'เดินทางด้วยกัน', vi:'Đồng hành', es:'Compañeros', ru:'Встреча'},
    makeMeetKindDesc:{ko:'여행 기간에 함께할 동행을 구해요 · PRO', en:'Find travel companions for your trip dates · PRO', ja:'旅行期間の同行者を探す · PRO', zh:'按旅行日期找同行旅伴 · PRO', th:'หาเพื่อนร่วมทางตามวันเดินทาง · PRO', vi:'Tìm bạn đồng hành theo ngày chuyến đi · PRO', es:'Busca compañeros para las fechas de tu viaje · PRO', ru:'Найдите попутчиков на нужные даты · PRO'},
    makeFlashKind:{ko:'번개', en:'Flash', ja:'フラッシュ', zh:'快闪', th:'นัดด่วน', vi:'Gặp nhanh', es:'Quedada', ru:'Вспышка'},
    makeFlashKindDesc:{ko:'지금부터 48시간 안에 만나요 · PRO', en:'Meet within the next 48 hours · PRO', ja:'今から48時間以内に会う · PRO', zh:'接下来48小时内见面 · PRO', th:'นัดพบภายใน 48 ชั่วโมงจากนี้ · PRO', vi:'Gặp trong 48 giờ tới · PRO', es:'Quedada dentro de las próximas 48 horas · PRO', ru:'Встречаемся в течение следующих 48 часов · PRO'},
    makeComm:{ko:'커뮤니티 공개방', en:'Community room', ja:'コミュニティ公開ルーム', zh:'社区公开房', th:'ห้องชุมชนสาธารณะ', vi:'Phòng cộng đồng', es:'Sala comunitaria', ru:'Комната отдыха'},
    makeCommDesc:{ko:'거리·도시 제한 없이 누구나 · 무료', en:'Anyone, anywhere · Free', ja:'場所を問わず誰でも · 無料', zh:'不限地区·城市，人人可进 · 免费', th:'ไม่จำกัดพื้นที่ ใครก็เข้าได้ · ฟรี', vi:'Không giới hạn khu vực · Miễn phí', es:'Cualquiera, en cualquier lugar · Gratis', ru:'Кто угодно и где угодно · Бесплатно'},
    makeMeet:{ko:'동행·번개방', en:'Meetup · flash room', ja:'同行・フラッシュ部屋', zh:'结伴·快闪房', th:'กลุ่มเดินทาง·นัดด่วน', vi:'Phòng đồng hành·hẹn gặp', es:'Sala de quedadas', ru:'Встреча · флеш-комната'},
    makeMeetDesc:{ko:'도시·지역 기준으로 같은 곳 여행자와 · PRO', en:'Travelers in your city · PRO', ja:'同じ都市の旅行者と · PRO', zh:'按城市·地区找同行旅伴 · PRO', th:'นักเดินทางในเมืองเดียวกัน · PRO', vi:'Du khách cùng thành phố · PRO', es:'Viajeros de tu ciudad · PRO', ru:'Путешественники в вашем городе · ПРО'},
    commEmpty:{ko:'아직 단체방이 없어요', en:'No group rooms yet', ja:'まだグループルームがありません', zh:'还没有群聊', th:'ยังไม่มีห้องกลุ่ม', vi:'Chưa có phòng nhóm', es:'Aún no hay salas grupales', ru:'Групповых номеров пока нет'},
    makeCommSoon:{ko:'커뮤니티 공개방 만들기는 다음 업데이트에서 열려요', en:'Creating community rooms opens in a future update', ja:'コミュニティ公開ルームの作成は今後のアップデートで開きます', zh:'社区公开房创建将在下次更新中推出', th:'การสร้างห้องชุมชนจะเปิดในอัปเดตถัดไป', vi:'Tạo phòng cộng đồng sẽ mở trong bản cập nhật tới', es:'Crear salas comunitarias llegará en una próxima actualización', ru:'Создание общественных комнат откроется в будущем обновлении.'},
    makeGroupPickHead:{ko:'함께할 친구 고르기', en:'Pick friends', ja:'一緒に入る友だちを選ぶ', zh:'选择一起的好友', th:'เลือกเพื่อนที่จะอยู่ด้วย', vi:'Chọn bạn bè', es:'Elige amigos', ru:'Выбирайте друзей'},
    makeGroupNamePh:{ko:'그룹채팅 이름', en:'Group chat name', ja:'グループチャット名', zh:'群聊名称', th:'ชื่อแชทกลุ่ม', vi:'Tên nhóm chat', es:'Nombre del chat grupal', ru:'Название группового чата'},
    makeGroupCreate:{ko:'만들기', en:'Create', ja:'作る', zh:'创建', th:'สร้าง', vi:'Tạo', es:'Crear', ru:'Создавать'},
    makeGroupNeedFriend:{ko:'친구를 한 명 이상 골라 주세요', en:'Pick at least one friend', ja:'友だちを1人以上選んでください', zh:'请至少选择一位好友', th:'เลือกเพื่อนอย่างน้อย 1 คน', vi:'Chọn ít nhất một người bạn', es:'Elige al menos un amigo', ru:'Выберите хотя бы одного друга'},
    makeGroupNeedName:{ko:'방 이름을 2글자 이상 적어 주세요', en:'Enter a name of 2+ characters', ja:'部屋の名前を2文字以上入力してください', zh:'请填写 2 个字以上的名称', th:'ใส่ชื่อห้องอย่างน้อย 2 ตัวอักษร', vi:'Nhập tên từ 2 ký tự trở lên', es:'Escribe un nombre de 2 o más caracteres', ru:'Введите имя из 2+ символов'},
    makeGroupDone:{ko:'그룹채팅을 만들었어요', en:'Group chat created', ja:'グループチャットを作りました', zh:'已创建群聊', th:'สร้างแชทกลุ่มแล้ว', vi:'Đã tạo nhóm chat', es:'Chat grupal creado', ru:'Групповой чат создан.'},
    makeGroupSoon:{ko:'지금은 그룹채팅을 만들 수 없어요', en:'Group chat creation is unavailable right now', ja:'今はグループチャットを作成できません', zh:'现在无法创建群聊', th:'ตอนนี้ไม่สามารถสร้างแชทกลุ่มได้', vi:'Hiện không thể tạo nhóm chat', es:'No se puede crear el chat grupal ahora', ru:'Создание группового чата сейчас недоступно.'},
    makeGroupFail:{ko:'그룹채팅을 만들지 못했어요 · 잠시 후 다시 시도해 주세요', en:'Could not create the group chat · please try again', ja:'グループチャットを作成できませんでした · 少し後でもう一度お試しください', zh:'未能创建群聊 · 请稍后再试', th:'สร้างแชทกลุ่มไม่สำเร็จ · โปรดลองอีกครั้ง', vi:'Không tạo được nhóm chat · hãy thử lại', es:'No se pudo crear el chat grupal · inténtalo de nuevo', ru:'Не удалось создать групповой чат · повторите попытку.'},
    makeGroupAuth:{ko:'로그인이 필요해요 · Google로 로그인한 뒤 다시 시도해 주세요', en:'Please sign in with Google and try again', ja:'ログインが必要です · Googleでログインしてからお試しください', zh:'需要登录 · 请先用 Google 登录后再试', th:'ต้องเข้าสู่ระบบก่อน · โปรดเข้าสู่ระบบด้วย Google แล้วลองใหม่', vi:'Cần đăng nhập · hãy đăng nhập bằng Google rồi thử lại', es:'Inicia sesión con Google y vuelve a intentarlo', ru:'Пожалуйста, войдите в систему с помощью Google и повторите попытку.'},
    makeGroupRate:{ko:'잠시 요청이 많아요 · 조금 있다가 다시 시도해 주세요', en:'Too many requests · please try again shortly', ja:'リクエストが多すぎます · 少し後でもう一度お試しください', zh:'请求过多 · 请稍后再试', th:'มีคำขอมากเกินไป · โปรดลองใหม่ในอีกสักครู่', vi:'Quá nhiều yêu cầu · hãy thử lại sau', es:'Demasiadas solicitudes · inténtalo en un momento', ru:'Слишком много запросов · повторите попытку позже.'},
    makeGroupNetwork:{ko:'인터넷 연결을 확인한 뒤 다시 시도해 주세요', en:'Check your internet connection and try again', ja:'インターネット接続を確認してもう一度お試しください', zh:'请检查网络连接后再试', th:'โปรดตรวจสอบการเชื่อมต่ออินเทอร์เน็ตแล้วลองใหม่', vi:'Kiểm tra kết nối mạng rồi thử lại', es:'Revisa la conexión a internet e inténtalo de nuevo', ru:'Проверьте подключение к Интернету и повторите попытку.'}
  };
  function t(k, vars){
    var s = L(T[k] || {}) || k;
    if(vars){ for(var x in vars){ if(Object.prototype.hasOwnProperty.call(vars, x)) s = s.split('{' + x + '}').join(String(vars[x])); } }
    return s;
  }
  function esc(s){ return String(s == null ? '' : s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }
  function el(id){ try{ return document.getElementById(id); }catch(e){ return null; } }
  function qs(s){ try{ return document.querySelector(s); }catch(e){ return null; } }
  function M(){ try{ return window.JB_CH3_MESSENGER || null; }catch(e){ return null; } }
  function ch3state(){ try{ var m = M(); return (m && m.getState) ? m.getState() : null; }catch(e){ return null; } }
  function lsGet(k, d){ try{ var v = localStorage.getItem(k); return v == null ? d : v; }catch(e){ return d; } }
  function lsSet(k, v){ try{ localStorage.setItem(k, String(v)); }catch(e){} }
  function jmap(k){ try{ var o = JSON.parse(lsGet(k, '{}')); return (o && typeof o === 'object') ? o : {}; }catch(e){ return {}; } }
  function jmapSet(k, o){ try{ localStorage.setItem(k, JSON.stringify(o || {})); }catch(e){} }
  function toast(m){ try{ var mm = M(); if(mm && mm.toast){ mm.toast(m); return; } }catch(e){} try{ if(window.v215Toast) window.v215Toast(m); }catch(e2){} }
  function render(){ try{ var mm = M(); if(mm && mm.render) mm.render(); }catch(e){} }

  /* ---------- 저장소 ---------- */
  var LS_FAV = 'jb366_fav_v1', LS_ALIAS = 'jb366_alias_v1', LS_PIN = 'jb366_pin_v1', LS_READS = 'jb366_reads_v1', LS_MOCK = 'jb_ch3_mock_v1';

  /* ---------- CSS ---------- */
  function injectCss(){
    try{
      if(el('v366CleanCss')) return;
      var st = document.createElement('style'); st.id = 'v366CleanCss';
      st.textContent =
        /* 헤더: 아이콘 버튼 4개(검색·QR·친구 추가·설정)가 360에서도 들어가게 핀 바로가기는 아이콘만 */
        '#ch3App .ch3-header{gap:4px;padding:0 8px}' +
        '#ch3App .ch3-header .ch3-iconbtn{width:34px;height:34px;border-radius:11px}' +
        '#ch3App #ch3PinShortcutBtn{width:34px;height:34px;padding:0;justify-content:center;border-radius:11px}' +
        '#ch3App #ch3PinShortcutBtn .ch3-icotxt span{display:none}' +
        '#ch3App #v366SearchBtn,#ch3App #v366QrBtn{display:inline-flex;align-items:center;justify-content:center}' +
        '#ch3App #v366SearchBtn .ch3-ico,#ch3App #v366QrBtn .ch3-ico{width:19px;height:19px}' +
        '#ch3App .ch3-brandtxt{min-width:0}' +
        /* 5탭: 자동 예약 PRO 배지 */
        '#ch3App .ch3-tabAuto .ch3-tabprem{position:absolute;top:4px;right:6px;padding:1px 4px;border-radius:999px;background:var(--v-accent,#FFD43B);color:var(--v-accent-ink,#171200);font-size:7.5px;font-weight:900;line-height:1.35;border:1px solid var(--v-accent-ink,#171200);letter-spacing:0}' +
        '#ch3App .ch3-tablab{white-space:nowrap}' +
        /* #26 내 프로필 컴팩트 1줄 */
        '#ch3App .v366prof{display:flex;align-items:center;gap:8px;width:100%;padding:8px 11px;margin:0 0 8px;border-radius:15px;border:1.5px solid var(--v-line,#E1E4EA);background:var(--v-surface,#fff);color:var(--v-text,#111318);font-family:inherit;text-align:left;cursor:pointer;-webkit-tap-highlight-color:transparent;user-select:none;-webkit-user-select:none}' +
        '#ch3App .v366prof .ch3-av{width:30px;height:30px}' +
        '#ch3App .v366prof b{font-size:13.5px;font-weight:900;flex:none;max-width:34%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
        '#ch3App .v366profsub{font-size:11px;font-weight:700;color:var(--v-sub,#474E5C);flex:none;white-space:nowrap}' +
        '#ch3App .v366profstat{flex:1 1 auto;min-width:0;text-align:right;font-size:11.5px;font-weight:700;color:var(--v-sub,#474E5C);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
        '#ch3App .v366profstat.ph{color:var(--v-mute,#6E7686);opacity:.75}' +
        /* #26 추천 친구 ✕ */
        '#ch3App .ch3-reccard{position:relative}' +
        '#ch3App .ch3-recdismiss{position:absolute;top:5px;right:5px;width:22px;height:22px;padding:0;border-radius:50%;border:0;background:var(--v-chip,#ECEFF3);color:var(--v-sub,#474E5C);font-family:inherit;font-size:10.5px;font-weight:900;line-height:1;display:inline-flex;align-items:center;justify-content:center;cursor:pointer;z-index:2;-webkit-tap-highlight-color:transparent}' +
        /* #27 즐겨찾기 별 */
        '#ch3App .v366star{color:#F59E0B;font-size:12px}' +
        /* #28 텍스트 선택 차단 */
        '#ch3App .ch3-room,#ch3App .ch3-row,#ch3App .ch3-reccard,#ch3App .ch3-reqcard,#ch3App .ch3-msgbody{user-select:none;-webkit-user-select:none;-webkit-touch-callout:none}' +
        '#ch3App .ch3-room.v366pinned{border-color:var(--v-accent-ink,#171200)}' +
        '#ch3App .v366pinmark{display:inline-block;margin-left:4px;font-size:10px;font-weight:900;color:var(--v-sub,#474E5C);vertical-align:middle}' +
        /* #31 요청 ✕ */
        '#ch3App .ch3-reqx{width:28px;height:28px;padding:0;border-radius:999px;display:inline-flex;align-items:center;justify-content:center;font-family:inherit;font-size:11.5px;font-weight:900;line-height:1;cursor:pointer}' +
        /* #33 티켓 */
        '#ch3App .v366buybtn{border-color:#2B2110;background:#FFD43B;color:#171200;font-weight:900}' +
        '#ch3App .v366setid{justify-content:space-between;gap:8px}' +
        '#ch3App .v366setidbtn{flex:none;min-height:32px;padding:0 11px;border-radius:999px;border:1.5px solid #2B2110;background:#FFD43B;color:#171200;font-family:inherit;font-size:11.5px;font-weight:900;cursor:pointer;white-space:nowrap}' +
        '#ch3App .v366tkCard{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:12px 14px;border-radius:16px;background:var(--v-on-bg,#FFF0AE);border:1px solid var(--v-line,#E1E4EA);margin:0 0 10px}' +
        '#ch3App .v366tkLab{font-size:12px;font-weight:800;color:var(--v-sub,#474E5C)}' +
        '#ch3App .v366tkMin{font-size:20px;font-weight:900;color:var(--v-text,#111318)}' +
        '#ch3App .v366tkHead{font-size:11.5px;font-weight:900;color:var(--v-sub,#474E5C);margin:2px 2px 6px}' +
        '#ch3App .v366tkLog{display:flex;flex-direction:column;gap:5px;max-height:180px;overflow-y:auto}' +
        '#ch3App .v366tkRow{display:flex;align-items:center;gap:8px;padding:8px 10px;border-radius:12px;background:var(--v-surface,#fff);border:1px solid var(--v-line,#E1E4EA);font-size:11.5px;font-weight:800}' +
        '#ch3App .v366tkTime{flex:none;color:var(--v-mute,#6E7686);font-weight:700}' +
        '#ch3App .v366tkNote{flex:1;min-width:0;color:var(--v-text,#111318);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
        '#ch3App .v366tkDelta{flex:none;font-weight:900}' +
        '#ch3App .v366tkDelta.pos{color:#15803d}' +
        '#ch3App .v366tkDelta.neg{color:#B45309}' +
        '#ch3App .v366tkEmpty{padding:10px 2px;font-size:11.5px;font-weight:700;color:var(--v-sub,#474E5C);text-align:center}' +
        /* #34 말풍선: [상대 아바타] [말풍선] [시간·안 읽은 숫자] */
        '#ch3App .ch3-msg{flex-direction:row;align-items:flex-end;gap:6px;max-width:88%}' +
        '#ch3App .ch3-msg.mine{flex-direction:row;justify-content:flex-end}' +
        '#ch3App .ch3-mavwrap{flex:none;align-self:flex-start;margin-top:2px}' +
        '#ch3App .ch3-mavwrap .ch3-av{width:30px;height:30px}' +
        '#ch3App .ch3-msgbody{display:flex;flex-direction:column;align-items:flex-start;min-width:0;max-width:100%}' +
        '#ch3App .ch3-msg.mine .ch3-msgbody{align-items:flex-end}' +
        '#ch3App .ch3-msgmeta{flex:none;display:flex;flex-direction:column;align-items:flex-start;justify-content:flex-end;gap:2px;padding-bottom:2px}' +
        '#ch3App .ch3-msg.mine .ch3-msgmeta{align-items:flex-end}' +
        '#ch3App .ch3-msgmeta .ch3-mtime{margin:0;white-space:nowrap}' +
        '#ch3App .ch3-unreadnum{display:inline-flex;align-items:center;justify-content:center;min-width:16px;height:16px;padding:0 4px;border-radius:999px;background:#FFD43B;color:#171200;border:1px solid #DCC014;font-size:9.5px;font-weight:900;line-height:1}' +
        /* v366 액션시트(롱프레스 메뉴 · 확인 팝업 · 방 만들기) */
        '#v366Sheet{position:fixed;inset:0;z-index:99996;display:flex;align-items:flex-end;justify-content:center;background:rgba(10,12,16,.5);font-family:-apple-system,system-ui,"Roboto","Noto Sans KR",sans-serif}' +
        '#v366Sheet[hidden]{display:none !important}' +
        '#v366ShCard{width:100%;max-width:440px;max-height:86dvh;overflow-y:auto;background:#fff;color:#111318;border-radius:20px 20px 0 0;padding:10px 12px calc(14px + env(safe-area-inset-bottom,0px));box-sizing:border-box}' +
        'html[data-theme="dark"] #v366ShCard{background:#1D212A;color:#F2F4F8}' +
        '#v366ShCard *{box-sizing:border-box;-webkit-tap-highlight-color:transparent}' +
        '.v366shHead{display:flex;align-items:center;gap:8px;padding:4px 4px 10px;border-bottom:1px solid rgba(128,128,128,.22);margin-bottom:8px}' +
        '.v366shHead b{flex:1;min-width:0;font-size:14.5px;font-weight:900;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
        '.v366shX{flex:none;width:30px;height:30px;border-radius:50%;border:0;background:rgba(128,128,128,.18);color:inherit;font-family:inherit;font-size:12px;font-weight:900;cursor:pointer}' +
        '.v366shRow{display:flex;align-items:center;gap:10px;width:100%;min-height:50px;padding:10px 12px;margin:6px 0;border-radius:14px;border:1.5px solid rgba(128,128,128,.28);background:transparent;color:inherit;font-family:inherit;font-size:13.5px;font-weight:800;text-align:left;cursor:pointer}' +
        '.v366shRow b{flex:1;min-width:0;font-weight:900}' +
        '.v366shRow small{display:block;font-size:10.5px;font-weight:700;color:#6E7686;margin-top:2px;line-height:1.35}' +
        'html[data-theme="dark"] .v366shRow small{color:#9AA4B5}' +
        '.v366shRow.danger{color:#C81E1E;border-color:rgba(200,30,30,.4)}' +
        'html[data-theme="dark"] .v366shRow.danger{color:#FF7066}' +
        '.v366shRow.pri{background:#FFD43B;border-color:#2B2110;color:#171200}' +
        '.v366shRow.pri small{color:#5A430B}' +
        '.v366shDesc{margin:2px 4px 8px;font-size:12px;font-weight:700;line-height:1.45;color:#474E5C;word-break:keep-all}' +
        'html[data-theme="dark"] .v366shDesc{color:#BAC2CF}' +
        '.v366shInput{width:100%;height:44px;border-radius:12px;border:1.5px solid rgba(128,128,128,.4);background:transparent;color:inherit;padding:0 12px;font-family:inherit;font-size:13.5px;font-weight:700;outline:none;margin:0 0 8px}' +
        '.v366shPick{display:flex;align-items:center;gap:9px;padding:9px 10px;margin:6px 0;border-radius:13px;border:1.5px solid rgba(128,128,128,.28);font-size:13px;font-weight:800}' +
        '.v366shPick .ch3-av{width:36px;height:36px}' +
        '.v366shPick input{width:18px;height:18px;accent-color:#F59E0B;flex:none;margin:0}' +
        '.v366shPick span{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}' +
        /* #32 여행자 커뮤니티 상위 메뉴 자동 예약 */
        '#v276Grid #v276IcoAutoReserve{order:8}' +
        '#v276Grid #v276IcoAutoReserve .v276ico{position:relative}' +
        '#v276Grid #v276IcoAutoReserve .v366commPrem{position:absolute;right:2px;top:2px;padding:1px 6px;border-radius:999px;background:#FFD43B;color:#171200;border:1px solid #171200;font-size:9px;font-weight:900;line-height:1.35}' +
        '@media (max-width:360px){#ch3App .ch3-header .ch3-iconbtn{width:32px;height:32px}#ch3App #ch3PinShortcutBtn{width:32px;height:32px}}' +
        /* v366 (준 09:07): 라이브·사진 전체화면 대기 중 초록 진행 링을 화면 가운데로 */
        '#liveFullModal #liveFullRing,#photoFullModal #photoFullRing{position:fixed !important;left:50% !important;top:50% !important;right:auto !important;bottom:auto !important;transform:translate(-50%,-50%) !important;margin:0 !important;align-self:center !important;z-index:6}' +
        '#liveFullModal #liveFullRing .rgTx,#photoFullModal #photoFullRing .rgTx{text-align:center}';
      (document.head || document.documentElement).appendChild(st);
    }catch(e){}
  }

  /* ---------- #26 헤더 🔍 검색 · ▦ QR ---------- */
  var SVG_SEARCH = '<svg class="ch3-ico" data-ch3-ico="search" viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/></svg>';
  var SVG_QR = '<svg class="ch3-ico" data-ch3-ico="qr" viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="4" width="6" height="6" rx="1"/><rect x="14" y="4" width="6" height="6" rx="1"/><rect x="4" y="14" width="6" height="6" rx="1"/><path d="M14 14h2v2h-2zM18 14h2v2h-2zM14 18h2v2h-2zM18 18h2v2h-2z"/></svg>';
  function focusFriendSearch(){
    var st = ch3state(); if(!st) return;
    if(st.view === 'room' || st.tab !== 'friends'){
      var tb = qs('#ch3App .ch3-tabs [data-tab="friends"]');
      if(tb && tb.click){ try{ tb.click(); }catch(e0){} }
      else { try{ if(window.jbOpenMessenger) window.jbOpenMessenger({ tab: 'friends' }); }catch(e1){} }
    }
    setTimeout(function(){
      try{
        var inp = el('v361SearchInput');
        if(inp){
          try{ inp.scrollIntoView({ block: 'center' }); }catch(e2){}
          try{ inp.focus(); }catch(e3){}
        }
      }catch(e){}
    }, 380);
  }
  function openQrCard(){
    try{ if(window.jb363Add && typeof window.jb363Add.open === 'function'){ window.jb363Add.open('qr'); return; } }catch(e){}
    try{ if(window.jb347Ch3 && typeof window.jb347Ch3.openQrInvite === 'function') window.jb347Ch3.openQrInvite(); }catch(e2){}
  }
  function injectHeaderButtons(){
    try{
      var st = ch3state(); if(!st || !st.open) return;
      var head = qs('#ch3App .ch3-header'); if(!head) return;
      var add = el('ch3AddFriendBtn');
      /* v369: 헤더 돋보기(#v366SearchBtn)는 지금 숨김 — 친구 탭 검색 박스 제거로 할 일이 없어졌고, 다른 기능이 v370+ 에 들어올 예정.
         나중에 다시 켜려면 V370_SEARCH_BTN = true (코드는 그대로 남겨 둔다). */
      if(V370_SEARCH_BTN && !el('v366SearchBtn')){
        var b1 = document.createElement('button'); b1.type = 'button'; b1.id = 'v366SearchBtn'; b1.className = 'ch3-iconbtn';
        b1.setAttribute('aria-label', t('searchAria')); b1.title = t('searchAria'); b1.innerHTML = SVG_SEARCH;
        b1.addEventListener('click', function(ev){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){} focusFriendSearch(); });
        if(add && add.parentNode === head) head.insertBefore(b1, add); else head.appendChild(b1);
      } else if(!V370_SEARCH_BTN){ var b1old = el('v366SearchBtn'); if(b1old && b1old.parentNode) b1old.parentNode.removeChild(b1old); }
      else { var b1e = el('v366SearchBtn'); b1e.setAttribute('aria-label', t('searchAria')); b1e.title = t('searchAria'); if(add && b1e.nextSibling !== add && add.parentNode === head) head.insertBefore(b1e, add); }
      if(!el('v366QrBtn')){
        var b2 = document.createElement('button'); b2.type = 'button'; b2.id = 'v366QrBtn'; b2.className = 'ch3-iconbtn';
        b2.setAttribute('aria-label', t('qrAria')); b2.title = t('qrAria'); b2.innerHTML = SVG_QR;
        b2.addEventListener('click', function(ev){ try{ ev.preventDefault(); ev.stopPropagation(); }catch(e0){} openQrCard(); });
        if(add && add.parentNode === head) head.insertBefore(b2, add); else head.appendChild(b2);
      } else { var b2e = el('v366QrBtn'); b2e.setAttribute('aria-label', t('qrAria')); b2e.title = t('qrAria'); if(add && b2e.nextSibling !== add && add.parentNode === head) head.insertBefore(b2e, add); }
    }catch(e){}
  }

  /* ---------- v366 액션시트 ---------- */
  var PENDING = null, CUR = {};
  function sheetEl(){
    var m = el('v366Sheet'); if(m) return m;
    m = document.createElement('div'); m.id = 'v366Sheet'; m.hidden = true;
    m.setAttribute('role', 'dialog'); m.setAttribute('aria-modal', 'true');
    m.innerHTML = '<div id="v366ShCard" data-v366-shstop="1"></div>';
    (document.body || document.documentElement).appendChild(m);
    m.addEventListener('click', function(ev){ try{ if(ev && ev.target === m) closeSheet(); }catch(e0){} }, false);
    m.addEventListener('click', onSheetClick, false);
    return m;
  }
  function shHead(title){ return '<div class="v366shHead"><b>' + esc(title) + '</b><button type="button" class="v366shX" data-v366-sh="close" aria-label="' + esc(t('cancel')) + '">✕</button></div>'; }
  function row(act, label, extra, cls){ return '<button type="button" class="v366shRow' + (cls ? ' ' + cls : '') + '" data-v366-sh="' + esc(act) + '"><b>' + esc(label) + '</b>' + (extra || '') + '</button>'; }
  function openSheet(html){ var m = sheetEl(); el('v366ShCard').innerHTML = html; m.hidden = false; return m; }
  function closeSheet(){ try{ var m = el('v366Sheet'); if(m) m.hidden = true; }catch(e){} PENDING = null; }
  function isSheetOpen(){ var m = el('v366Sheet'); return !!(m && !m.hidden); }

  function friendById(uid){ var st = ch3state(); if(!st) return null; for(var i = 0; i < (st.friends || []).length; i++){ if(st.friends[i] && st.friends[i].userId === uid) return st.friends[i]; } return null; }
  function aliasMap(){ return jmap(LS_ALIAS); }
  function favMap(){ return jmap(LS_FAV); }
  function dispName(uid, fallback){ var a = aliasMap()[uid]; if(a) return String(a); var f = friendById(uid); return String((f && f.nickname) || fallback || uid || ''); }

  /* #27 친구 롱프레스 메뉴 — 즐겨찾기 · 이름 변경 · 차단 · 신고 · 삭제 (작은 이모지 없음) */
  function openFriendMenu(uid){
    if(!uid) return;
    CUR = { kind: 'friend', uid: uid };
    var f = friendById(uid); var isFav = !!favMap()[uid];
    var html = shHead(dispName(uid, f && f.nickname));
    html += row('fav', isFav ? t('favRemove') : t('favAdd'));
    html += row('rename', t('nameEdit'));
    html += row('block', t('block'));
    html += row('report', t('report'));
    html += row('delFriend', t('deleteChat'), '', 'danger');   /* #27: 삭제 */
    html += '<button type="button" class="v366shRow" data-v366-sh="close"><b>' + esc(t('cancel')) + '</b></button>';
    openSheet(html);
  }
  function openRename(uid){
    CUR = { kind: 'rename', uid: uid };
    var html = shHead(t('nameEdit'));
    html += '<input class="v366shInput" id="v366AliasInput" type="text" maxlength="24" autocomplete="off" placeholder="' + esc(t('nameEditPh')) + '" value="' + esc(aliasMap()[uid] || '') + '">';
    html += '<button type="button" class="v366shRow pri" data-v366-sh="aliasSave"><b>' + esc(t('nameEditSave')) + '</b></button>';
    html += '<button type="button" class="v366shRow" data-v366-sh="close"><b>' + esc(t('cancel')) + '</b></button>';
    openSheet(html);
    setTimeout(function(){ try{ var i = el('v366AliasInput'); if(i) i.focus(); }catch(e){} }, 60);
  }
  function openConfirm(kind, title, desc, okLabel, fn){
    CUR = { kind: kind };
    PENDING = fn;
    var html = shHead(title);
    if(desc) html += '<p class="v366shDesc">' + esc(desc) + '</p>';
    html += '<button type="button" class="v366shRow danger" data-v366-sh="confirmYes"><b>' + esc(okLabel) + '</b></button>';
    html += '<button type="button" class="v366shRow" data-v366-sh="close"><b>' + esc(t('cancel')) + '</b></button>';
    openSheet(html);
  }

  /* #28 방 목록 롱프레스 메뉴 — 상단 고정 · 알림 끄기/켜기 · 나가기/삭제 */
  function roomById(rid){ var st = ch3state(); if(!st) return null; for(var i = 0; i < (st.rooms || []).length; i++){ if(st.rooms[i] && st.rooms[i].roomId === rid) return st.rooms[i]; } return null; }
  function openRoomMenu(rid){
    if(!rid) return;
    var r = roomById(rid); if(!r) return;
    CUR = { kind: 'room', rid: rid };
    var pinned = !!jmap(LS_PIN)[rid];
    var muted = !!(r.muted || r.notify === false);
    var html = shHead(r.name || '');
    var isGroup = (r.type === 'group');
    var isOwner = (r.owner === 'me');
    if (r.left) {
      /* v372: 이미 나간 방 — 삭제(목록에서 완전히 지우기)만 보여 준다 */
      html += row('delRoom', t('deleteChat'), '<small>' + esc(t('deleteChatDesc')) + '</small>', 'danger');
    } else if (isGroup) {
      /* v375: 단체방 — 일반 참여자는 「나가기」 1개만(퇴장 + 목록 제거) · 방장(개설자)만 「나가기」 + 「방 삭제」 */
      html += row('leave', t('leaveChat'));
      if (isOwner) html += row('delRoom', t('deleteGroup'), '<small>' + esc(t('deleteGroupDesc')) + '</small>', 'danger');
    } else {
      html += row('pin', pinned ? t('unpinTop') : t('pinTop'));
      html += row('mute', muted ? t('unmuteRoom') : t('muteRoom'));
      html += row('leave', t('leaveChat'));
      /* v372: 1:1 방도 나가기 뒤 목록에서 완전히 지우는 삭제 옵션 제공 */
      html += row('delRoom', t('deleteChat'), '', 'danger');
    }
    html += '<button type="button" class="v366shRow" data-v366-sh="close"><b>' + esc(t('cancel')) + '</b></button>';
    openSheet(html);
  }
  /* 방 안 ⋮ 더보기 — 알림 끄기/켜기 · 나가기 · 삭제 */
  function openRoomMore(){
    var st = ch3state(); if(!st || !st.room) return;
    var r = st.room; var rid = st.roomId || r.roomId;
    CUR = { kind: 'roommore', rid: rid };
    var muted = !!(r.muted || r.notify === false || r.state === 'request');
    var html = shHead(r.name || '');
    var isGroup2 = (r.type === 'group');
    var isOwner2 = (r.owner === 'me');
    if (r.left) {
      html += row('delRoom', t('deleteChat'), '<small>' + esc(t('deleteChatDesc')) + '</small>', 'danger');
    } else if (isGroup2) {
      /* v375: 단체방 — 일반 참여자는 「나가기」 1개만 · 방장만 「나가기」 + 「방 삭제」 */
      html += row('leave', t('leaveChat'));
      if (isOwner2) html += row('delRoom', t('deleteGroup'), '<small>' + esc(t('deleteGroupDesc')) + '</small>', 'danger');
    } else {
      html += row('mute', muted ? t('unmuteRoom') : t('muteRoom'));
      html += row('leave', t('leaveChat'));
      html += row('delRoom', t('deleteChat'), '', 'danger');
    }
    html += '<button type="button" class="v366shRow" data-v366-sh="close"><b>' + esc(t('cancel')) + '</b></button>';
    openSheet(html);
  }
  function doMuteClick(rid){
    closeSheet();
    var b = null;
    var st = ch3state();
    if(st && st.view === 'room' && st.roomId === rid){ b = qs('#ch3App .ch3-roomhead [data-act="roomBell"]'); if(!b) b = qs('#ch3App .ch3-roomhead .ch3-iconbtn.off'); }
    if(!b){ try{ b = qs('#ch3App .ch3-room[data-rid="' + (window.CSS && CSS.escape ? CSS.escape(rid) : rid) + '"] .ch3-bell'); }catch(e){} }
    if(b && b.click){ try{ b.click(); return; }catch(e2){} }
    toast(t('toastError'));
  }
  function leaveRoomFlow(rid, hard){
    closeSheet();
    // ch3-messenger 의 leaveRoomAction (v366 export) 사용 — 없으면 roomBack/새로고침 안내
    var M0 = M();
    if(M0 && typeof M0.leaveRoom === 'function'){
      try{ M0.leaveRoom(rid, !!hard); return; }catch(e){}
    }
    try{
      if(window.jbCloseMessenger && ch3state() && ch3state().view === 'room'){ window.jbCloseMessenger(); }
    }catch(e2){}
  }
  function confirmLeave(rid, hard){
    var r = roomById(rid) || (ch3state() && ch3state().room) || null;
    var g = r && r.type === 'group';
    var owner = !!(r && r.owner === 'me');
    if(hard) openConfirm('room', g ? t('deleteGroup') : t('deleteChatTitle'), g ? t('deleteGroupDesc') : t('deleteChatDesc'), g ? t('deleteGroup') : t('deleteChat'), function(){ leaveRoomFlow(rid, true); });
    else openConfirm('room', t('leaveChatTitle'), t('leaveChatDesc'), t('leaveChat'), function(){
      leaveRoomFlow(rid, false);
      /* v375: 단체방 일반 참여자의 「나가기」 = 퇴장 + 내 목록에서 제거 */
      if(g && !owner && typeof window !== 'undefined' && typeof window.jb375MarkRoomRemoved === 'function'){ try{ window.jb375MarkRoomRemoved(rid); }catch(eMR){} }
    });
  }

  function onSheetClick(ev){
    var b = null;
    try{ b = ev && ev.target && ev.target.closest ? ev.target.closest('[data-v366-sh]') : null; }catch(e0){}
    if(!b) return;
    try{ ev.preventDefault(); ev.stopPropagation(); }catch(e1){}
    var act = b.getAttribute('data-v366-sh');
    var uid = CUR.uid || '', rid = CUR.rid || '';
    if(act === 'close'){ closeSheet(); return; }
    if(act === 'confirmYes'){ var fn = PENDING; closeSheet(); if(typeof fn === 'function') fn(); return; }
    if(act === 'fav'){
      if(!uid) return;
      var fm = favMap(); var nowOn = !fm[uid];
      if(nowOn) fm[uid] = Date.now(); else delete fm[uid];
      jmapSet(LS_FAV, fm); closeSheet(); toast(t(nowOn ? 'favAddedToast' : 'favRemovedToast')); render(); return;
    }
    if(act === 'rename'){ if(uid) openRename(uid); return; }
    if(act === 'aliasSave'){
      if(!uid) return;
      var inp = el('v366AliasInput'); var v = inp ? String(inp.value || '').trim().slice(0, 24) : '';
      var am = aliasMap(); if(v) am[uid] = v; else delete am[uid];
      jmapSet(LS_ALIAS, am); closeSheet(); toast(t('aliasSavedToast')); render(); return;
    }
    if(act === 'block'){
      closeSheet(); var st1 = ch3state(); if(!st1 || !uid) return;
      st1.sheet = { type: 'block' }; st1.sheetData = { uid: uid, rid: '', name: dispName(uid) }; render(); return;
    }
    if(act === 'report'){
      closeSheet(); var st2 = ch3state(); if(!st2 || !uid) return;
      st2.reportReason = 'spam'; st2.sheet = { type: 'report' }; st2.sheetData = { mode: 'request', rid: '', uid: uid, name: dispName(uid) }; render(); return;
    }
    if(act === 'delFriend'){
      var nm = dispName(uid);
      openConfirm('friend', t('deleteFriendTitle'), t('deleteFriendDesc', { name: nm }), t('deleteFriendTitle'), function(){
        function localCleanup(){
          try{
            var st3 = ch3state(); if(st3 && st3.friends){ st3.friends = st3.friends.filter(function(x){ return !x || x.userId !== uid; }); }
            try{ var raw = JSON.parse(lsGet(LS_MOCK, 'null')); if(raw && raw.friendships && raw.friendships[uid]){ delete raw.friendships[uid]; lsSet(LS_MOCK, JSON.stringify(raw)); } }catch(eM){}
            var am2 = aliasMap(); if(am2[uid]){ delete am2[uid]; jmapSet(LS_ALIAS, am2); }
            var fm2 = favMap(); if(fm2[uid]){ delete fm2[uid]; jmapSet(LS_FAV, fm2); }
            try{ var st4 = ch3state(); if(st4 && st4.requested && st4.requested[uid]) delete st4.requested[uid]; }catch(eRq){}
            /* v379: 캐시에도 남지 않게 저장 캐시를 비운다 — 다시 불러오면 최신 목록으로 채워진다 */
            try{ localStorage.removeItem('jb372_ch3_cache_v1'); }catch(eC){}
            toast(t('friendDeletedToast'));
            render();
          }catch(e3){}
        }
        function refreshSearch(){
          try{
            var q = '';
            try{ var S = window.jb363Add && window.jb363Add._state ? window.jb363Add._state() : null; q = String((S && S.q) || ''); }catch(e0){}
            if(!q){ try{ var S2 = window.jb361Ch3 && window.jb361Ch3._search ? window.jb361Ch3._search() : null; q = String((S2 && S2.q) || ''); }catch(e1){} }
            if(q){
              if(window.jb363Add && typeof window.jb363Add.doSearch === 'function') window.jb363Add.doSearch(q);
              else if(window.jb361Ch3 && typeof window.jb361Ch3.doSearch === 'function') window.jb361Ch3.doSearch(q);
            }
          }catch(e2){}
        }
        var M0 = M();
        var fnDel = (M0 && typeof M0.deleteFriendOnServer === 'function') ? M0.deleteFriendOnServer : null;
        if(!fnDel){ toast(t('friendDelUnsupported')); return; }
        /* v379 P0: 실서버 DELETE /ch3/friends/:uid → 성공(200/204) 시에만 로컬 목록·별명·즐겨찾기 정리 + 새로고침 */
        Promise.resolve(fnDel(uid)).then(function(res){
          res = res || {};
          if(res.ok){
            localCleanup();
            try{ if(M0 && typeof M0.reload === 'function') Promise.resolve(M0.reload()).then(refreshSearch, refreshSearch); else refreshSearch(); }catch(eR2){ refreshSearch(); }
            return;
          }
          if(res.status === 404 || res.status === 405 || res.error === 'not_deployed'){ toast(t('friendDelUnsupported')); return; }
          if(!res.status || res.error === 'network' || res.error === 'http_0'){ toast(t('friendDelNetwork')); return; }
          toast(t('friendDelFail'));
        }, function(){ toast(t('friendDelNetwork')); });
      });
      return;
    }
    if(act === 'pin'){
      if(!rid) return;
      var pm = jmap(LS_PIN); var on = !pm[rid];
      if(on) pm[rid] = Date.now(); else delete pm[rid];
      jmapSet(LS_PIN, pm); closeSheet(); toast(t(on ? 'pinnedToast' : 'unpinnedToast')); render(); return;
    }
    if(act === 'mute'){ if(rid) doMuteClick(rid); return; }
    if(act === 'leave' && rid){ confirmLeave(rid, false); return; }
    if(act === 'delRoom' && rid){ confirmLeave(rid, true); return; }
  }

  /* ---------- #28 상단 고정 — 목록에서 고정 방을 먼저 보여 준다 ---------- */
  function applyPins(){
    try{
      var st = ch3state(); if(!st || !st.open || st.view !== 'tabs') return;
      var pin = jmap(LS_PIN);
      var boxes = [];
      var main = el('ch3Main'); if(main) boxes.push(main);
      var gls = document.querySelectorAll('#ch3App .ch3-grouplist');
      for(var g = 0; g < gls.length; g++) boxes.push(gls[g]);
      for(var b = 0; b < boxes.length; b++){
        var box = boxes[b];
        var rows = [];
        var kids = box.children || [];
        for(var k = 0; k < kids.length; k++){ if(kids[k].className && String(kids[k].className).split(/\s+/).indexOf('ch3-room') >= 0) rows.push(kids[k]); }
        if(!rows.length) continue;
        if(pin && Object.keys(pin).length){
          var arr = rows.slice();
          arr.sort(function(x, y){
            var rx = x.getAttribute('data-rid') || '', ry = y.getAttribute('data-rid') || '';
            var px = pin[rx] ? 1 : 0, py = pin[ry] ? 1 : 0;
            if(px !== py) return py - px;
            if(px && py) return (pin[ry] || 0) - (pin[rx] || 0);
            return 0;
          });
          for(var i = 0; i < arr.length; i++) box.appendChild(arr[i]);
          rows = arr;
        }
        for(var j = 0; j < rows.length; j++){
          var row = rows[j]; var rid = row.getAttribute('data-rid') || '';
          var nameEl = row.querySelector('.ch3-roomtop b');
          if(nameEl){
            var mark = nameEl.querySelector('.v366pinmark');
            if(pin[rid]){ if(!mark){ mark = document.createElement('span'); mark.className = 'v366pinmark'; mark.textContent = '📌'; mark.setAttribute('aria-hidden', 'true'); nameEl.appendChild(mark); } try{ row.classList.add('v366pinned'); }catch(e1){} }
            else { if(mark && mark.parentNode) mark.parentNode.removeChild(mark); try{ row.classList.remove('v366pinned'); }catch(e2){} }
          }
        }
      }
    }catch(e){}
  }


  /* ---------- #27·#28 롱프레스 감지 ---------- */
  var LP = { timer: 0, node: null, kind: '', id: '', fired: false, x: 0, y: 0, sx: 0, sy: 0, at: 0 };
  function lpTarget(node){
    try{
      if(!node || !node.closest) return null;
      if(!node.closest('#ch3App')) return null;
      if(node.closest('#v366Sheet') || node.closest('.ch3-sheet')) return null;
      var fr = node.closest('.ch3-row[data-act="openProfileCard"]');
      if(fr && fr.getAttribute('data-uid')) return { kind: 'friend', id: fr.getAttribute('data-uid') };
      var rm = node.closest('.ch3-room[data-rid]');
      if(rm && !node.closest('button')) return { kind: 'room', id: rm.getAttribute('data-rid') };
    }catch(e){}
    return null;
  }
  function lpClear(){ if(LP.timer){ try{ clearTimeout(LP.timer); }catch(e){} LP.timer = 0; } LP.node = null; LP.kind = ''; LP.id = ''; }
  function lpFire(){
    var k = LP.kind, id = LP.id;
    lpClear();
    if(!k || !id) return;
    LP.fired = true; LP.at = Date.now();
    try{ if(navigator.vibrate) navigator.vibrate(14); }catch(e){}
    if(k === 'friend') openFriendMenu(id);
    else if(k === 'room') { if(window.jb384Rooms && typeof window.jb384Rooms.openRoomMenu === 'function') window.jb384Rooms.openRoomMenu(id); else openRoomMenu(id); }
  }
  function lpStart(x, y, node){
    lpClear(); LP.fired = false;
    var tg = lpTarget(node); if(!tg) return;
    LP.kind = tg.kind; LP.id = tg.id; LP.sx = x; LP.sy = y; LP.x = x; LP.y = y;
    try{ LP.timer = setTimeout(lpFire, LP_MS); }catch(e){}
  }
  function lpMove(x, y){
    if(!LP.timer) return;
    if(Math.abs(x - LP.sx) > 12 || Math.abs(y - LP.sy) > 12) lpClear();
  }
  function lpEnd(){ if(LP.timer){ lpClear(); } }
  function wireLongPress(){
    if(window.__v366LP) return; window.__v366LP = true;
    try{
      document.addEventListener('touchstart', function(ev){
        try{ if(!ev || !ev.touches || ev.touches.length !== 1) { lpClear(); return; } var t0 = ev.touches[0]; lpStart(t0.clientX, t0.clientY, ev.target); }catch(e){}
      }, true);
      document.addEventListener('touchmove', function(ev){
        try{ if(!ev || !ev.touches || !ev.touches.length) return; var t0 = ev.touches[0]; lpMove(t0.clientX, t0.clientY); }catch(e){}
      }, true);
      document.addEventListener('touchend', function(){ lpEnd(); }, true);
      document.addEventListener('touchcancel', function(){ lpClear(); }, true);
      /* 마우스(데스크톱 브라우저) 롱프레스 */
      document.addEventListener('mousedown', function(ev){ try{ if(ev && ev.button === 0) lpStart(ev.clientX, ev.clientY, ev.target); }catch(e){} }, true);
      document.addEventListener('mousemove', function(ev){ try{ lpMove(ev.clientX, ev.clientY); }catch(e){} }, true);
      document.addEventListener('mouseup', function(){ lpEnd(); }, true);
      /* 롱프레스 직후 따라오는 click(=행 열기)을 막는다 */
      document.addEventListener('click', function(ev){
        try{
          if(LP.fired && (Date.now() - LP.at) < 700){
            LP.fired = false;
            if(ev){ ev.preventDefault(); ev.stopPropagation(); if(ev.stopImmediatePropagation) ev.stopImmediatePropagation(); }
          }
        }catch(e){}
      }, true);
    }catch(e){}
  }

  /* ---------- #34 읽음 상태 시뮬레이션 (mock 전용) ---------- */
  var tickT = 0, SEEN_SEQ = {}, LAST_ADV = 0;
  function tickReads(){
    try{
      var mm = M(); if(!mm || typeof mm.isMock !== 'function' || !mm.isMock()) return;
      var st = ch3state(); if(!st || !st.open || st.view !== 'room' || !st.roomId || !st.room) return;
      var raw = null; try{ raw = JSON.parse(lsGet(LS_MOCK, 'null')); }catch(e){ return; }
      if(!raw || !raw.rooms) return;
      var mr = null; for(var i = 0; i < raw.rooms.length; i++){ var r0 = raw.rooms[i]; if(r0 && r0.roomId === st.roomId){ mr = r0; break; } }
      if(!mr || !mr.members || !mr.prefs) return;
      var all = jmap(LS_READS); var reads = all[st.roomId];
      if(!reads || typeof reads !== 'object'){
        reads = {};
        for(var uid0 in mr.prefs){ if(Object.prototype.hasOwnProperty.call(mr.prefs, uid0)) reads[uid0] = Number(mr.prefs[uid0].lastReadSeq) || 0; }
        all[st.roomId] = reads; jmapSet(LS_READS, all);
      }
      var seq = Number(mr.seq) || 0;
      /* 새 메시지가 오면 잠깐(1.2초)은 안 읽은 숫자를 보여 주고 나서 하나씩 읽는다 */
      if(SEEN_SEQ[st.roomId] !== seq){ SEEN_SEQ[st.roomId] = seq; LAST_ADV = Date.now(); return; }
      if(Date.now() - LAST_ADV < 1200) return;
      var myId = (st.profile && st.profile.userId) || 'me';
      var low = null, lowV = 0;
      for(var k = 0; k < mr.members.length; k++){
        var uid = mr.members[k]; if(uid === myId) continue;
        var rv = (reads[uid] == null) ? 0 : Number(reads[uid]);
        if(rv < seq && (low == null || rv < lowV)){ low = uid; lowV = rv; }
      }
      if(low == null) return;
      reads[low] = Math.min(seq, lowV + 1);
      all[st.roomId] = reads; jmapSet(LS_READS, all);
      LAST_ADV = Date.now();
      render();
    }catch(e){}
  }
  function startTick(){
    if(tickT) return;
    tickT = setInterval(function(){
      try{ if(typeof window.v338PollSkip === 'function' && window.v338PollSkip('v366Clean')) return; }catch(eP){}
      tickReads();
    }, 1500);
  }

  /* ---------- #32 여행자 커뮤니티 상위 메뉴 「자동 예약」 ---------- */
  /* v413 ⚡ 예약 탭 이름은 v381/v392 에서 HoneyWay 로 바뀌었다 — v366 자체 T 는 「자동 예약」이라 600ms 마다 라벨을 되돌려
     childList 변이를 계속 만들고 커뮤니티 모달을 보는 5개 MutationObserver 를 깨웠다 → 메신저의 최신 문자열을 우선한다 */
  function autoReserveLabel(){
    try{ var mm = M(); if(mm && typeof mm.t === 'function'){ var s0 = mm.t('tabAutoReserve'); if(s0 && s0 !== 'tabAutoReserve') return String(s0); } }catch(e0){}
    return t('tabAutoReserve');
  }
  function ensureCommunityAuto(){
    try{
      var grid = el('v276Grid'); if(!grid) return;
      var b = el('v276IcoAutoReserve');
      if(!b){
        b = document.createElement('button'); b.type = 'button'; b.className = 'v276item'; b.id = 'v276IcoAutoReserve';
        b.innerHTML = '<span class="v276ico v276icoAuto" aria-hidden="true"><svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="#111318" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="3.5" y="5" width="17" height="15.5" rx="2.5"/><path d="M3.5 10h17M8 3v4M16 3v4M8.5 14h2M13.5 14h2M8.5 17.2h2"/></svg><span class="v366commPrem">PRO</span></span><span class="v276lab" id="v276LabAuto">' + esc(autoReserveLabel()) + '</span>';
        b.addEventListener('click', function(ev){ try{ if(ev && ev.preventDefault) ev.preventDefault(); ev.stopPropagation(); }catch(e0){} toast(t('autoReserveSoon')); });
        grid.appendChild(b);
      } else {
        var lab = el('v276LabAuto'); var wantAuto = autoReserveLabel(); if(lab && lab.textContent !== wantAuto) lab.textContent = wantAuto;
      }
    }catch(e){}
  }

  /* ---------- #29 푸시 훅 — 전체 알림 OFF · 방 알림 OFF면 배너·소리 차단 ---------- */
  var V370_SEARCH_BTN = false;   /* v369: 헤더 돋보기 버튼 숨김 (v370+ 다른 기능 예정) */
  function installPushHook(){
    try{
      window.jb342OnPushHook = function(data){
        try{
          var st = ch3state(); if(!st) return false;
          if(st.allNotify === false) return false;
          var d = data || {};
          /* v426 166: 내가 보낸 메시지의 푸시 에코는 토스트·알림음·배너를 모두 무시 (같은 계정의 다른 역할 메시지는 role 로 구분해 통과) */
          var myId166 = String((st.profile && st.profile.userId) || '');
          var from166 = String(d.fromUid || d.senderId || d.fromId || d.userId || d.from || '');
          if (myId166 && from166 && from166 === myId166) {
            var curRole166 = '';
            try { var rms166 = document.getElementById('v381RoomModal'); if (rms166 && !rms166.hidden && window.jb381 && jb381.room && typeof jb381.room.state === 'function') curRole166 = String(jb381.room.state().role || ''); } catch (eR166) { }
            if (!d.role || !curRole166 || String(d.role) === curRole166) return false;
          }
          var rid = String(d.roomId || d.rid || d.chatId || '');
          if(rid && st.rooms){
            for(var i = 0; i < st.rooms.length; i++){
              var r = st.rooms[i];
              if(r && r.roomId === rid && (r.muted || r.notify === false || r.state === 'request')) return false;
            }
          }
          /* v369: 워커 FCM 타입 — ch3_message · ch3_friend_request · ch3_friend_accept · ch3_request_accepted (v342 가 ch3_msg/ch3_note/ch3_accept 로 매핑 · 원래 타입은 workerType) */
          var ty = String(d.type || ''), wty = String(d.workerType || '');
          var isAccept = (ty === 'ch3_accept' || wty === 'ch3_friend_accept' || wty === 'ch3_request_accepted');
          var isReq = (ty === 'ch3_note' || wty === 'ch3_friend_request');
          var label = isAccept ? t('pushFriendAccept') : (isReq ? t('pushFriendRequest') : (d.fromName || d.from || 'BeeChat'));
          var body = String(d.body || d.preview || d.title || '');
          /* v379 ②: 포그라운드 상단 드롭다운 배너(v379-beechat-banner.js)가 뜨면 토스트 중복을 막는다 — 알림음·진동은 아래에서 그대로 */
          var bannerShown = false, sameRoom = false, same381 = false;
          try { var rm166 = document.getElementById('v381RoomModal'); if (rm166 && !rm166.hidden && rid && window.jb381 && jb381.room && typeof jb381.room.state === 'function') { var rs166 = jb381.room.state(); if (rs166 && String(rs166.roomId || '') === rid) same381 = true; } } catch (eRm166) { }
          if (!same381) {
            try{ if(window.jb379Banner && typeof window.jb379Banner.onPush === 'function') bannerShown = !!window.jb379Banner.onPush(d); }catch(eBn){}
            try{ if(window.jb379Banner && typeof window.jb379Banner.inSameRoom === 'function') sameRoom = !!window.jb379Banner.inSameRoom(d); }catch(eBn2){}
          } else { sameRoom = true; }
          if(!bannerShown && !sameRoom) toast('BeeChat · ' + label + (body ? ': ' + body : ''));
          try{ var mm = M(); if(mm && typeof mm.notifyIncoming === 'function') mm.notifyIncoming(rid, 'BeeChat', body || label, String(d.msgId || d.messageId || '')); }catch(eN){}
          /* v372 ⚡ FCM ch3_message 수신 → 폴링 주기(1.5초)를 기다리지 않고 즉시 messages?since= 1회 fetch */
          try{ if (ty === 'ch3_msg' || wty === 'ch3_message'){ if (mm && typeof mm.pollNow === 'function'){ setTimeout(function(){ try{ mm.pollNow(); }catch(eP0){} }, 30); } } }catch(eP1){}
          return true;
        }catch(e){ return false; }
      };
    }catch(e){}
  }

  /* ---------- afterRender 훅 ---------- */
  function afterRenderClean(){
    try{ injectHeaderButtons(); }catch(e0){}
    try{ applyPins(); }catch(e1){}
    try{ ensureCommunityAuto(); }catch(e2){}
    try{
      var st = ch3state();
      if(st && st.open && st.view === 'room') startTick();
    }catch(e3){}
  }
  function hookAfterRender(){
    try{
      var j = window.jb347Ch3;
      if(j && typeof j.afterRender === 'function' && !j.afterRender.__v366wrap){
        var orig = j.afterRender;
        var w = function(){ var r = orig.apply(this, arguments); try{ afterRenderClean(); }catch(e){} return r; };
        w.__v366wrap = true;
        j.afterRender = w;
        return true;
      }
    }catch(e){}
    return false;
  }

  function init(){
    try{ injectCss(); }catch(e0){}
    try{ var mm = M(); if(mm && mm.addStrings) mm.addStrings(T); }catch(e1){}
    try{ wireLongPress(); }catch(e2){}
    try{ installPushHook(); }catch(e3){}
    try{ hookAfterRender(); }catch(e4){}
    try{ ensureCommunityAuto(); }catch(e5){}
    try{ setTimeout(function(){ try{ hookAfterRender(); ensureCommunityAuto(); }catch(e){} }, 700); }catch(e6){}
    try{
      setInterval(function(){
        try{ if(typeof window.v338PollSkip === 'function' && window.v338PollSkip('v366Clean')) return; }catch(eP){}
        try{ hookAfterRender(); }catch(e7){}
        try{ ensureCommunityAuto(); }catch(e8){}
        var st = ch3state();
        if(st && st.open){ try{ injectHeaderButtons(); applyPins(); }catch(e9){} }
      }, 600);
    }catch(e10){}
    try{
      document.addEventListener('change', function(ev){
        try{ if(ev && ev.target && ev.target.id === 'uiLangSel'){ setTimeout(function(){ try{ ensureCommunityAuto(); if(ch3state() && ch3state().open) render(); }catch(e){} }, 420); } }catch(e0){}
      }, true);
    }catch(e11){}
  }

  try{
    if(typeof window !== 'undefined'){
      window.jb366UI = {
        version: VERSION, T: T, t: t, addStrings: function(){ try{ var mm = M(); if(mm && mm.addStrings) mm.addStrings(T); }catch(e){} },
        openFriendMenu: openFriendMenu, openRoomMenu: openRoomMenu, roomMenu: openRoomMore, closeSheet: closeSheet,
        openSheet: openSheet, sheetHead: shHead, sheetRow: row,
        isSheetOpen: isSheetOpen, afterRender: afterRenderClean, tickReads: tickReads,
        openQrCard: openQrCard, focusFriendSearch: focusFriendSearch, ensureCommunityAuto: ensureCommunityAuto
      };
    }
  }catch(eW){}
  try{
    if(typeof document === 'undefined'){ /* 단독 검사 */ }
    else if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
  }catch(eI){}
})();
