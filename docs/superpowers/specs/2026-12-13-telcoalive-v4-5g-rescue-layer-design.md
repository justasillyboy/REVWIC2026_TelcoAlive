# TelcoAlive v4: lớp kênh cứu hộ 5G NR700 tinh gọn và ưu tiên cơ sở thiết yếu

Ngày 13/12/2026. Bổ sung cho `2026-12-09-telcoalive-v2-design.md`. Không đổi K1–K4. Không đổi các số vòng 1 đã có.

## Vì sao

- **Đối thủ.** Ngày 09/12, BTC quảng bá hai ý tưởng:
  - UTT: thiết bị đeo theo dõi sức khỏe người già ở vùng sâu, vùng xa qua 5G;
  - UTC: cảm biến 5G cảnh báo ngập và giám sát giao thông.

  Các đội khác sẽ làm bản mạnh hơn, nhưng mọi bản như vậy đều là **ứng dụng chạy trên mạng 5G**. Chính các đội đó tự nêu trở ngại "vùng phủ 5G chưa đồng đều". Khi thiên tai cắt điện, các ứng dụng đó tắt cùng lúc với trạm. TelcoAlive là **lớp nền giữ cho chúng còn chạy**.
- **Điểm yếu của ta ở tiêu chí 4**, tiêu chí đầu tiên khi xét hòa điểm. Hồ sơ hiện tại nói về 5G chủ yếu như "thứ cần tắt". Đề án mục 3.3 bắt buộc trả lời ba câu, cần trả lời từng câu bằng số:
  1. chỉ tiêu đo được;
  2. giá trị bổ sung so với 4G, Wi-Fi, NB-IoT, không mặc định 5G luôn tối ưu;
  3. phương án dự phòng khi vùng phủ, thiết bị hoặc kinh phí hạn chế.
- **Thời điểm.** Dự án 5G 700 MHz năm 2026–2027 của VNPT trang bị cho 2.651 trạm miền Bắc (MIMO 4x4, băng thông 10 MHz), **có Lào Cai**. Đây chính là vùng nghiên cứu Bảo Yên. Viettel cũng triển khai 5G ở 700 MHz. Nguồn: VCCI/VnEconomy, RCR Wireless 2025; giấy phép theo QĐ 1866/QĐ-BKHCN ngày 21/7/2025. Như vậy NR700 sẽ là lớp sóng thấp thật ở vùng núi.

## Ý chính

**Thôn cần một kênh báo cứu hộ, không cần mọi người cùng có sóng.** Chỉ cần một chiếc máy 5G trong thôn còn sóng là thôn gọi hoặc nhắn được cứu hộ.

5G NR là chuẩn "tinh gọn":
- tín hiệu đồng bộ SSB phát 20 ms một lần, nên trạm được ngủ nhẹ giữa hai lần phát;
- LTE phải phát tín hiệu tham chiếu CRS ở mọi khung con, nên trạm không bao giờ ngủ sâu được.

Vì vậy, ở tải khẩn cấp gần như rỗng, một sóng mang NR700 tốn ít điện hơn sóng mang LTE900 và phủ rộng hơn, do tần số thấp hơn nên suy hao Hata ít hơn khoảng 2,9 dB.

Bộ lập lịch v4 chọn chế độ cho từng trạm:

| Chế độ | Phục vụ |
|---|---|
| LTE900 phủ sóng (như v3) | mọi máy |
| NR700 tinh gọn | máy 5G, đủ làm kênh cứu hộ cho thôn |
| Chuyển tiếp (giữ viba) | không phục vụ người dùng |
| Tắt | — |

Ở tầng nhà mạng, LTE vẫn là lớp phục vụ đại chúng. NR700 kéo dài thời gian mỗi thôn còn kênh cứu hộ bằng ít năng lượng hơn.

## Mô hình công suất (nguồn: 3GPP TR 38.864 v18.1.0, Bảng 5.1-1/5.1-3/5.1-4/5.1-5)

Cấu hình Set 2 (FR1 FDD 20 MHz), trạm loại 1. Giá trị tương đối: ngủ sâu 1, ngủ nhẹ 25 (chuyển trạng thái 6 ms, năng lượng chuyển 90), ngủ vi mô 50, phát DL 200.

Quy tắc thu nhỏ theo băng thông và mật độ phổ công suất: P = P_ref × (A + (1 − A) × tỷ lệ), với A = 0,4 (mặc định của TR).

Mô hình thời gian, tính trên một khung 20 ms:

