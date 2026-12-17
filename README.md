# Job Market Analytics Platform

## 1. Giới thiệu

**Job Market Analytics Platform** là dự án Data Engineering nhằm xây dựng một hệ thống thu thập, xử lý, kiểm tra và lưu trữ dữ liệu tuyển dụng từ các website việc làm tại Việt Nam.

Dự án tập trung xây dựng quy trình ETL (Extract – Transform – Load), từ dữ liệu thô thu thập được đến dữ liệu đã chuẩn hóa và lưu trữ trong MySQL.

**Các nguồn dữ liệu:**
- CareerViet
- VietnamWorks

## 2. Mục tiêu dự án

- Thu thập dữ liệu tuyển dụng tự động từ nhiều nguồn.
- Lưu trữ dữ liệu thô để phục vụ quá trình xử lý.
- Làm sạch và chuẩn hóa dữ liệu từ các nguồn khác nhau.
- Kiểm tra tính hợp lệ và chất lượng dữ liệu.
- Kết hợp dữ liệu từ nhiều nguồn thành một tập dữ liệu thống nhất.
- Thiết kế cơ sở dữ liệu quan hệ và xây dựng quy trình nạp dữ liệu vào MySQL.
- Hạn chế dữ liệu trùng lặp khi chạy pipeline nhiều lần.

## 3. Kiến trúc hệ thống

Dự án được tổ chức theo quy trình ETL gồm các giai đoạn:

```text
CareerViet ───────┐
                  │
                  ▼
             EXTRACT
                  │
VietnamWorks ─────┘
                  │
                  ▼
             Raw Data
             (JSON/JSONL)
                  │
                  ▼
             TRANSFORM
                  │
                  ▼
             VALIDATION
                  │
                  ▼
               COMBINE
                  │
                  ▼
          Processed Data (CSV)
                  │
                  ▼
                LOAD
                  │
                  ▼
              MySQL
```

### Các giai đoạn xử lý

**1. Extract – Thu thập dữ liệu**

- Thu thập dữ liệu tuyển dụng từ CareerViet và VietnamWorks.
- Sử dụng Requests và Playwright để tương tác với các nguồn dữ liệu.
- Lưu dữ liệu thô dưới định dạng JSON và JSONL.

**2. Transform – Xử lý dữ liệu**

- Làm sạch dữ liệu văn bản.
- Chuẩn hóa tên cột và cấu trúc dữ liệu.
- Xử lý dữ liệu thiếu.
- Chuẩn hóa thông tin lương và các trường dữ liệu liên quan.
- Chuyển đổi dữ liệu từ từng nguồn về cùng một cấu trúc.

**3. Validation – Kiểm tra dữ liệu**

- Kiểm tra schema và các cột bắt buộc.
- Kiểm tra giá trị thiếu ở các trường quan trọng.
- Kiểm tra dữ liệu trùng lặp.
- Kiểm tra tính hợp lệ của khoảng lương.
- Đảm bảo dữ liệu đáp ứng các điều kiện trước khi kết hợp.

**4. Combine – Kết hợp dữ liệu**

- Kết hợp dữ liệu đã xử lý từ CareerViet và VietnamWorks.
- Đồng nhất cấu trúc dữ liệu giữa các nguồn.
- Tạo tập dữ liệu tổng hợp phục vụ bước Load.

**5. Load – Nạp dữ liệu**

- Sử dụng SQLAlchemy để kết nối với MySQL.
- Nạp dữ liệu vào các bảng quan hệ.
- Xử lý thông tin nguồn tuyển dụng, tin tuyển dụng và danh mục ngành nghề.
- Sử dụng cơ chế cập nhật khi dữ liệu đã tồn tại để hạn chế bản ghi trùng lặp.

## 4. Công nghệ sử dụng

| Công nghệ | Mục đích |
|---|---|
| Python | Ngôn ngữ lập trình chính |
| Requests | Gửi HTTP requests |
| Playwright | Tự động hóa trình duyệt |
| BeautifulSoup | Phân tích HTML |
| Pandas | Xử lý và biến đổi dữ liệu |
| SQLAlchemy | Kết nối và thao tác với cơ sở dữ liệu |
| MySQL | Lưu trữ dữ liệu |
| Tenacity | Retry khi request thất bại |
| Python-dotenv | Quản lý biến môi trường |
| Unidecode | Hỗ trợ chuẩn hóa chuỗi ký tự |

