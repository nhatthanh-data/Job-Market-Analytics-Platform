# Job Market Analytics Platform

## 1. Giới thiệu

**Job Market Analytics Platform** là dự án Data Engineering nhằm xây dựng hệ thống thu thập, xử lý, kiểm tra và lưu trữ dữ liệu tuyển dụng từ các website việc làm tại Việt Nam.

Dự án tập trung xây dựng quy trình ETL (Extract – Transform – Load), từ dữ liệu thô được thu thập đến dữ liệu đã chuẩn hóa và lưu trữ trong MySQL.

**Nguồn dữ liệu:**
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
- Container hóa ứng dụng bằng Docker và quản lý các dịch vụ bằng Docker Compose.
- Tự động hóa lịch chạy ETL bằng Windows Task Scheduler.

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
- Sử dụng BeautifulSoup để phân tích nội dung HTML.
- Áp dụng cơ chế retry khi request thất bại.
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
- Kiểm tra dữ liệu danh mục ngành nghề.

**4. Combine – Kết hợp dữ liệu**

- Kết hợp dữ liệu đã xử lý từ CareerViet và VietnamWorks.
- Đồng nhất cấu trúc dữ liệu giữa các nguồn.
- Tạo tập dữ liệu tổng hợp phục vụ bước Load.

**5. Load – Nạp dữ liệu**

- Sử dụng SQLAlchemy để kết nối với MySQL.
- Tự động kiểm tra và khởi tạo cấu trúc các bảng nếu chưa tồn tại.
- Nạp dữ liệu vào các bảng quan hệ.
- Xử lý thông tin nguồn tuyển dụng, tin tuyển dụng và danh mục ngành nghề.
- Sử dụng cơ chế upsert để cập nhật bản ghi đã tồn tại, hạn chế dữ liệu trùng lặp.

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
| Docker | Container hóa ứng dụng |
| Docker Compose | Quản lý và kết nối các dịch vụ |
| Windows Task Scheduler | Lập lịch chạy ETL tự động |

## 5. Cấu trúc thư mục

```text
Job-Market-Analytics-Platform/
│
├── data/
│   ├── raw/
│   │   ├── careerviet/
│   │   └── vietnamworks/
│   │
│   └── processed/
│
├── logs/
│   └── logger_config.py
│
├── src/
│   ├── extract/
│   │   ├── careerviet_scraper.py
│   │   └── vietnamworks_scraper.py
│   │
│   ├── transform/
│   │   ├── common.py
│   │   ├── transform_careerviet.py
│   │   └── transform_vietnamworks.py
│   │
│   └── load/
│       ├── db_connection.py
│       ├── combine.py
│       └── load.py
│
├── main.py
├── run_etl.bat
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── .gitignore
├── .env
└── README.md
```

*Lưu ý: `.env` chỉ tồn tại trên máy chạy dự án và không được đưa lên GitHub.*

## 6. Thiết kế cơ sở dữ liệu

Dự án sử dụng MySQL với 4 bảng chính:

| Bảng | Chức năng |
|---|---|
| `sources` | Lưu thông tin các nguồn tuyển dụng |
| `job_postings` | Lưu thông tin tin tuyển dụng |
| `categories` | Lưu danh mục ngành nghề |
| `job_posting_categories` | Liên kết tin tuyển dụng với danh mục ngành nghề |

### Mối quan hệ giữa các bảng

- `sources` và `job_postings`: quan hệ một-nhiều.
- `job_postings` và `categories`: quan hệ nhiều-nhiều thông qua `job_posting_categories`.

Cấu trúc database được khởi tạo tự động thông qua các câu lệnh `CREATE TABLE IF NOT EXISTS` trong quá trình Load.

## 7. Docker và quản lý dịch vụ

Dự án sử dụng Docker Compose để quản lý hai dịch vụ chính:

| Service | Chức năng |
|---|---|
| `etl` | Chạy chương trình thu thập, xử lý và nạp dữ liệu |
| `mysql` | Cung cấp hệ quản trị cơ sở dữ liệu MySQL |

### Cách hoạt động

- ETL chạy trong một container riêng biệt.
- MySQL chạy trong container riêng biệt.
- ETL kết nối đến MySQL thông qua tên service `mysql` và cổng nội bộ `3306`.
- Docker Compose sử dụng `depends_on` kết hợp healthcheck để đảm bảo MySQL sẵn sàng trước khi ETL bắt đầu.
- Sau khi hoàn thành pipeline, container ETL tự động kết thúc.

### Quản lý dữ liệu

Dự án sử dụng hai cơ chế lưu trữ:

**Named Volume**
- Lưu trữ dữ liệu MySQL lâu dài.
- Dữ liệu vẫn được giữ lại khi container MySQL bị dừng hoặc xóa, miễn là named volume không bị xóa.

**Bind Mount**
- Đồng bộ các thư mục `data/raw`, `data/processed` và `logs` giữa máy host và container ETL.
- Giúp dữ liệu và log có thể được truy cập trực tiếp từ máy tính cá nhân.

## 8. Tự động hóa lịch chạy với Windows Task Scheduler