**LTE900, 2 cổng anten.** CRS chiếm 4/14 ký hiệu trong mỗi ms, trên toàn băng, mật độ phổ khoảng 2/12 RE mỗi cổng, nên công suất khi phát là 200 × (0,4 + 0,6 × 1/6) = 100. Khoảng trống giữa hai ký hiệu CRS dài khoảng 0,2 ms, ngắn hơn 6 ms, nên chỉ ngủ vi mô được. Tải rỗng: 4/14 × 100 + 10/14 × 50 ≈ **64,3**.

**NR700, 10 MHz, SCS 15 kHz, 1 chùm SSB.** Khoảng 10 ký hiệu có phát trong mỗi 20 ms (SSB 4, SIB1, nhắn gọi). Phần phát dùng khoảng 20/52 RB, nên công suất khi phát là 200 × (0,4 + 0,6 × 0,38) ≈ 126. Tải rỗng:
- nếu chỉ ngủ vi mô: ≈ 52,7, tức **0,82 lần LTE**;
- nếu ngủ nhẹ được trong khe khoảng 19 ms: (0,71 ms × 126 + 19,3 ms × 25 + 90) / 20 ≈ 33,1, tức **0,52 lần LTE**.

**Tải khẩn cấp ρ** (thoại, nhắn tin), mặc định ρ = 5%: cộng ρ × (200 − mức nền) vào cả hai.

**Đổi ra watt.** Tỷ số trên nhân với `lte_sector_w` (250 W, giả định cũ). Độ nhạy chạy cả hai mức ngủ. Thêm hệ số 4T4R so với 2T2R là 1,0 / 1,3 (giả định).

**Giả định cần ghi rõ:**
- TR 38.864 chỉ mô hình trạm NR. Đem bảng đó áp cho mẫu CRS của LTE là **ngoại suy của đội**.
- Không mô hình phía thu UL (PRACH), coi như tốn ngang nhau ở hai chuẩn.

## Người dùng máy 5G

- s là tỷ lệ người có máy 5G. Năm 2026 cả nước có khoảng 22,4–27,2 triệu thuê bao 5G trên khoảng 128 triệu thuê bao, tức khoảng 17–21%. Vùng núi thấp hơn.
  - Mặc định s = 0,10.
  - Quét s ∈ {0,05; 0,10; 0,20; 0,35; 0,50}.
- Số máy trên mỗi người: m = 0,8 (giả định).
- Xác suất một ô dân cư có ít nhất một máy 5G được phủ: 1 − exp(−s·m·dân_ô).

## Chỉ tiêu

1. **Dân-giờ (mọi máy):** Σ dân × [có LTE] + s × dân × [chỉ có NR]. Chỉ tiêu cũ là trường hợp riêng khi không có NR.
2. **Người dùng máy 4G bị cô lập quá 24 giờ.** Đây là chỉ tiêu **bảo vệ công bằng**: v4 không được làm số này tệ hơn v3 quá 1%.
3. **Người sống trong thôn mất kênh cứu hộ quá 24 giờ (giá trị kỳ vọng).**
   - Thôn có kênh tại thời điểm t nếu một ô của thôn có LTE, hoặc các ô có NR chứa ít nhất một máy 5G (tính theo xác suất ở mục trên).
   - Thôn lấy từ nhãn cụm 500 m sẵn có (`cmap.hamlet`).
4. **Giờ có sóng tại cơ sở y tế** (trung bình và thấp nhất).
   - Vị trí: 2 bệnh viện có trên OSM (BV ĐKKV Quang Bình, TTYT khu vực Bảo Yên). Trạm y tế xã OSM không có, nên lấy xấp xỉ là ô đông dân nhất của mỗi cụm cấp xã (cụm 2,5 km, 27 cụm), có ghi rõ.
   - Cơ sở có kênh nếu có LTE, hoặc có NR (giả định cơ sở có thiết bị 5G như máy cán bộ hoặc CPE).

## Bộ lập lịch v4

- Mở rộng thuật toán tham lam theo cây viba của v3. Ứng viên là cặp (trạm, chế độ), với chế độ ∈ {LTE, NR}; NR chỉ có ở trạm có lớp NR700.
- Lợi ích của mỗi ứng viên gồm ba phần:
  - phần người: nhu cầu chưa được phục vụ, NR tính theo s;
  - phần thôn: λ_h × dân của các thôn mới có lại kênh, có hệ số chờ lâu như v1;
  - phần cơ sở y tế: λ_f cho mỗi cơ sở mới có lại kênh.
