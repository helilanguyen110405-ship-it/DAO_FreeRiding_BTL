# Bài Tập Lớn: Tiền Số & Công Nghệ Blockchain

## Đề tài: Ảnh hưởng của quy mô mạng lưới đến hiện tượng "ăn theo" (Free-riding) và duy trì hàng hóa công trong DAO

## Link

- **GitHub Repository:** https://github.com/helilanguyen110405-ship-it/DAO_FreeRiding_BTL
- **Live Demo (Streamlit Cloud):** https://daofreeridingbtl-bclnlgoywuewjkbjvmpuhv.streamlit.app/

Bạn có thể truy cập Dashboard trực tuyến để xem kết quả mô phỏng
ảnh hưởng của quy mô mạng lưới đến hiện tượng Free-riding trong DAO,
đồng thời so sánh hai kịch bản Baseline và Penalty.

> **Mục tiêu:** Nghiên cứu mối quan hệ giữa quy mô mạng lưới DAO, hành vi đóng góp của thành viên và khả năng duy trì quỹ hàng hóa công thông qua mô phỏng tác nhân (Agent-Based Modeling), Smart Contract và Dashboard trực quan hóa dữ liệu.

---

### 1. Cấu trúc thư mục dự án

```text
DAO_FreeRiding_BTL/
│
├── abm/
│   ├── agents.py                       # Khởi tạo tác nhân và mô hình hóa hành vi đóng góp
│   ├── model.py                        # Mô hình mô phỏng hoạt động DAO qua nhiều vòng
│   ├── experiments.py                  # Thực nghiệm Baseline và Penalty trên nhiều quy mô DAO
│   └── analysis.py                     # Phân tích dữ liệu và trực quan hóa kết quả
│
├── contracts/
│   └── PublicGoodsDAO.sol              # Smart Contract quản lý thành viên, đóng góp và quỹ chung
│
├── scripts/
│   ├── deploy.js                       # Triển khai Smart Contract lên blockchain cục bộ
│   ├── demo.js                         # Kịch bản trình diễn hoạt động của DAO
│   └── test_penalty.py                 # Kiểm tra và so sánh hành vi Baseline và Penalty
│
├── dashboard/
│   └── app.py                          # Giao diện Dashboard tương tác bằng Streamlit
│
├── results/
│   ├── data/
│   │   ├── experiment_runs.csv         # Kết quả từng lần chạy mô phỏng Baseline
│   │   ├── experiment_history.csv      # Lịch sử mô phỏng theo từng vòng
│   │   ├── experiment_summary.csv      # Bảng tổng hợp kết quả Baseline
│   │   ├── experiment_runs_comparison.csv
│   │   │                                  # Kết quả từng lần chạy của hai kịch bản
│   │   ├── experiment_history_comparison.csv
│   │   │                                  # Lịch sử mô phỏng Baseline và Penalty
│   │   └── experiment_summary_comparison.csv
│   │                                      # Bảng tổng hợp so sánh hai kịch bản
│   │
│   └── charts/
│       ├── contribution_by_size.png    # Mức đóng góp trung bình theo quy mô DAO
│       ├── free_rider_by_size.png      # Tỷ lệ thành viên không đóng góp theo quy mô
│       ├── collapse_probability.png   # Xác suất sụp đổ quỹ chung
│       └── treasury_by_size.png        # Giá trị ngân quỹ cuối kỳ
│
├── README.md                           # Tài liệu giới thiệu và hướng dẫn dự án
└── ...
```

---

### 2. Quy trình thực hiện

#### Giai đoạn 1: Xây dựng mô hình mô phỏng Free-riding bằng Python (Off-chain / ABM)

Dự án sử dụng phương pháp **Agent-Based Modeling (ABM)** để mô phỏng hành vi đóng góp của các thành viên trong DAO. Mỗi thành viên được biểu diễn như một tác nhân (Agent), có quy tắc hành vi riêng và tương tác với các thành viên khác thông qua thông tin đóng góp quan sát được.

**Bước 1 — Xây dựng các nhóm tác nhân (`abm/agents.py`):**

