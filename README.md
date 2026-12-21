# Affina · Dashboard Doanh thu & Hợp đồng

Dashboard điều hành (1 file HTML, có đăng nhập bằng mật khẩu, dữ liệu được mã hóa AES-GCM).

## Cấu trúc
```
dist/affina_dashboard.html   <- FILE ĐỂ ĐƯA LÊN WEB (đã mã hóa, cần mật khẩu)
src/template.html            <- giao diện + toàn bộ logic (HTML/CSS/JS, dùng Chart.js từ CDN)
src/hr_map.py                <- đọc Excel phân cấp ĐÚNG (nhanvien_phancap.xlsx), tạo nhãn 'Tên (Chức danh)'
src/affina_mapping.py        <- MAPPING (chỉ còn dùng làm dự phòng) chức danh -> Cấp 1/2/3 + quy tắc gán bù (sửa mapping tại đây)
src/prep.py                  <- đọc dữ liệu đã xử lý của repo gốc, làm sạch + nén thành build/data.js
src/build.py                 <- ghép template + dữ liệu, mã hóa bằng mật khẩu, ra dist/
assets/login_logo.png        <- logo màn hình đăng nhập
docs/DINH_NGHIA.md           <- định nghĩa chỉ số & quy tắc tính
```

## Cách cập nhật số liệu
1. Chạy pipeline của repo gốc `affina-dashboard-main` để có `data.json`, `agents.json`, `meta.json`
   (build_chocap.py → gen_data.py → gen_agents.py; đặt biến `AFFINA_RAW` trỏ tới thư mục dữ liệu thô).
2. Từ thư mục dự án này:
```
pip install cryptography pillow
AFFINA_REPO=/duong/dan/affina-dashboard-main AFFINA_HR=/duong/dan/nhanvien_phancap.xlsx python src/prep.py
python src/build.py "<MAT_KHAU>"
```
Chỉ sửa giao diện (không đổi số liệu): `python src/build.py --keep-data` (giữ nguyên khối dữ liệu đã mã hóa và mật khẩu hiện tại).
3. Đưa `dist/affina_dashboard.html` lên hosting tĩnh (cần internet để tải Chart.js và font).

## Lưu ý bảo mật
- Mật khẩu chỉ bảo vệ ở phía trình duyệt: dữ liệu được mã hóa, nhưng không giới hạn số lần đoán. Dùng mật khẩu dài.
- `build/plain_UNENCRYPTED.html` và `build/data.js` chứa dữ liệu CHƯA mã hóa (có tên đại lý/quản lý): không đưa lên web, không chia sẻ rộng.

## Cập nhật tăng dần hằng ngày (từ 09/12/2026)
`build/base_D.json` = số liệu đã xử lý đến 30/11 (giữ nguyên, KHÔNG sửa). Mỗi ngày:
```
python src/update_delta.py <thu_muc_Data_json> <thu_muc_Dashboard_Van_raw> nhanvien_phancap.xlsx
python src/build.py "<MAT_KHAU>"
```
- `update_delta.py` thêm: (1) đơn online mã sale số sau 30/11 từ file payment; (2) kênh ABBank (mã sale 'E…') từ payment, nhóm "Đối tác – ABBank", Cấp 1 = "ABBank – Chưa phân cấp", Cấp 2 = chi nhánh, Cấp 3 = chi nhánh / phân khúc (file nhân sự ABBank chưa có quản lý trực tiếp); (3) đơn chờ cấp lấy lại từ `chocap_raw.xlsx`.
- Ngày chốt = ngày thanh toán lớn nhất trong file payment. Thanh trạng thái trên dashboard ghi rõ nguồn nào đến ngày nào (`D.note`).
- Hạn chế hiện tại: đơn offline/SME và tên sản phẩm của đơn mới sau 02/12 cần `capdon.xlsx` cập nhật; tái tục (tab Tái tục) chưa cập nhật từ 30/11.

