<style>
h2, h3 { break-after: avoid; page-break-after: avoid; }
table { break-inside: avoid; page-break-inside: avoid; }
</style>

# A03 — Xúc xắc điện tử

## Đề bài

Khi giữ nút, bộ đếm chạy rất nhanh qua các giá trị 1–6; khi thả, giá trị dừng lại và hiển thị bằng 7 LED theo hình chấm mặt xúc xắc. Yêu cầu: chỉ xuất hiện 1–6, không bao giờ 0 hoặc 7; ghi 60 lần tung, lập bảng tần suất; mạch giải mã LED dùng tối đa 4 ngõ điều khiển. Nhóm 2: D/JK flip-flop, AND, OR, NOT, clock của trình mô phỏng.

## Thiết kế

```text
 CLK ──┐
       AND ── CLKg ──→ 3 D-FF (đếm mod 6: n = 0..5)
 ROLL ─┘                  │ Q2 Q1 Q0
                          ├──→ logic trạng thái kế (D2 D1 D0)
                          └──→ giải mã 4 nhóm: C, P1, P2, P3 ──→ 7 LED
```

**Mã hóa:** bộ đếm chạy n = 0…5, mặt hiển thị v = n + 1. Như vậy trạng thái khởi động 000 hiển thị mặt 1 (hợp lệ), không cần mạch nạp trước. Trạng thái 110 và 111 không dùng; nếu rơi vào, cạnh kế tiếp đưa về 000 (tự sửa).

**Clock có cổng:** `CLKg = CLK·ROLL`. Giữ ROLL (nút) thì FF nhận clock, thả thì dừng ở giá trị cuối. Đề gợi ý clock 1–10 kHz từ nguồn xung, nhưng Velxio không cho Signal Generator làm clock flip-flop (B04 mục 4, cách các bài B08–C10 đã làm), nên trong project CLK là công tắc gạt: giữ ROLL = 1 rồi gạt CLK nhiều lần. Mạch thật nối CLK vào bộ dao động 5 kHz. Cổng AND trên đường clock có thể tạo xung cụt khi ROLL đổi lúc CLK = 1; mạch thật nên đồng bộ ROLL bằng một FF lấy mẫu ở cạnh xuống của CLK.

**Phương trình trạng thái kế:**

| n | Q2Q1Q0 | Mặt | n kế | D2 D1 D0 |
|:-:|:-:|:-:|:-:|:-:|
| 0 | 000 | 1 | 1 | 001 |
| 1 | 001 | 2 | 2 | 010 |
| 2 | 010 | 3 | 3 | 011 |
| 3 | 011 | 4 | 4 | 100 |
| 4 | 100 | 5 | 5 | 101 |
| 5 | 101 | 6 | 0 | 000 |
| — | 110 | cấm | 0 | 000 |
| — | 111 | cấm | 0 | 000 |

- `D0 = Q0'·(Q2·Q1)'`
- `D1 = Q2'·(Q1·Q0' + Q1'·Q0)` (XOR dựng từ AND/OR, dùng Q̄ sẵn có của FF)
- `D2 = Q2'·Q1·Q0 + Q2·Q1'·Q0'`

<div style="page-break-before: always"></div>

**Giải mã 4 nhóm LED** (bố trí 3×3, các chấm đối xứng đi theo cặp):

```text
  TL  .  TR        C  = chấm giữa                 = Q0'          (mặt 1, 3, 5)
  ML  C  MR        P1 = cặp chéo TL–BR           = Q2 + Q1 + Q0 (mặt 2–6)
  BL  .  BR        P2 = cặp chéo TR–BL           = Q2 + Q1·Q0   (mặt 4, 5, 6)
                   P3 = cặp giữa ML–MR           = Q2·Q0        (mặt 6)
```

| Mặt | n | C | P1 | P2 | P3 | Hình |
|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| 1 | 000 | 1 | 0 | 0 | 0 | ⚀ |
| 2 | 001 | 0 | 1 | 0 | 0 | ⚁ |
| 3 | 010 | 1 | 1 | 0 | 0 | ⚂ |
| 4 | 011 | 0 | 1 | 1 | 0 | ⚃ |
| 5 | 100 | 1 | 1 | 1 | 0 | ⚄ |
| 6 | 101 | 0 | 1 | 1 | 1 | ⚅ |

