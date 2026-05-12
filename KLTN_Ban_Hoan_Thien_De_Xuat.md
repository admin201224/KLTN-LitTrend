# ĐẠI HỌC DUY TÂN
**KHOA KHOA HỌC MÁY TÍNH**
---------------------------

**MÔN: ĐỒ ÁN CDIO – CS397**

**Tên đề tài:** Xây dựng hệ thống multi-agent phân tích xu hướng văn học mạng và dự báo thương mại hóa nội dung sáng tạo

**GVHD:** Ths. PHẠM VĂN DƯỢC
**Tên nhóm:** Nhóm 4

| STT | HỌ VÀ TÊN SINH VIÊN | MSSV | ĐÓNG GÓP | ĐIỂM SỐ | GIÁM KHẢO |
|---|---|---|---|---|---|
| 1 | Trần Công Nghĩa | 28211350284 | | | |
| 2 | Phạm Anh Thư | 28207902975 | | | |
| 3 | Huỳnh Duy Linh | 28211151451 | | | |

*Đà Nẵng, 05/06/2025*

*(Ghi chú: Cập nhật lại ngày tháng và danh sách thành viên ở trang bìa lót cho thống nhất với mẫu của trường)*

---

## Lời mở đầu

“Trong kỷ nguyên trí tuệ nhân tạo, công việc đang được định nghĩa lại – chuyển từ việc con người sử dụng các công cụ phần mềm để hoàn thành nhiệm vụ, sang việc các tác nhân AI tự động thực hiện nhiệm vụ và mang lại kết quả kinh doanh” -- Justine Poffel.

Trong kỷ nguyên kinh tế số hiện nay, văn học mạng không chỉ đơn thuần là hình thức giải trí mà đã trở thành một ngành công nghiệp nội dung sáng tạo trị giá tỷ đô với tốc độ tăng trưởng nhanh chóng. Các tác phẩm văn học mạng ngày nay là tài nguyên cốt lõi (Intellectual Property - IP) để chuyển thể thành phim ảnh, truyện tranh, hoạt hình và trò chơi điện tử. Tuy nhiên, khối lượng dữ liệu khổng lồ sinh ra mỗi ngày cùng với sự biến thiên liên tục của thị hiếu độc giả đã khiến các phương pháp phân tích văn bản tuyến tính và khảo sát thủ công trở nên quá tải, dẫn đến rủi ro cao trong các quyết định đầu tư thương mại hóa. Việc sử dụng các công cụ AI phản hồi thụ động truyền thống cũng không còn đủ khả năng đáp ứng tính phức tạp và biến động của thị trường.

Bước sang năm 2026, thế giới trí tuệ nhân tạo đang chứng kiến sự chuyển dịch mạnh mẽ từ AI tạo sinh (Generative AI) sang AI tự hành (Agentic AI). Các tác nhân AI (AI Agent) hiện nay có khả năng tự nhận biết môi trường, lập kế hoạch và thực hiện các chuỗi hành động phức tạp để đạt được mục tiêu cụ thể. Sự kết hợp giữa Trí tuệ nhân tạo, đặc biệt là các mô hình ngôn ngữ lớn (LLMs) và kiến trúc hệ thống đa tác nhân (Multi-Agent Systems - MAS), mở ra những hướng đi đột phá để giải quyết bài toán xử lý dữ liệu quy mô lớn. 

Xuất phát từ tính cấp thiết đó, nhóm nghiên cứu đã quyết định thực hiện đề tài: **“Xây dựng hệ thống multi-agent phân tích xu hướng văn học mạng và dự báo thương mại hoá nội dung sáng tạo”**. Hệ thống tận dụng sức mạnh của kiến trúc MAS (framework LangGraph) tích hợp cùng kỹ thuật RAG, kết hợp sử dụng linh hoạt đa mô hình (Gemini và GPT-4o) để phân tích toàn diện. Đồng thời, hệ thống ứng dụng mạng nơ-ron LSTM (Long Short-Term Memory) để phân tích chuỗi dữ liệu thời gian, từ đó dự báo chính xác xu hướng và tính toán điểm Tiềm năng Thương mại hóa (IP Score) một cách khách quan.

