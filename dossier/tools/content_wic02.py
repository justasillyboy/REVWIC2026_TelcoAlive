"""Nội dung thuyết minh WIC-02 (vòng 1). Nguồn số liệu: docs/research-2026-12-07.md, results/round1/.

[ĐỘI ĐIỀN] = phần đội phải điền trước khi nộp.
"""

COVER = [
    "[ĐỘI ĐIỀN tên đội]",
    "[ĐỘI ĐIỀN trường]",
    "TelcoAlive: Nền tảng bản sao số điều phối năng lượng mạng di động 4G/5G liên nhà mạng, duy trì liên lạc khẩn cấp "
    "cho vùng núi khi thiên tai gây mất điện diện rộng",
    "Đỗ Minh Hiển (trưởng nhóm, AI biên và mạng vô tuyến); [ĐỘI ĐIỀN các thành viên khác, vai trò]",
    "Nông thôn thông minh và hòa nhập số (cảnh báo sớm, ứng phó thiên tai, cứu hộ cứu nạn)",
    "phát sóng luân phiên; roaming khẩn cấp; điều khiển theo lớp 5G/O-RAN; truyền dẫn viba; bản sao số; liên lạc thiên tai",
    "Khi thiên tai làm mất điện lưới, TelcoAlive lập lịch phát sóng luân phiên giữa các nhà mạng để duy trì liên "
    "lạc cho nhiều người nhất trong thời gian dài nhất và giảm số người bị cô lập kéo dài.",
]

DATA_LINE = ("**Loại dữ liệu:** dữ liệu công khai (WorldPop 2020, Copernicus DEM GLO-30, OpenCelliD, báo chí, văn bản "
             "pháp luật) và dữ liệu **tổng hợp** (vị trí trạm vùng núi, công suất trạm, dung lượng ắc quy). Hồ sơ không "
             "sử dụng dữ liệu người dùng hay dữ liệu vận hành của nhà mạng.")