- **Free-rider (25%):** Thành viên có xu hướng không đóng góp vào quỹ chung.
- **Cooperator (25%):** Thành viên luôn đóng góp một lượng cố định bằng 50% nguồn lực ban đầu (Endowment).
- **Conditional Cooperator (50%):** Thành viên điều chỉnh mức đóng góp dựa trên mức đóng góp trung bình quan sát được từ tối đa 5 thành viên khác. Mức sẵn sàng đóng góp được khởi tạo ngẫu nhiên trong khoảng 0,3–0,8.

**Bước 2 — Xây dựng mô hình DAO (`abm/model.py`):**

- Khởi tạo mạng lưới DAO với các quy mô thành viên khác nhau: **N = 10, 50, 100, 500**.
- Mỗi vòng mô phỏng, các tác nhân đưa ra quyết định đóng góp dựa trên loại hành vi của mình.
- Ngân quỹ chung được cập nhật theo công thức:

  \[
  G*t=(1-\delta)G*{t-1}+\sum*{i=1}^{N}c*{i,t}
  \]

  Trong đó:

  - \(G_t\): Ngân quỹ DAO tại vòng \(t\).
  - \(\delta=0,05\): Tỷ lệ hao hụt ngân quỹ mỗi vòng.
  - \(c\_{i,t}\): Khoản đóng góp của thành viên \(i\) tại vòng \(t\).

- Ngưỡng ngân quỹ tối thiểu được xác định bằng:

  \[
  G\_{\min}=0,2\times N\times e
  \]

  Với \(e=10\) là Endowment của mỗi thành viên. Nếu ngân quỹ giảm xuống dưới ngưỡng tối thiểu, DAO được ghi nhận là sụp đổ trong mô hình.

**Bước 3 — Thiết kế hai kịch bản thực nghiệm (`abm/experiments.py`):**

Để đánh giá hiệu quả của cơ chế kiểm soát Free-riding, dự án xây dựng hai kịch bản:

- **Kịch bản 1 – Baseline:** DAO hoạt động không có cơ chế kiểm toán và phạt. Thành viên đóng góp theo quy tắc hành vi ban đầu.
- **Kịch bản 2 – Penalty:** Bổ sung cơ chế kiểm toán và phạt đối với thành viên không đóng góp.

Các tham số của cơ chế Penalty:

| Tham số                      |           Giá trị |
| ---------------------------- | ----------------: |
| Năng lực kiểm toán mỗi vòng  |            5 lượt |
| Mức phạt                     |        100 đơn vị |
| Xác suất kiểm toán           | \(p=\min(1,5/N)\) |
| Chi phí đóng góp để tuân thủ |          5 đơn vị |

Tác nhân Free-rider so sánh mức phạt kỳ vọng với chi phí đóng góp. Nếu mức phạt kỳ vọng lớn hơn hoặc bằng chi phí đóng góp, tác nhân lựa chọn tuân thủ bằng cách đóng góp. Nếu thấp hơn, tác nhân tiếp tục không đóng góp và có thể bị kiểm toán.

_Lưu ý: Đây là quy tắc hành vi giả định được sử dụng trong mô hình mô phỏng nhằm nghiên cứu tác động của năng lực giám sát. Cơ chế này chưa phải mô hình đầy đủ của slashing hoặc kiểm toán trên blockchain._

**Bước 4 — Chạy thực nghiệm và lưu kết quả:**

Cấu hình thực nghiệm:

| Tham số                           |          Giá trị |
| --------------------------------- | ---------------: |
| Quy mô DAO                        | 10, 50, 100, 500 |
| Số vòng mô phỏng                  |              100 |
| Số lần lặp mỗi kịch bản và quy mô |               20 |
| Số kịch bản                       |                2 |
| Tổng số lần chạy                  |              160 |

Chạy mô phỏng bằng lệnh:

```powershell
.\.venv\Scripts\python.exe -m abm.experiments
```

- **Hoạt động:** Thực hiện mô phỏng với 4 quy mô mạng lưới, 2 kịch bản Baseline và Penalty, mỗi tổ hợp được lặp lại 20 lần để giảm ảnh hưởng của yếu tố ngẫu nhiên.
- **Đầu ra:** Lưu dữ liệu từng lần chạy, lịch sử mô phỏng theo vòng và bảng tổng hợp vào thư mục `results/data/`.

