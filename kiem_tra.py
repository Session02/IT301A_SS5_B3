"""Kiểm tra tự viết cho bài J&T Waybill Check (7 mục)."""
import inspect
import random
import subprocess
import sys

import van_don as vd

results = []


def check(name, condition):
    results.append((name, bool(condition)))
    print(("ĐẠT  " if condition else "TRƯỢT"), name)


check("1. clean: 'jt 8402-1937-52' -> JT8402193752, chuỗi rỗng -> rỗng, chỉ khoảng trắng/gạch -> rỗng",
      vd.clean("jt 8402-1937-52") == "JT8402193752" and vd.clean("") == "" and vd.clean(" - -  ") == ""
      and vd.clean("JT8402193752") == "JT8402193752")

check("2. luhn_sum: 8402193752 -> 40 (không gấp đôi chữ số cuối), '' -> 0",
      vd.luhn_sum("8402193752", False) == 40 and vd.luhn_sum("", False) == 0 and vd.luhn_sum("", True) == 0
      and vd.luhn_sum("5", True) == 1 and vd.luhn_sum("5", False) == 5)

# 3. chữ số kiểm tra: mã sinh ra luôn hợp lệ, và đổi sai MỘT chữ số bất kỳ thì bị phát hiện
random.seed(7)
generated_ok = True
detected_ok = True
for _ in range(300):
    nine = "".join(random.choice("0123456789") for _ in range(9))
    code = "JT" + nine + str(vd.check_digit(nine))
    generated_ok = generated_ok and vd.check_waybill(code)[1] == "ok"
    for position in range(2, 12):
        for wrong in "0123456789":
            if wrong != code[position]:
                broken = code[:position] + wrong + code[position + 1:]
                detected_ok = detected_ok and vd.check_waybill(broken)[1] == "check"
check("3. check_digit: 260455901 -> 9; mã sinh ra hợp lệ; sai một chữ số nào cũng bị phát hiện",
      vd.check_digit("260455901") == 9 and generated_ok and detected_ok)

check("4. check_waybill: đúng, sai dạng (thiếu, thừa, không JT, có chữ cái), sai chữ số kiểm tra",
      vd.check_waybill("jt 8402-1937-52") == ("JT8402193752", "ok")
      and vd.check_waybill("JT8402193753")[1] == "check"
      and all(vd.check_waybill(x)[1] == "format"
              for x in ("JT840219375", "JT84021937521", "XX8402193752", "JT84021A3752", "", "8402193752")))

parcels = vd.make_parcels()
# mã mới hợp lệ: JT + 9 chữ số + đúng chữ số kiểm tra
new_code = "JT555555555" + str(vd.check_digit("555555555"))
ok_new, msg_new = vd.receive(parcels, new_code, "  Nam   Anh ")
size_after = len(parcels)
valid_blank = "JT333333333" + str(vd.check_digit("333333333"))  # mã hợp lệ, chưa nhận, dùng để thử thiếu tên
errors = [vd.receive(parcels, new_code, "X")[1], vd.receive(parcels, "JT8402193753", "X")[1],
          vd.receive(parcels, "JT12", "X")[1], vd.receive(parcels, valid_blank, "  ")[1],
          vd.receive(parcels, valid_blank, None)[1]]
check("5. receive: nhận mới (tên được làm sạch); trùng, sai dạng, sai chữ số, thiếu người nhận đều báo lỗi và không đổi bảng",
      ok_new and msg_new == f"Đã nhận đơn {new_code} cho Nam Anh." and size_after == 4 and len(parcels) == 4
      and errors[0] == vd.MSG_DUPLICATE and errors[1] == vd.MSG_BAD_CHECK and errors[2] == vd.MSG_BAD_FORMAT
      and errors[3] == vd.MSG_NO_RECEIVER and errors[4] == vd.MSG_NO_RECEIVER)

batch = ["JT8402193752", "jt2604559018", "abc", "JT1234567897", "JT1234567890"]
sources = {name: inspect.getsource(getattr(vd, name)) for name in ("clean", "luhn_sum", "invalid_codes")}
loop_free = True
for name, src in sources.items():
    code_only = "\n".join(line.split("#")[0] for line in src.splitlines())
    loop_free = loop_free and "for " not in code_only and "while " not in code_only and ".replace(" not in code_only
    loop_free = loop_free and code_only.count(name + "(") >= 2  # có tự gọi lại chính nó
check("6. invalid_codes giữ thứ tự, lô rỗng/không sai -> []; clean, luhn_sum, invalid_codes đệ quy và không vòng lặp",
      vd.invalid_codes(batch) == ["JT2604559018", "ABC", "JT1234567890"]
      and vd.invalid_codes([]) == [] and vd.invalid_codes(["JT8402193752"]) == [] and loop_free)


def run_main(lines):
    return subprocess.run([sys.executable, "main.py"], input="\n".join(lines) + "\n",
                          capture_output=True, text=True, timeout=20).stdout


out = run_main(["1", "1", "jt 8402-1937-52", "1", "1", "JT8402193753", "1", "2", "260455901",
                "1", "1", "JT12", "1", "7", "2", new_code, "Nam Anh", "2", new_code, "An",
                "2", "JT8402193752", "", "3", "JT8402193752, jt2604559018 ,abc,,JT1234567897",
                "3", "JT8402193752", "3", "", "4", "9", "x", "5"])
expected = [
    "Mã JT8402193752 hợp lệ.", "Mã JT8402193753 sai chữ số kiểm tra.", "Mã đầy đủ: JT2604559019",
    "Lỗi: Mã vận đơn phải gồm JT và 10 chữ số", "Lựa chọn không hợp lệ.",
    f"Đã nhận đơn {new_code} cho Nam Anh.", "Lỗi: Mã vận đơn đã được nhận",
    "Hợp lệ 2/4 mã.", "Mã sai: JT2604559018, ABC", "Hợp lệ 1/1 mã.", "Hợp lệ 0/0 mã.",
    f"4. {new_code} | Nam Anh", "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.",
]
check("7. main.py in đúng các thông báo; lô không có mã sai thì không in dòng 'Mã sai'; không dừng vì lỗi",
      all(e in out for e in expected) and out.count("Mã sai:") == 1 and "Traceback" not in out)

passed = sum(ok for _, ok in results)
print(f"\nĐạt {passed}/{len(results)} mục")
sys.exit(0 if passed == len(results) else 1)
