# Tổng hợp Kết quả Thực nghiệm & Báo cáo ĐATN (Số liệu Chuẩn xác)

**Đề tài:** Phát hiện tấn công mạng trong hệ thống công nghiệp dựa trên học máy và phân tích dữ liệu cảm biến  
**Hệ thống & Dữ liệu:** Testbed công nghiệp **HAI (`hai-21.03`)** (Boiler P1, Turbine P2, Water Treatment P3, HIL P4)  
**Sinh viên thực hiện:** Trần Nhật Minh (`1771020478` – `CNTT 17-02`) | **GVHD:** Th.s Vũ Hải Canh  

---

## 1. Thống kê Dữ liệu Thực nghiệm (Chương 3 & Chương 4)

| Tập dữ liệu | Tệp nguồn | Số mẫu (1 mẫu/giây) | Bình thường (0) | Tấn công (1) | Tỷ lệ tấn công | Số kịch bản tấn công | Mục đích sử dụng |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Pure Normal Baseline** | `train1.csv.gz` | `216,001` | `216,001` | `0` | `0.000%` | `0` | Kiểm chứng báo động giả (`FPR`) |
| **Tập Huấn luyện (Train)** | `test1..test3` | `270,003` | `264,390` | `5,613` | `2.079%` | `33` | Huấn luyện & Leave-One-File-Out CV |
| **Tập Kiểm thử Độc lập (Test)** | `test4..test5` | `132,002` | `128,668` | `3,334` | `2.526%` | `17` | Đánh giá tổng quát hóa kịch bản mới |
| **Tổng có nhãn tấn công** | `test1..test5` | `402,005` | `393,058` | `8,947` | `2.226%` | `50` | Toàn bộ 50 kịch bản của HAI-21.03 |

- **Số biến cảm biến/điều khiển gốc:** `79` biến (`60` biến hoạt động, tự động lọc bỏ `19` biến hằng số có phương sai bằng `0` trên tập Train).
- **Chất lượng dữ liệu:** `0` giá trị thiếu (`NaN`), `0` giá trị vô cực (`Inf`), `0` dòng trùng lặp.

---

## 2. Kết quả Kịch bản 1 – Mô hình Baseline (`60` biến cảm biến thô)

| Thuật toán | Accuracy | Precision | Recall | F1-score | TN | FP | FN | TP | FPR Test | FPR `train1` | Train Time (s) | Predict Time (s) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Decision Tree** | `0.9586` | `0.3071` | `0.5096` | `0.3832` | `124,834` | `3,834` | `1,635` | `1,699` | `2.980%` | `4.998%` | `5.916` | `0.018` |
| **Random Forest** | `0.8983` | `0.1439` | `0.6113` | `0.2330` | `116,544` | `12,124` | `1,296` | `2,038` | `9.423%` | `6.706%` | `16.880` | `0.517` |
| **SVM (RBF)** | `0.9805` | `0.6228` | `0.5804` | `0.6008` | `127,496` | `1,172` | `1,399` | `1,935` | `0.911%` | `0.522%` | `23.340` | `35.446` |
| **KNN (k=5)** | `0.9793` | `0.6440` | `0.4070` | `0.4988` | `127,918` | `750` | `1,977` | `1,357` | `0.583%` | `0.594%` | `0.006` | `23.625` |

*Nhận xét:* Các mô hình cây mặc định khi dùng trực tiếp giá trị tuyệt đối từng giây bị quá khớp vào mức tải vận hành của `test1..test3` (ví dụ `P1_FT01`, `P1_LIT01`), dẫn đến nhiều báo động giả trên `test4..test5`.

---

## 3. Kết quả Kịch bản 2 – Mô hình Tối ưu (`50` đặc trưng bất biến theo miền + GroupKFold CV)