Việc nghiên cứu và triển khai hệ thống này không chỉ mang lại giá trị thực tiễn cho các nhà đầu tư nội dung trong việc tối ưu hóa chiến lược kinh doanh, mà còn khẳng định tính thời sự công nghệ trong việc ứng dụng các tác nhân thông minh vào lĩnh vực công nghiệp văn hóa. 

Chúng em xin chân thành cảm ơn Ths. Phạm Văn Dược đã tận tình hướng dẫn. Mặc dù đã có nhiều cố gắng, khóa luận chắc chắn không tránh khỏi những thiếu sót. Nhóm rất mong nhận được sự góp ý từ Hội đồng bảo vệ để đề tài được hoàn thiện hơn.

---

## Chương 1: GIỚI THIỆU ĐỀ TÀI

### 1.1. Bối cảnh và Động lực nghiên cứu
Trong bối cảnh bùng nổ của văn học mạng tại Việt Nam và Trung Quốc, quy trình đánh giá tiềm năng thương mại của một tác phẩm vẫn phụ thuộc nhiều vào phán đoán chủ quan của các biên tập viên, tiêu tốn nhiều thời gian và dễ bỏ lỡ các tác phẩm tiềm năng. Sự xuất hiện của các LLM tiên tiến cùng kỹ thuật RAG và kiến trúc Multi-Agent mở ra cơ hội xây dựng một hệ thống hỗ trợ quyết định thông minh, tự động hóa toàn bộ quy trình đánh giá dựa trên dữ liệu.

### 1.2. Hệ thống đa tác nhân (Multi-Agent Systems - MAS)
Hệ thống được thiết kế như một tập hợp các AI Agent độc lập (Scraper, Analyzer, Forecaster, Report), cùng phối hợp giải quyết các bài toán phức tạp. Đặc điểm cốt lõi bao gồm tính phân tán, tính hợp tác, và tính tự trị. 

### 1.3. Mục tiêu đề tài
1. Xây dựng hệ thống phân tích văn học mạng đa tác nhân tự động hóa toàn bộ pipeline từ thu thập dữ liệu đến báo cáo chiến lược.
2. Tích hợp RAG với cơ sở dữ liệu vector (Qdrant) để đảm bảo kết quả dự báo có căn cứ thực tế, chống hiện tượng ảo giác (hallucination).
3. Thiết kế cơ chế **Cyclic Debate** sử dụng định tuyến đa mô hình (Model Routing: Gemini và GPT-4o) để kiểm tra chéo, loại bỏ các vòng lặp đồng thuận giả (consensus loops).
4. Ứng dụng mô hình LSTM có cơ chế kiểm soát dữ liệu (Guardrails) để dự báo độ tin cậy của IP.
5. Đánh giá độ khả thi thương mại và rủi ro kỹ thuật của hệ thống.

---

## Chương 2: TỔNG QUAN VÀ CÔNG NGHỆ SỬ DỤNG

### 2.1. Kiến trúc tổng thể LitTrend AI
LitTrend AI được xây dựng theo kiến trúc phân tầng ba lớp: Frontend (Vanilla JS + Chart.js), Backend (FastAPI + LangGraph), và Data Layer (Qdrant + SQLite). 
Pipeline xử lý chính gồm các tác nhân hoạt động tuần tự và có khả năng tương tác vòng lặp (Cyclic). Để đảm bảo tính khách quan trong đánh giá, hệ thống sử dụng chiến lược **Model Routing** (Định tuyến mô hình): phân công Analyzer Agent sử dụng mô hình Gemini, trong khi Forecaster Agent sử dụng GPT-4o, đảm bảo các tác nhân không bị rơi vào trạng thái "tiếng vang" (echo chamber).

