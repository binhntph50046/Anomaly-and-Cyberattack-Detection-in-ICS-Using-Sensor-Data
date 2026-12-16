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
    4. *(Nếu Hội đồng muốn kiểm chứng "chạy thật, không fix cứng")*: bấm **"Tải CSV mẫu sạch (không nhãn)"**, tự sửa vài dòng bất kỳ hoặc upload một file CSV đã cắt cột `attack`, chỉ rõ `SHA-256` hash trong khung Audit Trace và tải về file CSV kết quả dự đoán chi tiết.
- **Phút 9 – 10 (Slide 14–16): Hạn chế, Hướng phát triển & Kết luận**
  - Nêu rõ giới hạn phạm vi đề cương (chưa chạy trên nhà máy thật, chưa tự động ngăn chặn) và hướng phát triển (LSTM/Autoencoder, giám sát thời gian thực).

---

## 2. Ba Điểm Cốt lõi Cần Nắm Vững Để Trả Lời Hội Đồng
1. **Vai trò cột `attack`:** Là đáp án chuẩn (`0 = Bình thường`, `1 = Tấn công`). Khi dự đoán, chương trình **loại bỏ hoàn toàn cột `attack` khỏi đầu vào** (`src/preprocessing.py`), chỉ dùng 79 biến cảm biến; cột `attack` chỉ dùng lúc huấn luyện và để tự động chấm điểm đối chiếu sau khi mô hình đã dự đoán xong.
2. **Tại sao dùng `test1..test3` Train và `test4..test5` Test thay vì `train1`?** Vì `train1` gốc chỉ chứa `100%` mẫu bình thường (`attack = 0`), không đủ 2 lớp cho 4 thuật toán học máy có giám sát (`Decision Tree`, `Random Forest`, `SVM`, `KNN`). Tách `test1..test3` (`33` kịch bản đầu) làm Train và `test4..test5` (`17` kịch bản sau cách 2 tuần) làm Test giúp đảm bảo **không rò rỉ dữ liệu**, còn `train1` dùng làm bài kiểm tra báo động giả suốt 60 giờ vận hành sạch (`FPR = 0.072%`).
3. **Cách chứng minh hệ thống bắt đúng tấn công (không cần dò tay từng dòng):** Kết hợp 3 bằng chứng tự động: (a) Bảng Confusion Matrix + `17/17` kịch bản phát hiện; (b) Đồ thị chồng lớp vạch cam đáp án vs vùng đỏ dự đoán trên Web; (c) Tự upload file CSV không nhãn vừa chỉnh sửa để thấy mô hình phản ứng theo dữ liệu mới.
4. **Lưu ý khi tự sửa file CSV bằng Excel để kiểm chứng trước Hội đồng:**
   - Muốn mô hình bật cảnh báo `Attack`, cần sửa mạnh các biến cốt lõi nằm trong Top 50 đặc trưng (ví dụ `P1_LCV01D`, `P1_PCV01D`, `P1_LIT01`, `P1_FT01`) trong `10–30` dòng liên tiếp (sửa nhẹ trong biên độ dao động tự nhiên hoặc sửa vào `19` cột hằng số như `P1_STSP` thì mô hình vẫn giữ `Normal`).
   - Nếu Save từ Excel, luôn chọn **CSV (Comma delimited)** dùng dấu phẩy `,` ngăn cách cột.

---

## 3. Checklist kiểm tra trước khi vào phòng bảo vệ
1. Kiểm tra file `report/Slide_Bao_Ve_DATN_Tran_Nhat_Minh.pptx` mở được bình thường, font chữ không bị vỡ.
2. Kiểm tra file `report/Bao_cao_DATN_Tran_Nhat_Minh.docx` đã cập nhật số trang Mục lục tự động trong Microsoft Word (`Chuột phải vào Mục lục -> Update Field -> Update entire table`).
3. Chạy thử trước `run_web_demo.bat` và kiểm tra trang `http://127.0.0.1:8000` chạy mượt trước khi vào phòng bảo vệ.
