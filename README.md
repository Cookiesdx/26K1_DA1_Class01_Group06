# Xây dựng mô hình tóm tắt văn bản Tiếng việt
  Theo phương pháp trích xuất trên dữ liệu báo VnExpress

## Yêu cầu
- Python 3.13
- Máy tính có kết nối internet

## Cách dùng

- Bước 1: Tải source code dự án

    `git clone https://github.com/Cookiesdx/26K1_DA1_Class01_Group06.git`

- Bước 2: Cài đặt các gói yêu cầu
    - Linux:
      ```bash
      cd 26K1_DA1_Class01_Group06
      python3.13 -m venv venv
      source venv/bin/activate
      python3.13 -m pip install -r requirements.txt
      ```
    - Windows (CMD):
      ```bat
      cd 26K1_DA1_Class01_Group06
      python3.13 -m venv venv
      call venv/Scripts/activate
      python3.13 -m pip install -r requirements.txt
      ```

- Bước 3: Khởi chạy web app:
  
  ```bash
  streamlit run src/app.py
  ```
