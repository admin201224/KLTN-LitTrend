import numpy as np
import pandas as pd
import torch

# ── Constants ──────────────────────────────────────────────────────────────────
MIN_SEQUENCE_LENGTH = 50  # Tối thiểu 50 data points để LSTM đáng tin cậy
# Lý do: với chuỗi ngắn hơn, MAE/MSE sai số rất cao do LSTM chưa học được
# quy luật biến động dài hạn. Xem phân tích tại scripts/lstm_error_analysis.py


class LSTMSequenceTooShortError(ValueError):
    """Raise khi chuỗi dữ liệu không đủ dài để LSTM dự báo đáng tin cậy."""
    pass


class LitTrendDataProcessor:
    def __init__(self):
        # Lưu trữ giá trị trung bình (mu) và độ lệch chuẩn (sigma) để chuẩn hóa
        self.mean = None
        self.std = None

    def check_sequence_viability(self, df: pd.DataFrame) -> tuple[bool, str]:
        """
        Kiểm tra xem chuỗi dữ liệu có đủ dài để LSTM dự báo đáng tin cậy không.

        Returns:
            (True, "OK") nếu đủ dữ liệu
            (False, thông báo lỗi) nếu chuỗi quá ngắn

        Lý do ngưỡng MIN_SEQUENCE_LENGTH = 50:
        - Thực nghiệm (xem scripts/lstm_error_analysis.py) cho thấy:
          * n < 20:  MAE > 0.45 (sai số rất cao, không tin cậy)
          * n < 50:  MAE > 0.25 (sai số cao, chỉ mang tính tham khảo)
          * n >= 50: MAE < 0.15 (sai số chấp nhận được)
          * n >= 100: MAE < 0.10 (tốt)
        - Với tác phẩm < 50 chương/ngày data, nên dùng statistical baseline
          thay vì LSTM để tránh overfitting.
        """
        n = len(df.dropna())
        if n < MIN_SEQUENCE_LENGTH:
            msg = (
                f"Chuỗi dữ liệu quá ngắn (n={n} < {MIN_SEQUENCE_LENGTH}). "
                f"LSTM không đáng tin cậy với ít hơn {MIN_SEQUENCE_LENGTH} điểm dữ liệu. "
                f"Khuyến nghị: dùng statistical baseline (moving average) cho tác phẩm "
                f"dưới {MIN_SEQUENCE_LENGTH} chương/ngày theo dõi."
            )
            return False, msg
        return True, "OK"

    def prepare_lstm_inputs(self, df: pd.DataFrame):
        """
        Input: DataFrame chứa các cột thô thu thập từ Scraper Agent theo thời gian:
        - 'views': Tổng lượt xem (V_t)
        - 'comments': Tổng số bình luận (C_t)
        - 'words': Tổng số chữ hoặc chương (W_t)
        - 'delta_t': Khoảng thời gian giữa các lần quét (ví dụ: 1 ngày)

        Raises:
            LSTMSequenceTooShortError: nếu chuỗi dữ liệu < MIN_SEQUENCE_LENGTH
        """
        # ── Guard: kiểm tra độ dài chuỗi trước khi xử lý ─────────────────────
        viable, msg = self.check_sequence_viability(df)
        if not viable:
            raise LSTMSequenceTooShortError(msg)

        # 1. Tốc độ tăng trưởng lượt xem: v_t = ln(V_t) - ln(V_{t-1})
        # Dùng log1p (tức là log(1+x)) để tránh lỗi toán học nếu lượt xem bằng 0
        df['v_t'] = np.log1p(df['views']) - np.log1p(df['views'].shift(1))

        # 2. Số lượng bình luận mới: c_t = C_t - C_{t-1}
        df['c_t'] = df['comments'].diff()

        # 3. Nhịp độ xuất bản: p_t = (W_t - W_{t-1}) / delta_t
        df['p_t'] = df['words'].diff() / df['delta_t']

        # Bỏ qua dòng dữ liệu đầu tiên (thời điểm t=0) vì bị NaN do phép tính diff()
        features_df = df[['v_t', 'c_t', 'p_t']].dropna()
        X_raw = features_df.values

        # 4. Chuẩn hóa Z-score
        if self.mean is None or self.std is None:
            # Tính và lưu lại mu, sigma ở lần chạy đầu tiên (tập huấn luyện)
            self.mean = np.mean(X_raw, axis=0)
            self.std = np.std(X_raw, axis=0) + 1e-8  # Cộng 1e-8 để tránh lỗi chia cho 0

        X_normalized = (X_raw - self.mean) / self.std

        # 5. Chuyển đổi thành PyTorch Tensor
        # Mạng LSTM yêu cầu shape đầu vào là: (batch_size, sequence_length, input_size)
        # Trong đó input_size = 3 (do có 3 biến v_t, c_t, p_t)
        X_tensor = torch.tensor(X_normalized, dtype=torch.float32).unsqueeze(0)

        return X_tensor


# --- CHẠY THỬ NGHIỆM VỚI DỮ LIỆU DEMO ---
if __name__ == "__main__":
    processor = LitTrendDataProcessor()

    print("=== Test 1: Chuỗi dữ liệu ĐỦ DÀI (n=60) ===")
    np.random.seed(42)
    n = 60
    mock_data_long = {
        'views':    (40000 + np.cumsum(np.random.randint(500, 2000, n))).tolist(),
        'comments': (1000  + np.cumsum(np.random.randint(10, 80, n))).tolist(),
        'words':    (100000 + np.cumsum(np.random.randint(0, 3000, n))).tolist(),
        'delta_t':  [1] * n
    }
    df_long = pd.DataFrame(mock_data_long)
    viable, msg = processor.check_sequence_viability(df_long)
    print(f"Viable: {viable} | {msg}")
    if viable:
        tensor = processor.prepare_lstm_inputs(df_long)
        print(f"Tensor shape: {tensor.shape}")  # (1, 59, 3)

    print("\n=== Test 2: Chuỗi dữ liệu NGẮN (n=5, như demo) ===")
    mock_data_short = {
        'views':    [40000, 41000, 41500, 43000, 45000],
        'comments': [1000, 1050, 1070, 1120, 1200],
        'words':    [100000, 102000, 104000, 104000, 108000],
        'delta_t':  [1, 1, 1, 1, 1]
    }
    df_short = pd.DataFrame(mock_data_short)
    viable, msg = processor.check_sequence_viability(df_short)
    print(f"Viable: {viable}")
    print(f"Cảnh báo: {msg}")
    try:
        processor2 = LitTrendDataProcessor()
        processor2.prepare_lstm_inputs(df_short)
    except LSTMSequenceTooShortError as e:
        print(f"LSTMSequenceTooShortError được raise đúng: {e}")
