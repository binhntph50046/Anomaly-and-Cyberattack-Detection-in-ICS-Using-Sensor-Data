# Phát hiện Tấn công Mạng trong Hệ thống Công nghiệp (HAI-21.03)

Đồ án Tốt nghiệp Ngành Công nghệ Thông tin – Đại học Đại Nam  
- **Sinh viên thực hiện:** Trần Nhật Minh (MSV: `1771020478` – Lớp `CNTT 17-02`)  
- **Giảng viên hướng dẫn:** Th.s Vũ Hải Canh  
- **Hệ thống & Bộ dữ liệu:** [HAI Security Dataset (`hai-21.03`)](https://github.com/icsdataset/hai) — Testbed hệ thống điều khiển công nghiệp (Boiler P1, Turbine P2, Water Treatment P3, HIL P4).

---

## 1. Công nghệ sử dụng (theo Đề cương)
- **Ngôn ngữ:** Python 3.11+
- **Xử lý & lưu trữ dữ liệu:** CSV, Pandas, NumPy
- **Học máy & đánh giá:** Scikit-learn (`DecisionTreeClassifier`, `RandomForestClassifier`, `SVC`, `KNeighborsClassifier`), Confusion Matrix (`Accuracy`, `Precision`, `Recall`, `F1-score`)
- **Trực quan hóa:** Matplotlib
- **Quản lý mã nguồn:** Git / GitHub

---

## 2. Cấu trúc Thư mục
```text
├── requirements.txt          # Thư viện Python cần thiết
├── src/
│   ├── config.py             # Cấu hình đường dẫn, tham số mô hình, danh sách tệp HAI-21.03
│   ├── data_loader.py        # Tải và đọc các tệp CSV.GZ của HAI-21.03
│   ├── eda.py                # Phân tích dữ liệu khám phá (EDA) và sinh biểu đồ
│   ├── preprocessing.py      # Làm sạch, xử lý thiếu/ngoại lai và chuẩn hóa (Train-only fit)
│   ├── feature_engineering.py# Trích xuất đặc trưng biến thiên theo thời gian (diff1, rolling std)
│   ├── train.py              # Huấn luyện & đánh giá 4 mô hình Baseline
│   ├── optimize.py           # Chọn đặc trưng, tinh chỉnh siêu tham số & đánh giá mô hình tối ưu
│   └── predict.py            # Dự đoán trên tệp dữ liệu cảm biến CSV mới
├── data/                     # Dữ liệu gốc (raw/) và dữ liệu đã xử lý (processed/)
├── models/                   # Mô hình & pipeline đã lưu (.joblib)
└── results/
    ├── figures/              # Biểu đồ EDA, Confusion Matrix, so sánh mô hình (.png)
    └── metrics/              # Bảng chỉ số thực nghiệm (.csv, .json)
```

---

## 3. Hướng dẫn Cài đặt & Chạy Chương trình

### Bước 1: Tạo môi trường ảo và cài thư viện
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Bước 2: Tải dữ liệu `HAI-21.03` và chạy Phân tích Khám phá (EDA)
```powershell
python -m src.data_loader
python -m src.eda
```

### Bước 3: Huấn luyện & Đánh giá 4 mô hình Baseline
```powershell
python -m src.train
```

### Bước 4: Tối ưu mô hình (Feature Engineering + Feature Selection + Hyperparameter Tuning)
```powershell
python -m src.optimize
```

### Bước 5: Kiểm thử dự đoán và phân tích phát hiện theo kịch bản tấn công
```powershell
python -m src.predict --input data/raw/hai-21.03/test4.csv.gz --output results/metrics/predictions_test4.csv
python -m src.predict --input data/raw/hai-21.03/test5.csv.gz --output results/metrics/predictions_test5.csv
python -m src.episode_analysis
```

Hoặc chạy toàn bộ pipeline từ đầu đến cuối bằng 1 lệnh:
```powershell
python -m src.run_all
```

---

## 4. Tóm tắt Kết quả Thực nghiệm (Tập Test độc lập `test4 + test5`, `132,002` mẫu)
- **Baseline (60 biến cảm biến gốc):** Mô hình tốt nhất là `SVM (RBF)` với `F1 = 0.6008`, `Accuracy = 0.9805`. Các mô hình cây (`Random Forest` `F1 = 0.2330`) bị giảm Precision khi gặp dịch chuyển tải vận hành giữa các ngày.
- **Tối ưu hóa (50 đặc trưng bất biến theo miền + tinh chỉnh bằng GroupKFold):**
  - **Random Forest (`n=150, depth=16, leaf=3`):** `Accuracy = 0.9884`, `Precision = 0.8486`, `Recall = 0.6590`, **`F1-score = 0.7419`**, `FPR = 0.305%`, `FPR trên train1 = 0.072%`, phát hiện **17/17 (100%)** kịch bản tấn công mới.
  - **SVM (`C=2, rbf`):** `Accuracy = 0.9845`, `Precision = 0.6886`, `Recall = 0.7064`, `F1-score = 0.6974`.
  - **KNN (`k=9, distance`):** `Accuracy = 0.9869`, `Precision = 0.8705`, `Recall = 0.5645`, `F1-score = 0.6849`, `FPR = 0.218%`.
  - **Decision Tree (`depth=10, leaf=10`):** `Accuracy = 0.9846`, `Precision = 0.7647`, `Recall = 0.5624`, `F1-score = 0.6481`.
