# Dàn ý & Nội dung Khung Báo cáo Đồ án Tốt nghiệp (5 Chương)

*Bám sát Mục 10 Đề cương: [De cuong DATN - Tran Nhat Minh.docx](file:///c:/Users/Admin/Desktop/Trần%20Nhật%20Minh%20DATN/De%20cuong%20DATN%20-%20Tran%20Nhat%20Minh.docx)*

---

## CHƯƠNG 1. GIỚI THIỆU ĐỀ TÀI
1.1. Bối cảnh và lý do chọn đề tài (Công nghiệp 4.0, SCADA/PLC/DCS, rủi ro tấn công mạng lên cảm biến và điều khiển)  
1.2. Mục tiêu đề tài (Tổng quát & 5 mục tiêu cụ thể theo Mục 3 Đề cương)  
1.3. Đối tượng và phạm vi nghiên cứu (giới hạn trên 1 hệ thống công nghiệp duy nhất **HAI 21.03**, chưa triển khai trực tiếp trên hệ thống thực và chưa tự động ngăn chặn)  
1.4. Phương pháp nghiên cứu và công nghệ sử dụng (Python, Pandas, NumPy, Scikit-learn, Matplotlib, Git/GitHub)  
1.5. Bố cục báo cáo  

## CHƯƠNG 2. CƠ SỞ LÝ THUYẾT VÀ CÁC CÔNG TRÌNH LIÊN QUAN
2.1. Tổng quan hệ thống điều khiển công nghiệp (SCADA, PLC, DCS) và đặc điểm dữ liệu cảm biến  
2.2. Các phương thức tấn công mạng phổ biến trong hệ thống công nghiệp (giả mạo dữ liệu cảm biến, tấn công từ chối dịch vụ, thay đổi tín hiệu điều khiển / setpoint)  
2.3. Tổng quan về học máy trong phát hiện bất thường công nghiệp  
2.4. Cơ sở toán học của 4 thuật toán được lựa chọn:
  - 2.4.1. Decision Tree (Cây quyết định)
  - 2.4.2. Random Forest (Rừng ngẫu nhiên)
  - 2.4.3. Support Vector Machine (SVM)
  - 2.4.4. K-Nearest Neighbors (KNN)  
2.5. Các chỉ số đánh giá mô hình (`Confusion Matrix`, `Accuracy`, `Precision`, `Recall`, `F1-score`, `FPR`, `FNR`)  
2.6. Các công trình liên quan (tổng hợp các nghiên cứu tiêu biểu sử dụng HAI / ICS sensor datasets)  

## CHƯƠNG 3. PHÂN TÍCH VÀ THIẾT KẾ GIẢI PHÁP
3.1. Giới thiệu hệ thống mục tiêu và bộ dữ liệu **HAI-21.03** (Boiler P1, Turbine P2, Water Treatment P3, HIL P4; 79 biến cảm biến/điều khiển; 50 kịch bản tấn công)  
3.2. Phân tích dữ liệu khám phá (EDA): phân bố lớp `Normal` vs `Attack`, phân bố theo phân hệ `P1/P2/P3`, biến động cảm biến khi có tấn công  
3.3. Yêu cầu bài toán và chiến lược chia dữ liệu chống rò rỉ (`test1..test3` Train, `test4..test5` Independent Test, `train1` Normal-only FPR validation)  
3.4. Thiết kế Pipeline 5 bước (Thu thập → Tiền xử lý → Trích xuất & chọn đặc trưng → Huấn luyện → Phân loại & Đánh giá)  
3.5. Thiết kế kịch bản thực nghiệm (Baseline vs Cải thiện)  

## CHƯƠNG 4. XÂY DỰNG VÀ THỰC NGHIỆM HỆ THỐNG
4.1. Môi trường cài đặt và cấu trúc mã nguồn Python (`src/`, `requirements.txt`, Git/GitHub)  
4.2. Cài đặt quy trình tiền xử lý và trích xuất đặc trưng thời gian (`diff1`, `rolling std 5s`)  
4.3. Thực nghiệm Kịch bản 1 (Baseline với 4 thuật toán trên dữ liệu gốc)  
4.4. Thực nghiệm Kịch bản 2 (Cải thiện: trích xuất đặc trưng + chọn đặc trưng quan trọng + tinh chỉnh siêu tham số + xử lý mất cân bằng lớp)  
4.5. Minh họa chương trình dự đoán trên dữ liệu kiểm thử (`src/predict.py`)  

## CHƯƠNG 5. ĐÁNH GIÁ KẾT QUẢ VÀ KẾT LUẬN
5.1. Tổng hợp và so sánh kết quả 4 mô hình theo đúng 6 tiêu chí Mục 8 Đề cương (Accuracy, Precision, Recall, F1-score, Confusion Matrix, thời gian huấn luyện & dự đoán)  
5.2. Phân tích ưu điểm, nhược điểm của từng thuật toán trên dữ liệu cảm biến công nghiệp mất cân bằng  
5.3. Hạn chế của đề tài (phạm vi dữ liệu mô phỏng HIL, độ trễ xử lý chuỗi dài, chưa tích hợp cơ chế ngăn chặn chủ động)  
5.4. Hướng phát triển (Deep Learning / LSTM / Autoencoder cho chuỗi thời gian, phát hiện trực tuyến thời gian thực, mở rộng phân loại đa lớp phân hệ)  
5.5. Kết luận chung  

---

## TÀI LIỆU THAM KHẢO CHÍNH (Đề xuất trích dẫn)
1. Shin, H.-K., Lee, W., Yun, J.-H., & Min, B.-G. (2020). *HAI 1.0: HIL-based Augmented ICS Security Dataset*. 13th USENIX Workshop on Cyber Security Experimentation and Test (CSET 20).
2. Repository chính thức HAI Dataset: https://github.com/icsdataset/hai
3. Pedregosa, F., et al. (2011). *Scikit-learn: Machine Learning in Python*. Journal of Machine Learning Research (JMLR), 12, 2825–2830.
4. Breiman, L. (2001). *Random Forests*. Machine Learning, 45(1), 5–32.
5. Cortes, C., & Vapnik, V. (1995). *Support-vector networks*. Machine Learning, 20(3), 273–297.
6. Stouffer, K., Pillitteri, V., Lightman, S., Abrams, M., & Hahn, A. (2015). *Guide to Industrial Control Systems (ICS) Security (NIST SP 800-82 Rev. 2)*. National Institute of Standards and Technology.
