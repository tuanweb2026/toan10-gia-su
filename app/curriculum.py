"""GDPT 2018 Toán 10 Curriculum + Grade 6-9 Foundational Bridge (Cầu nối mất căn bản).

Covers all 9 chapters of Kết nối tri thức với cuộc sống (with notes for Chân trời sáng tạo & Cánh diều),
plus handcrafted prerequisite lessons, worked examples, common mistakes, and interactive quizzes.
"""
from __future__ import annotations

from typing import Any

TEXTBOOKS = [
    {"id": "kntt", "name": "Kết nối tri thức với cuộc sống", "short": "KNTT"},
    {"id": "ctst", "name": "Chân trời sáng tạo", "short": "CTST"},
    {"id": "cd", "name": "Cánh diều", "short": "CD"},
]

CHAPTERS: list[dict[str, Any]] = [
    {
        "id": "base",
        "order": 0,
        "code": "Nền tảng",
        "title": "Cầu nối lấy lại căn bản (Lớp 6–9)",
        "semester": 0,
        "branch": "Nền tảng 6-9",
        "goal": "Vá nhanh 4 lỗ hổng phổ biến nhất khiến học sinh lớp 10 bị 'kẹt' khi học bài mới.",
        "prereqs": [],
    },
    {
        "id": "ch1",
        "order": 1,
        "code": "Chương I",
        "title": "Mệnh đề và tập hợp",
        "semester": 1,
        "branch": "Đại số",
        "goal": "Rèn tư duy logic (đúng/sai, kéo theo, tương đương, ∀, ∃) và các phép toán giao/hợp/hiệu trên tập hợp.",
        "prereqs": ["base-sign"],
        "alt_names": {"ctst": "Chương I: Mệnh đề và tập hợp", "cd": "Chương I: Mệnh đề toán học. Tập hợp"},
    },
    {
        "id": "ch2",
        "order": 2,
        "code": "Chương II",
        "title": "Bất phương trình và hệ BPT bậc nhất hai ẩn",
        "semester": 1,
        "branch": "Đại số",
        "goal": "Biểu diễn miền nghiệm trên mặt phẳng tọa độ Oxy và giải bài toán thực tế tìm giá trị lớn nhất/nhỏ nhất.",
        "prereqs": ["base-linear", "base-sign"],
        "alt_names": {"ctst": "Chương II: BPT và hệ BPT bậc nhất hai ẩn", "cd": "Chương II: BPT và hệ BPT bậc nhất hai ẩn"},
    },
    {
        "id": "ch3",
        "order": 3,
        "code": "Chương III",
        "title": "Hệ thức lượng trong tam giác",
        "semester": 1,
        "branch": "Lượng giác",
        "goal": "Tính sin, cos, tan, cot góc 0°–180° và giải mọi tam giác bằng định lý cô-sin, định lý sin.",
        "prereqs": ["base-pythagoras"],
        "alt_names": {"ctst": "Chương IV: Hệ thức lượng trong tam giác", "cd": "Chương IV: Hệ thức lượng trong tam giác"},
    },
    {
        "id": "ch4",
        "order": 4,
        "code": "Chương IV",
        "title": "Vectơ",
        "semester": 1,
        "branch": "Vectơ",
        "goal": "Hiểu bản chất đại lượng có hướng, cộng/trừ/nhân số với vectơ, tọa độ vectơ và tích vô hướng.",
        "prereqs": ["base-pythagoras", "base-linear"],
        "alt_names": {"ctst": "Chương V: Vectơ", "cd": "Chương IV: Vectơ (phần 2)"},
    },
    {
        "id": "ch5",
        "order": 5,
        "code": "Chương V",
        "title": "Các số đặc trưng của mẫu số liệu không ghép nhóm",
        "semester": 1,
        "branch": "Thống kê",
        "goal": "Đọc hiểu dữ liệu thực tế qua số trung bình, trung vị, tứ phân vị, mốt và độ lệch chuẩn.",
        "prereqs": ["base-frac"],
        "alt_names": {"ctst": "Chương VI: Thống kê", "cd": "Chương VI: Một số yếu tố thống kê"},
    },
    {
        "id": "ch6",
        "order": 6,
        "code": "Chương VI",
        "title": "Hàm số, đồ thị và ứng dụng",
        "semester": 2,
        "branch": "Hàm số",
        "goal": "Làm chủ hàm số bậc hai (parabol), xét dấu tam thức bậc hai và giải phương trình quy về bậc hai.",
        "prereqs": ["base-ident", "base-quad", "base-sign"],
        "alt_names": {"ctst": "Chương III & VII: Hàm số bậc hai & BPT bậc hai", "cd": "Chương III: Hàm số và đồ thị"},
    },
    {
        "id": "ch7",
        "order": 7,
        "code": "Chương VII",
        "title": "Phương pháp tọa độ trong mặt phẳng (Oxy)",
        "semester": 2,
        "branch": "Tọa độ Oxy",
        "goal": "Viết phương trình đường thẳng, đường tròn, tính khoảng cách và nhận diện ba đường conic (elip, hypebol, parabol).",
        "prereqs": ["base-linear", "base-quad", "base-pythagoras"],
        "alt_names": {"ctst": "Chương IX: Phương pháp tọa độ trong mặt phẳng", "cd": "Chương VII: Phương pháp tọa độ trong mặt phẳng"},
    },
    {
        "id": "ch8",
        "order": 8,
        "code": "Chương VIII",
        "title": "Đại số tổ hợp",
        "semester": 2,
        "branch": "Tổ hợp & Xác suất",
        "goal": "Phân biệt chính xác quy tắc cộng/nhân, hoán vị, chỉnh hợp, tổ hợp và khai triển nhị thức Newton.",
        "prereqs": ["base-frac"],
        "alt_names": {"ctst": "Chương VIII: Đại số tổ hợp", "cd": "Chương V: Đại số tổ hợp"},
    },
    {
        "id": "ch9",
        "order": 9,
        "code": "Chương IX",
        "title": "Tính xác suất theo định nghĩa cổ điển",
        "semester": 2,
        "branch": "Tổ hợp & Xác suất",
        "goal": "Xác định không gian mẫu Ω, đếm số kết quả thuận lợi và tính xác suất các biến cố quen thuộc.",
        "prereqs": ["base-frac"],
        "alt_names": {"ctst": "Chương X: Xác suất", "cd": "Chương VI: Một số yếu tố xác suất"},
    },
]

