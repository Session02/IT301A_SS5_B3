from van_don import (
    MSG_BAD_FORMAT, check_digit, check_waybill, clean, invalid_codes, make_parcels, receive,
)
import re

MAIN_MENU = """===== J&T EXPRESS - BƯU CỤC THỦ ĐỨC =====
1. Kiểm tra mã vận đơn
2. Nhận đơn
3. Kiểm tra lô mã của đối tác
4. Xem đơn đã nhận
5. Thoát"""
BAD_SUB = "Lựa chọn không hợp lệ."
BAD_MAIN = "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
TOO_LONG = "Lỗi: Dữ liệu nhập quá dài"


def check_one(parcels):
    print("1. Kiểm tra một mã  2. Tính chữ số kiểm tra")
    choice = input("Chọn: ").strip()
    if choice == "1":
        code, status = check_waybill(input("Mã vận đơn: "))
        if status == "format":
            print(MSG_BAD_FORMAT)
        elif status == "check":
            print(f"Mã {code} sai chữ số kiểm tra.")
        else:
            print(f"Mã {code} hợp lệ.")
    elif choice == "2":
        digits = clean(input("9 chữ số đầu: "))
        if re.fullmatch(r"[0-9]{9}", digits) is None:
            print("Lỗi: Cần đúng 9 chữ số")
        else:
            print(f"Mã đầy đủ: JT{digits}{check_digit(digits)}")
    else:
        print(BAD_SUB)


def receive_parcel(parcels):
    text = input("Mã vận đơn: ")
    receiver = input("Người nhận: ")
    print(receive(parcels, text, receiver)[1])


def check_batch(parcels):
    raw = input("Các mã cách nhau bởi dấu phẩy: ")
    tokens = [token for token in raw.split(",") if token.strip() != ""]  # bỏ mục trống (dấu phẩy thừa)
    bad = invalid_codes(tokens)
    print(f"Hợp lệ {len(tokens) - len(bad)}/{len(tokens)} mã.")
    if bad:
        print("Mã sai: " + ", ".join(bad))


def show_parcels(parcels):
    if not parcels:
        print("Chưa có đơn nào.")
        return
    for index, (code, receiver) in enumerate(parcels, start=1):
        print(f"{index}. {code} | {receiver}")


def main():
    parcels = make_parcels()
    handlers = {"1": check_one, "2": receive_parcel, "3": check_batch, "4": show_parcels}
    first = True
    while True:
        if not first:
            print()
        first = False
        print(MAIN_MENU)
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
            if choice == "5":
                print("Tạm biệt!")
                return
            if choice in handlers:
                try:
                    handlers[choice](parcels)
                except RecursionError:  # đệ quy quá sâu do chuỗi hoặc lô quá dài: báo lỗi, không dừng chương trình
                    print(TOO_LONG)
            else:
                print(BAD_MAIN)
        except EOFError:  # hết dữ liệu nhập thì thoát êm
            return


if __name__ == "__main__":
    main()