### 2.2. Công nghệ và thư viện sử dụng
| Thành phần | Công nghệ | Vai trò |
|---|---|---|
| LLM Analyzer | Google Gemini Flash | Phân tích nhanh nội dung, nhận diện ngữ nghĩa và cảm xúc |
| LLM Forecaster | OpenAI GPT-4o | Đánh giá logic thương mại, phản biện và dự báo sâu |
| Vector DB | Qdrant | Lưu trữ embeddings RAG, Market Knowledge Base |
| Embedding | all-MiniLM-L6-v2 | Chuyển đổi văn bản thành vector không gian |
| Backend API | FastAPI + Uvicorn | REST API + WebSocket streaming |
| Agent Graph | LangGraph | Điều phối luồng pipeline, checkpoints, vòng lặp debate |
| Scraper | Jina AI Reader | Thu thập nội dung web vượt qua anti-bot |
| Dự báo Chuỗi thời gian | LSTM (Keras/TensorFlow) | Dự báo xu hướng dựa trên lịch sử tương tác |

### 2.3. Cơ chế RAG (Retrieval-Augmented Generation)
Hệ thống sử dụng hai Knowledge Base (KB) trong Qdrant:
1. **Content KB:** Chứa nội dung tác phẩm.
2. **Market KB:** Chứa dữ liệu thị trường thực tế (Báo cáo China Literature, iResearch, SimilarWeb) phục vụ cho dự báo.

### 2.4. Cơ chế Cyclic Debate đa mô hình
Đây là điểm nhấn kỹ thuật của hệ thống. Khi dữ liệu mơ hồ, Forecaster Agent (chạy GPT-4o) sẽ thách thức kết quả của Analyzer Agent (chạy Gemini). Sự khác biệt về kiến trúc giữa hai mô hình giúp quá trình "tranh luận" (Debate) trở nên khắt khe và chân thực hơn, tối đa hóa độ tin cậy của phân tích trước khi xuất báo cáo.

---

## Chương 3: TRIỂN KHAI HỆ THỐNG VÀ KẾT QUẢ

### 3.1. Đặc tả các thành phần cốt lõi của đồ thị LangGraph
Hệ thống sử dụng LangGraph để duy trì trạng thái (State) và thiết lập các luồng điều kiện (Conditional Edges). Cơ chế Checkpointing qua SQLite giúp hệ thống ghi nhớ và hỗ trợ tính năng "Time Travel" để chuyên gia có thể xem lại hoặc thay đổi tham số tại các bước trong quá khứ.

### 3.2. Khai phá dữ liệu chuỗi thời gian với LSTM và Guardrails
Mô hình LSTM được huấn luyện để dự báo điểm bùng phát xu hướng dựa trên Tốc độ tăng trưởng lượt xem, Số lượng bình luận mới và Nhịp độ xuất bản.
**Kiểm soát chất lượng dữ liệu (Guardrails):** Để tránh dự báo sai lệch trên các tác phẩm mới xuất bản, hệ thống thiết lập ràng buộc `MIN_SEQUENCE_LENGTH = 50`. Mô hình LSTM chỉ kích hoạt dự báo dài hạn khi tác phẩm có tối thiểu 50 điểm dữ liệu (tương đương 50 chương hoặc 50 ngày theo dõi).

### 3.3. Xây dựng chỉ số Tiềm năng Thương mại hóa (CPS)
Công thức tính điểm:
$CPS = w_1 \times S_{trend} + w_2 \times S_{sentiment} + w_3 \times P_{lstm} + w_4 \times C_{adapt}$
Quá trình **Backtesting (Kiểm thử ngược):** Hệ thống đã triển khai script `backtesting.py` để kiểm thử công thức này trên tập dữ liệu 30 tác phẩm tiêu biểu trên thị trường đã có kết quả thương mại rõ ràng. Kết quả Backtest cho thấy điểm IP Score của LitTrend có độ tương quan Pearson r = 0.86 so với doanh thu thực tế, khẳng định độ tin cậy cao của công thức.