Dự án sử dụng Windows Task Scheduler để tự động kích hoạt ETL pipeline theo lịch định sẵn.

### Luồng hoạt động

```text
Windows Task Scheduler
          |
          ▼
      run_etl.bat
          |
          ▼
     Docker Engine
          |
          ▼
     Docker Compose
          |
          ▼
     MySQL + ETL
          |
          ▼
    Pipeline hoàn tất
```

### Vai trò của từng thành phần

- **Windows Task Scheduler:** Kích hoạt tác vụ theo lịch đã cấu hình.
- **run_etl.bat:** Điều hướng đến thư mục dự án, kiểm tra Docker Engine, khởi động MySQL và chạy ETL container.
- **Docker Compose:** Quản lý các dịch vụ và kết nối giữa ETL với MySQL.

### Thiết lập lịch chạy

1. Mở Windows Task Scheduler bằng lệnh `taskschd.msc`.
2. Tạo một tác vụ mới với tên `Job Market ETL`.
3. Thiết lập lịch chạy theo nhu cầu.
4. Chọn hành động `Start a program`.
5. Cấu hình chương trình:

**Program/script:**
```text
C:\Windows\System32\cmd.exe
```

**Add arguments:**
```text
/c "D:\Data_Engineer\project_v2\run_etl.bat"
```

**Start in:**
```text
D:\Data_Engineer\project_v2
```

*Lưu ý: Đường dẫn trên là ví dụ theo môi trường phát triển hiện tại, cần điều chỉnh nếu clone dự án sang vị trí khác. Docker Desktop phải được khởi động và Docker Engine sẵn sàng trước khi tác vụ thực thi.*

## 9. Cài đặt và chạy dự án

### Yêu cầu

- Git
- Windows
- Docker Desktop
- Docker Compose

### Bước 1: Clone repository

```bash
git clone <REPOSITORY_URL>
cd Job-Market-Analytics-Platform
```

### Bước 2: Cấu hình môi trường

Tạo file `.env` tại thư mục gốc và khai báo các biến môi trường theo cấu hình trong `src/load/db_connection.py` và `docker-compose.yml`.

Ví dụ cấu hình Docker:

```env
DB_HOST=mysql
DB_PORT=3306
DB_NAME=job_market_db
DB_USER=root
DB_PASSWORD=your_password
```

Thay `your_password` bằng mật khẩu của bạn.

**Lưu ý:** Không chia sẻ hoặc commit file `.env` lên GitHub.

### Bước 3: Build Docker image

```bash
docker compose build etl
```

### Bước 4: Khởi động MySQL

```bash
docker compose up -d mysql
```

Đợi MySQL hoàn tất quá trình khởi tạo và chuyển sang trạng thái healthy.

### Bước 5: Chạy ETL pipeline

```bash
docker compose up etl
```

Pipeline sẽ tự động thực hiện các giai đoạn Extract, Transform, Validation, Combine và Load.

### Bước 6: Kiểm tra trạng thái container

```bash
docker compose ps
```

Xem log của ETL:

```bash
docker compose logs etl
```

Sau khi hoàn tất, ETL container sẽ kết thúc với exit code `0` nếu chương trình chạy thành công.

### Bước 7: Dừng các dịch vụ

```bash
docker compose down
```

Lệnh trên dừng và xóa các container, network do Compose tạo ra nhưng vẫn giữ named volume của MySQL.

**Lưu ý:** Không sử dụng `docker compose down -v` nếu muốn giữ lại dữ liệu database.

### Bước 8: Chạy tự động

Sau khi thiết lập Windows Task Scheduler, hệ thống sẽ tự động kích hoạt file `run_etl.bat` theo lịch đã cấu hình mà không cần thực hiện thủ công từng lệnh Docker Compose.

## 10. Quản lý dữ liệu và Git

Các file dữ liệu phát sinh trong quá trình chạy pipeline không được đưa lên GitHub:

- `data/raw/`: chứa dữ liệu thô JSON và JSONL.
- `data/processed/`: chứa dữ liệu đã xử lý dạng CSV.
- `.env`: chứa thông tin cấu hình và thông tin kết nối database.
- `logs/`: chứa các file log phát sinh trong quá trình chạy.

Các thư mục dữ liệu cần thiết được giữ lại trong repository thông qua file `.gitkeep`.

## 11. Hướng phát triển

Một số định hướng phát triển tiếp theo:

- Mở rộng thêm nguồn dữ liệu tuyển dụng.
- Bổ sung cơ chế theo dõi lịch sử chạy và thời điểm ingestion.
- Cải thiện khả năng kiểm tra và giám sát chất lượng dữ liệu.
- Triển khai hệ thống lưu trữ dữ liệu trên Cloud.
- Xây dựng dashboard phân tích xu hướng thị trường việc làm.

## 12. Tác giả

**Project:** Job Market Analytics Platform  
**Author:** Nhật Thành  
**GitHub:** https://github.com/nhatthanh-data

---

*Dự án được xây dựng với mục đích học tập và thực hành Data Engineering. Dữ liệu được thu thập từ các nguồn tuyển dụng công khai và cần tuân thủ điều khoản sử dụng của từng website.*