# cycliccoin-lab

Đua đồng xu độc lập và chu trình thắng thua, theo hướng bài "Which coins
admit cyclic races?" của Søren Riis (arXiv:2612.33153, nộp 20/12/2026).
Chỉ đọc abstract nên đây là tái dựng tường minh: hai người chơi tung hai
đồng xu độc lập cùng độ lệch p = P(1), mỗi người chờ từ nhị phân của
mình; A thắng B khi P(T_A < T_B) > P(T_B < T_A), hoà khi hoàn thành
cùng một lượt tung. *Profile* của một từ ghi (độ dài, số bit 1) của mọi
tiền tố đồng thời là hậu tố (mọi border, kể cả từ đầy đủ). Abstract báo
độ dài chung tối thiểu cho chu trình 3–6 profile là 16, 22, 28, 32 và
census máy tính tới 33 bit cho thấy mọi từ cùng độ dài trong chu trình
có cùng số bit 1. Lab kiểm chứng cơ chế ở quy mô nhỏ bằng số học chính
xác và tái lập một chu trình độ dài 16 tường minh. Thư viện chuẩn
thuần, không phụ thuộc ngoài.

## Công thức profile

Phân phối thời gian chờ chỉ phụ thuộc profile. Với a_b = 1/P(tiền tố
border b):

- E[z^T] = 1 / (1 + (1 − z)·Σ_b a_b·z^(−|b|))
- E[T] = Σ_b a_b
- Var(T) = E[T]² − 2·Σ_b |b|·a_b + E[T]

Ba công thức khớp tuyệt đối với oracle giải hệ phương trình automaton
KMP trực tiếp (Fraction): trung bình/phương sai 0 lệch trên 128/128 từ
dài 7 ở p = 1/3 và 2/5; hàm sinh xác suất 0 lệch trên 64/64 từ dài 6.
Đua cũng chỉ phụ thuộc profile: 64 từ dài 6 đua với một đối thủ cố định
cho đúng 27 kết quả phân biệt theo 27 profile, 0 lệch.

## Phát hiện chính (benchmark 8 bảng, test 19 ca)

- **Profile ít hơn từ rất nhiều.** Số profile phân biệt theo độ dài
  n = 1..16: 2, 3, 6, 10, 18, 27, 42, 62, 94, 128, 180, 242, 338, 440,
  586, 743 (so với 65536 từ ở n = 16; nhóm profile lớn nhất chứa 3698
  từ). Profile đúng một border riêng ở n = 16 có 168 lớp.
- **Không chu trình nào ở quy mô nhỏ, trên lưới độ lệch đã quét.** Giải
  đấu đầy đủ giữa mọi profile cùng độ dài n = 5..9 tại p ∈ {1/2, 1/3,
  2/5, 1/4} (n = 9 tại hai giá trị) cho 0 chu trình 3 ở mọi cấu hình;
  trộn độ dài ≤ 6 (64 profile) tại 5 độ lệch kể cả p = 1/10 cũng 0.
  Đây là quét hữu hạn trên lưới p, không phải chứng minh cho mọi p —
  nhưng khớp ngưỡng tối thiểu 16 của abstract.
- **Đồng xu công bằng hoà theo độ dài border.** Tại p = 1/2 trọng số
  profile chỉ phụ thuộc độ dài border, nên các profile cùng tập độ dài
  border có phân phối chờ giống hệt và hoà tuyệt đối: n = 8 có 173 cặp
  hoà trong 62 profile, n = 12 có 1333 cặp hoà tổ hợp trong 242
  profile. Chỉ cần p ≠ 1/2 là mọi cặp tách nhau (0 cặp hoà ở mọi
  p ≠ 1/2 đã quét, biên thắng nhỏ nhất ~8,5×10⁻⁵ ở n = 9, p = 2/5) —
  khớp khẳng định abstract rằng vài đồng xu lệch sắp xếp mọi profile
  nghiêm ngặt.
- **Thứ tự trung bình chờ gần như quyết định, nhưng không hẳn.** Hầu
  hết cặp thắng thua theo E[T] nhỏ hơn, nhưng có vi phạm lẻ tẻ: từ toàn
  0 thắng dù trung bình lớn hơn (n = 8, p = 2/5: 00000000 thắng
  00010001 dù E[T] = 146,34 so với 145,53; tổng cộng 1–2 vi phạm mỗi
  cấu hình n = 5..8 ở p lệch). Cụm hoá thời gian chờ (phương sai lớn)
  giúp thắng đua độc lập dù trung bình thua.
