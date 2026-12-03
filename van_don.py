"""J&T Waybill Check: các hàm nghiệp vụ (không gọi input()/print()).

Mã vận đơn gồm "JT" + 10 chữ số, chữ số cuối là chữ số kiểm tra theo thuật toán Luhn.
Đơn đã nhận là list con [mã vận đơn, người nhận].
"""
import re

MSG_BAD_FORMAT = "Lỗi: Mã vận đơn phải gồm JT và 10 chữ số"
MSG_BAD_CHECK = "Lỗi: Mã vận đơn sai chữ số kiểm tra"
MSG_NO_RECEIVER = "Lỗi: Thiếu tên người nhận"
MSG_DUPLICATE = "Lỗi: Mã vận đơn đã được nhận"


def make_parcels():
    # Bản sao 3 đơn đã nhận; mỗi lần gọi là một bảng mới
    return [
        ["JT8402193752", "Nguyễn Văn An"],
        ["JT2604559019", "Trần Thị Mai"],
        ["JT1234567897", "Lê Hoàng Phúc"],
    ]


def clean(text):
    # Chuẩn hóa mã gõ tay: bỏ khoảng trắng và gạch ngang, đổi sang chữ hoa. Đệ quy, không replace/vòng lặp.
    # Trường hợp cơ sở: chuỗi rỗng thì trả về chuỗi rỗng
    if text == "":
        return ""
    # Bước đệ quy: xử lý phần còn lại text[1:] (ngắn hơn 1 ký tự nên luôn tiến về chuỗi rỗng)
    rest = clean(text[1:])
    first = text[0]
    if first.isspace() or first == "-":
        return rest  # ký tự thừa: bỏ đi
    return first.upper() + rest  # ký tự giữ lại: viết hoa rồi ghép với phần đã chuẩn hóa


def luhn_sum(digits, double):
    # Tổng Luhn của chuỗi chữ số, xét từ phải sang trái.
    # double cho biết chữ số CUỐI của `digits` có bị gấp đôi không (chữ số cuối cùng của cả mã thì không).
    # Đệ quy, không vòng lặp.
    # Trường hợp cơ sở: hết chữ số thì tổng bằng 0
    if digits == "":
        return 0
    value = int(digits[-1])
    if double:
        value *= 2
        if value > 9:
            value -= 9  # gấp đôi ra số lớn hơn 9 thì trừ 9
    # Bước đệ quy: bỏ chữ số cuối, chữ số kế bên trái có trạng thái gấp đôi ngược lại
    return value + luhn_sum(digits[:-1], not double)


def check_digit(nine_digits):
    # Chữ số kiểm tra cho 9 chữ số đầu (chuỗi). Chữ số kiểm tra nằm cuối nên không gấp đôi,
    # còn chữ số cuối của 9 chữ số đầu đứng ngay bên trái nó nên bị gấp đôi (double=True)
    total = luhn_sum(nine_digits, True)
    return (10 - total % 10) % 10


def has_valid_format(code):
    # Đúng dạng JT + 10 chữ số (mã đã chuẩn hóa)
    return re.fullmatch(r"JT[0-9]{10}", code) is not None


def has_valid_check_digit(code):
    # Chữ số kiểm tra đúng: tổng Luhn của 10 chữ số chia hết cho 10 (giả định mã đúng dạng)
    return luhn_sum(code[2:], False) % 10 == 0


def check_waybill(text):
    # Kiểm tra một mã gõ tay. Trả về (mã đã chuẩn hóa, trạng thái):
    # "ok", "format" (sai dạng) hoặc "check" (đúng dạng nhưng sai chữ số kiểm tra)
    code = clean(text)
    if not has_valid_format(code):
        return code, "format"
    if not has_valid_check_digit(code):
        return code, "check"
    return code, "ok"


def receive(parcels, text, receiver):
    # Nhận đơn: mã phải đúng dạng, đúng chữ số kiểm tra, chưa nhận; phải có tên người nhận.
    # Trả về (đã nhận?, thông báo). Lỗi thì không đổi parcels
    code, status = check_waybill(text)
    if status == "format":
        return False, MSG_BAD_FORMAT
    if status == "check":
        return False, MSG_BAD_CHECK
    name = " ".join((receiver or "").split())
    if name == "":
        return False, MSG_NO_RECEIVER
    if find_parcel(parcels, code) is not None:
        return False, MSG_DUPLICATE
    parcels.append([code, name])
    return True, f"Đã nhận đơn {code} cho {name}."


def find_parcel(parcels, code):
    # Tìm đơn đã nhận theo mã; không có thì trả về None
    for parcel in parcels:
        if parcel[0] == code:
            return parcel
    return None


def invalid_codes(codes):
    # Lọc mã sai trong lô (sai dạng hoặc sai chữ số kiểm tra), giữ thứ tự, trả về các mã đã chuẩn hóa.
    # Đệ quy, không vòng lặp.
    # Trường hợp cơ sở: lô rỗng thì không có mã sai
    if not codes:
        return []
    # Bước đệ quy: xét phần còn lại codes[1:], rồi ghép mã đầu (nếu sai) lên trước để giữ thứ tự
    rest = invalid_codes(codes[1:])
    code, status = check_waybill(codes[0])
    if status != "ok":
        return [code] + rest
    return rest
