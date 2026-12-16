"""Generate the 16-slide defense presentation (.pptx) with embedded charts and speaker notes."""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

BASE_DIR = Path(__file__).resolve().parent.parent
FIGURES_DIR = BASE_DIR / "results" / "figures"
OUTPUT_PPTX = BASE_DIR / "report" / "Slide_Bao_Ve_DATN_Tran_Nhat_Minh.pptx"

NAVY = RGBColor(0x1B, 0x36, 0x5D)
TEAL = RGBColor(0x2A, 0x9D, 0x8F)
DARK = RGBColor(0x22, 0x22, 0x22)
MUTED = RGBColor(0x55, 0x55, 0x55)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT_BG = RGBColor(0xF4, 0xF7, 0xFA)


def add_header(slide, title: str, subtitle: str = "") -> None:
    shape = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(1.05))
    shape.fill.solid()
    shape.fill.fore_color.rgb = NAVY
    shape.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.5), Inches(0.15), Inches(12.3), Inches(0.8))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = title
    r.font.size = Pt(24)
    r.font.bold = True
    r.font.color.rgb = WHITE

    if subtitle:
        p2 = tf.add_paragraph()
        r2 = p2.add_run()
        r2.text = subtitle
        r2.font.size = Pt(13)
        r2.font.color.rgb = RGBColor(0xD0, 0xE2, 0xF2)


def add_bullets(slide, items: list[tuple[str, str]], left: float = 0.6, top: float = 1.35, width: float = 12.1, height: float = 5.4, font_size: int = 16) -> None:
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    for idx, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(10)
        if lead:
            r1 = p.add_run()
            r1.text = "• " + lead
            r1.font.bold = True
            r1.font.size = Pt(font_size)
            r1.font.color.rgb = NAVY
        r2 = p.add_run()
        r2.text = body if lead else "• " + body
        r2.font.size = Pt(font_size)
        r2.font.color.rgb = DARK