**Bước 5 — Phân tích và trực quan hóa kết quả (`abm/analysis.py`):**

Chạy lệnh:

```powershell
.\.venv\Scripts\python.exe -m abm.analysis
```

Các chỉ tiêu được phân tích:

- Average Contribution: Mức đóng góp trung bình của thành viên.
- Free-rider Type Rate: Tỷ lệ thành viên được phân loại là Free-rider từ đầu mô phỏng.
- Zero Contribution Rate: Tỷ lệ thành viên không đóng góp trong thực tế ở mỗi vòng.
- Collapse Probability: Xác suất ngân quỹ DAO sụp đổ.
- Final Treasury: Giá trị ngân quỹ còn lại khi kết thúc mô phỏng.

- **Đầu ra:** Các biểu đồ và bảng thống kê được lưu vào thư mục `results/`.

---

#### Giai đoạn 2: Xây dựng và triển khai Smart Contract quản lý hàng hóa công trong DAO (On-chain / Solidity)

Để minh họa việc quản lý đóng góp và ngân quỹ trên blockchain, dự án xây dựng hợp đồng thông minh `contracts/PublicGoodsDAO.sol` bằng Solidity và sử dụng **Hardhat** để biên dịch, triển khai, kiểm thử trên mạng blockchain cục bộ.

**Bước 1 — Biên dịch Smart Contract:**

Mở terminal tại thư mục chứa cấu hình Hardhat và chạy:

```powershell
npx hardhat compile
```

- **Hoạt động:** Biên dịch hợp đồng `PublicGoodsDAO.sol`, kiểm tra cú pháp và tạo các tệp artifact phục vụ triển khai.

**Bước 2 — Khởi chạy blockchain cục bộ:**

```powershell
npx hardhat node
```

- **Hoạt động:** Khởi chạy mạng Ethereum cục bộ tại `http://127.0.0.1:8545`, cung cấp các tài khoản thử nghiệm và ETH giả lập để thực hiện giao dịch.

**Bước 3 — Triển khai Smart Contract (`scripts/deploy.js`):**

Mở terminal thứ hai và chạy:

```powershell
npx hardhat run scripts/deploy.js --network localhost
```

- **Hoạt động:** Triển khai hợp đồng `PublicGoodsDAO.sol` lên mạng Hardhat cục bộ và trả về địa chỉ Smart Contract sau khi triển khai thành công.

**Bước 4 — Trình diễn hoạt động của DAO (`scripts/demo.js`):**

```powershell
npx hardhat run scripts/demo.js --network localhost
```

Kịch bản demo thực hiện các thao tác:

1. Đăng ký các thành viên tham gia DAO.
2. Ghi nhận khoản đóng góp của từng thành viên.
3. Cập nhật tổng số tiền trong ngân quỹ chung.
4. Kết thúc kỳ đóng góp.
5. Kiểm tra trạng thái đóng góp và xác định thành viên không đóng góp trong kỳ.

Ví dụ demo với ba thành viên:

| Thành viên | Khoản đóng góp |
| ---------- | -------------: |
| Alice      |          1 ETH |
| Bob        |        0,5 ETH |
| Carol      |          0 ETH |

Tổng ngân quỹ sau khi đóng góp là **1,5 ETH**. Carol được xác định là thành viên không đóng góp trong kỳ theo quy tắc của Smart Contract.

**Bước 5 — Kiểm tra kết quả:**

- Kiểm tra địa chỉ hợp đồng sau khi triển khai.
- Kiểm tra trạng thái đăng ký thành viên.
- Kiểm tra số dư ngân quỹ sau các giao dịch.
- Kiểm tra trạng thái đóng góp sau khi kết thúc kỳ.

_Phạm vi triển khai: Smart Contract là sản phẩm demo quản lý thành viên, đóng góp và ngân quỹ. Hợp đồng chưa tích hợp trực tiếp mô hình ABM, cơ chế kiểm toán và phạt trong thực nghiệm Python._

---

#### Giai đoạn 3: Trực quan hóa kết quả với Streamlit Dashboard

Dự án xây dựng giao diện Web Dashboard bằng **Streamlit** để trình bày dữ liệu mô phỏng, so sánh các kịch bản và hỗ trợ phân tích kết quả nghiên cứu.

