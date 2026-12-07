"""Nội dung thuyết minh WIC-02 (vòng 1). Nguồn số liệu: docs/research-2026-12-07.md, results/round1/.

[ĐỘI ĐIỀN] = phần đội phải điền trước khi nộp.
"""

COVER = [
    "[ĐỘI ĐIỀN tên đội]",
    "[ĐỘI ĐIỀN trường]",
    "TelcoAlive: điều phối phát sóng luân phiên liên nhà mạng, giữ liên lạc cho vùng thiên tai khi mất điện lưới",
    "Đỗ Minh Hiển (trưởng nhóm, AI biên và mạng vô tuyến); [ĐỘI ĐIỀN các thành viên khác, vai trò]",
    "Nông thôn thông minh và hòa nhập số (cảnh báo sớm, ứng phó thiên tai, cứu hộ cứu nạn)",
    "phát sóng luân phiên; roaming khẩn cấp; tiết kiệm năng lượng 5G NR; AI biên; liên lạc thiên tai",
    "Khi bão lũ cắt điện, TelcoAlive lập lịch phát sóng luân phiên liên nhà mạng để giữ liên lạc cho nhiều "
    "người nhất, lâu nhất, và giảm số người bị cô lập kéo dài.",
]

DATA_LINE = ("**Loại dữ liệu:** công khai (WorldPop 2020, Copernicus DEM GLO-30, OpenCelliD, báo chí, văn bản pháp luật) "
             "và **tổng hợp** (vị trí trạm vùng núi, công suất trạm, ắc quy). Không dùng dữ liệu người dùng hay dữ liệu "
             "vận hành của nhà mạng. Không yêu cầu sản phẩm hoàn chỉnh.")

FIGURE_CAPTION = ("Hình 1. % dân còn liên lạc theo giờ sau khi mất điện lưới, một kịch bản điển hình (seed 26), "
                  "khu vực huyện Bảo Yên cũ; trạm tổng hợp.")

