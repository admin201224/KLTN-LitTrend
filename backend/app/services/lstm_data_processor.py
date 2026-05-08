import numpy as np
import pandas as pd
import torch

class LitTrendDataProcessor:
    def __init__(self):
        # Lưu trữ giá trị trung bình (mu) và độ lệch chuẩn (sigma) để chuẩn hóa
        self.mean = None
        self.std = None

    def prepare_lstm_inputs(self, df: pd.DataFrame):
        """
        Input: DataFrame chứa các cột thô thu thập từ Scraper Agent theo thời gian:
        - 'views': Tổng lượt xem (V_t)
        - 'comments': Tổng số bình luận (C_t)
        - 'words': Tổng số chữ hoặc chương (W_t)
        - 'delta_t': Khoảng thời gian giữa các lần quét (ví dụ: 1 ngày)
        """
        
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
            self.std = np.std(X_raw, axis=0) + 1e-8 # Cộng 1e-8 để tránh lỗi chia cho 0
            
        X_normalized = (X_raw - self.mean) / self.std
        
        # 5. Chuyển đổi thành PyTorch Tensor
        # Mạng LSTM yêu cầu shape đầu vào là: (batch_size, sequence_length, input_size)
        # Trong đó input_size = 3 (do có 3 biến v_t, c_t, p_t)
        X_tensor = torch.tensor(X_normalized, dtype=torch.float32).unsqueeze(0) 
        
        return X_tensor

# --- CHẠY THỬ NGHIỆM VỚI DỮ LIỆU DEMO ---
if __name__ == "__main__":
    # Mô phỏng dữ liệu của truyện "Ta Ở Tu Tiên Giới Hack Nạp Lần Đầu" qua 5 ngày
    mock_data = {
        'views': [40000, 41000, 41500, 43000, 45000],
        'comments': [1000, 1050, 1070, 1120, 1200],
        'words': [100000, 102000, 104000, 104000, 108000], # Ngày 4 tác giả nghỉ không viết
        'delta_t': [1, 1, 1, 1, 1]
    }
    df_raw = pd.DataFrame(mock_data)
    
    processor = LitTrendDataProcessor()
    tensor_input = processor.prepare_lstm_inputs(df_raw)
    
    print("Shape của Tensor (Batch, Sequence, Features):", tensor_input.shape)
    print("Dữ liệu Tensor sẵn sàng nạp vào LSTM:\n", tensor_input)