## Phân quyền Cấp 1/2/3 (từ 09/12/2026)
Mỗi người có **gói dữ liệu riêng**, tất cả gộp trong **1 file** `dist/d_<mã>.pack` (mục lục nhúng trong `index.html`), mã hóa AES-GCM bằng mật khẩu của chính họ (PBKDF2 310.000 vòng). Người dùng đăng nhập bằng **Mã nhân sự (mã code sale) + mật khẩu**; trình duyệt chỉ tải và giải mã gói của mình nên không thể xem team khác (dữ liệu team khác không nằm trong file).
- Phạm vi: các dòng mà người đó nằm trong chuỗi Cấp 1/2/3 (Cấp 1 thấy cả nhánh, Cấp 2 thấy các Cấp 3 trực thuộc, Cấp 3 thấy team mình). Tài khoản `admin` (Ban lãnh đạo) xem toàn bộ, gồm kênh ABBank.
- Build: `python src/update_delta.py ...` -> `python src/build_perm.py nhanvien_phancap.xlsx` -> chỉ cần đưa **2 file** `dist/index.html` + `dist/d_<mã>.pack` lên hosting/GitHub (cùng một thư mục, xóa file `.pack` cũ nhất). Không mở trực tiếp file html từ ổ đĩa (trình duyệt chặn tải gói dữ liệu).
- Mật khẩu: tạo ngẫu nhiên lần đầu, **giữ nguyên ở các lần build sau** (lưu ở `credentials/users.json`). Danh sách gửi cho từng người: `credentials/danh_sach_tai_khoan.xlsx`. KHÔNG đưa thư mục `credentials/` và `build/` lên web.
- Thêm người mới: có trong Excel phân cấp và có dữ liệu thì build tự tạo tài khoản. Thu hồi: người bị xóa/mất dữ liệu không còn gói mới (gói đã tải về máy họ vẫn có thể còn; muốn vô hiệu hẳn thì xóa mục đó trong `users.json` để lần build sau cấp mật khẩu mới).
- Đặt mật khẩu admin riêng: `AFFINA_ADMIN_PW="..." python src/build_perm.py ...` (lần tạo đầu).
- Giới hạn: so khớp theo tên (dữ liệu cũ chỉ lưu tên). Hai người trùng tên sẽ thấy dữ liệu gộp; danh sách tài khoản có cột Ghi chú cảnh báo. Quản lý Cấp 1 ABBank chưa có trong Excel nên chỉ admin xem ABBank.

## Đưa lên GitHub (chỉ 2 file mỗi lần cập nhật)
1. Mỗi lần build, `dist/` có `index.html` và `d_<mã>.pack` (mã = thời điểm build). Script giữ lại 1 bản pack trước đó.
2. Trên GitHub: Add file > Upload files > kéo **index.html** và **d_<mã mới>.pack** vào thư mục gốc repo > Commit. Sau đó xóa file `d_….pack` **cũ hơn** (mở file > biểu tượng thùng rác). Nên để lại 1 bản trước đó vài phút cho tới khi trang mới hoạt động rồi hãy xóa.
3. Dùng git: `git add index.html d_*.pack && git commit -m "cap nhat" && git push` (nhớ `git rm` pack cũ).
4. Mỗi pack ~1,5 MB mã hóa, không nén được nên lịch sử git tăng khoảng 1,5 MB/lần. Nếu muốn lịch sử gọn: dùng nhánh `gh-pages` và `git push -f` một commit duy nhất, hoặc xóa lịch sử vài tháng một lần.
5. Repo có `.gitignore` đã loại `credentials/`, `build/`, `*.xlsx`: không đưa mật khẩu và dữ liệu chưa mã hóa lên GitHub.