SECTIONS = {
    2: [
        ("p", "**Thiên tai cắt điện, không phải cắt trạm.** Bão Yagi (9/2024) làm 6.285 trạm thu phát sóng ở 15 tỉnh "
              "mất liên lạc, phần lớn do mất điện lưới. Hơn 3.000 trạm chỉ sống lại sau khoảng 2 ngày, khi máy phát di "
              "động tới. Tại Lào Cai, 395/1.221 trạm hư hỏng và 15 xã mất sóng của cả 3 nhà mạng, đúng lúc lực lượng "
              "cứu hộ tìm người mất tích ở Làng Nủ. Bộ TT&TT phải hoãn tắt sóng 2G một tháng (Thông tư 10/2024/TT-BTTTT). "
              "Lũ 10/2025 ở Thái Nguyên: nhà mạng dùng khoảng 50 thuyền, xuồng tiếp tế xăng dầu cho trạm bị cô lập."),
        ("p", "**Cách làm hiện nay là thủ công.** Bão Wipha (7/2025, Thanh Hóa): theo chỉ đạo của Bộ KH&CN, các nhà mạng "
              "\"thỏa thuận thống nhất để phát sóng luân phiên; các nhà mạng còn lại roaming với nhà mạng có sóng để "
              "tiết kiệm nhiên liệu\". Thông tư 14/2025/TT-BKHCN quy định roaming khi có ít nhất một mạng mất liên lạc "
              "(Điều 9.1.g) và trạm kiên cố chịu rủi ro thiên tai cấp 4 ở mỗi xã (Điều 11.2.b). Hội nghị phòng chống "
              "thiên tai của Bộ KH&CN (11/2026) yêu cầu \"xác định rõ xã, thôn nào còn sóng, không chỉ đếm trạm hỏng\". "
              "Chưa có công cụ nào trả lời: **bật trạm nào, của mạng nào, lúc nào, để nhiều người nhất còn gọi được cứu hộ?**"),
        ("b", "**Người dùng:** (1) kỹ sư điều hành, ứng cứu thông tin của nhà mạng, người quyết định lịch phát sóng và "
              "điều xăng, máy phát; (2) ban chỉ huy phòng thủ dân sự xã, cần biết thôn nào còn sóng, lúc nào; "
              "(3) người dân vùng núi, phần đông là đồng bào dân tộc thiểu số."),
        ("b", "**Kiểm chứng người dùng:** vòng 1 dựa trên chỉ đạo và văn bản công khai nêu trên. Trước bán kết, đội phỏng "
              "vấn ít nhất 2 kỹ sư ứng cứu thông tin của nhà mạng và 1 cán bộ phòng thủ dân sự xã để kiểm tra ba giả định: "
              "nhà mạng tắt được theo lớp; chưa có công cụ tự động liên nhà mạng; xã chấp nhận sóng theo khung giờ."),
    ],
    3: [
        ("b", "**Luân phiên bằng tay:** không có lịch tối ưu, không đo được bao nhiêu người còn sóng, không gắn với "
              "hậu cần nhiên liệu."),
        ("b", "**Nghiên cứu quốc tế gần nhất** (Politecnico di Torino, IEEE PerCom-W 2026) cho cụm trạm phủ thay nhau "
              "theo mức ắc quy, kéo dài thời gian sống từ 2,5 lên 5 giờ. Nhưng công trình giả định lưới đô thị dày "
              "(19 trạm cách nhau 500 m) và một nhà mạng, tối ưu trạm yếu nhất thay vì số người phụ thuộc, coi truyền "
              "dẫn luôn sống, không có hậu cần. Các công trình hậu cần (NTT 2024, EJOR 2024) chỉ đếm số trạm sập, "
              "không điều chỉnh mạng vô tuyến."),
        ("b", "**Ở miền núi Việt Nam**, nhiều trạm là nguồn sóng duy nhất của cả một bản. Không có dữ liệu mở về vị trí "
              "trạm vùng núi: OpenCelliD không có cell nào trong khu vực nghiên cứu."),
        ("b", "**Điểm mới của TelcoAlive:** lịch luân phiên **liên nhà mạng** theo thời gian; điều khiển riêng **lớp 5G**; "
              "thước đo theo **người ở từng thôn**; cho người điều hành chọn giữa \"nhiều dân-giờ nhất\" và "
              "\"ít người bị cô lập nhất\"; AI tại trạm tính cả điện năng của chính nó."),
    ],
    4: [
        ("p", "Kiến trúc: trạm (ắc quy, máy phát, camera) → mạng vô tuyến 4G/5G và truyền dẫn → biên tại trạm "
              "(\"mắt AI\") và trung tâm điều hành của nhà mạng → ứng dụng cho kỹ sư và cho xã."),
        ("b", "**K1. Bản đồ phụ thuộc.** Tính vùng phủ theo địa hình (DEM 30 m, Hata + nhiễu xạ cạnh dao ITU-R P.526) cho "
              "từng trạm của từng nhà mạng, nhân với dân số 100 m để biết thôn nào chỉ còn sống nhờ trạm nào."),
        ("b", "**K2. Bộ lập lịch luân phiên liên nhà mạng** (15 phút một lần): chọn trạm bật, chế độ năng lượng (tắt lớp 5G, "
              "giữ sóng mang 4G băng thấp trên mọi sector, tắt lớp dung lượng 4G băng cao và 5G), nhà mạng làm \"chủ\" "
              "cho roaming. Hai mục tiêu: (a) nhiều dân-giờ nhất; (b) ít người bị cô lập nhất, nhờ nhịp tiêu năng lượng "
              "theo từng trạm và ưu tiên nơi đã tối lâu. Trạm đã bật giữ ít nhất 1 giờ. "
              "Vòng 2 thêm lộ trình thuyền, xe chở xăng và máy phát trên mạng đường thật."),
        ("b", "**K3. \"Mắt AI\" tại trạm** (Raspberry Pi 5 + Hailo-8L): camera ước lượng mực nước so với tủ thiết bị, kiểm "
              "tra lối tiếp cận, đọc đồng hồ nhiên liệu; dự báo trạm còn sống bao lâu; gửi bản tin vài trăm byte thay "
              "vì video; tự chạy theo kế hoạch đã nạp sẵn khi mất kết nối trung tâm."),
        ("b", "**K4. Bảng điều hành:** cho kỹ sư (đề xuất kèm lý do, nút duyệt) và cho xã (thôn còn sóng, lịch có sóng, "
              "trạm kiên cố để dân đến sạc pin)."),
        ("p", "**Giả định về hỗ trợ của nhà mạng:** đọc được trạng thái điện, ắc quy và đặt được trạng thái lớp hoặc "
              "sóng mang qua hệ thống quản lý mạng hoặc giao diện O-RAN (E2, A1); roaming khẩn cấp đã có theo Thông tư "
              "14/2025. AI chỉ đề xuất, kỹ sư duyệt."),
    ],
    5: [
        ("b", "**Chỉ tiêu:** % dân-giờ có liên lạc trong 72 giờ; số người mất liên lạc liên tục quá 24 giờ; thời gian "
              "quay lại 90% dân có sóng; Wh mỗi trạm theo chế độ; J mỗi lần suy luận của \"mắt AI\"."),
        ("b", "**Giá trị bổ sung của 5G:** trạm 5G tiêu thụ khoảng 2,5–3,5 lần trạm 4G cùng cấu hình; một khối anten "
              "64T64R tối đa khoảng 1–1,4 kW (số liệu từ hãng và nhà mạng). Khi mất điện, lớp 5G đốt ắc quy nhanh nhất. "
              "Mô phỏng: luân phiên có tắt lớp dung lượng hơn luân phiên bật tắt nguyên trạm **8,9% dân-giờ** khi 21/130 "
              "trạm có 5G, và **18,0%** khi mọi trạm có 5G. Phần đóng góp của 5G tăng theo độ phủ 5G (Viettel dự kiến thêm 15.000–20.000 "
              "trạm 5G năm 2026). Kiến trúc O-RAN cho phép một bộ điều phối trung lập, liên nhà mạng, ra lệnh theo từng lớp."),
        ("b", "**So sánh:** mạng 4G thuần chỉ bật tắt được sóng mang; Wi-Fi, NB-IoT không thay được phủ sóng diện rộng "
              "cho cuộc gọi; vệ tinh (Thông tư 14/2025, Điều 6.2) là lớp dự phòng cho vùng truyền dẫn chết hẳn, "
              "và TelcoAlive chỉ ra chính xác các vùng đó."),
        ("b", "**Giả định và dự phòng:** không giả định slicing hay QoS bảo đảm. Tính năng tiết kiệm năng lượng 5G (NES, "
              "Release 18) **chưa** tính vào kết quả: khi chỉ cần liên lạc khẩn cấp, tắt hẳn lớp 5G tốt hơn; NES có giá "
              "trị khi 5G là lớp phủ duy nhất hoặc cần dung lượng, sẽ kiểm chứng ở vòng 2. Trạm chưa hỗ trợ điều khiển "
              "theo lớp thì rơi về luân phiên nguyên trạm."),
    ],
    6: [
        ("p", "**Kiểm chứng ban đầu** (mô phỏng): khu vực huyện Bảo Yên cũ (Lào Cai), 168.095 dân, 130 trạm tổng hợp "
              "của 3 nhà mạng, 50 kịch bản mất điện kiểu Yagi trong 72 giờ."),
        ("t", [["Cách vận hành", "% dân-giờ có liên lạc", "Người cô lập > 24 h"],
               ["Mỗi trạm tự chạy tới cạn (không phối hợp)", "70,7", "41.115"],
               ["Luân phiên bằng tay giữa nhà mạng, tắt lớp dung lượng", "82,3", "21.012"],
               ["TelcoAlive, mục tiêu (a) nhiều dân-giờ nhất", "84,8", "10.059"],
               ["TelcoAlive, mục tiêu (b) ít người cô lập nhất", "79,5", "816"]], [4535, 2268, 2268]),
        ("fig",),
        ("b", "Qua 8 phép thử độ nhạy (công suất, ắc quy, mô hình truyền sóng, mật độ 5G): mục tiêu (a) **hơn luân phiên "
              "bằng tay về dân-giờ ở 8/8** (+1,8% đến +7,0%) và có ít người cô lập hơn ở 7/8; mục tiêu (b) có **ít người "
              "cô lập nhất ở 8/8**, đổi lại giảm 1,0–3,4% dân-giờ. Đây là mô phỏng với trạm tổng hợp, chưa phải số liệu "
              "thực địa; một review độc lập đã phát hiện và chúng tôi đã sửa một lỗi mô hình điện năng trước khi chốt số."),
        ("b", "**Khả thi:** không cần thêm tần số hay trạm; chỉ phối hợp cơ chế luật đã cho phép. Chi phí chính là phần "
              "mềm và tích hợp. Cùng hệ thống dùng tiết kiệm điện ngày thường. **Rủi ro:** dữ liệu trạm là bí mật kinh "
              "doanh; nhà mạng có thể chỉ cho chạy chế độ đề xuất. **Đối tác:** Viettel, VNPT, MobiFone, Cục Viễn thông, "
              "Sở KH&CN các tỉnh miền núi."),
    ],
    7: [
        ("b", "**0–30 ngày:** phỏng vấn kỹ sư nhà mạng và cán bộ xã (bộ câu hỏi đã soạn); dữ liệu trạm ẩn danh từ nhà "
              "mạng (hoặc phân tích độ nhạy theo mật độ trạm); thêm hậu cần "
              "xăng, máy phát trên đường thật; tái dựng lũ Thái Nguyên 10/2025 và bão Wipha ở Thanh Hóa."),
        ("b", "**30–60 ngày:** mạng 5G bằng phần mềm (Open5GS + srsRAN/OAI qua ZeroMQ, **không phát sóng**) với bộ điều "
              "khiển O-RAN; đo J mỗi lần suy luận của \"mắt AI\" trên Pi 5 + Hailo-8L, đối chiếu Jetson AGX Orin."),
        ("b", "**60–90 ngày:** trạm mini có ắc quy thật để trình diễn rút điện lưới và nước dâng; kiểm chứng NES với mô "
              "hình nhu cầu. **Hỗ trợ cần:** dữ liệu trạm ẩn danh, góp ý của kỹ sư ứng cứu thông tin."),
    ],
    8: [
        ("b", "**Mã nguồn và kết quả tái lập:** github.com/justasillyboy/REVWIC2026_TelcoAlive. Một lệnh chạy lại toàn bộ "
              "bảng kết quả; 81 kiểm thử tự động; kết quả và phép thử độ nhạy trong results/round1."),
        ("b", "**Video 2–3 phút:** [ĐỘI ĐIỀN link, quyền xem: ai có link]."),
    ],
    9: [
        ("b", "**Dữ liệu:** WorldPop 2020 (CC BY 4.0), Copernicus DEM GLO-30, OpenCelliD (CC BY-SA 4.0); vị trí trạm vùng "
              "núi, công suất, ắc quy là tổng hợp hoặc giả định, ghi rõ trong repo. Không dùng dữ liệu cá nhân."),
        ("b", "**Mã nguồn mở:** numpy, pandas, rasterio, geopandas, scikit-learn, matplotlib. **Sử dụng AI:** đội dùng trợ "
              "lý AI (Claude) hỗ trợ tra cứu, lập trình và soạn thảo; đội kiểm tra, chạy lại và giải thích được toàn bộ "
              "kết quả."),
        ("b", "**An toàn:** AI chỉ đề xuất, kỹ sư duyệt; luật cứng giữ lớp phủ cho cuộc gọi khẩn cấp khi còn ắc quy; "
              "mục tiêu (b) chia sóng theo khung giờ (mỗi khung ít nhất 1 giờ) nên lịch có sóng phải công bố cho xã và dân. "
              "**Tần số:** đội không "
              "phát sóng; thử nghiệm 5G là phần mềm nối qua ZeroMQ."),
    ],
}

