"""Nội dung thuyết minh WIC-02 (vòng 1). Nguồn số liệu: docs/research-2026-12-07.md, results/round1/.

[ĐỘI ĐIỀN] = phần đội phải điền trước khi nộp.
"""

COVER = [
    "[ĐỘI ĐIỀN tên đội]",
    "[ĐỘI ĐIỀN trường]",
    "TelcoAlive: điều phối phát sóng luân phiên liên nhà mạng nhằm duy trì liên lạc cho vùng thiên tai khi mất điện lưới",
    "Đỗ Minh Hiển (trưởng nhóm, AI biên và mạng vô tuyến); [ĐỘI ĐIỀN các thành viên khác, vai trò]",
    "Nông thôn thông minh và hòa nhập số (cảnh báo sớm, ứng phó thiên tai, cứu hộ cứu nạn)",
    "phát sóng luân phiên; roaming khẩn cấp; tiết kiệm năng lượng 5G NR; AI biên; liên lạc thiên tai",
    "Khi thiên tai làm mất điện lưới, TelcoAlive lập lịch phát sóng luân phiên giữa các nhà mạng để duy trì liên "
    "lạc cho nhiều người nhất trong thời gian dài nhất và giảm số người bị cô lập kéo dài.",
]

DATA_LINE = ("**Loại dữ liệu:** dữ liệu công khai (WorldPop 2020, Copernicus DEM GLO-30, OpenCelliD, báo chí, văn bản "
             "pháp luật) và dữ liệu **tổng hợp** (vị trí trạm vùng núi, công suất trạm, dung lượng ắc quy). Hồ sơ không "
             "sử dụng dữ liệu người dùng hay dữ liệu vận hành của nhà mạng.")

FIGURE_CAPTION = ("Hình 1. Tỷ lệ dân còn liên lạc theo thời gian sau khi mất điện lưới "
                  "(một kịch bản điển hình, khu vực huyện Bảo Yên cũ, trạm tổng hợp).")