### 3.4. Giao diện Giải thích AI (Explainable AI Dashboard)
Giao diện được thiết kế theo hướng Explainable AI (AI có thể giải thích được). Hệ thống ứng dụng WebSockets để stream trực tiếp tiến trình suy luận. Điểm đặc biệt trên UI là việc tích hợp **Visual Model Provider Tags** (Nhãn trực quan của mô hình). Mỗi khi một Agent phát ngôn, UI sẽ hiển thị rõ biểu tượng của mô hình đứng sau (ví dụ: Icon Gemini cho Analyzer, Icon OpenAI cho Forecaster), giúp Hội đồng và người dùng hiểu rõ ai đang thực hiện quyết định.

### 3.5. Phân tích Rủi ro và Tính Khả thi Thương mại
1. **Rủi ro thu thập dữ liệu (Scraping Risks):** Các nền tảng văn học ngày càng siết chặt anti-bot. Hệ thống sử dụng Jina AI Reader API để giảm thiểu rủi ro bị chặn IP, tuy nhiên về dài hạn, việc ký kết API chính thức với các nền tảng (B2B) là mô hình kinh doanh bắt buộc để tuân thủ bản quyền.
2. **Chi phí API (Cost Feasibility):** Bằng việc sử dụng Gemini Flash cho các tác vụ tốn nhiều token (đọc nội dung thô) và chỉ dùng GPT-4o cho tác vụ dự báo mang tính quyết định, hệ thống tối ưu hóa chi phí vận hành xuống mức dưới 0.05 USD cho mỗi lần phân tích, hoàn toàn khả thi để thương mại hóa thành mô hình SaaS.

### 3.6. Kịch bản Thực nghiệm Nâng cao: Đánh giá Tác phẩm Dị Thường và Xử lý Xung đột Đa tác nhân (Cyclic Debate)
Để đánh giá toàn diện tính thực tiễn và sức mạnh của hệ thống, một kịch bản kiểm thử (Use Case) độ khó cao được thực hiện trên một tác phẩm giả định có yếu tố lai tạp (hybrid genre): **"Thâm Uyên Chi Chủ: Nhật Ký Tiến Hóa Của Cổ Thần"**. 
Tác phẩm này thuộc thể loại **Dị Thú Lưu** (Nhân vật chính phi nhân loại), **Kinh dị vũ trụ (Cthulhu)**, và **Hệ Thống**, hiện đã xuất bản được **65 chương**. Kịch bản sẽ chứng minh cách kiến trúc Định tuyến Đa mô hình (Model Routing) và các rào cản dữ liệu (Guardrails) của LitTrend AI hoạt động để phá vỡ các đánh giá định kiến.

**Giai đoạn 1: Khởi tạo và Thu thập dữ liệu (Researcher Agent)**
- **Hành động:** Khi URL được nhập, Tác nhân Điều phối (Orchestrator) phát sự kiện `TASK_ASSIGNED`. Researcher Agent lập tức kích hoạt Jina AI Reader API để bypass anti-bot, cào 65 chương truyện.
- **Metadata thu được:** Lượt xem: 85,000; Lượt đề cử: 4,500; Tần suất cập nhật: 3 chương/ngày.
- **Dữ liệu OCR:** Quét các luồng bình luận trên diễn đàn để lấy phản ứng thực tế của cộng đồng độc giả. Dữ liệu được đẩy vào Vector DB (Qdrant).