**Bước 1 — Cài đặt thư viện:**

```powershell
.\.venv\Scripts\python.exe -m pip install numpy pandas matplotlib streamlit
```

**Bước 2 — Khởi chạy Dashboard:**

```powershell
.\.venv\Scripts\python.exe -m streamlit run dashboard/app.py
```

Mở trình duyệt tại địa chỉ:

```text
http://localhost:8501
```

**Bước 3 — Khai thác Dashboard:**

Dashboard hỗ trợ trực quan hóa các kết quả thực nghiệm của đề tài:

- **Phân tích quy mô DAO:** Theo dõi sự thay đổi của mức đóng góp trung bình khi số lượng thành viên tăng từ 10 lên 500.
- **So sánh Free-riding:** Quan sát tỷ lệ không đóng góp trong hai kịch bản Baseline và Penalty.
- **Đánh giá khả năng duy trì quỹ:** Theo dõi xác suất sụp đổ và giá trị ngân quỹ cuối kỳ.
- **So sánh cơ chế kiểm soát:** Quan sát mức độ thay đổi hành vi đóng góp khi bổ sung cơ chế kiểm toán và phạt.
- **Dữ liệu thực nghiệm:** Sử dụng các bảng kết quả được lưu dưới định dạng CSV để đối chiếu và phân tích.

Dashboard đóng vai trò là giao diện trực quan cho kết quả mô phỏng, không trực tiếp thực thi Smart Contract.

---

### 3. Kết quả thực nghiệm và nhận xét

Kết quả mô phỏng trung bình sau 20 lần lặp cho mỗi quy mô và kịch bản:

| Quy mô DAO | Kịch bản | Đóng góp trung bình | Tỷ lệ không đóng góp |
| ---------: | -------- | ------------------: | -------------------: |
|         10 | Baseline |              1,6492 |               26,53% |
|         10 | Penalty  |              3,4953 |                   0% |
|         50 | Baseline |              1,6362 |               27,49% |
|         50 | Penalty  |              3,4986 |                   0% |
|        100 | Baseline |              1,7712 |               25,85% |
|        100 | Penalty  |              3,5233 |                   0% |
|        500 | Baseline |              1,7603 |               24,81% |
|        500 | Penalty  |              1,7611 |               24,80% |

**Một số nhận xét:**

1. Trong kịch bản Baseline, tỷ lệ không đóng góp dao động khoảng 24,8–27,5% ở các quy mô được khảo sát. Kết quả chưa cho thấy tỷ lệ Free-riding tăng đều theo quy mô DAO.
2. Với quy mô N = 10, 50 và 100, cơ chế Penalty làm tỷ lệ không đóng góp giảm xuống 0% theo quy tắc hành vi được thiết lập trong mô hình.
3. Với N = 500, xác suất kiểm toán giảm còn 1%, khiến mức phạt kỳ vọng thấp hơn chi phí đóng góp. Vì vậy, cơ chế này không tạo ra sự thay đổi đáng kể trong tỷ lệ không đóng góp.
4. Kết quả cho thấy hiệu quả của cơ chế giám sát phụ thuộc vào mối quan hệ giữa quy mô mạng lưới và năng lực kiểm toán. Khi quy mô thành viên tăng nhưng số lượt kiểm toán không đổi, khả năng răn đe có thể suy giảm.

_Các kết quả trên phản ánh mô hình và bộ tham số đã lựa chọn, không đại diện cho mọi DAO trong thực tế._

---

### 4. Công nghệ sử dụng

| Công nghệ    | Vai trò                                          |
| ------------ | ------------------------------------------------ |
| Python       | Xây dựng mô hình mô phỏng ABM                    |
| NumPy        | Tính toán và tạo dữ liệu ngẫu nhiên              |
| Pandas       | Xử lý, tổng hợp dữ liệu thực nghiệm              |
| Matplotlib   | Xây dựng biểu đồ phân tích                       |
| Streamlit    | Phát triển giao diện Dashboard                   |
| Solidity     | Xây dựng Smart Contract                          |
| Hardhat      | Biên dịch, triển khai và chạy thử Smart Contract |
| JavaScript   | Viết script triển khai và demo hợp đồng          |
| Git & GitHub | Quản lý và lưu trữ mã nguồn                      |