## 5. Cấu trúc thư mục

```text
Job-Market-Analytics-Platform/
│
├── data/
│   ├── raw/
│   │   └── .gitkeep
│   │
│   └── processed/
│       └── .gitkeep
│
├── logs/
│   └── logger_config.py
│
├── src/
│   ├── extract/
│   │   └── careerviet_scraper.py
|   |   └── vietnamworks_scraper.py
|   |
│   ├── transform/
│   │   └── common.py
|   |   └── transform_careerviet.py
|   |   └── transform_vietnamworks.py
│   │
│   └── load/
│       └── db_connection.py
│       └── combine.py
|       └── load.py
|
├── main.py
├── requirements.txt
├── .gitignore
└── README.md
```

*Lưu ý: Cấu trúc trên mô tả các thành phần chính; có thể điều chỉnh theo cấu trúc thực tế của repository.*

## 6. Cơ sở dữ liệu

Dự án sử dụng MySQL với 4 bảng chính:

| Bảng | Chức năng |
|---|---|
| `sources` | Lưu thông tin các nguồn tuyển dụng |
| `job_postings` | Lưu thông tin tin tuyển dụng |
| `categories` | Lưu danh mục ngành nghề |
| `job_posting_categories` | Liên kết tin tuyển dụng với danh mục ngành nghề |

Mối quan hệ giữa các bảng:

- `sources` và `job_postings`: quan hệ một-nhiều.
- `job_postings` và `categories`: quan hệ nhiều-nhiều thông qua `job_posting_categories`.

## 7. Cài đặt và chạy dự án

### Yêu cầu

- Python
- MySQL Server
- Git

### Bước 1: Clone repository

```bash
git clone <REPOSITORY_URL>
cd Job-Market-Analytics-Platform
```

### Bước 2: Tạo môi trường ảo

```bash
python -m venv venv
```

Kích hoạt môi trường ảo trên Windows:

```bash
venv\Scripts\activate
```

### Bước 3: Cài đặt thư viện

```bash
pip install -r requirements.txt
```

Cài đặt trình duyệt Chromium cho Playwright:

```bash
playwright install chromium
```

### Bước 4: Cấu hình môi trường

Tạo file `.env` tại thư mục gốc và khai báo thông tin kết nối MySQL theo các biến môi trường mà `src/load/db_connection.py` sử dụng.

Không chia sẻ hoặc commit file `.env` lên GitHub.

### Bước 5: Tạo cơ sở dữ liệu

Tạo database `job_market_db` trong MySQL và thiết lập các bảng cần thiết theo cấu trúc database của dự án.

### Bước 6: Chạy pipeline

```bash
python main.py
```

Pipeline sẽ thực hiện lần lượt các giai đoạn thu thập, xử lý, kiểm tra, kết hợp và nạp dữ liệu.

## 8. Quản lý dữ liệu

Các file dữ liệu phát sinh trong quá trình chạy pipeline không được đưa lên GitHub:

- `data/raw/`: chứa dữ liệu thô JSON và JSONL.
- `data/processed/`: chứa dữ liệu đã xử lý dạng CSV.

Các thư mục này được giữ lại trong repository thông qua file `.gitkeep`.

## 9. Hướng phát triển

Một số định hướng phát triển tiếp theo:

- Tự động lập lịch chạy pipeline với Apache Airflow.
- Container hóa ứng dụng bằng Docker.
- Mở rộng thêm nguồn dữ liệu tuyển dụng.
- Bổ sung cơ chế theo dõi lịch sử chạy và thời điểm ingestion.
- Triển khai hệ thống lưu trữ dữ liệu trên Cloud.
- Xây dựng dashboard phân tích xu hướng thị trường việc làm.

## 10. Tác giả

**Project:** Job Market Analytics Platform  
**Author:** Nhật Thành 
**GitHub:** https://github.com/nhatthanh-data

---

*Dự án được xây dựng với mục đích học tập và thực hành Data Engineering. Dữ liệu được thu thập từ các nguồn tuyển dụng công khai và cần tuân thủ điều khoản sử dụng của từng website.*