| Thuật toán | Cấu hình tốt nhất | Accuracy | Precision | Recall | F1-score | TN | FP | FN | TP | FPR Test | FPR `train1` | Train Time (s) | Predict Time (s) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Decision Tree** | `depth=10, leaf=10` | `0.9846` | `0.7647` | `0.5624` | `0.6481` | `128,091` | `577` | `1,459` | `1,875` | `0.448%` | `0.191%` | `16.327` | `0.011` |
| **Random Forest** | `n=150, depth=16, leaf=3` | **`0.9884`** | `0.8486` | `0.6590` | **`0.7419`** | `128,276` | `392` | `1,137` | `2,197` | `0.305%` | `0.072%` | `84.683` | `0.289` |
| **SVM (RBF)** | `C=2, rbf` | `0.9845` | `0.6886` | **`0.7064`** | `0.6974` | `127,603` | `1,065` | `979` | `2,355` | `0.828%` | `0.354%` | `26.981` | `30.820` |
| **KNN** | `k=9, distance` | `0.9869` | **`0.8705`** | `0.5645` | `0.6849` | `128,388` | `280` | `1,452` | `1,882` | **`0.218%`** | **`0.065%`** | `0.010` | `22.624` |

### Cải thiện đạt được so với Baseline:
- **Random Forest** tăng `F1-score` từ `0.2330` lên **`0.7419`** (`+0.5089`), đồng thời giảm `FPR` trên `test4..test5` từ `9.423%` xuống **`0.305%`** và trên `train1` từ `6.706%` xuống **`0.072%`**, tốc độ dự đoán đạt **`457,396` mẫu/giây** (`0.289s` cho `132,002` mẫu).
- **Decision Tree** tăng `F1-score` từ `0.3832` lên **`0.6481`** (`+0.2649`).
- **SVM** đạt `Recall` theo điểm cao nhất (**`0.7064`**) và tăng `F1-score` từ `0.6008` lên **`0.6974`**.
- **KNN** đạt `Precision` cao nhất (**`0.8705`**) và tỷ lệ báo động giả thấp nhất (**`0.218%`** trên Test, **`0.065%`** trên `train1`), tuy nhiên thời gian dự đoán chậm hơn (`22.624s`) so với Random Forest (`0.289s`).

---

## 4. Khả năng Phát hiện theo Kịch bản Tấn công (Episode-level Detection)
Khi kiểm thử mô hình tốt nhất (**Random Forest tối ưu**) trên `17` kịch bản tấn công hoàn toàn mới của `test4.csv.gz` (5 kịch bản) và `test5.csv.gz` (12 kịch bản):
- **Tỷ lệ phát hiện ở mức kịch bản:** **`17 / 17` (`100.0%`)** — không bỏ sót bất kỳ cuộc tấn công nào!
- Xem chi tiết từng kịch bản tại [episode_detection_test4_test5.csv](file:///c:/Users/Admin/Desktop/Trần%20Nhật%20Minh%20DATN/results/metrics/episode_detection_test4_test5.csv).

---

## 5. Danh mục Biểu đồ Trực quan hóa Phục vụ Báo cáo & Slide
- [eda_class_distribution.png](file:///c:/Users/Admin/Desktop/Trần%20Nhật%20Minh%20DATN/results/figures/eda_class_distribution.png)
- [eda_subprocess_attacks.png](file:///c:/Users/Admin/Desktop/Trần%20Nhật%20Minh%20DATN/results/figures/eda_subprocess_attacks.png)
- [eda_sensor_timeline_test1.png](file:///c:/Users/Admin/Desktop/Trần%20Nhật%20Minh%20DATN/results/figures/eda_sensor_timeline_test1.png)
- [baseline_confusion_matrices.png](file:///c:/Users/Admin/Desktop/Trần%20Nhật%20Minh%20DATN/results/figures/baseline_confusion_matrices.png)
- [baseline_comparison.png](file:///c:/Users/Admin/Desktop/Trần%20Nhật%20Minh%20DATN/results/figures/baseline_comparison.png)
- [top_feature_importances.png](file:///c:/Users/Admin/Desktop/Trần%20Nhật%20Minh%20DATN/results/figures/top_feature_importances.png)
- [optimized_confusion_matrices.png](file:///c:/Users/Admin/Desktop/Trần%20Nhật%20Minh%20DATN/results/figures/optimized_confusion_matrices.png)
- [optimized_comparison.png](file:///c:/Users/Admin/Desktop/Trần%20Nhật%20Minh%20DATN/results/figures/optimized_comparison.png)
- [baseline_vs_optimized.png](file:///c:/Users/Admin/Desktop/Trần%20Nhật%20Minh%20DATN/results/figures/baseline_vs_optimized.png)