def add_table(slide, headers: list[str], rows: list[list[str]], left: float, top: float, width: float, height: float, font_size: int = 12) -> None:
    tbl_shape = slide.shapes.add_table(1 + len(rows), len(headers), Inches(left), Inches(top), Inches(width), Inches(height))
    tbl = tbl_shape.table
    for c_idx, h in enumerate(headers):
        cell = tbl.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = h
        r.font.bold = True
        r.font.size = Pt(font_size)
        r.font.color.rgb = WHITE

    for r_idx, row in enumerate(rows):
        for c_idx, val in enumerate(row):
            cell = tbl.cell(r_idx + 1, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = LIGHT_BG if r_idx % 2 == 1 else WHITE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if c_idx == 0 else PP_ALIGN.CENTER
            r = p.add_run()
            r.text = val
            r.font.size = Pt(font_size - 0.5)
            r.font.color.rgb = DARK


def add_img(slide, fname: str, left: float, top: float, width: float) -> None:
    path = FIGURES_DIR / fname
    if path.exists():
        slide.shapes.add_picture(str(path), Inches(left), Inches(top), width=Inches(width))


def set_notes(slide, text: str) -> None:
    notes_slide = slide.notes_slide
    notes_slide.notes_text_frame.text = text


def build_slides() -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # Slide 1: Cover
    s1 = prs.slides.add_slide(blank)
    bg = s1.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = NAVY
    bg.line.fill.background()

    tb = s1.shapes.add_textbox(Inches(0.9), Inches(0.8), Inches(11.5), Inches(6.0))
    tf = tb.text_frame
    tf.word_wrap = True
    for txt, size, bold, color in [
        ("TRƯỜNG ĐẠI HỌC ĐẠI NAM  |  KHOA CÔNG NGHỆ THÔNG TIN", 16, True, RGBColor(0x9E, 0xC5, 0xFE)),
        ("\nĐỒ ÁN TỐT NGHIỆP", 22, True, WHITE),
        ("\nPHÁT HIỆN TẤN CÔNG MẠNG TRONG HỆ THỐNG CÔNG NGHIỆP\nDỰA TRÊN HỌC MÁY VÀ PHÂN TÍCH DỮ LIỆU CẢM BIẾN", 28, True, RGBColor(0x80, 0xED, 0x99)),
        ("\nSinh viên thực hiện: Trần Nhật Minh  (MSV: 1771020478 – Lớp CNTT 17-02)", 17, False, WHITE),
        ("Giảng viên hướng dẫn: Th.s Vũ Hải Canh", 17, False, WHITE),
        ("Hà Nội – 2027", 15, True, RGBColor(0xD0, 0xE2, 0xF2)),
    ]:
        p = tf.paragraphs[0] if len(tf.paragraphs[0].text) == 0 and txt.startswith("TRƯỜNG") else tf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = txt
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = color
    set_notes(s1, "Kính thưa quý thầy cô trong Hội đồng. Em là Trần Nhật Minh, sinh viên lớp CNTT 17-02. Hôm nay em xin trình bày Đồ án Tốt nghiệp với đề tài: Phát hiện tấn công mạng trong hệ thống công nghiệp dựa trên học máy và phân tích dữ liệu cảm biến, dưới sự hướng dẫn của Thầy Th.s Vũ Hải Canh.")

    # Slide 2: Bối cảnh & Lý do
    s2 = prs.slides.add_slide(blank)
    add_header(s2, "1. Bối cảnh & Lý do chọn đề tài", "An ninh mạng cho hệ thống điều khiển công nghiệp (SCADA, PLC, DCS)")
    add_bullets(s2, [
        ("Chuyển đổi số Công nghiệp 4.0: ", "Các hệ thống SCADA, PLC, DCS ngày càng kết nối mạng IT và IoT để giám sát và điều khiển từ xa."),
        ("Nguy cơ mất an toàn nghiêm trọng: ", "Tin tặc có thể giả mạo số liệu cảm biến (nhiệt độ, áp suất, lưu lượng), can thiệp tín hiệu điều khiển van/bơm hoặc làm gián đoạn dây chuyền."),
        ("Hạn chế của bảo mật truyền thống: ", "Các quy tắc tĩnh hoặc chữ ký khó nhận diện các biến động bất thường tinh vi trên tín hiệu vật lý."),
        ("Hướng tiếp cận: ", "Ứng dụng Học máy (Machine Learning) phân tích chuỗi dữ liệu cảm biến để tự động phân biệt trạng thái Bình thường và Tấn công."),
    ])
    set_notes(s2, "Khi các nhà máy kết nối SCADA, PLC, DCS ra mạng bên ngoài, rủi ro bị giả mạo cảm biến hoặc đổi lệnh điều khiển là rất lớn. Đồ án hướng đến dùng học máy phân tích trực tiếp dữ liệu cảm biến vật lý để phát hiện sớm bất thường.")

    # Slide 3: Mục tiêu & Phạm vi
    s3 = prs.slides.add_slide(blank)
    add_header(s3, "2. Mục tiêu & Phạm vi Đề tài", "Bám sát Đề cương đã phê duyệt – Tập trung chuyên sâu 1 hệ thống duy nhất")
    add_bullets(s3, [
        ("Mục tiêu chính: ", "Khảo sát tấn công ICS, lựa chọn & xây dựng 4 mô hình (Decision Tree, Random Forest, SVM, KNN), đánh giá qua Accuracy/Precision/Recall/F1/Confusion Matrix và đề xuất cải thiện giảm cảnh báo sai."),
        ("Giới hạn 1 hệ thống duy nhất: ", "Nghiên cứu sâu trên bộ dữ liệu công khai HAI-21.03 (không dàn trải nhiều hệ thống) với 50 kịch bản tấn công đa dạng."),
        ("Công nghệ chuẩn đề cương: ", "Python 3.11, CSV, Pandas, NumPy, Scikit-learn, Matplotlib và Git/GitHub."),
        ("Giới hạn chưa thực hiện (Mục 4.2): ", "Chưa triển khai trực tiếp trên hệ thống nhà máy đang chạy thực tế và chưa xây dựng cơ chế tự động ngăn chặn."),
    ])
    set_notes(s3, "Về phạm vi, do thực hiện cá nhân trong thời gian đồ án, em giới hạn nghiên cứu chuyên sâu trên đúng 1 hệ thống công nghiệp duy nhất là testbed HAI-21.03, tuân thủ đúng bộ công nghệ Python, Pandas, NumPy, Scikit-learn, Matplotlib và chưa can thiệp tự động ngăn chặn trên hệ thống thật.")

    # Slide 4: Hệ thống HAI-21.03
    s4 = prs.slides.add_slide(blank)
    add_header(s4, "3. Hệ thống mục tiêu: Testbed Công nghiệp HAI-21.03", "HIL-based Augmented ICS Security Dataset (1 mẫu/giây, 79 biến cảm biến/điều khiển)")
    add_bullets(s4, [
        ("P1 – Boiler Process (Emerson Ovation DCS): ", "Truyền nhiệt nồi hơi áp suất thấp, cảm biến mức nước, lưu lượng, áp suất, nhiệt độ và van điều tiết."),
        ("P2 – Turbine Process (GE Mark VIe DCS): ", "Mô phỏng tua-bin quay tốc độ cao (rpm) và cơ cấu điều tốc."),
        ("P3 – Water Treatment Process (Siemens S7-300 PLC): ", "Bơm/xả nước giữa bể chứa trên và bể dưới."),
        ("P4 – HIL Simulation (dSPACE SCALEXIO + S7-1500 PLC): ", "Đồng bộ hóa phát điện tua-bin hơi và thủy điện tích năng qua OPC-UA."),
        ("Chất lượng dữ liệu thực tế: ", "0 giá trị thiếu, 0 giá trị trùng lặp; có 19 cột hằng số tự động được lọc bỏ còn 60 cảm biến hoạt động."),
    ], font_size=15)
    set_notes(s4, "Hệ thống HAI-21.03 mô phỏng một nhà máy phát điện tích hợp gồm 4 phân hệ liên kết: Nồi hơi P1, Tua-bin P2, Xử lý nước P3 và Mô phỏng phần cứng trong vòng lặp P4. Dữ liệu thu mỗi giây 1 mẫu gồm 79 biến cảm biến và cơ cấu chấp hành.")

    # Slide 5: EDA Phân bố lớp
    s5 = prs.slides.add_slide(blank)
    add_header(s5, "4. Phân tích Dữ liệu Khám phá (EDA)", "Tổng cộng 402,005 mẫu có nhãn (50 kịch bản tấn công, tỷ lệ Attack ~2.23%)")
    add_img(s5, "eda_class_distribution.png", 0.4, 1.3, 7.2)
    add_img(s5, "eda_subprocess_attacks.png", 7.8, 1.5, 5.1)
    set_notes(s5, "Biểu đồ cho thấy dữ liệu mất cân bằng rất rõ: lớp Attack chỉ chiếm khoảng 2.23% trên tổng số 402,005 mẫu của test1 đến test5, trong đó tấn công tập trung nhiều nhất vào phân hệ Nồi hơi P1 (7,037 mẫu). Do mất cân bằng, ta không thể chỉ nhìn vào Accuracy.")

    # Slide 6: Biến động cảm biến khi có tấn công
    s6 = prs.slides.add_slide(blank)
    add_header(s6, "5. Quan sát Tín hiệu Cảm biến khi bị Tấn công (test1)", "Các tín hiệu van/lưu lượng phản ứng đột biến tức thời tại các khoảng Attack = 1")
    add_img(s6, "eda_sensor_timeline_test1.png", 1.1, 1.25, 11.1)
    set_notes(s6, "Trên đồ thị thời gian của tệp test1, có thể thấy rõ tại các thời điểm màu đỏ Attack = 1, các biến điều khiển van như P1_LCV01D hay P1_PCV02Z xuất hiện dao động hoặc bước nhảy bất thường. Đây là cơ sở vật lý để ta thiết kế đặc trưng động học.")

    # Slide 7: Chiến lược chia dữ liệu
    s7 = prs.slides.add_slide(blank)
    add_header(s7, "6. Chiến lược Chia dữ liệu Chống Rò rỉ (Leakage-Free)", "Tách độc lập theo tệp/kịch bản thời gian — Kiểm chứng trên 17 cuộc tấn công hoàn toàn mới")
    add_table(
        s7,
        ["Tập dữ liệu", "Tệp nguồn", "Số mẫu", "Bình thường", "Tấn công", "Số kịch bản", "Mục đích"],
        [
            ["Pure Normal Validation", "train1.csv.gz", "216,001", "216,001", "0 (0.00%)", "0", "Kiểm chứng FPR trong 60h chạy sạch"],
            ["Tập Huấn luyện (Train)", "test1..test3", "270,003", "264,390", "5,613 (2.08%)", "33", "Huấn luyện & GroupKFold CV"],
            ["Tập Kiểm thử (Test)", "test4..test5", "132,002", "128,668", "3,334 (2.53%)", "17", "Đánh giá trên 17 tấn công chưa thấy"],
        ],
        left=0.6, top=1.45, width=12.1, height=2.6, font_size=13,
    )
    add_bullets(s7, [
        ("Tại sao không trộn ngẫu nhiên 80/20? ", "Trộn dòng chuỗi thời gian gây rò rỉ dữ liệu giữa các giây liền kề trong cùng 1 cuộc tấn công, làm điểm số cao ảo."),
        ("Chuẩn hóa không rò rỉ: ", "StandardScaler chỉ fit trên tập Train (test1..test3) rồi mới biến đổi sang Test (test4..test5) và train1."),
    ], top=4.4, height=2.5, font_size=15)
    set_notes(s7, "Điểm quan trọng về mặt khoa học là em không trộn ngẫu nhiên các dòng dữ liệu. Thay vào đó, em huấn luyện trên 33 kịch bản ở test1..test3 và kiểm thử độc lập trên 17 kịch bản hoàn toàn mới của test4..test5, đồng thời dùng 216,001 giây thuần bình thường của train1 để kiểm chứng báo động giả.")

    # Slide 8: Pipeline & 4 thuật toán
    s8 = prs.slides.add_slide(blank)
    add_header(s8, "7. Kiến trúc Pipeline 5 Bước & 4 Thuật toán Học máy", "Thực hiện theo đúng Mục 6 Đề cương trên nền Python + Scikit-learn")
    add_bullets(s8, [
        ("Pipeline 5 bước: ", "Đọc CSV -> Tiền xử lý (lọc 19 cột hằng số, StandardScaler) -> Trích xuất & chọn đặc trưng -> Huấn luyện -> Đánh giá."),
        ("Decision Tree: ", "Phân nhánh theo ngưỡng rõ ràng, dự đoán nhanh nhất nhưng dễ overfitting nếu cây quá sâu."),
        ("Random Forest: ", "Kết hợp 150 cây quyết định bỏ phiếu đa số, giảm phương sai, chống nhiễu tốt."),
        ("SVM (RBF Kernel): ", "Tìm siêu phẳng biên phân cách tối ưu trong không gian chuẩn hóa, tách phi tuyến tốt."),
        ("KNN (K-Nearest Neighbors): ", "Phân loại theo k láng giềng gần nhất, không tốn thời gian huấn luyện nhưng dự đoán chậm trên tập lớn."),
    ], font_size=15.5)
    set_notes(s8, "Pipeline của em thực hiện 5 bước đúng đề cương và so sánh công bằng 4 thuật toán được chỉ định là Decision Tree, Random Forest, SVM và KNN.")

    # Slide 9: Baseline results
    s9 = prs.slides.add_slide(blank)
    add_header(s9, "8. Kết quả Kịch bản 1: Baseline (60 cảm biến thô)", "Các mô hình cây bị quá khớp mức vận hành ngày cũ, nhiều cảnh báo giả trên Test")
    add_table(
        s9,
        ["Thuật toán", "Accuracy", "Precision", "Recall", "F1-score", "FPR Test", "FPR train1"],
        [
            ["Decision Tree", "0.9586", "0.3071", "0.5096", "0.3832", "2.980%", "4.998%"],
            ["Random Forest", "0.8983", "0.1439", "0.6113", "0.2330", "9.423%", "6.706%"],
            ["SVM (RBF)", "0.9805", "0.6228", "0.5804", "0.6008", "0.911%", "0.522%"],
            ["KNN (k=5)", "0.9793", "0.6440", "0.4070", "0.4988", "0.583%", "0.594%"],
        ],
        left=0.5, top=1.3, width=6.0, height=2.5, font_size=12,
    )
    add_img(s9, "baseline_confusion_matrices.png", 6.7, 1.25, 6.2)
    add_bullets(s9, [
        ("Phát hiện ở Baseline: ", "Random Forest mặc định bị 12,124 cảnh báo giả (F1=0.2330) do mức tải P1_FT01, P1_LIT01 dịch chuyển giữa các ngày."),
    ], left=0.5, top=4.1, width=6.0, height=2.2, font_size=14)
    set_notes(s9, "Ở kịch bản Baseline dùng 60 giá trị cảm biến thô, SVM đạt F1 cao nhất là 0.6008, trong khi Random Forest bị 12,124 cảnh báo sai do học thuộc mức giá trị tuyệt đối của các ngày cũ trong tập Train.")

    # Slide 10: Optimization strategy
    s10 = prs.slides.add_slide(blank)
    add_header(s10, "9. Giải pháp Cải thiện Mô hình (Đáp ứng Mục 3.2.5)", "Chuyển từ giá trị tuyệt đối sang đặc trưng động học bất biến theo miền vận hành")
    add_bullets(s10, [
        ("1. Đặc trưng biến thiên 1 giây (diff1): ", "Nắm bắt bước nhảy đột ngột khi cảm biến bị giả mạo hoặc van bị ép đổi trạng thái."),
        ("2. Độ dao động cục bộ 5 giây (rstd5): ", "Phát hiện rung lắc bất thường trong cửa sổ trượt ngắn (tính riêng từng tệp)."),
        ("3. Độ lệch so với trung bình trượt 30 giây (dev30): ", "Loại bỏ ảnh hưởng dịch chuyển tải nền giữa các ngày, chỉ giữ phần lệch cục bộ."),
        ("4. Sai lệch điều khiển (D - Z residual): ", "Đo chênh lệch giữa lệnh đặt (Demand) và vị trí van thực tế (Feedback)."),
        ("5. Chọn lọc & Tinh chỉnh GroupKFold: ", "Chọn top 50/246 đặc trưng và tinh chỉnh siêu tham số bằng Leave-One-File-Out CV."),
    ], font_size=15)
    set_notes(s10, "Để khắc phục việc cây bị nhiễu bởi mức tải thay đổi giữa các ngày, em bổ sung 4 nhóm đặc trưng bất biến theo miền gồm diff1, rolling std 5 giây, độ lệch so với trung bình 30 giây và sai số điều khiển D-Z, sau đó chọn top 50 đặc trưng và tinh chỉnh siêu tham số bằng GroupKFold.")

    # Slide 11: Feature importance
    s11 = prs.slides.add_slide(blank)
    add_header(s11, "10. Top 15 Đặc trưng Bất biến Quan trọng nhất", "Các đặc trưng rstd5, dev30 và diff1 của nhóm cảm biến P1 chiếm ưu thế rõ rệt")
    add_img(s11, "top_feature_importances.png", 1.3, 1.25, 10.6)
    set_notes(s11, "Biểu đồ Gini Importance cho thấy các đặc trưng mới tạo như độ dao động 5 giây và độ lệch 30 giây của mức nước P1_LIT01 và các van P1_LCV01D, P1_PCV01D, P1_FCV03D đóng góp quyết định vào khả năng nhận diện tấn công.")

    # Slide 12: Optimized results
    s12 = prs.slides.add_slide(blank)
    add_header(s12, "11. Kết quả Kịch bản 2: Mô hình Tối ưu hóa", "Random Forest dẫn đầu với F1 = 0.7419, Accuracy = 0.9884, FPR = 0.305%")
    add_table(
        s12,
        ["Thuật toán", "Accuracy", "Precision", "Recall", "F1-score", "FPR Test", "FPR train1"],
        [
            ["Decision Tree", "0.9846", "0.7647", "0.5624", "0.6481", "0.448%", "0.191%"],
            ["Random Forest", "0.9884", "0.8486", "0.6590", "0.7419", "0.305%", "0.072%"],
            ["SVM (RBF)", "0.9845", "0.6886", "0.7064", "0.6974", "0.828%", "0.354%"],
            ["KNN (k=9)", "0.9869", "0.8705", "0.5645", "0.6849", "0.218%", "0.065%"],
        ],
        left=0.5, top=1.3, width=6.0, height=2.5, font_size=12,
    )
    add_img(s12, "optimized_confusion_matrices.png", 6.7, 1.25, 6.2)
    add_bullets(s12, [
        ("Bứt phá toàn diện: ", "Cả 4 thuật toán đều tăng mạnh F1-score; Random Forest giảm FP từ 12,124 xuống chỉ còn 392 mẫu trên 128,668 giây bình thường."),
    ], left=0.5, top=4.1, width=6.0, height=2.2, font_size=14)
    set_notes(s12, "Sau tối ưu hóa, Random Forest đạt F1 = 0.7419, Accuracy = 0.9884, Precision = 0.8486 và Recall = 0.6590; đặc biệt trên tập thuần bình thường train1 tỷ lệ báo động giả chỉ còn 0.072%.")

    # Slide 13: Before vs After + Runtime
    s13 = prs.slides.add_slide(blank)
    add_header(s13, "12. So sánh Trước – Sau Tối ưu & Hiệu năng Xử lý", "Random Forest dự đoán 132,002 mẫu trong 0.289s — nhanh gấp ~80–106 lần KNN/SVM")
    add_img(s13, "baseline_vs_optimized.png", 0.3, 1.4, 6.3)
    add_img(s13, "optimized_comparison.png", 6.75, 1.4, 6.3)
    set_notes(s13, "Nhìn biểu đồ so sánh, F1-score của Random Forest tăng hơn 3 lần và FPR giảm hơn 30 lần. Bên phải cho thấy về thời gian dự đoán, Random Forest chỉ mất 0.289 giây cho hơn 132 nghìn mẫu, vượt trội hoàn toàn so với 22.6 giây của KNN và 30.8 giây của SVM.")

    # Slide 14: Demo & Episode detection
    s14 = prs.slides.add_slide(blank)
    add_header(s14, "13. Demo Web SCADA Trực tiếp & Phát hiện 17/17 Kịch bản Mới", "Giao diện Web offline (http://127.0.0.1:8000) chạy Random Forest tối ưu trên dữ liệu thực")
    add_bullets(s14, [
        ("Khởi chạy nhanh (run_web_demo.bat): ", "Phân tích test4.csv.gz (39,601 mẫu) trong <100 ms, đạt Accuracy 98.88%, F1 = 0.7861, FPR = 0.252%."),
        ("Trực quan & Mô phỏng thời gian thực: ", "Hiển thị đồ thị cảm biến với vùng cảnh báo đỏ khớp vạch cam nhãn chuẩn và Ma trận nhầm lẫn."),
        ("Kiểm chứng chạy thật (không fix cứng): ", "Tải CSV mẫu sạch (không cột attack), tự sửa dữ liệu và Upload lại; kiểm tra SHA-256 & tải CSV kết quả."),
        ("Phát hiện cấp kịch bản (test4 + test5): ", "Phát hiện trúng 17 / 17 (100.0%) kịch bản tấn công mới (độ phủ lên tới 92.61%)."),
    ], font_size=15.5)
    set_notes(s14, "Ở phần demo trực tiếp, em mở giao diện Web SCADA offline tại localhost cổng 8000. Web chạy mô hình Random Forest tối ưu trực tiếp trên dữ liệu test4, có đồ thị cảm biến chồng lớp cảnh báo đỏ, mô phỏng thời gian thực, cho phép tải file mẫu không nhãn về tự sửa rồi upload lại để chứng minh không fix cứng, và đạt tỷ lệ phát hiện 17 trên 17 kịch bản tấn công mới.")

    # Slide 15: Criteria, Limitations, Future
    s15 = prs.slides.add_slide(blank)
    add_header(s15, "14. Đối chiếu Tiêu chí Đề cương, Hạn chế & Hướng phát triển", "Hoàn thành toàn diện 6 sản phẩm và 6 tiêu chí đánh giá (Mục 7 & 8 Đề cương)")
    add_bullets(s15, [
        ("Đáp ứng 6/6 tiêu chí: ", "Đủ mã nguồn Python sạch, mô hình đóng gói, 4 thuật toán so sánh, Accuracy/Precision/Recall/F1/Confusion Matrix, kiểm thử tốc độ và hướng dẫn sử dụng chi tiết."),
        ("Hạn chế còn tồn tại: ", "Chưa tích hợp trực tiếp vào dây chuyền SCADA thật, chưa có cơ chế tự động ngăn chặn, một số tấn công biến thiên cực chậm có độ phủ điểm thấp hơn."),
        ("Hướng phát triển: ", "Thử nghiệm mô hình chuỗi sâu (LSTM, Autoencoder), giám sát thời gian thực qua OPC-UA và phân loại đa lớp chỉ rõ phân hệ (P1, P2, P3) bị tấn công."),
    ], font_size=15.5)
    set_notes(s15, "Đề tài đã hoàn thành toàn bộ 6 sản phẩm và 6 tiêu chí đánh giá trong đề cương. Về hạn chế, mô hình mới kiểm thử ngoại tuyến trên testbed HAI và hướng phát triển tiếp theo là kết hợp học sâu chuỗi thời gian cùng giám sát thời gian thực.")

    # Slide 16: Conclusion & Q&A
    s16 = prs.slides.add_slide(blank)
    bg2 = s16.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg2.fill.solid()
    bg2.fill.fore_color.rgb = NAVY
    bg2.line.fill.background()

    tb2 = s16.shapes.add_textbox(Inches(1.0), Inches(2.2), Inches(11.3), Inches(3.2))
    tf2 = tb2.text_frame
    tf2.word_wrap = True
    for idx, (txt, size, color) in enumerate([
        ("TRÂN TRỌNG CẢM ƠN QUÝ THẦY CÔ TRONG HỘI ĐỒNG!", 28, RGBColor(0x80, 0xED, 0x99)),
        ("\nEm xin kính mời quý Thầy Cô đặt câu hỏi và góp ý cho đồ án.", 18, WHITE),
        ("\nSV: Trần Nhật Minh (1771020478)  |  GVHD: Th.s Vũ Hải Canh", 15, RGBColor(0xD0, 0xE2, 0xF2)),
    ]):
        p = tf2.paragraphs[0] if idx == 0 else tf2.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = txt
        r.font.size = Pt(size)
        r.font.bold = True
        r.font.color.rgb = color
    set_notes(s16, "Phần trình bày của em đến đây là kết thúc. Em xin trân trọng cảm ơn quý thầy cô đã lắng nghe và rất mong nhận được ý kiến nhận xét, câu hỏi phản biện từ Hội đồng.")

    OUTPUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUTPUT_PPTX))
    print(f"Saved PPTX slides to: {OUTPUT_PPTX}")


if __name__ == "__main__":
    build_slides()
