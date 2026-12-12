<style>
h2, h3 { break-after: avoid; page-break-after: avoid; }
table { break-inside: avoid; page-break-inside: avoid; }
</style>

# A04 — Hệ thống bấm chuông giành quyền trả lời (quiz buzzer)

## Đề bài

4 đội có 4 nút. Đội bấm trước sáng đèn của mình và kêu buzzer; các đội bấm sau bị khóa. Người dẫn bấm RESET để mở vòng mới. Yêu cầu: chỉ một đèn sáng kể cả khi hai đội bấm gần như đồng thời; không cần clock ngoài (hoặc giải thích); phân tích trường hợp hai nút cách nhau dưới 1 µs. Nhóm 2: 4 D flip-flop, cổng NOR, OR.

## Thiết kế

Không dùng clock ngoài: mỗi nút đội làm clock cho D-FF của đội đó. Bốn công tắc B1–B4 (đóng vai nút nhấn) và RESET ở bên trái, mặc định 0. LED Đội 1…Đội 4 (xanh) và BUZZER (đỏ; Velxio dùng LED thay buzzer, mạch thật nối buzzer 5 V qua transistor vào cùng tín hiệu).

```text
 Bi ──NOR(Bi,Bi)──┐
                  NOR ── Bi·Q̄i ──┐
 Qi ──────────────┘               OR ── CLKi ──→ D-FF i ── Qi ──→ LED Đội i
 RESET ───────────────────────────┘                ↑
 ANY(+B1…Bi-1) ──→ Hi ── NOR(Hi, RESET) ── Di ─────┘
 Q1..Q4 ── OR ── ANY ──→ BUZZER, và quay về Hi của mọi đội (khóa)
```

Phương trình thực hiện trong mạch (chỉ OR, NOR):

- `ANY = (Q1 + Q2) + (Q3 + Q4)` → BUZZER
- `H1 = ANY`, `H2 = H1 + B1`, `H3 = H2 + B2`, `H4 = H3 + B3`
- `Di = NOR(Hi, RESET) = RESET'·Hi'`
- `CLKi = RESET + Bi·Q̄i`, với `Bi·Q̄i = NOR(NOR(Bi, Bi), Qi)`

Giải thích từng phần:

1. **Khóa:** khi một Q lên 1, ANY = 1 nên mọi D = 0; đội bấm sau có cạnh clock nhưng chỉ nạp 0.
2. **Ưu tiên khi trùng cạnh:** Hi chứa thêm mức nút của các đội số nhỏ hơn. Nếu B1 và B2 lên cùng lúc, D2 đã là 0 nên chỉ Đội 1 sáng. Đây là luật phân xử cố định (Đội 1 > 2 > 3 > 4), chỉ có tác dụng khi hai cạnh rơi vào cùng một cửa sổ trễ cổng.
3. **RESET qua chân CLK:** linh kiện `flip-flop-d` của Velxio không có PRE/CLR (đã kiểm ở B08), nên RESET phải tạo cạnh clock với D = 0. Nếu dùng `CLKi = Bi + RESET` thì đội thắng còn giữ nút khi người dẫn bấm RESET sẽ **không** có cạnh lên và không bị xóa (lỗi này đã được bộ kiểm chứng bắt ở bản nháp). Vì vậy nhánh nút được chặn bằng `Q̄i`: đội đã thắng thì CLKi = RESET, luôn có cạnh khi bấm RESET; đội đó bấm lại cũng không tạo cạnh nên đèn giữ nguyên.
4. **Bấm sớm:** đội giữ nút từ lúc RESET đang được giữ sẽ không có cạnh khi nhả RESET; muốn giành quyền phải nhả rồi bấm lại.

Tổng linh kiện: 4 D-FF, 10 OR, 12 NOR (4 NOR dùng làm NOT), 5 công tắc có điện trở kéo xuống 10 kΩ, 5 LED có điện trở 330 Ω.

<div style="page-break-before: always"></div>

## Bảng hoạt động

| Bước | Thao tác | Đèn Đội 1–4 | BUZZER | Ghi chú |
|:-:|---|:-:|:-:|---|
| 1 | Đội 3 bấm | 0010 | 1 | Đội 3 thắng |
| 2 | Đội 1 bấm sau (vẫn giữ B3) | 0010 | 1 | Đội 1 bị khóa (D1 = 0) |
| 3 | Thả hết | 0010 | 1 | giữ |
| 4 | Đội 3 bấm lại | 0010 | 1 | không tạo cạnh (Q̄3 = 0) |
| 5 | RESET | 0000 | 0 | xóa bằng cạnh CLK, D = 0 |
| 6 | Thả RESET | 0000 | 0 | mở vòng mới |
| 7 | Đội 2 và Đội 4 bấm cùng một thời điểm | 0100 | 1 | ưu tiên Đội 2 |
| 8 | RESET, thả RESET | 0000 | 0 | |

Kết quả bảng trên được in ra bởi script kiểm chứng (mục cuối), không phải chụp từ Velxio.

## Phân tích hai nút cách nhau dưới 1 µs

Gọi Δt là khoảng cách giữa cạnh lên của B1 và B2 (B1 trước). Đường khóa có trễ `t_lock = t_CLK→Q + t_OR(ANY) + t_OR(H) + t_NOR(D)`; với họ 74HC ở 5 V cỡ 15–20 ns + 3 × 8–10 ns ≈ 40–50 ns. Cộng thêm thời gian thiết lập t_su ≈ 5–20 ns của FF2.