## Tab "Danh sách HĐ" (từ 10/12/2026)
Danh sách từng hợp đồng theo **đúng bộ lọc và kỳ báo cáo đang chọn** (Tháng báo cáo hoặc Lũy kế năm), gồm cả đơn Online (trong App) và **Offline (cấp tay)** để người quản lý đối chiếu, vì Affina Pro chỉ có đơn online.
- Cột: ngày thanh toán, số HĐ, người được BH, sản phẩm, phí, nguồn (Online/Offline), trạng thái (đã cấp / chờ cấp), kênh, người bán, VCD/BDD/BDM, nhà BH. Có tìm kiếm, sắp xếp theo cột, phân trang 100 dòng, **Xuất CSV** (toàn bộ danh sách đang lọc), và lọc nhanh Tất cả / Online / Offline.
- Tổng phí của danh sách luôn khớp với KPI "Phí bảo hiểm" cùng bộ lọc (cùng một nguồn dòng dữ liệu). Mỗi dòng gộp các lần thanh toán của cùng hợp đồng trong tháng (có nhãn "n HĐ" khi gộp).
- Nguồn số HĐ: `capdon.xlsx` (ghép theo ngày + phí + sản phẩm: 15.365/15.556 dòng gốc), file payment (số HĐ nhà BH) và `chocap_raw.xlsx`. Doanh thu SME theo đợt thanh toán không có chi tiết hợp đồng nên hiện là dòng "Không có chi tiết HĐ". Đơn từ 03/12 chưa có tên người được BH và tên sản phẩm cho tới khi có `capdon.xlsx` mới.
- Phân quyền áp dụng như các tab khác: mỗi người chỉ thấy hợp đồng của team mình (dữ liệu hợp đồng nằm trong gói đã mã hóa của người đó).

## File cấp đơn Offline mới nhất (từ 11/12/2026)
`python src/update_delta.py <Data_json> <Dashboard_Van_raw> nhanvien_phancap.xlsx "Danh sách cấp đơn Offline (PTI).xlsx"` (tham số thứ 4 là file cấp đơn nhiều sheet).
- Đọc các sheet Sức khỏe, Du lịch, Bao hiem oto, BHYTBHXH, Thông tin cấp Bảo hiểm xe máy; lấy đơn có ngày thanh toán sau ngày chốt của số liệu gốc (30/11) và **không quá ngày chốt chung** (ngày lớn nhất trong file payment). Đơn trùng số HĐ với payment thì dùng dòng của file cấp đơn (đủ sản phẩm, người được BH).
- Tên sản phẩm, loại BH, nhà BH được quy đổi theo cách dashboard đã dùng cho dữ liệu cũ (học từ các dòng đã ghép). Tên chưa quy đổi được hiển thị "(Chưa xác định)" và được in ra khi chạy.
- Đơn cũ (≤30/11) có trong file mới nhưng chưa có trong số liệu gốc **không tự cộng** để tránh tính trùng; script chỉ báo số lượng cần rà (xem báo cáo).
- Không truyền tham số thứ 4 thì chạy như trước.

## Ngày chốt và file `contract` (từ 11/12/2026)
- **Ngày chốt = min(ngày lớn nhất trong file payment, HÔM QUA giờ Việt Nam).** Mọi dòng của ngày hôm nay (số dở dang) bị cắt, kể cả khi file được xuất sau 0h.
- File `contract_—_hop_dong_online___offline_*.json` (nếu nằm trong thư mục Data): thêm các **hợp đồng Offline trong hệ thống** sau 30/11 chưa có trong số liệu (nguồn số HĐ nhà BH, phí phải thu, mã sale). Đơn Offline cũ (≤30/11) chưa có trong số liệu gốc chỉ được báo số lượng, không tự cộng. Tên khách hàng (Ten NMBH) **không** đưa vào dashboard.
- Các file mapping sản phẩm / quyền bán / đăng nhập trong gói Data chưa dùng (hợp đồng chưa có mã sản phẩm để ghép).

## Tuyển mới theo VCD (từ 11/12/2026)
- Bảng **Scorecard theo VCD** (tab Đội ngũ) có thêm cột **Tuyển mới tháng báo cáo, tháng trước và lũy kế năm** cho từng VCD, kể cả VCD có tuyển mới nhưng không nằm trong top 15 phí.
- **Tuyển mới = nhân sự Affina có tài khoản tạo trong tháng** (`Ngay tao TK` trong file sales_agent). `update_delta.py` rà lại 3 tháng gần nhất: sửa tháng tạo cho nhân sự đã có, thêm nhân sự mới chưa có (cấp theo Excel phân cấp, hoặc theo quản lý trực tiếp).
- **Nhân viên ABBank không tính vào Inforce / Tuyển mới / Active** của đội ngũ Affina (trước đây bị cộng nhầm, làm tuyển mới tháng 9–12 phình lên). Phí và hợp đồng của ABBank vẫn nằm đầy đủ ở các tab doanh thu và Danh sách HĐ.
- Chấm dứt (nghỉ việc) sau 02/12 chưa cập nhật vì file không có ngày chấm dứt.