LESSONS: list[dict[str, Any]] = [
    # --- FOUNDATION BRIDGE (GRADE 6-9) ---
    {
        "id": "base-sign",
        "chapter_id": "base",
        "code": "Gốc 1",
        "title": "Số âm, quy tắc dấu và chuyển vế đổi dấu",
        "branch": "Nền tảng 6-9",
        "grade_origin": 6,
        "duration_min": 10,
        "summary": "Nắm chắc quy tắc cộng/trừ/nhân/chia số âm và quy tắc vàng 'chuyển vế phải đổi dấu'.",
        "spoken_intro": "Chào em. Trước khi vào Toán lớp 10, mình cùng củng cố một quy tắc nhỏ nhưng cực kỳ quan trọng: quy tắc dấu và chuyển vế đổi dấu. Chỉ cần vững bước này, em sẽ giảm được hơn nửa số lỗi tính nhầm.",
        "content_md": """### 1. Vì sao bài này quan trọng?
Hầu hết học sinh lớp 10 mất điểm không phải vì không hiểu bài mới, mà vì **sai dấu trừ** khi giải phương trình, bất phương trình hoặc tính tọa độ vectơ.

### 2. Bốn quy tắc vàng cần nhớ thuộc lòng
- **Nhân / chia cùng dấu → DƯƠNG (+)**: $(-3) \\cdot (-4) = +12$
- **Nhân / chia khác dấu → ÂM (−)**: $(-3) \\cdot 4 = -12$
- **Bỏ ngoặc có dấu trừ đứng trước → đổi dấu TẤT CẢ bên trong**:
  $$-(2x - 5) = -2x + 5$$
- **Chuyển vế → ĐỔI DẤU** (cộng thành trừ, trừ thành cộng):
  $$2x - 6 = 0 \\Leftrightarrow 2x = 6 \\Leftrightarrow x = 3$$
- **Bẫy chết người với bất phương trình:** Khi **nhân hoặc chia hai vế cho SỐ ÂM**, phải **ĐẢO CHIỀU** dấu bất phương trình!
  $$-2x > 6 \\Leftrightarrow x < -3$$

### 3. Ví dụ mẫu giải từng bước
Giải bất phương trình: $3 - 2(x - 1) \\le 9$.
1. Bỏ ngoặc (nhân $-2$ vào trong): $3 - 2x + 2 \\le 9$
2. Thu gọn vế trái: $5 - 2x \\le 9$
3. Chuyển $+5$ sang phải thành $-5$: $-2x \\le 9 - 5 \\Rightarrow -2x \\le 4$
4. Chia hai vế cho $-2$ (số âm nên **đảo chiều** $\\le$ thành $\\ge$):
   $$x \\ge -2$$

> **Lỗi hay sai:** Quên đổi dấu $-2 \\cdot (-1) = +2$ hoặc quên đảo chiều khi chia cho $-2$.""",
        "quiz": [
            {
                "q": "Khai triển biểu thức $-(3x - 7)$ ta được:",
                "options": ["$-3x - 7$", "$-3x + 7$", "$3x + 7$", "$3x - 7$"],
                "answer": 1,
                "explain": "Khi bỏ ngoặc có dấu trừ đứng trước, ta đổi dấu tất cả hạng tử bên trong: $3x$ thành $-3x$, và $-7$ thành $+7$.",
                "skill": "Quy tắc bỏ ngoặc đổi dấu",
                "grade_origin": 6,
            },
            {
                "q": "Nghiệm của bất phương trình $-3x \\ge 12$ là:",
                "options": ["$x \\ge -4$", "$x \\le -4$", "$x \\ge 4$", "$x \\le 4$"],
                "answer": 1,
                "explain": "Chia hai vế cho $-3$ là số âm nên phải đảo chiều $\\ge$ thành $\\le$: $x \\le -4$.",
                "skill": "Đảo chiều bất phương trình khi chia số âm",
                "grade_origin": 8,
            },
        ],
    },
    {
        "id": "base-frac",
        "chapter_id": "base",
        "code": "Gốc 2",
        "title": "Phân số, tỉ số và phần trăm",
        "branch": "Nền tảng 6-9",
        "grade_origin": 6,
        "duration_min": 10,
        "summary": "Cộng trừ phân số khác mẫu, nhân chia phân số và tránh lỗi rút gọn sai.",
        "spoken_intro": "Phân số xuất hiện ở mọi chương của Toán 10, nhất là xác suất và thống kê. Hôm nay mình cùng ôn lại cách quy đồng, nhân chia và tránh lỗi rút gọn sai nhé.",
        "content_md": """### 1. Công thức cốt lõi
- **Cộng / trừ cùng mẫu:** $\\frac{a}{m} \\pm \\frac{b}{m} = \\frac{a \\pm b}{m}$
- **Quy đồng khác mẫu:** $\\frac{a}{b} + \\frac{c}{d} = \\frac{ad + bc}{bd}$
- **Nhân:** $\\frac{a}{b} \\cdot \\frac{c}{d} = \\frac{ac}{bd}$
- **Chia (nhân nghịch đảo):** $\\frac{a}{b} : \\frac{c}{d} = \\frac{a}{b} \\cdot \\frac{d}{c}$

### 2. Bẫy rút gọn CẤM LÀM
Tuyệt đối **KHÔNG** rút gọn số hạng trong tổng:
$$\\frac{x + 2}{2} \\neq x + 1 \\text{? Không! } \\frac{x+2}{2} = \\frac{x}{2} + 1$$
Chỉ được rút gọn **nhân tử chung** của cả tử và mẫu: $\\frac{2(x+1)}{2} = x + 1$.

### 3. Ví dụ mẫu
Tính $\\frac{2}{3} - \\frac{1}{4}$:
- Mẫu chung nhỏ nhất của $3$ và $4$ là $12$.
- $\\frac{2 \\cdot 4}{12} - \\frac{1 \\cdot 3}{12} = \\frac{8 - 3}{12} = \\frac{5}{12}$.""",
        "quiz": [
            {
                "q": "Kết quả của phép tính $\\frac{1}{2} + \\frac{1}{3}$ là:",
                "options": ["$\\frac{2}{5}$", "$\\frac{5}{6}$", "$\\frac{1}{6}$", "$\\frac{2}{6}$"],
                "answer": 1,
                "explain": "Quy đồng mẫu chung là 6: $\\frac{3}{6} + \\frac{2}{6} = \\frac{5}{6}$. Tuyệt đối không cộng tử với tử, mẫu với mẫu!",
                "skill": "Cộng phân số khác mẫu",
                "grade_origin": 6,
            }
        ],
    },
    {
        "id": "base-ident",
        "chapter_id": "base",
        "code": "Gốc 3",
        "title": "Hằng đẳng thức đáng nhớ & phân tích nhân tử",
        "branch": "Nền tảng 6-9",
        "grade_origin": 8,
        "duration_min": 12,
        "summary": "3 hằng đẳng thức dùng nhiều nhất ở cấp 3 và mẹo tránh lỗi $(a+b)^2 = a^2 + b^2$.",
        "spoken_intro": "Ở lớp 10, ba hằng đẳng thức bậc hai sẽ xuất hiện liên tục trong hàm số, phương trình và đường tròn. Mình cùng nhớ thật chắc để không bao giờ bị rơi mất số hạng 2ab nhé.",
        "content_md": """### 1. Ba hằng đẳng thức sống còn
1. $(A + B)^2 = A^2 + 2AB + B^2$
2. $(A - B)^2 = A^2 - 2AB + B^2$
3. $A^2 - B^2 = (A - B)(A + B)$

> **Bẫy cực phổ biến:** Viết $(x + 3)^2 = x^2 + 9$ là **SAI**! Phải có số hạng ở giữa $+ 6x$:
> $$(x + 3)^2 = x^2 + 6x + 9$$

### 2. Đưa về dạng bình phương (hoàn thành bình phương)
Dùng cực nhiều khi tìm **đỉnh parabol** và **tâm đường tròn** ở Toán 10:
$$x^2 - 6x + 5 = (x^2 - 6x + 9) - 9 + 5 = (x - 3)^2 - 4$$
Mẹo: lấy **một nửa hệ số của $x$** (ở đây $-6$ chia $2$ là $-3$).""",
        "quiz": [
            {
                "q": "Khai triển $(x - 5)^2$ bằng:",
                "options": ["$x^2 - 25$", "$x^2 + 25$", "$x^2 - 10x + 25$", "$x^2 - 5x + 25$"],
                "answer": 2,
                "explain": "Áp dụng $(A-B)^2 = A^2 - 2AB + B^2$ với $A=x, B=5$ ta được $x^2 - 10x + 25$.",
                "skill": "Hằng đẳng thức bình phương một hiệu",
                "grade_origin": 8,
            }
        ],
    },
    {
        "id": "base-linear",
        "chapter_id": "base",
        "code": "Gốc 4",
        "title": "Phương trình bậc nhất & đồ thị đường thẳng $y = ax + b$",
        "branch": "Nền tảng 6-9",
        "grade_origin": 8,
        "duration_min": 10,
        "summary": "Giải nhanh $ax + b = 0$ và vẽ chính xác đường thẳng trên mặt phẳng tọa độ Oxy.",
        "spoken_intro": "Đường thẳng là viên gạch đầu tiên để học bất phương trình hai ẩn và tọa độ Oxy lớp 10. Chỉ cần lấy hai điểm thật gọn là em vẽ chuẩn ngay.",
        "content_md": """### 1. Giải phương trình bậc nhất $ax + b = 0$ ($a \\neq 0$)
Chuyển $b$ sang phải rồi chia cho $a$:
$$ax + b = 0 \\Leftrightarrow x = -\\frac{b}{a}$$

### 2. Vẽ đường thẳng $d: y = ax + b$
Chỉ cần chọn **2 điểm dễ tính** (thường cho $x = 0$ và $y = 0$):
- Ví dụ: $y = 2x - 4$
  - Cho $x = 0 \\Rightarrow y = -4$ → điểm $A(0; -4)$
  - Cho $y = 0 \\Rightarrow 2x - 4 = 0 \\Rightarrow x = 2$ → điểm $B(2; 0)$
  - Nối hai điểm $A, B$ là xong!""",
        "quiz": [
            {
                "q": "Đường thẳng $y = 2x - 6$ cắt trục hoành $Ox$ tại điểm có tọa độ:",
                "options": ["$(0; -6)$", "$(3; 0)$", "$(-3; 0)$", "$(6; 0)$"],
                "answer": 1,
                "explain": "Điểm trên trục $Ox$ có $y = 0$. Thay $y=0$ vào: $2x - 6 = 0 \\Rightarrow x = 3$. Vậy là $(3; 0)$.",
                "skill": "Giao điểm đường thẳng với trục tọa độ",
                "grade_origin": 9,
            }
        ],
    },
    {
        "id": "base-quad",
        "chapter_id": "base",
        "code": "Gốc 5",
        "title": "Phương trình bậc hai $ax^2 + bx + c = 0$ & công thức $\\Delta$",
        "branch": "Nền tảng 6-9",
        "grade_origin": 9,
        "duration_min": 12,
        "summary": "Tính biệt thức Δ và tìm nghiệm chính xác — chìa khóa cho toàn bộ Chương VI Toán 10.",
        "spoken_intro": "Công thức đen-ta của lớp 9 chính là nền móng để xét dấu tam thức bậc hai và giải bất phương trình lớp 10. Mình cùng luyện từng bước nhé.",
        "content_md": """### 1. Biệt thức $\\Delta$ (đen-ta)
Với phương trình $ax^2 + bx + c = 0$ ($a \\neq 0$):
$$\\Delta = b^2 - 4ac$$
- $\\Delta < 0$: Phương trình **vô nghiệm**.
- $\\Delta = 0$: Phương trình có **nghiệm kép** $x_1 = x_2 = -\\frac{b}{2a}$.
- $\\Delta > 0$: Phương trình có **2 nghiệm phân biệt**:
  $$x_1 = \\frac{-b - \\sqrt{\\Delta}}{2a}, \\quad x_2 = \\frac{-b + \\sqrt{\\Delta}}{2a}$$

### 2. Ví dụ mẫu
Giải $x^2 - 5x + 6 = 0$:
- Xác định hệ số: $a = 1$, $b = -5$, $c = 6$.
- $\\Delta = (-5)^2 - 4 \\cdot 1 \\cdot 6 = 25 - 24 = 1 > 0$.
- $x_1 = \\frac{5 - 1}{2} = 2$, $x_2 = \\frac{5 + 1}{2} = 3$.""",
        "quiz": [
            {
                "q": "Biệt thức $\\Delta$ của phương trình $2x^2 - 3x - 2 = 0$ là:",
                "options": ["$-7$", "$25$", "$1$", "$17$"],
                "answer": 1,
                "explain": "$a=2, b=-3, c=-2 \\Rightarrow \\Delta = (-3)^2 - 4(2)(-2) = 9 + 16 = 25$.",
                "skill": "Tính biệt thức delta",
                "grade_origin": 9,
            }
        ],
    },
    {
        "id": "base-pythagoras",
        "chapter_id": "base",
        "code": "Gốc 6",
        "title": "Định lý Pythagoras & tỉ số lượng giác tam giác vuông",
        "branch": "Nền tảng 6-9",
        "grade_origin": 9,
        "duration_min": 10,
        "summary": "Tính cạnh huyền, cạnh góc vuông và nhớ mẹo Sin–Cos–Tan–Cot.",
        "spoken_intro": "Định lý Pythagoras và sin, cô-sin, tang trong tam giác vuông sẽ mở cánh cửa cho cả hình học phẳng, lượng giác và vectơ lớp 10.",
        "content_md": """### 1. Định lý Pythagoras
Trong tam giác vuông tại $A$ có cạnh huyền $BC$:
$$BC^2 = AB^2 + AC^2$$

### 2. Mẹo nhớ Sin – Cos – Tan – Cot
- **Sin** = Đối / Huyền ("**S**ao **Đ**i **H**ọc")
- **Cos** = Kề / Huyền ("**C**ứ **K**hóc **H**oài")
- **Tan** = Đối / Kề ("**T**hôi **Đ**ừng **K**hóc")
- **Cot** = Kề / Đối ("**C**ó **K**ẹo **Đ**ây")""",
        "quiz": [
            {
                "q": "Tam giác $ABC$ vuông tại $A$, $AB = 3$, $AC = 4$. Độ dài cạnh huyền $BC$ là:",
                "options": ["$5$", "$7$", "$\\sqrt{7}$", "$6$"],
                "answer": 0,
                "explain": "$BC^2 = 3^2 + 4^2 = 9 + 16 = 25 \\Rightarrow BC = 5$.",
                "skill": "Định lý Pythagoras",
                "grade_origin": 8,
            }
        ],
    },

    # --- CHAPTER 1 ---
    {
        "id": "ch1-l1",
        "chapter_id": "ch1",
        "code": "Bài 1",
        "title": "Mệnh đề toán học",
        "branch": "Đại số",
        "grade_origin": 10,
        "duration_min": 15,
        "summary": "Hiểu thế nào là mệnh đề, mệnh đề phủ định, kéo theo ($P \\Rightarrow Q$), tương đương ($P \\Leftrightarrow Q$) và kí hiệu $\\forall, \\exists$.",
        "spoken_intro": "Chào em, hôm nay mình bước vào bài đầu tiên của Toán lớp 10: Mệnh đề. Em cứ hiểu thật đơn giản, mệnh đề là một câu khẳng định mà ta có thể nói chắc chắn nó Đúng hoặc Sai.",
        "content_md": """### 1. Mệnh đề là gì?
Là **câu khẳng định** có tính **đúng** hoặc **sai** (không thể vừa đúng vừa sai).
- ✅ "Số $2$ là số nguyên tố" → Mệnh đề đúng.
- ❌ "Hà Nội đẹp quá!" → Câu cảm thán, **không phải** mệnh đề.
- ❓ "$x + 2 > 5$" → **Mệnh đề chứa biến** (tùy giá trị $x$ mới đúng hoặc sai).

### 2. Phủ định của mệnh đề
- Phủ định của $P$ kí hiệu là $\\overline{P}$ (đúng thành sai, sai thành đúng).
- **Quy tắc đổi kí hiệu $\\forall$ và $\\exists$:**
  - Phủ định của "$\\forall x \\in X, P(x)$" là "$\\exists x \\in X, \\overline{P(x)}$".
  - Phủ định của "$\\exists x \\in X, P(x)$" là "$\\forall x \\in X, \\overline{P(x)}$".

### 3. Mệnh đề kéo theo ($P \\Rightarrow Q$) và tương đương ($P \\Leftrightarrow Q$)
- $P \\Rightarrow Q$ đọc là "Nếu $P$ thì $Q$". Chỉ **SAI** duy nhất khi **$P$ đúng mà $Q$ sai**.
- Trong định lý "$P \\Rightarrow Q$": $P$ là **điều kiện đủ** để có $Q$; $Q$ là **điều kiện cần** để có $P$.
- $P \\Leftrightarrow Q$ đọc là "$P$ khi và chỉ khi $Q$". Đúng khi $P$ và $Q$ **cùng đúng** hoặc **cùng sai**.

### 4. Ví dụ mẫu
Tìm mệnh đề phủ định của: "$\\forall x \\in \\mathbb{R}, x^2 + 1 > 0$".
- Đổi $\\forall$ thành $\\exists$.
- Đổi $>$ thành $\\le$ (nhớ phải có dấu bằng!).
- Đáp án: "$\\exists x \\in \\mathbb{R}, x^2 + 1 \\le 0$".""",
        "quiz": [
            {
                "q": "Phủ định của mệnh đề \"$\\forall x \\in \\mathbb{R}, x^2 > 0$\" là:",
                "options": [
                    "$\\forall x \\in \\mathbb{R}, x^2 \\le 0$",
                    "$\\exists x \\in \\mathbb{R}, x^2 < 0$",
                    "$\\exists x \\in \\mathbb{R}, x^2 \\le 0$",
                    "$\\exists x \\in \\mathbb{R}, x^2 > 0$",
                ],
                "answer": 2,
                "explain": "Đổi $\\forall$ thành $\\exists$, và phủ định của $>$ là $\\le$ (không được quên dấu bằng).",
                "skill": "Phủ định mệnh đề chứa kí hiệu ∀, ∃",
                "grade_origin": 10,
            }
        ],
    },
    {
        "id": "ch1-l2",
        "chapter_id": "ch1",
        "code": "Bài 2",
        "title": "Tập hợp và các phép toán trên tập hợp",
        "branch": "Đại số",
        "grade_origin": 10,
        "duration_min": 15,
        "summary": "Giao ($A \\cap B$), hợp ($A \\cup B$), hiệu ($A \\setminus B$), phần bù và biểu diễn trên trục số.",
        "spoken_intro": "Bài 2 là Tập hợp. Em chỉ cần nhớ 3 chữ: Giao là lấy phần chung, Hợp là gom hết lại, còn Hiệu A trừ B là lấy phần thuộc A nhưng không thuộc B.",
        "content_md": """### 1. Kí hiệu khoảng – đoạn – nửa khoảng
- Ngoặc tròn `(a; b)`: **KHÔNG** lấy đầu mút ($a < x < b$).
- Ngoặc vuông `[a; b]`: **CÓ** lấy đầu mút ($a \\le x \\le b$).

### 2. Ba phép toán quan trọng nhất
- **Giao ($A \\cap B$):** Lấy phần tử **chung** (thuộc cả $A$ và $B$).
- **Hợp ($A \\cup B$):** Gom **tất cả** phần tử (thuộc $A$ hoặc $B$).
- **Hiệu ($A \\setminus B$):** Lấy phần tử thuộc $A$ nhưng **không** thuộc $B$.

### 3. Mẹo giải nhanh trên trục số
Cho $A = (-2; 5]$ và $B = [1; 7)$:
- Vẽ trục số đánh dấu các mốc $-2, 1, 5, 7$ theo thứ tự từ trái sang phải.
- $A \\cap B = [1; 5]$ (phần cả hai cùng tô).
- $A \\cup B = (-2; 7)$ (từ mốc nhỏ nhất đến lớn nhất).
- $A \\setminus B = (-2; 1)$ (chú ý: tại $1$, $B$ có lấy nên $A \\setminus B$ **không** lấy $1$!).""",
        "quiz": [
            {
                "q": "Cho $A = [-1; 4)$ và $B = (2; 6]$. Tập $A \\cap B$ là:",
                "options": ["$[-1; 6]$", "$(2; 4)$", "$[2; 4]$", "$[-1; 2]$"],
                "answer": 1,
                "explain": "Phần chung giữa $[-1; 4)$ và $(2; 6]$ nằm giữa $2$ và $4$, không lấy cả hai đầu mút nên là $(2; 4)$.",
                "skill": "Phép giao trên trục số",
                "grade_origin": 10,
            }
        ],
    },

    # --- CHAPTER 2 ---
    {
        "id": "ch2-l1",
        "chapter_id": "ch2",
        "code": "Bài 3 & 4",
        "title": "Bất phương trình và hệ BPT bậc nhất hai ẩn",
        "branch": "Đại số",
        "grade_origin": 10,
        "duration_min": 18,
        "summary": "3 bước biểu diễn miền nghiệm và tìm GTLN/GTNN tại các đỉnh của đa giác miền nghiệm.",
        "spoken_intro": "Để vẽ miền nghiệm của bất phương trình hai ẩn, em chỉ cần làm đúng 3 bước: vẽ đường thẳng bờ, thử điểm gốc O không không, rồi gạch bỏ phần không thỏa mãn.",
        "content_md": """### 1. Dạng tổng quát
Bất phương trình bậc nhất hai ẩn có dạng $ax + by < c$ (hoặc $\\le, >, \\ge$), với $a, b$ không đồng thời bằng $0$.

### 2. Ba bước biểu diễn miền nghiệm
1. **Vẽ đường thẳng bờ** $d: ax + by = c$.
   - Có dấu bằng ($\\le, \\ge$) → nét **liền**.
   - Không có dấu bằng ($<, >$) → nét **đứt**.
2. **Thử một điểm** không nằm trên $d$ (thường chọn $O(0; 0)$ nếu $c \\neq 0$).
3. Nếu tọa độ điểm đó **thỏa mãn** → **giữ lại** nửa mặt phẳng chứa điểm đó, gạch bỏ nửa còn lại.

### 3. Mẹo làm bài toán tối ưu thực tế
Giá trị lớn nhất hoặc nhỏ nhất của biểu thức $F(x, y) = mx + ny$ trên một đa giác miền nghiệm luôn đạt được tại **một trong các đỉnh** của đa giác đó!""",
        "quiz": [
            {
                "q": "Cặp số nào sau đây là nghiệm của bất phương trình $2x - y > 3$?",
                "options": ["$(0; 0)$", "$(1; 0)$", "$(2; 0)$", "$(1; -1)$"],
                "answer": 2,
                "explain": "Thay $(2; 0)$ vào: $2(2) - 0 = 4 > 3$ (ĐÚNG).",
                "skill": "Kiểm tra nghiệm BPT bậc nhất hai ẩn",
                "grade_origin": 10,
            }
        ],
    },

    # --- CHAPTER 3 ---
    {
        "id": "ch3-l1",
        "chapter_id": "ch3",
        "code": "Bài 5 & 6",
        "title": "Giá trị lượng giác (0°–180°) và Hệ thức lượng trong tam giác",
        "branch": "Lượng giác",
        "grade_origin": 10,
        "duration_min": 20,
        "summary": "Ghi nhớ bảng góc đặc biệt, dấu của sin/cos góc tù, định lý cô-sin, định lý sin và 5 công thức diện tích.",
        "spoken_intro": "Ở chương này em chỉ cần nắm vững 2 công thức chủ lực: định lý cô-sin để tính cạnh hoặc góc khi biết hai cạnh kề và góc xen giữa, và định lý sin để liên hệ với bán kính đường tròn ngoại tiếp.",
        "content_md": """### 1. Góc tù ($90^\\circ < \\alpha < 180^\\circ$) khác gì góc nhọn?
- $\\sin\\alpha > 0$ (vẫn **dương**)
- $\\cos\\alpha < 0$, $\\tan\\alpha < 0$, $\\cot\\alpha < 0$ (bị **âm**!)
- **Hai góc bù nhau ($\\alpha$ và $180^\\circ - \\alpha$):** $\\sin$ giữ nguyên, còn $\\cos, \\tan, \\cot$ đổi dấu.

### 2. Định lý Cô-sin (siêu hữu ích!)
$$a^2 = b^2 + c^2 - 2bc\\cos A$$
Rút ra góc:
$$\\cos A = \\frac{b^2 + c^2 - a^2}{2bc}$$

### 3. Định lý Sin
$$\\frac{a}{\\sin A} = \\frac{b}{\\sin B} = \\frac{c}{\\sin C} = 2R$$

### 4. Công thức diện tích tam giác hay dùng
- $S = \\frac{1}{2} a h_a = \\frac{1}{2} bc \\sin A$
- $S = \\frac{abc}{4R} = pr$
- **Công thức Heron:** $S = \\sqrt{p(p-a)(p-b)(p-c)}$ với $p = \\frac{a+b+c}{2}$.""",
        "quiz": [
            {
                "q": "Với góc $\\alpha$ tù ($90^\\circ < \\alpha < 180^\\circ$), khẳng định nào đúng?",
                "options": ["$\\sin\\alpha < 0$", "$\\cos\\alpha > 0$", "$\\sin\\alpha > 0$", "$\\tan\\alpha > 0$"],
                "answer": 2,
                "explain": "Với mọi góc từ $0^\\circ$ đến $180^\\circ$, tung độ điểm trên nửa đường tròn đơn vị luôn không âm nên $\\sin\\alpha > 0$, còn $\\cos, \\tan, \\cot$ đều âm khi góc tù.",
                "skill": "Dấu giá trị lượng giác góc tù",
                "grade_origin": 10,
            }
        ],
    },

    # --- CHAPTER 4 ---
    {
        "id": "ch4-l1",
        "chapter_id": "ch4",
        "code": "Bài 7–11",
        "title": "Vectơ, tọa độ vectơ và tích vô hướng",
        "branch": "Vectơ",
        "grade_origin": 10,
        "duration_min": 22,
        "summary": "Quy tắc 3 điểm, quy tắc hình bình hành, tính tọa độ $\\vec{AB}$, độ dài và tích vô hướng.",
        "spoken_intro": "Vectơ thực ra rất gần gũi, nó giống như một mũi tên cho biết em đi theo hướng nào và đi xa bao nhiêu. Bài này mình sẽ nắm chắc quy tắc cộng trừ, tọa độ và tích vô hướng.",
        "content_md": """### 1. Quy tắc 3 điểm (nối đuôi) & trừ vectơ
- **Cộng (nối đuôi):** $\\vec{AB} + \\vec{BC} = \\vec{AC}$
- **Trừ (chung gốc):** $\\vec{OB} - \\vec{OA} = \\vec{AB}$ *(mẹo: lấy **sau trừ trước**)*
- **Trung điểm $I$ của $AB$:** $\\vec{IA} + \\vec{IB} = \\vec{0}$

### 2. Vectơ trong mặt phẳng tọa độ $Oxy$
Với $A(x_A; y_A)$ và $B(x_B; y_B)$:
- $\\vec{AB} = (x_B - x_A;\\; y_B - y_A)$ *(luôn lấy **cuối trừ đầu**!)*
- Độ dài: $|\\vec{u}| = \\sqrt{x^2 + y^2}$ với $\\vec{u} = (x; y)$.
- Trung điểm $I$ của $AB$: $I\\left(\\frac{x_A+x_B}{2};\\; \\frac{y_A+y_B}{2}\\right)$.

### 3. Tích vô hướng (tạo ra MỘT SỐ, không phải vectơ!)
- Theo góc: $\\vec{u} \\cdot \\vec{v} = |\\vec{u}| \\cdot |\\vec{v}| \\cdot \\cos(\\vec{u}, \\vec{v})$
- Theo tọa độ: $\\vec{u} \\cdot \\vec{v} = x_1 x_2 + y_1 y_2$
- **Điều kiện vuông góc cực quan trọng:** $\\vec{u} \\perp \\vec{v} \\Leftrightarrow \\vec{u} \\cdot \\vec{v} = 0$.""",
        "quiz": [
            {
                "q": "Cho $A(1; 2)$ và $B(4; -2)$. Tọa độ vectơ $\\vec{AB}$ là:",
                "options": ["$(5; 0)$", "$(3; -4)$", "$(-3; 4)$", "$(3; 0)$"],
                "answer": 1,
                "explain": "Lấy tọa độ điểm cuối trừ điểm đầu: $\\vec{AB} = (4-1;\\; -2-2) = (3; -4)$.",
                "skill": "Tính tọa độ vectơ AB",
                "grade_origin": 10,
            }
        ],
    },

    # --- CHAPTER 5 ---
    {
        "id": "ch5-l1",
        "chapter_id": "ch5",
        "code": "Bài 12–14",
        "title": "Số gần đúng, xu thế trung tâm và độ phân tán",
        "branch": "Thống kê",
        "grade_origin": 10,
        "duration_min": 14,
        "summary": "Tính số trung bình, trung vị, tứ phân vị ($Q_1, Q_2, Q_3$), khoảng biến thiên và phương sai.",
        "spoken_intro": "Thống kê là chương dễ lấy điểm nhất trong Toán 10. Điều quan trọng nhất là trước khi tìm trung vị hay tứ phân vị, em luôn phải sắp xếp dãy số từ bé đến lớn trước nhé.",
        "content_md": """### 1. Số trung bình ($\\overline{x}$), Trung vị ($M_e$) và Mốt ($M_o$)
- **Trung bình:** $\\overline{x} = \\frac{x_1 + x_2 + \\dots + x_n}{n}$.
- **Trung vị ($M_e$):** *Bắt buộc sắp xếp số liệu tăng dần trước!*
  - Nếu $n$ lẻ → lấy số **chính giữa**.
  - Nếu $n$ chẵn → trung bình cộng của **hai số chính giữa**.
- **Mốt ($M_o$):** Giá trị xuất hiện **nhiều lần nhất**.

### 2. Tứ phân vị ($Q_1, Q_2, Q_3$)
- $Q_2 = M_e$ (chia dãy thành 2 nửa).
- $Q_1$ là trung vị của **nửa dưới**; $Q_3$ là trung vị của **nửa trên**.
- **Khoảng tứ phân vị:** $\\Delta_Q = Q_3 - Q_1$ (đo độ trải rộng của 50% dữ liệu giữa).""",
        "quiz": [
            {
                "q": "Trung vị của mẫu số liệu: $7, 2, 9, 4, 5$ là:",
                "options": ["$9$", "$5$", "$4$", "$5.4$"],
                "answer": 1,
                "explain": "Sắp xếp tăng dần: $2, 4, 5, 7, 9$. Số nằm chính giữa là $5$.",
                "skill": "Tìm trung vị mẫu số liệu",
                "grade_origin": 10,
            }
        ],
    },

    # --- CHAPTER 6 ---
    {
        "id": "ch6-l1",
        "chapter_id": "ch6",
        "code": "Bài 15 & 16",
        "title": "Hàm số và hàm số bậc hai (Parabol)",
        "branch": "Hàm số",
        "grade_origin": 10,
        "duration_min": 20,
        "summary": "Tìm tập xác định, xác định đỉnh parabol $I\\left(-\\frac{b}{2a}; -\\frac{\\Delta}{4a}\\right)$, trục đối xứng và bảng biến thiên.",
        "spoken_intro": "Hàm số bậc hai là trái tim của đại số lớp 10. Đồ thị của nó luôn là một đường parabol hình chữ U úp hoặc ngửa tùy vào dấu của hệ số a.",
        "content_md": """### 1. Tập xác định hay gặp
- Mẫu số phải khác $0$: $\\frac{1}{A} \\Rightarrow A \\neq 0$.
- Biểu thức dưới căn bậc hai phải không âm: $\\sqrt{A} \\Rightarrow A \\ge 0$.

### 2. Hàm số bậc hai $y = ax^2 + bx + c$ ($a \\neq 0$)
- **Bề lõm:**
  - $a > 0$: Parabol **ngửa lên** (có giá trị **nhỏ nhất** tại đỉnh).
  - $a < 0$: Parabol **úp xuống** (có giá trị **lớn nhất** tại đỉnh).
- **Trục đối xứng:** $x = -\\frac{b}{2a}$.
- **Tọa độ đỉnh:** $I\\left(-\\frac{b}{2a};\\; -\\frac{\\Delta}{4a}\\right)$ *(mẹo: tìm $x_I$ trước rồi thay thẳng $x_I$ vào đề để tính $y_I$ cho đỡ quên công thức!)*.""",
        "quiz": [
            {
                "q": "Hoành độ đỉnh của parabol $y = x^2 - 4x + 1$ là:",
                "options": ["$x = -2$", "$x = 2$", "$x = 4$", "$x = -4$"],
                "answer": 1,
                "explain": "$a=1, b=-4 \\Rightarrow x_I = -\\frac{-4}{2 \\cdot 1} = 2$.",
                "skill": "Tìm đỉnh parabol",
                "grade_origin": 10,
            }
        ],
    },
    {
        "id": "ch6-l2",
        "chapter_id": "ch6",
        "code": "Bài 17 & 18",
        "title": "Dấu của tam thức bậc hai & giải BPT bậc hai",
        "branch": "Hàm số",
        "grade_origin": 10,
        "duration_min": 20,
        "summary": "Thuộc lòng câu thần chú 'trong trái – ngoài cùng' để giải mọi bất phương trình bậc hai trong 10 giây.",
        "spoken_intro": "Để xét dấu tam thức bậc hai, em chỉ cần nhớ một câu thần chú rất dễ thuộc: Trong trái, ngoài cùng. Nghĩa là giữa hai nghiệm thì trái dấu với a, còn ngoài hai nghiệm thì cùng dấu với a.",
        "content_md": """### 1. Xét dấu $f(x) = ax^2 + bx + c$ ($a \\neq 0$)
Tính $\\Delta = b^2 - 4ac$:
- **$\\Delta < 0$:** $f(x)$ luôn **cùng dấu với $a$** với mọi $x \\in \\mathbb{R}$.
- **$\\Delta = 0$:** $f(x)$ luôn **cùng dấu với $a$** với mọi $x \\neq -\\frac{b}{2a}$.
- **$\\Delta > 0$ (có 2 nghiệm $x_1 < x_2$):** Thần chú **"Trong trái – Ngoài cùng"**:
  - $x \\in (x_1; x_2)$: **trái dấu** với $a$.
  - $x < x_1$ hoặc $x > x_2$: **cùng dấu** với $a$.

### 2. Ví dụ mẫu
Giải $x^2 - 5x + 6 < 0$:
- $a = 1 > 0$, phương trình có 2 nghiệm $x_1 = 2$, $x_2 = 3$.
- Đề hỏi $< 0$ (âm, tức là **trái dấu** với $a = 1 > 0$) → chọn khoảng **ở giữa** hai nghiệm:
  $$2 < x < 3 \\quad \\text{hay } x \\in (2; 3)$$""",
        "quiz": [
            {
                "q": "Tập nghiệm của bất phương trình $x^2 - 4x + 3 \\le 0$ là:",
                "options": ["$(-\\infty; 1] \\cup [3; +\\infty)$", "$[1; 3]$", "$(1; 3)$", "$[-3; -1]$"],
                "answer": 1,
                "explain": "Hai nghiệm là $1$ và $3$, $a = 1 > 0$. Cần $\\le 0$ (trái dấu $a$) nên lấy đoạn ở giữa $[1; 3]$.",
                "skill": "Dấu của tam thức bậc hai",
                "grade_origin": 10,
            }
        ],
    },

    # --- CHAPTER 7 ---
    {
        "id": "ch7-l1",
        "chapter_id": "ch7",
        "code": "Bài 19–22",
        "title": "Đường thẳng, đường tròn và ba đường conic trong Oxy",
        "branch": "Tọa độ Oxy",
        "grade_origin": 10,
        "duration_min": 22,
        "summary": "Vectơ pháp tuyến, vectơ chỉ phương, khoảng cách điểm đến đường thẳng, phương trình đường tròn và elip.",
        "spoken_intro": "Trong mặt phẳng tọa độ Oxy, mọi đường thẳng đều được mô tả bởi vectơ pháp tuyến vuông góc với nó, còn đường tròn thì chỉ cần tâm và bán kính thôi em nhé.",
        "content_md": """### 1. Phương trình đường thẳng $\\Delta$
- Qua $M(x_0; y_0)$ và có **vectơ pháp tuyến** $\\vec{n} = (a; b)$:
  $$a(x - x_0) + b(y - y_0) = 0$$
- **Khoảng cách từ điểm $M(x_0; y_0)$ đến $\\Delta: ax + by + c = 0$:**
  $$d(M, \\Delta) = \\frac{|ax_0 + by_0 + c|}{\\sqrt{a^2 + b^2}}$$

### 2. Phương trình đường tròn tâm $I(a; b)$, bán kính $R$
$$(x - a)^2 + (y - b)^2 = R^2$$
*(Mẹo đọc nhanh: đổi dấu số trong ngoặc để ra tâm $I$, lấy căn bậc hai vế phải để ra bán kính $R$!)*

### 3. Ba đường conic cơ bản
- **Elip:** $\\frac{x^2}{a^2} + \\frac{y^2}{b^2} = 1$ ($a > b > 0$, $c^2 = a^2 - b^2$)
- **Hypebol:** $\\frac{x^2}{a^2} - \\frac{y^2}{b^2} = 1$ ($c^2 = a^2 + b^2$)
- **Parabol:** $y^2 = 2px$ ($p > 0$)""",
        "quiz": [
            {
                "q": "Đường tròn $(x - 2)^2 + (y + 3)^2 = 16$ có tâm và bán kính là:",
                "options": ["$I(-2; 3), R = 4$", "$I(2; -3), R = 4$", "$I(2; -3), R = 16$", "$I(-2; 3), R = 16$"],
                "answer": 1,
                "explain": "Đổi dấu trong ngoặc được tâm $I(2; -3)$, và $R = \\sqrt{16} = 4$.",
                "skill": "Đọc tâm và bán kính đường tròn",
                "grade_origin": 10,
            }
        ],
    },

    # --- CHAPTER 8 ---
    {
        "id": "ch8-l1",
        "chapter_id": "ch8",
        "code": "Bài 23–25",
        "title": "Quy tắc đếm, hoán vị, chỉnh hợp, tổ hợp & Newton",
        "branch": "Tổ hợp & Xác suất",
        "grade_origin": 10,
        "duration_min": 20,
        "summary": "Cách phân biệt nhanh khi nào dùng Quy tắc cộng / nhân, $P_n$, $A_n^k$ và $C_n^k$.",
        "spoken_intro": "Bí quyết để không bao giờ nhầm chỉnh hợp với tổ hợp rất đơn giản: em chỉ cần tự hỏi, nếu đổi chỗ hai phần tử cho nhau thì có tạo ra kết quả mới không? Nếu có thì dùng chỉnh hợp A, còn không thì dùng tổ hợp C.",
        "content_md": """### 1. Quy tắc cộng vs Quy tắc nhân
- **Cộng:** Các phương án **độc lập** ("hoặc trường hợp 1, hoặc trường hợp 2").
- **Nhân:** Các bước **liên tiếp** phải làm đủ mới xong việc ("bước 1 **và** bước 2").

### 2. Phân biệt $P_n$, $A_n^k$, $C_n^k$ (tuyệt chiêu không bao giờ nhầm)
- **Hoán vị $P_n = n!$:** Sắp xếp **tất cả** $n$ phần tử.
- **Chỉnh hợp $A_n^k = \\frac{n!}{(n-k)!}$:** Chọn $k$ trong $n$ phần tử và **CÓ sắp xếp thứ tự** (ví dụ: chọn lớp trưởng và lớp phó).
- **Tổ hợp $C_n^k = \\frac{n!}{k!(n-k)!}$:** Chọn $k$ trong $n$ phần tử và **KHÔNG quan tâm thứ tự** (ví dụ: chọn 2 bạn đi trực nhật).""",
        "quiz": [
            {
                "q": "Số cách chọn 2 bạn từ một nhóm 5 bạn để cùng đi trực nhật là:",
                "options": ["$20$", "$10$", "$25$", "$5$"],
                "answer": 1,
                "explain": "Không phân biệt thứ tự vai trò nên dùng tổ hợp: $C_5^2 = \\frac{5 \\cdot 4}{2} = 10$.",
                "skill": "Phân biệt chỉnh hợp và tổ hợp",
                "grade_origin": 10,
            }
        ],
    },

    # --- CHAPTER 9 ---
    {
        "id": "ch9-l1",
        "chapter_id": "ch9",
        "code": "Bài 26 & 27",
        "title": "Biến cố và định nghĩa cổ điển của xác suất",
        "branch": "Tổ hợp & Xác suất",
        "grade_origin": 10,
        "duration_min": 15,
        "summary": "Tính xác suất $P(A) = \\frac{n(A)}{n(\\Omega)}$ và dùng biến cố đối $P(\\overline{A}) = 1 - P(A)$.",
        "spoken_intro": "Xác suất cổ điển chỉ xoay quanh một tỉ số duy nhất: số kết quả thuận lợi chia cho tổng số kết quả có thể xảy ra. Và nhớ rằng xác suất luôn nằm trong đoạn từ 0 đến 1 nhé.",
        "content_md": """### 1. Công thức cổ điển
$$P(A) = \\frac{n(A)}{n(\\Omega)}$$
- $n(\\Omega)$: tổng số kết quả có thể xảy ra (không gian mẫu).
- $n(A)$: số kết quả **thuận lợi** cho biến cố $A$.
- Luôn có: $0 \\le P(A) \\le 1$.

### 2. Mẹo "Biến cố đối" khi gặp chữ "ít nhất 1"
$$P(A) = 1 - P(\\overline{A})$$
Gặp bài toán hỏi "có **ít nhất 1**..." thì hãy tính trường hợp ngược lại "**không có cái nào**" rồi lấy $1$ trừ đi — nhanh và ít sai hơn nhiều!""",
        "quiz": [
            {
                "q": "Gieo một con xúc xắc cân đối 1 lần. Xác suất để xuất hiện mặt chẵn là:",
                "options": ["$\\frac{1}{6}$", "$\\frac{1}{3}$", "$\\frac{1}{2}$", "$\\frac{2}{3}$"],
                "answer": 2,
                "explain": "Không gian mẫu có 6 mặt; mặt chẵn gồm {2, 4, 6} (3 mặt). Vậy $P = \\frac{3}{6} = \\frac{1}{2}$.",
                "skill": "Tính xác suất cổ điển",
                "grade_origin": 10,
            }
        ],
    },
]

