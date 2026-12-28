# Wallpaper Selector · Lập danh sách ảnh

Ứng dụng dùng Python cho thư mục dưới 256 mục và có thể dùng Rust từ 256 mục trở lên. Nếu chưa biên dịch Rust, gặp tên tệp không phải UTF-8 hoặc tiến trình gặp lỗi, ứng dụng tự dùng Python. Đặt `WALLPAPER_RUST=0` trước khi chạy để chỉ dùng Python.

Trong thư mục gốc dự án trên Ubuntu, với Rust 1.93.1 và Python có GTK4, chạy các lệnh sau để biên dịch và kiểm tra kết quả với Python.

```sh
cargo build --manifest-path rust/Cargo.toml --locked --release --offline
/usr/bin/python3 -m unittest test_gallery
```

Rust chỉ lọc và sắp xếp tên ảnh. GTK4 vẫn giải mã và hiển thị ảnh. Các bài kiểm tra ép chạy Rust cần tệp thực thi được tạo ở bước build.
