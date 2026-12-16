"""Generate the complete 5-chapter Graduation Thesis Report (.docx) aligned with the proposal."""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Inches, Pt, RGBColor

BASE_DIR = Path(__file__).resolve().parent.parent
FIGURES_DIR = BASE_DIR / "results" / "figures"
OUTPUT_DOCX = BASE_DIR / "report" / "Bao_cao_DATN_Tran_Nhat_Minh.docx"


def set_cell_shading(cell, fill_hex: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def add_page_number_footer(section) -> None:
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_pre = p.add_run("Trang ")
    run_pre.font.name = "Times New Roman"
    run_pre.font.size = Pt(11)

    fld_simple = OxmlElement("w:fldSimple")
    fld_simple.set(qn("w:instr"), "PAGE")
    p._p.append(fld_simple)


def add_toc_field(doc: Document) -> None:
    p = doc.add_paragraph()
    run = p.add_run()
    fld_char_begin = OxmlElement("w:fldChar")
    fld_char_begin.set(qn("w:fldCharType"), "begin")
    instr_text = OxmlElement("w:instrText")
    instr_text.set(qn("xml:space"), "preserve")
    instr_text.text = 'TOC \\o "1-3" \\h \\z \\u'
    fld_char_sep = OxmlElement("w:fldChar")
    fld_char_sep.set(qn("w:fldCharType"), "separate")
    fld_char_end = OxmlElement("w:fldChar")
    fld_char_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_char_begin)
    run._r.append(instr_text)
    run._r.append(fld_char_sep)
    run._r.append(fld_char_end)

    note = doc.add_paragraph(
        "(Lưu ý khi mở trong Microsoft Word: Nhấp chuột phải vào vùng Mục lục phía trên -> Update Field -> Update entire table để tự động điền số trang chính xác.)"
    )
    note.runs[0].italic = True
    note.runs[0].font.size = Pt(11)


def configure_styles(doc: Document) -> None:
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(3.0)
    section.right_margin = Cm(2.0)
    add_page_number_footer(section)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    normal.font.size = Pt(13)
    normal.paragraph_format.line_spacing = 1.4
    normal.paragraph_format.space_after = Pt(6)

    for level, size in [(1, 16), (2, 14), (3, 13)]:
        h = doc.styles[f"Heading {level}"]
        h.font.name = "Times New Roman"
        h.font.size = Pt(size)
        h.font.bold = True
        h.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)
        h.paragraph_format.space_before = Pt(10)
        h.paragraph_format.space_after = Pt(6)


def add_p(doc: Document, text: str, bold: bool = False, italic: bool = False, align=WD_ALIGN_PARAGRAPH.JUSTIFY) -> None:
    p = doc.add_paragraph()
    p.alignment = align
    r = p.add_run(text)
    r.bold = bold
    r.italic = italic
    return p


def add_bullet(doc: Document, lead: str, body: str) -> None:
    p = doc.add_paragraph(style="List Bullet")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r1 = p.add_run(lead)
    r1.bold = True
    p.add_run(body)


def add_table_styled(doc: Document, headers: list[str], rows: list[list[str]], caption: str | None = None) -> None:
    if caption:
        cap = doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = cap.add_run(caption)
        r.bold = True
        r.italic = True
        r.font.size = Pt(12)

    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER

    hdr_cells = tbl.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].text = h
        set_cell_shading(hdr_cells[i], "1B365D")
        for p in hdr_cells[i].paragraphs:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for r in p.runs:
                r.bold = True
                r.font.size = Pt(11)
                r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    for r_idx, row in enumerate(rows):
        row_cells = tbl.rows[r_idx + 1].cells
        bg = "F4F7FA" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row):
            row_cells[c_idx].text = val
            set_cell_shading(row_cells[c_idx], bg)
            for p in row_cells[c_idx].paragraphs:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c_idx == 0 else WD_ALIGN_PARAGRAPH.CENTER
                for run in p.runs:
                    run.font.size = Pt(10.5)
    doc.add_paragraph()


def add_figure(doc: Document, filename: str, caption: str, width_in: float = 6.0) -> None:
    img_path = FIGURES_DIR / filename
    if not img_path.exists():
        add_p(doc, f"[Thiếu hình ảnh: {img_path}]", italic=True)
        return
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.add_run().add_picture(str(img_path), width=Inches(width_in))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p_cap.add_run(caption)
    r.italic = True
    r.font.size = Pt(11.5)