# Gentle 8-question diagnostic check to detect grade 6-9 foundational gaps quickly
DIAGNOSTIC_QUESTIONS: list[dict[str, Any]] = [
    {
        "id": "d1",
        "q": "Tính giá trị của $-5 + 8 - (-3)$:",
        "options": ["$0$", "$6$", "$-6$", "$16$"],
        "answer": 1,
        "branch": "Nền tảng 6-9",
        "skill": "Cộng trừ số nguyên âm",
        "grade_origin": 6,
        "lesson_id": "base-sign",
        "explain": "$-(-3) = +3$, nên $-5 + 8 + 3 = 6$.",
    },
    {
        "id": "d2",
        "q": "Tính $\\frac{1}{2} + \\frac{1}{4}$:",
        "options": ["$\\frac{2}{6}$", "$\\frac{3}{4}$", "$\\frac{1}{6}$", "$\\frac{2}{4}$"],
        "answer": 1,
        "branch": "Nền tảng 6-9",
        "skill": "Cộng phân số khác mẫu",
        "grade_origin": 6,
        "lesson_id": "base-frac",
        "explain": "$\\frac{1}{2} = \\frac{2}{4}$, nên $\\frac{2}{4} + \\frac{1}{4} = \\frac{3}{4}$.",
    },
    {
        "id": "d3",
        "q": "Giải bất phương trình $-2x > 6$:",
        "options": ["$x > -3$", "$x < -3$", "$x > 3$", "$x < 3$"],
        "answer": 1,
        "branch": "Nền tảng 6-9",
        "skill": "Đảo chiều bất phương trình khi chia số âm",
        "grade_origin": 8,
        "lesson_id": "base-sign",
        "explain": "Chia hai vế cho $-2$ (số âm) phải đảo chiều: $x < -3$.",
    },
    {
        "id": "d4",
        "q": "Khai triển $(x + 3)^2$ ta được:",
        "options": ["$x^2 + 9$", "$x^2 + 3x + 9$", "$x^2 + 6x + 9$", "$2x + 6$"],
        "answer": 2,
        "branch": "Nền tảng 6-9",
        "skill": "Hằng đẳng thức bình phương một tổng",
        "grade_origin": 8,
        "lesson_id": "base-ident",
        "explain": "$(x+3)^2 = x^2 + 2\\cdot x\\cdot 3 + 3^2 = x^2 + 6x + 9$.",
    },
    {
        "id": "d5",
        "q": "Tìm nghiệm của phương trình $2x - 8 = 0$:",
        "options": ["$x = -4$", "$x = 4$", "$x = 6$", "$x = 16$"],
        "answer": 1,
        "branch": "Nền tảng 6-9",
        "skill": "Giải phương trình bậc nhất",
        "grade_origin": 8,
        "lesson_id": "base-linear",
        "explain": "Chuyển $-8$ sang phải thành $+8$: $2x = 8 \\Rightarrow x = 4$.",
    },
    {
        "id": "d6",
        "q": "Biệt thức $\\Delta$ của $x^2 - 4x + 3 = 0$ là:",
        "options": ["$4$", "$-4$", "$16$", "$28$"],
        "answer": 0,
        "branch": "Nền tảng 6-9",
        "skill": "Tính biệt thức delta",
        "grade_origin": 9,
        "lesson_id": "base-quad",
        "explain": "$\\Delta = (-4)^2 - 4 \\cdot 1 \\cdot 3 = 16 - 12 = 4$.",
    },
    {
        "id": "d7",
        "q": "Tam giác vuông có hai cạnh góc vuông $6$ và $8$. Cạnh huyền bằng:",
        "options": ["$14$", "$10$", "$\\sqrt{28}$", "$12$"],
        "answer": 1,
        "branch": "Nền tảng 6-9",
        "skill": "Định lý Pythagoras",
        "grade_origin": 8,
        "lesson_id": "base-pythagoras",
        "explain": "$\\sqrt{6^2 + 8^2} = \\sqrt{36 + 64} = \\sqrt{100} = 10$.",
    },
    {
        "id": "d8",
        "q": "Với $A = (1; 4)$ và $B = [3; 6)$, tập $A \\cap B$ là:",
        "options": ["$(1; 6)$", "$[3; 4)$", "$(3; 4]$", "$[3; 4]$"],
        "answer": 1,
        "branch": "Đại số",
        "skill": "Phép giao trên trục số",
        "grade_origin": 10,
        "lesson_id": "ch1-l2",
        "explain": "Số $3$ thuộc cả $A$ và $B$ nên lấy $[3$. Số $4$ không thuộc $A$ nên lấy $4)$. Kết quả: $[3; 4)$.",
    },
]

LESSONS_BY_ID = {l["id"]: l for l in LESSONS}
CHAPTERS_BY_ID = {c["id"]: c for c in CHAPTERS}
