<style>
h2, h3 { break-after: avoid; page-break-after: avoid; }
table { break-inside: avoid; page-break-inside: avoid; }
</style>

# A06 — Bộ đếm xe bãi đỗ và báo đầy

## Đề bài

Bãi đỗ 6 chỗ. Cảm biến vào tăng bộ đếm, cảm biến ra giảm. Đèn "Còn chỗ" (xanh) và "Hết chỗ" (đỏ). Khi đầy bỏ qua xe vào; khi rỗng bỏ qua xe ra. Yêu cầu: giá trị luôn trong 0–6; hiển thị bằng 3 LED nhị phân (hoặc 7 đoạn); xử lý xe vào và ra cùng lúc. Nhóm 2: T/JK flip-flop, AND, OR, NOT, NOR.

## Thiết kế

Dựa trên bộ đếm lên/xuống C07 (3 T-FF), thêm khối tách sườn và khối bão hòa.

```text
 VAO ─→ JK-FF FV (J=VAO, K=VAO') ─→ PV = VAO·FV'  ┐
 RA  ─→ JK-FF FR (J=RA,  K=RA')  ─→ PR = RA·FR'   ├→ E = PV ⊕ PR, chiều = PV
                                                  │
 Q2Q1Q0 ─→ FULL = Q2·Q1, EMPTY = NOR(Q2, Q1+Q0) ──┤→ UP = E·PV·FULL'
                                                  │  DN = E·PV'·EMPTY'
 CLK ──────────────────────────────→ 3 T-FF ←── T0 T1 T2 (từ UP, DN, Q)
 Q2 Q1 Q0 ──→ 3 LED;  FULL' ──→ CÒN CHỖ (xanh);  FULL ──→ HẾT CHỖ (đỏ)
```

