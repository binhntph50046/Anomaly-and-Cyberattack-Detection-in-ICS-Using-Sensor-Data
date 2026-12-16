# ĐỒ ÁN TỐT NGHIỆP: PHÁT HIỆN TẤN CÔNG MẠNG TRONG HỆ THỐNG CÔNG NGHIỆP DỰA TRÊN HỌC MÁY VÀ PHÂN TÍCH DỮ LIỆU CẢM BIẾN

> **Tài liệu bàn giao toàn diện cho người mới:** File này được biên soạn theo hướng **đọc đến đâu hiểu ngay đến đó**, giúp người chưa trực tiếp viết code vẫn nắm trọn vẹn từ bối cảnh bài toán, dữ liệu cảm biến, kiến trúc từng tệp mã nguồn, nguyên lý thuật toán, ý nghĩa từng con số thực nghiệm cho đến cách chạy demo và trả lời câu hỏi phản biện khi bảo vệ trước Hội đồng.

- **Trường / Khoa:** Đại học Đại Nam – Khoa Công nghệ Thông tin (Ngành Hệ thống Thông tin)
- **Sinh viên thực hiện:** Trần Nhật Minh — Mã SV: `1771020478` — Lớp: `CNTT 17-02`
- **Giảng viên hướng dẫn:** Th.s Vũ Hải Canh
- **Thời gian thực hiện (theo đề cương):** `01/12/2026` – `01/03/2027`
- **Đề cương gốc:** `De cuong DATN - Tran Nhat Minh.docx`

---

