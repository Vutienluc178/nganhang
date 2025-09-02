# 📚 Math Question Bank Manager (FastAPI + Render)

MVP để quản lý ngân hàng câu hỏi Toán:
- CRUD câu hỏi (đề, 4 chọn, đáp án, độ khó, tags, lớp, nguồn…)
- Import từ LaTeX `\begin{ex} ... \end{ex}`
- Export ra LaTeX (chọn IDs)
- Dịch VI→EN theo glossary đơn giản (soạn đề song ngữ)
- UI tĩnh `/web` (HTML+JS), API `/api/*`

## Cấu trúc
```
.
├─ app/
│  ├─ db.py            # SQLAlchemy engine (SQLite mặc định, Postgres nếu đặt DATABASE_URL)
│  ├─ models.py        # Model + Pydantic Schemas
│  ├─ utils_latex.py   # Parser/generator đơn giản
│  └─ main.py          # FastAPI routes + mount /web
├─ web/
│  └─ index.html       # Giao diện CRUD
├─ start.sh            # uvicorn đọc PORT
├─ Dockerfile.cpu      # Docker image CPU
└─ render.yaml         # Blueprint Render (đặt DATABASE_URL nếu dùng Postgres)
```

## Chạy local
```bash
pip install fastapi uvicorn[standard] sqlalchemy pydantic
bash start.sh
# mở http://localhost:8000/web
# DB mặc định: SQLite ./qbank.db
```

## Deploy Render
1. Push toàn bộ repo này lên GitHub (giữ `render.yaml` ở gốc repo)
2. Render → New → Blueprint → chọn repo
3. (Tùy chọn) Tạo Postgres on Render → copy `DATABASE_URL` vào Environment
   - Nếu không, app vẫn chạy với SQLite nhưng dữ liệu có thể mất khi container restart
4. Mở `https://<service>.onrender.com/web` để dùng

## Gợi ý mở rộng
- Đăng nhập/Phân quyền (giáo viên/khách)
- Import/Export JSON, QTI, Excel
- Kết nối Google Sheets (đồng bộ câu hỏi)
- Xuất đề theo mẫu `.tex` của trường (cover page, font, logo)