**Clock và tách sườn.** CLK là clock hệ thống (công tắc gạt, vì Velxio không cho Signal Generator làm clock FF; mạch thật dùng xung vài trăm Hz). VAO, RA là mức của cảm biến/nút. Hai JK-FF (J = x, K = x') nhớ mức ở nhịp trước, nên `PV = VAO·FV'` chỉ bằng 1 đúng một nhịp sau khi xe chặn cảm biến: **một xe = một lần đếm** dù cảm biến bị che nhiều nhịp. Nếu dùng thẳng mức VAO làm "đếm", giữ nút qua nhiều nhịp sẽ đếm nhiều lần.

**Phương trình** (giống gợi ý: đếm = vào ⊕ ra, chiều = vào, áp lên xung PV/PR):

- `E = PV·PR' + PV'·PR`
- `FULL = Q2·Q1` (110; gộp luôn 111 cấm để không thể đếm lên từ 7)
- `EMPTY = NOR(Q2, Q1 + Q0)` (000)
- `UP = E·PV·FULL'`, `DN = E·PV'·EMPTY'`
- `T0 = UP + DN`, `T1 = UP·Q0 + DN·Q0'`, `T2 = UP·Q1·Q0 + DN·Q1'·Q0'`

**Vào và ra cùng lúc:** PV = PR = 1 → E = 0 → giữ nguyên. Lựa chọn này đúng về vật lý: một xe vào và một xe ra trong cùng nhịp thì số xe không đổi; ngay cả khi bãi đầy, xe ra đã giải phóng chỗ cho xe vào.

Tổng linh kiện: 3 T-FF, 2 JK-FF, 15 AND, 5 OR, 8 NOT, 1 NOR; 3 công tắc kéo xuống 10 kΩ; 5 LED có 330 Ω (Q2, Q1, Q0 vàng; CÒN CHỖ xanh; HẾT CHỖ đỏ).

<div style="page-break-before: always"></div>

## Bảng trạng thái tại cạnh lên CLK

| Số xe n | Q2Q1Q0 | Chỉ PV | Chỉ PR | PV và PR | Không xung | CÒN | HẾT |
|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| 0 | 000 | 1 | **0 (bỏ qua)** | 0 | 0 | 1 | 0 |
| 1 | 001 | 2 | 0 | 1 | 1 | 1 | 0 |
| 2 | 010 | 3 | 1 | 2 | 2 | 1 | 0 |
| 3 | 011 | 4 | 2 | 3 | 3 | 1 | 0 |
| 4 | 100 | 5 | 3 | 4 | 4 | 1 | 0 |
| 5 | 101 | 6 | 4 | 5 | 5 | 1 | 0 |
| 6 | 110 | **6 (bỏ qua)** | 5 | 6 | 6 | 0 | 1 |
| (7 cấm) | 111 | 7 | 6 | 7 | 7 | 0 | 1 |

Trạng thái 7 không đạt được từ 0; nếu có (nhiễu khi bật nguồn), xe vào bị chặn và xe ra đầu tiên đưa về 6.

## Kiểm chứng

```bash
python3 tools/gen_a06.py A06-bai-do-xe/A06-bai-do-xe.vlx
```

Script lưu `.vlx` rồi dùng `vlx_extra.Circuit` đọc lại file:

- Vét cạn 8 trạng thái đếm × 4 trạng thái FV/FR × 4 tổ hợp VAO/RA × 4 kiểu CLK (0→1, 1→1, 1→0, 0→0): **512/512 PASS** so với mô hình hành vi (đếm bão hòa 0–6, một xung mỗi sườn, vào + ra cùng lúc giữ nguyên); đồng thời kiểm 3 LED số và 2 đèn báo.
- Duyệt khả đạt từ 0: số đếm chỉ 0…6.
- 3000 nhịp ngẫu nhiên (seed 2353011): luôn trong [0, 6].
- Kịch bản (kết quả in ra từ script):

| Kịch bản | Số xe sau mỗi lần |
|---|---|
| 8 xe vào liên tiếp từ 0 | 1, 2, 3, 4, 5, 6, 6, 6 (HẾT CHỖ sáng từ xe thứ 6) |
| Giữ VAO 5 nhịp rồi nhả | 1, 1, 1, 1, 1, 1 (chỉ đếm 1 lần) |
| Từ 3: vào + ra cùng nhịp; rồi 1 xe vào; rồi vào + ra cùng nhịp lần nữa | 3, 3, 4, 4, 4, 4, 4 |
| Bãi rỗng, 3 xe ra | 0, 0, 0 |

## Khác biệt mô phỏng/thực tế và điều chưa kiểm

- Mô hình logic 0/1, không trễ cổng. VAO, RA bất đồng bộ với CLK nên mạch thật có rủi ro metastability ở FV/FR và ở các T-FF (VAO đi thẳng vào PV); nên đồng bộ hai cảm biến bằng 2 tầng FF trước khi tách sườn, và chống dội nếu dùng nút.
- Xe che cảm biến ngắn hơn một chu kỳ CLK có thể bị bỏ sót; chọn chu kỳ CLK ngắn hơn thời gian xe đi qua cảm biến.
- **Đã chạy trên Velxio thật (2026-11-10)**: nạp `.vlx` xong Q = 000, CÒN CHỖ = 1, HẾT CHỖ = 0. Năm kịch bản khớp kỳ vọng: 8 lượt vào 1, 2, 3, 4, 5, 6, 6, 6 (HẾT CHỖ từ 6); 1 lượt ra → 5; giữ VAO 3 nhịp chỉ +1 → 6; VAO + RA cùng nhịp giữ 6; 7 lượt ra 5, 4, 3, 2, 1, 0, 0. Ảnh: `img/A06-canvas.png`, `img/A06-full.png`, `img/A06-empty.png`.
- Hiển thị dùng 3 LED nhị phân (đề cho phép), chưa làm bản 7 đoạn.

## Hình chụp Velxio

![Toàn mạch A06 trên Velxio](img/A06-canvas.png)

| Bãi trống | Bãi đầy (đèn HẾT CHỖ sáng) |
|---|---|
| ![](img/A06-empty.png) | ![](img/A06-full.png) |

## Video demo

[Video demo local](video/A06-demo.mp4) — 207,60 s, H.264, 1600×846, seed 140601. Quay mô phỏng Velxio thật đủ 5 kịch bản ở bảng kiểm chứng: đếm 1 → 6 rồi giữ 6 với HẾT CHỖ đỏ, một xe ra → 5, giữ VAO 3 nhịp chỉ +1, VAO + RA cùng nhịp giữ nguyên, 7 lượt ra về 0 rồi giữ 0 với CÒN CHỖ xanh. Con trỏ di chuyển gần thẳng, dừng rồi mới gạt; 114 lượt gạt 505,6–806,6 ms, hai lượt vượt 800 ms nhẹ (803,1 ms ở 47,0 s và 806,6 ms ở 128,6 s) nhìn vẫn mượt; không popup Wire. Video chỉ lưu local, không đưa vào repo.