FIGURE_CAPTION = ("Hình 1. Dân-giờ có liên lạc so với luân phiên thủ công trong 9 tình huống thiên tai vùng núi "
                  "(trung bình 50 kịch bản giữ riêng, huyện Bảo Yên cũ, trạm và cây viba tổng hợp).")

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
              "hậu cần nhiên liệu."),
        ("b", "**Nghiên cứu gần nhất** (Politecnico di Torino, IEEE PerCom-W 2026) cho các trạm thay nhau phủ sóng theo "
              "mức ắc quy, kéo dài thời gian hoạt động từ 2,5 lên 5 giờ, nhưng giả định lưới đô thị dày, một nhà mạng, "
              "tối ưu cho trạm yếu nhất thay vì số người, và coi truyền dẫn luôn hoạt động. Các công trình hậu cần (NTT "
              "2024, EJOR 2024) không điều chỉnh mạng vô tuyến."),
        ("b", "**Đặc thù miền núi Việt Nam:** nhiều trạm là nguồn sóng duy nhất của cả bản và nối về trung tâm qua chuỗi "
              "viba; không có dữ liệu mở về vị trí trạm (OpenCelliD không có cell nào trong khu vực nghiên cứu)."),
        ("b", "**Điểm mới của TelcoAlive:** lập lịch **liên nhà mạng** theo thời gian; **biết cây truyền dẫn viba** và ra "
              "lệnh theo lớp: tắt 5G và 4G băng cao, ở trạm trung chuyển tắt vô tuyến nhưng giữ viba; đo hiệu quả theo "
              "**số người ở từng thôn**; chỉ ra **trạm nào cần gắn bộ đo**; cho người điều hành chọn giữa \"nhiều dân-giờ "
              "nhất\" và \"ít người bị cô lập nhất\"."),
    ],
    4: [
        ("p", "**Kiến trúc:** trạm (ắc quy, máy phát, giám sát nhà trạm hoặc bộ đo bổ sung) → mạng 4G/5G và cây truyền dẫn "
              "viba → bộ điều phối TelcoAlive chạy trên bản sao số của vùng → bảng điều hành cho kỹ sư và chính quyền xã."),
        ("b", "**K1. Bản đồ phụ thuộc:** vùng phủ theo địa hình (DEM 30 m, Hata kết hợp nhiễu xạ cạnh dao ITU-R P.526) của "
              "từng trạm, kết hợp dân số 100 m và cây viba, cho biết thôn nào chỉ còn sóng nhờ một trạm và trạm nào là "
              "mắt xích của chuỗi trạm phía sau."),
        ("b", "**K2. Bộ lập lịch liên nhà mạng** (chu kỳ 15 phút): chọn trạm phát, chế độ (chỉ giữ một sóng mang 4G băng "
              "thấp; hoặc chỉ giữ viba ở trạm trung chuyển) và nhà mạng chủ cho roaming. Muốn bật một trạm thì cả chuỗi "
              "viba phía trên phải hoạt động; chi phí tính theo phần ắc quy còn lại để trạm gốc dùng chung không cạn "
              "trước. Hai mục tiêu: (a) tối đa dân-giờ có liên lạc; (b) tối thiểu người bị cô lập. Mỗi trạm khi bật giữ "
              "tối thiểu 1 giờ."),
        ("b", "**K3. Lớp dữ liệu trạm:** đọc ắc quy, điện lưới, máy phát từ giám sát nhà trạm sẵn có (VNPT Thừa Thiên Huế "
              "đã giám sát IoT 60/~400 nhà trạm); trạm chưa có thì gắn bộ đo giá rẻ, ưu tiên các trạm **do K1 chọn**. "
              "Raspberry Pi 5 + Hailo-8L chỉ làm việc cảm biến không làm được: camera kiểm tra đường vào trạm phục vụ "
              "tiếp tế (vòng 2) và tự vận hành theo luật cứng khi mất kết nối."),
        ("b", "**K4. Bảng điều hành** (đã có bản web trên dữ liệu mô phỏng): lệnh đề xuất kèm lý do và nút duyệt cho kỹ "
              "sư; cụm dân cư còn sóng, sắp mất sóng cho chính quyền xã; thẻ từng trạm (ắc quy đo thật hay ước lượng)."),
        ("p", "**Giả định về phía nhà mạng:** đọc được trạng thái nguồn và điều khiển được từng lớp qua hệ thống quản lý "
              "mạng hoặc O-RAN (E2, A1); trạm cho phép tắt vô tuyến mà giữ truyền dẫn (cần xác nhận với kỹ sư); roaming "
              "khẩn cấp có cơ sở pháp lý theo Thông tư 14/2025. Hệ thống chỉ đề xuất; kỹ sư phê duyệt."),
    ],
    5: [
        ("b", "**Chỉ tiêu đánh giá:** tỷ lệ dân-giờ có liên lạc trong 72 giờ (dân-giờ = số người × số giờ có sóng); số "
              "người mất liên lạc liên tục quá 24 giờ; điện năng mỗi trạm theo chế độ (Wh); số trạm cần gắn bộ đo."),
        ("b", "**Giá trị bổ sung của 5G:** trạm 5G tiêu thụ khoảng 2,5–3,5 lần trạm 4G cùng cấu hình; một khối anten "
              "64T64R tối đa khoảng 1–1,4 kW. Khi mất điện, lớp 5G làm cạn ắc quy nhanh nhất. Theo mô phỏng, tắt các lớp "
              "dung lượng cho dân-giờ cao hơn bật/tắt nguyên trạm **8,9%** khi 21/130 trạm có 5G và **18,0%** khi mọi "
              "trạm có 5G: đóng góp của 5G tăng theo độ phủ 5G. Kiến trúc O-RAN cho phép một bộ điều phối trung lập, liên "
              "nhà mạng, ra lệnh đến từng lớp, kể cả chế độ chỉ giữ viba."),
        ("b", "**So sánh với công nghệ khác:** 4G thuần chỉ bật/tắt sóng mang; Wi-Fi và NB-IoT không thay được vùng phủ "
              "diện rộng cho cuộc gọi; vệ tinh (Thông tư 14/2025, Điều 6.2) là lớp dự phòng cho nơi mất hoàn toàn truyền "
              "dẫn, và TelcoAlive xác định chính xác các nơi đó."),
        ("b", "**Giả định và dự phòng:** không đòi hỏi network slicing hay QoS bảo đảm. Tiết kiệm năng lượng 5G (NES, "
              "Release 18) **chưa** tính vào kết quả: khi chỉ cần liên lạc khẩn cấp, tắt hẳn lớp 5G hiệu quả hơn; NES sẽ "
              "được kiểm chứng ở vòng 2. Trạm chưa hỗ trợ điều khiển theo lớp thì chuyển về luân phiên nguyên trạm."),
    ],
    6: [
        ("p", "**Kiểm chứng bằng mô phỏng:** bản sao số huyện Bảo Yên cũ (Lào Cai), 168.095 dân, 130 trạm tổng hợp của 3 "
              "nhà mạng nối bằng cây viba, mất điện kiểu bão Yagi trong 72 giờ. Đội thử **9 tình huống** thiên tai vùng "
              "núi (đứt viba, sạt lở, ngập trạm, mất điện 2–7 ngày, thiếu máy phát, ắc quy cũ, bão quét, tất cả cùng "
              "lúc), mỗi tình huống 50 kịch bản; thuật toán chốt trên 50 kịch bản phát triển, rồi kiểm tra **một lần** "
              "trên 50 kịch bản giữ riêng."),
        ("t", [["Phương án (kịch bản giữ riêng)", "Có viba", "Tất cả cùng lúc", "Cô lập > 24 giờ (có viba)"],
               ["Luân phiên thủ công, tắt lớp dung lượng", "0", "0", "46.013 người"],
               ["TelcoAlive v3", "+11,9%", "+16,6%", "18.573 người"]], [3969, 1701, 1701, 1701]),
        ("fig",),
        ("b", "**Độ tin cậy:** TelcoAlive v3 hơn luân phiên thủ công ở **9/9 tình huống, 50/50 kịch bản mỗi tình huống**; "
              "nếu chế độ chỉ giữ viba tốn gấp đôi giả định, vẫn hơn +6,7% đến +10,7%. Các dự đoán được ghi trước khi "
              "chạy và công bố cùng mã nguồn. Thiếu dữ liệu ắc quy thật làm thêm 8.155 người bị cô lập; 40 bộ đo đặt theo K1 đạt mức như biết "
              "toàn bộ. Đây là kết quả mô phỏng với trạm và cây viba tổng hợp."),
        ("b", "**Tính khả thi:** không cần thêm tần số hay trạm mới; chi phí chủ yếu là phần mềm, tích hợp và bộ đo cho số "
              "ít trạm. **Rủi ro:** dữ liệu trạm là bí mật kinh doanh; nhà mạng có thể chỉ cho chạy ở chế độ đề xuất. "
              "**Đối tác tiềm năng:** Viettel, VNPT, MobiFone, Cục Viễn thông, Sở KH&CN các tỉnh miền núi."),
    ],
    7: [
        ("b", "**0–30 ngày:** phỏng vấn kỹ sư nhà mạng và cán bộ xã (bộ câu hỏi đã soạn), trong đó xác nhận chế độ tắt "
              "vô tuyến giữ truyền dẫn và cây viba thật; xin dữ liệu trạm ẩn danh; thêm hậu cần nhiên liệu trên mạng đường "
              "thực tế; tái dựng lũ Thái Nguyên 10/2025 và bão Wipha."),
        ("b", "**30–60 ngày:** dựng mạng 5G bằng phần mềm (Open5GS + srsRAN/OAI qua ZeroMQ, **không phát sóng**) với bộ "
              "điều khiển O-RAN để áp lệnh theo lớp; bản v2 (công bằng) biết cây viba; nối bảng điều hành với bộ điều khiển."),
        ("b", "**60–90 ngày:** chế tạo trạm mô hình có ắc quy thật trên Raspberry Pi 5 + Hailo-8L (đo dòng ắc quy, camera "
              "kiểm tra đường vào trạm) để trình diễn kịch bản mất điện lưới; kiểm chứng NES với mô hình nhu cầu. **Hỗ trợ "
              "cần có:** dữ liệu trạm ẩn danh và góp ý chuyên môn của kỹ sư ứng cứu thông tin."),
    ],
    8: [
        ("b", "**Mã nguồn và kết quả tái lập:** github.com/justasillyboy/REVWIC2026_TelcoAlive. Mỗi bảng kết quả được tái "
              "tạo bằng một lệnh; 97 kiểm thử tự động; kết quả trong results/round1, results/stress và results/k3_*, kèm "
              "dự đoán ghi trước và cả các kết quả âm. Bảng điều hành web trong thư mục dashboard."),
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
    "Bão Yagi (9/2024) làm 6.285 trạm mất liên lạc, phần lớn vì mất điện lưới. Khi mất điện, các nhà mạng "
    "phát sóng luân phiên thủ công; chưa công cụ nào trả lời: bật trạm nào, của mạng nào, lúc nào để "
    "nhiều người nhất còn gọi được cứu hộ. TelcoAlive là bộ điều phối trung lập cho ba nhà mạng, gồm: (1) bản đồ phụ "
    "thuộc theo địa hình, dân số và cây truyền dẫn viba; (2) bộ lập lịch mỗi 15 phút, tắt 5G và 4G băng cao qua O-RAN, "
    "ở trạm trung chuyển chỉ giữ viba, roaming khẩn cấp theo Thông tư 14/2025; (3) lớp dữ liệu trạm: đọc ắc quy từ "
    "giám sát sẵn có, gắn bộ đo ở trạm do khối (1) chọn; (4) bảng điều hành cho kỹ sư và xã. Trên bản sao số "
    "huyện Bảo Yên cũ (trạm tổng hợp), TelcoAlive giữ nhiều dân-giờ có liên lạc hơn luân phiên thủ công ở cả 9 "
    "tình huống thiên tai vùng núi, mỗi tình huống 50 kịch bản (+10% đến +22% khi có viba), và ít người bị cô lập quá 24 giờ hơn. "
    "AI chỉ đề xuất, kỹ sư duyệt."
)
