"""Voice-over (Vietnamese), v4 22/12/2026 (new r2; v3 13/12, v2 09/12: git history). `sub` is the on-screen subtitle; the TTS text is derived from it.

say(): numbers and English terms are spelled for vi-VN-NamMinhNeural through PRON and SAY_OVERRIDE.
Change a pronunciation in PRON only, then rerun make_vo.py.
"""
import re

VOICE = "vi-VN-NamMinhNeural"
RATE = "+10%"

PRON = {  # subtitle token -> how the Vietnamese voice should say it
    "TelcoAlive": "Teo-cô A-lai",  # mẫu A, chốt 09/12
    "5G": "năm-gờ",
    "4G": "bốn-gờ",
    "O-RAN": "Ô-ran",
    "Raspberry Pi": "Rát-bơ-ri Pai",
    "Hailo": "Hai-lô",
}

VO = [  # (key, subtitle)
    ("p1", "Phần lớn các trạm không hỏng, mà cạn điện. Khi điện lưới mất, trạm chỉ còn sống bằng ắc quy và máy nổ."),
    ("p2", "Các nhà mạng đã phải thỏa thuận phát sóng luân phiên bằng tay. Nhưng chưa có công cụ nào trả lời: "
           "bật trạm nào, của mạng nào, lúc nào, để nhiều người nhất còn gọi được cứu hộ?"),
    ("w1", "TelcoAlive ra đời để trả lời câu hỏi đó: một bộ điều phối trung lập cho cả ba nhà mạng, "
           "giữ sóng cho nhiều người nhất cho tới khi điện về."),
    ("w2", "Năm chức năng: bản đồ phụ thuộc, lập lịch, dữ liệu trạm, bảng điều hành, và dự phòng trước mùa bão."),
    ("s1", "Chúng tôi kiểm chứng trên bản sao số Bảo Yên, Lào Cai: địa hình và 168 nghìn dân thật, "
           "130 trạm mô phỏng của ba nhà mạng, nối nhau bằng viba."),
    ("s2", "Bão cắt điện lưới. Mỗi trạm chỉ còn ắc quy cho vài giờ."),
    ("k1", "Vấn đề một: tắt nhầm một trạm, cả bản có thể mất sóng. Bản đồ phụ thuộc tính vùng phủ từng trạm "
           "theo địa hình và dân số, chỉ ra thôn nào chỉ còn sóng nhờ một trạm, và trạm nào là mắt xích viba "
           "của cả chuỗi phía sau."),
    ("k2", "Vấn đề hai: ắc quy có hạn, không ai biết khi nào có điện. Cứ 15 phút, bộ lập lịch chọn lại trạm phát "
           "để giữ sóng cho nhiều người nhất, luân phiên giữa các mạng; thuê bao mạng khác chuyển vùng sang trạm đang phát."),
    ("k2b", "Trạm 5G tốn điện gấp 2,5 đến 3,5 lần trạm 4G. Qua giao diện mở O-RAN, TelcoAlive chỉ giữ "
            "một sóng 4G băng thấp. Ở trạm trung chuyển, nó tắt vô tuyến nhưng giữ viba cho các trạm phía sau."),
    ("k3", "Vấn đề ba: lịch chỉ đúng khi biết ắc quy thật. Lớp dữ liệu trạm đọc giám sát của nhà mạng, "
           "và gắn bộ đo giá rẻ ở 40 trạm cần nhất. "
           "Thiếu dữ liệu này, thêm tám nghìn người bị cô lập quá một ngày."),
    ("k4", "Quyết định cuối cùng thuộc về con người: kỹ sư nhà mạng duyệt từng lệnh kèm lý do; "
           "ban chỉ huy xã biết thôn nào sắp mất sóng, để đưa điện thoại vệ tinh tới đúng chỗ."),
    ("k5", "Trước mùa bão, TelcoAlive chỉ ra nên đặt đầu cuối vệ tinh ở đâu: mười đầu cuối giảm 68% số người "
           "mất kênh cứu hộ quá một ngày khi đứt viba; mười bộ ắc quy thêm chỉ giảm chưa tới 10%."),
    ("r2", "Chín tình huống thiên tai, mỗi tình huống 50 kịch bản: TelcoAlive đều hơn làm tay. "
           "Khi đứt viba, số người bị cô lập quá một ngày giảm 60%."),  # C1, results/stress/README.md
    ("e1", "Vòng tới: dữ liệu ẩn danh của nhà mạng, mạng 5G phần mềm chuẩn O-RAN, "
           "và trạm mini có ắc quy thật trên Raspberry Pi và Hailo."),
    ("e2", "TelcoAlive: giữ cho còn sóng, để mọi lời kêu cứu đều đến được."),
]

SAY_OVERRIDE = {  # numbers the voice must read in words
    "168 nghìn": "một trăm sáu mươi tám nghìn",
    "130 trạm": "một trăm ba mươi trạm",
    "15 phút": "mười lăm phút",
    "Thông tư 14": "Thông tư mười bốn",
    "2,5 đến 3,5 lần": "hai phẩy năm đến ba phẩy năm lần",
    "40 trạm": "bốn mươi trạm",
    "50 kịch bản": "năm mươi kịch bản",
    "10 đến 22%": "mười đến hai mươi hai phần trăm",
    "68%": "sáu mươi tám phần trăm",
    "60%": "sáu mươi phần trăm",
    "10%": "mười phần trăm",
}


def say(sub: str) -> str:
    s = sub
    for a, b in SAY_OVERRIDE.items():
        s = s.replace(a, b)
    for a in sorted(PRON, key=len, reverse=True):
        s = re.sub(re.escape(a), PRON[a], s)
    s = s.replace("dân-giờ", "dân giờ")
    assert not re.search(r"\d", s), f"digit left for TTS: {s}"
    return s


if __name__ == "__main__":
    for k, sub in VO:
        print(k, "|", say(sub))