MEMBERS = [
    ["Đỗ Minh Hiển", "Kiến trúc; mô phỏng vùng phủ và bộ lập lịch; AI biên trên Pi 5 + Hailo-8L"],
    ["[ĐỘI ĐIỀN]", "Phỏng vấn người dùng, đánh giá tác động, hồ sơ và video"],
    ["[ĐỘI ĐIỀN]", "Dữ liệu GIS, kiểm tra mô hình"],
    ["[ĐỘI ĐIỀN]", ""],
    ["[ĐỘI ĐIỀN]", ""],
]

# WIC-01 (đơn đăng ký), mục 4: tóm tắt tối đa 200 từ.
SUMMARY_WIC01 = (
    "Bão Yagi (9/2024) làm 6.285 trạm phát sóng mất liên lạc, phần lớn vì mất điện lưới. Khi mất điện, các nhà mạng "
    "phát sóng luân phiên theo thỏa thuận thủ công; chưa công cụ nào trả lời: bật trạm nào, của mạng nào, lúc nào để "
    "nhiều người nhất còn gọi được cứu hộ. TelcoAlive là bộ điều phối liên nhà mạng gồm: (1) bản đồ phụ thuộc theo địa "
    "hình và dân số, cho biết thôn nào chỉ còn sóng nhờ trạm nào; (2) bộ lập lịch luân phiên, tắt lớp 5G và lớp dung "
    "lượng để giữ sóng 4G băng thấp, dùng roaming khẩn cấp theo Thông tư 14/2025; (3) \"mắt AI\" trên Raspberry Pi 5 + "
    "Hailo-8L tại trạm, ước lượng mực nước, dự báo thời gian sống của trạm; (4) bảng điều hành cho kỹ sư và cho xã. Mô "
    "phỏng 50 kịch bản kiểu Yagi tại huyện Bảo Yên cũ (Lào Cai, trạm tổng hợp): so với luân phiên bằng tay, TelcoAlive "
    "tăng dân-giờ có liên lạc từ 82,3% lên 84,8%, hoặc giảm người bị cô lập quá 24 giờ từ 21.012 xuống 816. AI chỉ đề "
    "xuất, kỹ sư duyệt."
)