| Δt | Điều xảy ra | Kết quả |
|---|---|---|
| Δt > t_lock + t_su (≈ 60 ns) | D2 đã là 0 trước cạnh của FF2 | chỉ Đội 1, đúng thứ tự |
| 0 ≤ Δt < t_lock, đội số nhỏ (B1) trước | Khối khóa chưa kịp, nhưng B1 đang ở mức 1 nên H2 = 1 → D2 = 0 | chỉ Đội 1 (luật ưu tiên che được) |
| 0 < Δt' < t_lock, đội số **lớn** (B2) trước B1 | FF2 đã nạp 1 nhưng ANY chưa kịp lên, FF1 vẫn thấy D1 = 1 | **có thể 2 đèn** — lỗ hổng còn lại của mạch không clock |
| Cạnh của B1 rơi đúng vào cửa sổ setup/hold của FF2 (D2 đang đổi 1→0 đúng lúc cạnh CLK2) | FF2 có thể **bất ổn định (metastability)**: Q2 lơ lửng giữa 0 và 1 một thời gian rồi rơi ngẫu nhiên về 0 hoặc 1 | có thể sáng 2 đèn thoáng qua hoặc ổn định cả 2 nếu Q2 rơi về 1 |

Như vậy dưới 1 µs, mạch vẫn xếp đúng thứ tự khi Δt lớn hơn khoảng 60 ns. Trong cửa sổ cỡ 50–60 ns, mạch không clock **không bảo đảm tuyệt đối** một đèn: luật ưu tiên chỉ che trường hợp đội số nhỏ bấm trước hoặc trùng; còn trường hợp đội số lớn bấm trước vài chục ns và metastability vẫn có xác suất nhỏ. Đây là giới hạn chung của mạch phân xử bất đồng bộ (arbiter). Con người không phân biệt được Δt < 1 ms, nên phân xử nào trong cửa sổ đó cũng công bằng như nhau. Mạch thật muốn bảo đảm tuyệt đối nên dùng clock: (1) đồng bộ 4 nút bằng 2 tầng FF với clock hệ thống (MTBF lỗi metastability tăng theo hàm mũ), rồi mạch ưu tiên tổ hợp chọn đúng một đội tại cùng một cạnh clock cho mọi FF; (2) chống dội nút (B04), vì dội có thể tạo nhiều cạnh — với thiết kế này dội của đội thắng không gây hại (Q̄i chặn), dội của đội thua chỉ nạp 0. Ngoài ra `CLKi` tự hạ xuống ngay sau khi Qi lên 1 (do Q̄i), tạo xung clock hẹp cỡ t_CLK→Q + 2 t_NOR; với 74HC74 độ rộng xung tối thiểu ≈ 20 ns nên cần kiểm datasheet hoặc thêm trễ nếu làm mạch thật.

## Kiểm chứng

Từ thư mục repo chạy:

```bash
python3 tools/gen_a04.py A04-quiz-buzzer/A04-quiz-buzzer.vlx
```

Script dựng mạch, lưu `.vlx`, rồi dùng `vlx_extra.Circuit` đọc lại chính file đó:

- Vét cạn 5 trạng thái hợp lệ (0000 và 4 trạng thái một đội thắng) × 32 tổ hợp đầu vào trước × 32 tổ hợp đầu vào sau (gồm cả nhiều nút đổi cùng lúc): **5120/5120 PASS** so với mô hình hành vi (RESET xóa, đã có đội thắng thì khóa, đội thắng là cạnh lên đầu tiên không bị đội ưu tiên cao hơn đang giữ nút chặn). Cùng lúc kiểm LED đội và BUZZER.
- Duyệt khả đạt từ 0000 với mọi chuỗi đầu vào: chỉ đến 0000, 1000, 0100, 0010, 0001 → **không bao giờ hai đèn cùng sáng** trong mô hình.
- Kịch bản ở bảng hoạt động.

## Khác biệt mô phỏng/thực tế và điều chưa kiểm

- Mô hình kiểm chứng là logic 0/1 theo từng ảnh chụp đầu vào, **không có trễ cổng**; phần metastability chỉ là phân tích lý thuyết.
- **Đã chạy trên Velxio thật (2026-11-10)**: nạp `.vlx` xong LED Đội 1–4/BUZZER = 0000/0, không cần bấm RESET. Chín bước ở bảng hoạt động đều khớp kỳ vọng, gồm ca B3 giữ + RESET lên → 0000/0 (lỗi đã sửa) và B2 rồi B4 → chỉ Đội 2 sáng. Ảnh: `img/A04-canvas.png` (mạch lúc nạp), `img/A04-reset.png` (khung 17,5 s của video: B3 giữ, RESET lên, 4 LED đội và BUZZER tắt). Lưu ý: biểu tượng công tắc gạt của Velxio không đổi hình theo mức 0/1 (so hiệu ảnh giữa khung tất cả 0 và khung B1, B3 = 1 chỉ khác ở con trỏ), nên trạng thái công tắc trong ảnh/video chỉ đọc được qua phụ đề, log recorder và LED.
- Velxio dùng công tắc gạt thay nút nhấn và LED thay buzzer.

## Hình chụp Velxio

![Toàn mạch A04 trên Velxio](img/A04-canvas.png)

![Sau khi bấm RESET](img/A04-reset.png)

## Video demo

[Video demo local](video/A04-demo.mp4) — 33,10 s, H.264, 1480×846, seed 140401. Quay mô phỏng Velxio thật đủ 9 bước của bảng hoạt động: B3 thắng (0010/1), B1 bấm sau bị khóa, nhả hết vẫn giữ, B3 giữ + RESET → 0000/0, RESET nhả khi B3 còn giữ vẫn 0000/0, B2 thắng rồi B4 bị khóa (0100/1), RESET về 0000/0. Con trỏ di chuyển gần thẳng, dừng rồi mới gạt; 16 lượt gạt 535,7–791,9 ms; không popup Wire. Video chỉ lưu local, không đưa vào repo.
