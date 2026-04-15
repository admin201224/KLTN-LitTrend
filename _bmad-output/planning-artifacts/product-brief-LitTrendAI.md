---
title: "Product Brief: LitTrend AI"
status: "complete"
created: "2026-04-08T15:00:00"
updated: "2026-04-08T15:15:00"
inputs: 
  - technical-multi-agent-literature-trend-analyzer-research-2026-04-07.md
  - user_brain_dump
---

# Product Brief: LitTrend AI (Multi-Agent Literature Forecaster)

## Executive Summary

**LitTrend AI** là một hệ thống "Ban biên tập thông minh" vận hành dựa trên kiến trúc Đa tác tử (Multi-Agent Systems), được thiết kế để phân tích xu hướng và dự phóng tiềm năng thương mại của các tác phẩm văn học mạng (IP - Intellectual Property). 

Bằng cách chuyển đổi từ hội thoại LLM tuyến tính sang kiến trúc đồ thị điều phối các Agent chuyên trách, LitTrend AI có khả năng đọc hiểu lượng lớn văn bản, phân tích dữ liệu thị trường và cung cấp đánh giá tiềm năng đầu tư một cách khách quan nhất. Dự án vừa là một sản phẩm B2B B2B SaaS cho các nhà xuất bản, vừa là một công trình mang tính hàn lâm với thiết kế kiến trúc chuẩn mực để bảo vệ Đồ án/Khóa Luận Tốt Nghiệp đạt điểm tuyệt đối.

## The Problem

Các Giám đốc thu mua IP tại các nhà xuất bản, xưởng phim, hay studio truyện tranh đang phải đối mặt với một vấn đề mang tính thời điểm:
1. **Quá tải văn bản:** Việc đọc và đánh giá theo cách thủ công hàng vạn bộ truyện mạng là bất khả thi.
2. **Độ trễ thời cơ:** Khi một bộ truyện nổi lên bảng xếp hạng, giá mua bản quyền của nó đã tăng đột biến. Việc nhận diện được "tiềm năng tàng hình" ở giai đoạn sớm phụ thuộc quá nhiều vào cảm tính của biên tập viên.
3. **Ảo giác của AI truyền thống (Hallucination):** Việc ném cả một bộ tiểu thuyết vào ChatGPT thường dẫn đến "tràn bộ nhớ" (token limit) hoặc hệ thống đưa ra nhận định sai lầm do lý luận tuyến tính bị đứt gãy.

## The Solution

LitTrend AI giải quyết vấn đề này thông qua trải nghiệm Tự động hóa Phân tích Cục bộ. Thay vì tạo ra một cỗ máy cào dữ liệu toàn bộ internet (quá rủi ro và tốn kém), hệ thống cho phép người dùng **nhập một đường link hoặc văn bản của bộ truyện cụ thể**. 

Ngay lập tức, một đội ngũ AI Agent (Nhân viên cào dữ liệu, Chuyên viên phân tích văn học, Chuyên gia dự báo kinh tế) sẽ được kích hoạt, chia nhỏ văn bản, đọc hiểu, phân tích chéo và xuất ra một Báo cáo phân tích chuyên sâu về: motif cốt truyện, xu hướng từ khóa, và tiềm năng thương mại hóa. Quá trình vài ngày được rút ngắn xuống còn vài phút.

## What Makes This Different (Unfair Advantage)

Dự án sở hữu 3 điểm sáng công nghệ vượt trội so với các công cụ điểm báo hiện có (rất quan trọng để bảo vệ trước Hội đồng chấm thi):

1. **Cơ chế Thảo luận Chéo (Cyclic Logic):** Thiết kế điểm nhấn của hệ thống. Các tác tử (Agents) không chỉ giao tiếp một chiều, mà có khả năng tranh luận và "kiểm tra chéo" kết quả phân tích của nhau nhờ LangGraph/CrewAI, giúp loại bỏ hoàn toàn các nhận định cảm tính hoặc ảo giác (hallucination).
2. **Cỗ máy thời gian dữ liệu (Time Travel Workflow):** Người dùng có khả năng quay ngược lại các bước trước đó trong luồng xử lý của hệ thống, điều chỉnh tham số LLM và chạy lại dự báo mà không phải phân tích lại từ đầu.
3. **Tối ưu chi phí (Model Tiering & Token Budgets):** Trả lời hoàn hảo câu hỏi lớn nhất khi làm AI: "Làm sao quản lý chi phí?". Hệ thống tự động phân loại mô hình nhỏ (SLM) cho các thao tác trích xuất cơ bản và mô hình lớn (Frontier LLM) cho các phân tích vĩ mô, tiết kiệm tối đa ngân sách.

## Who This Serves

- **Primary User:** Các chuyên viên đánh giá IP (IP Acquisition Managers) tại các nhà xuất bản, xưởng phim chuyển thể cần ra quyết định mua bản quyền nhanh với dữ liệu bảo chứng.
- **Academic Audience:** Hội đồng Giảng viên đánh giá Khóa Luận (Hệ thống cung cấp giao diện Debug và Tracing minh bạch thông qua LangSmith để thể hiện rõ quá trình tư duy của AI).

## Success Criteria

1. **Hiệu suất & Tính chính xác:** Tốc độ phân tích một văn bản 50.000 từ hoàn thành dưới 5 phút. Nội dung phân tích có luận điểm rõ ràng, không bị ảo giác.
2. **Khả năng làm chủ Kiến trúc:** Minh họa thành công luồng xử lý đồ thị (State Graph) và thảo luận chéo (Cyclic Logic) trong buổi Demo.
3. **Mức độ hoàn thiện (MVP):** Giao diện (Dashboard) mượt mà, dễ hiểu và chức năng xuất báo cáo chuyên nghiệp (PDF/CSV).

## Scope (MVP)
*Để đảm bảo tính khả thi cao nhất trong khuôn khổ nguồn lực hiện tại:*

- **In Scope:** 
  - Một Web Dashboard hiện đại có thanh Input link truyện/file text.
  - Hệ thống Backend Multi-Agent chạy ngầm với ít nhất 3 roles: Scraper, Analyzer, Forecaster.
  - Áp dụng thành công LangGraph với cơ chế Cyclic Logic và giới hạn vòng lặp thuật toán.
  - Hiển thị tiến trình làm việc của Agents theo thời gian thực (rất quan trọng cho Demo).
  - Xuất báo cáo Executive Summary (văn bản/đồ thị).
- **Out of Scope (Gác lại cho Tương lai):** 
  - Tự động cào dữ liệu liên tục toàn cầu (Continuous Crawling) mà không có input từ người dùng.
  - Phân tích đa phương tiện (Video/Audio).

## Vision
Khởi đầu là một công cụ phân tích văn bản chuyên sâu (MVP). Nếu thành công, dự án sẽ mở rộng thành một Nền tảng Định giá & Giao dịch Bản quyền (IP Trading Platform) kết nối trực tiếp tác giả với nhà đầu tư thông qua hệ thống định giá AI theo thời gian thực.