Các phương trình giải mã rút gọn bằng cách coi 110, 111 là tùy định (don't care). Mạch dùng 3 D-FF, 12 AND, 5 OR, 1 NOT (C lấy thẳng Q̄0); 7 LED đỏ cho mặt xúc xắc và 3 LED xanh Q0–Q2 để theo dõi. Công tắc có điện trở kéo xuống 10 kΩ, LED có điện trở 330 Ω.

## 60 lần tung và nhận xét tính ngẫu nhiên

**Đây là mô hình Python, không phải đo trên Velxio.** Clock giả định 5 kHz; mỗi lần tung người giữ nút ngẫu nhiên đều trong 0,30–1,50 s (seed 2353011), tức 1500–7500 cạnh clock; mỗi cạnh áp bảng chuyển trạng thái **đọc từ file `.vlx`**.

Chuỗi 60 lần: `525253111666632316143632355345433323424122526261525622321163`

| Mặt | 1 | 2 | 3 | 4 | 5 | 6 | Tổng |
|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| Số lần | 9 | 14 | 13 | 5 | 9 | 10 | 60 |
| Tỉ lệ | 15 % | 23 % | 22 % | 8 % | 15 % | 17 % | 100 % |

Kỳ vọng 10 lần/mặt. χ² = Σ(O − 10)²/10 = **5,20** < 11,07 (ngưỡng 5 %, 5 bậc tự do) → không bác bỏ giả thuyết phân bố đều. Độ lệch (mặt 4 chỉ 5 lần) là dao động bình thường với 60 mẫu.

Nhận xét: mạch hoàn toàn tất định; "ngẫu nhiên" đến từ thời gian giữ nút của người. Vì một lần giữ dài hơn rất nhiều chu kỳ đếm (≥ 1500 vòng qua 6 mặt) và sai lệch thời gian bấm của người (hàng chục ms = hàng trăm xung) lớn hơn nhiều chu kỳ 6 xung, kết quả gần đều. Nếu clock quá chậm (vài Hz) người chơi có thể canh được mặt. Velxio với CLK gạt tay không tạo được tính ngẫu nhiên này: 60 lần tung trên Velxio chỉ nên dùng để kiểm hiển thị.

## Kiểm chứng

```bash
python3 tools/gen_a03.py A03-xuc-xac/A03-xuc-xac.vlx
```

Script lưu `.vlx` rồi dùng `vlx_extra.Circuit` đọc lại file:

- 8 trạng thái × ROLL × 4 kiểu CLK (0→1, 1→1, 1→0, 0→0) = 64 trường hợp, cộng 24 trường hợp ROLL đổi khi CLK đứng yên: **88/88 PASS**. Ghi nhận: ROLL 0→1 lúc CLK = 1 tạo một cạnh trên CLKg (đúng bản chất clock có cổng).
- 6/6 mặt: tập LED sáng đúng hình chấm; chỉ 4 tín hiệu điều khiển.
- Duyệt khả đạt từ 000 với mọi chuỗi CLK/ROLL: chỉ n = 0…5 (mặt 1–6). 110, 111 về 000 sau 1 cạnh.

## Khác biệt mô phỏng/thực tế và điều chưa kiểm

- Mô hình logic 0/1, không trễ cổng; xung cụt của clock có cổng chỉ phân tích lý thuyết.
- **Đã chạy trên Velxio thật (2026-11-10)**: nạp `.vlx` xong Q = 000, chỉ LED C sáng (mặt 1). ROLL = 1 và 6 nhịp CLK cho mặt 2 → 3 → 4 → 5 → 6 → 1 đúng hình chấm (ảnh `img/A03_mat1.png` … `A03_mat6.png`); ROLL = 0 rồi 3 nhịp CLK: giữ mặt 1. Lưu ý: nạp lại cùng file sau khi đã chạy thì FF giữ trạng thái cũ, cần reload trang rồi mở lại để về 000.
- 60 lần tung là mô phỏng Python; không lặp 60 lần trên Velxio (video chỉ quay chu kỳ 6 mặt và ca giữ).

## Hình chụp Velxio

![Toàn mạch A03 trên Velxio](img/A03-canvas.png)

| Mặt 1 | Mặt 2 | Mặt 3 |
|---|---|---|
| ![](img/A03_mat1.png) | ![](img/A03_mat2.png) | ![](img/A03_mat3.png) |
| **Mặt 4** | **Mặt 5** | **Mặt 6** |
| ![](img/A03_mat4.png) | ![](img/A03_mat5.png) | ![](img/A03_mat6.png) |

## Video demo

[Video demo local](video/A03-demo.mp4) — 40,90 s, H.264, 1710×846, seed 140301. Quay mô phỏng Velxio thật: mặt 1 lúc nạp, ROLL = 1 rồi 6 nhịp CLK đi 2, 3, 4, 5, 6, 1 với LED chấm và Q2 Q1 Q0 đúng bảng mặt; ROLL = 0 rồi 3 nhịp CLK giữ mặt 1. Con trỏ di chuyển gần thẳng, dừng rồi mới gạt; 20 lượt gạt 530,3–855,3 ms (mốc 855,3 ms là lượt gạt tại chỗ, không di chuyển); không popup Wire. Video chỉ lưu local, không đưa vào repo.
