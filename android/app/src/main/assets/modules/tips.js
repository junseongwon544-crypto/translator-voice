  var HUB_TIPS = [
    { code:'TH', flag:'🇹🇭', tip:{
      ko:{ food:'팁 없음 · 잔돈은 반올림 · 고급 식당은 5~10%', taxi:'미터 켜 달라고 하세요 · 잔돈은 버리는 편', spa:'마사지 20~50밧 · 호텔 20밧/일', etiq:'시장에서만 흥정 · 사찰·왕실 예절 주의' },
      en:{ food:'No tip · round up the change · 5–10% at upscale places', taxi:'Ask for the meter · change is usually kept', spa:'20–50 baht for a massage · 20 baht/day for hotel', etiq:'Bargain at markets only · respect temples and the royal family' },
      ja:{ food:'チップ不要 · お釣りは切り上げ · 高級店は5〜10%', taxi:'メーターを頼む · お釣りはそのまま', spa:'マッサージ20〜50バーツ · ホテル1日20バーツ', etiq:'値切りは市場だけ · 寺院・王室への礼儀に注意' },
      zh:{ food:'不用小费 · 零钱可向上取整 · 高档餐厅5~10%', taxi:'要求打表 · 零钱通常不找', spa:'按摩20~50泰铢 · 酒店每天20泰铢', etiq:'只在市场讲价 · 注意寺庙和王室礼仪' },
      th:{ food:'ไม่ต้องให้ทิป · ปัดเศษเงินทอน · ร้านหรู 5–10%', taxi:'ขอให้เปิดมิเตอร์ · เงินทอนมักไม่ต้องรอ', spa:'นวด 20–50 บาท · โรงแรมวันละ 20 บาท', etiq:'ต่อราคาได้เฉพาะตลาด · ระวังมารยาทต่อวัดและราชวงศ์' },
      vi:{ food:'Không cần tip · làm tròn tiền thừa · nhà hàng cao cấp 5–10%', taxi:'Yêu cầu bật đồng hồ · tiền thừa thường để lại', spa:'Massage 20–50 baht · khách sạn 20 baht/ngày', etiq:'Chỉ mặc cả ở chợ · giữ phép lịch sự ở chùa và với hoàng gia' },
      es:{ food:'Sin propina · redondea el cambio · 5–10% en sitios caros', taxi:'Pide el taxímetro · el cambio se suele dejar', spa:'20–50 baht por masaje · 20 baht/día en hotel', etiq:'Regatea solo en mercados · respeta templos y realeza' }
    }},
    { code:'JP', flag:'🇯🇵', tip:{
      ko:{ food:'팁 없음 (오히려 실례예요) · 계산대에서 그대로', taxi:'팁 없음 · 문은 자동으로 열려요', spa:'팁 없음 · 호텔은 정찰제', etiq:'흥정은 하지 않아요 · 조용히, 젓가락 예절 지키기' },
      en:{ food:'No tip (it can be rude) · pay exactly at the counter', taxi:'No tip · the taxi door opens automatically', spa:'No tip · hotel prices are fixed', etiq:'Do not bargain · keep quiet and follow chopstick manners' },
      ja:{ food:'チップ不要（かえって失礼）· レジでそのまま', taxi:'チップ不要 · ドアは自動で開く', spa:'チップ不要 · ホテルは定価', etiq:'値切りはしない · 静かに、箸の作法を守る' },
      zh:{ food:'不用小费（反而失礼）· 在收银台照付', taxi:'不用小费 · 车门自动开', spa:'不用小费 · 酒店是明码标价', etiq:'不要讲价 · 保持安静、注意筷子礼仪' },
      th:{ food:'ไม่ต้องให้ทิป (อาจเสียมารยาท) · จ่ายตามราคาที่เคาน์เตอร์', taxi:'ไม่ต้องให้ทิป · ประตูรถเปิดเอง', spa:'ไม่ต้องให้ทิป · โรงแรมราคาตายตัว', etiq:'ไม่ต่อราคา · พูดเบา ๆ และรักษามารยาทการใช้ตะเกียบ' },
      vi:{ food:'Không tip (dễ bị coi là thô) · trả đúng ở quầy', taxi:'Không tip · cửa taxi tự mở', spa:'Không tip · khách sạn niêm yết giá', etiq:'Không mặc cả · nói nhỏ và giữ phép lịch sự khi dùng đũa' },
      es:{ food:'Sin propina (puede ofender) · paga justo en caja', taxi:'Sin propina · la puerta del taxi se abre sola', spa:'Sin propina · precios fijos en hoteles', etiq:'No se regatea · habla bajo y cuida los modales con palillos' }
    }},
    { code:'VN', flag:'🇻🇳', tip:{
      ko:{ food:'팁 없음~5% · 관광지 고급 식당만 소액', taxi:'Grab이 편해요 · 미터 확인', spa:'마사지 20~50,000동 · 호텔 20,000동/일', etiq:'시장 흥정은 당연 · 오토바이·소매치기 주의' },
      en:{ food:'No tip to 5% · small tip only at touristy upscale places', taxi:'Grab is easier · check the meter', spa:'20–50k dong for a massage · 20k dong/day for hotel', etiq:'Bargaining at markets is normal · watch motorbikes and pickpockets' },
      ja:{ food:'チップ不要〜5% · 観光地の高級店のみ少額', taxi:'Grabが便利 · メーター確認', spa:'マッサージ2万〜5万ドン · ホテル1日2万ドン', etiq:'市場の値切りは普通 · バイク・スリに注意' },
      zh:{ food:'不用小费~5% · 仅游客区高档店给少量', taxi:'用Grab更方便 · 确认打表', spa:'按摩2万~5万越南盾 · 酒店每天2万越南盾', etiq:'市场讲价很平常 · 当心摩托车和扒手' },
      th:{ food:'ไม่ต้องให้ทิปถึง 5% · ให้เล็กน้อยเฉพาะร้านหรูย่านนักท่องเที่ยว', taxi:'ใช้ Grab สะดวกกว่า · เช็กมิเตอร์', spa:'นวด 20,000–50,000 ดอง · โรงแรมวันละ 20,000 ดอง', etiq:'ต่อราคาในตลาดเป็นเรื่องปกติ · ระวังมอเตอร์ไซค์และล้วงกระเป๋า' },
      vi:{ food:'Không tip đến 5% · chỉ tip nhỏ ở nơi sang trọng khu du lịch', taxi:'Dùng Grab tiện hơn · kiểm tra đồng hồ', spa:'Massage 20.000–50.000 đồng · khách sạn 20.000 đồng/ngày', etiq:'Mặc cả ở chợ là bình thường · coi chừng xe máy và móc túi' },
      es:{ food:'Sin propina hasta 5% · propina pequeña solo en lugares turísticos caros', taxi:'Grab es más fácil · revisa el taxímetro', spa:'20–50 mil dong por masaje · 20 mil dong/día en hotel', etiq:'Regatear en mercados es normal · cuidado con motos y carteristas' }
    }},
    { code:'TW', flag:'🇹🇼', tip:{
      ko:{ food:'팁 거의 없음 · 봉사료 10% 붙는 곳은 그대로', taxi:'미터 요금 그대로 · 잔돈 반올림', spa:'팁 없음 · 호텔 정찰제', etiq:'야시장은 약간 흥정 · 상점은 정찰제' },
      en:{ food:'Little tipping · a 10% service charge is already added', taxi:'Pay the meter · round up the change', spa:'No tip · hotels are fixed price', etiq:'Light bargaining at night markets · shops are fixed price' },
      ja:{ food:'チップほぼ不要 · サービス料10%の店はそのまま', taxi:'メーターどおり · お釣りは切り上げ', spa:'チップ不要 · ホテルは定価', etiq:'夜市では軽い値切り · 店は定価' },
      zh:{ food:'几乎不用小费 · 收10%服务费的店照付', taxi:'按表付费 · 零钱向上取整', spa:'不用小费 · 酒店明码标价', etiq:'夜市可小幅讲价 · 商店明码标价' },
      th:{ food:'แทบไม่ต้องให้ทิป · ร้านที่บวก service charge 10% จ่ายตามนั้น', taxi:'จ่ายตามมิเตอร์ · ปัดเศษเงินทอน', spa:'ไม่ต้องให้ทิป · โรงแรมราคาตายตัว', etiq:'夜市ต่อราคาได้เล็กน้อย · ร้านค้าราคาตายตัว' },
      vi:{ food:'Hầu như không tip · nơi tính 10% phí dịch vụ thì trả vậy', taxi:'Trả theo đồng hồ · làm tròn tiền thừa', spa:'Không tip · khách sạn niêm yết giá', etiq:'Chợ đêm mặc cả nhẹ · cửa hàng niêm yết giá' },
      es:{ food:'Casi sin propina · si hay 10% de servicio ya está incluido', taxi:'Paga el taxímetro · redondea el cambio', spa:'Sin propina · precios fijos en hoteles', etiq:'Regateo leve en mercados nocturnos · tiendas con precio fijo' }
    }},
    { code:'CN', flag:'🇨🇳', tip:{
      ko:{ food:'팁 없음 · 고급 식당·호텔만 소액', taxi:'디디(滴滴) 앱 · 미터 그대로', spa:'팁 없음 · 호텔 정찰제', etiq:'재래시장만 흥정 · 위챗페이·알리페이가 편해요' },
      en:{ food:'No tip · small tip only at upscale restaurants and hotels', taxi:'Use DiDi · pay the meter', spa:'No tip · hotels are fixed price', etiq:'Bargain only at local markets · WeChat Pay and Alipay are easiest' },
      ja:{ food:'チップ不要 · 高級店・ホテルのみ少額', taxi:'DiDi（滴滴）· メーターどおり', spa:'チップ不要 · ホテルは定価', etiq:'市場だけ値切り · WeChat Pay・Alipayが便利' },
      zh:{ food:'不用小费 · 仅高档餐厅和酒店给少量', taxi:'用滴滴 · 按表付费', spa:'不用小费 · 酒店明码标价', etiq:'只在菜市场讲价 · 微信支付、支付宝最方便' },
      th:{ food:'ไม่ต้องให้ทิป · ให้เล็กน้อยเฉพาะร้านหรูและโรงแรม', taxi:'ใช้ DiDi · จ่ายตามมิเตอร์', spa:'ไม่ต้องให้ทิป · โรงแรมราคาตายตัว', etiq:'ต่อราคาเฉพาะตลาดสด · WeChat Pay และ Alipay สะดวกสุด' },
      vi:{ food:'Không tip · chỉ tip nhỏ ở nhà hàng sang và khách sạn', taxi:'Dùng DiDi · trả theo đồng hồ', spa:'Không tip · khách sạn niêm yết giá', etiq:'Chỉ mặc cả ở chợ dân sinh · WeChat Pay và Alipay tiện nhất' },
      es:{ food:'Sin propina · propina pequeña solo en restaurantes caros y hoteles', taxi:'Usa DiDi · paga el taxímetro', spa:'Sin propina · precios fijos en hoteles', etiq:'Regatea solo en mercados locales · WeChat Pay y Alipay son lo más fácil' }
    }},
    { code:'PH', flag:'🇵🇭', tip:{
      ko:{ food:'봉사료 10% 있으면 추가 소액 · 없으면 10%', taxi:'Grab 추천 · 미터 확인', spa:'마사지 50~100페소 · 호텔 20~50페소/일', etiq:'몰은 정찰제 · 시장은 흥정 · 팁 봉투가 흔해요' },
      en:{ food:'Add a little if 10% service charge is included · otherwise 10%', taxi:'Grab is best · check the meter', spa:'50–100 pesos for a massage · 20–50 pesos/day for hotel', etiq:'Fixed prices in malls · bargain in markets · tip envelopes are common' },
      ja:{ food:'サービス料10%があれば少額追加 · なければ10%', taxi:'Grabがおすすめ · メーター確認', spa:'マッサージ50〜100ペソ · ホテル1日20〜50ペソ', etiq:'モールは定価 · 市場は値切り · チップ封筒が一般的' },
      zh:{ food:'已含10%服务费就再给少量 · 没有则给10%', taxi:'推荐Grab · 确认打表', spa:'按摩50~100比索 · 酒店每天20~50比索', etiq:'商场明码标价 · 市场可讲价 · 常给小费信封' },
      th:{ food:'ถ้ามี service charge 10% แล้วให้เพิ่มเล็กน้อย · ถ้าไม่มีให้ 10%', taxi:'แนะนำ Grab · เช็กมิเตอร์', spa:'นวด 50–100 เปโซ · โรงแรมวันละ 20–50 เปโซ', etiq:'ห้างราคาตายตัว · ตลาดต่อราคาได้ · ซองทิปเป็นเรื่องปกติ' },
      vi:{ food:'Nếu đã có 10% phí dịch vụ thì tip thêm chút · chưa có thì 10%', taxi:'Nên dùng Grab · kiểm tra đồng hồ', spa:'Massage 50–100 peso · khách sạn 20–50 peso/ngày', etiq:'Trung tâm thương mại niêm yết giá · chợ mặc cả · phong bì tip phổ biến' },
      es:{ food:'Si ya hay 10% de servicio, añade poco · si no, 10%', taxi:'Mejor Grab · revisa el taxímetro', spa:'50–100 pesos por masaje · 20–50 pesos/día en hotel', etiq:'Precios fijos en centros comerciales · regatea en mercados · se usan sobres para propina' }
    }},
    { code:'SG', flag:'🇸🇬', tip:{
      ko:{ food:'봉사료 10%+세금 포함 · 추가 팁 없음', taxi:'미터 그대로 · 카드 결제 OK', spa:'팁 없음 · 호텔 정찰제', etiq:'흥정 금지(벌금) · 껌 반입 금지 · 지하철 음식 금지' },
      en:{ food:'10% service charge and tax are included · no extra tip', taxi:'Pay the meter · cards are fine', spa:'No tip · hotels are fixed price', etiq:'No bargaining (fined) · no gum · no food on the MRT' },
      ja:{ food:'サービス料10%＋税込み · 追加チップ不要', taxi:'メーターどおり · カード可', spa:'チップ不要 · ホテルは定価', etiq:'値切り禁止（罰金）· ガム持込禁止 · MRT内の飲食禁止' },
      zh:{ food:'含10%服务费和税 · 不用另给小费', taxi:'按表付费 · 可刷卡', spa:'不用小费 · 酒店明码标价', etiq:'禁止讲价（罚款）· 禁带口香糖 · 地铁禁食' },
      th:{ food:'รวม service charge 10% และภาษีแล้ว · ไม่ต้องให้ทิปเพิ่ม', taxi:'จ่ายตามมิเตอร์ · จ่ายบัตรได้', spa:'ไม่ต้องให้ทิป · โรงแรมราคาตายตัว', etiq:'ห้ามต่อราคา (มีค่าปรับ) · ห้ามนำหมากฝรั่งเข้า · ห้ามกินบน MRT' },
      vi:{ food:'Đã gồm 10% phí dịch vụ và thuế · không cần tip thêm', taxi:'Trả theo đồng hồ · trả thẻ được', spa:'Không tip · khách sạn niêm yết giá', etiq:'Cấm mặc cả (bị phạt) · cấm mang kẹo cao su · cấm ăn trên MRT' },
      es:{ food:'Incluye 10% de servicio e impuestos · sin propina extra', taxi:'Paga el taxímetro · se puede pagar con tarjeta', spa:'Sin propina · precios fijos en hoteles', etiq:'Prohibido regatear (multa) · prohibido el chicle · no comer en el MRT' }
    }},
    { code:'US', flag:'🇺🇸', tip:{
      ko:{ food:'18~20% 필수 (세전 기준)', taxi:'15~20% · 카드로도 팁 입력', spa:'마사지 15~20% · 호텔 2~5달러/일', etiq:'정찰제 · 계산서에 팁 칸이 있어요' },
      en:{ food:'18–20% expected (before tax)', taxi:'15–20% · tip even when paying by card', spa:'15–20% for a massage · 2–5 dollars/day for hotel', etiq:'Fixed prices · the bill has a tip line' },
      ja:{ food:'18〜20%が必須（税抜基準）', taxi:'15〜20% · カードでもチップ入力', spa:'マッサージ15〜20% · ホテル1日2〜5ドル', etiq:'定価 · 会計にチップ欄がある' },
      zh:{ food:'必须18~20%（按税前）', taxi:'15~20% · 刷卡也要填小费', spa:'按摩15~20% · 酒店每天2~5美元', etiq:'明码标价 · 账单上有小费栏' },
      th:{ food:'ต้องให้ 18–20% (คิดก่อนภาษี)', taxi:'15–20% · จ่ายบัตรก็ต้องใส่ทิป', spa:'นวด 15–20% · โรงแรมวันละ 2–5 ดอลลาร์', etiq:'ราคาตายตัว · ใบเสร็จมีช่องทิป' },
      vi:{ food:'Bắt buộc 18–20% (trước thuế)', taxi:'15–20% · trả thẻ vẫn phải ghi tip', spa:'Massage 15–20% · khách sạn 2–5 USD/ngày', etiq:'Giá niêm yết · hóa đơn có dòng tip' },
      es:{ food:'Se espera 18–20% (antes de impuestos)', taxi:'15–20% · también al pagar con tarjeta', spa:'15–20% por masaje · 2–5 dólares/día en hotel', etiq:'Precios fijos · la cuenta tiene línea de propina' }
    }},
    { code:'EU', flag:'🇪🇺', tip:{
      ko:{ food:'5~10% 또는 반올림 · 봉사료 포함이면 그대로', taxi:'10% 또는 반올림', spa:'호텔 1~2유로 · 마사지 10%', etiq:'정찰제 · 들어갈 때 인사 · 조용히' },
      en:{ food:'5–10% or round up · nothing extra if service is included', taxi:'About 10% or round up', spa:'1–2 euros for hotel · 10% for massage', etiq:'Fixed prices · say hello when entering · keep your voice down' },
      ja:{ food:'5〜10%か切り上げ · サービス料込みならそのまま', taxi:'10%か切り上げ', spa:'ホテル1〜2ユーロ · マッサージ10%', etiq:'定価 · 入店時に挨拶 · 静かに' },
      zh:{ food:'5~10%或向上取整 · 含服务费就不另给', taxi:'10%或向上取整', spa:'酒店1~2欧元 · 按摩10%', etiq:'明码标价 · 进门打招呼 · 保持安静' },
      th:{ food:'5–10% หรือปัดเศษ · ถ้ารวม service แล้วไม่ต้องเพิ่ม', taxi:'ประมาณ 10% หรือปัดเศษ', spa:'โรงแรม 1–2 ยูโร · นวด 10%', etiq:'ราคาตายตัว · ทักทายเมื่อเข้า · พูดเบา ๆ' },
      vi:{ food:'5–10% hoặc làm tròn · đã gồm phí dịch vụ thì thôi', taxi:'Khoảng 10% hoặc làm tròn', spa:'Khách sạn 1–2 euro · massage 10%', etiq:'Giá niêm yết · chào khi vào · nói nhỏ' },
      es:{ food:'5–10% o redondear · nada extra si el servicio está incluido', taxi:'Un 10% o redondear', spa:'1–2 euros en hotel · 10% en masaje', etiq:'Precios fijos · saluda al entrar · habla bajo' }
    }},
    { code:'KR', flag:'🇰🇷', tip:{
      ko:{ food:'팁 없음 · 계산은 카드로 대부분 OK', taxi:'미터 그대로 · 카드 결제 OK', spa:'팁 없음', etiq:'흥정 없음 · 정찰제 · 식당 주문은 테이블에서' },
      en:{ food:'No tip · cards work almost everywhere', taxi:'Pay the meter · cards are fine', spa:'No tip', etiq:'No bargaining · fixed prices · order at the table' },
      ja:{ food:'チップ不要 · ほぼカード可', taxi:'メーターどおり · カード可', spa:'チップ不要', etiq:'値切りなし · 定価 · 注文はテーブルで' },
      zh:{ food:'不用小费 · 几乎都能刷卡', taxi:'按表付费 · 可刷卡', spa:'不用小费', etiq:'不讲价 · 明码标价 · 在桌上点餐' },
      th:{ food:'ไม่ต้องให้ทิป · จ่ายบัตรได้เกือบทุกที่', taxi:'จ่ายตามมิเตอร์ · จ่ายบัตรได้', spa:'ไม่ต้องให้ทิป', etiq:'ไม่ต่อราคา · ราคาตายตัว · สั่งอาหารที่โต๊ะ' },
      vi:{ food:'Không tip · hầu như trả thẻ được', taxi:'Trả theo đồng hồ · trả thẻ được', spa:'Không tip', etiq:'Không mặc cả · giá niêm yết · gọi món tại bàn' },
      es:{ food:'Sin propina · se paga con tarjeta casi en todas partes', taxi:'Paga el taxímetro · se puede pagar con tarjeta', spa:'Sin propina', etiq:'No se regatea · precios fijos · se pide en la mesa' }
    }}
  ];

  try{ if(typeof window !== "undefined"){ window.HUB_TIPS = HUB_TIPS; if(window.jbTravelHub) window.jbTravelHub.tips = HUB_TIPS; } }catch(e){}
  try{ if(typeof window !== "undefined") window.jb290Loaded && window.jb290Loaded("tips"); }catch(e){}