- Chi phí (W, chia theo ắc quy còn lại) và ngân sách điều tiết giữ nguyên như v3.
- λ_h và λ_f chỉnh trên hạt giống phát triển (1–50), rồi **chốt**, rồi chạy hạt giống giữ riêng (101–150) **đúng một lần**.

## Thí nghiệm E5 (dự đoán ghi trước trong `sim/scripts/e5_rescue_layer.py`)

**Thiết lập:**
- Tình huống: C1 (có viba) và C8 (tất cả cùng lúc).
- Triển khai: A = mọi trạm VNPT có NR700; B = A cộng mọi trạm Viettel.
- Chính sách so sánh:

  | Chính sách | Mô tả |
  |---|---|
  | B2 | luân phiên thủ công |
  | v3 | NR700 có nhưng không dùng |
  | v3+NR-luôn-bật | bật NR700 tinh gọn liên tục ở mọi trạm còn ắc quy, bên cạnh LTE luân phiên; đường cơ sở ngây thơ |
  | v4 | lập lịch tích hợp |
  | v4-không-cơ-sở | v4 với λ_f = 0 |

**Dự đoán:**
- **P1.** Ở s = 0,10, v4 giảm số người mất kênh cứu hộ quá 24 giờ ≥ 20% so với v3 (C1, triển khai A).
- **P2.** Ở s = 0,10, dân-giờ của v4 không thấp hơn v3 quá 2%.
- **P3.** Người dùng máy 4G bị cô lập quá 24 giờ: v4 ≤ v3 × 1,01.
- **P4.** v3+NR-luôn-bật thua v4 ở cả chỉ tiêu 1 và 3, vì bật mọi nơi làm cạn ắc quy.
- **P5.** Lợi thế của v4 tăng theo s và theo độ phủ NR700 (B ≥ A).
- **P6.** Giờ có sóng thấp nhất tại cơ sở y tế: v4 ≥ v4-không-cơ-sở + 6 giờ.
- **P7.** Hạt giống giữ riêng cho cùng chiều kết quả với hạt giống phát triển.

Kết quả sai thì báo sai, không sửa dự đoán.

**Minh bạch.** Trước khi commit các dự đoán này, đội đã chạy thử 1 kịch bản (C1, hạt giống 1, s = 0,10, ngủ vi mô) để kiểm tra mã. Kết quả lần chạy thử:
- v4 khi tắt hết phần mới giống hệt v3 từng bước;
- NR700 hiếm khi được chọn;
- người mất kênh cứu hộ quá 24 giờ chỉ giảm 5–8%.

Lý do: phần nền của trạm (300 W) làm loãng khoản tiết kiệm ở phần vô tuyến; cả trạm chỉ đỡ khoảng 11%. Dự đoán P1 được giữ nguyên như đã viết trước lần chạy thử.

**Độ nhạy:** mức ngủ (0,52 hoặc 0,82), hệ số 4T4R, ρ ∈ {2%, 5%, 10%}, m.

## Hồ sơ WIC-02, video, dashboard

- **Định vị (mục 2, 3):** một câu nối với các ý tưởng ứng dụng 5G: thiết bị y tế từ xa, cảm biến ngập, camera giao thông đều chỉ chạy khi trạm còn điện. TelcoAlive giữ sóng cho trạm y tế và thôn. Không nêu tên đội khác.
- **Mục 5 viết lại theo đúng ba câu bắt buộc**, kèm một bảng so sánh: LTE900; NR700 tinh gọn; NR băng cao (lớp dung lượng); NB-IoT (chỉ cho cảm biến, không cho cuộc gọi); vệ tinh hoặc NTN (dự phòng nơi đứt hết truyền dẫn).
- **Mục 6:** thêm một dòng kết quả v4 và một câu về độ nhạy. Giữ trong 5 trang: cắt chữ ở mục 3, 7, 8.
- **Dashboard:** thêm lớp NR700, ghim cơ sở y tế, đèn "kênh cứu hộ" theo thôn.
- **Video:** thêm một cảnh khoảng 20 giây về kênh cứu hộ 5G. Làm sau khi hồ sơ xong.

## Không làm

- Không nói 5G thay được 4G cho đại chúng.
- Không nói số mô phỏng là số đo.
- Không dùng slicing hay QoS.
- Không chép hình thức ý tưởng của đội khác (thiết bị đeo, cảm biến ngập).

## Để người làm tự quyết

λ_h, λ_f (chỉnh trên hạt giống phát triển), cách vẽ trên dashboard, câu chữ cụ thể trong hồ sơ.