- **Penney cùng dãy thì chu trình ngay ở độ dài 3.** Trên một dãy
  chung, 110 > 100 > 001 > 011 > 110 với xác suất 2/3, 3/4, 2/3, 3/4
  (chính xác Fraction). Cùng bốn từ đó đua độc lập ở p = 1/2 hoà tuyệt
  đối từng cặp (cùng một border độ dài 3): tính không bắc cầu của
  Penney đến từ tương quan trong cùng dãy, không phải từ phân phối chờ.
- **Chu trình độ dài 16 tường minh, trong khoảng p rộng ~2×10⁻¹⁴.**
  Ba profile một border riêng, cùng 6 bit 1: ((6,1),(16,6)),
  ((5,2),(16,6)), ((4,3),(16,6)) — ví dụ từ 0000011111000001,
  0001100001100011, 0111000000000111. Trọng số border riêng của chúng
  là 1/(p·q⁵), 1/(p²·q³), 1/(p³·q), bằng nhau tuyệt đối tại độ lệch
  vàng p₀ = 1/φ² ≈ 0,3819660113 (vì q² = p), nên ba trung bình chờ
  trùng nhau tại p₀ và thứ tự thắng tại đó theo độ dài border ngắn
  thắng. Ba điểm biên thắng bằng 0 nằm tại p₀ + δ với δ ≈
  −4,311851639×10⁻⁶, −4,311851617×10⁻⁶, −4,311851505×10⁻⁶ (chia đôi
  Decimal 50 chữ số); giữa hai điểm đầu, dấu biên thắng tạo chu trình
  (4,3) > (6,1) > (5,2) > (4,3). Tại điểm chu trình
  p = 0,38196169939847715… ba biên thắng là 5,24×10⁻¹⁷,
  2,70×10⁻¹⁷, 2,63×10⁻¹⁶ — kiểm chứng Decimal 50 và 80 chữ số khớp
  nhau tới ~35 chữ số. Ngoài khoảng hẹp đó thứ tự là bắc cầu cả hai
  phía. Chu trình tồn tại nhưng mỏng tới mức đo độ lệch thực tế không
  bao giờ chạm được: đó là cái giá của độ dài tối thiểu 16.
- **Float64 nói dối ở độ lệch cực đoan.** Tại p = 0,05, hai từ dài 16
  có thời gian chờ trung bình ~10¹³: biên thắng thật −4,19×10⁻¹⁴
  (Decimal) nhưng giải hệ tuyến tính float64 cho +2,74×10⁻⁶ — sai dấu
  và lớn hơn bảy bậc độ lớn. Quét chu trình bằng float ở vùng này tạo
  chu trình giả; mọi khẳng định dấu ở biên thắng dưới ~10⁻⁹ trong lab
  đều qua Decimal.

## Chạy

```bash
python3 -m unittest discover -s tests   # 19 test, ~4,5 giây
python3 -m benchmarks.bench             # 8 bảng, ~107 giây
```

## English summary

Exact reconstruction of independent-coin word races following the
abstract of Riis (arXiv:2612.33153): each player tosses their own coin
of bias p and waits for their binary word; A beats B when
P(T_A < T_B) > P(T_B < T_A). The waiting-time distribution depends only
on the border profile, with closed forms for the pgf, mean and variance
verified exactly (Fraction) against KMP-automaton oracles. Distinct
profiles number 743 at length 16 (vs 65536 words). Full tournaments over
all equal-length profiles up to n = 9 and mixed lengths up to 6 show no
3-cycles on the scanned bias grid; at p = 1/2 ties are exactly the pairs
sharing border lengths (173 tied pairs at n = 8), while any scanned
p ≠ 1/2 separates every pair. Mean waiting time almost always decides
the race, with rare violations where the all-zero word wins despite a
larger mean. Same-sequence Penney races cycle already at length 3
(110 > 100 > 001 > 011 > 110 with probabilities 2/3, 3/4, 2/3, 3/4),
while the same words tie exactly in independent races. An explicit
length-16 cycle is verified in Decimal arithmetic: profiles
((6,1),(16,6)), ((5,2),(16,6)), ((4,3),(16,6)) have equal border
weights at the golden bias p = 1/phi^2, and in a p-interval of width
~2e-14 the margins (order 1e-16) form the cycle
(4,3) > (6,1) > (5,2) > (4,3). Float64 linear algebra is shown to
return margins wrong in sign and by seven orders of magnitude at
extreme bias, so all tiny-margin sign claims use Decimal arithmetic.
