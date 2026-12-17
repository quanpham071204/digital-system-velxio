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
| 7 | B2 và B4 lên 1 trong cùng bước của bộ kiểm logic không trễ | 0100 | 1 | mô hình chọn Đội 2; không phải thử hai nút đồng thời trên Velxio |
| 8 | RESET, thả RESET | 0000 | 0 | |

Kết quả bảng trên được in ra bởi script kiểm chứng (mục cuối), không phải chụp từ Velxio.

## Phân tích hai nút cách nhau dưới 1 µs

Đặt Δt là khoảng cách giữa hai cạnh lên. Ước tính t_lock,i = t_CLK→Q + n·t_OR + t_NOR, với n=2, 3, 4, 5 cho D1–D4. Theo các trị số datasheet điển hình/tối đa dùng trong báo cáo: D1 49/93 ns, D2 59/113 ns, D3 69/133 ns, D4 79/153 ns. Cộng t_su=20 ns: D1 69/113, D2 79/133, D3 89/153, D4 99/173 ns. Đây là cặp điển hình/tối đa theo mô hình, không phải tối thiểu/tối đa hay số đo.

| Δt | Điều xảy ra | Kết quả |
|---|---|---|
| Δt lớn hơn thời gian khóa của đường tới đội sau cộng setup (ví dụ D2: 79/133 ns điển hình/tối đa theo mô hình) | D2 đã khóa trước cạnh sau nếu thỏa các giả thiết tính | Ước tính, không phải bảo đảm phần cứng |
| Hai nút cùng bước trong mô hình logic không trễ | B2 và B4 được cập nhật trong cùng bước; logic ưu tiên chọn B2 | Chỉ là kiểm logic |
| Hai nút thật có cạnh gần nhau | Khóa có thể chưa ổn định trước cạnh sau | Có thể không còn đúng một đèn; chưa đo |
| Tín hiệu đổi trong khoảng setup/hold quanh cạnh lấy mẫu | Flip-flop có thể vào trạng thái siêu bền | Không khẳng định trạng thái cuối khi chưa đo |

Phân tích trễ chỉ ước tính đường khóa khi hai cạnh gần nhau; không xác nhận chống siêu bền hay bảo đảm đúng một đèn. Trên Velxio chỉ quan sát bấm tuần tự B2 rồi B4. Khi làm mạch thật, cần chống dội, kiểm setup/hold, độ rộng xung clock và phương án đồng bộ hoặc phân xử phù hợp.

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

[Video demo](video/A04-demo.mp4) — 33,10 s, H.264, 1480×846. Quay mô phỏng Velxio thật đủ 9 bước của bảng hoạt động: B3 thắng (0010/1), B1 bấm sau bị khóa, nhả hết vẫn giữ, B3 giữ + RESET → 0000/0, RESET nhả khi B3 còn giữ vẫn 0000/0, B2 thắng rồi B4 bị khóa (0100/1), RESET về 0000/0.