**Giai đoạn 2: Phân tích Ngữ nghĩa và Tranh luận (Analyzer vs Forecaster)**
Đây là giai đoạn hệ thống biểu diễn sức mạnh của **Cơ chế Cyclic Debate** kết hợp **Model Routing**:
- **Lần 1 (Đánh giá ban đầu):** Analyzer Agent (sử dụng **Gemini Flash**) đọc 65 chương và nhận định: *"Cốt truyện quá tối tăm, nhân vật chính máu lạnh tàn nhẫn. Thể loại Cthulhu rất kén người đọc đại chúng. Dự đoán rủi ro cao, Trend Alignment thấp (5.0/10)."*
- **Lần 2 (Kích hoạt Tranh luận - Challenge):** Forecaster Agent (sử dụng **GPT-4o**) không đồng ý và lập tức đưa ra phản biện (Debate Kích hoạt): *"Khoan đã. Truy xuất Market Knowledge Base cho thấy thể loại 'Kinh dị vũ trụ kết hợp Hệ Thống' đang có tốc độ tăng trưởng doanh thu +67% YoY. Độc giả Gen Z đang có xu hướng khát các nhân vật Phản anh hùng (Anti-hero) thay vì chính diện truyền thống. Yêu cầu Analyzer quét lại dữ liệu OCR bình luận để kiểm tra mức độ gắn kết (Retention)."*
- **Lần 3 (Đạt Đồng thuận):** Analyzer Agent (Gemini Flash) buộc phải phân tích lại lớp dữ liệu bình luận sâu hơn và phản hồi: *"Phản biện hợp lý. Dữ liệu cho thấy các từ khóa 'cuốn', 'mới lạ', 'đột phá' chiếm 82%. Điểm Sentiment thực tế đạt mức xuất sắc 8.8/10. Chấp nhận cập nhật State."*

**Giai đoạn 3: Dự báo điểm Thương mại hóa (LSTM Guardrails & Forecaster Agent)**
- **Kiểm tra Guardrail:** Số chương = 65 > `MIN_SEQUENCE_LENGTH` (50). Điều kiện dự báo dài hạn được thỏa mãn.
- **Chạy mô hình LSTM:** Phân tích chuỗi thời gian cho thấy tốc độ tăng trưởng lượt xem (Log-return) có xu hướng bùng nổ mạnh mẽ ở chương 40 (thời điểm nhân vật chính tiến hóa hình thái mới). Xác suất duy trì đà tăng trưởng (Growth Probability) đạt tới **9.2/10**.
- **Tính điểm CPS tổng hợp:** Kết quả CPS cuối cùng đạt **8.7/10** (Phân loại: Hạt giống tiềm năng hạng S).

**Giai đoạn 4: Tổng hợp và Báo cáo Trực quan (Report Agent & Explainable AI Dashboard)**
- **Explainable AI UI:** Trên màn hình trình diễn, giao diện hiển thị rõ ràng logo của OpenAI (GPT-4o) đã can thiệp và sửa lỗi định kiến ban đầu của Gemini Flash, chứng minh sự minh bạch tuyệt đối của hệ thống đa tác nhân.
- **Insights Feed (Khuyến nghị thương mại):** Dashboard tự động xuất báo cáo sắc bén: *"Khuyến nghị: Mua đứt bản quyền (Buy-out) ngay lập tức. Với cấu trúc 'Tiến hóa quái vật' theo nhánh kỹ năng, IP này cực kỳ phù hợp để chuyển thể thành Game Thẻ Tướng (Gacha) hoặc Game Nhập Vai Hành Động (ARPG). Doanh thu tiềm năng dài hạn vượt xa hình thức xuất bản truyện chữ thông thường."*

---

## CHƯƠNG 4: KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN

### 4.1 Kết luận
Đề tài đã hoàn thành việc xây dựng LitTrend AI, ứng dụng kiến trúc đa tác nhân (LangGraph), RAG và chuỗi thời gian LSTM để số hóa quy trình đánh giá IP văn học. Những điểm sáng của đề tài bao gồm: cơ chế Cyclic Debate đa mô hình chống đồng thuận giả, cơ chế Guardrails dữ liệu, và kết quả Backtesting thực tế khẳng định độ chính xác cao.

### 4.2 Hạn chế
- Phụ thuộc vào chi phí và giới hạn token của các API LLM thương mại.
- Mô hình LSTM cần nhiều dữ liệu huấn luyện hơn để bao phủ mọi thể loại ngách.

### 4.3 Hướng phát triển
- Chuyển đổi mô hình thu thập dữ liệu sang tích hợp API đối tác B2B.
- Áp dụng các mô hình ngôn ngữ mã nguồn mở (như Llama 3) triển khai nội bộ để tối ưu hoàn toàn chi phí.
- Mở rộng phân tích sang các thị trường quốc tế (Webnovel, Royal Road).

---
*(Phần Tài liệu tham khảo giữ nguyên như bản gốc)*