## MỤC LỤC NHANH
1. [Bài toán đồ án là gì? (Giải thích đơn giản cho người mới)](#1-bài-toán-đồ-án-là-gì-giải-thích-đơn-giản-cho-người-mới)
2. [Phạm vi đề tài: Làm gì và KHÔNG làm gì?](#2-phạm-vi-đề-tài-làm-gì-và-không-làm-gì)
3. [Hệ thống mục tiêu & Bộ dữ liệu HAI-21.03](#3-hệ-thống-mục-tiêu--bộ-dữ-liệu-hai-2103)
4. [Tại sao chia dữ liệu theo tệp (chống rò rỉ) thay vì trộn 80/20?](#4-tại-sao-chia-dữ-liệu-theo-tệp-chống-rò-rỉ-thay-vì-trộn-8020)
5. [Giải thích từng bước trong Pipeline & ý nghĩa từng tệp mã nguồn](#5-giải-thích-từng-bước-trong-pipeline--ý-nghĩa-từng-tệp-mã-nguồn)
6. [Giải thích 4 thuật toán Học máy & Lý do cải thiện vượt bậc](#6-giải-thích-4-thuật-toán-học-máy--lý-do-cải-thiện-vượt-bậc)
7. [Ý nghĩa các chỉ số đánh giá & Kết quả thực nghiệm đạt được](#7-ý-nghĩa-các-chỉ-số-đánh-giá--kết-quả-thực-nghiệm-đạt-được)
8. [Hướng dẫn cài đặt & chạy lại toàn bộ hệ thống trên Windows](#8-hướng-dẫn-cài-đặt--chạy-lại-toàn-bộ-hệ-thống-trên-windows)
9. [Kịch bản chạy Demo trực tiếp khi bảo vệ](#9-kịch-bản-chạy-demo-trực-tiếp-khi-bảo-vệ)
10. [Danh mục Hồ sơ Bàn giao (Báo cáo Word, Slide PowerPoint, Biểu đồ)](#10-danh-mục-hồ-sơ-bàn-giao-báo-cáo-word-slide-powerpoint-biểu-đồ)
11. [Bộ câu hỏi Hội đồng thường hỏi & Cách trả lời chuẩn xác](#11-bộ-câu-hỏi-hội-đồng-thường-hỏi--cách-trả-lời-chuẩn-xác)

---

## 1. Bài toán đồ án là gì? (Giải thích đơn giản cho người mới)

Trong các nhà máy hiện đại (nhà máy điện, xử lý nước, dầu khí...), máy móc được giám sát và điều khiển tự động bởi các hệ thống công nghiệp như **SCADA**, **PLC** và **DCS**. Hàng giây, các cảm biến đo **nhiệt độ, áp suất, lưu lượng nước/hơi, mức bể, tốc độ quay tua-bin, trạng thái đóng/mở van và máy bơm** gửi dữ liệu về trung tâm điều khiển.

Khi các hệ thống này kết nối mạng máy tính/IoT, tin tặc có thể xâm nhập để:
- **Giả mạo số liệu cảm biến** (ví dụ: áp suất thực đang tăng nguy hiểm nhưng tin tặc gửi số giả là bình thường).
- **Can thiệp tín hiệu điều khiển** (ép mở/đóng van, thay đổi ngưỡng điều khiển `setpoint` khiến hệ thống mất ổn định).
- **Gây gián đoạn vận hành** hoặc phá hủy thiết bị vật lý.

**Nhiệm vụ của đồ án này:** Xây dựng một chương trình **Học máy (Machine Learning)** bằng Python đọc dữ liệu cảm biến công nghiệp (file CSV), học quy luật vận hành bình thường và dấu hiệu bất thường, từ đó **tự động phân loại từng giây dữ liệu thành 2 trạng thái**:
- `0` = **Normal** (Hệ thống hoạt động bình thường)
- `1` = **Attack** (Có dấu hiệu bị tấn công mạng / bất thường)

---

## 2. Phạm vi đề tài: Làm gì và KHÔNG làm gì?

Theo đúng **Mục 4.2 của Đề cương**, để tránh dàn trải và giữ đúng cam kết với giảng viên hướng dẫn:
- **Làm:**
  - Giới hạn nghiên cứu chuyên sâu trên **1 hệ thống công nghiệp duy nhất** (testbed **HAI-21.03**) với nhiều kịch bản tấn công khác nhau.
  - Sử dụng đúng ngăn xếp công nghệ đăng ký: **Python**, **Pandas**, **NumPy**, **Scikit-learn**, **Matplotlib**, **CSV**, **Git/GitHub**.
  - Thử nghiệm, so sánh **4 thuật toán cốt lõi**: **Decision Tree, Random Forest, SVM, KNN**.
  - Đánh giá đầy đủ qua `Accuracy`, `Precision`, `Recall`, `F1-score`, `Confusion Matrix`, tỷ lệ cảnh báo sai (`FPR`) và thời gian chạy (`Train/Predict time`).
  - Đề xuất và kiểm chứng giải pháp cải thiện mô hình để tăng khả năng phát hiện và giảm cảnh báo sai.
- **KHÔNG làm (nội dung nằm ngoài phạm vi):**
  - Chưa triển khai trực tiếp lên dây chuyền PLC/SCADA đang chạy ngoài thực tế.
  - Chưa xây dựng cơ chế tự động chặn gói tin hoặc ngắt thiết bị (chỉ dừng ở mức **phát hiện, cảnh báo và đánh giá**).

---

## 3. Hệ thống mục tiêu & Bộ dữ liệu HAI-21.03

Đồ án sử dụng bộ dữ liệu chuẩn quốc tế **HAI (HIL-based Augmented ICS) phiên bản `hai-21.03`** (nguồn chính thức: `https://github.com/icsdataset/hai`).

### 3.1. Mô tả 1 hệ thống duy nhất của HAI-21.03
Dữ liệu được thu thập theo chu kỳ **1 giây/mẫu** từ 1 hệ thống thử nghiệm nhà máy phát điện tích hợp gồm **4 phân hệ liên kết chặt chẽ**:
1. **P1 – Boiler Process (Nồi hơi):** Quá trình trao đổi nhiệt áp suất thấp, điều khiển bằng hệ thống **Emerson Ovation DCS** (đo mức nước `LIT`, lưu lượng `FT`, áp suất `PIT`, nhiệt độ `TIT`, độ mở van `LCV`/`PCV`/`FCV`).
2. **P2 – Turbine Process (Tua-bin):** Mô phỏng trục quay tua-bin tốc độ cao, điều khiển bằng **GE Mark VIe DCS** (đo tốc độ quay `rpm`, tín hiệu điều tốc).
3. **P3 – Water Treatment Process (Xử lý nước):** Bơm/xả nước giữa bể chứa trên và bể chứa dưới, điều khiển bằng **Siemens S7-300 PLC**.
4. **P4 – HIL Simulation (Mô phỏng phần cứng trong vòng lặp):** Đồng bộ hóa giữa hệ thống thật và mô hình phát điện tua-bin hơi / thủy điện tích năng thông qua **dSPACE SCALEXIO**, **Siemens S7-1500 PLC** và cổng **OPC-UA**.

### 3.2. Quy mô dữ liệu thực tế đã tải & kiểm tra (`src/eda.py`)
Mỗi dòng dữ liệu có **1 cột thời gian (`time`)**, **79 biến cảm biến/thiết bị điều khiển** và **4 cột nhãn** (`attack` tổng hợp + `attack_P1`, `attack_P2`, `attack_P3`). Toàn bộ dữ liệu **không có giá trị thiếu (`0` NaN), không có giá trị vô cực (`0` Inf), không có dòng trùng lặp**.

| Tập dữ liệu | Tệp nguồn | Số dòng (giây) | Bình thường (`0`) | Tấn công (`1`) | Tỷ lệ tấn công | Số kịch bản tấn công | Vai trò trong đồ án |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Thuần bình thường** | `train1.csv.gz` | `216,001` | `216,001` | `0` | `0.000%` | `0` | Kiểm chứng báo động giả (`FPR`) trong 60 giờ chạy sạch |
| **Tập Huấn luyện (Train)** | `test1.csv.gz` + `test2.csv.gz` + `test3.csv.gz` | `270,003` | `264,390` | `5,613` | `2.079%` | **33** | Dùng để huấn luyện và tinh chỉnh mô hình |
| **Tập Kiểm thử Độc lập (Test)** | `test4.csv.gz` + `test5.csv.gz` | `132,002` | `128,668` | `3,334` | `2.526%` | **17** | Đánh giá công bằng trên 17 cuộc tấn công hoàn toàn mới |
| **Tổng dữ liệu có nhãn** | `test1..test5` | `402,005` | `393,058` | `8,947` | `2.226%` | **50** | Toàn bộ 50 kịch bản tấn công của `hai-21.03` |

> **Điểm lưu ý quan trọng:** Dữ liệu bị **mất cân bằng rất mạnh** (chỉ `~2.2%` là tấn công, `~97.8%` là bình thường). Do đó khi bảo vệ cần nhấn mạnh: **không thể chỉ nhìn vào Accuracy** mà phải đánh giá qua **Precision, Recall, F1-score và Confusion Matrix**.

### 3.3. Giải thích cột nhãn `attack`: Mô hình có "nhìn trộm đáp án" không?
- Trong mỗi tệp CSV, cột **`attack`** (`0` hoặc `1`, kèm `attack_P1`, `attack_P2`, `attack_P3`) là **cột đáp án chuẩn (Ground Truth)** do nhóm tác giả HAI ghi lại thời điểm họ thực sự phát động tấn công trong phòng thí nghiệm.
- **Tuyệt đối KHÔNG có chuyện mô hình nhìn trộm đáp án khi dự đoán:** Hàm `get_sensor_feature_columns()` trong `src/preprocessing.py` loại bỏ toàn bộ `time`, `attack`, `attack_P1`, `attack_P2`, `attack_P3` ngay từ bước đầu. Mô hình chỉ nhìn **79 thông số cảm biến/van/bơm** và tự suy luận `0` hay `1` dựa trên quy luật vật lý/động học đã học.
- Cột `attack` chỉ dùng ở 2 việc:
  1. **Làm đáp án dạy mô hình lúc huấn luyện** (`test1..test3`).
  2. **Làm bảng đáp án để chương trình tự động chấm điểm** trên tập kiểm thử độc lập (`test4..test5`).
- Nếu bạn upload một tệp CSV hoàn toàn mới **không hề có cột `attack`**, chương trình vẫn trích xuất đặc trưng và dự đoán `Normal` / `Attack` bình thường!

---

## 4. Tại sao chia dữ liệu theo tệp (chống rò rỉ) thay vì trộn 80/20?

Trong HAI-21.03:
- Các file `train1..train3` gốc chỉ chứa dữ liệu bình thường (`attack = 0` toàn bộ). Vì **4 thuật toán trong đề cương (Decision Tree, Random Forest, SVM, KNN) là học máy có giám sát**, chúng bắt buộc phải được thấy cả mẫu `0` lẫn mẫu `1` khi huấn luyện.
- Nếu ta gộp `test1..test5` rồi dùng `train_test_split(..., shuffle=True)` (trộn ngẫu nhiên 80/20), thì giây thứ `100` của một cuộc tấn công có thể nằm ở Train còn giây thứ `101` (cách 1 giây) nằm ở Test. Khi đó mô hình "học thuộc lòng" trạng thái giây liền kề (*Data Leakage*), điểm số sẽ cao giả tạo (`~99%`) nhưng ra thực tế gặp cuộc tấn công mới sẽ thất bại.
- **Giải pháp chuẩn khoa học của đồ án:**
  - Dùng **`test1..test3`** (`33` kịch bản đầu, từ `07/07` đến `14/07/2020`) để **Train**.
  - Dùng **`test4..test5`** (`17` kịch bản hoàn toàn mới, từ `28/07` đến `31/07/2020`, cách xa về mặt thời gian) để **Test độc lập**.
  - Dùng **`train1`** (`60` giờ bình thường liên tục) làm phép thử bổ sung xem mô hình có hay "báo nhầm" khi hệ thống chạy yên ổn hay không.

---

## 5. Giải thích từng bước trong Pipeline & ý nghĩa từng tệp mã nguồn

Hệ thống hoạt động theo đúng quy trình **5 bước trong Mục 6 Đề cương**:
`Thu thập CSV` → `Tiền xử lý` → `Trích xuất & Chọn đặc trưng` → `Huấn luyện mô hình` → `Phân loại & Đánh giá`

| Tệp / Thư mục | Vai trò dễ hiểu | Chi tiết kỹ thuật bên trong |
| :--- | :--- | :--- |
| `src/config.py` | Bảng điều khiển trung tâm | Khai báo đường dẫn thư mục, URL tải HAI-21.03, danh sách tệp Train/Test/Normal-Val, `RANDOM_STATE=42`, giới hạn mẫu cho SVM/KNN (`60,000`). |
| `src/data_loader.py` | Tải & đọc dữ liệu CSV | Tự động tải 6 file `.csv.gz` từ GitHub chính thức của HAI vào `data/raw/hai-21.03/` và đọc bằng `Pandas`, gắn thêm tên file nguồn (`source_file`). |
| `src/eda.py` | Khám phá dữ liệu (EDA) | Kiểm tra thiếu/trùng lặp, thống kê 50 đợt tấn công (`hai_21_03_attack_episodes.csv`), xuất `eda_summary.json` và 3 biểu đồ EDA. |
| `src/preprocessing.py` | Làm sạch & chuẩn hóa | Lọc bỏ **19 cột hằng số** (cảm biến không bao giờ đổi giá trị trong Train, còn lại **60 biến hoạt động**); xử lý giá trị vô cực/thiếu; chuẩn hóa `StandardScaler` (**chỉ fit trên Train** để chống rò rỉ dữ liệu). |
| `src/feature_engineering.py` | Tạo đặc trưng thông minh | Tính biến thiên 1 giây (`diff1`), độ dao động 5 giây (`rstd5`), độ lệch khỏi trung bình 30 giây (`dev30`) và sai lệch giữa lệnh điều khiển & phản hồi thực (`D - Z`), **tính riêng trong từng file** để không bị nhiễu ở điểm nối file. |
| `src/train.py` | Chạy Kịch bản 1 (Baseline) | Huấn luyện 4 thuật toán mặc định trên 60 biến cảm biến thô (`60,000` mẫu phân tầng giữ nguyên tỷ lệ lớp) và đánh giá trên `132,002` mẫu Test + `216,001` mẫu `train1`. |
| `src/optimize.py` | Chạy Kịch bản 2 (Tối ưu hóa) | Từ `246` đặc trưng sinh ra, chọn **top 50 đặc trưng bất biến theo miền vận hành**, tinh chỉnh siêu tham số bằng **Leave-One-File-Out CV (`GroupKFold`)** và lưu mô hình tốt nhất (`models/best_model.joblib`). |
| `src/evaluate.py` | Chấm điểm & vẽ biểu đồ | Tính `Accuracy`, `Precision`, `Recall`, `F1-score`, `Confusion Matrix`, `FPR`, `FNR`, thời gian Train/Predict và tự động vẽ ảnh `.png` vào `results/figures/`. |
| `src/predict.py` | Chương trình dự đoán (Demo) | Nạp `best_model.joblib` để đọc bất kỳ file CSV cảm biến mới nào, phân loại từng giây là `Normal` hay `Attack` và xuất ra file kết quả. |
| `src/episode_analysis.py` | Kiểm tra theo cuộc tấn công | Đếm xem trong `17` cuộc tấn công liên hoàn ở `test4..test5`, mô hình tốt nhất phát hiện được bao nhiêu cuộc và phủ được bao nhiêu % thời lượng. |
| `src/run_all.py` | Chạy tất cả tự động | Gọi tuần tự từ Bước 1 đến Bước 5 chỉ bằng một câu lệnh duy nhất. |
| `web/server.py` & `web/static/index.html` | Giao diện Web SCADA Demo | Server FastAPI + giao diện web offline (trực quan hóa cảm biến, upload CSV, Audit Trace, tải CSV kết quả). |
| `run_web_demo.bat` | Khởi chạy nhanh Web Demo | File nhấp đúp trên Windows để bật `http://127.0.0.1:8000` và tự mở trình duyệt. |
| `tests/test_pipeline.py` | Kiểm thử tự động code | Xác minh `StandardScaler` không rò rỉ từ Test sang Train và tính `diff1` không bị nhảy sai ở ranh giới giữa hai file. |

---

## 6. Giải thích 4 thuật toán Học máy & Lý do cải thiện vượt bậc

### 6.1. Bốn thuật toán trong đề cương
1. **Decision Tree (Cây quyết định):** Học các luật `Nếu – Thì` (ví dụ: *Nếu biến thiên áp suất > X thì là Tấn công*). **Ưu điểm:** rất dễ giải thích, dự đoán cực nhanh (`~0.011s`). **Nhược điểm:** dễ học vẹt (*overfitting*) nếu cây quá sâu.
2. **Random Forest (Rừng ngẫu nhiên):** Kết hợp hàng trăm cây quyết định bỏ phiếu đa số (`n=150` cây). **Ưu điểm:** độ chính xác cao, ổn định, ít nhiễu hơn 1 cây đơn lẻ và dự đoán nhanh (`0.289s` cho `132,002` mẫu).
3. **SVM (Support Vector Machine – Kernel RBF):** Tìm siêu phẳng biên phân cách tối ưu giữa vùng Bình thường và vùng Tấn công trong không gian nhiều chiều. **Ưu điểm:** phân biệt ranh giới phi tuyến khá tốt ngay cả trên dữ liệu thô (`F1 Baseline = 0.6008`). **Nhược điểm:** huấn luyện và dự đoán chậm hơn cây khi dữ liệu lớn (`~27s` train, `~31s` predict).
4. **KNN (K-Nearest Neighbors):** Xét `k` điểm láng giềng gần nhất để bỏ phiếu. **Ưu điểm:** không tốn thời gian huấn luyện (`0.01s`), tỷ lệ báo động giả cực thấp (`0.218%`). **Nhược điểm:** dự đoán chậm (`~23s`) vì phải tính khoảng cách tới tập mẫu lưu trữ.

### 6.2. Tại sao Baseline bị báo động giả cao & cách khắc phục (Điểm sáng của đồ án!)
- **Vấn đề phát hiện ở Baseline:** Trong nhà máy thực tế, mức tải vận hành dịch chuyển tự nhiên theo ngày (ví dụ ở `test1..test3`, lưu lượng trung bình `P1_FT01` là `199.79`, sang `test4..test5` giảm xuống `191.09`). Các mô hình cây Baseline chỉ nhìn giá trị tuyệt đối từng giây nên nhầm sự thay đổi tải bình thường thành tấn công (Random Forest Baseline bị tới `12,124` cảnh báo sai, `FPR = 9.423%`, `F1 = 0.2330`).
- **Giải pháp cải thiện trong `src/optimize.py`:**
  1. Thay vì nhìn *giá trị tuyệt đối*, mô hình học từ **đặc trưng động học bất biến theo miền**: tốc độ thay đổi tức thời (`diff1`), độ rung lắc cục bộ 5 giây (`rstd5`), độ lệch so với trạng thái 30 giây ngay trước đó (`dev30`), và sai số giữa lệnh điều khiển với cảm biến (`D - Z`). Khi bị tấn công, các đại lượng này vọt lên tức thì bất kể ngày hôm đó nhà máy chạy tải cao hay thấp.
  2. Chọn lọc **top 50 đặc trưng** tốt nhất để giảm nhiễu và tăng tốc cho SVM/KNN.
  3. Dùng **Leave-One-File-Out CV (`GroupKFold`)** và giới hạn độ sâu cây (`max_depth=16, min_samples_leaf=3`) để chống học vẹt theo từng ngày.

---

## 7. Ý nghĩa các chỉ số đánh giá & Kết quả thực nghiệm đạt được

### 7.1. Cách hiểu nhanh các chỉ số (cho người mới)
- **Confusion Matrix (Ma trận nhầm lẫn)** gồm 4 ô:
  - `TP` (*True Positive*): Thực tế Tấn công, đoán đúng Tấn công (càng cao càng tốt).
  - `TN` (*True Negative*): Thực tế Bình thường, đoán đúng Bình thường (càng cao càng tốt).
  - `FP` (*False Positive* – **Cảnh báo giả**): Thực tế Bình thường, lại báo nhầm Tấn công (gây phiền toái vận hành).
  - `FN` (*False Negative* – **Bỏ sót tấn công**): Thực tế Tấn công, lại đoán nhầm Bình thường (rất nguy hiểm).
- **Accuracy** = `(TP + TN) / Tổng mẫu` (Tỷ lệ đoán đúng chung; dễ bị ảo khi lớp Normal chiếm `97.8%`).
- **Precision** = `TP / (TP + FP)` (Trong số các lần máy hú còi báo tấn công, có bao nhiêu % là tấn công thật?).
- **Recall** = `TP / (TP + FN)` (Trong tất cả các giây bị tấn công thật, máy bắt được bao nhiêu %?).
- **F1-score** = Trung bình điều hòa của Precision và Recall — **chỉ số quan trọng nhất** để cân bằng giữa "bắt trúng nhiều" và "ít báo nhầm".
- **FPR (False Positive Rate)** = `FP / (FP + TN)` — Tỷ lệ báo động giả (càng gần `0%` càng tốt).

### 7.2. Bảng đối chiếu kết quả trên tập Kiểm thử Độc lập (`test4 + test5`, `132,002` mẫu)

#### A. Kịch bản 1: Baseline (60 cảm biến thô)
| Thuật toán | Accuracy | Precision | Recall | F1-score | FPR Test | FPR `train1` | Train / Predict (s) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Decision Tree** | `0.9586` | `0.3071` | `0.5096` | `0.3832` | `2.980%` | `4.998%` | `5.916` / `0.018` |
| **Random Forest** | `0.8983` | `0.1439` | `0.6113` | `0.2330` | `9.423%` | `6.706%` | `16.880` / `0.517` |
| **SVM (RBF)** | `0.9805` | `0.6228` | `0.5804` | `0.6008` | `0.911%` | `0.522%` | `23.340` / `35.446` |
| **KNN (k=5)** | `0.9793` | `0.6440` | `0.4070` | `0.4988` | `0.583%` | `0.594%` | `0.006` / `23.625` |

#### B. Kịch bản 2: Mô hình Tối ưu (50 đặc trưng bất biến + tinh chỉnh bằng GroupKFold)
| Thuật toán | Cấu hình tối ưu | Accuracy | Precision | Recall | F1-score | FPR Test | FPR `train1` | Train / Predict (s) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Random Forest** *(Tốt nhất)* | `n=150, depth=16, leaf=3` | **`0.9884`** | `0.8486` | `0.6590` | **`0.7419`** | `0.305%` | `0.072%` | `84.683` / `0.289` |
| **SVM (RBF)** | `C=2, rbf` | `0.9845` | `0.6886` | **`0.7064`** | `0.6974` | `0.828%` | `0.354%` | `26.981` / `30.820` |
| **KNN** | `k=9, distance` | `0.9869` | **`0.8705`** | `0.5645` | `0.6849` | **`0.218%`** | **`0.065%`** | `0.010` / `22.624` |
| **Decision Tree** | `depth=10, leaf=10` | `0.9846` | `0.7647` | `0.5624` | `0.6481` | `0.448%` | `0.191%` | `16.327` / `0.011` |

### 7.3. Kết luận rút ra từ thực nghiệm
- **Random Forest tối ưu** là mô hình xuất sắc nhất tổng thể: tăng `F1-score` hơn **3 lần** (từ `0.2330` lên **`0.7419`**), giảm cảnh báo giả trên `test4..test5` xuống còn **`0.305%`** (`392` giây trên tổng `128,668` giây bình thường), trên `train1` chỉ còn **`0.072%`** (`155 / 216,001` giây) và tốc độ dự đoán đạt **`457,396` mẫu/giây** (`0.289s`).
- **Ở cấp độ kịch bản tấn công (Episode-level):** Khi chạy mô hình Random Forest tối ưu trên 17 cuộc tấn công liên hoàn hoàn toàn mới của `test4 + test5`, mô hình **phát hiện trúng `17 / 17` (`100.0%`)** cuộc tấn công (không để lọt bất kỳ kịch bản nào).

---

## 8. Hướng dẫn cài đặt & chạy lại toàn bộ hệ thống trên Windows

Mở **PowerShell** tại thư mục gốc dự án (`Trần Nhật Minh DATN`):

### Bước 1: Tạo môi trường ảo và cài thư viện (chỉ làm 1 lần đầu)
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\pip.exe install -r requirements.txt
```

### Bước 2: Chạy kiểm thử toàn vẹn code
```powershell
.\.venv\Scripts\python.exe -m tests.test_pipeline
```
Kết quả chuẩn: `All pipeline integrity tests passed!`

### Bước 3: Chạy từng phần hoặc chạy trọn gói từ A–Z
- **Chạy trọn gói tự động toàn bộ (tải data → EDA → Baseline → Tối ưu → Demo):**
  ```powershell
  .\.venv\Scripts\python.exe -u -m src.run_all
  ```
- **Hoặc chạy lẻ từng bước:**
  ```powershell
  .\.venv\Scripts\python.exe -m src.data_loader      # Tải dữ liệu HAI-21.03
  .\.venv\Scripts\python.exe -m src.eda              # Phân tích EDA & vẽ biểu đồ
  .\.venv\Scripts\python.exe -u -m src.train         # Huấn luyện 4 mô hình Baseline (~3-4 phút)
  .\.venv\Scripts\python.exe -u -m src.optimize      # Tối ưu hóa 4 mô hình (~7-8 phút)
  ```

---

## 9. Kịch bản chạy Demo Trực tiếp trên Web khi Bảo vệ

Hệ thống đã tích hợp sẵn **Giao diện Web SCADA Giám sát & Phát hiện Tấn công Mạng** ([web/server.py](web/server.py) + [web/static/index.html](web/static/index.html)), hoạt động **100% offline** không cần mạng Internet tại phòng bảo vệ:

### Cách 1 (Nhanh nhất): Nhấp đúp vào file `run_web_demo.bat`
Hoặc chạy trong PowerShell tại thư mục dự án:
```powershell
.\.venv\Scripts\python.exe -m uvicorn web.server:app --host 127.0.0.1 --port 8000
```
Sau đó mở trình duyệt truy cập: `http://127.0.0.1:8000`

### Các chức năng trình diễn & chứng minh chạy thật trên Web trước Hội đồng:
1. **Tab 1 – Demo Giám sát & Dự đoán Trực tiếp:**
   - Tự động chạy mô hình **Random Forest tối ưu** trên tập kiểm thử độc lập `test4.csv.gz` (`39,601` mẫu cảm biến) và hiển thị tức thì KPI (`Accuracy = 98.88%`, `F1-score = 0.7861`, `Precision = 0.893`, `Recall = 0.702`, `FPR = 0.252%`, thời gian suy luận `~78 ms`).
   - Cho phép chuyển đổi linh hoạt giữa `test4.csv.gz`, `test5.csv.gz`, `train1.csv.gz` (kiểm chứng `0.072%` báo động giả) hoặc **tải lên file `.csv` / `.csv.gz` bất kỳ**, chuyển đổi cả 4 mô hình (`Random Forest`, `Decision Tree`, `SVM`, `KNN`), xem đồ thị cảm biến + vùng cảnh báo đỏ đối chiếu với nhãn thực tế, ma trận nhầm lẫn và bấm nút **"Mô phỏng Thời gian thực"**.
2. **Cách chứng minh Web chạy mô hình thật 100%, KHÔNG fix cứng (Zero-Trust Audit):**
   - **Tải file mẫu sạch (không cột `attack`) & Tự sửa kiểm chứng:** Bấm nút **"Tải CSV mẫu sạch (không nhãn)"** để lấy `3,000` dòng bình thường từ `train1` (đã xóa sạch cột `attack`). Mở bằng Excel/Notepad sửa bất kỳ đoạn dòng nào (ví dụ tăng đột ngột `P1_PIT01` hoặc đảo `P1_LCV01D`) rồi **Upload lại lên Web** — đồ thị sẽ bật vùng đỏ cảnh báo đúng đoạn bạn vừa sửa!
   - **Tải CSV kết quả & Xem Audit Trace:** Sau mỗi lần chạy, Web hiển thị **SHA-256** của tệp vừa phân tích, kích thước ma trận đầu vào `(N, 50)` gửi vào `model.predict()`, tên file `.joblib` đã nạp và nút **"Tải CSV kết quả dự đoán"** (có cả xác suất `%` tấn công từng giây).
   - Có thể mở thêm `F12 -> Network` trên trình duyệt để thấy API `POST /api/analyze-upload` hoặc `/api/analyze-preset` chạy trực tiếp.
3. **Tab 2 – So sánh 4 Thuật toán (Baseline vs Tối ưu):** Biểu đồ đối chiếu F1-score, bảng chỉ số đầy đủ và bảng phát hiện `17/17` kịch bản tấn công mới.
4. **Tab 3 & Tab 4:** Tổng quan kiến trúc 4 phân hệ `HAI-21.03`, thống kê EDA và thư viện 9 biểu đồ chất lượng cao.

### Lưu ý khi tự tay sửa file CSV bằng Excel để kiểm chứng mô hình:
- **Sửa cột nào và sửa như thế nào thì mô hình báo `Attack`?**
  - Mô hình dự đoán dựa trên **Top 50 đặc trưng động học** (tốc độ biến thiên `diff1`, độ rung lắc 5 giây `rstd5`, độ lệch 30 giây `dev30`, sai lệch van `D - Z`).
  - Nếu bạn sửa **mạnh và rõ rệt** một trong các cảm biến/van quan trọng của phân hệ `P1` (ví dụ `P1_LCV01D` từ ~`12` nhảy lên `60–80`, `P1_PCV01D`, `P1_LIT01` từ ~`400` nhảy lên `520`, hoặc `P1_FT01`) trong **một đoạn `10–30` dòng liên tiếp** $\rightarrow$ Web sẽ bật vùng đỏ cảnh báo `Attack` ngay tại đoạn đó (lưu ý nếu chỉ sửa gắt đúng 1 dòng đơn lẻ, cửa sổ trượt 5 giây có thể khiến cảnh báo lan nhẹ `2–5` giây kề sau).
  - Nếu bạn chỉ sửa nhẹ trong biên độ dao động tự nhiên (ví dụ `402.1` thành `402.5`) hoặc sửa vào `19` cột hằng số đã bị lọc bỏ (`P1_STSP`, `P2_ASD`...) $\rightarrow$ mô hình **vẫn giữ `Normal`**, chứng minh không bị báo động giả bởi nhiễu nhỏ.
- **Lưu ý kỹ thuật khi dùng Microsoft Excel:** Khi Save file `.csv` trên Excel, hãy chọn định dạng **CSV (Comma delimited)** và bảo đảm dấu phân cách cột vẫn là dấu phẩy `,` (tránh trường hợp Excel đổi thành dấu `;` theo cài đặt vùng Windows).

*(Tùy chọn nâng cao qua CLI: có thể chạy thêm `.\.venv\Scripts\python.exe -m src.predict --input data\raw\hai-21.03\test4.csv.gz` và `.\.venv\Scripts\python.exe -m src.episode_analysis`.)*

---

## 10. Danh mục Hồ sơ Bàn giao (Báo cáo Word, Slide PowerPoint, Biểu đồ)

| Tài liệu | Đường dẫn | Nội dung |
| :--- | :--- | :--- |
| **Báo cáo ĐATN hoàn chỉnh (Word)** | `report/Bao_cao_DATN_Tran_Nhat_Minh.docx` | Đầy đủ Trang bìa, Lời cam đoan, Mục lục, **5 Chương chuẩn Đề cương**, bảng biểu số liệu, **chèn sẵn 9 biểu đồ**, Tài liệu tham khảo và Cam kết AI. |
| **Báo cáo ĐATN bản Markdown** | `report/Tong_hop_ket_qua_thuc_nghiem_va_bao_cao.md` | Tổng hợp nhanh toàn bộ bảng số liệu và danh mục biểu đồ. |
| **Slide Bảo vệ (PowerPoint)** | `report/Slide_Bao_Ve_DATN_Tran_Nhat_Minh.pptx` | **16 Slide hoàn chỉnh** kèm biểu đồ thực nghiệm và **Speaker Notes (lời thuyết trình mẫu)** ở từng slide. |
| **Kịch bản bảo vệ & Demo** | `docs/04_kich_ban_thuyet_trinh_va_demo.md` | Hướng dẫn từng phút lên trình bày, chạy demo và xử lý tình huống. |
| **Tài liệu kỹ thuật bổ trợ** | `docs/01_phan_tich_yeu_cau_va_thiet_ke.md`, `docs/02_khung_bao_cao_5_chuong.md`, `docs/03_huong_dan_bao_ve_va_slide.md` | Đặc tả hệ thống, dàn ý 5 chương, dàn ý slide. |
| **Biểu đồ & Bảng kết quả** | `results/figures/` (`9` ảnh PNG) & `results/metrics/` | Toàn bộ ma trận nhầm lẫn, biểu đồ so sánh trước/sau tối ưu, feature importance. |

---

## 11. Bộ câu hỏi Hội đồng thường hỏi & Cách trả lời chuẩn xác

1. **Tại sao em lại chọn bộ dữ liệu HAI-21.03 mà không làm nhiều hệ thống cùng lúc?**
   - *Trả lời:* Với phạm vi đồ án tốt nghiệp cá nhân trong 10 tuần, việc tập trung vào **1 hệ thống công nghiệp duy nhất** (testbed HAI-21.03 gồm Nồi hơi, Tua-bin, Xử lý nước và mô phỏng HIL) giúp nghiên cứu sâu bản chất vật lý của 79 cảm biến/van/bơm và kiểm chứng chặt chẽ trên **50 kịch bản tấn công khác nhau**, thay vì làm dàn trải nhiều hệ thống nhưng thiếu chiều sâu.
2. **Dữ liệu mất cân bằng (chỉ 2.2% là tấn công), tại sao không dùng Accuracy để chọn mô hình tốt nhất?**
   - *Trả lời:* Nếu một mô hình đoán bừa toàn bộ là `Normal` thì Accuracy vẫn đạt `~97.5%` trên tập Test, nhưng hoàn toàn vô dụng vì bỏ sót `100%` tấn công (`Recall = 0`). Vì vậy em dùng **F1-score**, **Recall**, **Precision**, **Confusion Matrix** và **FPR** làm thước đo chính.
3. **Tại sao ở Baseline, Random Forest lại có F1 rất thấp (`0.2330`) và báo động giả cao (`9.423%`), rồi sau khi tối ưu lại vọt lên `0.7419`?**
   - *Trả lời:* Qua phân tích độ dịch chuyển cảm biến, các biến thô như lưu lượng `P1_FT01` hay mức nước `P1_LIT01` thay đổi mức trung bình một cách tự nhiên giữa các ngày (`test1..test3` so với `test4..test5`). Cây quyết định Baseline chia ngưỡng dựa trên giá trị tuyệt đối nên bị quá khớp theo ngày cũ. Sau khi chuyển sang **đặc trưng động học bất biến theo miền** (`diff1`, `rolling std 5s`, độ lệch khỏi trung bình 30s `dev30`, sai lệch `D - Z`) và tinh chỉnh bằng **Leave-One-File-Out CV (`GroupKFold`)**, mô hình học được *hành vi bất thường cục bộ* nên thích nghi tốt với ngày mới và giảm cảnh báo giả hơn 30 lần (còn `0.305%`).
4. **Trong 4 thuật toán, em chọn thuật toán nào để triển khai thực tế và vì sao?**
   - *Trả lời:* Chọn **Random Forest tối ưu (`n=150, depth=16, leaf=3`)** vì đạt `F1-score` cao nhất (**`0.7419`**), `Accuracy = 0.9884`, `FPR` trên 60 giờ vận hành bình thường `train1` chỉ **`0.072%`**, tốc độ dự đoán đạt **`~457,000` mẫu/giây** (`0.289s` cho toàn bộ tập Test, nhanh hơn ~80–100 lần so với KNN/SVM) và phát hiện được **`17/17` (`100%`)** kịch bản tấn công mới.
5. **Điểm hạn chế và hướng phát triển tiếp theo của đề tài là gì?**
   - *Trả lời:* Hiện tại mô hình mới kiểm thử trên dữ liệu CSV từ mô phỏng HIL (chưa tích hợp trực tiếp vào hệ thống SCADA/PLC đang sản xuất và chưa tự động ngăn chặn tấn công — đúng giới hạn trong đề cương). Hướng phát triển tiếp theo là thử nghiệm mạng nơ-ron chuỗi thời gian (**LSTM / 1D-CNN / Autoencoder**), phát hiện trực tuyến qua luồng **OPC-UA/MQTT** và mở rộng phân loại đa lớp chỉ rõ phân hệ nào (`P1`, `P2` hay `P3`) đang bị tấn công.
6. **Tại sao trong dữ liệu lại lấy `test1..test3` để train mô hình mà không lấy `train1`?**
   - *Trả lời:* File `train1` gốc của HAI được tạo cho bài toán học không giám sát nên 100% các dòng đều mang nhãn `attack = 0` (hoàn toàn không có mẫu tấn công). Trong khi đó, 4 thuật toán của đề tài (`Decision Tree`, `Random Forest`, `SVM`, `KNN`) là học máy có giám sát nên bắt buộc cần cả mẫu `0` và `1` khi học. Vì vậy em tách nhóm dữ liệu có nhãn theo đúng mốc thời gian độc lập: dùng `test1..test3` (`33` kịch bản đầu) để huấn luyện, giữ độc lập hoàn toàn `test4..test5` (`17` kịch bản mới cách 2 tuần sau) để kiểm thử, và dùng `train1` (`216,001` giây sạch) để kiểm chứng tỷ lệ báo động giả (`0.072%`).
7. **Làm sao chứng minh kết quả trên Web không phải vẽ sẵn/fix cứng và làm sao biết mô hình thực sự bắt được tấn công?**
   - *Trả lời:* Có 3 bằng chứng rõ ràng: (1) Trên đồ thị Web, vùng đỏ mô hình tự dự đoán trùng khớp với các vạch cam nhãn chuẩn ngay tại những thời điểm cảm biến giật bất thường, còn các đoạn bình thường kéo dài không bị tô đỏ; (2) Mã nguồn `web/server.py` gọi trực tiếp `model.predict()` sau khi cắt bỏ cột `attack` và hiển thị `SHA-256` hash + ma trận `(N, 50)` thực thi; (3) Có thể bấm nút **"Tải CSV mẫu sạch (không nhãn)"**, tự mở bằng Excel sửa bất kỳ đoạn dòng nào rồi **Upload ngược lại Web** — mô hình lập tức phát hiện đúng đoạn vừa sửa.