## Định nghĩa Tuyển mới và Inforce (từ 11/12/2026)
- **Tuyển mới** = tài khoản nhân sự Affina được tạo trong tháng (`Ngay tao TK` trong sales_agent), **ký hay chưa ký hợp đồng đại lý đều tính** vì vẫn bán được. Không lọc theo trạng thái tài khoản.
- **Còn active (Inforce)**: đăng nhập gần nhất trong vòng **90 ngày (3 tháng)**. Quá 90 ngày không đăng nhập thì không còn active (tính chấm dứt). Chưa từng đăng nhập thì lấy ngày tạo tài khoản. Đổi số ngày: biến môi trường `AFFINA_INACTIVE_DAYS` khi chạy `update_delta.py`.
- Tính theo mốc cuối tháng (tháng hiện tại theo ngày chốt). Dữ liệu chỉ có ngày đăng nhập CUỐI, nên khoảng nghỉ giữa chừng trong quá khứ rồi quay lại không được tính.
- Nhân sự không có trong sales_agent giữ nguyên trạng thái cũ (52 người). Trạng thái tài khoản (Bị khóa, Chờ ký...) không ảnh hưởng.

## Phân loại kênh cho tài khoản mới chưa có trong Excel phân cấp (từ 11/12/2026)
Tài khoản mới tạo thường chưa có trong `nhanvien_phancap.xlsx`, trước đây bị xếp vào "H.O — chưa phân loại" nên kênh Core hiển thị tuyển mới = 0. Nay `update_delta.py` lấy kênh từ cột `Kenh` của sales_agent (Kênh AFFINA mới -> Core Agency, Kênh Affina_Neo mới -> Neo, Kênh AFFINA TSA mới -> CTV_TSA, Kênh AFFINA_Fieldman -> Fieldman; để trống -> Core Agency) và Cấp 1/2/3 bằng cách đi lên theo `Quan ly truc tiep` tới người đã có trong Excel phân cấp. Khi Excel phân cấp được cập nhật đầy đủ thì dữ liệu từ Excel được ưu tiên.

## Cập nhật 11/12 (bản v10)
- Bộ lọc VCD chỉ còn: Phạm Trường Khánh, Trần Thị Thùy An, Nguyễn Thị Hồng Loan. Bùi Thị Thủy Tiên chỉ hiển thị ở Cấp 2 (BDD) – sửa ở `VCD_KEEP` trong `src/template.html`.
- Phân cấp nhân sự mới (không có trong file HR) lấy theo chức danh `TITLE_TIER` + chuỗi quản lý `resolve()` trong `src/update_delta.py` (GĐKD CC = BDD, QLKD = BDM).
- Hợp đồng "chờ cấp" trùng số HĐ với dòng "đã cấp" sẽ bị loại để không tính 2 lần.

## Active theo đăng nhập (từ 14/12)
- Active tháng X = đại lý (đang Inforce) có đăng nhập tài khoản bán bảo hiểm ≥1 lần trong tháng X (tháng hiện tại: tính MTD đến ngày chốt). Team active = team có ≥1 nhân sự đăng nhập.
- Nguồn: file `theo_nhan_su ... ngay` (đưa vào thư mục data cùng các file khác; file `... thang` dùng để đối chiếu). Dữ liệu từ 01/2026; các tháng trước đó (vd. so cùng kỳ T12/2025) vẫn tính theo "có ≥1 đơn" nên chưa so sánh được trực tiếp.
- Lưu ở `A[i][10]` = [tháng, ngày đăng nhập đầu tiên trong tháng, ...]; `lg0` = tháng bắt đầu có dữ liệu. Nếu thiếu file đăng nhập, dashboard quay về cách cũ.

