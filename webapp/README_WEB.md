# CipherBreaker — bản Web

## Cách chạy

```bash
cd webapp
pip install -r requirements.txt
python3 app.py
```

Mở trình duyệt vào `http://127.0.0.1:5000`.

## Cấu trúc

```
webapp/
├── core.py, ciphers/, cryptanalysis/, utils/   ← code gốc, không sửa logic
├── app.py            ← Flask: bọc Core thành API JSON
├── templates/index.html
└── static/style.css, script.js
```

## Các API chính (app.py)

| Method | Endpoint                  | Việc gì                          |
|--------|---------------------------|-----------------------------------|
| POST   | /api/encrypt              | Mã hóa                            |
| POST   | /api/decrypt              | Giải mã                           |
| POST   | /api/break/<cipher_type>  | Thám mã (caesar/affine/vigenere/playfair/monoalphabetic/all) |
| POST   | /api/analyze              | Phân tích tần suất, IC, ngôn ngữ  |
| GET    | /api/stats                | Thống kê hoạt động của Core       |

## Ghi chú

Các file `ciphers/__init__.py`, `cryptanalysis/__init__.py`, `utils/__init__.py`
gốc dùng `from caesar import ...` (import tuyệt đối), chỉ chạy được nếu chạy
`main.py` theo đúng cách đặc thù của CLI cũ. Mình đã sửa thành
`from .caesar import ...` (relative import chuẩn Python 3) để package
import đúng khi chạy qua Flask — không đổi logic mã hóa/thám mã, chỉ đổi
cách import.