def build_cover_page(doc: Document) -> None:
    for line, size, bold in [
        ("TRƯỜNG ĐẠI HỌC ĐẠI NAM", 15, True),
        ("KHOA CÔNG NGHỆ THÔNG TIN", 14, True),
        ("────────────────────", 12, False),
    ]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(line)
        r.bold = bold
        r.font.size = Pt(size)

    for _ in range(3):
        doc.add_paragraph()

    p_type = doc.add_paragraph()
    p_type.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p_type.add_run("ĐỒ ÁN TỐT NGHIỆP ĐẠI HỌC")
    r.bold = True
    r.font.size = Pt(20)
    r.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p_title.add_run(
        "PHÁT HIỆN TẤN CÔNG MẠNG TRONG HỆ THỐNG CÔNG NGHIỆP\n"
        "DỰA TRÊN HỌC MÁY VÀ PHÂN TÍCH DỮ LIỆU CẢM BIẾN"
    )
    r.bold = True
    r.font.size = Pt(16)

    p_en = doc.add_paragraph()
    p_en.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_en = p_en.add_run(
        "(Cyberattack Detection in Industrial Systems Based on Machine Learning and Sensor Data Analysis)"
    )
    r_en.italic = True
    r_en.font.size = Pt(13)

    for _ in range(3):
        doc.add_paragraph()

    info_lines = [
        ("Giảng viên hướng dẫn:", "Th.s Vũ Hải Canh"),
        ("Sinh viên thực hiện:", "Trần Nhật Minh"),
        ("Mã sinh viên:", "1771020478"),
        ("Lớp / Ngành:", "CNTT 17-02 / Hệ thống thông tin"),
        ("Thời gian thực hiện:", "01/12/2026 – 01/03/2027"),
    ]
    tbl = doc.add_table(rows=len(info_lines), cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    for idx, (k, v) in enumerate(info_lines):
        c0, c1 = tbl.rows[idx].cells
        c0.width = Cm(6.0)
        c1.width = Cm(8.5)
        c0.text = k
        c1.text = v
        c0.paragraphs[0].runs[0].bold = True

    for _ in range(3):
        doc.add_paragraph()

    p_loc = doc.add_paragraph()
    p_loc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_loc = p_loc.add_run("HÀ NỘI – 2027")
    r_loc.bold = True
    r_loc.font.size = Pt(14)
    doc.add_page_break()


def build_front_matter(doc: Document) -> None:
    doc.add_heading("LỜI CAM ĐOAN VÀ CAM KẾT HỌC THUẬT", level=1)
    add_p(
        doc,
        "Em xin cam đoan toàn bộ nội dung báo cáo, mã nguồn chương trình và kết quả thực nghiệm trong Đồ án tốt nghiệp với đề tài "
        "“Phát hiện tấn công mạng trong hệ thống công nghiệp dựa trên học máy và phân tích dữ liệu cảm biến” được thực hiện trung thực, "
        "nghiêm túc theo đúng đề cương đã được Khoa Công nghệ Thông tin – Trường Đại học Đại Nam phê duyệt. Các số liệu thực nghiệm "
        "trong báo cáo được thu thập trực tiếp từ quá trình chạy mã nguồn Python trên bộ dữ liệu công khai HAI-21.03.",
    )
    add_p(
        doc,
        "Công bố minh bạch về việc sử dụng công cụ AI (theo Mục 12 Đề cương): Trong quá trình thực hiện đề tài, sinh viên có sử dụng "
        "trợ lý lập trình AI để hỗ trợ chuẩn hóa cấu trúc mô-đun mã nguồn Python, gợi ý kịch bản kiểm thử tự động và rà soát biên tập văn bản. "
        "Sinh viên đã trực tiếp kiểm tra, chạy thực nghiệm lại toàn bộ mã nguồn, đối chiếu từng chỉ số đầu ra và chịu hoàn toàn trách nhiệm về tính chính xác, bản quyền và nội dung học thuật của đồ án.",
    )

    doc.add_heading("LỜI CẢM ƠN", level=1)
    add_p(
        doc,
        "Em xin trân trọng cảm ơn Ban Giám hiệu Trường Đại học Đại Nam cùng toàn thể quý thầy cô Khoa Công nghệ Thông tin đã tận tình giảng dạy, "
        "trang bị nền tảng kiến thức chuyên ngành Hệ thống thông tin và An toàn thông tin trong suốt thời gian học tập tại trường.",
    )
    add_p(
        doc,
        "Đặc biệt, em xin gửi lời cảm ơn sâu sắc tới Thầy Th.s Vũ Hải Canh — Giảng viên hướng dẫn trực tiếp đã định hướng đề tài, góp ý phạm vi thực nghiệm "
        "và chỉ dẫn tận tình để em hoàn thành đồ án đúng tiến độ.",
    )

    doc.add_heading("MỤC LỤC", level=1)
    add_toc_field(doc)
    doc.add_page_break()


def build_chapter_1(doc: Document) -> None:
    doc.add_heading("CHƯƠNG 1. GIỚI THIỆU ĐỀ TÀI", level=1)

    doc.add_heading("1.1. Bối cảnh và lý do chọn đề tài", level=2)
    add_p(
        doc,
        "Trong bối cảnh cuộc Cách mạng công nghiệp 4.0 phát triển mạnh mẽ, việc ứng dụng công nghệ thông tin, Internet vạn vật (IoT) và tự động hóa "
        "vào sản xuất công nghiệp ngày càng phổ biến. Các hệ thống điều khiển công nghiệp (ICS) như SCADA (Supervisory Control and Data Acquisition), "
        "PLC (Programmable Logic Controller) và DCS (Distributed Control System) đóng vai trò cốt lõi trong việc giám sát và điều khiển dây chuyền sản xuất. "
        "Tuy nhiên, việc kết nối các hệ thống vốn khép kín này với mạng máy tính và hạ tầng IT làm gia tăng đáng kể bề mặt tấn công mạng.",
    )
    add_p(
        doc,
        "Một cuộc tấn công mạng trong môi trường công nghiệp có thể dẫn tới việc giả mạo dữ liệu cảm biến (nhiệt độ, áp suất, lưu lượng, mức nước), "
        "can thiệp trái phép tín hiệu điều khiển van/bơm, hoặc gây gián đoạn quá trình vận hành, kéo theo thiệt hại kinh tế và mất an toàn thiết bị. "
        "Các phương pháp bảo mật truyền thống dựa trên tập luật tĩnh hoặc chữ ký (signature-based) gặp nhiều hạn chế trước các kiểu tấn công mới hoặc những thay đổi tinh vi trên tín hiệu vật lý. "
        "Do đó, ứng dụng Học máy (Machine Learning) kết hợp phân tích dữ liệu cảm biến là hướng tiếp cận giàu tiềm năng nhằm nhận diện sớm hành vi bất thường.",
    )

    doc.add_heading("1.2. Mục tiêu đề tài", level=2)
    add_p(doc, "Mục tiêu tổng quát: Nghiên cứu và ứng dụng các thuật toán học máy kết hợp phân tích dữ liệu cảm biến nhằm xây dựng mô hình phát hiện các hành vi bất thường và tấn công mạng trong hệ thống công nghiệp.", bold=True)
    add_p(doc, "Các mục tiêu cụ thể bao gồm:")
    for idx, goal in enumerate(
        [
            "Khảo sát các phương thức tấn công mạng phổ biến trong hệ thống công nghiệp và đặc điểm của dữ liệu cảm biến.",
            "Nghiên cứu và lựa chọn các thuật toán học máy phù hợp (Decision Tree, Random Forest, SVM, KNN) cho bài toán phát hiện bất thường.",
            "Xây dựng và thực nghiệm mô hình phát hiện tấn công mạng dựa trên bộ dữ liệu cảm biến công nghiệp chuẩn hóa.",
            "Kiểm thử và đánh giá hiệu quả mô hình thông qua các tiêu chí Accuracy, Precision, Recall, F1-score, Confusion Matrix và thời gian xử lý.",
            "Đề xuất hướng cải thiện mô hình nhằm nâng cao khả năng phát hiện tấn công và giảm thiểu tỷ lệ cảnh báo sai (False Positive Rate).",
        ],
        start=1,
    ):
        add_bullet(doc, f"Mục tiêu {idx}: ", goal)

    doc.add_heading("1.3. Đối tượng và phạm vi nghiên cứu", level=2)
    add_bullet(doc, "Đối tượng nghiên cứu: ", "Các phương thức tấn công mạng trong hệ thống công nghiệp; chuỗi dữ liệu cảm biến đo các đại lượng vật lý (nhiệt độ, áp suất, lưu lượng, mức nước, tốc độ quay, trạng thái thiết bị); 4 thuật toán học máy phân loại nhị phân.")
    add_bullet(doc, "Phạm vi dữ liệu (giới hạn 1 hệ thống duy nhất): ", "Để đảm bảo chiều sâu nghiên cứu cho đồ án cá nhân trong thời gian quy định, đề tài tập trung vào một hệ thống công nghiệp duy nhất là testbed HAI phiên bản 21.03 (HIL-based Augmented ICS Security Dataset) với 79 biến cảm biến/cơ cấu chấp hành và 50 kịch bản tấn công đa dạng.")
    add_bullet(doc, "Phạm vi công nghệ: ", "Ngôn ngữ Python 3.11 kết hợp Pandas, NumPy, Scikit-learn, Matplotlib, định dạng lưu trữ CSV và quản lý mã nguồn bằng Git/GitHub.")
    add_bullet(doc, "Giới hạn chưa thực hiện (theo Mục 4.2 Đề cương): ", "Đề tài chưa triển khai trực tiếp trên hệ thống công nghiệp đang vận hành thực tế và chưa xây dựng giải pháp tự động ngăn chặn hoặc xử lý tấn công; nội dung tập trung vào nghiên cứu, phát hiện và đánh giá hành vi bất thường thông qua dữ liệu cảm biến.")

    doc.add_heading("1.4. Phương pháp nghiên cứu và bố cục báo cáo", level=2)
    add_p(
        doc,
        "Đồ án thực hiện theo quy trình 5 bước: (1) Khảo sát tài liệu; (2) Phân tích yêu cầu bài toán & dữ liệu; (3) Phân tích và thiết kế quy trình xử lý/mô hình; "
        "(4) Xây dựng mã nguồn và thực nghiệm; (5) Kiểm thử, đánh giá và tối ưu mô hình. Báo cáo gồm 5 chương: Chương 1 Giới thiệu đề tài; Chương 2 Cơ sở lý thuyết và công trình liên quan; "
        "Chương 3 Phân tích và thiết kế giải pháp; Chương 4 Xây dựng và thực nghiệm; Chương 5 Đánh giá kết quả và kết luận.",
    )


def build_chapter_2(doc: Document) -> None:
    doc.add_heading("CHƯƠNG 2. CƠ SỞ LÝ THUYẾT VÀ CÁC CÔNG TRÌNH LIÊN QUAN", level=1)

    doc.add_heading("2.1. Hệ thống điều khiển công nghiệp và dữ liệu cảm biến", level=2)
    add_p(
        doc,
        "Hệ thống điều khiển công nghiệp (ICS) bao gồm các thành phần chủ chốt: cảm biến trường đo lường liên tục trạng thái vật lý (nhiệt độ, áp suất, lưu lượng, mức chất lỏng, tốc độ quay); "
        "cơ cấu chấp hành (van điều tiết, máy bơm, động cơ); bộ điều khiển cục bộ PLC/RTU thực thi vòng lặp phản hồi (PID); hệ thống DCS điều phối các phân hệ phức tạp; và hệ thống SCADA thu thập dữ liệu, hiển thị HMI cho kỹ sư vận hành.",
    )
    add_p(
        doc,
        "Đặc trưng của dữ liệu cảm biến công nghiệp là dạng chuỗi thời gian có tính liên tục cao, các biến vật lý có mối tương quan chặt chẽ với nhau theo định luật vật lý (ví dụ: độ mở van tăng sẽ làm thay đổi lưu lượng và áp suất đường ống), đồng thời có sự dịch chuyển chế độ vận hành tự nhiên giữa các ca làm việc hoặc mức tải sản xuất.",
    )

    doc.add_heading("2.2. Các phương thức tấn công mạng công nghiệp phổ biến", level=2)
    add_bullet(doc, "Giả mạo dữ liệu cảm biến (Sensor Spoofing / False Data Injection): ", "Kẻ tấn công chèn hoặc sửa đổi giá trị đo từ cảm biến gửi về PLC/SCADA nhằm đánh lừa hệ thống điều khiển hoặc che giấu sự cố.")
    add_bullet(doc, "Chèn lệnh điều khiển trái phép (Command / Setpoint Injection): ", "Thay đổi trực tiếp ngưỡng đặt (setpoint) hoặc trạng thái đóng/mở van, bơm gây quá áp, tràn bể hoặc mất ổn định quy trình.")
    add_bullet(doc, "Tấn công phát lại (Replay Attack): ", "Ghi lại chuỗi dữ liệu hợp lệ trước đó và phát lại liên tục để che mắt hệ thống giám sát trong khi quá trình vật lý thực tế bị phá hoại.")
    add_bullet(doc, "Tấn công từ chối dịch vụ (DoS/DDoS): ", "Làm nghẽn liên lạc giữa bộ điều khiển và trạm giám sát, khiến tín hiệu cập nhật bị đóng băng hoặc gián đoạn.")

    doc.add_heading("2.3. Các thuật toán Học máy được lựa chọn", level=2)
    add_bullet(doc, "Decision Tree (Cây quyết định): ", "Mô hình phân cấp dựa trên tập luật rẽ nhánh theo ngưỡng đặc trưng (sử dụng tiêu chuẩn Gini hoặc Entropy). Ưu điểm là tốc độ dự đoán rất nhanh và dễ giải thích trực quan, nhưng dễ bị quá khớp (overfitting) nếu không giới hạn độ sâu.")
    add_bullet(doc, "Random Forest (Rừng ngẫu nhiên): ", "Mô hình học kết hợp (Ensemble) xây dựng nhiều cây quyết định độc lập trên các tập mẫu bootstrap và tập con đặc trưng ngẫu nhiên, sau đó tổng hợp kết quả bằng biểu quyết đa số. Nhờ giảm phương sai của từng cây đơn lẻ, Random Forest đạt độ ổn định và khả năng tổng quát hóa cao trên dữ liệu công nghiệp nhiều chiều.")
    add_bullet(doc, "Support Vector Machine (SVM): ", "Tìm siêu phẳng phân cách có lề (margin) lớn nhất giữa hai lớp. Với hàm nhân RBF (Radial Basis Function), SVM có khả năng tách biên phi tuyến hiệu quả trên dữ liệu đã chuẩn hóa thang đo, nhưng chi phí tính toán tăng nhanh khi số lượng mẫu huấn luyện lớn.")
    add_bullet(doc, "K-Nearest Neighbors (KNN): ", "Thuật toán học lười (lazy learning) phân loại mẫu mới dựa trên nhãn đa số hoặc có trọng số khoảng cách của k láng giềng gần nhất trong không gian đặc trưng. Nhược điểm là tốn thời gian suy luận khi kích thước tập huấn luyện lớn và nhạy cảm với biến không liên quan.")

    doc.add_heading("2.4. Chỉ số đánh giá mô hình", level=2)
    add_p(
        doc,
        "Với bài toán phát hiện tấn công mạng có mất cân bằng lớp nghiêm trọng (~97.8% bình thường và ~2.2% tấn công), "
        "báo cáo sử dụng ma trận nhầm lẫn (Confusion Matrix gồm TP, TN, FP, FN) cùng các chỉ số:",
    )
    add_bullet(doc, "Accuracy: ", "(TP + TN) / (TP + TN + FP + FN) — tỷ lệ dự đoán đúng tổng thể.")
    add_bullet(doc, "Precision: ", "TP / (TP + FP) — độ tin cậy của mỗi cảnh báo tấn công (giảm cảnh báo giả FP giúp tăng Precision).")
    add_bullet(doc, "Recall (Detection Rate): ", "TP / (TP + FN) — khả năng phát hiện đúng trên tổng số mẫu tấn công thực tế (hạn chế bỏ sót FN).")
    add_bullet(doc, "F1-score: ", "2 * Precision * Recall / (Precision + Recall) — trung bình điều hòa cân bằng giữa Precision và Recall.")
    add_bullet(doc, "False Positive Rate (FPR): ", "FP / (FP + TN) — tỷ lệ báo động giả trên dữ liệu bình thường.")

    doc.add_heading("2.5. Các công trình liên quan", level=2)
    add_p(
        doc,
        "Shin và cộng sự (USENIX CSET 2020) đã công bố bộ dữ liệu HAI từ testbed nhà máy điện kết hợp HIL nhằm phục vụ nghiên cứu phát hiện bất thường ICS. "
        "Nhiều nghiên cứu trên dữ liệu HAI và SCADA/SWaT cho thấy các phương pháp học máy truyền thống (đặc biệt Random Forest và SVM) đạt hiệu quả cạnh tranh "
        "khi được kết hợp với kỹ thuật tiền xử lý chuẩn hóa và trích xuất đặc trưng động học theo cửa sổ thời gian thay vì chỉ dùng giá trị tức thời thô.",
    )


def build_chapter_3(doc: Document) -> None:
    doc.add_heading("CHƯƠNG 3. PHÂN TÍCH VÀ THIẾT KẾ GIẢI PHÁP", level=1)

    doc.add_heading("3.1. Hệ thống mục tiêu và Bộ dữ liệu HAI-21.03", level=2)
    add_p(
        doc,
        "Đề tài lựa chọn bộ dữ liệu công khai HAI phiên bản 21.03 do Viện Nghiên cứu An ninh mạng Quốc gia Hàn Quốc (NSRI / Affiliated Institute of ETRI) phát triển. "
        "Toàn bộ dữ liệu được thu thập theo chu kỳ 1 giây/mẫu từ một hệ thống thử nghiệm nhà máy phát điện tích hợp duy nhất gồm 4 phân hệ liên kết:",
    )
    add_bullet(doc, "P1 (Boiler Process): ", "Quy trình trao đổi nhiệt nước-nước ở áp suất thấp, điều khiển bởi Emerson Ovation DCS.")
    add_bullet(doc, "P2 (Turbine Process): ", "Hệ thống trục quay mô phỏng tua-bin, điều khiển bởi GE Mark VIe DCS.")
    add_bullet(doc, "P3 (Water Treatment Process): ", "Hệ thống bơm/xả nước giữa bể chứa trên và dưới, điều khiển bởi Siemens S7-300 PLC.")
    add_bullet(doc, "P4 (HIL Simulation): ", "Mô phỏng dSPACE SCALEXIO kết nối PLC Siemens S7-1500 qua giao thức OPC-UA.")

    doc.add_heading("3.2. Kết quả Phân tích Dữ liệu Khám phá (EDA)", level=2)
    add_p(
        doc,
        "Kết quả phân tích bằng src/eda.py xác nhận tập dữ liệu gồm 79 biến cảm biến/thiết bị điều khiển, 1 cột thời gian (time) và 4 cột nhãn (attack tổng hợp cùng attack_P1, attack_P2, attack_P3). "
        "Dữ liệu hoàn toàn sạch: 0 giá trị thiếu (NaN), 0 giá trị vô cực và 0 dòng trùng lặp. Tuy nhiên, có 19 cột hằng số (không đổi giá trị trong suốt tập huấn luyện) cần được loại bỏ khi tiền xử lý.",
    )

    add_table_styled(
        doc,
        ["Tập dữ liệu", "Tệp nguồn", "Số mẫu", "Bình thường (0)", "Tấn công (1)", "Tỷ lệ tấn công", "Số kịch bản"],
        [
            ["Thuần bình thường", "train1.csv.gz", "216,001", "216,001", "0", "0.000%", "0"],
            ["Train (Huấn luyện)", "test1..test3", "270,003", "264,390", "5,613", "2.079%", "33"],
            ["Test Độc lập", "test4..test5", "132,002", "128,668", "3,334", "2.526%", "17"],
            ["Tổng có nhãn (test1..5)", "test1..test5", "402,005", "393,058", "8,947", "2.226%", "50"],
        ],
        caption="Bảng 3.1. Thống kê phân bố mẫu và kịch bản tấn công trong bộ dữ liệu HAI-21.03",
    )

    add_figure(doc, "eda_class_distribution.png", "Hình 3.1. Phân bố mẫu Bình thường và Tấn công trên các tệp test1 – test5")
    add_figure(doc, "eda_subprocess_attacks.png", "Hình 3.2. Phân bố số mẫu tấn công theo từng phân hệ công nghiệp (P1, P2, P3)")
    add_figure(doc, "eda_sensor_timeline_test1.png", "Hình 3.3. Biến động của một số cảm biến tiêu biểu tại các thời điểm xảy ra tấn công (test1)")

    doc.add_heading("3.3. Vai trò cột nhãn và Chiến lược chia dữ liệu chống rò rỉ", level=2)
    add_p(
        doc,
        "Trong các tệp dữ liệu HAI-21.03, cột attack (nhận giá trị 0 = Bình thường, 1 = Tấn công) cùng các cột attack_P1, attack_P2, attack_P3 là cột đáp án chuẩn (Ground Truth) "
        "do nhóm tác giả HAI ghi nhận thời điểm thực hiện tấn công trong phòng thí nghiệm. Khi dự đoán hoặc kiểm thử, hệ thống loại bỏ hoàn toàn các cột nhãn này khỏi dữ liệu đầu vào "
        "để mô hình chỉ phân tích thuần túy 79 tín hiệu cảm biến/điều khiển; cột attack chỉ được sử dụng để huấn luyện mô hình có giám sát và tự động đối chiếu chấm điểm sau khi dự đoán xong.",
    )
    add_p(
        doc,
        "Vì 4 thuật toán trong đề cương (Decision Tree, Random Forest, SVM, KNN) thuộc nhóm học máy có giám sát (bắt buộc cần cả mẫu 0 và 1 khi huấn luyện), trong khi tệp train1 gốc chỉ có 100% dữ liệu bình thường, "
        "giải pháp sử dụng test1..test3 (33 kịch bản tấn công đầu, ngày 07–14/07/2020) làm tập Huấn luyện và giữ độc lập hoàn toàn test4..test5 (17 kịch bản mới, ngày 28–31/07/2020) làm tập Kiểm thử độc lập. "
        "Cách tách theo tệp/thời gian này loại bỏ hoàn toàn hiện tượng rò rỉ dữ liệu chuỗi thời gian (data leakage). Đồng thời, tập train1 (216,001 giây = 60 giờ bình thường) được dùng làm phép thử bổ sung đánh giá tỷ lệ báo động giả.",
    )
    add_p(
        doc,
        "Pipeline giải pháp gồm 5 bước bám sát Mục 6 Đề cương: (1) Thu thập CSV -> (2) Tiền xử lý (lọc 19 cột hằng số, xử lý vô cực/thiếu, chuẩn hóa StandardScaler chỉ fit trên tập Train) -> "
        "(3) Trích xuất & chọn lọc đặc trưng -> (4) Huấn luyện 4 mô hình (Decision Tree, Random Forest, SVM, KNN) -> (5) Đánh giá & dự đoán.",
    )

    doc.add_heading("3.4. Thiết kế hai kịch bản thực nghiệm (Baseline và Cải thiện)", level=2)
    add_bullet(doc, "Kịch bản 1 (Baseline): ", "Huấn luyện 4 thuật toán mặc định trên 60 biến cảm biến thô (mỗi mô hình sử dụng tập con phân tầng 60,000 mẫu giữ nguyên tỷ lệ lớp để so sánh công bằng trên cả SVM và KNN).")
    add_bullet(doc, "Kịch bản 2 (Tối ưu hóa – Đáp ứng Mục 3.2.5): ", "Bổ sung 4 nhóm đặc trưng động học bất biến theo miền vận hành tính trong nội bộ từng tệp: biến thiên 1 giây (diff1), độ lệch chuẩn trượt 5 giây (rstd5), độ lệch khỏi trung bình trượt 30 giây (dev30), và sai lệch điều khiển giữa lệnh đặt với phản hồi thực (D - Z). Tiếp theo chọn top 50 đặc trưng quan trọng nhất (từ 246 biến) và tinh chỉnh siêu tham số bằng Leave-One-File-Out Cross-Validation (GroupKFold theo source_file) nhằm tối ưu hóa khả năng tổng quát hóa sang các ngày chưa từng thấy.")


def build_chapter_4(doc: Document) -> None:
    doc.add_heading("CHƯƠNG 4. XÂY DỰNG VÀ THỰC NGHIỆM HỆ THỐNG", level=1)

    doc.add_heading("4.1. Môi trường cài đặt và tổ chức mã nguồn", level=2)
    add_p(
        doc,
        "Hệ thống được xây dựng bằng Python 3.11.9 trên môi trường ảo .venv với các thư viện chính: pandas 3.1.2, numpy 2.4.6, scikit-learn 1.9.1, matplotlib 3.11.2 và joblib 1.6.0; mã nguồn quản lý phiên bản bằng Git.",
    )
    add_bullet(doc, "src/data_loader.py & src/eda.py: ", "Tải tự động 6 tệp HAI-21.03 từ GitHub chính thức và thống kê EDA.")
    add_bullet(doc, "src/preprocessing.py & src/feature_engineering.py: ", "Làm sạch, lọc cột hằng số, chuẩn hóa StandardScaler chống rò rỉ và tạo đặc trưng diff1, rstd5, dev30, D-Z.")
    add_bullet(doc, "src/train.py & src/optimize.py: ", "Huấn luyện Baseline, chọn đặc trưng, tinh chỉnh GroupKFold CV và lưu mô hình tốt nhất (models/best_model.joblib).")
    add_bullet(doc, "src/evaluate.py, src/predict.py & src/episode_analysis.py: ", "Tính chỉ số, vẽ biểu đồ, dự đoán trên CSV mới qua dòng lệnh và phân tích phát hiện theo từng kịch bản tấn công.")
    add_bullet(doc, "tests/test_pipeline.py: ", "Kiểm thử tự động xác minh không rò rỉ thống kê Test và ranh giới tệp khi tính đặc trưng thời gian (đạt kết quả All pipeline integrity tests passed!).")

    doc.add_heading("4.2. Kết quả Thực nghiệm Kịch bản 1 (Baseline)", level=2)
    add_table_styled(
        doc,
        ["Thuật toán", "Accuracy", "Precision", "Recall", "F1-score", "FPR Test", "FPR train1", "Train (s)", "Predict (s)"],
        [
            ["Decision Tree", "0.9586", "0.3071", "0.5096", "0.3832", "2.980%", "4.998%", "5.916", "0.018"],
            ["Random Forest", "0.8983", "0.1439", "0.6113", "0.2330", "9.423%", "6.706%", "16.880", "0.517"],
            ["SVM (RBF)", "0.9805", "0.6228", "0.5804", "0.6008", "0.911%", "0.522%", "23.340", "35.446"],
            ["KNN (k=5)", "0.9793", "0.6440", "0.4070", "0.4988", "0.583%", "0.594%", "0.006", "23.625"],
        ],
        caption="Bảng 4.1. Kết quả Kịch bản Baseline (60 cảm biến thô) trên tập Test độc lập (132,002 mẫu)",
    )
    add_p(
        doc,
        "Phân tích nguyên nhân: Kết quả Baseline cho thấy Random Forest (F1 = 0.2330, FPR = 9.423%) và Decision Tree (F1 = 0.3832) gặp nhiều cảnh báo sai khi áp dụng ngưỡng tuyệt đối từ test1..test3 sang test4..test5, "
        "do các biến lưu lượng/mức bể (như P1_FT01, P1_LIT01) có sự dịch chuyển mức vận hành trung bình giữa các ngày khác nhau.",
    )
    add_figure(doc, "baseline_confusion_matrices.png", "Hình 4.1. Ma trận nhầm lẫn của 4 mô hình ở Kịch bản Baseline")
    add_figure(doc, "baseline_comparison.png", "Hình 4.2. So sánh các chỉ số và thời gian chạy ở Kịch bản Baseline")

    doc.add_heading("4.3. Kết quả Thực nghiệm Kịch bản 2 (Tối ưu hóa)", level=2)
    add_figure(doc, "top_feature_importances.png", "Hình 4.3. Top 15 đặc trưng bất biến theo miền quan trọng nhất trên HAI-21.03")

    add_table_styled(
        doc,
        ["Thuật toán", "Tham số tối ưu", "Accuracy", "Precision", "Recall", "F1-score", "FPR Test", "FPR train1", "Train (s)", "Predict (s)"],
        [
            ["Decision Tree", "depth=10, leaf=10", "0.9846", "0.7647", "0.5624", "0.6481", "0.448%", "0.191%", "16.327", "0.011"],
            ["Random Forest", "n=150, depth=16, leaf=3", "0.9884", "0.8486", "0.6590", "0.7419", "0.305%", "0.072%", "84.683", "0.289"],
            ["SVM (RBF)", "C=2, rbf", "0.9845", "0.6886", "0.7064", "0.6974", "0.828%", "0.354%", "26.981", "30.820"],
            ["KNN", "k=9, distance", "0.9869", "0.8705", "0.5645", "0.6849", "0.218%", "0.065%", "0.010", "22.624"],
        ],
        caption="Bảng 4.2. Kết quả Kịch bản Tối ưu (50 đặc trưng bất biến + GroupKFold CV) trên tập Test độc lập",
    )

    add_figure(doc, "optimized_confusion_matrices.png", "Hình 4.4. Ma trận nhầm lẫn của 4 mô hình sau tối ưu hóa")
    add_figure(doc, "optimized_comparison.png", "Hình 4.5. So sánh hiệu năng và thời gian xử lý của 4 mô hình sau tối ưu")
    add_figure(doc, "baseline_vs_optimized.png", "Hình 4.6. Đối chiếu F1-score và tỷ lệ báo động giả trước và sau tối ưu hóa")

    doc.add_heading("4.4. Kiểm thử dự đoán CLI và Giao diện Web SCADA Giám sát Trực tiếp", level=2)
    add_p(
        doc,
        "Ở chế độ dòng lệnh, src/predict.py nạp mô hình tốt nhất (Random Forest tối ưu) để dự đoán trên tệp test4.csv.gz (39,601 mẫu, phát hiện 909 mẫu cảnh báo tấn công, chiếm 2.30%) "
        "và test5.csv.gz (92,401 mẫu, phát hiện 1,680 mẫu cảnh báo tấn công, chiếm 1.82%).",
    )
    add_p(
        doc,
        "Ngoài ra, hệ thống còn xây dựng Giao diện Web SCADA (web/server.py + web/static/index.html) hoạt động hoàn toàn offline qua FastAPI/Uvicorn. "
        "Giao diện cho phép chọn tệp dữ liệu hoặc tải lên tệp CSV mới bất kỳ (kể cả tệp không có cột nhãn attack), tính toán đặc trưng và dự đoán trực tiếp bằng 4 mô hình đã lưu, "
        "vẽ đồ thị cảm biến chồng lớp vùng cảnh báo đỏ với nhãn thực tế, mô phỏng giám sát thời gian thực, hiển thị thông tin kiểm chứng thực thi (SHA-256, kích thước ma trận đầu vào) và xuất tệp CSV kết quả để đối chiếu.",
    )


def build_chapter_5(doc: Document) -> None:
    doc.add_heading("CHƯƠNG 5. ĐÁNH GIÁ KẾT QUẢ VÀ KẾT LUẬN", level=1)

    doc.add_heading("5.1. Đánh giá đối chiếu với 6 tiêu chí trong Đề cương", level=2)
    add_bullet(doc, "1. Khả năng đáp ứng yêu cầu: ", "Chương trình đọc/xử lý sạch dữ liệu cảm biến HAI-21.03, huấn luyện đồng bộ 4 thuật toán và phân loại chính xác Bình thường / Bất thường.")
    add_bullet(doc, "2. Độ chính xác mô hình: ", "Tất cả 4 thuật toán đều cải thiện rõ rệt sau tối ưu; đặc biệt Random Forest tăng F1-score từ 0.2330 lên 0.7419 (+0.5089), Accuracy đạt 0.9884, Precision = 0.8486, Recall = 0.6590.")
    add_bullet(doc, "3. Khả năng phát hiện bất thường & hạn chế cảnh báo sai: ", "Tỷ lệ báo động giả (FPR) của Random Forest giảm hơn 30 lần từ 9.423% xuống còn 0.305% trên tập Test và chỉ 0.072% (155 / 216,001 giây) trên tập thuần bình thường train1. Ở mức độ kịch bản tấn công liên hoàn (Bảng 5.1), mô hình phát hiện trúng 17/17 (100.0%) kịch bản tấn công hoàn toàn mới của test4 và test5.")
    add_bullet(doc, "4. Hiệu năng xử lý: ", "Random Forest dự đoán 132,002 mẫu chỉ trong 0.289 giây (~457,396 mẫu/giây), nhanh gấp ~78 lần KNN (22.624 giây) và ~106 lần SVM (30.820 giây), rất phù hợp cho giám sát công nghiệp chu kỳ 1 giây/mẫu.")
    add_bullet(doc, "5. Kết quả thực nghiệm so sánh: ", "Random Forest cân bằng tốt nhất giữa F1-score, FPR thấp và tốc độ dự đoán nhanh; SVM đạt Recall theo điểm cao nhất (0.7064); KNN đạt Precision cao nhất (0.8705) nhưng suy luận chậm; Decision Tree nhẹ nhất nhưng F1 thấp hơn ensemble.")
    add_bullet(doc, "6. Mức độ hoàn thiện: ", "Đầy đủ mã nguồn, mô hình đóng gói, kết quả thực nghiệm, hướng dẫn sử dụng chi tiết cho người mới và báo cáo bám sát đề cương.")

    add_table_styled(
        doc,
        ["ID", "Tệp", "Bắt đầu", "Kết thúc", "Thời lượng (s)", "Số giây bắt được", "Độ phủ (%)", "Kết quả"],
        [
            ["1", "test4", "2020-07-28 12:43:03", "12:47:16", "254", "206", "81.10%", "Phát hiện"],
            ["2", "test4", "2020-07-28 13:45:00", "13:49:21", "262", "142", "54.20%", "Phát hiện"],
            ["3", "test4", "2020-07-28 15:57:01", "16:01:23", "263", "220", "83.65%", "Phát hiện"],
            ["4", "test4", "2020-07-28 17:45:02", "17:49:19", "258", "186", "72.09%", "Phát hiện"],
            ["5", "test4", "2020-07-28 20:47:01", "20:49:00", "120", "58", "48.33%", "Phát hiện"],
            ["6", "test5", "2020-07-30 11:16:00", "11:18:51", "172", "130", "75.58%", "Phát hiện"],
            ["7", "test5", "2020-07-30 13:30:03", "13:34:20", "258", "127", "49.22%", "Phát hiện"],
            ["8", "test5", "2020-07-30 16:05:08", "16:09:23", "256", "180", "70.31%", "Phát hiện"],
            ["9", "test5", "2020-07-30 17:45:00", "17:46:59", "120", "92", "76.67%", "Phát hiện"],
            ["10", "test5", "2020-07-30 18:38:09", "18:41:31", "203", "188", "92.61%", "Phát hiện"],
            ["11", "test5", "2020-07-30 20:42:03", "20:44:35", "153", "8", "5.23%", "Phát hiện"],
            ["12", "test5", "2020-07-30 23:13:05", "23:14:23", "79", "65", "82.28%", "Phát hiện"],
            ["13", "test5", "2020-07-31 01:15:06", "01:15:56", "51", "47", "92.16%", "Phát hiện"],
            ["14", "test5", "2020-07-31 02:01:11", "02:05:11", "241", "120", "49.79%", "Phát hiện"],
            ["15", "test5", "2020-07-31 09:54:01", "09:58:22", "262", "213", "81.30%", "Phát hiện"],
            ["16", "test5", "2020-07-31 10:40:00", "10:41:59", "120", "38", "31.67%", "Phát hiện"],
            ["17", "test5", "2020-07-31 11:20:59", "11:25:20", "262", "177", "67.56%", "Phát hiện"],
        ],
        caption="Bảng 5.1. Kết quả phát hiện theo từng kịch bản tấn công mới (17/17 kịch bản) bằng Random Forest tối ưu",
    )

    doc.add_heading("5.2. Hạn chế, hướng phát triển và kết luận", level=2)
    add_bullet(doc, "Hạn chế: ", "Thực nghiệm mới tiến hành ngoại tuyến (offline) trên dữ liệu CSV từ testbed mô phỏng HIL; một số tấn công biến đổi cực chậm (như kịch bản số 11, độ phủ 5.23%) vẫn khó phát hiện hoàn toàn trên từng giây đơn lẻ nếu chỉ dùng cửa sổ trượt ngắn.")
    add_bullet(doc, "Hướng phát triển: ", "Nghiên cứu áp dụng các mô hình học sâu chuỗi thời gian (LSTM, 1D-CNN, Autoencoder); kết nối luồng dữ liệu trực tuyến qua giao thức OPC-UA; mở rộng bài toán sang phân loại đa lớp định danh trực tiếp phân hệ (P1, P2, P3) bị tấn công.")
    add_p(
        doc,
        "Kết luận: Đồ án đã hoàn thành toàn bộ mục tiêu đề ra, chứng minh hiệu quả vượt trội của việc kết hợp đặc trưng động học bất biến theo miền với thuật toán Random Forest trong bài toán phát hiện tấn công mạng hệ thống công nghiệp.",
        bold=True,
    )


def build_references(doc: Document) -> None:
    doc.add_heading("TÀI LIỆU THAM KHẢO", level=1)
    refs = [
        '[1] H.-K. Shin, W. Lee, J.-H. Yun, and B.-G. Min, "HAI 1.0: HIL-based Augmented ICS Security Dataset," in Proc. 13th USENIX Workshop on Cyber Security Experimentation and Test (CSET 20), 2020.',
        '[2] Affiliated Institute of ETRI, "HAI Security Dataset (Version hai-21.03)," GitHub Repository. [Online]. Available: https://github.com/icsdataset/hai.',
        '[3] K. Stouffer, V. Pillitteri, S. Lightman, M. Abrams, and A. Hahn, "Guide to Industrial Control Systems (ICS) Security," NIST Special Publication 800-82 Rev. 2, 2015.',
        '[4] F. Pedregosa et al., "Scikit-learn: Machine Learning in Python," Journal of Machine Learning Research (JMLR), vol. 12, pp. 2825–2830, 2011.',
        '[5] L. Breiman, "Random Forests," Machine Learning, vol. 45, no. 1, pp. 5–32, 2001.',
        '[6] C. Cortes and V. Vapnik, "Support-vector networks," Machine Learning, vol. 20, no. 3, pp. 273–297, 1995.',
    ]
    for r in refs:
        add_p(doc, r, align=WD_ALIGN_PARAGRAPH.LEFT)


def main() -> None:
    OUTPUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    doc = Document()
    configure_styles(doc)
    build_cover_page(doc)
    build_front_matter(doc)
    build_chapter_1(doc)
    doc.add_page_break()
    build_chapter_2(doc)
    doc.add_page_break()
    build_chapter_3(doc)
    doc.add_page_break()
    build_chapter_4(doc)
    doc.add_page_break()
    build_chapter_5(doc)
    doc.add_page_break()
    build_references(doc)
    doc.save(str(OUTPUT_DOCX))
    print(f"Saved DOCX report to: {OUTPUT_DOCX}")


if __name__ == "__main__":
    main()
