/* =====================================================================
   v318 🎧 이어폰 모드 · 10초 무음 자동 대기 · 3단 등급 게이트
   v322 🔬 자동모드 활성 시 1줄 BT/오디오 진단 칩(#v322Diag, 탭하면 복사) — Native.getAudioDiag()
   v323 🎧 자동 모드 SCO 완전 차단 — dialogOn + 이어폰 연결이면 Native.setAutoStereoMode(true) (autoStereoNoSco · noSco1/0)
   v325 🎵 모노 전환 + 대기 중 음악 + Speak 큐
      · 스테레오 L/R 패닝·귀 분리 띵·L/R 배지 접음 — 소리는 양쪽 귀 공통(모노)
      · 대기 진입: 멜로디(9%) 먼저 → 차례 언어 대기 안내(멜로디 3.5%) → 멜로디만 계속 루프 (Native.pauseBegin/pauseEnd)
      · Speak 큐: 차례가 바뀌거나 재개할 때 차례 언어로 짧게 (ko 「차례」 · 그 밖 「Turn」) — 양쪽 귀 공통 · 미리 합성한 소리
      · 큐 소리가 끝나기 전에는 dialogStart 가 마이크를 열지 않는다 (window.jb325CueRemain)
   v326 🔇 대기 안내·Speak 큐 무음 수정 (네이티브 MediaPlayer 전환) — JS 훅·문구는 v325 그대로
      · speakCueDiag / pauseGuideDiag 에 played(실제 재생 길이 ms) 를 함께 받아 진단 칩 sp/pg 에 표시
   v327 ⏱️ 자동 대화 + 이어폰(A2DP/유선 · noSco1) TTS→마이크 갭 단축 — 1500ms → 600ms (index.html v327Gap · Native AUTO_EAR_TTS_MIC_GAP_MS)
      · Speak 큐(「차례」/「Turn」 0.44~0.48s)가 끝나는 무렵에 마이크가 바로 열린다 · 스피커 자동 대화 1500ms 유지
      · 진단 칩 끝에 gap=<ms>(네이티브 ttsGap: noSco 600 · 핸즈프리 250 · 스피커 1500) 표시
      · 다른 앱에서 돌아오면 자동 대화 모드는 꺼진 상태 디폴트(onAppResume 자동 재시작 제거 · index.html)
      · ⏸ 대기 소리(멜로디·안내)는 이어폰 연결 시에만 — 스피커에서는 무음(정리만) · 대기 중 화면 중앙 배너(#v327PauseBanner) + 화면 아무 곳 터치 → 재개

   ① 🎧 자동 대화 모드 1개만 (v321: 별도 #v318StereoBtn 버튼 제거 · v325: 모노 — L/R 패닝·배지 없음)
      · 자동모드 + 이어폰(A2DP/유선/BLE) 연결 → 소리는 양쪽 귀 공통(모노)
          - 차례가 바뀌면 차례 언어로 짧은 Speak 큐 (ko 「차례」 · 그 밖 「Turn」 · 미리 합성한 소리)
          - 번역 읽기는 일반 TTS 경로 그대로 (패닝 없음)
          - AudioDeviceCallback(audioRoute 이벤트) + getAudioRoute() 폴링
      · 핸즈프리 모드(차례 구분 없음) → 양쪽 귀 공용 신호음 1회
      · v321 📱 일반 칩 제거 → 이어폰이 연결됐을 때만 #v304EarModeBtn 이 「👖 주머니 모드」 ON/OFF 토글 1개로 보인다
   ② 10초 무음 자동 대기
      · .dlgrow #dialogSwitch 옆 #v316PauseBtn (⏸ 대기 ↔ ▶ 재개)
      · 자동모드/핸즈프리에서 10초 무음이면 자동 대기 진입 + 차례 쪽 귀(핸즈프리는 공용) 안내 음성
      · v321: 이어폰 미연결이면 안내도 「재개 버튼을 누르면 대화가 시작돼요」 로 분기 (pauseGuideNoEar)
      · 이어폰 버튼 1번(MediaSession → window.jb316EarKey) → 즉시 재개 (차례 유지 · flipListen 금지)
   ③ 3단 등급 게이트 (무료 광고 0개 확정)
      · window.jbGetTier() → 'free' | 'pro' | 'premium' (localStorage.jb318_tier 개발/테스트 전환)
        - 기본값: 기존 30일 체험 흐름과 호환 (jbProUnlocked() 이면 'pro', 아니면 'free')
      · free   : 눌러서/누르고 말하기 O · 자동 모드 10회 왕복 맛보기 후 PRO 안내
                 L/R 스테레오 · 핸즈프리 · 항공 지연 · 공항 귀국 · 동행·번개 잠금/안내
      · pro    : 자동 모드 무제한 · L/R 스테레오(1×) · 항공 지연 알림 · 공항 혼잡도 전체(출발+귀국)
                 핸즈프리 · 핸즈프리 이어폰(듀얼 2×) · 땡처리 = 프리미엄 잠금/안내 · 동행·번개 = v348부터 PRO부터 개방
      · premium: 전부 + 핸즈프리 · 핸즈프리 이어폰(듀얼 2×) · 🤝 동행·번개 · 🔥 땡처리 선착순
      · 🎓 AI 튜터: 출시 숨김 유지 (window.JB_TUTOR_ENABLED=false · 코드 보존)
      · 보상형 광고 트리거 없음 (window.JB318_ADS_ENABLED = false)
   ===================================================================== */