SECTIONS = {
    2: [
        ("p", "**Mất điện lưới là nguyên nhân chính gây mất liên lạc.** Bão Yagi (9/2024) làm 6.285 trạm thu phát sóng "
              "tại 15 tỉnh ngừng hoạt động, phần lớn do mất điện lưới. Hơn 3.000 trạm chỉ được khôi phục sau khoảng "
              "2 ngày, khi máy phát di động được đưa tới. Tại Lào Cai, 395/1.221 trạm bị ảnh hưởng và 15 xã mất sóng "
              "của cả 3 nhà mạng. Trong đợt lũ 10/2025 ở Thái Nguyên, nhà mạng "
              "phải dùng khoảng 50 thuyền, xuồng để tiếp tế nhiên liệu cho các trạm bị cô lập."),
        ("p", "**Cách điều phối hiện nay còn thủ công.** Trong bão Wipha (7/2025, Thanh Hóa), theo chỉ đạo của Bộ KH&CN, "
              "các nhà mạng \"thỏa thuận thống nhất để phát sóng luân phiên; các nhà mạng còn lại roaming với nhà mạng "
              "có sóng để tiết kiệm nhiên liệu\". Thông tư 14/2025/TT-BKHCN quy định roaming khi có ít nhất một mạng mất "
              "liên lạc (Điều 9.1.g) và yêu cầu mỗi xã có trạm kiên cố chịu được rủi ro thiên tai cấp 4 (Điều 11.2.b). "
              "Hội nghị phòng chống thiên tai của Bộ KH&CN (11/2026) yêu cầu \"xác định rõ xã, thôn nào còn sóng, không "
              "chỉ đếm trạm hỏng\". Hiện chưa có công cụ trả lời câu hỏi: **bật trạm nào, của nhà mạng nào, vào lúc nào "
              "để nhiều người nhất vẫn gọi được cứu hộ?**"),
        ("b", "**Người dùng:** (1) kỹ sư điều hành và ứng cứu thông tin của nhà mạng, người quyết định lịch phát sóng "
              "và điều phối nhiên liệu, máy phát; (2) ban chỉ huy phòng thủ dân sự cấp xã, cần biết thôn nào còn sóng và "
              "vào khung giờ nào; (3) người dân vùng núi, phần lớn là đồng bào dân tộc thiểu số."),
        ("b", "**Kiểm chứng người dùng:** ở vòng 1, nhu cầu được xác lập từ các chỉ đạo và văn bản công khai nêu trên. "
              "Trước bán kết, đội sẽ phỏng vấn ít nhất 2 kỹ sư ứng cứu thông tin và 1 cán bộ phòng thủ dân sự cấp xã để "
              "kiểm tra ba giả định: nhà mạng điều khiển được theo từng lớp sóng mang; chưa có công cụ tự động điều phối "
              "liên nhà mạng; chính quyền xã chấp nhận phương án phát sóng theo khung giờ."),
    ],
    3: [
        ("b", "**Luân phiên thủ công** chưa có lịch tối ưu, chưa định lượng được số người còn liên lạc và chưa gắn với "
              "kế hoạch hậu cần nhiên liệu."),
        ("b", "**Nghiên cứu quốc tế gần nhất** (Politecnico di Torino, IEEE PerCom-W 2026) cho các trạm trong cụm phủ "
              "sóng thay nhau theo mức ắc quy, kéo dài thời gian hoạt động từ 2,5 lên 5 giờ. Tuy nhiên, công trình giả "
              "định lưới đô thị dày (19 trạm cách nhau 500 m), một nhà mạng, tối ưu cho trạm yếu nhất thay vì số người "
              "phụ thuộc, coi truyền dẫn luôn hoạt động và không xét hậu cần. Các công trình về hậu cần (NTT 2024, "
              "EJOR 2024) chỉ thống kê số trạm ngừng hoạt động, không điều chỉnh cấu hình mạng vô tuyến."),
        ("b", "**Đặc thù miền núi Việt Nam:** nhiều trạm là nguồn sóng duy nhất của cả một bản, trong khi không có dữ "
              "liệu mở về vị trí trạm (OpenCelliD không có cell nào trong khu vực nghiên cứu)."),
        ("b", "**Điểm mới của TelcoAlive:** lập lịch luân phiên **liên nhà mạng** theo thời gian; điều khiển riêng "
              "**lớp 5G** và các lớp dung lượng; đo hiệu quả theo **số người ở từng thôn**; cho phép người điều hành "
              "chọn giữa hai mục tiêu \"nhiều dân-giờ nhất\" và \"ít người bị cô lập nhất\"; mô-đun AI tại trạm tính "
              "đến cả điện năng tiêu thụ của chính nó."),
    ],
    4: [
        ("p", "**Kiến trúc:** trạm (ắc quy, máy phát, camera) → mạng vô tuyến 4G/5G và truyền dẫn → mô-đun AI biên tại "
              "trạm và trung tâm điều hành của nhà mạng → ứng dụng cho kỹ sư và cho chính quyền xã."),
        ("b", "**K1. Bản đồ phụ thuộc:** tính vùng phủ theo địa hình (DEM 30 m, mô hình Hata kết hợp nhiễu xạ cạnh dao "
              "theo ITU-R P.526) cho từng trạm của từng nhà mạng, kết hợp bản đồ dân số độ phân giải 100 m để xác định "
              "thôn nào chỉ được phủ sóng bởi một trạm."),
        ("b", "**K2. Bộ lập lịch luân phiên liên nhà mạng** (chu kỳ 15 phút): chọn trạm hoạt động, chế độ năng lượng "
              "(giữ sóng mang 4G băng thấp trên mọi sector, tắt các lớp dung lượng gồm 4G băng cao và 5G) và nhà mạng "
              "chủ cho roaming. Hai mục tiêu: (a) tối đa dân-giờ có liên lạc; (b) tối thiểu số người bị cô lập, bằng "
              "cách phân bổ năng lượng theo từng trạm và ưu tiên khu vực đã mất sóng lâu. Mỗi trạm khi bật được duy trì "
              "tối thiểu 1 giờ. Vòng 2 bổ sung lộ trình tiếp tế nhiên liệu và máy phát trên mạng đường thực tế."),
        ("b", "**K3. Mô-đun AI biên tại trạm** (Raspberry Pi 5 + Hailo-8L): dùng camera ước lượng mực nước so với tủ "
              "thiết bị, kiểm tra lối tiếp cận và đọc đồng hồ nhiên liệu; dự báo thời gian trạm còn hoạt động; gửi bản "
              "tin vài trăm byte thay cho video; tự vận hành theo kế hoạch nạp sẵn khi mất kết nối với trung tâm."),
        ("b", "**K4. Bảng điều hành:** cho kỹ sư (đề xuất kèm lý do và nút phê duyệt) và cho chính quyền xã (thôn còn "
              "sóng, lịch phát sóng, trạm kiên cố để người dân đến sạc thiết bị)."),
        ("p", "**Giả định về phía nhà mạng:** đọc được trạng thái nguồn điện, ắc quy và điều khiển được từng lớp hoặc "
              "sóng mang qua hệ thống quản lý mạng hoặc giao diện O-RAN (E2, A1); roaming khẩn cấp đã có cơ sở pháp lý "
              "theo Thông tư 14/2025. Hệ thống chỉ đưa ra đề xuất; mọi thay đổi do kỹ sư phê duyệt."),
    ],
    5: [
        ("b", "**Chỉ tiêu đánh giá:** tỷ lệ dân-giờ có liên lạc trong 72 giờ (dân-giờ = số người × số giờ có sóng); số "
              "người mất liên lạc liên tục quá 24 giờ; thời gian khôi phục liên lạc cho 90% dân số; điện năng mỗi trạm "
              "theo chế độ (Wh); năng lượng mỗi lần suy luận của mô-đun AI biên (J)."),
        ("b", "**Giá trị bổ sung của 5G:** trạm 5G tiêu thụ khoảng 2,5–3,5 lần trạm 4G cùng cấu hình; một khối anten "
              "64T64R tiêu thụ tối đa khoảng 1–1,4 kW (số liệu của hãng và nhà mạng). Khi mất điện, lớp 5G làm cạn ắc "
              "quy nhanh nhất. Theo mô phỏng, luân phiên có tắt các lớp dung lượng cho dân-giờ cao hơn luân phiên bật/tắt "
              "nguyên trạm **8,9%** khi 21/130 trạm có 5G, và **18,0%** khi mọi trạm có 5G. Ở cấu hình hiện tại, phần lớn "
              "mức tăng đến từ 4G băng cao vì vùng núi còn ít trạm 5G; đóng góp của 5G sẽ tăng theo độ phủ 5G (Viettel "
              "dự kiến lắp thêm 15.000–20.000 trạm 5G trong năm 2026). Kiến trúc O-RAN cho phép một bộ điều phối "
              "trung lập, liên nhà mạng, ra lệnh đến từng lớp."),
        ("b", "**So sánh với công nghệ khác:** mạng 4G thuần chỉ cho phép bật/tắt sóng mang; Wi-Fi và NB-IoT không thay "
              "thế được vùng phủ diện rộng cho cuộc gọi; vệ tinh (Thông tư 14/2025, Điều 6.2) là lớp dự phòng cho khu "
              "vực mất hoàn toàn truyền dẫn, và TelcoAlive xác định chính xác các khu vực đó."),
        ("b", "**Giả định và phương án dự phòng:** giải pháp không đòi hỏi network slicing hay QoS bảo đảm. Tính năng "
              "tiết kiệm năng lượng 5G (NES, Release 18) **chưa** được tính vào kết quả: khi chỉ cần liên lạc khẩn cấp, "
              "tắt hẳn lớp 5G hiệu quả hơn; NES có giá trị khi 5G là lớp phủ duy nhất hoặc khi cần dung lượng, và sẽ "
              "được kiểm chứng ở vòng 2. Với trạm chưa hỗ trợ điều khiển theo lớp, hệ thống chuyển về luân phiên nguyên trạm."),
    ],
    6: [
        ("p", "**Kiểm chứng ban đầu bằng mô phỏng:** khu vực huyện Bảo Yên cũ (Lào Cai), 168.095 dân, 130 trạm tổng hợp "
              "của 3 nhà mạng, 50 kịch bản mất điện kiểu bão Yagi trong 72 giờ."),
        ("t", [["Phương án vận hành", "Dân-giờ có liên lạc (%)", "Cô lập > 24 giờ (người)"],
               ["Không phối hợp (trạm tự chạy tới cạn ắc quy)", "70,7", "41.115"],
               ["Luân phiên thủ công, tắt lớp dung lượng", "82,3", "21.012"],
               ["TelcoAlive, mục tiêu (a): nhiều dân-giờ nhất", "84,8", "10.059"],
               ["TelcoAlive, mục tiêu (b): ít người cô lập nhất", "79,5", "816"]], [4962, 2055, 2055]),
        ("fig",),
        ("b", "**Độ tin cậy:** qua 8 phép thử độ nhạy (công suất, ắc quy, mô hình truyền sóng, mật độ 5G), mục tiêu (a) "
              "**cho dân-giờ cao hơn luân phiên thủ công ở cả 8/8 phép thử** (+1,8% đến +7,0%) và ít người bị cô lập hơn "
              "ở 7/8; mục tiêu (b) **có ít người bị cô lập nhất ở cả 8/8**, đổi lại dân-giờ giảm 1,0–3,4%. Đây là kết "
              "quả mô phỏng với trạm tổng hợp, chưa phải số liệu thực địa. Mô hình và mã nguồn đã được rà soát độc lập; "
              "các lỗi phát hiện đã được sửa trước khi chốt số liệu."),
        ("b", "**Tính khả thi:** không cần thêm tần số hay trạm mới, chỉ phối hợp các cơ chế pháp luật đã cho phép. Chi "
              "phí chủ yếu là phần mềm và tích hợp. "
              "**Rủi ro:** dữ liệu trạm là bí mật kinh doanh; nhà mạng có thể chỉ cho phép chạy ở chế độ đề xuất. "
              "**Đối tác tiềm năng:** Viettel, VNPT, MobiFone, Cục Viễn thông, Sở KH&CN các tỉnh miền núi."),
    ],
    7: [
        ("b", "**0–30 ngày:** phỏng vấn kỹ sư nhà mạng và cán bộ xã (bộ câu hỏi đã soạn); thu thập dữ liệu trạm ẩn danh "
              "từ nhà mạng (hoặc phân tích độ nhạy theo mật độ trạm); bổ sung hậu cần nhiên liệu và máy phát trên mạng "
              "đường thực tế; tái dựng lũ Thái Nguyên 10/2025 và bão Wipha tại Thanh Hóa."),
        ("b", "**30–60 ngày:** dựng mạng 5G bằng phần mềm (Open5GS + srsRAN/OAI qua ZeroMQ, **không phát sóng**) với bộ "
              "điều khiển O-RAN; đo năng lượng mỗi lần suy luận của mô-đun AI biên trên Pi 5 + Hailo-8L, đối chiếu với "
              "Jetson AGX Orin."),
        ("b", "**60–90 ngày:** chế tạo trạm mô hình có ắc quy thật để trình diễn kịch bản mất điện lưới và nước dâng; "
              "kiểm chứng NES với mô hình nhu cầu. **Hỗ trợ cần có:** dữ liệu trạm ẩn danh và góp ý chuyên môn của kỹ "
              "sư ứng cứu thông tin."),
    ],
    8: [
        ("b", "**Mã nguồn và kết quả tái lập:** github.com/justasillyboy/REVWIC2026_TelcoAlive. Toàn bộ bảng kết quả "
              "được tái tạo bằng một lệnh; 81 kiểm thử tự động; kết quả và các phép thử độ nhạy nằm trong thư mục "
              "results/round1."),
        ("b", "**Video giới thiệu 2–3 phút:** [ĐỘI ĐIỀN link, quyền xem: ai có link]."),
    ],
    9: [
        ("b", "**Dữ liệu:** WorldPop 2020 (CC BY 4.0), Copernicus DEM GLO-30, OpenCelliD (CC BY-SA 4.0). Vị trí trạm "
              "vùng núi, công suất và dung lượng ắc quy là dữ liệu tổng hợp hoặc giả định, được ghi rõ trong mã nguồn. "
              "Không sử dụng dữ liệu cá nhân."),
        ("b", "**Mã nguồn mở:** numpy, pandas, rasterio, geopandas, scikit-learn, matplotlib. **Sử dụng AI:** đội dùng trợ "
              "lý AI (Claude) hỗ trợ tra cứu, lập trình và soạn thảo; đội đã kiểm tra, chạy lại và giải thích được toàn "
              "bộ kết quả."),
        ("b", "**An toàn:** mọi thay đổi do kỹ sư phê duyệt; quy tắc cứng luôn giữ lớp phủ cho cuộc gọi khẩn cấp khi "
              "trạm còn ắc quy; với mục tiêu (b), sóng được phân theo khung giờ (mỗi khung tối thiểu 1 giờ) nên lịch phát "
              "sóng phải được công bố cho chính quyền xã và người dân. **Tần số:** đội không phát sóng; thử nghiệm 5G "
              "chạy hoàn toàn bằng phần mềm qua ZeroMQ."),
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
    "lượng để giữ sóng 4G băng thấp, dùng roaming khẩn cấp theo Thông tư 14/2025; (3) mô-đun AI biên trên Raspberry Pi 5 + "
    "Hailo-8L tại trạm, ước lượng mực nước, dự báo thời gian sống của trạm; (4) bảng điều hành cho kỹ sư và cho xã. Mô "
    "phỏng 50 kịch bản kiểu Yagi tại huyện Bảo Yên cũ (Lào Cai, trạm tổng hợp): so với luân phiên bằng tay, TelcoAlive "
    "tăng dân-giờ có liên lạc từ 82,3% lên 84,8%, hoặc giảm người bị cô lập quá 24 giờ từ 21.012 xuống 816. AI chỉ đề "
    "xuất, kỹ sư duyệt."
)
