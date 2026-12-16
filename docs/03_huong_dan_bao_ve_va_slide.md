# Dàn ý Slide & Bộ câu hỏi Phản biện Bảo vệ ĐATN (Tuần 10)

## 1. Cấu trúc Slide Bảo vệ (Đề xuất 16 Slide)
1. **Slide 1 – Trang bìa:** Tên đề tài, SV Trần Nhật Minh (`1771020478`), GVHD Th.s Vũ Hải Canh, Khoa CNTT – ĐH Đại Nam.
2. **Slide 2 – Bối cảnh & Lý do chọn đề tài:** Hệ thống SCADA/PLC/DCS trong CN 4.0, nguy cơ giả mạo cảm biến và thay đổi tín hiệu điều khiển.
3. **Slide 3 – Mục tiêu & Phạm vi:** 5 mục tiêu cụ thể; giới hạn 1 hệ thống công nghiệp duy nhất (**HAI-21.03**); không can thiệp ngăn chặn trực tiếp trên hệ thống đang chạy.
4. **Slide 4 – Tổng quan hệ thống HAI-21.03:** 4 phân hệ liên kết (`P1 Boiler`, `P2 Turbine`, `P3 Water Treatment`, `P4 HIL Simulation`) và 79 biến cảm biến/điều khiển.
5. **Slide 5 – Phân tích Dữ liệu Khám phá (EDA):** Biểu đồ `eda_class_distribution.png`, `eda_subprocess_attacks.png`, `eda_sensor_timeline_test1.png`; nhấn mạnh tính mất cân bằng lớp (~2.2% Attack) và 50 kịch bản tấn công.
6. **Slide 6 – Thiết kế Pipeline & Chia dữ liệu chống rò rỉ:** Quy trình 5 bước; tách `test1..test3` (33 kịch bản) để huấn luyện và `test4..test5` (17 kịch bản mới) để kiểm thử độc lập + `train1` để kiểm chứng báo động giả.
7. **Slide 7 – Tiền xử lý & Trích xuất đặc trưng:** Xử lý thiếu/vô cực, lọc hằng số, `StandardScaler` fit trên Train, đặc trưng biến thiên (`diff1`, `rolling std 5s`) và chọn lọc đặc trưng.
8. **Slide 8 – 4 Thuật toán Học máy sử dụng:** Decision Tree, Random Forest, SVM, KNN (nêu rõ đặc điểm và lý do lựa chọn).
9. **Slide 9 – Kịch bản Thực nghiệm 1 (Baseline):** Bảng chỉ số + `baseline_confusion_matrices.png`.
10. **Slide 10 – Kịch bản Thực nghiệm 2 (Tối ưu hóa):** Cải thiện thông qua đặc trưng thời gian, chọn lọc đặc trưng, tinh chỉnh siêu tham số & cân bằng lớp (`optimized_confusion_matrices.png`).
11. **Slide 11 – So sánh Trước & Sau Tối ưu:** Biểu đồ `baseline_vs_optimized.png`, `top_feature_importances.png`.
12. **Slide 12 – Đánh giá Hiệu năng Thời gian & Báo động giả:** So sánh Train/Predict Time và False Positive Rate trên `train1`.
13. **Slide 13 – Demo Chương trình Thực tế:** Mở Giao diện Web SCADA offline (`http://127.0.0.1:8000` qua `run_web_demo.bat`), phân tích `test4.csv.gz`, bật "Mô phỏng Thời gian thực", kiểm chứng tải/upload CSV không nhãn và bảng phát hiện `17/17` kịch bản tấn công mới.
14. **Slide 14 – Kết luận đạt được đối chiếu 6 tiêu chí Đề cương.**
15. **Slide 15 – Hạn chế & Hướng phát triển:** Mô hình chuỗi sâu (LSTM/Autoencoder), phát hiện thời gian thực, phân loại đa lớp phân hệ.
16. **Slide 16 – Lời cảm ơn & Q&A.**

---

## 2. Bộ câu hỏi Hội đồng hay hỏi & Gợi ý trả lời
1. **Tại sao dữ liệu mất cân bằng (~97.8% Bình thường, ~2.2% Tấn công) lại không dùng Accuracy làm tiêu chí duy nhất?**
   - *Trả lời:* Nếu mô hình đoán toàn bộ là `Normal` thì Accuracy vẫn đạt ~97.8% nhưng bỏ sót 100% tấn công (`Recall = 0`). Vì vậy bắt buộc đánh giá đồng thời **Recall** (tỷ lệ phát hiện đúng tấn công), **Precision** (độ tin cậy cảnh báo), **F1-score** và **Confusion Matrix**.
2. **Tại sao không trộn ngẫu nhiên toàn bộ các file `test1..test5` rồi chia 80/20?**
   - *Trả lời:* Dữ liệu cảm biến là chuỗi thời gian liên tục theo từng giây; nếu trộn ngẫu nhiên rồi chia 80/20 thì các giây liền kề trong cùng 1 cuộc tấn công sẽ nằm cả ở Train và Test (*Data Leakage*), khiến điểm số bị thổi phồng ảo. Chia tách theo tệp (`test1..test3` Train, `test4..test5` Test) buộc mô hình phải phát hiện **17 kịch bản tấn công hoàn toàn mới** chưa từng thấy.
3. **Tại sao SVM và KNN cần `StandardScaler` còn Decision Tree / Random Forest thì ít phụ thuộc hơn?**
   - *Trả lời:* SVM và KNN tính khoảng cách/tích vô hướng trong không gian đặc trưng (áp suất, nhiệt độ, lưu lượng có biên độ rất khác nhau), nên nếu không chuẩn hóa thì biến có thang đo lớn sẽ áp đảo. Cây quyết định chia ngưỡng từng biến độc lập nên bất biến với phép co giãn đơn điệu.
4. **Hạn chế lớn nhất của mô hình hiện tại nếu đưa vào nhà máy thật là gì?**
   - *Trả lời:* Bài toán mới dừng ở mức phát hiện trên tập dữ liệu mô phỏng HIL và xử lý theo lô CSV (chưa tích hợp trực tiếp vào hệ thống SCADA vận hành thật, chưa có cơ chế tự động ngăn chặn, và tốc độ dự đoán của KNN/SVM trên tập lớn cần tối ưu thêm so với Random Forest/Decision Tree).