(function(){
  'use strict';
  var LANGS = ['ko','en','ja','zh','th','vi','es'];
  var V318_T = {
    stereoBtn:{ko:'🎧 이어폰 (L/R 스테레오)',en:'🎧 Earbud (L/R stereo)',ja:'🎧 イヤホン (L/Rステレオ)',zh:'🎧 耳机 (L/R 立体声)',th:'🎧 หูฟัง (L/R สเตอริโอ)',vi:'🎧 Tai nghe (L/R stereo)',es:'🎧 Auriculares (estéreo L/R)', ru:'🎧 Наушники (левый/правый стерео)'},
    pocketBtn:{ko:'주머니 모드',en:'Pocket mode',ja:'ポケットモード',zh:'口袋模式',th:'โหมดกระเป๋า',vi:'Chế độ túi',es:'Modo bolsillo', ru:'Карманный режим'},
    pocketAria:{ko:'주머니 모드 켜기/끄기 — 이어폰 마이크로 듣기',en:'Pocket mode on/off — listen with the earbud mic',ja:'ポケットモードのオン/オフ — イヤホンマイクで聞く',zh:'口袋模式 开/关 — 用耳机麦克风收听',th:'เปิด/ปิดโหมดกระเป๋า — ฟังด้วยไมค์หูฟัง',vi:'Bật/tắt chế độ túi — nghe bằng mic tai nghe',es:'Modo bolsillo sí/no — escuchar con el micrófono del auricular', ru:'Карманный режим вкл/выкл — слушайте с помощью микрофона в наушнике'},
    diagAria:{ko:'BT 오디오 진단 칩 — 탭하면 복사',en:'BT audio diagnostics — tap to copy',ja:'BTオーディオ診断チップ — タップでコピー',zh:'蓝牙音频诊断条 — 点按复制',th:'แถบวินิจฉัยเสียงบลูทูธ — แตะเพื่อคัดลอก',vi:'Thanh chẩn đoán âm thanh BT — chạm để sao chép',es:'Chip de diagnóstico de audio BT — toca para copiar', ru:'Аудиодиагностика BT — нажмите, чтобы скопировать'},
    diagCopied:{ko:'📋 복사됨',en:'📋 Copied',ja:'📋 コピーしました',zh:'📋 已复制',th:'📋 คัดลอกแล้ว',vi:'📋 Đã sao chép',es:'📋 Copiado', ru:'📋 Скопировано'},
    pauseBtn:{ko:'⏸ 대기',en:'⏸ Pause',ja:'⏸ 待機',zh:'⏸ 暂停',th:'⏸ พัก',vi:'⏸ Tạm dừng',es:'⏸ Pausar', ru:'⏸ Пауза'},
    resumeBtn:{ko:'▶ 재개',en:'▶ Resume',ja:'▶ 再開',zh:'▶ 继续',th:'▶ เล่นต่อ',vi:'▶ Tiếp tục',es:'▶ Reanudar', ru:'▶ Возобновить'},
    pausedToast:{ko:'⏸ 잠시 대기 중 — 이어폰 버튼을 한 번 누르거나 ▶ 재개를 누르세요',en:'⏸ Paused — press your earbud once or tap ▶ Resume',ja:'⏸ 待機中 — イヤホンのボタンを1回押すか ▶ 再開をタップ',zh:'⏸ 已暂停 — 按一下耳机按钮或点 ▶ 继续',th:'⏸ พักอยู่ — กดปุ่มหูฟังหนึ่งครั้งหรือแตะ ▶ เล่นต่อ',vi:'⏸ Đang tạm dừng — nhấn nút tai nghe một lần hoặc chạm ▶ Tiếp tục',es:'⏸ En pausa — pulsa el botón del auricular una vez o toca ▶ Reanudar', ru:'⏸ Приостановлено — нажмите один раз на наушник или коснитесь ▶ Возобновить.'},
    /* v327 ⏸ 대기 중앙 배너(스피커 포함 공통) · 스피커는 대기 소리 없음 */
    pauseBannerTitle:{ko:'잠시 쉬는 중이에요',en:'Taking a short pause',ja:'少し休んでいます',zh:'正在稍作休息',th:'พักสักครู่',vi:'Đang tạm nghỉ một chút',es:'En pausa corta', ru:'Делаем короткую паузу'},
    pauseBannerSub:{ko:'화면을 터치하면 다시 시작해요.',en:'Tap the screen to start again.',ja:'画面をタッチすると再開します。',zh:'轻触屏幕即可重新开始。',th:'แตะหน้าจอเพื่อเริ่มอีกครั้ง',vi:'Chạm vào màn hình để bắt đầu lại.',es:'Toca la pantalla para empezar de nuevo.', ru:'Коснитесь экрана, чтобы начать заново.'},
    pauseToastNoEar:{ko:'⏸ 잠시 쉬는 중이에요 — 화면을 터치하거나 ▶ 재개를 누르면 다시 시작돼요',en:'⏸ Paused — tap the screen or press ▶ Resume to start again',ja:'⏸ 待機中 — 画面をタッチするか ▶ 再開を押すと再開します',zh:'⏸ 已暂停 — 轻触屏幕或点 ▶ 继续即可重新开始',th:'⏸ พักอยู่ — แตะหน้าจอหรือกด ▶ เล่นต่อเพื่อเริ่มอีกครั้ง',vi:'⏸ Đang tạm dừng — chạm màn hình hoặc nhấn ▶ Tiếp tục để bắt đầu lại',es:'⏸ En pausa — toca la pantalla o pulsa ▶ Reanudar para empezar de nuevo', ru:'⏸ Приостановлено — коснитесь экрана или нажмите ▶ Возобновить, чтобы начать заново.'},
    resumedToast:{ko:'▶ 다시 듣는 중',en:'▶ Listening again',ja:'▶ また聞いています',zh:'▶ 重新开始聆听',th:'▶ กำลังฟังอีกครั้ง',vi:'▶ Đang nghe lại',es:'▶ Escuchando de nuevo', ru:'▶ Слушаю еще раз'},
    autoOffToast:{ko:'사용이 없어 자동 종료했어요',en:'Turned off automatically after no use',ja:'使用がないため自動終了しました',zh:'无操作，已自动关闭',th:'ปิดอัตโนมัติเพราะไม่มีการใช้งาน',vi:'Đã tự động tắt do không sử dụng',es:'Se apagó automáticamente por inactividad', ru:'Автоматически выключается после неиспользования'},
    pauseGuide:{
      ko:'대기 중이에요. 이어폰을 한 번 터치하면 다시 시작해요.',
      en:'On standby. Touch your earbud once to start again.',
      ja:'待機中です。イヤホンを1回タッチすると再開します。',
      zh:'正在等待。轻触一下耳机即可重新开始。',
      th:'กำลังรออยู่ แตะหูฟังหนึ่งครั้งเพื่อเริ่มอีกครั้ง',
      vi:'Đang chờ. Chạm tai nghe một lần để bắt đầu lại.',
      es:'En espera. Toca el auricular una vez para empezar de nuevo.', ru:'В режиме ожидания. Коснитесь наушника один раз, чтобы начать заново.'
    },
    pauseGuideNoEar:{
      ko:'대기 중이에요. 재개 버튼을 누르면 다시 시작해요.',
      en:'On standby. Tap the Resume button to start again.',
      ja:'待機中です。再開ボタンを押すと再開します。',
      zh:'正在等待。点击“继续”按钮即可重新开始。',
      th:'กำลังรออยู่ แตะปุ่มเล่นต่อเพื่อเริ่มอีกครั้ง',
      vi:'Đang chờ. Nhấn nút Tiếp tục để bắt đầu lại.',
      es:'En espera. Pulsa el botón Reanudar para empezar de nuevo.', ru:'В режиме ожидания. Нажмите кнопку «Возобновить», чтобы начать заново.'
    },
    proNeed:{ko:'💎 PRO 기능이에요',en:'💎 This is a PRO feature',ja:'💎 PRO機能です',zh:'💎 这是 PRO 功能',th:'💎 ฟีเจอร์ PRO',vi:'💎 Tính năng PRO',es:'💎 Función PRO', ru:'💎 Это PRO-функция'},
    /* v338 🪙 등급 잠금 짧은 토스트 — 여행 비서 · 커뮤니티 잠금 진입 지점에도 동일하게 (v337 카드 잠금과 같은 문구) */
    shortPro:{ko:'PRO 회원만 사용이 가능해요', en:'Only PRO members can use this', ja:'PRO会員のみ利用できます', zh:'仅限 PRO 会员使用', th:'ใช้ได้เฉพาะสมาชิก PRO', vi:'Chỉ thành viên PRO mới dùng được', es:'Solo los miembros PRO pueden usar esto', ru:'Только участники PRO могут использовать это'},
    shortPremium:{ko:'프리미엄 회원만 사용이 가능해요', en:'Only Premium members can use this', ja:'プレミアム会員のみ利用できます', zh:'仅限高级会员使用', th:'ใช้ได้เฉพาะสมาชิกพรีเมียม', vi:'Chỉ thành viên Premium mới dùng được', es:'Solo los miembros Premium pueden usar esto', ru:'Только Премиум-члены могут использовать это'},
    proNeedStereo:{ko:'🎧 이어폰 L/R 스테레오 모드는 PRO 기능이에요',en:'🎧 L/R stereo earbud mode is a PRO feature',ja:'🎧 イヤホン L/RステレオモードはPRO機能です',zh:'🎧 耳机 L/R 立体声模式是 PRO 功能',th:'🎧 โหมดหูฟัง L/R สเตอริโอเป็นฟีเจอร์ PRO',vi:'🎧 Chế độ tai nghe L/R stereo là tính năng PRO',es:'🎧 El modo auriculares estéreo L/R es una función PRO', ru:'🎧 Режим стереонаушников L/R — функция PRO.'},
    proNeedFlight:{ko:'⏰ 항공 지연 알림은 PRO 기능이에요',en:'⏰ Flight delay alerts are a PRO feature',ja:'⏰ フライト遅延通知はPRO機能です',zh:'⏰ 航班延误提醒是 PRO 功能',th:'⏰ การแจ้งเตือนเที่ยวบินล่าช้าเป็นฟีเจอร์ PRO',vi:'⏰ Thông báo chuyến bay trễ là tính năng PRO',es:'⏰ Las alertas de retraso de vuelo son una función PRO', ru:'⏰ Оповещения о задержке рейса – это PRO-функция.'},
    proNeedAirportRet:{ko:'🛬 공항 귀국 모드는 PRO 기능이에요',en:'🛬 Airport return mode is a PRO feature',ja:'🛬 空港・帰国モードはPRO機能です',zh:'🛬 机场回国模式是 PRO 功能',th:'🛬 โหมดสนามบินขากลับเป็นฟีเจอร์ PRO',vi:'🛬 Chế độ sân bay chiều về là tính năng PRO',es:'🛬 El modo regreso de aeropuerto es una función PRO', ru:'🛬 Режим возврата из аэропорта — функция PRO.'},
    premiumNeed:{ko:'👑 프리미엄 기능이에요',en:'👑 This is a PREMIUM feature',ja:'👑 プレミアム機能です',zh:'👑 这是高级功能',th:'👑 ฟีเจอร์พรีเมียม',vi:'👑 Tính năng PREMIUM',es:'👑 Función PREMIUM', ru:'👑 Это ПРЕМИУМ-функция'},
    premiumNeedHandsfree:{ko:'👑 핸즈프리 모드는 프리미엄 기능이에요',en:'👑 Hands-free mode is a PREMIUM feature',ja:'👑 ハンズフリーモードはプレミアム機能です',zh:'👑 免提模式是高级功能',th:'👑 โหมดแฮนด์ฟรีเป็นฟีเจอร์พรีเมียม',vi:'👑 Chế độ rảnh tay là tính năng PREMIUM',es:'👑 El modo manos libres es una función PREMIUM', ru:'👑 Режим громкой связи — ПРЕМИУМ-функция.'},
    premiumNeedEarDual:{ko:'👑 핸즈프리 이어폰 모드(듀얼 2×)는 프리미엄 기능이에요',en:'👑 Hands-free earbud mode (dual 2×) is a PREMIUM feature',ja:'👑 ハンズフリーイヤホンモード(デュアル2×)はプレミアム機能です',zh:'👑 免提耳机模式（双路 2×）是高级功能',th:'👑 โหมดหูฟังแฮนด์ฟรี (ดูอัล 2×) เป็นฟีเจอร์พรีเมียม',vi:'👑 Chế độ tai nghe rảnh tay (kép 2×) là tính năng PREMIUM',es:'👑 El modo auriculares manos libres (doble 2×) es una función PREMIUM', ru:'👑 Режим наушников громкой связи (двойной 2×) — это ПРЕМИУМ-функция.'},
    freeEarTurnsEnd:{ko:'핸즈프리 무료 체험 20회를 다 썼어요 · 프리미엄에서 계속 써 보세요',en:'You used all 20 free hands-free turns · continue with PREMIUM',ja:'ハンズフリーの無料体験20回を使い切りました · プレミアムで続けましょう',zh:'免提免费体验 20 次已用完 · 用高级版继续',th:'ใช้สิทธิ์ทดลองโหมดแฮนด์ฟรี 20 ครั้งครบแล้ว · ใช้ต่อด้วยพรีเมียม',vi:'Đã dùng hết 20 lượt rảnh tay miễn phí · tiếp tục với PREMIUM',es:'Agotaste las 20 pruebas gratis de manos libres · continúa con PREMIUM', ru:'Вы использовали все 20 бесплатных поворотов без помощи рук · продолжить с ПРЕМИУМ'},
    freeEarTurnsLeft:{ko:'핸즈프리 무료 체험 {n}회 남았어요',en:'{n} free hands-free turns left',ja:'ハンズフリー無料体験 残り {n}回',zh:'免提免费体验还剩 {n} 次',th:'เหลือสิทธิ์ทดลองแฮนด์ฟรี {n} ครั้ง',vi:'Còn {n} lượt rảnh tay miễn phí',es:'Quedan {n} turnos gratis de manos libres', ru:'{n} свободный поворот налево без помощи рук'},
    proNeedOffline:{ko:'📥 오프라인 팩은 PRO 기능이에요 · 무료에서는 온라인 눌러서/누르고 말하기를 쓰세요',en:'📥 Offline packs are a PRO feature · free uses online tap/hold-to-talk',ja:'📥 オフラインパックはPRO機能です · 無料ではオンラインのタップ/押して話すを使います',zh:'📥 离线包是 PRO 功能 · 免费版请使用在线点按/按住说话',th:'📥 แพ็กออฟไลน์เป็นฟีเจอร์ PRO · รุ่นฟรีใช้การแตะ/กดค้างพูดออนไลน์',vi:'📥 Gói ngoại tuyến là tính năng PRO · bản miễn phí dùng chạm/giữ để nói trực tuyến',es:'📥 Los paquetes offline son una función PRO · la versión gratis usa tocar/mantener para hablar en línea', ru:'📥 Офлайн-пакеты — это функция PRO · бесплатное использование онлайн-нажатия/удержания для разговора.'},
    proNeedMeet:{ko:'👑 동행·번개 실시간 채팅은 PRO 기능이에요',en:'👑 Meetup live chat is a PRO feature',ja:'👑 同行・掲示板のリアルタイムチャットはPRO機能です',zh:'👑 结伴·拼玩实时聊天是 PRO 功能',th:'👑 แชทกิจกรรมพบปะเป็นฟีเจอร์ PRO',vi:'👑 Chat đồng hành·kết bạn là tính năng PRO',es:'👑 El chat de quedadas·encuentros es una función PRO', ru:'👑 Онлайн-чат Meetup – это PRO-функция.'},
    premiumNeedDeals:{ko:'👑 땡처리 선착순은 프리미엄 기능이에요',en:'👑 Last-minute deals are a PREMIUM feature',ja:'👑 直前セールはプレミアム機能です',zh:'👑 限时特价是高级功能',th:'👑 ดีลนาทีสุดท้ายเป็นฟีเจอร์พรีเมียม',vi:'👑 Deal chớp nhoáng là tính năng PREMIUM',es:'👑 Las ofertas de última hora son una función PREMIUM', ru:'👑 Горящие предложения – это ПРЕМИУМ-функция.'},
    freeTurnsEnd:{ko:'무료 10회 맛보기를 다 썼어요 · PRO에서 자동 대화를 계속 써 보세요',en:'You used all 10 free auto-mode turns · continue with PRO',ja:'無料の自動モード10回体験を使い切りました · PROで続けましょう',zh:'免费自动模式 10 次体验已用完 · 用 PRO 继续',th:'ใช้สิทธิ์ทดลองโหมดอัตโนมัติ 10 ครั้งครบแล้ว · ใช้ต่อด้วย PRO',vi:'Đã dùng hết 10 lượt chế độ tự động miễn phí · tiếp tục với PRO',es:'Agotaste las 10 pruebas gratis del modo automático · continúa con PRO', ru:'Вы использовали все 10 бесплатных ходов в автоматическом режиме · продолжить с PRO.'},
    freeTurnsLeft:{ko:'무료 맛보기 {n}회 남았어요',en:'{n} free auto-mode turns left',ja:'無料体験 残り {n}回',zh:'免费体验还剩 {n} 次',th:'เหลือสิทธิ์ทดลองฟรี {n} ครั้ง',vi:'Còn {n} lượt dùng thử miễn phí',es:'Quedan {n} turnos gratuitos', ru:'{n} свободный автоматический режим поворачивает налево'},
    earbudNeeded:{ko:'🎧 이어폰을 연결해 주세요',en:'🎧 Connect your earbuds first',ja:'🎧 イヤホンを接続してください',zh:'🎧 请先连接耳机',th:'🎧 กรุณาเชื่อมหูฟังก่อน',vi:'🎧 Hãy kết nối tai nghe trước',es:'🎧 Conecta primero los auriculares', ru:'🎧 Сначала подключите наушники'},
    stereoOn:{ko:'🎧 이어폰 모드 (L/R 스테레오) 켰어요',en:'🎧 Earbud L/R stereo mode on',ja:'🎧 イヤホン L/Rステレオモードをオン',zh:'🎧 已开启耳机 L/R 立体声模式',th:'🎧 เปิดโหมดหูฟัง L/R สเตอริโอแล้ว',vi:'🎧 Đã bật chế độ tai nghe L/R stereo',es:'🎧 Modo auriculares estéreo L/R activado', ru:'🎧 Стереорежим наушников L/R включен'},
    stereoOff:{ko:'🎧 이어폰 모드 (L/R 스테레오) 껐어요',en:'🎧 Earbud L/R stereo mode off',ja:'🎧 イヤホン L/Rステレオモードをオフ',zh:'🎧 已关闭耳机 L/R 立体声模式',th:'🎧 ปิดโหมดหูฟัง L/R สเตอริโอแล้ว',vi:'🎧 Đã tắt chế độ tai nghe L/R stereo',es:'🎧 Modo auriculares estéreo L/R desactivado', ru:'🎧 Стереорежим наушников L/R выключен'},
    prevTurn:{ko:'지난 턴',en:'Last turn',ja:'前のターン',zh:'上一轮',th:'รอบก่อน',vi:'Lượt trước',es:'Turno anterior', ru:'Последний поворот'},
    needMode:{ko:'먼저 자동 모드나 핸즈프리 모드를 켜 주세요',en:'Turn on Auto mode or Hands-free mode first',ja:'先に自動モードかハンズフリーモードをオンにしてください',zh:'请先开启自动模式或免提模式',th:'กรุณาเปิดโหมดอัตโนมัติหรือโหมดแฮนด์ฟรีก่อน',vi:'Hãy bật chế độ tự động hoặc rảnh tay trước',es:'Activa primero el modo automático o manos libres', ru:'Сначала включите автоматический режим или режим громкой связи.'},
    proLocked:{ko:'⏰ Pro 무료 체험이 끝났어요 · 아래 요금제에서 Pro를 계속 써 보세요',en:'⏰ Your free Pro trial has ended · continue with Pro below',ja:'⏰ Pro無料体験が終わりました · 下の料金プランから続けましょう',zh:'⏰ Pro 免费体验已结束 · 请在下方方案中继续使用',th:'⏰ สิทธิ์ทดลอง Pro ฟรีหมดแล้ว · ใช้ Pro ต่อได้จากแพ็กเกจด้านล่าง',vi:'⏰ Hết thời gian dùng thử Pro miễn phí · tiếp tục với Pro bên dưới',es:'⏰ Tu prueba gratis de Pro terminó · continúa con Pro abajo', ru:'⏰ Срок действия бесплатной пробной версии версии Pro истек · продолжите использовать версию Pro ниже.'}
  };

  var LS_TIER = 'jb318_tier';
  var LS_FREE_TURNS = 'jb318_free_auto_turns';
  var LS_FREE_EAR_TURNS = 'jb318_free_ear_turns';
  var LS_PRO_EAR_TURNS = 'jb318_pro_ear_turns';   /* v332: PRO 핸즈프리 20회 체험 카운터를 free 와 따로 센다 */
  var LS_STEREO = 'jb318_stereo_on';
  var FREE_AUTO_MAX = 10;
  var FREE_EAR_MAX = 20;
  var PAUSE_SILENCE_MS = 6000;              /* v379: 10초 → 6초 (번역 TTS 종료 뒤 무음 대기) */
  var OWNER_PAUSE_SILENCE_MS = 60000;       /* v433: 오너 모드 핸즈프리(번역기) — 무음 1분이면 대기 모드 진입 (v423 5분 300000 → 1분 60000 · 일반 사용자는 6초 그대로) */
  var STANDBY_MELODY_MS = 150000;           /* v433: 대기 멜로디 길이 2분 30초 — 멜로디가 끝나면 번역기(핸즈프리) 자동 완전 OFF */
  var AUTO_OFF_AFTER_PAUSE_MS = 30000;      /* v379: 대기(paused) 진입 뒤 30초 무사용 → 핸즈프리/이어폰 완전 OFF */
  var pausedSince = 0;
  var speakingAt = 0;
  /* v336 🎙 음성 레벨(micLevelDb)·speechStart 로 마지막 활동을 즉시 갱신 — 말 도중 대기 모드 방지
     v341 🔇 micLevelDb(주변 소음)는 lastVoiceAt 만 갱신한다 — 10초 대기 시계(lastActivityAt)는 실제 말(speechStart·srPartial·srFinal·탭)만 되돌린다
          · 최근 음성 보류는 최대 VOICE_HOLD_MAX_MS(3초)까지만 인정 — TV·차·선풍기 소리가 계속 들어와도 10~13초 안에 반드시 대기 진입 */
  var VOICE_HOLD_MS = 1500;
  var VOICE_HOLD_MAX_MS = 3000;
  var VOICE_DB_EAR = -50, VOICE_DB_AUTO = -42;
  var SPEAKING_MAX_MS = 15000;   /* v379: speaking 플래그 고착 방어 상한 */
  var lastVoiceAt = 0;
  var earGateUntil = 0;

  var paused = false;
  var stereoOn = false;
  var lastActivityAt = 0;
  var voiceHoldUntil = 0;   /* v341: 마지막 실제 활동 + VOICE_HOLD_MAX_MS — 소리 크기 보류의 상한 */
  var prevDialogOn = false;
  var prevEarOn = false;
  var lastPaintedSig = '';
  var freeEndShown = false;
  var lastMediaSessionOn = false;
  var lastAutoStereo = false;   /* v323 🎧 자동 모드 SCO 차단(autoStereoNoSco) 마지막 상태 */
  var testNow = 0;
  var routeOverride = false;
  var routeInfo = { route:'SPEAKER', a2dp:false, wired:false, ble:false, sco:false, bt:false };
  /* v322 🔬 BT/오디오 진단 칩 상태 — 마지막 cueDiag · stereoDiag · silencePause→안내 지연 ms */
  var diagSt = { cue:null, stereo:null, cueCalls:0, pauseAt:0, pauseJs:-1, lastText:'', flashAt:0,
    sp:{ lang:'', dur:0, lat:-1 }, pg:{ lang:'', ear:0, leadMs:-1, dur:0 },
    /* v326 🔎 마지막으로 문장이 확정된 이유(어느 경로가 끊었는지) — cut=why lang ms n */
    cut:{ w:'', lang:'', ms:-1, n:0 } };
  /* v325 🎤 Speak 큐·안내 소리가 끝나는 시각 — 그 전에는 마이크를 열지 않는다 (에코 방지) */
  var cueUntil = 0;
  var preloadDone = false;

  /* 광고 0개 확정 — 보상형 광고 트리거 비활성 */
  try{ if(typeof window !== 'undefined') window.JB318_ADS_ENABLED = false; }catch(eAd){}
  /* v348 🤝 동행·번개 — 지금은 전원 무료 오픈(PRO 마크 표시). JB_CHAT_OPEN_BETA=false 로 바꾸면 추후 유료 전환 시 PRO부터 개방(무료만 잠금) */
  try{ if(typeof window !== 'undefined' && window.JB_CHAT_OPEN_BETA === undefined) window.JB_CHAT_OPEN_BETA = true; }catch(eCh){}
  /* 🎓 AI 튜터 출시 숨김 유지 (코드 보존 · window.JB_TUTOR_ENABLED === true 일 때만 열림) */
  try{ if(typeof window !== 'undefined' && window.JB_TUTOR_ENABLED === undefined) window.JB_TUTOR_ENABLED = true; }catch(eTu2){}   /* v379: 아이콘 항상 표시 — 실행은 v379-tutor 가 접근 규칙으로 막는다 */

  /* ---------- helpers ---------- */
  function lsGet(k){ try{ return window.localStorage.getItem(k); }catch(e){ return null; } }
  function lsSet(k, v){ try{ window.localStorage.setItem(k, v); }catch(e){} }
  function nowMs(){ return testNow > 0 ? testNow : Date.now(); }
  function el(id){ try{ return (typeof document !== 'undefined' && document && document.getElementById) ? document.getElementById(id) : null; }catch(e){ return null; } }
  function hooks(){ try{ return (typeof window !== 'undefined' && window.jb318) ? window.jb318 : null; }catch(e){ return null; } }
  function base(code){ return String(code == null ? '' : code).toLowerCase().split(/[-_]/)[0]; }
  function langNow(){
    var l = 'ko';
    try{ l = String(lsGet('ui_lang_v1') || 'ko'); }catch(e){}
    if(l === 'zh-TW' || l === 'zh-CN' || l === 'zh_CN') l = 'zh';
    if(LANGS.indexOf(l) < 0) l = 'en';
    return l;
  }
  function t(k, vars){
    var e = V318_T[k];
    var s = '';
    if(typeof e === 'string') s = e;
    else if(e){
      var lg = langNow();
      s = e[lg] || e.ko || e.en || '';
    }
    if(vars){
      for(var v in vars){ if(Object.prototype.hasOwnProperty.call(vars, v)) s = s.split('{' + v + '}').join(String(vars[v])); }
    }
    return s;
  }
  function toast(msg){
    try{ var h = hooks(); if(h && typeof h.toast === 'function'){ h.toast(msg); return true; } }catch(e){}
    try{ if(typeof window.toast === 'function'){ window.toast(msg); return true; } }catch(e1){}
    try{ if(typeof window.v215Toast === 'function'){ window.v215Toast(msg); return true; } }catch(e2){}
    try{ if(typeof window.v234Toast === 'function'){ window.v234Toast(msg); return true; } }catch(e3){}
    return false;
  }
  function st(){
    try{ var h = hooks(); if(h && typeof h.st === 'function'){ var s = h.st(); if(s) return s; } }catch(e){}
    return { dialogOn:false, earOn:false, listenLang:'ko', pair:['ko','en'], sl:'ko', tl:'en', speaking:false };
  }

  /* ---------- 3단 등급 ---------- */
  function jbGetTier(){
    /* v338 🧪 숨은 테스트 전환 — 운영자 모드(premium · 모든 기능 허용) / 무료 유저 모드(free · 실제 무료 화면) · 없으면 일반 정책 */
    try{ if(typeof window !== 'undefined' && typeof window.v338TierOverride === 'function'){ var __ov = String(window.v338TierOverride() || ''); if(__ov === 'free' || __ov === 'pro' || __ov === 'premium') return __ov; } }catch(eOv338){}
    var dev = String(lsGet(LS_TIER) || '').toLowerCase();
    if(dev === 'free' || dev === 'pro' || dev === 'premium') return dev;
    /* 기본값: 기존 30일 체험 흐름과 호환 — 체험 중이면 PRO 등급, 아니면 무료 */
    try{ var h = hooks(); if(h && typeof h.proUnlocked === 'function' && h.proUnlocked()) return 'pro'; }catch(e){}
    return 'free';
  }
  function jbSetTier(v){
    v = String(v || '').toLowerCase();
    if(v !== 'free' && v !== 'pro' && v !== 'premium') return jbGetTier();
    lsSet(LS_TIER, v);
    freeEndShown = false;
    paintAll();
    return v;
  }
  function freeTurns(){
    var n = parseInt(lsGet(LS_FREE_TURNS) || '0', 10);
    return (isFinite(n) && n > 0) ? n : 0;
  }
  function freeBump(){ var n = freeTurns() + 1; lsSet(LS_FREE_TURNS, String(n)); return n; }
  function freeReset(){ lsSet(LS_FREE_TURNS, '0'); freeEndShown = false; return 0; }
  function earTurnsKey(){ return jbGetTier() === 'pro' ? LS_PRO_EAR_TURNS : LS_FREE_EAR_TURNS; }   /* v332: free·pro 등급별 카운터 분리 */
  function earTurns(){
    var n = parseInt(lsGet(earTurnsKey()) || '0', 10);
    return (isFinite(n) && n > 0) ? n : 0;
  }
  function earBump(){ var k = earTurnsKey(); var n = earTurns() + 1; lsSet(k, String(n)); return n; }
  function earReset(){ lsSet(earTurnsKey(), '0'); return 0; }

  function showProModal(){
    try{ var h = hooks(); if(h && typeof h.proModal === 'function') return !!h.proModal(); }catch(e){}
    return false;
  }
  function guidePro(kind){
    /* v338 🪙 짧은 토스트 하나 — 「PRO 회원만 사용이 가능해요」 (비서·커뮤니티 잠금도 같은 문구 · 7개 국어)
       · 요금제 창(#proModal)은 띄우지 않는다 (v337 카드 잠금과 동일한 느낌 — 알림이 떴다 사라지게) */
    var key = 'proNeed';
    if(kind === 'stereo') key = 'proNeedStereo';
    else if(kind === 'flightAlert') key = 'proNeedFlight';
    else if(kind === 'airportRet') key = 'proNeedAirportRet';
    else if(kind === 'autoTurns') key = 'freeTurnsEnd';
    else if(kind === 'offline') key = 'proNeedOffline';
    toast(t('shortPro'));
    return false;
  }
  function guidePremium(kind){
    /* v338 🪙 짧은 토스트 하나 — 「프리미엄 회원만 사용이 가능해요」 (비서·커뮤니티 잠금도 같은 문구 · 7개 국어) */
    var key = 'premiumNeed';
    if(kind === 'handsfree') key = 'premiumNeedHandsfree';
    else if(kind === 'handsfreeDual') key = 'premiumNeedEarDual';
    else if(kind === 'meet') key = 'proNeedMeet';
    else if(kind === 'deals') key = 'premiumNeedDeals';
    else if(kind === 'earTurns') key = 'freeEarTurnsEnd';
    toast(t(kind === 'meet' ? 'shortPro' : 'shortPremium'));
    return false;
  }

  /* v338: 테스트 오버라이드 원본값(운영자=premium · 무료=free · 그밖 '' ) */
  function jbGetTierOverride(){ try{ if(typeof window !== 'undefined' && typeof window.v338TierOverride === 'function') return String(window.v338TierOverride() || ''); }catch(e0){} return ''; }
  /* ★ index.html jbRequirePro() 첫 줄 훅 — 3단 등급 게이트 */
  function jb318TierCheck(feature){
    /* v338 🛠 운영자 모드 — 모든 기능·권한 허용 (기존 30일 체험 게이트까지 전부 우회) */
    try{ if(typeof jbGetTierOverride === 'function' && jbGetTierOverride() === 'premium') return true; }catch(eOp338){}
    if(feature === 'dialog'){
      var tier = jbGetTier();
      /* 핸즈프리 시작(v221EarStart) 안에서 불린 경우 — 핸즈프리 게이트를 따른다 */
      if(nowMs() < earGateUntil){
        /* v379: PRO=연간 36시간 · 프리미엄=연간 60시간 (시간 한도는 v379-quota 가 관리) — 무료만 20회 맛보기 */
        if(tier === 'premium' || tier === 'pro') return true;
        if(tier === 'free') return earTurns() < FREE_EAR_MAX;
        return false;
      }
      /* 자동 모드: free 는 10회 왕복 맛보기까지, pro/premium 은 무제한 (안내는 버튼 클릭 가로채기에서) */
      if(tier === 'free') return freeTurns() < FREE_AUTO_MAX;
      return true;
    }
    if(feature === 'airport'){
      /* 🛫 공항 출발 모드: 무료 체험 개방 — 🛬 귀국 모드는 v210RetModeBtn 클릭 가로채기에서 PRO 안내 */
      return true;
    }
    /* 그 밖의 기존 30일 체험 게이트(taxi·stay·entry·lasttrain·indoor·vault) — 기존 동작 유지 */
    var unlocked = false;
    try{ var h = hooks(); if(h && typeof h.proUnlocked === 'function') unlocked = !!h.proUnlocked(); }catch(e){}
    if(unlocked) return true;
    showProModal();
    toast(t('proLocked'));
    return false;
  }
  function jb318FlightAllowed(){ return jbGetTier() !== 'free'; }
  /* 📥 오프라인 팩 — pro 이상만 허용 */
  function jb318OfflineAllowed(){ return jbGetTier() !== 'free'; }
  /* v348 🤝 동행·번개 실시간 채팅 — JB_CHAT_OPEN_BETA === true 이면 전원 무료 오픈(마크는 👑 PRO), false 면 유료 전환 정책대로 PRO·프리미엄부터 개방(무료만 잠금) */
  function chatMeetOpen(){ try{ return window.JB_CHAT_OPEN_BETA === true; }catch(e){ return false; } }
  function chatMeetAllowed(){ return chatMeetOpen() ? true : (jbGetTier() !== 'free'); }

  /* ---------- 오디오 경로 / 이어폰 연결 ---------- */
  function setRoute(route, opts){
    opts = opts || {};
    var r = String(route || 'SPEAKER').toUpperCase();
    routeInfo = {
      route: r,
      a2dp: (opts.a2dp != null) ? !!opts.a2dp : (r === 'A2DP'),
      wired: (opts.wired != null) ? !!opts.wired : (r === 'WIRED'),
      ble: (opts.ble != null) ? !!opts.ble : (r === 'BLE'),
      sco: (opts.sco != null) ? !!opts.sco : (r === 'SCO'),
      bt: (opts.bt != null) ? !!opts.bt : (r === 'A2DP' || r === 'SCO' || r === 'BLE')
    };
    return routeInfo;
  }
  function parseRoute(raw){
    try{
      var o = (typeof raw === 'string') ? JSON.parse(raw) : raw;
      if(o && o.route){ setRoute(o.route, o); return true; }
    }catch(e){}
    return false;
  }
  function queryRoute(){
    if(routeOverride) return routeInfo;
    try{
      var A = (typeof window !== 'undefined') ? window.AndroidNative : null;
      if(A && typeof A.getAudioRoute === 'function'){ if(parseRoute(A.getAudioRoute())) return routeInfo; }
      if(A && typeof A.isBluetoothHeadphoneOn === 'function' && A.isBluetoothHeadphoneOn()){ setRoute('A2DP', { bt:true }); return routeInfo; }
    }catch(e){}
    return routeInfo;
  }
  function earbudConnected(){
    var r = routeInfo.route;
    /* v320: route==='SCO' 도 이어폰 연결로 인정 (v325: 모노 — 귀 분리 판정 없음) */
    return !!(r === 'A2DP' || r === 'WIRED' || r === 'BLE' || r === 'SCO' || routeInfo.a2dp || routeInfo.wired || routeInfo.ble);
  }

  /* ---------- v325 🎤 Speak 큐 (차례 안내 · 양쪽 귀 공통 모노) — 짧게: 한국어 '차례' · 그 밖 'Turn' ---------- */
  var V325_SPEAK = { ko:'차례', en:'Turn' };
  function speakCueLang(langCode){ return base(langCode) === 'ko' ? 'ko' : 'en'; }
  function speakCueText(langCode){
    return V325_SPEAK[speakCueLang(langCode)] || V325_SPEAK.en;
  }
  /* Speak 큐가 남은 시간(ms) — index.html dialogStart 가 이 시간만큼 마이크 열기를 미룬다 */
  /* v328: playSpeakCue 가 실제 재생을 시작한 직후 보내는 speakCueDiag(durMs) 로 cueUntil 을 다시 맞춘다
     (ui.post 지연으로 실제 재생이 늦게 시작됐을 때 마이크가 큐보다 먼저 열리지 않게). 도착 전 짧은 유예 cuePending */
  var cuePending = 0;
  function cueRemain(){
    var r = cueUntil - Date.now();
    if(r <= 0 && cuePending && Date.now() < cuePending) r = 60;
    return r > 0 ? Math.round(r) : 0;
  }
  function stopCueGate(){ cueUntil = 0; cuePending = 0; }
  /* v325: 차례 언어로 짧은 Speak 큐를 양쪽 귀에 재생. 미리 합성한 소리(Native.playSpeakCue) → 즉시(0.1~0.2초) 재생 */
  function speakCue(langCode){
    /* v338 🔇 폰 스피커(이어폰 미연결)에서는 「차례」/「Turn」 큐를 재생하지 않는다 — 스피커 소리를 마이크가 되들어
       무한 핑퐁하던 문제 차단 (이어폰 연결 시에만 정상 재생) */
    try{ queryRoute(); }catch(eQ338){}
    if(!earbudConnected()){ cueUntil = 0; cuePending = 0; return false; }
    var lc = speakCueLang(langCode);
    var A = (typeof window !== 'undefined') ? window.AndroidNative : null;
    if(A && typeof A.playSpeakCue === 'function'){
      var ms = 0;
      try{ ms = Number(A.playSpeakCue(lc)) || 0; }catch(e){ ms = 0; }
      if(ms > 0){
        cueUntil = Date.now() + ms;   /* v332: +250 여유 제거 — 큐 재생과 동시에 마이크를 연다 (대기 텀 0ms) */
        cuePending = Date.now() + 1500;   /* v328: speakCueDiag(재생 시작 시각·durMs) 를 기다리는 유예 */
        return true;
      }
    }
    /* 옛 APK·웹 폴백 — TTS 로 짧게 (양쪽 귀 공통) */
    cuePending = 0;
    try{
      var h = hooks();
      if(h && typeof h.speakText === 'function'){
        cueUntil = Date.now() + 900;
        h.speakText(speakCueText(lc), lc, function(){ setRealActivity(nowMs()); }, { replay: true });
        return true;
      }
    }catch(e2){}
    return false;
  }

  /* ---------- v325 소리: 대기 안내 (양쪽 귀 공통 모노 · L/R 패닝 없음) ---------- */
  function guideTextFor(langCode){
    var c = String(langCode == null ? '' : langCode);
    var cLow = c.toLowerCase();
    /* v321: 이어폰이 연결되지 않았으면 「재개 버튼을 누르면 다시 시작해요」 로 안내 */
    var table = earbudConnected() ? V318_T.pauseGuide : V318_T.pauseGuideNoEar;
    if(table[cLow]) return table[cLow];
    var b = base(c);
    if(table[b]) return table[b];
    return table.en;
  }
  /* 옛 APK·웹 폴백 — 미리 합성한 소리가 없을 때만 TTS 로 안내 */
  function commonGuide(langCode){
    try{
      var h = hooks();
      var lg = langCode || langNow();
      if(h && typeof h.speakText === 'function'){
        h.speakText(guideTextFor(lg), lg, function(){ setRealActivity(nowMs()); });
        return true;
      }
    }catch(e){}
    return false;
  }
  /* v325 🎵 대기 진입 — 멜로디(9%) 먼저 → 차례 언어 안내(멜로디 3.5%) → 멜로디 루프 (Native.pauseBegin) */
  function pauseAudioStart(langCode){
    var A = (typeof window !== 'undefined') ? window.AndroidNative : null;
    if(A && typeof A.pauseBegin === 'function'){
      var ok = false;
      try{ ok = !!A.pauseBegin(base(langCode) || langNow(), earbudConnected()); }catch(e){ ok = false; }
      if(ok) return true;
    }
    return commonGuide(langCode);
  }
  function pauseAudioStop(){
    var A = (typeof window !== 'undefined') ? window.AndroidNative : null;
    if(A && typeof A.pauseEnd === 'function'){ try{ A.pauseEnd(); }catch(e){} }
    try{ webMelodyStop423(); }catch(eW){}   /* v423 130: 웹 대기 멜로디 정지 */
    stopCueGate();
  }
  function stopVoiceClipOnly(){
    var A = (typeof window !== 'undefined') ? window.AndroidNative : null;
    if(A && typeof A.stopVoiceClip === 'function'){ try{ A.stopVoiceClip(); }catch(e2){} }
  }
  function stopAudioAll(){
    pauseAudioStop();
    stopVoiceClipOnly();
  }
  function preloadAudio(){
    if(preloadDone) return;
    preloadDone = true;
    var A = (typeof window !== 'undefined') ? window.AndroidNative : null;
    if(A && typeof A.preloadVoiceClips === 'function'){ try{ A.preloadVoiceClips(); }catch(e){} }
  }

  /* ---------- v325 L/R 배지 없음 (모노) — 예전 배지 접두어가 남아 있으면 떼어 낸다 ---------- */
  var BADGE_RE = /^(L|R) · /;
  function badgeEligible(){ return false; }
  function paintBadges(force){
    try{
      var srcL = el('srcLabel'), tgtL = el('tgtLabel'), inT = el('inTurnLang');
      if(srcL && BADGE_RE.test(String(srcL.textContent || ''))) srcL.textContent = String(srcL.textContent).replace(BADGE_RE, '');
      if(tgtL && BADGE_RE.test(String(tgtL.textContent || ''))) tgtL.textContent = String(tgtL.textContent).replace(BADGE_RE, '');
      if(inT){ var s0 = String(inT.textContent || ''); if(/^🎤 (L|R) · /.test(s0)) inT.textContent = s0.replace(/^🎤 (L|R) · /, '🎤 '); }
      lastPaintedSig = 'off';
      return false;
    }catch(e){ return false; }
  }

  /* ---------- 10초 무음 자동 대기 ---------- */
  function activeMode(){ var s = st(); return !!(s.dialogOn || s.earOn); }
  function jb318Paused(){ return !!paused; }
  /* v341: 실제 활동(탭·발화·조각·마무리) — 대기 시계와 소리 보류 상한을 함께 되돌린다 */
  function setRealActivity(t){ lastActivityAt = t; voiceHoldUntil = t + VOICE_HOLD_MAX_MS; return t; }
  function touchActivity(){ return setRealActivity(nowMs()) || true; }
  /* v336 🎙 실제 말소리 레벨 — 임계치 이상이면 '말하는 중'으로 보고 lastVoiceAt 만 갱신 (v341: lastActivityAt 은 건드리지 않는다) */
  function noteVoiceLevel(db){
    var v = Number(db);
    if(!isFinite(v)) return false;
    var s = st();
    var th = s.earOn ? VOICE_DB_EAR : VOICE_DB_AUTO;
    if(v < th) return false;
    lastVoiceAt = nowMs();
    return true;
  }
  function recentVoice(){ return (lastVoiceAt > 0 && (nowMs() - lastVoiceAt) < VOICE_HOLD_MS); }
  /* v341: 소리 크기만으로는 대기 시계를 VOICE_HOLD_MAX_MS 이상 미룰 수 없다 — 실제 말(speechStart·조각·마무리)만 상한을 되돌린다 */
  function voiceHoldAllowed(){ return nowMs() <= voiceHoldUntil; }

  function stopListeningNow(s){
    try{
      var h = hooks();
      if(h){
        if(typeof h.stopRecog === 'function') h.stopRecog();
        if(typeof h.v221EarStopTimers === 'function') h.v221EarStopTimers();
        if(typeof h.v221EarStopRecog === 'function') h.v221EarStopRecog();
      }
    }catch(e){}
    try{ var A = window.AndroidNative; if(A && typeof A.cancelListening === 'function') A.cancelListening(); }catch(e0){}
  }

  /* v423 129·130번 → v433: 오너 모드 핸즈프리 1분 무음 대기 · 대기 멜로디(음성 제외 · 스피커 포함) · 멜로디 2분 30초 뒤 자동 완전 OFF */
  function ownerModeOn423(){
    try{ if(window.jb410OwnerMode && typeof window.jb410OwnerMode.isOn === 'function') return !!window.jb410OwnerMode.isOn(); }catch(e0){}
    try{ return localStorage.getItem('jb410_owner_mode_on') === '1'; }catch(e1){}
    return false;
  }
  function ownerHandsfreeOn423(){
    try{ var s = st(); if(!s.earOn) return false; }catch(e0){ return false; }
    return ownerModeOn423();
  }
  function ownerPauseLimitMs423(){
    var ms = OWNER_PAUSE_SILENCE_MS;
    try{
      var r = NaN;
      if(typeof window.jb423OwnerTicketRemainMs === 'function') r = Number(window.jb423OwnerTicketRemainMs());
      else { var raw = localStorage.getItem('jb423_owner_hf_remain_ms'); if(raw != null && raw !== '') r = Number(raw); }
      if(isFinite(r) && r > 0 && r < ms) ms = Math.max(10000, Math.round(r));
    }catch(e1){}
    return ms;
  }
  function pauseSilenceMs423(){
    try{ var s = st(); if(s.earOn && ownerModeOn423()) return ownerPauseLimitMs423(); }catch(e0){}
    return PAUSE_SILENCE_MS;
  }
  function ownerStandbyNow423(){ return ownerHandsfreeOn423() && paused; }
  /* 오너 모드 대기 멜로디 — 음성 안내 없이 기존 잔잔한 대기 멜로디만, 이어폰 미연결(스피커)에서도 재생 */
  var webMelody423 = { ctx:null, tmr:0 };
  function webMelodyStop423(){
    try{ if(webMelody423.tmr){ clearInterval(webMelody423.tmr); webMelody423.tmr = 0; } }catch(e0){}
    try{ if(webMelody423.ctx && webMelody423.ctx.close){ webMelody423.ctx.close(); } }catch(e1){}
    webMelody423.ctx = null;
  }
  function webMelodyStart423(){
    try{
      if(webMelody423.tmr) return true;
      var AC = window.AudioContext || window.webkitAudioContext; if(!AC) return false;
      var ctx = new AC(); webMelody423.ctx = ctx;
      if(ctx.state === 'suspended' && ctx.resume){ try{ ctx.resume(); }catch(eS){} }
      function chimeOnce(){
        try{
          var t0 = ctx.currentTime + 0.02;
          function tone(f, st, dur){
            var o = ctx.createOscillator(), g = ctx.createGain(); o.type = 'sine';
            try{ o.frequency.setValueAtTime(f, t0 + st); }catch(eF){ o.frequency.value = f; }
            try{ g.gain.setValueAtTime(0.0001, t0 + st); g.gain.linearRampToValueAtTime(0.035, t0 + st + 0.04); g.gain.exponentialRampToValueAtTime(0.0001, t0 + st + dur); }catch(eG){ g.gain.value = 0.03; }
            o.connect(g); g.connect(ctx.destination); o.start(t0 + st); o.stop(t0 + st + dur + 0.05);
          }
          tone(523.25, 0, 1.15); tone(659.25, 0.55, 1.25); tone(783.99, 1.1, 1.5);
        }catch(eC){}
      }
      chimeOnce();
      webMelody423.tmr = setInterval(chimeOnce, 4200);
      return true;
    }catch(e){ return false; }
  }
  function pauseAudioStartOwner423(langCode){
    var A = (typeof window !== 'undefined') ? window.AndroidNative : null;
    var mode = '';
    if(A && typeof A.pauseMelodyOnly === 'function'){
      try{ if(A.pauseMelodyOnly()) mode = 'native_melody'; }catch(e0){}
    }
    if(!mode){
      if(A && typeof A.pauseBegin === 'function'){
        /* 구 APK 호환 — pauseMelodyOnly 가 없으면 pauseBegin 으로 멜로디 재생 (스피커 포함) */
        try{ if(A.pauseBegin(base(langCode) || langNow(), earbudConnected())) mode = 'native_pause_begin'; }catch(e1){}
      }
    }
    if(!mode){ if(webMelodyStart423()) mode = 'web_melody'; }
    try{ window.__v423StandbyAudioLog = window.__v423StandbyAudioLog || []; window.__v423StandbyAudioLog.push({ mode: mode || 'none', voice:false, ear: earbudConnected() ? 1 : 0, at: Date.now() }); }catch(e2){}
    return !!mode;
  }

  function enterPause(manual, reason){
    if(paused) return false;
    var s = st();
    if(!(s.dialogOn || s.earOn)) return false;
    paused = true;
    pausedSince = nowMs();
    setRealActivity(nowMs());
    stopListeningNow(s);
    /* v322 🔬 silencePause 수신 → 대기 안내 호출까지의 JS 지연 ms */
    if(diagSt.pauseAt > 0){ diagSt.pauseJs = Math.max(0, nowMs() - diagSt.pauseAt); diagSt.pauseAt = 0; }
    paintButtons(s);
    paintDiag();
    /* v327 🔇 대기 소리(멜로디·안내)는 이어폰 연결 시에만 — 스피커(이어폰 없음)에서는 아무 소리도 내지 않는다 (정리만) */
    try{ queryRoute(); }catch(eQ327){}
    var earNow = earbudConnected();
    var ownerHf = false; try{ ownerHf = !!(s.earOn && ownerModeOn423()); }catch(eOH){}
    if(ownerHf){
      /* v423 130번 — 오너 모드: 음성 안내 없이 잔잔한 대기 멜로디만 · 이어폰/스피커 관계없이 재생 */
      pauseAudioStartOwner423(s.listenLang || langNow());
    } else if(earNow){
      /* v325 🎵 대기 중 음악 + 대기 안내 — 양쪽 귀 공통(모노) · 차례(다음에 말할 사람) 언어로 안내 */
      if(s.earOn){
        pauseAudioStart(langNow());
      } else if(s.dialogOn){
        pauseAudioStart(s.listenLang || langNow());
      }
    } else {
      stopAudioAll();   /* v327 🔇 스피커 대기 — 멜로디·안내 없음 (pauseEnd·voice clip 정리만) */
    }
    toast(earNow ? t('pausedToast') : t('pauseToastNoEar'));
    try{ if(typeof window !== 'undefined') window.dispatchEvent(new CustomEvent('jb318:pause', { detail:{ manual:!!manual, reason:String(reason || '') } })); }catch(eEv){}
    return true;
  }

  function resume(){
    if(!paused) return false;
    var s = st();
    paused = false;
    pausedSince = 0;
    if(!(s.dialogOn || s.earOn)){ stopAudioAll(); paintButtons(s); return false; }   /* v336: 모드가 꺼졌어도 멜로디·안내 즉시 정지 */
    setRealActivity(nowMs());
    pauseAudioStop();   /* v325 🎵 재개하면 멜로디·안내 즉시 멈춤 */
    stopVoiceClipOnly();   /* v336 🎤 대기 안내 멘트 즉시 정지 — 새 Speak 큐는 아래 speakCue */
    if(s.dialogOn) speakCue(s.listenLang);   /* v325 🎤 재개 — 차례 유지 + Speak 큐 (양쪽 귀 공통) */
    try{
      var h = hooks();
      if(h){
        if(s.earOn && typeof h.earBusyOff === 'function'){ try{ h.earBusyOff(); }catch(eBO){} }   /* v336 핸즈프리 — TTS 정지로 남은 busy 해제 */
        if(s.dialogOn && typeof h.dialogStart === 'function') h.dialogStart(false);   /* 차례(listenLang) 유지 — flipListen 금지 */
        else if(s.earOn && typeof h.v221EarKick === 'function') h.v221EarKick(0);
      }
    }catch(e){}
    paintButtons(s);
    toast(t('resumedToast'));
    try{ if(typeof window !== 'undefined') window.dispatchEvent(new CustomEvent('jb318:resume', { detail:{} })); }catch(eEv){}
    return true;
  }

  /* v379 ④: 대기 상태에서 30초 무사용 — 핸즈프리/이어폰(자동 대화 포함)을 완전히 끈다 */
  function autoOffIdle(){
    try{
      var s = st();
      if(!s.dialogOn && !s.earOn){ paused = false; pausedSince = 0; return false; }
      var h = hooks();
      if(s.earOn && h && typeof h.v221EarStop === 'function'){ try{ h.v221EarStop(); }catch(e0){} }
      if(s.dialogOn && h && typeof h.stopDialog === 'function'){ try{ h.stopDialog(); }catch(e1){} }
      paused = false; pausedSince = 0;
      stopAudioAll();
      try{ paintButtons(st()); }catch(e2){}
      try{ if(el('v327PauseBanner')) el('v327PauseBanner').classList.remove('on'); }catch(e3){}
      toast(t('autoOffToast'));
      try{ if(typeof window !== 'undefined') window.dispatchEvent(new CustomEvent('jb379:autooff', { detail:{} })); }catch(e4){}
      return true;
    }catch(e){ return false; }
  }

  /* ---------- 이어폰 버튼 1번 (MediaSession → MainActivity → JS) ---------- */
  function jb316EarKey(keyCode){
    if(paused) return resume();
    var s = st();
    if(s.dialogOn){
      /* v338 🎧 대화 중(재개 직후 포함) 이어폰 버튼 = 반드시 상대방 차례 전환.
         switchTurnNow 가 다른 가드에 막히거나 차례가 그대로면 직접 flipListen 으로 넘긴다 */
      var before = String((st() || {}).listenLang || '');
      var called = false;
      try{ var h = hooks(); if(h && typeof h.switchTurnNow === 'function'){ h.switchTurnNow(); called = true; } }catch(e){}
      var after = String((st() || {}).listenLang || '');
      if(!called || after === before){
        try{ var h2 = hooks(); if(h2 && typeof h2.flipListen === 'function') h2.flipListen(); }catch(e2){}
        try{ var h3 = hooks(); if(h3 && typeof h3.stopRecog === 'function') h3.stopRecog(); }catch(e3){}
        try{ var h4 = hooks(); if(h4 && typeof h4.dialogStart === 'function') h4.dialogStart(true); }catch(e4){}
      }
      return true;
    }
    if(typeof window !== 'undefined' && typeof window.jb222EarphoneSwapTurn === 'function'){
      try{ return !!window.jb222EarphoneSwapTurn(keyCode); }catch(e1){}
    }
    return false;
  }

  /* v320: 방금 끝난 턴의 카드(detectTag)가 새로 듣는 방향과 다르면 '지난 턴 · ' 접두어로 구분해 혼동을 막는다 */
  function markPrevTurn(tagEl, nextLang, pair){
    try{
      if(!tagEl) return false;
      var tag = String(tagEl.textContent || '').trim();
      if(!tag || tag.indexOf('→') < 0) return false;
      var pref = t('prevTurn') + ' · ';
      if(tag.indexOf(pref) === 0) return true;
      var p = pair || st().pair || ['ko', 'en'];
      var next = base(nextLang || p[0]);
      var other = (next === base(p[0])) ? p[1] : p[0];
      var h = hooks();
      var dirs = [];
      try{ if(h && typeof h.langLabel === 'function') dirs.push(h.langLabel(next) + ' → ' + h.langLabel(other)); }catch(e1){}
      try{ if(h && typeof h.langInfo === 'function') dirs.push(h.langInfo(next).name + ' → ' + h.langInfo(other).name); }catch(e2){}
      for(var i = 0; i < dirs.length; i++){ if(dirs[i] && tag === dirs[i]) return false; }
      tagEl.textContent = pref + tag;
      return true;
    }catch(e){ return false; }
  }

  /* ---------- 차례 넘어감 훅 (index.html flipListen 끝) ---------- */
  function jb318OnFlip(nextLang){
    var s = st();
    if(!s.dialogOn) return false;
    if(jbGetTier() === 'free'){
      var n = freeBump();
      if(n < FREE_AUTO_MAX){
        try{ toast(t('freeTurnsLeft', { n: FREE_AUTO_MAX - n })); }catch(eFT){}
      }
    }
    setRealActivity(nowMs());
    /* v320: 지난 턴 라벨 구분 — 이어폰 여부와 상관없이 자동모드 차례 전환에서 항상 */
    try{ markPrevTurn(el('detectTag'), nextLang, s.pair); }catch(ePT){}
    /* v325 🎤 차례가 바뀌면 그 차례 언어로 Speak 큐 — 양쪽 귀 공통(모노) · 차례 쪽 귀 띵 없음 */
    speakCue(nextLang);
    return true;
  }

  /* ---------- MediaSession (자동모드일 때만 · 핸즈프리는 FGS 세션 유지) ---------- */
  function syncMediaSession(s){
    var want = !!(s.dialogOn && !s.earOn && earbudConnected());
    if(want === lastMediaSessionOn) return;
    lastMediaSessionOn = want;
    try{ var A = window.AndroidNative; if(A && typeof A.setAutoMediaSession === 'function') A.setAutoMediaSession(want); }catch(e){}
  }

  /* ---------- v323 🎧 자동 모드 SCO 완전 차단 — dialogOn + 이어폰 연결일 때만 Native.setAutoStereoMode(true) ----------
     · true 로 바뀔 때 btKeep(false) 를 먼저 보장해 autoStereoNoSco 와 함께 SCO/HFP 통화 라우팅이 남지 않게 한다
     · !dialogOn 이거나 이어폰이 없으면 false 로 내린다 (핸즈프리 주머니 모드는 그대로) */
  function syncAutoStereo(s){
    var want = !!(s && s.dialogOn && earbudConnected());
    if(want === lastAutoStereo) return want;
    lastAutoStereo = want;
    try{
      var A = (typeof window !== 'undefined') ? window.AndroidNative : null;
      if(A && typeof A.setAutoStereoMode === 'function'){
        if(want){ try{ if(typeof A.setBluetoothKeep === 'function') A.setBluetoothKeep(false); }catch(e0){} }
        A.setAutoStereoMode(want);
      }
    }catch(e){}
    return want;
  }

  /* ---------- 버튼 주입 · 페인트 ---------- */
  function injectCss(){
    try{
      if(el('v318Css')) return;
      var stEl = document.createElement('style');
      stEl.id = 'v318Css';
      stEl.textContent =
        /* v321: 별도 🎧 이어폰 (L/R 스테레오) 버튼 제거 — 자동 대화 모드 1개만 · ⏸ 대기 버튼만 옆에 유지
           📐 360/390px 한 줄에 [자동 대화 · ⇄ 국기 · ⏸ 대기] 정렬: 활성(dialogBtn.on)일 때 글씨·여백 압축 */
        '.dlgrow #dialogBtn.on{padding:10px 6px;font-size:12px;line-height:1.25}' +
        '.dlgrow #v316PauseBtn{flex:0 0 auto;min-width:66px;padding:0 8px;border-radius:14px;font-size:12px;font-weight:800}' +
        '.dlgrow #v316PauseBtn.on{background:var(--accent);color:#fff;border-color:var(--accent)}' +
        /* v365 (#20): 동행·번개 PRO 배지 — 글자 밑으로 튀어나오지 않게 아이콘(원) 오른쪽 위 모서리 안쪽으로 통일 (👑 이모지 제거) */
        '#v318MeetPremMark.v318premmark{position:absolute;top:5px;right:calc(50% - 39px);margin-left:0;padding:1px 5px;border-radius:999px;background:linear-gradient(135deg,#3B82F6,#2563EB);border:0;color:#fff;font-size:9px;font-weight:900;line-height:1.3;letter-spacing:.2px;vertical-align:middle;white-space:nowrap;pointer-events:none;box-shadow:0 2px 5px rgba(37,99,235,.35);z-index:2}' +
        '@media (max-width:380px){#v318MeetPremMark.v318premmark{top:4px;right:calc(50% - 33px)}}' +
        '.v318premmark{display:inline-block;margin-left:4px;padding:1px 5px;border-radius:999px;background:var(--soft);border:1px solid var(--accent);color:var(--accent-ink);font-size:9.5px;font-weight:900;line-height:1.35;vertical-align:middle;white-space:nowrap}' +
        /* v320 🎨 핸즈프리 캡슐 — 노란 PREMIUM 테두리가 오른쪽 토글 직전에서 끊겨 보이지 않게 두 버튼을 한 테두리로 잇는다 */
        '#v222ModeRow #v221EarBtn{border-right:0 !important}' +
        '#v222ModeRow #v304EarModeBtn{border-radius:0 12px 12px 0 !important;border:1.5px solid #e7c877 !important;border-left:0 !important;box-sizing:border-box !important;background:linear-gradient(135deg,#17161c 0%,#2c2416 52%,#14131a 100%) !important;color:#f7e3a3 !important}' +
        '#v222ModeRow #v221EarBtn.on + #v304EarModeBtn:not(.pocket){border-color:#e5e7eb !important;background:linear-gradient(135deg,#9aa5b1 0%,#6b7684 48%,#4b5563 100%) !important;color:#fff !important}' +
        '#v222ModeRow #v304EarModeBtn.pocket{border-color:#f59e0b !important;background:var(--soft) !important;color:var(--accent-ink) !important}' +
        /* v321 👖 주머니 모드 토글 — 이어폰 연결 때만 1개 표시 · 미연결이면 숨기고 핸즈프리 버튼은 혼자 둥근 원래 테두리 */
        '#v222ModeRow #v304EarModeBtn.v321hide{display:none !important}' +
        '#v222ModeRow.v321noPocket #v221EarBtn{border-right:1.5px solid #e7c877 !important;border-radius:12px !important}' +
        '#v222ModeRow.v321noPocket #v221EarBtn.on{border-right-color:#ffe08a !important}' +
        '#v222ModeRow #v304EarModeLab{font-size:13px !important}' +
        /* v321 📐 이어폰 연결 때만 나타나는 「👖 주머니 모드」 토글 — 360px 한 줄에 깔끔히 다 들어오게 압축 */
        '#v222ModeRow.v321hasPocket{gap:3px !important}' +
        '#v222ModeRow.v321hasPocket #autoReadBtn{flex:0 0 38px !important;font-size:17px !important}' +
        '#v222ModeRow.v321hasPocket #v221EarSetBtn{flex:0 0 30px !important;font-size:14px !important}' +
        '#v222ModeRow.v321hasPocket #v221EarBtn{padding:6px 2px !important;font-size:11px !important;gap:2px !important;letter-spacing:-.4px !important}' +
        '#v222ModeRow.v321hasPocket #v221EarBtn::after{margin-left:1px !important;padding:0 2px !important;font-size:6px !important}' +
        '#v222ModeRow.v321hasPocket #v221EarBtn .v256EarSw{width:22px !important;height:13px !important}' +
        '#v222ModeRow.v321hasPocket #v221EarBtn.on .v256EarSw > i{left:11px !important}' +
        '#v222ModeRow.v321hasPocket #v221EarBtn.on{letter-spacing:-.6px !important;font-size:10.5px !important}' +
        '#v222ModeRow.v321hasPocket #v221EarBtn.on .v256EarLive{margin-left:2px !important;padding:1px 3px 1px 2px !important;font-size:8px !important;gap:1px !important}' +
        '#v222ModeRow.v321hasPocket #v221EarBtn.on .v263EarSquig{width:10px !important;margin-left:0 !important}' +
        '#v222ModeRow.v321hasPocket #v304EarModeBtn{margin-left:-8px !important;padding:5px 4px !important;gap:2px !important;min-width:0 !important}' +
        '#v222ModeRow.v321hasPocket #v304EarModeLab{font-size:10px !important}' +
        '#v222ModeRow.v321hasPocket #v304EarLight{width:8px !important;height:8px !important}' +
        /* v329 👖 주머니 모드 2줄 캡슐 버튼 — 초록 점·바지 아이콘 없이 위 「주머니 모드」 + 아래 ON/OFF(색 구분) */
        '#v222ModeRow #v304EarLight{display:none !important}' +
        '#v222ModeRow #v304EarModeBtn.v329pk2{flex-direction:column !important;justify-content:center !important;align-items:center !important;gap:0 !important;min-width:64px !important;padding:3px 8px !important;border-radius:999px !important;line-height:1.15 !important;border:1.5px solid var(--line) !important;background:var(--card) !important;color:var(--ink) !important}' +
        '#v222ModeRow #v304EarModeBtn.v329pk2.pocket{border-color:#f59e0b !important;background:var(--soft) !important;color:var(--accent-ink) !important}' +
        '#v222ModeRow #v304EarModeBtn.v329pk2 #v304EarModeLab{display:block !important;font-size:11px !important;font-weight:900 !important;letter-spacing:-.2px !important;max-width:76px !important;white-space:nowrap !important;overflow:hidden !important;text-overflow:ellipsis !important}' +
        '#v222ModeRow #v304EarModeBtn.v329pk2 .v329pkState{display:block !important;font-size:9px !important;font-weight:900 !important;letter-spacing:.4px !important;line-height:1.1 !important}' +
        '#v222ModeRow #v304EarModeBtn.v329pk2 .v329pkState.on{color:#15803d !important}' +
        '#v222ModeRow #v304EarModeBtn.v329pk2 .v329pkState.off{color:#9ca3af !important}' +
        'html[data-theme="dark"] #v222ModeRow #v304EarModeBtn.v329pk2 .v329pkState.on{color:#4ade80 !important}' +
        'html[data-theme="dark"] #v222ModeRow #v304EarModeBtn.v329pk2 .v329pkState.off{color:#9ca3af !important}' +
        '#v222ModeRow.v321hasPocket #v304EarModeBtn.v329pk2{padding:3px 7px !important;margin-left:-6px !important}' +
        '#v222ModeRow.v321hasPocket #v304EarModeBtn.v329pk2 #v304EarModeLab{font-size:10.5px !important}' +
        /* v320 📐 '방금 한 말' 첫 줄이 하단 ∨ 탭·바에 가리지 않게 작은 여백과 스크롤 여유 확보 */
        '#recentWrap{padding-top:8px;padding-bottom:10px;scroll-margin-bottom:calc(var(--jb-barh,60px) + var(--jb-sab,0px) + 20px)}' +
        'html{scroll-padding-bottom:calc(var(--jb-barh,60px) + var(--jb-sab,0px) + 20px)}' +
        'body .pad{height:calc(var(--jb-barh,60px) + var(--jb-sab,0px) + 20px)}' +
        /* v322 🔬 자동모드 활성 시 화면 아래 1줄 진단 칩 — 탭하면 클립보드 복사 */
        '#v322Diag{position:fixed;left:6px;right:6px;bottom:calc(var(--jb-barh,60px) + var(--jb-sab,0px) + 4px);z-index:99999;display:none;padding:3px 8px;border-radius:8px;background:rgba(17,24,39,.86);color:#f9fafb;font:9.5px/1.35 ui-monospace,Menlo,Consolas,monospace;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;pointer-events:auto;-webkit-user-select:text;user-select:text;box-shadow:0 1px 6px rgba(0,0,0,.35)}' +
        /* v328 ⏸ 대기 중앙 알림 배너 — 유리처럼 투명한 다크(0.55 + blur 18px) · 아이콘·제목·안내 세로 중앙 정렬 · 제목 한 줄 */
        '#v327PauseBanner{position:fixed;left:50%;top:50%;transform:translate(-50%,-50%);z-index:100000;display:none;flex-direction:column;align-items:center;gap:12px;text-align:center;width:min(92vw,460px);max-width:92vw;box-sizing:border-box;padding:24px 20px 22px;border-radius:32px;background:rgba(18,18,22,0.74);color:#fff;border:1px solid rgba(255,255,255,0.18);box-shadow:0 18px 60px rgba(0,0,0,.42),inset 0 1px 0 rgba(255,255,255,.12);-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px);cursor:pointer;font-family:inherit}' +
        '#v327PauseBanner.on{display:flex}' +
        '#v327PauseBanner .v327pbIco{flex:0 0 auto;width:56px;height:56px;border-radius:50%;background:rgba(255,255,255,.16);border:1px solid rgba(255,255,255,.22);display:flex;align-items:center;justify-content:center;font-size:24px;line-height:1}' +
        '#v327PauseBanner .v327pbTx{min-width:0;width:100%;display:flex;flex-direction:column;align-items:center;gap:6px;text-align:center}' +
        '#v327PauseBanner .v327pbTtl{font-size:20px;font-weight:900;line-height:1.25;letter-spacing:-.3px;white-space:normal;word-break:keep-all;overflow-wrap:anywhere;max-width:100%}' +
        '#v327PauseBanner.v328pbShort .v327pbTtl{white-space:nowrap}' +
        '#v327PauseBanner .v327pbSub{font-size:14px;font-weight:700;line-height:1.35;opacity:.9;white-space:normal;word-break:keep-all;overflow-wrap:anywhere;max-width:100%}' +
        '#v327PauseBanner.v328pbShort .v327pbSub{white-space:nowrap}' +
        /* v379: 대기 배너 뒤 전체 화면 차단 백드롭 — 대기 중에는 아래 버튼이 절대 눌리지 않는다 */
        '#v379PauseBackdrop{position:fixed;inset:0;z-index:99999;display:none;background:transparent;touch-action:none}' +
        '#v379PauseBackdrop.on{display:block}';

      (document.head || document.body).appendChild(stEl);
    }catch(e){}
  }
  function onStereoClick(){
    if(jbGetTier() === 'free'){ guidePro('stereo'); return false; }
    if(!earbudConnected()){ toast(t('earbudNeeded')); return false; }
    var s = st();
    if(s.earOn){ try{ var h0 = hooks(); if(h0 && typeof h0.v221EarStop === 'function') h0.v221EarStop(); }catch(e0){} s = st(); }
    if(stereoOn && s.dialogOn){
      stereoOn = false;
      lsSet(LS_STEREO, '0');
      try{ var h1 = hooks(); if(h1 && typeof h1.stopDialog === 'function') h1.stopDialog(); }catch(e1){}
      paintButtons(st());
      toast(t('stereoOff'));
      return true;
    }
    if(!s.dialogOn){
      stereoOn = true;
      lsSet(LS_STEREO, '1');
      var db = el('dialogBtn');
      if(db && typeof db.click === 'function'){ try{ db.click(); }catch(e2){} }
      else { try{ var h2 = hooks(); if(h2 && typeof h2.dialogStart === 'function') h2.dialogStart(false); }catch(e3){} }
    } else {
      stereoOn = true;
      lsSet(LS_STEREO, '1');
    }
    paintButtons(st());
    toast(t('stereoOn'));
    return true;
  }
  function onPauseClick(){
    if(paused){ return resume(); }
    if(!activeMode()){ toast(t('needMode')); return false; }
    return enterPause(true, 'button');
  }
  function ensureButtons(){
    try{
      injectCss();
      /* v348 🤝 동행·번개 — 👑 PRO 마크 표시 (지금은 JB_CHAT_OPEN_BETA 로 전원 무료 오픈) */
      try{
        var meetBtn = el('v276IcoMeet');
        if(meetBtn && !el('v318MeetPremMark')){
          var mk = document.createElement('span');
          mk.id = 'v318MeetPremMark';
          mk.className = 'v318premmark';
          mk.textContent = 'PRO';   /* v365 (#20): 작은 👑 이모지 제거 · 배지는 아이콘 오른쪽 위 모서리 안쪽으로 */
          meetBtn.appendChild(mk);
        }
      }catch(eMk){}
      var dialogBtn = el('dialogBtn');
      /* v321: 별도 이어폰 버튼(#v318StereoBtn) 제거 — 자동 대화 모드 버튼 1개만 둔다.
         v325: 모노 — 차례가 바뀌면 jb318OnFlip 이 Speak 큐(차례/Turn)를 양쪽 귀에 재생한다. */
      var ds = el('dialogSwitch');
      if(ds && ds.parentNode && !el('v316PauseBtn')){
        var pb = document.createElement('button');
        pb.type = 'button';
        pb.id = 'v316PauseBtn';
        pb.className = 'dlgswitch v316pause';
        pb.hidden = true;
        pb.textContent = t('pauseBtn');
        pb.setAttribute('aria-pressed', 'false');
        pb.addEventListener('click', function(ev){ try{ if(ev && ev.preventDefault) ev.preventDefault(); }catch(e){} onPauseClick(); });
        ds.parentNode.insertBefore(pb, ds.nextSibling);
      }
    }catch(e){}
  }
  /* ---------- v321 👖 주머니 모드 토글 — 이어폰 연결 때만 1개 표시 (미연결이면 숨김) ---------- */
  function pocketOnNow(){
    try{ if(typeof window !== 'undefined' && window.jb239 && typeof window.jb239.btMicOn === 'function') return !!window.jb239.btMicOn(); }catch(e){}
    try{ if(typeof window !== 'undefined' && window.jb297 && typeof window.jb297.earModeNow === 'function') return window.jb297.earModeNow() === 'pocket'; }catch(e2){}
    return false;
  }
  function paintPocketToggle(){
    try{
      var btn = el('v304EarModeBtn'), lab = el('v304EarModeLab'), row = el('v222ModeRow');
      if(!btn) return false;
      var conn = earbudConnected();
      try{
        if(btn.classList){
          if(conn && btn.classList.contains('v321hide')) btn.classList.remove('v321hide');
          else if(!conn && !btn.classList.contains('v321hide')) btn.classList.add('v321hide');
        }
      }catch(e0){}
      try{ if(btn.style) btn.style.display = conn ? '' : 'none'; }catch(e1){}
      try{
        if(row && row.classList){
          if(conn && row.classList.contains('v321noPocket')) row.classList.remove('v321noPocket');
          else if(!conn && !row.classList.contains('v321noPocket')) row.classList.add('v321noPocket');
          if(conn && !row.classList.contains('v321hasPocket')) row.classList.add('v321hasPocket');
          else if(!conn && row.classList.contains('v321hasPocket')) row.classList.remove('v321hasPocket');
        }
      }catch(e2){}
      if(conn){
        /* v321: 라벨은 항상 「주머니 모드」 하나 — v329: 2줄 캡슐(아래 ON/OFF 색 구분) */
        var pt = t('pocketBtn');
        if(lab && lab.textContent !== pt) lab.textContent = pt;
        try{ if(btn.classList) btn.classList.add('v329pk2'); }catch(ePk0){}
        var pkSt2 = el('v329PocketState');
        if(!pkSt2 && btn.appendChild){
          pkSt2 = document.createElement('span'); pkSt2.id = 'v329PocketState'; pkSt2.className = 'v329pkState'; pkSt2.setAttribute('aria-hidden', 'true');
          btn.appendChild(pkSt2);
        }
        var onPk = pocketOnNow();
        if(pkSt2){ var pkTxt = onPk ? 'ON' : 'OFF'; if(pkSt2.textContent !== pkTxt) pkSt2.textContent = pkTxt; try{ pkSt2.className = 'v329pkState ' + (onPk ? 'on' : 'off'); }catch(ePk1){} }
        var aria = t('pocketAria');
        if(btn.getAttribute && btn.getAttribute('aria-label') !== aria){
          try{ btn.setAttribute('aria-label', aria); btn.title = aria; }catch(e3){}
        }
        var on = pocketOnNow();
        var ar = on ? 'true' : 'false';
        if(btn.getAttribute && btn.getAttribute('aria-pressed') !== ar){
          try{ btn.setAttribute('aria-pressed', ar); }catch(e4){}
        }
      }
      return conn;
    }catch(e){ return false; }
  }
  /* index.html v297PaintEarMode 이 라벨을 「📱 일반」/「👖 주머니」로 덮어쓰지 않게 뒤에서 다시 그린다 */
  function wrapEarModePaint(){
    try{
      if(typeof window === 'undefined') return;
      var orig = window.v297PaintEarMode;
      if(typeof orig === 'function' && !orig.__jb321Wrapped){
        var w = function(){ var r = orig.apply(this, arguments); try{ paintPocketToggle(); }catch(e){} return r; };
        w.__jb321Wrapped = true;
        window.v297PaintEarMode = w;
      }
    }catch(e){}
  }
  /* ---------- v327 ⏸ 대기 중앙 배너 + 화면 아무 곳 터치 → 재개 ---------- */
  /* v328 다른 앱에 갔다가 돌아오면(그사이 자동 대화가 꺼져 있음) 같은 배너로 다시 시작을 안내 — 터치하면 자동 대화 켜기 */
  var pauseDocBound = false;
  var appReturn = false;        /* v328: 다른 앱 복귀 배너 표시 중 */
  var lastActiveSeen = false;   /* tick() 이 보는 최근 활성 상태 */
  var appHiddenHadAuto = false; /* 앱이 숨어질 때 자동/핸즈프리 모드가 켜져 있었나 */
  function activeModeOn(){ try{ var s = st(); return !!(s.dialogOn || s.earOn); }catch(e){ return false; } }
  function showAppReturnBanner(){
    if(paused || activeModeOn()) return false;
    appReturn = true;
    paintButtons(st());
    return true;
  }
  function hideAppReturnBanner(){ appReturn = false; try{ paintPauseBanner(); }catch(e){} }
  function startFromAppReturn(){
    if(!appReturn) return false;
    appReturn = false;
    stopAudioAll();   /* v336 대기 멜로디·안내 즉시 정지 */
    var b = el('dialogBtn');
    if(b && b.click) { try{ b.click(); }catch(e0){} }
    try{ paintButtons(st()); }catch(e1){}
    return true;
  }
  function pauseDocClick(ev){
    if(pauseBannerBlocked()) return;   /* v343: 사용설명서·설정 등 모달이 열려 있으면 대기 배너가 없으므로 터치 재개도 하지 않는다 */
    /* v346 P2-2: 모달 안의 닫기 버튼을 누르면 modal.hidden=true 직후 같은 클릭이 버블링돼 appReturn 자동 대화가 켜지던 버그 — 모달 내부 클릭은 제외 */
    try{ if(ev && ev.target && ev.target.closest && ev.target.closest('#v271TrManual,#v271AsstManual,#v265First,#setModal,#proModal,#v228ProModal,#helpModal,#noticeModal,#v234DrawerModal,#ch3App,#v276CommModal,#v285FoodModal,#v288CourseShareModal,#v238PreTripModal,#v265DiaryModal,#v346WorldModal,#v306MeetModal,#v283Lightbox,#v215Tool') ) return; }catch(eM346){}
    if(appReturn && !paused){ startFromAppReturn(); return; }
    if(!paused) return;
    /* 대기 중 화면 어디든 터치하면 재개 — 캡처하지 않고 다른 버튼 조작을 막지 않는다 */
    try{ if(ev && ev.target && ev.target.closest && ev.target.closest('#v316PauseBtn')) return; }catch(e0){}
    resume();
  }
  /* v343: 사용설명서·설정·Pro·BeeChat 등 모달/전체 화면이 열려 있으면 중앙 대기 배너를 그 위에 덮지 않는다 */
  function pauseBannerBlocked(){
    try{
      if(typeof document === 'undefined' || !document || !document.getElementById) return false;
      var ids = ['v271TrManual', 'v271AsstManual', 'v265First', 'setModal', 'proModal', 'v228ProModal', 'helpModal', 'noticeModal', 'v234DrawerModal', 'ch3App', 'v276CommModal', 'v285FoodModal', 'v288CourseShareModal', 'v238PreTripModal', 'v265DiaryModal', 'v346WorldModal', 'v306MeetModal', 'v283Lightbox', 'v215Tool'];
      for(var i = 0; i < ids.length; i++){
        var m = document.getElementById(ids[i]);
        if(!m) continue;
        if(m.hidden) continue;
        try{ if(m.getClientRects && m.getClientRects().length === 0) continue; }catch(eR){}
        return true;
      }
    }catch(e){}
    return false;
  }
  /* v344: 사용설명서(#v271TrManual · #v271AsstManual)를 읽는 동안에는 10초 무음 대기(paused)로 가지 않는다 — 뒤에서 자동 대화가 계속 살아 있게 */
  function readGuideOpen(){
    try{
      if(typeof document === 'undefined' || !document || !document.getElementById) return false;
      var ids = ['v271TrManual', 'v271AsstManual'];
      for(var i = 0; i < ids.length; i++){
        var m = document.getElementById(ids[i]);
        if(!m || m.hidden) continue;
        try{ if(m.getClientRects && m.getClientRects().length === 0) continue; }catch(eR){}
        return true;
      }
    }catch(e){}
    return false;
  }
  /* v379 ④: 대기 배너 뒤 전체 화면 차단 백드롭 — 대기 중 아래 버튼 터치 관통을 막는다 */
  function ensurePauseBackdrop(){
    if(typeof document === 'undefined' || !document || !document.body || !document.createElement) return null;
    var bd = el('v379PauseBackdrop');
    if(bd) return bd;
    bd = document.createElement('div');
    bd.id = 'v379PauseBackdrop';
    bd.setAttribute('aria-hidden', 'true');
    var stop = function(ev){ try{ if(ev && ev.preventDefault) ev.preventDefault(); }catch(e0){} try{ if(ev && ev.stopPropagation) ev.stopPropagation(); }catch(e1){} try{ if(ev && ev.stopImmediatePropagation) ev.stopImmediatePropagation(); }catch(e2){} };
    var names = ['touchstart','touchmove','pointerdown','mousedown'];
    for(var i = 0; i < names.length; i++){ try{ bd.addEventListener(names[i], stop, { passive:false }); }catch(eA){ try{ bd.addEventListener(names[i], stop, false); }catch(eB){} } }
    bd.addEventListener('click', function(ev){ stop(ev); if(appReturn && !paused){ startFromAppReturn(); return; } resume(); }, false);
    document.body.appendChild(bd);
    return bd;
  }
  function paintPauseBackdrop(show){
    try{
      var bd = show ? ensurePauseBackdrop() : el('v379PauseBackdrop');
      if(!bd) return false;
      if(show){ if(bd.classList) bd.classList.add('on'); try{ bd.hidden = false; }catch(e0){} }
      else { if(bd.classList) bd.classList.remove('on'); try{ bd.hidden = true; }catch(e1){} }
      return true;
    }catch(e){ return false; }
  }
  function paintPauseBanner(){
    try{
      var b = el('v327PauseBanner');
      var show = !!(paused || appReturn) && !pauseBannerBlocked() && !ownerStandbyNow423();   /* v423 129: 오너 대기는 화면 위 고정 [대기 모드 · 다시 시작] 버튼으로 */
      if(!show){ if(b && b.classList) b.classList.remove('on'); paintPauseBackdrop(false); return false; }
      var ttl = t('pauseBannerTitle'), sub = t('pauseBannerSub');
      if(!b){
        if(typeof document === 'undefined' || !document || !document.body || !document.createElement) return false;
        b = document.createElement('div');
        b.id = 'v327PauseBanner';
        b.className = 'v327pb';
        b.setAttribute('role', 'button');
        var ico = document.createElement('div'); ico.className = 'v327pbIco'; ico.textContent = '⏸';
        var tx = document.createElement('div'); tx.className = 'v327pbTx';
        var ttlEl = document.createElement('b'); ttlEl.className = 'v327pbTtl'; ttlEl.textContent = ttl;
        var subEl = document.createElement('span'); subEl.className = 'v327pbSub'; subEl.textContent = sub;
        tx.appendChild(ttlEl); tx.appendChild(subEl); b.appendChild(ico); b.appendChild(tx);
        b.addEventListener('click', function(ev){ try{ if(ev && ev.preventDefault) ev.preventDefault(); }catch(e1){} if(appReturn && !paused){ startFromAppReturn(); return; } resume(); });
        document.body.appendChild(b);
      } else {
        try{
          var ch = b.children || [];
          for(var i = 0; i < ch.length; i++){
            if(ch[i] && ch[i].className === 'v327pbTx'){
              var g = ch[i].children || [];
              if(g[0] && g[0].textContent !== ttl) g[0].textContent = ttl;
              if(g[1] && g[1].textContent !== sub) g[1].textContent = sub;
            }
          }
        }catch(e2){}
      }
      try{ b.setAttribute('aria-label', ttl + ' · ' + sub); }catch(e3){}
      try{ if(b.classList) b.classList.toggle('v328pbShort', (String(ttl).length <= 12 && String(sub).length <= 28)); }catch(e3b){}
      if(b.classList) b.classList.add('on');
      paintPauseBackdrop(true);
      if(!pauseDocBound && typeof document !== 'undefined' && document && document.addEventListener){
        pauseDocBound = true;
        try{ document.addEventListener('click', pauseDocClick, false); }catch(e4){}
      }
      return true;
    }catch(e){ return false; }
  }

  function paintButtons(s){
    try{
      s = s || st();
      var active = !!(s.dialogOn || s.earOn);
      var pb = el('v316PauseBtn');
      if(pb){
        if(pb.hidden === active) pb.hidden = !active;
        var ptx = paused ? t('resumeBtn') : t('pauseBtn');
        if(pb.textContent !== ptx) pb.textContent = ptx;
        var paria = paused ? 'true' : 'false';
        if(pb.getAttribute && pb.getAttribute('aria-pressed') !== paria) pb.setAttribute('aria-pressed', paria);
        if(pb.classList){ if(paused) pb.classList.add('on'); else pb.classList.remove('on'); }
      }
      paintPocketToggle();
      paintPauseBanner();   /* v327 ⏸ 대기 중에만 중앙 배너 표시 */
    }catch(e){}
  }
  function paintAll(){
    ensureButtons();
    /* v379 ⑦: AI 튜터 아이콘은 항상 표시 — 여기서 숨기지 않는다 (실행은 v379-tutor 가 잠근다) */
    paintButtons(st());
    paintBadges(true);
    paintDiag();
  }

  /* ---------- v322 🔬 BT/오디오 진단 칩 (자동모드 활성 시 1줄 · 탭하면 복사) ---------- */
  function diagNative(){
    try{
      var A = (typeof window !== 'undefined') ? window.AndroidNative : null;
      if(A && typeof A.getAudioDiag === 'function'){
        var raw = A.getAudioDiag();
        if(raw){
          var o = (typeof raw === 'string') ? JSON.parse(raw) : raw;
          if(o && typeof o === 'object') return o;
        }
      }
    }catch(e){}
    return null;
  }
  function diagF(v){ return (v == null || v === '') ? '-' : String(v); }
  function diagBuildText(){
    var nd = diagNative() || {};
    var r = routeInfo || {};
    var route = nd.route || r.route || 'SPEAKER';
    var a2 = (nd.a2dp != null) ? !!nd.a2dp : !!r.a2dp;
    var wd = (nd.wired != null) ? !!nd.wired : !!r.wired;
    var bl = (nd.ble != null) ? !!nd.ble : !!r.ble;
    var sc = (nd.sco != null) ? !!nd.sco : !!r.sco;
    var cue = (nd.cue && typeof nd.cue === 'object' && nd.cue.ok != null) ? nd.cue : (diagSt.cue || {});
    var cueN = (cue.n != null) ? cue.n : ((nd.cueCount != null) ? nd.cueCount : diagSt.cueCalls);
    var cueTxt = 'cue#' + cueN + (cue.ok == null ? ' -' : (' ok' + (cue.ok ? 1 : 0)));
    if(cue.side) cueTxt += ' ' + cue.side;
    if(cue.stage) cueTxt += ' stage=' + cue.stage;
    if(cue.state != null) cueTxt += ' state=' + cue.state;
    if(cue.wr != null) cueTxt += ' wr=' + cue.wr;
    if(cue.err) cueTxt += ' err=' + String(cue.err).slice(0, 24);
    var stg = (nd.stereo && typeof nd.stereo === 'object' && nd.stereo.ok != null) ? nd.stereo : (diagSt.stereo || {});
    var stTxt = (stg.ok == null) ? 'stereo -'
      : ('stereo ok' + (stg.ok ? 1 : 0) + ' m=' + diagF(stg.mode) + ' g=' + diagF(stg.gain) + ' lv=' + diagF(stg.lv) + ' rv=' + diagF(stg.rv)
         + ' ms=' + diagF(stg.ms) + ' synth=' + diagF(stg.synthMs) + ' clear=' + diagF(stg.clearMs));
    var pauseMs = -1;
    if(nd.pauseMs != null && Number(nd.pauseMs) >= 0) pauseMs = Number(nd.pauseMs);
    else if(diagSt.pauseJs >= 0) pauseMs = diagSt.pauseJs;
    var comm = (nd.commDev != null) ? nd.commDev : '-';
    var mode = (nd.mode != null) ? nd.mode : '-';
    var scoOn = (nd.scoOn != null) ? nd.scoOn : r.sco;
    /* v323 🎧 자동 모드 SCO 차단 플래그 — Native noSco 우선 · 옛 APK 면 지금 화면 상태(dialogOn+이어폰)로 폴백 */
    var noSco = (nd.noSco != null) ? !!nd.noSco : !!(st().dialogOn && earbudConnected());
    /* v323: 잔존 이어폰 플래그 — earphoneMode(em) · earphoneBtMicTest(bm) 도 함께 (실기기 한눈 검증: em0 bm0 noSco1) */
    var em = (nd.earM != null) ? (nd.earM ? 1 : 0) : '-';
    var bm = (nd.btMic != null) ? (nd.btMic ? 1 : 0) : '-';
    var sp = diagSt.sp || {};
    var pg = diagSt.pg || {};
    var spTxt = 'sp=' + (sp.lang ? (sp.lang + ' d' + (sp.dur || 0) + ' l' + (sp.lat != null ? sp.lat : -1) + 'ms' + (sp.played != null ? ' p' + sp.played : '')) : '-');
    var pgTxt = 'pg=' + (pg.lang ? (pg.lang + (pg.ear ? '+ear' : '') + ' lead' + (pg.leadMs != null ? pg.leadMs : -1) + ' d' + (pg.dur || 0) + (pg.played != null ? ' p' + pg.played : '')) : '-');
    /* v326 🔎 cut= 어느 경로가 마지막 문장을 끊었는지 — srFinal:<why>(서버 speech_final / 로컬 침묵 break / stop / max) · timer(JS 타이머 · armGatherTimer) · srFinal · ? */
    var ct = diagSt.cut || {};
    var cutTxt = 'cut=' + (ct.w ? (ct.w + ' ' + (ct.lang || '-') + ' ' + (ct.ms != null ? ct.ms : -1) + 'ms n' + (ct.n || 0)) : '-');
    /* v326 🔎 am=모드×MODE_IN_COMMUNICATION 으로 바꾼 횟수(last=마지막 호출 chg=관찰된 변화수) — 모노↔스테레오 원인 호출 찾기 */
    var amN3 = (nd.amN3 != null) ? nd.amN3 : '-';
    var amLast = nd.amLast ? String(nd.amLast) : '-';
    var amChg = (nd.amChg != null) ? nd.amChg : '-';
    var amTxt = 'am=' + mode + '×' + amN3 + '(last=' + amLast + ' chg' + amChg + (nd.amChgLast ? (' ' + String(nd.amChgLast)) : '') + ')';
    var dgTxt = 'v355 route=' + route + ' a2dp' + (a2 ? 1 : 0) + ' sco' + (sc ? 1 : 0) + ' w' + (wd ? 1 : 0) + ' ble' + (bl ? 1 : 0)
      + ' em' + em + ' bm' + bm + ' noSco' + (noSco ? 1 : 0)
      + ' | commDev=' + comm + ' mode=' + mode + ' scoOn' + (scoOn ? 1 : 0)
      + ' | ' + cueTxt
      + ' | ' + stTxt
      + ' | pause=' + (pauseMs >= 0 ? (Math.round(pauseMs) + 'ms') : '-')
      + ' | ' + spTxt + ' | ' + pgTxt + ' | ' + amTxt + ' | ' + cutTxt;
    /* v330 🔎 이어폰 버튼(MediaSession) 수신 진단 — dispatch 횟수:마지막 keyCode (수신 없으면 earKey=0) · SCO 되살아난 호출원 scoFrom */
    var ekN = (nd.earKeyN != null) ? Number(nd.earKeyN) : 0;
    var ekTxt = (ekN > 0) ? ('earKey=' + ekN + ':' + ((nd.earKeyCode != null) ? Number(nd.earKeyCode) : 0)) : 'earKey=0';
    /* v332 🔎 수신 원시 이벤트 진단 — dispatch 없이 들어온 키코드(earKeyEv=n:code)도 함께 보여 미처리 키를 즉시 판별 */
    var ekEvN = (nd.earKeyEv != null) ? Number(nd.earKeyEv) : 0;
    var ekEvTxt = (ekEvN > 0) ? ('earKeyEv=' + ekEvN + ':' + ((nd.earKeyEvCode != null) ? Number(nd.earKeyEvCode) : 0)) : 'earKeyEv=0';
    var scoFrom = nd.amScoSrc ? String(nd.amScoSrc) : '';
    return dgTxt + (nd.ttsGap != null ? (' | gap=' + nd.ttsGap) : '') + ' | ' + ekTxt + ' ' + ekEvTxt + (scoFrom ? (' | scoFrom=' + scoFrom) : '');
  }
  function diagCopyText(){
    var txt = '';
    try{ txt = diagBuildText(); }catch(e){ txt = diagSt.lastText || ''; }
    diagSt.lastText = txt;
    var ok = false;
    try{ if(typeof window !== 'undefined' && typeof window.copyToClipboard === 'function') ok = !!window.copyToClipboard(txt); }catch(e0){}
    if(!ok){
      try{ var A = (typeof window !== 'undefined') ? window.AndroidNative : null; if(A && typeof A.copyText === 'function' && A.copyText(txt)) ok = true; }catch(e1){}
    }
    if(!ok){
      try{ if(typeof navigator !== 'undefined' && navigator.clipboard && typeof navigator.clipboard.writeText === 'function'){ navigator.clipboard.writeText(txt); ok = true; } }catch(e2){}
    }
    if(!ok){
      try{
        var ta = document.createElement('textarea');
        ta.value = txt; ta.setAttribute('readonly', '');
        ta.style.position = 'fixed'; ta.style.top = '-1000px'; ta.style.opacity = '0';
        document.body.appendChild(ta);
        try{ ta.select(); }catch(e3){}
        try{ ok = !!(document.execCommand && document.execCommand('copy')); }catch(e4){ ok = false; }
        try{ document.body.removeChild(ta); }catch(e5){}
      }catch(e6){}
    }
    var chip = el('v322Diag');
    if(chip && ok){
      try{
        chip.textContent = t('diagCopied') + ' · ' + txt;
        diagSt.flashAt = nowMs();
        setTimeout(function(){ paintDiag(true); }, 1200);
      }catch(e7){}
    }
    return ok;
  }
  function paintDiag(force){
    try{
      var s = st();
      var chip = el('v322Diag');
      if(!chip){
        if(typeof document === 'undefined' || !document || !document.body || !document.body.appendChild) return false;
        chip = document.createElement('div');
        chip.id = 'v322Diag';
        try{ chip.setAttribute('role', 'button'); chip.setAttribute('aria-label', t('diagAria')); }catch(e0){}
        try{ chip.addEventListener('click', function(ev){ try{ if(ev && ev.preventDefault) ev.preventDefault(); if(ev && ev.stopPropagation) ev.stopPropagation(); }catch(e1){} diagCopyText(); }); }catch(e2){}
        document.body.appendChild(chip);
      }
      var show = !!s.dialogOn;
      try{ chip.style.display = show ? 'block' : 'none'; }catch(e3){}
      if(!show) return false;
      if(!force && diagSt.flashAt > 0 && (nowMs() - diagSt.flashAt) < 1200) return true;
      diagSt.flashAt = 0;
      /* v340 ⚡ 진단 바가 실제로 그려지지 않으면 Native.getAudioDiag() 를 부르지 않는다 · 글씨 갱신은 1초에 한 번 */
      try{ if(!force && chip.getClientRects && chip.getClientRects().length === 0) return true; }catch(eV340){}
      if(!force && v340DiagAt && (nowMs() - v340DiagAt) < 900) return true;
      v340DiagAt = nowMs();
      var txt = diagBuildText();
      diagSt.lastText = txt;
      if(chip.textContent !== txt) chip.textContent = txt;
      return true;
    }catch(e){ return false; }
  }

  /* ---------- 등급 게이트 클릭 가로채기 (window capture — 모듈 documentary capture 보다 먼저) ---------- */
  var BLOCK_IDS = { v221EarBtn:1, v304EarModeBtn:1, v276IcoMeet:1, v210RetModeBtn:1, v203FlightSave:1, v202QuickTicketSave:1, dialogBtn:1, micBtn:1, micBtn2:1,
    v258SetOffline:1, packTranslate:1, packSpeech:1, packTts:1, offpackToggle:1, mPackTranslate:1, mPackSpeech:1, mPackTts:1, mPackAskSpeech:1, mPackAskTts:1, helpProBtn:1 };
  function inOfflineBox(node){
    var d = 0;
    while(node && d < 8){
      try{
        if(node.id === 'offpack' || node.id === 'packModal') return true;
        if(node.classList && node.classList.contains && node.classList.contains('offpack')) return true;
      }catch(e){}
      node = node.parentNode; d++;
    }
    return false;
  }
  function findBlockId(node){
    if(inOfflineBox(node)) return '__offline';
    var d = 0;
    while(node && d < 8){
      try{ if(node.id && BLOCK_IDS[node.id]) return node.id; }catch(e){}
      node = node.parentNode; d++;
    }
    return '';
  }
  /* v349 🆓 무료 등급 — 메인 마이크(#micBtn·#micBtn2)도 공용 Deepgram(과금) 대신 0원 내장 STT(FreeTransActivity)로 */
  function hasFreeTransBridge(){
    try{
      var b = window.AndroidBridge;
      if(b && typeof b.openFreeTrans === 'function') return true;
      var n = window.AndroidNative;
      if(n && n.ok && typeof n.openFreeTrans === 'function') return true;
    }catch(e){}
    return false;
  }
  var freeMicAt = 0;
  function freeMicOpen(){
    var now = nowMs();
    if(freeMicAt && (now - freeMicAt) < 900) return true;   /* pointerdown → click 이중 호출 방지 */
    var ok = false;
    try{ if(typeof window.jb333OpenFreeTrans === 'function') ok = !!window.jb333OpenFreeTrans(); }catch(e0){}
    if(!ok) return false;
    freeMicAt = now;
    return true;
  }
  function onFreeMicPointer(ev){
    try{
      if(jbGetTier() !== 'free') return;
      if(!hasFreeTransBridge()) return;   /* 웹·구 APK → 기기 인식기 그대로 (비용 0) */
      var n = ev && ev.target, id = '', d = 0;
      while(n && d < 6){ try{ if(n.id === 'micBtn' || n.id === 'micBtn2'){ id = n.id; break; } }catch(eI){} n = n.parentNode; d++; }
      if(!id) return;
      if(ev.preventDefault) ev.preventDefault();
      if(ev.stopImmediatePropagation) ev.stopImmediatePropagation();
      if(ev.stopPropagation) ev.stopPropagation();
      freeMicOpen();
    }catch(e){}
  }
  function onWindowClickCapture(ev){
    try{
      var id = findBlockId(ev && ev.target);
      if(!id) return;
      var tier = jbGetTier();
      var block = false;
      if(id === 'v221EarBtn'){
        /* 핸즈프리 모드 — free: 왕복 20회 무료 체험 후 프리미엄 안내 · pro: 프리미엄 잠금 · premium: 허용 */
        var sEar = st();
        if(sEar.earOn){
          /* 이미 켜져 있을 때의 끄는 탭은 항상 허용 */
        } else if(ownerModeOn423()){
          /* v423 129: 오너 모드 핸즈프리는 사용자 등급 잠금 없이 허용 (티켓/체험 상한은 오너 쪽 정책이 따로 관리) */
          earGateUntil = nowMs() + 1500;
        } else if(tier === 'premium' || tier === 'pro'){
          /* v379: 프로 이상은 핸즈프리(연간 36시간/60시간) — 한도 소진 잠금은 v379-quota 가 막고 충전 팝업을 띄운다 */
          earGateUntil = nowMs() + 1500;
        } else if(tier === 'free'){
          /* 무료: 핸즈프리 왕복 20회 맛보기 */
          if(earTurns() >= FREE_EAR_MAX){ block = true; guidePremium('handsfree'); }
          else {
            earGateUntil = nowMs() + 1500;
            try{ toast(t('freeEarTurnsLeft', { n: FREE_EAR_MAX - earTurns() })); }catch(eEL){}
          }
        } else { block = true; guidePremium('handsfree'); }
      } else if(id === 'v304EarModeBtn'){
        /* v379: 이어폰 모드 — PRO·프리미엄 모두 허용 (무료만 안내), 끄는 탭은 항상 허용 */
        if(!pocketOnNow() && tier === 'free'){ block = true; guidePremium('handsfreeDual'); }
      } else if(id === 'v276IcoMeet'){
        if(!chatMeetAllowed()){ block = true; guidePremium('meet'); }
      } else if(id === 'v210RetModeBtn'){
        /* v377 ②: 🎁 제휴 특가(#v276IcoDeals)는 프리미엄 전용 잠금 해제 — 무료 포함 모든 회원 열람 가능 (2026-12-27 준 확정) */
        if(tier === 'free'){ block = true; guidePro('airportRet'); }
      } else if(id === 'v203FlightSave' || id === 'v202QuickTicketSave'){
        if(tier === 'free'){ block = true; guidePro('flightAlert'); }
      } else if(id === 'micBtn' || id === 'micBtn2'){
        /* v349 🆓 무료 등급 — 공용 Deepgram 대신 0원 내장 STT(FreeTransActivity). 웹·구 APK 는 block=false 로 기기 인식기 */
        if(tier === 'free' && hasFreeTransBridge()){ block = true; freeMicOpen(); }
      } else if(id === 'dialogBtn'){
        if(tier === 'free' && freeTurns() >= FREE_AUTO_MAX){ block = true; freeEndShown = true; guidePro('autoTurns'); }
      } else if(id === '__offline' || id === 'v258SetOffline' || id === 'helpProBtn' || id === 'packTranslate' || id === 'packSpeech' || id === 'packTts' || id === 'offpackToggle' || id === 'mPackTranslate' || id === 'mPackSpeech' || id === 'mPackTts' || id === 'mPackAskSpeech' || id === 'mPackAskTts'){
        /* 📥 오프라인 팩 다운로드/사용 — pro 이상 */
        if(tier === 'free'){ block = true; guidePro('offline'); }
      }
      if(block){
        if(ev.preventDefault) ev.preventDefault();
        if(ev.stopImmediatePropagation) ev.stopImmediatePropagation();
        if(ev.stopPropagation) ev.stopPropagation();
      }
    }catch(e){}
  }

  /* ---------- 상태 전환 · 주기 tick ---------- */
  function onDialogStarted(s){
    setRealActivity(nowMs());
    freeEndShown = false;
    stereoOn = false;
    preloadAudio();   /* v325 🎵 안내·Speak 큐 소리와 대기 멜로디를 미리 읽어 둔다 */
  }
  function onDialogStopped(){
    paused = false;
    stereoOn = false;
    stopAudioAll();   /* v325: 자동 모드를 끄면 대기 음악·Speak 큐를 즉시 멈춘다 */
  }
  function onEarStarted(){ setRealActivity(nowMs()); }
  function onEarStopped(){ paused = false; stopAudioAll(); }

  /* v340 ⚡ 성능 주기 완화용 상태 — 적응형 tick(대화 500ms · 유휴 1500ms) · 경로 조회 완화 · 진단 칩 갱신 완화 */
  var v340TickSeq = 0, v340DiagAt = 0, v340FastTmr = 0, v340EdgeTmr = 0;
  function tick(){
    try{
      v340TickSeq++;
      var s = st();
      if(s.dialogOn && !prevDialogOn) onDialogStarted(s);
      if(!s.dialogOn && prevDialogOn) onDialogStopped();
      if(s.earOn && !prevEarOn) onEarStarted(s);
      if(!s.earOn && prevEarOn) onEarStopped(s);
      prevDialogOn = !!s.dialogOn;
      prevEarOn = !!s.earOn;
      /* v328: 다른 앱 복귀 배너 — 자동 대화가 다시 켜지면 배너를 닫는다 · 숨어 있는 동안에는 lastActiveSeen 을 건드리지 않는다 */
      if((s.dialogOn || s.earOn) && appReturn){ appReturn = false; paintPauseBanner(); }
      if(!(typeof document !== 'undefined' && document && document.hidden)) lastActiveSeen = !!(s.dialogOn || s.earOn);


      var active = !!(s.dialogOn || s.earOn);
      if(active){
        /* v379: speaking 플래그 고착 방어 — TTS 가 켜진 시점부터 최대 SPEAKING_MAX_MS 까지만 활동으로 인정 */
        if(s.speaking){
          if(!speakingAt) speakingAt = nowMs();
          if((nowMs() - speakingAt) < SPEAKING_MAX_MS) setRealActivity(nowMs());
        } else speakingAt = 0;
        /* v336 🎙 말소리가 최근 1.5초 안에 들렸으면 대기 보류 — v379: 실제 활동 + VOICE_HOLD_MAX_MS 를 넘겨 연장하지 않는다 */
        if(recentVoice() && voiceHoldAllowed()) lastActivityAt = Math.min(nowMs(), voiceHoldUntil);
        if(readGuideOpen()) lastActivityAt = nowMs();   /* v344 사용설명서 읽는 중에는 대기(paused)하지 않는다 */
        var __lim423 = pauseSilenceMs423();
        if(!paused && (nowMs() - lastActivityAt) >= __lim423) enterPause(false, 'silence');
        /* v379 ④ 2단계: 대기(paused) 진입 뒤 30초 무사용 → 핸즈프리/이어폰 버튼 완전 OFF
           v433: 오너 모드 대기(1분 무음 → 대기 모드 + 대기 멜로디)는 멜로디를 2분 30초(STANDBY_MELODY_MS) 재생한 뒤 번역기(핸즈프리)를 자동으로 완전히 끈다 */
        else if(paused && pausedSince > 0 && (nowMs() - pausedSince) >= (ownerHandsfreeOn423() ? STANDBY_MELODY_MS : AUTO_OFF_AFTER_PAUSE_MS)) autoOffIdle();
        /* 무료 등급 — 자동 모드 10회 왕복 맛보기 완료 */
        if(!paused && jbGetTier() === 'free' && s.dialogOn && freeTurns() >= FREE_AUTO_MAX && !freeEndShown){
          freeEndShown = true;
          try{ var h = hooks(); if(h && typeof h.stopDialog === 'function') h.stopDialog(); }catch(e){}
          guidePro('autoTurns');
        }
        /* 무료 등급 — 핸즈프리 왕복 20회 무료 체험 완료 → 프리미엄 안내/잠금 (v379: PRO 는 시간 한도제) */
        if(!paused && jbGetTier() === 'free' && s.earOn && earTurns() >= FREE_EAR_MAX && !ownerModeOn423()){   /* v423 129: 오너 모드 핸즈프리는 무료 체험 횟수에 막지 않는다 */
          try{ var hE = hooks(); if(hE && typeof hE.v221EarStop === 'function') hE.v221EarStop(); }catch(eE){}
          guidePremium('earTurns');
        }
      } else if(paused){
        paused = false;
        pausedSince = 0;
        stopAudioAll();
      }
      syncMediaSession(s);
      /* v340 ⚡ Native.getAudioRoute() 동기 호출 완화 — 대화 중엔 3번째 tick마다(≈1.5초), 꺼져 있으면 1500ms tick 마다.
         이어폰 연결/해제는 Native audioRoute 이벤트(subscribeAudioRoute)가 즉시 알려 준다 */
      if(!active || (v340TickSeq % 3) === 0) queryRoute();
      /* v338: 숨은 화면(document.hidden)에서는 화면 그리기를 쉰다 (상태 감지·선연결은 그대로) */
      var __hid338 = !!(typeof document !== 'undefined' && document && document.hidden);
      if(!__hid338){ paintButtons(s); paintDiag(); }
      syncAutoStereo(s);
      var nowSig = (badgeEligible() ? 'on' : 'off');
      if(lastPaintedSig.indexOf('on') !== 0 && nowSig === 'on') paintBadges(true);
      else if(lastPaintedSig.indexOf('on') === 0 && nowSig === 'off') paintBadges(true);
      /* v340 ⚡ 적응형 주기 — 대화 중 500ms 보조 타이머 · 꺼지면 제거(기본 1500ms) · 10초 대기 경계엔 정확히 그 시각에 한 번 깨어난다 */
      if(active && !v340FastTmr){ try{ v340FastTmr = setInterval(tick, 500); }catch(eF){} }
      else if(!active && v340FastTmr){ try{ clearInterval(v340FastTmr); }catch(eC){} v340FastTmr = 0; }
      if(active && !paused && !v340EdgeTmr){
        var dueE = __lim423 - (nowMs() - lastActivityAt);
        if(dueE > 0 && dueE < 520){ try{ v340EdgeTmr = setTimeout(function(){ v340EdgeTmr = 0; try{ tick(); }catch(eE){} }, Math.max(8, dueE)); }catch(eE0){} }
      }
    }catch(e){}
  }

  /* ---------- 이벤트 연결 ---------- */
  function hookEvents(){
    try{
      if(typeof window !== 'undefined' && typeof window.__jbOn === 'function'){
        window.__jbOn('srPartial', function(){ setRealActivity(nowMs()); });
        window.__jbOn('srFinal', function(d){
          setRealActivity(nowMs());
          /* v326 🔎 DeepgramSpeech 가 알려 준 끊김 이유(server·local·stop·max·nospeech) — cut 진단에 붙인다 */
          try{ if(d && d.why) window.__jb326FinalWhy = String(d.why); }catch(eW326){}
          /* 무료 핸즈프리 무료 체험 횟수 — 핸즈프리 중 최종 인식 1회 = 1회 */
          try{
            var sF = st();
            if(sF.earOn && jbGetTier() === 'free'){
              var nE = earBump();
              var leftE = FREE_EAR_MAX - nE;
              if(leftE > 0 && leftE <= 5){ try{ toast(t('freeEarTurnsLeft', { n: leftE })); }catch(eELt){} }
            }
          }catch(eET){}
        });
        window.__jbOn('micLevelDb', function(d){ if(d && typeof d === 'object') noteVoiceLevel(d.db); });   /* v336 */
        window.__jbOn('speechStart', function(){ lastVoiceAt = nowMs(); });   /* v379: Deepgram VAD speechStart(소음·TV)는 lastVoiceAt 만 — 대기 시계는 실제 글자(srPartial/srFinal)와 탭만 되돌린다 */
        window.__jbOn('silencePause', function(){
          diagSt.pauseAt = nowMs();
          if(readGuideOpen()){ lastActivityAt = nowMs(); return; }   /* v344 사용설명서 읽는 중 — 네이티브 무음 대기도 무시 */
          if(recentVoice() && voiceHoldAllowed()){ lastActivityAt = nowMs(); return; }   /* v336 말하는 중이면 대기 보류 (v341: 최대 3초) */
          /* v423 129: 오너 모드 핸즈프리는 네이티브 6초 무음 신호로 대기하지 않고 5분 타이머로만 대기한다 (세션은 다음 듣기에서 이어짐) */
          if(ownerHandsfreeOn423()){ setRealActivity(nowMs()); return; }
          if(activeMode() && !paused) enterPause(false, 'native');
        });
        window.__jbOn('cueDiag', function(d){ if(d && typeof d === 'object'){ try{ diagSt.cue = d; }catch(eCD){} } });
        window.__jbOn('stereoDiag', function(d){ if(d && typeof d === 'object'){ try{ diagSt.stereo = d; }catch(eSD){} } });
        /* v325 🎤 Speak 큐·대기 안내 지연 실측 — Native.playSpeakCue/pauseBegin 이 보내는 값 (v326: played = 실제 재생 길이 ms) */
        /* v326 🔇 played<=0 = 네이티브 MediaPlayer 재생 실패 → 같은 언어 TTS 로 자동 폴백 (준비 실패는 Native 반환값 0/false 로 이미 폴백) */
        window.__jbOn('speakCueDiag', function(d){ if(d && typeof d === 'object'){ try{ diagSt.sp = { lang:String(d.lang || ''), dur:Number(d.durMs) || 0, lat:Number(d.latMs) || -1, played:(d.played != null ? Number(d.played) : null) }; if(d.played != null && Number(d.played) <= 0){ cuePending = 0; var hSD = hooks(); if(hSD && typeof hSD.speakText === 'function'){ var lcSD = d.lang === 'ko' ? 'ko' : 'en'; cueUntil = Date.now() + 900; hSD.speakText(speakCueText(lcSD), lcSD, function(){ setRealActivity(nowMs()); }, { replay: true }); } } else if(Number(d.durMs) > 0){ /* v328: 실제 재생 시작 시각 기준으로 큐 끝을 다시 잡는다 (재개 경로 「차」 잘림 방지) */ cuePending = 0; cueUntil = Math.max(cueUntil, Date.now() + Number(d.durMs)); } }catch(eSD326){} } });
        window.__jbOn('pauseGuideDiag', function(d){ if(d && typeof d === 'object'){ try{ diagSt.pg = { lang:String(d.lang || ''), ear:d.ear ? 1 : 0, leadMs:Number(d.leadMs) || -1, dur:Number(d.durMs) || 0, played:(d.played != null ? Number(d.played) : null) }; if(d.played != null && Number(d.played) <= 0 && paused){ commonGuide(d.lang); } }catch(ePD326){} } });
        window.__jbOn('audioRoute', function(d){
          if(d && d.route){
            setRoute(d.route, d);
            paintBadges(true);
            paintButtons(st());
            var s = st();
            syncMediaSession(s);
          }
        });
        window.__jbOn('btState', function(){ queryRoute(); paintBadges(true); paintButtons(st()); });
      }
    }catch(e){}
  }
  function ebudConnected(){ return earbudConnected(); }


  /* ---------- 진단 API ---------- */
  var api = {
    version: 373,
    syncAutoStereo: syncAutoStereo,
    FREE_AUTO_MAX: FREE_AUTO_MAX,
    FREE_EAR_MAX: FREE_EAR_MAX,
    PAUSE_SILENCE_MS: PAUSE_SILENCE_MS,
    OWNER_PAUSE_SILENCE_MS: OWNER_PAUSE_SILENCE_MS,
    STANDBY_MELODY_MS: STANDBY_MELODY_MS,
    pauseSilenceMs: pauseSilenceMs423,
    ownerHandsfreeOn: ownerHandsfreeOn423,
    AUTO_OFF_AFTER_PAUSE_MS: AUTO_OFF_AFTER_PAUSE_MS,
    autoOffIdle: autoOffIdle,
    pausedSince: function(){ return pausedSince; },
    tier: jbGetTier,
    setTier: jbSetTier,
    freeTurns: freeTurns,
    freeReset: freeReset,
    earTurns: earTurns,
    earReset: earReset,
    offlineAllowed: jb318OfflineAllowed,
    chatMeetOpen: chatMeetOpen,
    chatMeetAllowed: chatMeetAllowed,
    clickCapture: onWindowClickCapture,
    isPaused: function(){ return !!paused; },
    readGuideOpen: readGuideOpen,
    isStereoOn: function(){ return !!stereoOn; },
    route: function(){ return routeInfo; },
    setRoute: function(route, opts){ routeOverride = true; return setRoute(route, opts); },
    clearRouteOverride: function(){ routeOverride = false; },
    queryRoute: queryRoute,
    earbudConnected: earbudConnected,
    badgeEligible: badgeEligible,
    speakCue: speakCue,
    speakCueText: speakCueText,
    cueRemain: cueRemain,
    pauseAudioStart: pauseAudioStart,
    stopAudio: stopAudioAll,
    SPEAK: V325_SPEAK,
    setNow: function(v){ testNow = Number(v) || 0; },
    tick: tick,
    resetState: function(){ paused = false; pausedSince = 0; speakingAt = 0; stereoOn = false; prevDialogOn = false; prevEarOn = false; lastPaintedSig = ''; freeEndShown = false; lastMediaSessionOn = false; lastAutoStereo = false; lastActivityAt = 0; voiceHoldUntil = 0; lastVoiceAt = 0; cueUntil = 0; preloadDone = false; diagSt.sp = { lang:'', dur:0, lat:-1 }; diagSt.pg = { lang:'', ear:0, leadMs:-1, dur:0 }; diagSt.cut = { w:'', lang:'', ms:-1, n:0 }; window.__jb326FinalWhy = ''; try{ paintPauseBanner(); }catch(ePR){} },
    enterPause: enterPause,
    resume: resume,
    touch: touchActivity,
    noteVoice: noteVoiceLevel,
    recentVoice: recentVoice,
    voiceHoldAllowed: voiceHoldAllowed,
    voiceHoldUntil: function(){ return voiceHoldUntil; },
    voiceAt: function(){ return lastVoiceAt; },
    activityAt: function(){ return lastActivityAt; },
    VOICE_HOLD_MS: VOICE_HOLD_MS,
    VOICE_HOLD_MAX_MS: VOICE_HOLD_MAX_MS,
    VOICE_DB_EAR: VOICE_DB_EAR,
    VOICE_DB_AUTO: VOICE_DB_AUTO,
    stopVoiceClipOnly: stopVoiceClipOnly,
    paintPause: paintPauseBanner,
    onStereoClick: onStereoClick,
    onPauseClick: onPauseClick,
    paintPocket: paintPocketToggle,
    pocketOn: pocketOnNow,
    guideText: function(lg){ return guideTextFor(lg); },
    diagText: function(){ return diagBuildText(); },
    diagCopy: diagCopyText,
    paintDiag: paintDiag,
    onFlip: jb318OnFlip,
    hasFreeTransBridge: hasFreeTransBridge,
    freeMicOpen: freeMicOpen,
    tierCheck: jb318TierCheck,
    flightAllowed: jb318FlightAllowed,
    earKey: jb316EarKey,
    appReturn: function(){ return !!appReturn; },
    showAppReturnBanner: showAppReturnBanner,
    startFromAppReturn: startFromAppReturn,
    T: V318_T
  };

  try{
    if(typeof window !== 'undefined'){
      window.v318 = api;
      window.jbGetTier = jbGetTier;
      window.jb318Paused = jb318Paused;
      window.jb318OnFlip = jb318OnFlip;
      window.jb325CueRemain = cueRemain;
      /* v326 🔎 문장 확정 이유 기록 — index.html dialogCommit 이 부른다 (w: 'timer' | 'final' | '' · n: 글자수 · lang: listenLang · lastSpeechAt: 마지막 발화 시각 ms) */
      window.jb326Cut = function(w, n, lang, lastSpeechAt){
        try{
          var why = String(w || '');
          if(why === 'final'){ why = window.__jb326FinalWhy ? ('srFinal:' + window.__jb326FinalWhy) : 'srFinal'; }
          else if(why === 'timer'){ why = 'timer'; }
          else if(!why){ why = '?'; }
          var lg = String(lang == null ? '' : lang).toLowerCase().split(/[-_]/)[0];
          var ms = (lastSpeechAt && lastSpeechAt > 0) ? Math.max(0, nowMs() - lastSpeechAt) : -1;
          diagSt.cut = { w: why, lang: lg, ms: ms, n: Number(n) || 0 };
          paintDiag();
        }catch(eC326){}
      };
      window.jb318TierCheck = jb318TierCheck;
      window.jb318FlightAllowed = jb318FlightAllowed;
      window.jb316EarKey = jb316EarKey;
      try{ window.addEventListener('click', onWindowClickCapture, true); }catch(eL){}
      try{ window.addEventListener('pointerdown', onFreeMicPointer, true); }catch(eP){}
    }
  }catch(eW){}

  /* ---------- 부팅 ---------- */
  function wrapOfflineNative(){
    try{
      var A = (typeof window !== 'undefined') ? window.AndroidNative : null;
      if(!A || A.__jb318Wrapped) return;
      A.__jb318Wrapped = true;
      if(typeof A.downloadModel === 'function'){
        var origDl = A.downloadModel;
        A.downloadModel = function(lang){
          if(!jb318OfflineAllowed()){ try{ guidePro('offline'); }catch(e){ } return; }
          return origDl.apply(this, arguments);
        };
      }
    }catch(e){}
  }
  function boot(){
    try{ localStorage.removeItem('jb221_ear_out_v1'); }catch(eRm){}   /* 수동 출력 방식 버튼 제거 — 자동 결정(자동모드+이어폰=split · 핸즈프리=both) */
    ensureButtons();
    wrapEarModePaint();
    hookEvents();
    wrapOfflineNative();
    /* v319: 페이지 로드 직후 초기 audioRoute 1회 읽어 반영 — 유선 이어폰을 꽂은 채 앱을 켜도 인식 */
    queryRoute();
    try{ paintButtons(st()); paintBadges(true); }catch(eR0){}
    paintAll();
    /* v328 🔁 다른 앱에서 돌아왔을 때 — 그사이 자동/핸즈프리 모드가 켜져 있었으면 같은 배너(#v327PauseBanner)를 띄운다 · 아무 곳 터치 → 자동 대화 다시 켜기
       v343: 돌아왔을 때 자동 모드가 꺼져 있으면(디폴트) 복귀 배너를 띄우지 않는다 — 원할 때만 ⚡ 방금 모드 1탭 켜기 */
    try{
      if(typeof document !== 'undefined' && document && document.addEventListener){
        document.addEventListener('visibilitychange', function(){
          try{
            if(document.hidden){ appHiddenHadAuto = !!lastActiveSeen; return; }
            if(appHiddenHadAuto){
              appHiddenHadAuto = false;
              if(!paused && activeModeOn()) showAppReturnBanner();
            }
          }catch(eV328){}
        }, false);
      }
    }catch(eVb){}
    try{ setInterval(tick, 1500); }catch(eT){}   /* v340 ⚡ 250ms 상시 폴링 → 유휴 1500ms · 대화 중엔 tick 이 500ms 보조 타이머를 켠다 */
    try{ setTimeout(tick, 60); }catch(eT2){}
    /* 저장된 stereoOn 은 무시 (세션마다 새로) */
    try{ lsSet(LS_STEREO, '0'); }catch(eT3){}
  }
  if(typeof document !== 'undefined' && document && document.readyState && document.readyState === 'loading'){
    try{ document.addEventListener('DOMContentLoaded', boot); }catch(eD){ boot(); }
  } else {
    boot();
  }
})();
