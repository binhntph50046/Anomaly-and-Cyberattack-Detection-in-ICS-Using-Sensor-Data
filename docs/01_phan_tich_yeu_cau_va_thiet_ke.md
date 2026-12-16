# Tài liệu Phân tích Yêu cầu và Thiết kế Hệ thống (Tuần 2–5)

## 1. Phạm vi Hệ thống Mục tiêu
- **Hệ thống duy nhất:** Testbed Công nghiệp **HAI (`hai-21.03`)** mô phỏng nhà máy phát điện tích hợp gồm:
  1. **P1 (Boiler Process):** Nồi hơi trao đổi nhiệt áp suất thấp, điều khiển qua Emerson Ovation DCS.
  2. **P2 (Turbine Process):** Tua-bin quay tốc độ cao, điều khiển qua GE Mark VIe DCS.
  3. **P3 (Water Treatment Process):** Hệ thống bơm/xả nước công nghiệp, điều khiển qua Siemens S7-300 PLC.
  4. **P4 (HIL Simulation):** Mô phỏng phát điện kết nối PLC S7-1500 qua OPC-UA.
- **Nhiệm vụ bài toán:** Phân loại nhị phân từng mẫu dữ liệu cảm biến theo giây (`0 = Bình thường`, `1 = Tấn công / Bất thường`) dựa trên **79** thông số cảm biến & cơ cấu chấp hành gốc của `HAI-21.03` (nhiệt độ, áp suất, lưu lượng, mức nước, tốc độ quay, trạng thái van/bơm; trong đó có **60** biến hoạt động biến thiên và **19** biến hằng số được lọc bỏ tự động).
- **Quy mô dữ liệu thực nghiệm (đã xác minh qua `src/eda.py`):**
  - `train1.csv.gz` (Kiểm chứng báo động giả): `216,001` mẫu (`100%` bình thường, `0` tấn công).
  - `test1..test3` (Tập Train): `270,003` mẫu (`264,390` bình thường + `5,613` tấn công ≈ `2.079%`, gồm **33** kịch bản tấn công).
  - `test4..test5` (Tập Test độc lập): `132,002` mẫu (`128,668` bình thường + `3,334` tấn công ≈ `2.526%`, gồm **17** kịch bản tấn công hoàn toàn mới).
  - Tổng thể dữ liệu có nhãn (`test1..test5`): `402,005` mẫu, **50** kịch bản tấn công, không có giá trị thiếu hay trùng lặp.

## 2. Yêu cầu Chức năng & Phi chức năng
- **Yêu cầu chức năng:**
  1. Đọc và kiểm tra tính toàn vẹn tệp dữ liệu cảm biến định dạng CSV/CSV.GZ bằng `Pandas`.
  2. Tiền xử lý tự động: xử lý giá trị vô cực/thiếu, loại bỏ biến hằng số, chuẩn hóa thang đo (`StandardScaler`).
  3. Trích xuất đặc trưng biến thiên theo thời gian và sai lệch điều khiển (`diff1`, `rstd5`, `dev30`, `D - Z`) trong nội bộ từng phiên chạy để không gây rò rỉ biên, sau đó chọn top `50` đặc trưng bất biến từ `246` biến.
  4. Huấn luyện và so sánh 4 thuật toán theo đúng đề cương: **Decision Tree, Random Forest, SVM, KNN**.
  5. Xuất đầy đủ bộ tiêu chí đánh giá: `Accuracy`, `Precision`, `Recall`, `F1-score`, `Confusion Matrix`, `False Positive Rate`, thời gian huấn luyện và thời gian dự đoán.
  6. Hỗ trợ nạp mô hình đã lưu để dự đoán cảnh báo trên tệp dữ liệu cảm biến mới qua CLI (`src/predict.py`) và Giao diện Web SCADA offline (`web/server.py`, `web/static/index.html`, có Audit Trace & loại bỏ hoàn toàn cột nhãn `attack*` trước khi suy luận).
- **Yêu cầu phi chức năng & Giới hạn phạm vi:**
  - Chống rò rỉ dữ liệu tuyệt đối: không trộn mẫu ngẫu nhiên giữa các phiên tấn công; tập Train (`test1..test3`) tách rời hoàn toàn khỏi tập Test (`test4..test5`).
  - Không can thiệp chặn gói tin hay điều khiển trực tiếp PLC/SCADA thực tế (đúng giới hạn Mục 4.2 đề cương).

## 3. Thiết kế Pipeline 5 Bước (theo Mục 6 Đề cương)
```text
[1. Thu thập CSV (HAI-21.03)]
        │
        ▼
[2. Tiền xử lý (xử lý NaN/Inf, lọc cột hằng số, StandardScaler fit trên Train)]
        │
        ▼
[3. Trích xuất & Lựa chọn đặc trưng (diff1, rstd5, dev30, D-Z -> Top 50 đặc trưng)]
        │
        ▼
[4. Huấn luyện 4 mô hình ML (Decision Tree, Random Forest, SVM, KNN)]
        │
        ▼
[5. Phân loại & Đánh giá (Accuracy, Precision, Recall, F1, Confusion Matrix, Runtime)]
```
