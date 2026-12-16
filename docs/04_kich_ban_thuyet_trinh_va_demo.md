# Kịch bản Thuyết trình & Demo Trực tiếp Bảo vệ ĐATN

Tài liệu này dành cho người trình bày trước Hội đồng (có thể đọc theo kịch bản dưới đây kết hợp mở `report/Slide_Bao_Ve_DATN_Tran_Nhat_Minh.pptx`).

---

## 1. Lộ trình 10 phút Trình bày & Demo
- **Phút 0 – 2 (Slide 1–4): Đặt vấn đề, Mục tiêu & Hệ thống HAI-21.03**
  - Nêu rõ bối cảnh hệ thống công nghiệp SCADA/PLC/DCS khi kết nối mạng dễ bị giả mạo cảm biến, thay đổi lệnh điều khiển.
  - Nhấn mạnh phạm vi: nghiên cứu chuyên sâu trên **1 hệ thống duy nhất** (`HAI-21.03`) gồm 4 phân hệ (Boiler P1, Turbine P2, Water Treatment P3, HIL P4) với **79 biến cảm biến/điều khiển** và **50 kịch bản tấn công**.
- **Phút 2 – 4 (Slide 5–7): EDA, Chiến lược Chia dữ liệu & Pipeline 5 bước**
  - Chỉ vào biểu đồ EDA: dữ liệu mất cân bằng mạnh (`~2.2%` Attack).
  - Nhấn mạnh **chiến lược chống rò rỉ dữ liệu**: huấn luyện trên `test1..test3` (`33` kịch bản), kiểm thử độc lập trên `test4..test5` (`17` kịch bản hoàn toàn mới) và kiểm chứng báo động giả trên `train1` (`216,001` giây bình thường).
- **Phút 4 – 7 (Slide 8–12): So sánh Baseline vs Tối ưu hóa 4 thuật toán**
  - Trình bày trung thực phát hiện thú vị: ở Baseline, `Random Forest` bị overfitting mức tải ngày cũ (`F1 = 0.2330`, `FPR = 9.423%`), `SVM` tốt nhất Baseline (`F1 = 0.6008`).
  - Trình bày giải pháp kỹ thuật: tạo đặc trưng bất biến theo miền (`diff1`, `rstd5`, `dev30`, sai lệch `D - Z`), chọn top `50` đặc trưng, tinh chỉnh bằng `GroupKFold`.
  - Chốt kết quả bứt phá: **Random Forest tối ưu** đạt `F1 = 0.7419`, `Accuracy = 0.9884`, `FPR = 0.305%` (`0.072%` trên `train1`), tốc độ `0.289s`, phát hiện **`17/17` (`100%`)** kịch bản tấn công mới.
- **Phút 7 – 9 (Slide 13): Demo trực tiếp trên Giao diện Web SCADA (`http://127.0.0.1:8000`)**
  - Khởi động sẵn bằng file `run_web_demo.bat` (hoặc `.\.venv\Scripts\python.exe -m uvicorn web.server:app --host 127.0.0.1 --port 8000`).
  - Trình diễn trực tiếp trên trình duyệt:
    1. Chạy dự đoán `test4.csv.gz` bằng **Random Forest tối ưu** — chỉ vào các thẻ KPI (`39,601` mẫu, `909` cảnh báo, `Accuracy 98.88%`, `F1 = 0.7861`, suy luận `<100 ms`), đồ thị cảm biến có vùng cảnh báo đỏ trùng khớp với nhãn tấn công gốc và Ma trận nhầm lẫn.
    2. Bấm **"Mô phỏng Thời gian thực"** để trình chiếu cảnh báo nhấp nháy theo thời gian thực như hệ thống SCADA thực tế.
    3. Chuyển sang `train1.csv.gz` hoặc **Tab 2** để cho Hội đồng thấy bảng đối chiếu 4 thuật toán và kết quả phát hiện **`17/17` (`100%`)** kịch bản tấn công mới.
- **Phút 9 – 10 (Slide 14–16): Hạn chế, Hướng phát triển & Kết luận**
  - Nêu rõ giới hạn phạm vi đề cương (chưa chạy trên nhà máy thật, chưa tự động ngăn chặn) và hướng phát triển (LSTM/Autoencoder, giám sát thời gian thực).

---

## 2. Checklist kiểm tra trước khi vào phòng bảo vệ
1. Kiểm tra file `report/Slide_Bao_Ve_DATN_Tran_Nhat_Minh.pptx` mở được bình thường, font chữ không bị vỡ.
2. Kiểm tra file `report/Bao_cao_DATN_Tran_Nhat_Minh.docx` đã cập nhật số trang Mục lục tự động trong Microsoft Word (`Chuột phải vào Mục lục -> Update Field -> Update entire table`).
3. Chạy thử trước `run_web_demo.bat` và kiểm tra trang `http://127.0.0.1:8000` chạy mượt trước khi vào phòng bảo vệ.
