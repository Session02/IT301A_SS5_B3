# Phân tích: J&T Waybill Check CLI

Mã vận đơn gồm `JT` + 10 chữ số; chữ số cuối là chữ số kiểm tra theo thuật toán Luhn. Đơn đã nhận là list con `[mã vận đơn, người nhận]`.

## 1. Input / Output của từng chức năng

| Chức năng | Input | Output trường hợp thường | Các bẫy |
|---|---|---|---|
| 1.1 Kiểm tra một mã | mã gõ tay | `Mã JT8402193752 hợp lệ.` | Gõ không chuẩn (`jt 8402-1937-52`) vẫn được chuẩn hóa thành `JT8402193752`. Sai dạng (thiếu, thừa chữ số, không bắt đầu bằng `JT`, có chữ cái trong phần số): `Lỗi: Mã vận đơn phải gồm JT và 10 chữ số`. Đúng dạng, sai chữ số cuối: `Mã JT8402193753 sai chữ số kiểm tra.` |
| 1.2 Tính chữ số kiểm tra | 9 chữ số đầu | `Mã đầy đủ: JT2604559019` | Không đủ 9 chữ số: `Lỗi: Cần đúng 9 chữ số`. Menu phụ sai: `Lựa chọn không hợp lệ.` |
| 2. Nhận đơn | mã, người nhận | `Đã nhận đơn <mã> cho <tên>.` (tên được bỏ dấu cách thừa); đơn thêm vào cuối bảng | Sai dạng: `Lỗi: Mã vận đơn phải gồm JT và 10 chữ số`. Sai chữ số cuối: `Lỗi: Mã vận đơn sai chữ số kiểm tra`. Thiếu tên người nhận: `Lỗi: Thiếu tên người nhận`. Nhận trùng: `Lỗi: Mã vận đơn đã được nhận`. Mọi lỗi đều không đổi bảng |
| 3. Kiểm tra lô mã | các mã cách nhau bởi dấu phẩy | `Hợp lệ <a>/<n> mã.` rồi `Mã sai: ...` (giữ thứ tự, in dạng đã chuẩn hóa) | Lô không có mã sai: không in dòng `Mã sai`. Lô rỗng hoặc chỉ có dấu phẩy: `Hợp lệ 0/0 mã.`. Mục trống giữa hai dấu phẩy được bỏ qua, không tính vào n |
| 4. Xem đơn đã nhận | không có | `1. JT8402193752 \| Nguyễn Văn An` ... | Bảng rỗng: `Chưa có đơn nào.` |
| 5. Thoát | không có | `Tạm biệt!` | Menu chính sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

Thứ tự kiểm tra khi nhận đơn: đúng dạng, rồi đúng chữ số kiểm tra, rồi có tên người nhận, rồi chưa nhận.

## 2. Luồng chương trình

```
parcels = make_parcels()
lặp mãi:
    in menu chính, nhập lựa chọn
    5: in lời tạm biệt, dừng
    1: hỏi 1 hoặc 2
       1: code, status = check_waybill(mã nhập)    # chuẩn hóa rồi kiểm tra
          status "format": báo sai dạng; "check": báo sai chữ số kiểm tra; "ok": báo hợp lệ
       2: digits = clean(nhập); nếu không đủ 9 chữ số thì báo lỗi
          ngược lại in "Mã đầy đủ: JT" + digits + check_digit(digits)
       khác: "Lựa chọn không hợp lệ."
    2: nhập mã, nhập người nhận -> in thông báo của receive(parcels, mã, người nhận)
    3: tách chuỗi theo dấu phẩy, bỏ mục trống
       bad = invalid_codes(các mã)
       in "Hợp lệ <n - len(bad)>/<n> mã."; nếu bad khác rỗng thì in "Mã sai: ..."
    4: in danh sách đơn đã nhận
    khác: thông báo menu chính sai
```

Mọi lỗi nhập đều in thông báo rồi quay lại menu chính. Nếu chuỗi hoặc lô nhập vào dài đến mức đệ quy quá sâu thì bắt `RecursionError` và in `Lỗi: Dữ liệu nhập quá dài`, chương trình không dừng (mình đã thử chuỗi 5.000 ký tự và lô 3.000 mã).

## 3. Thuật toán Luhn

Đi từ chữ số cuối sang trái, gấp đôi các chữ số ở vị trí thứ 2, 4, 6... (gấp đôi ra số lớn hơn 9 thì trừ 9), cộng tất cả lại; mã đúng khi tổng chia hết cho 10.

Tính chữ số kiểm tra cho 9 chữ số đầu: chữ số kiểm tra (vị trí 1) không gấp đôi, nên chữ số cuối của 9 chữ số đầu (vị trí 2) bị gấp đôi. Gọi `total = luhn_sum(9 chữ số đầu, True)`, chữ số kiểm tra là `(10 - total % 10) % 10`. Kiểm tra với `260455901`: gấp đôi 1, 9, 5, 0, 2 thành 2, 9, 1, 0, 4; cộng với 0, 5, 4, 6 được 31; chữ số kiểm tra (10 - 1) % 10 = **9**, ra `JT2604559019` khớp màn hình mẫu.

## 4. Ba hàm đệ quy

### `clean(text)`: bỏ khoảng trắng, gạch ngang, đổi chữ hoa (không dùng `replace`)