## Bộ lọc chỉ theo tên người (14/12)
- Danh sách Cấp 1/2/3 ẩn các nhãn không phải người: chi nhánh ABBank, "… – Chưa phân cấp", "không rõ". Muốn xem ABBank dùng bộ lọc Kênh.
- Bùi Thị Thủy Tiên chỉ nằm ở Cấp 2 (BDD). VCD mới: Nguyễn Trọng Hiếu (0396527686, kênh Neo) – ghi đè chức danh ở `TITLE_OVR` trong `src/update_delta.py` + `VCD_KEEP` trong `src/template.html`; chưa có trong Excel phân cấp nên chưa có tài khoản đăng nhập. Nguyễn Trung Hiếu vẫn là BDM.

## Scorecard theo cấp & cây tổ chức thống nhất (14/12)
- Scorecard đổi theo ngữ cảnh: Admin/Ban lãnh đạo (không lọc) = theo VCD; lọc VCD hoặc tài khoản VCD = theo BDD/SBDD; lọc BDD hoặc tài khoản BDD = theo BDM; tài khoản BDM = theo từng DSA/CTV (`SLV` trong `src/template.html`, `scope.tier` trong `build_perm.py`).
- Lỗi "+>999%": bản gốc (≤30/11) gắn VCD theo phân cấp cũ, đơn mới theo Excel phân cấp hiện tại nên cùng một đội bán nằm ở VCD khác nhau giữa các tháng. Đã đồng nhất: đơn mọi tháng theo cây HIỆN TẠI của đại lý bán (bước "đồng nhất cây tổ chức" trong `update_delta.py`).

## Hiển thị % tăng/giảm (15/12)
- Δ vượt ±500% (kỳ so sánh quá nhỏ) hiển thị "n/m" thay cho "+>999%" (hàm `tc` trong `src/template.html`).
- Dòng "Đã thanh toán, chưa cấp" (Báo cáo production) chỉ là ảnh chụp tại ngày dữ liệu, các tháng trước không có phần chờ cấp nên Δ vs LM / LYSM hiển thị "–".

## Gắn lại người bán chưa rõ (15/12)
- Dòng đơn lúc nạp chưa tìm được đại lý (VCD/quản lý chưa có trong dữ liệu gốc, tài khoản cũ có trong danh sách tài khoản) được gắn lại sau khi nạp xong danh sách tài khoản: đúng kênh (Neo/Core/…) và cây quản lý. Chỉ những dòng người bán trống hoặc tài khoản không có Kênh mới còn ở "H.O — chưa phân loại".
- "VPBank Neo" (1 đại lý, bán BHYT/BHXH) hiện là kênh riêng, chưa gộp vào Neo – chờ xác nhận.

## Định nghĩa Inforce / Active (15/12, theo ban lãnh đạo)
- **Inforce** = số tài khoản còn hoạt động: chưa bị khóa, nghỉ việc, xóa, từ chối (ký hay chưa ký, có hay không đăng nhập đều tính). Trạng thái lấy từ `sales_agent` (`BAD_TEXT`/`BAD_MA` trong `src/update_delta.py`); nhân sự nghỉ việc theo Excel phân cấp/dữ liệu gốc giữ nguyên. File không có ngày khóa nên tháng kết thúc = tháng đăng nhập cuối.
- **Active** = số người bán được ít nhất 1 HĐ trong tháng, theo bộ lọc đang chọn (quy tắc 90 ngày không đăng nhập và Active theo đăng nhập đã bỏ; dữ liệu đăng nhập vẫn lưu ở `A[i][10]`).

## Tab "Thi đua" (15/12)
- Template gồm 3 phần: **Hành trình Trung Quốc** (Giám đốc / Trưởng phòng / CVKD, Thông báo 693), **Ngắn hạn** (top phí tuần/tháng theo BDD/BDM/DSA — tính từ chính dữ liệu dashboard theo phạm vi từng người xem), **Hall of Fame**.
- Dữ liệu GĐ/TP lấy từ `build/contest693.json` (biến `AFFINA_CONTEST` để đổi đường dẫn); `build_perm.py` nhúng vào gói mã hóa của MỌI tài khoản (SĐT chỉ 4 số cuối). File sinh từ `contest/kpi_quanly.json` (cập nhật 09/12): n_dat70 = số tháng ≥70%, kpi_tb = TB 8 tháng T4–T11, đạt = ≥3 tháng ≥70% và TB ≥50%.
- **CVKD (`d693`) đang để trống**: cần `contest/build_contest.py` (repo affina-dashboard của chị Cúc) để tính điểm.
- Cập nhật KPI: thay `kpi_quanly.json`, tạo lại `contest693.json`, chạy lại `build_perm.py`.

