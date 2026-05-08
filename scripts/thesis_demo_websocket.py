from fastapi import FastAPI, WebSocket
import asyncio
import json

app = FastAPI()

# Giả lập một Event Bus đơn giản
async def run_lit_trend_pipeline(websocket: WebSocket, url: str):
    # Phát sự kiện 1: Khởi tạo
    await websocket.send_text(json.dumps({
        "event": "TASK_ASSIGNED",
        "agent": "Orchestrator",
        "message": f"Đã tiếp nhận URL: {url}. Đang phân công cho Researcher Agent...",
        "progress": 10
    }))
    await asyncio.sleep(2) # Giả lập thời gian cào dữ liệu

    # Phát sự kiện 2: Thu thập dữ liệu xong
    await websocket.send_text(json.dumps({
        "event": "DATA_READY",
        "agent": "Researcher",
        "message": "Trích xuất thành công 50 chương và 1,200 bình luận.",
        "progress": 40
    }))
    await asyncio.sleep(2) # Giả lập thời gian LLM phân tích

    # Phát sự kiện 3: Mô phỏng vòng lặp Debate (Kiểm tra chéo)
    await websocket.send_text(json.dumps({
        "event": "DEBATE_TRIGGERED",
        "agent": "Forecaster",
        "message": "⚠️ CẢNH BÁO: Phân tích thể loại mơ hồ. Kích hoạt Debate Cycle với Analyzer!",
        "progress": 60,
        "is_warning": True
    }))
    await asyncio.sleep(3) # Giả lập thời gian Agent cãi nhau

    # Phát sự kiện 4: Đạt đồng thuận và tính điểm
    await websocket.send_text(json.dumps({
        "event": "ANALYSIS_COMPLETE",
        "agent": "Report",
        "message": "✅ Đạt đồng thuận: Thể loại Sảng văn Tu tiên. Điểm CPS: 8.2 (Hạng A).",
        "progress": 100
    }))

@app.websocket("/ws/analyze")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    try:
        # Nhận URL tác phẩm từ Frontend gửi lên
        data = await websocket.receive_text()
        request_data = json.loads(data) # Đã sửa JSON.parse thành json.loads để chạy được trên Python
        
        # Kích hoạt luồng chạy hệ thống đa tác nhân
        await run_lit_trend_pipeline(websocket, request_data.get("url"))
        
    except Exception as e:
        print(f"Lỗi kết nối: {e}")
    finally:
        await websocket.close()