- **Trường hợp cơ sở:** `text == ""` thì trả về `""` (đúng bẫy 3).
- **Bước đệ quy:** `rest = clean(text[1:])`. Nếu ký tự đầu là khoảng trắng hoặc `-` thì trả về `rest`, ngược lại trả về `text[0].upper() + rest`.
- **Vì sao dừng:** mỗi lần gọi chuỗi ngắn đi đúng 1 ký tự, nên sau n lần chuỗi thành rỗng.

### `luhn_sum(digits, double)`: tổng Luhn

Tham số `double` cho biết chữ số **cuối** của `digits` có bị gấp đôi không. Hàm xử lý từ phải sang trái, đúng thứ tự của thuật toán.

- **Trường hợp cơ sở:** `digits == ""` thì tổng bằng 0.
- **Bước đệ quy:** lấy chữ số cuối, gấp đôi nếu `double` (lớn hơn 9 thì trừ 9), rồi cộng với `luhn_sum(digits[:-1], not double)`. Chữ số bên trái có trạng thái gấp đôi ngược lại.
- **Vì sao dừng:** mỗi lần bỏ đi một chữ số cuối.

### `invalid_codes(codes)`: lọc mã sai trong lô

- **Trường hợp cơ sở:** lô rỗng thì trả về `[]`.
- **Bước đệ quy:** `rest = invalid_codes(codes[1:])`. Nếu mã đầu sai (sai dạng hoặc sai chữ số kiểm tra) thì trả về `[mã đầu] + rest`, ngược lại trả về `rest`. Ghép mã đầu lên trước giữ đúng thứ tự trong lô.
- **Vì sao dừng:** mỗi lần gọi lô ngắn đi 1 mã.

### Chạy tay `luhn_sum("8402193752", False)`

Đi từ phải sang trái (mỗi tầng bỏ một chữ số cuối):

| Tầng | Chuỗi còn lại | `double` | Chữ số cuối | Giá trị cộng |
|---|---|---|---|---|
| 1 | 8402193752 | False | 2 | 2 |
| 2 | 840219375 | True | 5 | 5 × 2 = 10, trừ 9 được **1** |
| 3 | 84021937 | False | 7 | 7 |
| 4 | 8402193 | True | 3 | 3 × 2 = **6** |
| 5 | 840219 | False | 9 | 9 |
| 6 | 84021 | True | 1 | 1 × 2 = **2** |
| 7 | 8402 | False | 2 | 2 |
| 8 | 840 | True | 0 | 0 × 2 = **0** |
| 9 | 84 | False | 4 | 4 |
| 10 | 8 | True | 8 | 8 × 2 = 16, trừ 9 được **7** |
| 11 | (rỗng) | | | cơ sở, trả về 0 |

Khi quay lên, mỗi tầng cộng giá trị của nó với kết quả tầng dưới: tầng 10 trả về 7, tầng 9 trả về 11, tầng 8: 11, tầng 7: 13, tầng 6: 15, tầng 5: 24, tầng 4: 30, tầng 3: 37, tầng 2: 38, tầng 1: **40**. Tổng 40 chia hết cho 10, nên mã đúng.

## 5. Số ký tự phải chép khi `clean` một chuỗi n ký tự

Lời gọi thứ i nhận chuỗi còn n - i ký tự, và `text[1:]` chép n - i - 1 ký tự. Tổng:

(n - 1) + (n - 2) + ... + 1 + 0 = **n(n - 1) / 2** ký tự.

Mỗi lời gọi còn nối `first.upper() + rest` để tạo chuỗi kết quả mới, chép thêm tối đa n(n + 1) / 2 ký tự nữa. Cả hai đều có bậc n², nên **tổng chép là O(n²)**, thời gian cũng **O(n²)**; bộ nhớ ngăn xếp O(n) (n tầng đệ quy).

Số đo bằng bản có đếm ký tự (chỉ cho n ký tự không bị bỏ):

| n | Chép do `text[1:]` | Chép do nối chuỗi | Tổng |
|---|---|---|---|
| 12 | 66 | 78 | 144 |
| 50 | 1.225 | 1.275 | 2.500 |
| 100 | 4.950 | 5.050 | 10.000 |

n gấp đôi (50 lên 100) thì tổng chép tăng khoảng 4 lần, đúng với O(n²). Một mã vận đơn chỉ có khoảng 15 ký tự khi gõ tay (cỡ 200 ký tự được chép), nên không đáng lo; nhưng đệ quy trên chuỗi dài hàng nghìn ký tự vừa chậm vừa dễ chạm giới hạn `RecursionError` (khoảng 1.000 tầng), nên mình có bắt lỗi đó ở màn hình nhập.

`luhn_sum` dùng `digits[:-1]` cũng tạo chuỗi mới mỗi tầng, nên tương tự là O(n²) với n chữ số (với 10 chữ số thì 45 ký tự). `invalid_codes` dùng `codes[1:]` tạo list mới, cũng là O(n²) phần tử được chép với lô n mã.

## 6. Kiểm tra bằng thực nghiệm

`kiem_tra.py` kiểm tra thêm hai điều ngoài các thông báo:

- Với 300 mã ngẫu nhiên, mã sinh bằng `check_digit` luôn hợp lệ.
- Với mỗi mã đó, đổi sai **một chữ số bất kỳ** (10 vị trí × 9 giá trị khác) thì `check_waybill` luôn báo sai chữ số kiểm tra. Điều này khớp với đặc tính của Luhn: phát hiện mọi lỗi gõ nhầm một chữ số.