## Thi đua giao diện v4 (15/12)
- Template = giao diện mới (CLB Tinh Hoa / Ngắn hạn / Hall of Fame, dòng "đang diễn ra", thi đua đã chốt) + hàm `ctPNG` banner TOP 3 (tím–vàng) giữ nguyên từ bản trước; logo nhúng sẵn trong hàm.
- Nội dung nhập tay: `build/thidua_tay.json` (đang diễn ra, vinh danh HR, đã chốt) → `D.ctm`. KPI GĐ/TP: `build/contest693.json`. CVKD vẫn trống tới khi có `build_contest.py`.
- Vinh danh tháng: 2 nút PNG riêng (Top 3 BDD / Top 3 BDM).

## Hiệu chỉnh MAPA Neo (16/12)
- Mã `0384969855` (CEO Phạm Trường Khánh – "đơn vị ảo" Ban điều hành, Core Agency, Chờ ký) bị tính thành VCD thứ 3 của Neo → loại khỏi nhân sự (`GHOST_CODES`). Neo còn 2 VCD: Phạm Trường Khánh, Nguyễn Trọng Hiếu.
- Quy ước thống nhất tháng nghỉ = tháng đăng nhập cuối (người nghỉ có lần đăng nhập cuối T11 → chấm dứt tính ở T11, không phải T12). Neo T12: chấm dứt 0 ở mọi cấp.
- Huỳnh Ngọc Viễn (0982753236) = BDD (TITLE_OVR).

## Tab "Nhịp theo ngày" (16/12)
- Lịch nhiệt kiểu GitHub: Phí BH / Số HĐ / Tuyển mới theo ngày; theo đúng bộ lọc + tháng đang chọn.
- 3 phần: lịch tháng (cột = tuần, hàng = thứ); biểu đồ thứ trong tuần; bản đồ nhiệt 12 tháng × ngày 1–31 (màu chuẩn hóa theo từng tháng) + tỷ trọng đầu/giữa/cuối tháng + 3 ngày mạnh nhất (chỉ tính tháng đã đủ ngày).
- Tuyển mới theo ngày dùng `A[i][11]` = ngày bắt đầu (Excel phân cấp / `Ngay tao TK` của sales_agent), chỉ khi cùng tháng với `A[i][7]`.
- Màu dùng `--ac` của dashboard (color-mix) nên tự đổi theo chế độ sáng/tối.

## Danh sách HĐ – đối chiếu file contract đầy đủ (16/12)
- File contract 16:16 (20 MB, 42.505 HĐ) thay file cắt cụt trước đó (401 KB). Đối chiếu: mọi HĐ Online ĐÃ THANH TOÁN đều có trong danh sách (Hủy/Khác(5) không tính doanh thu); các HĐ 'Chưa có số GCN' (5.040) / 'Khác (7)' (1.432) KHÔNG có giao dịch thanh toán nên không vào doanh thu.
- Cột 'Người được BH' = MÃ KH ẩn danh (băm tên NMBH): điền cho 100% dòng Online/Offline có số HĐ; đã thay cả tên thật còn sót ở đơn Offline.
- Còn thiếu: Sản phẩm/Nhà BH của đơn ABBank (file contract & payment không có mã sản phẩm); Số HĐ của đơn SME theo đợt (không có số HĐ).

## Sản phẩm cho đơn ABBank / không kênh (16/12)
- File 'doanh số theo kênh × sản phẩm' (16:49) cho thấy kênh '(Không kênh) source 2' = 26.782 HĐ An Bình Phát Lộc + 384 HĐ bảo hiểm sức khỏe người vay vốn (OPES); 'source 6' = 1.713 HĐ An Bình Phát Lộc. Tổng khớp 100% số HĐ 'Đã cấp' trong file contract.
- `update_delta.py::_abprod`: đơn payment có Ma HD Affina trong contract, không Channel ID: source 6 → An Bình Phát Lộc; source 2 → phí >10tr = người vay vốn, còn lại = Phát Lộc (SUY LUẬN theo mức phí, đúng ~99,9%). Nhà BH = OPES.
- Kết quả: 30.420/30.423 dòng ABBank có sản phẩm; "(Chưa xác định)" toàn bộ còn 623/46.360 dòng.

## Cập nhật 17/12/2026 (asof 16/12)
Downloads.rar 17/12: payment/sales_agent/theo_nhan_su ngày/renewal/capdon/contract/channel/offline mới; thiếu theo_nhan_su tháng + tong_quan → dùng lại bản 15–16/12. T12 = 12,56 tỷ / 5.230 HĐ. Không đổi logic.

Cập nhật 17/12 (lần 2): thêm đủ theo_nhan_su ngày/tháng, tong_quan, renewal mới (09:03). Số liệu doanh thu không đổi; đăng nhập T12 319.

## 17/12 — Thiết kế lại Danh sách HĐ
Dạng thẻ (mặc định, chữ lớn: sản phẩm, tên khách, phí, trạng thái; thông tin phụ nhạt) + dạng bảng. Hiện TÊN khách theo yêu cầu sếp (K[i]=[soHĐ,tên,'M'=người mua|'D'=người được BH]) — đảo quyết định ẩn danh trước đó; dữ liệu nằm trong gói mã hóa theo phân quyền. Class CSS dùng tiền tố hdk* (tránh trùng .lc của shell đăng nhập).

## 17/12 — Thi đua thiết kế lại
Tab Thi đua đứng trước Nhịp theo ngày; 3 ô chế độ (CLB Tinh Hoa / Xếp hạng nhanh / Hall of Fame); thẻ KPI màu + thanh tiến độ; nhãn cấp BDD (Giám đốc) / BDM (Trưởng phòng) / DSA/CTV (CVKD); Xếp hạng nhanh có Ngày|Tuần|Tháng + chọn ngày + xếp theo Phí|Số đơn.

## 17/12 — Làm đầy sản phẩm (624 → 36 dòng chưa xác định)
(a) tra theo số HĐ trong Excel cấp đơn + quy đổi BHXM/ô tô/BHYTTN; (b) đơn Online trong contract: giá theo mã SP (file channel) × quyền bán theo Channel ID, nhận khi ra đúng 1 sản phẩm; (c) dãy số HĐ (tiền tố) của các đơn đã biết sản phẩm (>=5 đơn, >=97%) + AFFBHXH/AFFBHYT.

## 17/12 — Thi đua gộp: 2 chế độ (CLB Tinh Hoa | Vinh danh & Xếp hạng); bỏ icon/emoji; bỏ nhãn Giám đốc/Trưởng phòng (dùng BDD/BDM/DSA-CTV); xếp hạng chỉ tính nhân sự bán (loại ABBank, nhãn tổng hợp, CEO).

## 17/12 — Suy luận sản phẩm theo mức phí: 28 dòng gắn cờ KD[i][3]=1, hiển thị nhãn 'suy luận' trong Danh sách HĐ (thẻ/bảng/CSV). Còn 8 dòng chưa xác định.

## Đối soát và Loss report (nhánh lucas/doi-soat-loss-report)
Chạy thêm 1 bước giữa cập nhật và build:
1. `python src/update_delta.py ...` (như mọi khi)
2. `python src/doi_soat.py`  ← áp danh sách sửa trong `build/doi_soat.json`: bỏ dòng tính trùng, thêm đơn thiếu, sửa ngày/tháng; chạy lại nhiều lần không cộng trùng; đơn đã có trong dữ liệu (kể cả ở ngày khác) thì bỏ qua
3. `python src/build_perm.py nhanvien_phancap.xlsx`

Trang **Loss report** chỉ hiện với tài khoản admin. `build/doi_soat.json` không chứa tên khách.
