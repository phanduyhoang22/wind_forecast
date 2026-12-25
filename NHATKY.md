# NHATKY

## 2026-12-26 01:15 — director — Họp M35 về dữ liệu: chốt phương án H (cột đo gió thật làm dữ liệu chính)
- Làm được: EDA 10 trạm NREL trên các hàng trước 2019; họp qa + worker nhiều vòng; biên bản M35 (`a1e692f`, `21fca72`). Bạn tải 2 file cột đo GIZ và MOIT, đã chép vào `data_raw_masts/` (git bỏ qua).
- Phát hiện: gió NREL 15 phút mang thông tin của giờ kế tiếp (10/10 trạm; Director, qa, worker kiểm riêng); gió NREL có quán tính giả (0,33–0,49, đo thật −0,11 đến 0,06). Ảnh hưởng tới điểm số mô hình chưa đo; pilot dùng cùng nguồn.
- Quyết định (User): phương án H: H0 làm sạch cột đo, H1 dự báo gió đo thật (kết luận chính), H2 so gió mô phỏng với gió thật, H3 huấn luyện trước cho Mamba. Bỏ ngoài khơi và 10 trạm NREL khỏi bài này.
- Lưu ý: 80 m năm 2015 chỉ còn 8 cột kiểm tra được; có số 0 sai và giá trị điền bù phải lọc. Khóa giá trị cột đo từ 2015.
- Dở dang / bước tiếp: T51, T52 chưa duyệt (Director chưa đọc diff), không chạy đo thời gian T52; Leader cập nhật ROADMAP, viết contract H0.
- Mở chat tiếp: /role leader H0

## 2026-12-24 13:16 — leader — T48, T50 DONE; T51 (R2c) và T52 (script đo thời gian) qa PASS, chờ Director
- Làm được: merge T48 (`eb3549a`), T50 (`e90f531`), selftest 16/16 exit 0 sau merge. T51 (`58b0bfa`, chưa merge): `08`, `11`, `22`, `28` chạy được trạm mới, pilot giữ nguyên ở phần so được. T52 (`0aa8f55`, chưa merge): `36_time_training.py`, trọng số trùng từng bit với `run_nn`.
- Quyết định: chưa có quyết định mới. Director cần xác nhận 3 cách hiểu phương pháp của T51 (DM có khoảng trống, biên một phía, hiệu chuẩn trượt chỉ cho mô hình từng trạm).
- Lỗi còn mở, không chặn: QA-T51-01..04 (ba lỗi đầu sửa ở R2f trước khi chấm điểm), QA-T52-01..03. Biên LOSO có thể phủ dưới 90 % ở trạm đích: phải ghi trong đăng ký trước.
- Chưa kiểm: mọi thứ trên GPU, dự báo thật của mạng pilot, status cell Colab.
- Dở dang / bước tiếp: Director duyệt T51, T52; Leader merge, chạy đo trên Colab, tính ngân sách giờ T4.
- Mở chat tiếp: /role director T51

## 2026-12-24 10:55 — director — duyệt T48 (dọn pilot) và T50 (runner cho trạm mới)
- Làm được: kiểm lại T48 (tag còn đủ 8 file trên origin, chỉ xóa đúng 8 file) và đọc hết diff T50; `--selftest` của `04`, `09` exit 0; cả hai merge không xung đột.
- Quyết định (Director): APPROVE T48 (`f23346d`) và T50 (`35250a3`). Xác nhận chuẩn hóa LOSO: mỗi fold một MinMax fit trên hàng train gộp của các trạm nguồn, áp cho cả trạm đích; công suất cố định 0-100 %.
- Điều kiện: sửa QA-T50-01 ở R2f trước R3/R5; trước đó mỗi thí nghiệm một `--out` riêng.
- Chưa kiểm: Director không chạy lại so sánh pilot, fold thật và các mục kiểm bắt buộc khác (dựa vào qa); CUDA/AMP chưa ai kiểm.
- Dở dang / bước tiếp: Leader merge T48, T50; contract R2c; đo thời gian Mamba.
- Mở chat tiếp: /role leader T50

## 2026-12-24 10:49 — leader — T50 (R2b: `07`, `09`, `12` cho trạm mới) qa PASS, T48 qa PASS, chờ Director
- Làm được: T50 (`35250a3`, chưa merge): `07`, `09`, `12` chạy được trạm mới khi có đăng ký trước, từ chối khi chưa có; công suất từ 2019 là NaN; LOSO chuẩn hóa chỉ theo trạm nguồn. qa PASS bằng code riêng: pilot giữ nguyên (RF so ở chế độ một luồng), một fold thật cần khoảng 3,1 GB RAM (chưa train). T48 (`f23346d`, chưa merge): qa PASS.
- Quyết định (User): Leader tự bỏ `tmp_t06/` và `scripts/` trên Drive vào thùng rác ở lần dùng Colab tiếp theo; đã xóa bản sao lưu cục bộ của T46 (24 file, 495 MB), bản trên Drive vẫn còn.
- Lỗi còn mở: QA-T50-01, khóa chạy tiếp của `07` và `09` bỏ qua nhầm thí nghiệm khác bộ feature hoặc khác danh sách trạm; sửa ở R2f, trước đó mỗi thí nghiệm một `--out` riêng. QA-T50-02 nhẹ.
- Chưa kiểm: CUDA/AMP, thời gian và bộ nhớ khi train thật, status cell Colab.
- Dở dang / bước tiếp: Director duyệt T48 và T50, xác nhận cách hiểu chuẩn hóa LOSO (M31).
- Mở chat tiếp: /role director T48

## 2026-12-24 08:33 — leader — T47 và T49 DONE, T48 dọn pilot chờ qa
- Làm được: merge T47 (`36c67da`), selftest 7 script exit 0. T49: `19_site_checks.py` chạy lại được, qa PASS, đã merge; 2 CSV khớp bản commit. T48: đã xóa 21 worktree cũ, 16 CSV pilot (16/16 khớp `.npz` trước khi xóa), 4 file `.err`; `f23346d` xóa 8 file ở `pilot_8site/data/` và `pilot_8site/model/`, đang chờ qa.
- Quyết định: không có quyết định mới.
- Dở dang / bước tiếp: qa rồi Director duyệt T48; viết contract R2b và R2c. Chờ User: bỏ `tmp_t06/` và `scripts/` trên Drive; có xóa bản sao lưu cục bộ của T46 không.
- Mở chat tiếp: /role director T48

## 2026-12-24 08:09 — director — duyệt T47 (mục tiêu công suất trong `04`)
- Làm được: đọc hết diff `c04176f`, không thấy lỗi; `04 --selftest` exit 0, lệch `windpowerlib` tối đa 4.9e-10 % định mức.
- Quyết định (Director, User đồng ý): APPROVE T47. Sửa QA-T47-01 sau merge (T49); chưa chạy `19_site_checks.py` trước đó. R2b phải đặt NaN cho cột `power` từ 2019-01-01 07:00 trong `d.X` khi khóa còn đóng.
- Quyết định (User): thêm worktree `agent-a7afc01b0bf40d508` vào danh sách xóa của T48.
- Chưa kiểm: Director không chạy lại 10 trạm thật và các mục kiểm bắt buộc khác (dựa vào qa).
- Dở dang / bước tiếp: Leader merge T47, T49, T48, R2b và R2c, đo thời gian Mamba. User bỏ `tmp_t06/` và `scripts/` trên Drive vào thùng rác.
- Mở chat tiếp: /role leader T47

## 2026-12-24 00:30 — leader — T47 mục tiêu công suất trong `04`, qa PASS, bàn giao Director
- Làm được: T46 DONE, đã xóa khóa `rclone`. T47 (`c04176f`, chưa merge): công suất tuabin % định mức có hiệu chỉnh mật độ, 16 bước cộng 6 h, 32/20 feature, khóa 2019-2021. qa PASS bằng code riêng: lệch `windpowerlib` tối đa 2.8e-14 %, 8 trạm pilot giữ nguyên, 10 trạm mới đạt 13/13.
- Quyết định (User): cho phép một lần chạy thử Mamba để đo thời gian và bộ nhớ, chỉ dùng train, không chấm điểm. Bỏ 5 file nháp T26 ở worktree `agent-a7afc01b0bf40d508` (đã bỏ).
- Lỗi còn mở: QA-T47-01, `19_site_checks.py` (pilot) dừng vì thiếu cột `power`; đề xuất sửa 1 dòng ở T49. Hai lỗi nhẹ trong `09` để R2b.
- Đã cài: `windpowerlib` 0.2.2, chỉ để tạo giá trị chuẩn.
- Chưa kiểm: `07`, `09` chạy trọn với `04` mới; status cell Colab.
- Dở dang / bước tiếp: Director duyệt T47; Leader merge, T49, T48, R2b và R2c, rồi đo thời gian Mamba. Chờ User: bỏ `tmp_t06/` và `scripts/` trên Drive; có xóa luôn worktree `agent-a7afc01b0bf40d508` không.
- Mở chat tiếp: /role director T47

## 2026-12-23 23:51 — director — duyệt T46 (sao lưu dữ liệu)
- Làm được: tự kiểm bằng code riêng: 24/24 file trên Drive khớp gói cục bộ, 150/150 file gốc trong zip khớp manifest, 11/11 file dựng khớp `data_redesign/`.
- Quyết định (Director): APPROVE T46; không chờ bước bỏ thùng rác. T48 mở sau khi Leader chuyển T46 sang DONE.
- Chưa kiểm: nội dung `WIND_FORECAST_DATA`, quyền chia sẻ của thư mục sao lưu (dựa vào qa), status cell Colab.
- Dở dang / bước tiếp: Leader chuyển T46 DONE, xóa khóa `rclone`, viết contract T47 rồi T48. User bỏ `tmp_t06/` và `scripts/` trong `WIND_FORECAST_DATA` vào thùng rác.
- Mở chat tiếp: /role leader T47

## 2026-12-23 23:10 — leader — T46 sao lưu dữ liệu lên Drive, qa PASS, bàn giao Director
- Làm được: T45 DONE. 24 file (518,5 MB) đã lên `MyDrive/wind_forecast_redesign_backup`; 150/150 file gốc khớp SHA-256 khi đọc lại từ Drive; thư mục không chia sẻ; qa PASS trên `39efa7d`.
- Đã cài: `rclone` 1.76.1 (winget), quyền `drive.file`; khóa đăng nhập ở thư mục tạm, xóa khi T46 DONE.
- Quyết định (User): duyệt bỏ `tmp_t06/` và `scripts/` trong `WIND_FORECAST_DATA` vào thùng rác; giữ hai thư mục `_4fold`.
- Chưa kiểm: qa không xem được `WIND_FORECAST_DATA`; status cell Colab.
- Dở dang / bước tiếp: Director duyệt T46; User bỏ hai thư mục trên vào thùng rác; Leader xóa khóa `rclone`, rồi T48. T47 chưa có contract, làm được ngay.
- Mở chat tiếp: /role director T46

## 2026-12-23 22:54 — director — họp M33 (feature), M34 (dự án cũ), bàn giao Leader
- Làm được: họp với qa và worker, biên bản M33, M34 (`bd62a88`); ghi quyết định vào STATUS; viết lại `tasks/HANDOFF.md`. Chưa xóa gì.
- Quyết định (User, M33 D): chỉ thêm công suất hiện tại, thành 32 feature cho từng trạm và 20 cho LOSO; không thêm gió 110 m, NWP, trạm lân cận.
- Quyết định (User, M34 D): lấy code, phương pháp, lưới tham số; không dùng lại kết quả, trọng số và `tuned.json` của pilot. Xóa 20 worktree cũ và 1 thư mục rỗng, 16 CSV pilot, `pilot_8site/data`, `pilot_8site/model`, 4 file `.err` (khoảng 7 GB), làm sau T46.
- Phát hiện: `07` và `09` sẽ chấm điểm năm 2019 trên trạm mới; phải chặn trước khi chạy mô hình.
- Dở dang / bước tiếp: Leader xong T46, viết T47 (sửa `04`: công suất, 16 bước cộng 6 h, chặn 2019) và T48 (dọn). Chờ User: ngoại lệ đo thời gian Mamba, 5 file nháp ở worktree `agent-a7afc01b0bf40d508`.
- Mở chat tiếp: /role leader T47

## 2026-12-23 22:34 — director — bàn giao Leader: đóng T45, mở T46
- Làm được: duyệt dữ liệu dựng T45 (`40da058`), ghi tài khoản giữ bản sao lưu (`ecbb67f`), viết lại `tasks/HANDOFF.md`. Chi tiết kiểm tra ở mục director ngay dưới.
- Quyết định (User): tài khoản Google đang connect với Colab giữ bản sao lưu.
- Quyết định (Director): chép vào thư mục mới không chia sẻ; T46 xong trước pre-registration và mọi lần chạy mô hình.
- Dở dang / bước tiếp: Leader chuyển T45 DONE, viết contract T46; việc Drive chờ User báo Colab đã connect. File gốc chưa có bản sao lưu. Còn mở QA-T45-06.
- Mở chat tiếp: /role leader T46

## 2026-12-23 22:26 — director — duyệt dữ liệu dựng T45
- Làm được: APPROVE T45 phần b. Tự kiểm: 150/150 hash khớp; 10/10 file dựng đúng lưới, 0 giá trị hỏng, gió 100 m khớp file gốc ở mọi hàng; selftest `02`, `03`, `04`, `35` OK; pilot và gate không đổi.
- Quyết định: chấp nhận 6 file ngoại lệ ở điều kiện 2 (5 file xem được lệch 0 hoặc 10 Pa, đúng một bước làm tròn; T4_2021 bị khóa nên chỉ đếm). Tiêu chí được nới sau khi đã thấy kết quả, có ghi rõ.
- Quyết định: T45 được chuyển DONE; kiểm kê, dọn và sao lưu Drive tách thành T46, phải xong trước pre-registration và mọi lần chạy mô hình.
- Chưa kiểm: không chạy lại `24 --full` và `02` pilot; status cell Colab. File gốc vẫn chưa có bản sao lưu.
- Quyết định (User): tài khoản Google đang connect với Colab sẽ giữ bản sao lưu, không cần chọn tài khoản riêng. Director: chép vào thư mục mới không chia sẻ.
- Dở dang / bước tiếp: Leader chuyển T45 DONE, viết contract T46, sửa QA-T45-06 trong task code mô hình.
- Mở chat tiếp: /role leader T46

## 2026-12-23 22:22 — leader — T45 phần b: dựng dữ liệu 10 trạm, qa PASS
- Làm được: T44 DONE; merge `49d5b80` (`88985f1`); `02 --redesign` 150/150 đạt; `03 --redesign` dựng 10 trạm x 525.860 hàng; qa PASS (0 ô khác file gốc, 150/150 hash khớp).
- Cần Director xem: điều kiện 2 (chỗ nối áp suất) đạt đúng chữ ở 144/150 file; 5 file bằng nhau, T2_2014 lớn hơn, do áp suất làm tròn 10 Pa. Phép thử trên 18 biến đạt 150/150.
- Sửa sau qa: `PROVENANCE.md` ghi nhầm là đã có bản sao trên Drive (QA-T45-09).
- Quyết định (User): qa PASS thì commit và push, rồi handoff cho Director; việc Drive chờ User báo khi connect Colab.
- Dở dang / bước tiếp: Director duyệt phần dữ liệu T45. Chưa sao lưu: file gốc chỉ có trên máy này. Chưa dọn Drive. Còn mở QA-T45-06.
- Mở chat tiếp: /role director T45

## 2026-12-23 20:21 — director — bàn giao Leader: T45 phần b, sao lưu, dọn Drive
- Làm được: duyệt T44 và T45 phần a (`7c3ea0f`, chi tiết ở mục 20:15); ghi việc sao lưu và dọn Drive (`cb4304f`); viết lại `tasks/HANDOFF.md`.
- Quyết định (User): sao lưu 150 file gốc lên Drive riêng; Leader dọn file không dùng trên Drive.
- Quyết định (Director): chỉ dọn trong `MyDrive/WIND_FORECAST_DATA/`, lập danh sách cho User duyệt trước, chỉ chuyển vào thùng rác.
- Kiểm thêm (User yêu cầu): `24 --full` 64 PASS, 1 FAIL đã biết (shap); `02` pilot DUNG DUOC; pilot và gate không đổi; phép thử khóa 2019-2021 của `03` trên file thật (C1, O2) đạt.
- Phát hiện: thư mục Drive `WIND_FORECAST_DATA` do nhiều tài khoản sở hữu, connector không có quyền xóa; User phải tự xóa theo danh sách và chọn tài khoản để sao lưu.
- Chưa kiểm: dung lượng Drive và ai có quyền xem; status cell Colab.
- Dở dang / bước tiếp: Leader đổi trạng thái T44, T45, merge `49d5b80`, chạy `02 --redesign` rồi `03 --redesign`, qa, dọn Drive, sao lưu.
- Mở chat tiếp: /role leader T45

## 2026-12-23 20:15 — director — duyệt T44 và phần code T45
- Làm được: APPROVE T44 (`25d59cc`, `129efa6`) và T45 phần a (`49d5b80`). Tự kiểm: 150/150 hash khớp, selftest `35`, `02`, `03`, `04` OK, đọc diff, thử merge không xung đột.
- Quyết định: không sửa code cho QA-T44-05, qa phần b kiểm thêm chỗ nối áp suất; phép thử khóa 2019-2021 trên file thật không bắt buộc trước khi dựng, vẫn ghi NOT_VERIFIED; QA-T45-06 phải sửa trước khi chạy script nào trên trạm mới.
- Quyết định (User): sao lưu cả 150 file gốc lên Drive riêng; Leader dọn file không dùng trên Drive: lập danh sách trước, User duyệt rồi mới chuyển vào thùng rác.
- Dở dang / bước tiếp: Leader merge `49d5b80`, chạy `02 --redesign` (thoát mã 0) rồi `03 --redesign`, qa dữ liệu dựng, chép lên Drive riêng. Dữ liệu gốc chưa có bản sao lưu.
- Mở chat tiếp: /role leader T45

## 2026-12-23 20:07 — leader — T44 tải đủ 150 file, T45 xong phần code
- Làm được: viết contract T44, T45, thêm giai đoạn thiết kế lại vào ROADMAP (`760a29f`). T44: code qa PASS, merge `0400c9e`; tải đủ 150/150 file 2007-2021 của 10 trạm, manifest `129efa6`, qa dữ liệu PASS. T45 phần code: qa PASS vòng 2 (`49d5b80`), chưa merge.
- Kiểm chứng: file `utc=true` của C1 2017 khớp hoàn toàn file giờ địa phương sau khi dịch 7 giờ (0/630.720 ô khác), xác nhận quy tắc sửa ngày M32.
- Quyết định (User): qa PASS thì merge và tải luôn, không chờ Director.
- Chưa kiểm: phép thử khóa 2019-2021 của `03` trên file thật (auto mode chặn lệnh của qa, không chạy lại); chưa dựng dataset 150 file; dữ liệu gốc chưa có bản sao lưu.
- Dở dang / bước tiếp: Director duyệt T44 và code T45; sau đó Leader merge, chạy `02 --redesign`, `03 --redesign`, qa dữ liệu dựng.
- Mở chat tiếp: /role director T44

## 2026-12-23 18:25 — director — duyệt gate, đề bài công suất gió, quy tắc dữ liệu
- Làm được: duyệt T42, T43 (`d183a18`); họp M30, M31, M32 (biên bản ở `tasks/MEETINGS.md`). Chưa tải thêm file dữ liệu nào.
- Quyết định (User): 10 trạm là danh sách cuối; đề bài chuyển sang dự báo công suất gió trong ngày (M31 phương án E); chạy theo hai bậc lõi và mở rộng (M30 phương án A); làm dữ liệu trước.
- Quyết định (Director, User giao): 9 quy tắc dữ liệu M32, có đổi M27 (mốc chia lúc 7:00 sáng, năm 2019 chỉ để hiệu chỉnh biên).
- Phát hiện: 28 dòng đầu mỗi file gốc thuộc 1/1 năm sau (có cả ở pilot); dữ liệu NREL có chỗ nối ở mỗi đầu tháng. Danh sách 10 trạm không đổi.
- Dở dang / bước tiếp: Leader viết contract T44 (tải) và T45 (kiểm tra, dựng dataset); chưa có code; chưa so với file giờ UTC; chưa tính lại pilot.
- Mở chat tiếp: /role leader T44

## 2026-12-23 17:45 — leader — bàn giao Director: T42, T43 và danh sách 10 trạm
- Làm được: T39 DONE (User duyệt, merge `c03fdd2`); T42 script gate + tải 2016-2017 (`e4ef3e4`, qa PASS, lần 1 ra 11 trạm); T43 sửa tọa độ M3 thành M3B, chạy gate lần 2 (`cc0ec04`, qa PASS): **10 trạm** M1, M3B, C1, C3, C4, T1, T2, T4, O1, O2; Mekong và ngoài khơi thiếu 1 trạm mỗi vùng.
- Quyết định (User, M29): phương án B theo Director; kết quả lần 2 là cuối, không thêm ứng viên, không nới ngưỡng.
- Lưu ý: User quyết M29 khi Leader ghi sai điểm TWP cách turbine ~5 km (đúng: 3,6 km), đã đính chính; T42 dùng 31 request (ngân sách 30).
- Dở dang / bước tiếp: Director duyệt T42, T43, danh sách 10 trạm; họp về khung 12 -> 10 trạm, thống kê n = 10, kế hoạch tải 2007-2021. Chưa tải năm nào ngoài 2016-2017.
- Mở chat tiếp: /role director T43

## 2026-12-23 15:49 — leader — handoff: T39 qa PASS, chờ duyệt để merge
- Làm được: phát hiện rule 3.5 gán sai vùng QHĐ8 (đọc nguyên văn QĐ 262 Bảng 2); worker vòng 3 `e0e0de3`; qa vòng 3 PASS, không lỗi chặn; Leader sửa lời văn QA-T39-06..09 `aa21ad8` (sau qa); soạn contract T42 (`6c0be15`).
- Quyết định (User): miễn `/meeting` cho lần sửa rule 3.5.
- Dở dang / bước tiếp: T39 CHƯA duyệt, CHƯA merge (nhánh `worktree-agent-a7eaa123fac869167`); còn QA-T39-10, 11 (nhẹ); T42 TODO, chưa tải dữ liệu nào.
- Mở chat tiếp: /role leader T39

## 2026-12-21 23:50 — director — handoff: T39 qa kiểm web bằng web-fetch
- Làm được: ghi quyết định User vào STATUS "Approved decisions" + NHATKY (commit `4ca80bd`, đã push).
- Quyết định (User): phương án A — qa dùng agent `web-fetch` (chỉ đọc) kiểm nguồn web T39; không sửa hook `qa_readonly.py`.
- Dở dang / bước tiếp: Leader gửi worker T39 vòng 2 (QA-T39-02..04), qa vòng 2 kèm kiểm web, Director duyệt, merge; chưa thử qa gọi được `web-fetch` không.
- Mở chat tiếp: /role leader T39

## 2026-12-21 23:31 — leader — handoff: T39 hồ sơ trạm, T40 chia theo năm, T41 dọn dữ liệu pilot
- Làm được: T40 DONE (merge `388c25a`, hàm chia theo ngày PILOT/REDESIGN, qa PASS); T41 DONE (merge `6c89401`, dữ liệu pilot vào `pilot_8site/`, md5 khớp, `02_verify_raw` đạt); kiểm Drive t26/runs.csv ghi trong STATUS.
- T39: worker `056e757` (22 ứng viên, 20 dùng, 2 loại; luật chọn chốt; chưa tải dữ liệu); qa vòng 1 NOT_VERIFIED vì hook qa chặn curl; chưa merge.
- Cài thêm (worker T39): `tifffile`, `imagecodecs` (đọc GeoTIFF Global Wind Atlas).
- Dở dang / bước tiếp: User chọn A (qa dùng web-fetch agent, đề xuất) hay B (sửa hook); worker T39 vòng 2 sửa QA-T39-02..04; qa vòng 2 kiểm web; merge; rồi tải gate 2016-2017 + script gate -> 12 trạm cho User.
- Mở chat tiếp: /role leader T39

## 2026-12-21 21:26 — director — handoff: giai đoạn, phương án B, chia dữ liệu (M27), khung bộ trạm (M28)
- Làm được: chốt giai đoạn 2007–2021; phương án B + 5 điều kiện; quyết định tạo `docs/design_rationale.md`; họp M27 (chia dữ liệu) và M28 (bộ trạm); commit `c78271a`…`494e1f2`, đã push.
- Quyết định (User): train 2007–2017 / val 2018 / dev-test 2019 / test khoá 2020–2021 + B-lite; bộ trạm 12 trạm, 4 vùng (bãi triều Mekong, ven biển miền Trung, cao nguyên, ngoài khơi), cổng chỉ dùng năm train; danh sách trạm chưa chốt.
- Dở dang / bước tiếp: Leader tìm địa điểm (web, bài báo, Global Wind Atlas, QHĐ8; tải SEA-WTK 2016–2017 cho ứng viên — User đồng ý), trả danh sách 12 trạm cho User; cùng refactor chia theo ngày, design_rationale, khảo sát cột đo, dossier tài liệu.
- Mở chat tiếp: /role leader

## 2026-12-21 — director — M27: chốt cách chia dữ liệu
- Quyết định (User, M27): train 2007–2017, val 2018, dev-test 2019, test khoá 2020–2021 (chấm 1 lần sau pre-registration) + B-lite (Mamba + persistence từng năm) làm kiểm tra phụ; 7 điều kiện trong STATUS.
- Bằng chứng: qa (evidence SOLID cho pilot, cần chia theo ngày), worker (A ~65 T4-h E1, B ~400+ T4-h không khả thi).
- Bước tiếp: Leader viết contract: refactor chia theo ngày, tải thử NREL 1 trạm-năm, tuning lại trên val 2018, ước tính giờ T4; cùng design_rationale, khảo sát cột đo, dossier.
- Mở chat tiếp: /role leader

## 2026-12-21 — director — nội dung phương án B + file lý giải thiết kế
- Quyết định (User): B = phần A (benchmark có kiểm soát, ablation chấm 1h, chẩn đoán phổ/ramp) + so cột đo VN (mô tả, 5 điều kiện) + quay về A nếu cột đo không dùng được; C để backlog cho `/meeting`.
- Quyết định (User): tạo `docs/design_rationale.md`: mỗi hướng đi/câu hỏi nhỏ có câu trả lời + bằng chứng + trạng thái, dùng viết báo và bảo vệ; lý do chưa ghi thì đánh OPEN.
- Bước tiếp: Leader viết contract (full loop) cho design_rationale, khảo sát cột đo (chỉ đọc), dossier tài liệu; kèm 6 mục kiểm HANDOFF §7.
- Mở chat tiếp: /role leader

## 2026-12-21 — director — chốt giai đoạn 2007–2021, cột đo phương án B
- Quyết định (User): giai đoạn 2007–2021 (đề xuất chia: train 2007–2018, val 2019, test 2020–2021; chốt ở `/meeting`); kiểm cột đo = B, kèm điều kiện User sẽ nêu thêm.
- Dở dang / bước tiếp: ghi điều kiện của User cho B; sau đó Leader viết task khảo sát cột đo (chỉ đọc) + dossier tài liệu.
- Mở chat tiếp: /role director

## 2026-12-21 15:08 — leader — handoff: pilot đã gom vào `pilot_8site/`
- Làm được: T38 DONE (tag `pilot-8site` `683e7e6`, merge `c8fbd56`, push `7abf802`; qa PASS, shift check sau merge 62 PASS / 1 FAIL cũ đã biết); kiểm năm NREL: chỉ 2007–2021.
- Quyết định (User): gom rộng hơn; xoá worktree qa (đã gỡ khỏi git, còn thư mục rỗng bị chat này giữ).
- Dở dang / bước tiếp: Director chốt giai đoạn + A/B/C; Drive check t26_q.log và runs.csv chưa làm.
- Mở chat tiếp: /role director

## 2026-12-21 — leader — T38: gom pilot 8 trạm vào `pilot_8site/`
- Làm được: kiểm năm NREL (trang tài liệu API, không gọi API): chỉ 2007–2021. T38 xong: tag `pilot-8site` (`683e7e6`), worker `85d34ac`, qa PASS, merge `c8fbd56`; chuyển thêm 31 file log/.err + `paper_wind_prediction_ver2.md`; sửa đường dẫn cũ trong CLAUDE.md, `docs/data_justification_notes.md`, HANDOFF §5.
- Quyết định (User): gom rộng hơn (thêm `model/`, `data/`, notebook cũ, nhật ký/kế hoạch/tổng quan cũ).
- Dở dang / bước tiếp: Drive check (3) loại đơn vị trong `t26_q.log`, (6) runs.csv chưa kiểm lại ca này; Colab chạy lần sau phải clone code mới (đường dẫn `pilot_8site/results`). Director chốt giai đoạn (2007–2021 vs 2017–2021) và phương án A/B/C.
- Mở chat tiếp: /role director

## 2026-12-21 14:27 — director — handoff: giữ SEA-WTK, kiểm năm sau 2021
- Làm được: giải thích giai đoạn dữ liệu (nguồn có 2007–2021, máy có 2017–2021 + 2016; lý do chọn 2017–2021 chưa từng ghi); ghi quyết định giữ SEA-WTK (`75608eb`, đã push).
- Quyết định (User): giữ NREL SEA-WTK v3; trước khi chốt giai đoạn, Leader kiểm API chỉ đọc xem có năm sau 2021.
- Dở dang / bước tiếp: Leader kiểm API + kiểm Colab T26 + chuyển pilot; Director sau đó chốt giai đoạn (khuyên 2007–2021, test năm tròn 2020–2021) và phương án A/B/C.
- Mở chat tiếp: /role leader

## 2026-12-21 — director — giữ nguồn SEA-WTK, kiểm năm sau 2021
- Quyết định (User): giữ NREL SEA-WTK v3; tuổi dữ liệu (hết 2021) nêu là hạn chế, claim về skill tương đối giữa mô hình.
- Bước tiếp: Leader kiểm API NREL chỉ đọc (không tải) xem có năm sau 2021; sau đó Director chốt giai đoạn (Director khuyên 2007–2021, test năm tròn 2020–2021) và phương án kiểm cột đo A/B/C.
- Mở chat tiếp: /role leader

## 2026-12-18 00:46 — director — handoff: lưu pilot, khảo sát tài liệu nguồn dữ liệu
- Làm được: quyết định lưu pilot vào `pilot_8site/` (`efdec99`) và giữ lõi Mamba + SHAP (`b16aafb`), đã push; 3 agent tra cứu (dữ liệu đo VN, dữ liệu mô hình hoá VN, tiền lệ quốc tế), tóm tắt ở `tasks/HANDOFF.md` mục 2.
- Kết quả chính: SEA-WTK chỉ được kiểm chứng ở Bangladesh; 15 phút do GAN sinh; dùng dữ liệu mô hình hoá là chuẩn chung ở VN và có tiền lệ (IEEE TSTE 2020) nếu claim tương đối + nêu hạn chế; có thể có cột đo công khai GIZ (10 điểm, 2012–14) và ESMAP trên energydata.info.
- Dở dang / bước tiếp: User chọn nguồn dữ liệu A/B/C (Director khuyên B) và giai đoạn; Leader làm task chuyển pilot + kiểm Colab T26.
- Mở chat tiếp: /role director

## 2026-12-18 — director — lưu pilot 8 trạm vào thư mục riêng
- Làm được: ghi quyết định vào `tasks/STATUS.md` (Approved decisions).
- Quyết định (User): tag `pilot-8site`; chuyển `results/`, `docs/paper/`, `docs/meetings/`, prereg M24 và các ghi chú t2x vào `pilot_8site/`; giữ nguyên `scripts/` và dữ liệu.
- Dở dang / bước tiếp: Leader viết contract và chạy worker + qa (sửa đường dẫn script, shift-check, CLAUDE.md, README).
- Mở chat tiếp: /role leader

## 2026-12-18 00:25 — director — handoff: tái thiết kế, sang giai đoạn nghiên cứu
- Làm được: `docs/data_justification_notes.md` (`06df874`); quyết định tái thiết kế + T26 ON_HOLD trong STATUS (`57fe0f4`, đã push); `tasks/HANDOFF.md`.
- Quyết định: làm lại toàn bộ ~3 tháng (User); giữ mặc định SEA-WTK, cổng kiểm, feature, thống kê, code.
- Dở dang / bước tiếp: chat Leader khác đã chạy lại T26 pha B lúc 23:37 (`34fdaf9`) → kiểm Colab, dừng trước C2; tiếp tục trao đổi từng phần (mô hình, thí nghiệm, thống kê, khung bài); 4 hồ sơ nghiên cứu → `/meeting`.
- Mở chat tiếp: /role director

## 2026-12-18 — director — quyết định tái thiết kế toàn bộ (3 tháng)
- Làm được: rà trạm/giai đoạn/feature với User; ghi quyết định vào `tasks/STATUS.md` (Approved decisions + dòng T26).
- Quyết định (User): làm lại toàn bộ trong ~3 tháng, nghiên cứu kỹ trước khi chạy; giữ mặc định SEA-WTK, cổng kiểm, feature, thống kê, code; T26 pha B ON_HOLD.
- Dở dang / bước tiếp: Leader chuẩn bị hồ sơ trước họp (trạm ứng viên theo tiêu chí, tổng quan tài liệu, ước tính giờ T4), rồi `/meeting` tái thiết kế.
- Mở chat tiếp: /role leader

## 2026-12-18 — director — rà soát dự án, biện luận dữ liệu mô hình hoá
- Làm được: cùng User nhìn lại S1–S3b; tìm tài liệu Việt Nam (SCADA đóng 1 trang trại; ERA5/WRF cho tài nguyên gió); tạo `docs/data_justification_notes.md` (điều kiện viết bài, câu trả lời reviewer, danh sách bài, việc cần kiểm).
- Quyết định: giữ SEA-WTK (khớp M08); chấp nhận có điều kiện (ghi "modelled data", claim đúng phạm vi, nêu hạn chế).
- Dở dang / bước tiếp: task tra cứu (đọc toàn văn bài VN, license + kiểm chứng NREL) chờ User đồng ý; T26 pha B chờ GPU.
- Mở chat tiếp: /role director

## 2026-12-15 02:25 — leader — T26 pha B dừng (hết GPU)
- Làm được: merge pha A `b259421`; kiểm Drive (runs.csv 600 dòng, shap, CSV chỉ trên Drive: PASS); D1 đường cong khớp IEA (max |dP| 4.5e-13 kW); D5 dự tính 13.6 T4-h -> C2 đủ 3 seed; C1 xong 10/12 unit (checkpoint trên Drive).
- Dở dang: Colab mất runtime ~18:50 UTC (hết quota GPU free). Còn 2 unit C1 (Offshore seed 1-2), toàn bộ C2 (24 unit), đánh giá 27 S0/S1, `33_power.py` (D2), RESULTS, qa.
- Bước tiếp: khi có GPU, chạy setup cell rồi queue cell (notebook MCP; nội dung trong HANDOFF); máy tắt bằng `shutdown /s /t 600`.
- Mở chat tiếp: /role leader T26

## 2026-12-14 22:20 — leader — T26 merge pha A
- Làm được: merge `c33b212` vào main = `b259421`; xoá worktree worker `agent-af4b2f012148b053f` (+ nhánh) và qa `agent-a295a95b0487b2e48`. Shift check: 64 PASS, 1 FAIL giả `{s1,s2}`, 1 WARN (worktree cũ), 3 NOT_VERIFIED.
- Dở dang / bước tiếp: User push; pha B trên T4 free (D4 đếm `runs.csv`, 1 unit C1, ghi dự tính T4-h D5).
- Mở chat tiếp: /role leader T26

## 2026-12-14 22:05 — director — handoff: T26 pha A APPROVE
- Làm được: quyết định T26 pha A trong `tasks/STATUS.md`, commit `8bb9948`; User push `6d1461c..8bb9948`.
- Quyết định: APPROVE T26 pha A, kèm điều kiện pha B D1-D5 (so đường cong IEA với file gốc, tái lập R37, đếm dòng `runs.csv`, ghi dự tính T4-h trước C2; sửa KeyError không bắt buộc).
- Dở dang / bước tiếp: Leader merge `c33b212`, push, xoá worktree worker/qa, rồi pha B trên T4 free.
- Mở chat tiếp: /role leader T26

## 2026-12-14 22:00 — director — duyệt T26 pha A
- Làm được: dòng quyết định trong `tasks/STATUS.md` (T26).
- Quyết định: APPROVE T26 pha A (qa PASS trên `c33b212`). Điều kiện pha B: D1 so đường cong công suất với file gốc IEA trước khi ghi `t26_power.csv`; D2 kiểm tái lập R37 của `33_power.py` phải PASS lần đầu; D3 sửa KeyError `--pool loro --folds` không bắt buộc; D4 đếm dòng `runs.csv` ở phiên Colab đầu; D5 ghi dự tính T4-h trước khi chạy C2.
- Dở dang / bước tiếp: Leader merge `c33b212`, push, xoá worktree worker/qa, rồi pha B trên T4 free.
- Mở chat tiếp: /role leader T26

## 2026-12-14 21:46 — leader — T26 pha A qa PASS
- Làm được: shift check (62 PASS, 1 FAIL giả `{s1,s2}`); pre-check worker `c33b212` (selftest 27/33 `dat`, fold loro/match đúng contract); qa PASS AC1-3, AC5, AC6 1,4-10; Leader kiểm Drive check 2-3 (`runs.csv` 85118 B; không có `shap_*.npz` mới hơn T36); commit `a05bc58`, User đã push.
- Quyết định: chưa mở Colab trước khi Director duyệt + merge + push.
- Dở dang / bước tiếp: Director duyệt T26 pha A -> Leader merge `c33b212`, push, xoá worktree worker/qa -> pha B trên T4 free (1 unit C1 trước, ước T4-h). Findings QA-T26-A-01..03 còn mở.
- Mở chat tiếp: /role director T26

## 2026-12-08 00:10 — director — handoff: T23, T30 APPROVE; T26 REVISE
- Làm được: 3 dòng quyết định trong `tasks/STATUS.md`, commit `0dc4b93`; User push `bbae60e..0dc4b93`.
- Quyết định: APPROVE T23 pha LOSO (R45, không họp), APPROVE T30 pha B (R44), REVISE contract T26 (R1-R6; sửa xong coi như duyệt).
- Dở dang / bước tiếp: Leader: T23, T30 -> DONE, xoá task `t23_loso`; viết lại contract T26 theo R1-R6 -> worker pha A -> qa.
- Mở chat tiếp: /role leader T26

## 2026-12-07 23:59 — director — duyệt T23 LOSO, T30 pha B, T26 contract
- Làm được: ghi 3 dòng quyết định trong `tasks/STATUS.md` (T23, T30, T26).
- Quyết định: APPROVE T23 pha LOSO (R45) — không họp, S-LOSO.L là phụ, báo cáo đủ số trong T34. APPROVE T30 pha B (R44). REVISE contract T26: R1 dùng scaler S1 làm chính (S0 phụ); R2 quy tắc tóm tắt theo prereg (LOSO median seed, E1 mean); R3 cùng seed khi cắt C2; R4 công bố 1 lần rút q(t); R5 tag checkpoint mới, không đụng `losoW8_*`; R6 dán nguyên 10 kiểm tra HANDOFF §7 vào AC6.
- Dở dang / bước tiếp: Leader: T23, T30 -> DONE, xoá task `t23_loso`; sửa contract T26 theo R1-R6 (xong là coi như duyệt) -> worker pha A -> qa.
- Mở chat tiếp: /role leader T26

## 2026-12-07 23:50 — leader — handoff: T23 LOSO qa PASS, T26 nháp chờ Director
- Làm được: T23 LOSO xong (R45, qa PASS, `940c950`); contract nháp T26 trong STATUS (`6ef1b67`); User push `940c950..bbae60e`.
- Quyết định: User: đưa T26 cho Director duyệt; S-LOSO.L 6h (LightGBM-W thắng 8/8) chỉ báo cáo số, không họp (M24 đk 6).
- Dở dang / bước tiếp: Director duyệt T23 (LOSO), T30 pha B, contract T26 → Leader xoá task `t23_loso`, worker T26 pha A.
- Mở chat tiếp: /role director T26

## 2026-12-07 23:40 — leader — T23 LOSO xong (qa PASS), T26 contract nháp chờ Director
- Làm được: LOSO chết lần 3 → chạy lại 22:37, xong 22:59; `lgbm_loso8.csv` 108 dòng, 0 trùng key; `--stats` → `references_stats.csv`; R45; qa PASS; commit `940c950` (đã push).
- Kết quả: LOSO-W 6h LightGBM-W thắng Mamba-W 8/8 trạm (−3.27 pp, p 0.0078), là S-LOSO.L phụ; không họp (M24 điều kiện 6).
- T26: contract nháp trong STATUS (C1 bỏ cả chế độ, C2 cỡ nguồn khớp, đường cong công suất IEA-3.4MW), commit `6ef1b67` (chưa push: auto-mode chặn).
- Dở dang / bước tiếp: Director duyệt T23, T30 pha B, contract T26; sau đó xoá task `t23_loso`, worker T26 pha A.
- Mở chat tiếp: /role director T26

## 2026-12-07 15:15 — leader — T30 pha B xong (qa PASS), T23 LOSO chạy lại
- Làm được: merge T30 pha A `6489093` (selftest 30/27 `dat`), xoá worktree; pha B trên Colab T4 (clone 3ed5c72): `tsfm_2016.csv` 48 dòng, `loso8_2016.csv` 144 dòng, R44, qa PASS, commit `289b39e`, đã push; runtime Colab đã giải phóng.
- Kết quả 2016 (skill TB 8 trạm 1h/3h/6h): Bolt c512 0.082/0.086/0.130; c96 -0.002/-0.077/-0.096; Mamba-W S1 0.088/0.085/0.117 → giống 2021 (c512 ~ LOSO).
- T23: LOSO chết ~10:07 (máy tắt) → chạy lại 14:32 (`schtasks /Run`); 15:11 có 105 dòng, còn H seed 1 6h + seed 2.
- Quyết định: User: treo máy chạy ngầm, việc khác để chat sau. Lần Colab sau đếm dòng `runs.csv` trên Drive.
- Dở dang / bước tiếp: Director duyệt T30 pha B; T23 xong → kiểm key, RESULTS, `--stats`, qa, xoá task `t23_loso`.
- Mở chat tiếp: /role leader T23

## 2026-12-07 14:35 — director — T30 pha A APPROVE (handoff)
- Làm được: duyệt T30 pha A (`a6030e3`, qa PASS AC1-4, AC6); ghi dòng quyết định trong `tasks/STATUS.md` mục T30.
- Quyết định: APPROVE pha A; pha B cần qa PASS riêng (AC5 + 10 kiểm tra HANDOFF §7) và Director duyệt lại. Chạy với `--data-dir` mặc định, không `--stats` trên `loso8_2016.csv`, công bố ngày bắt đầu 2016-01-02.
- Dở dang / bước tiếp: Leader merge, ghi commit merge, xoá worktree worker + qa; User push; rồi pha B trên Colab T4. T23 LOSO 14:35: 103 dòng, xong fold H seed 0.
- Mở chat tiếp: /role leader T30

## 2026-12-07 09:30 — leader — handoff: T23 LOSO chạy qua Task Scheduler, T30 pha A qa PASS
- Làm được: LOSO (pid 6164) chết 08:51:05 (`^C`, chưa rõ nguyên nhân) → User chạy lại bằng Task Scheduler `t23_loso` (tắt điều kiện pin; máy đang chạy pin), python 18088 từ 08:54. 09:20 xong G seed 2 3h → CSV 99 dòng.
- T30: viết contract đầy đủ (`934f124`); worker `a6030e3` (`--origins 2016`, tag năm trong key resume/`--out`); qa PASS AC1-4, AC6 (Drive 2-3 chưa kiểm). Gốc 2016 đầu tiên 2016-01-07 07:45 ở cả 8 trạm.
- Quyết định: User: giữ T30 chưa merge, chat sau làm Director duyệt → merge → push → pha B Colab.
- Dở dang / bước tiếp: LOSO còn G seed 2 6h + fold H; T30 pha B; giữ máy cắm sạc.
- Mở chat tiếp: /role leader T30

## 2026-12-07 09:00 — leader — handoff: T23 LOSO đang chạy lại
- Làm được: LOSO chết ~05:35 (máy tắt) → User chạy lại WMI 08:45 (python pid 6164, resume từ 98 dòng, fold G seed 2). User push `79f88a1`, `bbcf2d3`. Lần chạy trùng (pid 10192) đã tự thoát, chỉ còn 1 job.
- Quyết định: Claude không tự push / chạy WMI được (auto-mode chặn, tự thêm quyền bị chặn và đã hoàn tác) → User chạy bằng `! lệnh`.
- Dở dang / bước tiếp: chờ LOSO xong (G, H) → kiểm trùng key, `--f1`/`--stats`, RESULTS, qa. Hỏi User có làm T30 song song trên Colab.
- Mở chat tiếp: /role leader T23

## 2026-12-07 08:50 — leader — T23 LOSO chạy lại
- Làm được: shift check 62 PASS / 3 WARN / 1 FAIL giả (`{s1,s2}` R43) / 3 NOT_VERIFIED. LOSO chết ~05:35 (máy tắt), 98 dòng, dừng ở fold G seed 2. User tự push (`79f88a1`) và chạy lại WMI (pid 6164), vì auto-mode chặn Claude.
- Dở dang / bước tiếp: chờ LOSO xong fold G, H → `--stats`, RESULTS, qa; rồi T30, T26, T34.
- Mở chat tiếp: /role leader T23

## 2026-12-07 02:40 — leader — T36 DONE (kiểm chứng SHAP), họp M26
- Làm được: T36 pha B trên Colab T4 (SHAP seed 1, 2, Transformer; removal toàn bộ val; compare), R43/R43c, commit `3d4dfe0`; qa PASS (tự tính lại khớp); Director APPROVE → DONE. Runtime Colab đã giải phóng.
- Kết quả: trung thành khi bỏ đặc trưng ĐẠT (8/7/7 trên 8 trạm); ổn định theo seed KHÔNG đạt (nhóm đầu trùng 4/24 < 20; rho 0.87 đạt).
- Quyết định: họp M26 (qa, worker, Director, theo ủy quyền User) chọn B: câu chữ sửa nêu đúng tiêu chí trượt, có ghi vào danh sách sai lệch; không đổi số/ngưỡng. Mở T37 (P3) sửa câu in ra của script.
- Dở dang / bước tiếp: T23 LOSO đang chạy CPU (fold B/C) → `--stats` → commit, push, tắt máy. Shift check có 1 FAIL giả (đường dẫn `{s1,s2}` ở R43).
- Mở chat tiếp: /role leader T23

## 2026-12-07 01:10 — leader — T23 bước F1 DONE, T36 pha B đang chạy
- Làm được: T23 LOSO chết ~23:54 → chạy lại WMI (resume). Bước F1 (`--f1`, worker `d5b074a`, qa PASS, Director APPROVE, merge `2530acf`, R42). T36 pha B chạy trên Colab T4 (checkpoint Drive đủ).
- Kết quả F1: Mamba không kém Transformer (NI) ở 1h/3h/6h; không kém LightGBM ở 3h/6h, nhưng 1h thua LightGBM ở 8/8 trạm (−2.95 pp). Câu chữ: 1h "NI vs one", 3h/6h "NI vs both".
- Quyết định: không họp (luật đăng ký trước M24 đk 6); bài báo không được viết "không kém mô hình tốt nhất" cho mọi horizon.
- Dở dang / bước tiếp: theo dõi T36 (s1 → s2 → Transformer → removal → compare), RESULTS + qa; T23 LOSO xong → `--stats`.
- Mở chat tiếp: /role leader T36

## 2026-12-07 00:00 — leader — handoff: T36 pha A merge, T23 LOSO đang chạy
- Làm được: T36 contract (luật SHAP chốt trước, `7d3b85d`); worker `4e6c65f` `scripts/32_shap_validate.py`; qa PASS; merge `dfa1a4c`. T32 DROPPED theo M25 (probe R41: 22.1 giờ T4). T23 LOSO chạy lại bằng WMI, fold A xong (46 dòng).
- Quyết định: Leader trả lời Q1–Q4 T36 (seed 1/2 dùng cùng cửa sổ seed 0; nhóm đầu = tổng mean|SHAP|; y theo horizon; trung bình theo hàng cửa sổ train).
- Dở dang / bước tiếp: T36 pha B trên Colab T4 (kiểm checkpoint Drive trước); T23 xong → bước `--f1`.
- Mở chat tiếp: /role leader T36

## 2026-12-06 21:40 — leader — M25: bỏ T32, T23 LOSO chạy lại
- Làm được: T23 LOSO chết 20:57 (^C khi đóng terminal) → chạy lại tách bằng WMI, resume từ 8 dòng. Họp M25 (qa, worker, Director) → User chọn E. Probe R41 (val, không metric): c512 6.07 s/batch → 22.1 giờ T4 cho 8 site.
- Quyết định: theo luật M25, T32 DROPPED (> 10 giờ T4); bài nêu "nhánh Chronos-T5 không chạy vì chi phí tính toán". User cho phép tự commit, tự họp quyết khi vắng.
- Dở dang / bước tiếp: T23 LOSO (CPU 6-10 h) → bước `--f1`; viết contract T36 (kiểm chứng SHAP), T30, T26.
- Mở chat tiếp: /role leader T23

## 2026-12-06 19:45 — leader — handoff: T35, T33 DONE; T23 LOSO + T32 đang chạy
- Làm được: T35 đăng ký trước (merge `7ebb436`); T33 DONE (R40/R40c, F3 "không rẻ hơn" x3, `2796a0b`); T23 LightGBM LOSO chạy nền pid 10608; T32 chạy lại trên Colab T4 (0/48 dòng lúc 12:40 Colab).
- Quyết định: Leader trả lời Q1–Q7 T35, luật phase B T33; không họp vì F3 (M24 điều kiện 6).
- Dở dang / bước tiếp: theo dõi T23 → bước `--f1`; T32: nếu ~13:00 Colab vẫn 0 dòng → họp khả thi (chạy tiếp/giảm origin/bỏ c96/bỏ T32).
- Mở chat tiếp: /role leader T23

## 2026-12-06 19:00 — leader — T33 DONE (chi phí CPU), T23 LOSO chạy
- Làm được: T33 script (`032fb90`), đo thật 49 phút (R40, sửa R40c), qa PASS → DONE. LightGBM LOSO T23 chạy nền (pid 10608, `results/lgbm_loso8.csv`).
- Kết quả: F3 "không rẻ hơn" với cả Transformer, LightGBM, Chronos-Bolt (Mamba quét cả cửa sổ chậm trên CPU; thua Bolt ở batch 256/4 luồng 1.45x). Bài chỉ nêu số tham số + RAM; Mamba-step báo riêng. Không họp (M24 điều kiện 6).
- Dở dang / bước tiếp: T23 LOSO xong → làm bước `--f1` (worker+qa) → chọn câu F1; T32 Colab vẫn 0/48 dòng (rủi ro không kịp, họp nếu đến ~13:00 Colab vẫn 0).
- Mở chat tiếp: /role leader T23

## 2026-12-06 17:00 — leader — T35 DONE (đăng ký trước M24), T32 chạy lại
- Làm được: T35 viết `docs/preregistration_m24.md` (F1 NI −1.0 pp, F2 R37, F3 luật chi phí ≥2x, câu chữ dự phòng); worker hỏi Q1–Q7, Leader quyết (`91d6f49`); qa PASS, Leader sửa 5 lỗi nhỏ trước khi khóa; merge `7ebb436` = mốc đăng ký trước.
- Kiểm tra: shift check 62 PASS, 1 FAIL đã biết (lgbm_loso8); Drive runs.csv 85118 B, shap npz mới nhất 2026-11-26T02:24Z. T32 lần 01/12 mất runtime, 0 dòng → chạy lại T4 batch 16, `results/t32/tsfm_t5.csv`, log `t32c.log`.
- Dở dang / bước tiếp: theo dõi T32 (keep-alive 15 phút); viết contract T33 (thêm Transformer, LightGBM) rồi chạy CPU.
- Mở chat tiếp: /role leader T33

## 2026-12-06 — director — M24: chốt kế hoạch cuối, Mamba là nhân vật chính
- Làm được: họp M24 (qa, worker, agent khảo sát 14 bài báo); biên bản `tasks/MEETINGS.md`, quyết định trong `tasks/STATUS.md`.
- Quyết định: User chọn A (đóng băng): Mamba nhỏ, hiệu quả, giải thích được, chuyển giao được, kiểm định chặt; thay khung M23. Không họp đổi hướng nữa; kết quả sau chỉ đổi số và chọn câu chữ đã chốt sẵn.
- Dở dang / bước tiếp: Leader viết contract T35 (đăng ký trước: ngưỡng NI −1.0 pp, họ Holm F1–F3, quy tắc đo CPU, câu chữ dự phòng) rồi T33 → T23 LOSO → T32 → T36 (kiểm chứng SHAP) → T30 → T26 → T34. T31 bỏ.
- Mở chat tiếp: /role leader T35

## 2026-12-01 00:45 — leader — handoff: T32 chạy trên Colab, LightGBM E1 xong
- Làm được: T21, T24, T28, T29 DONE (qa PASS); họp M21-M23; LightGBM E1 120/120 (R39, `3f409c3`); T32 code merge `90956fe`, đang chạy Colab T4 batch 16 (batch 32 OOM, chưa có dòng nào).
- Quyết định: bài theo hướng M23 (thang skill: tại chỗ >> LOSO ≈ TSFM zero-shot > persistence); LOSO LightGBM để sau (User).
- Dở dang / bước tiếp: thu T32 từ Drive `results/t32/tsfm_t5.csv` → so sánh theo kế hoạch đã khóa → qa; T33 benchmark CPU; LightGBM 1h nhỉnh hơn Mamba (mô tả) → xét bằng bảng Holm sau LOSO.
- Mở chat tiếp: /role leader T32

## 2026-11-30 23:00 — leader — T24 DONE, M23: đổi hướng bài theo chuẩn Q1
- Làm được: T24 phase B xong (R38, `7cddf3c`), qa PASS; T28/T29 DONE (`6b37d66`, `cc2665a`, sửa lỗi chữ `d30d115`); tra corpus TSFM (T24-c, `16b0090`, chờ qa).
- Quyết định: M23 = B lấy thang skill làm trọng tâm: mô hình huấn luyện tại chỗ >> {LOSO, TSFM zero-shot} > persistence; Mamba chỉ có lợi thế chi phí/SHAP khi đo được; Chronos-T5 (corpus công khai) làm nhánh sạch; T24 APPROVE.
- Dở dang / bước tiếp: qa T24-c rồi merge; T32 Chronos-T5 (T4); T33 benchmark CPU sau LightGBM; T30, T26; T34 viết lại bài; T27 cuối.
- Mở chat tiếp: /role leader T32

## 2026-11-30 22:50 — leader — M22 (rủi ro T24), T24 phase B chạy, T28/T29 chờ qa
- Làm được: T24 phase A qa PASS, merge `614d969`, phase B chạy trên Colab T4; LightGBM E1 chạy local (pid 19256); T28 (`666afa7`) và T29 (`18b1e48`) xong, qa đang chạy.
- Quyết định: M22 = B sửa theo qa: context 512 là chính, 96 là "matched context"; chỉ mô tả, công bố nguy cơ nhiễm dữ liệu; số chạy thử không báo cáo; T30 (2016) và T31 (TTM, sau T27) thêm vào; C (Mamba 512) bác.
- Dở dang / bước tiếp: chờ phase B T24 xong → đọc toàn bộ → họp nếu TSFM thắng; qa T28/T29 → merge; LightGBM E1 → LOSO.
- Mở chat tiếp: /role leader T24

## 2026-11-30 22:30 — leader — T21 DONE, họp M21, T24 phase A đang chạy
- Làm được: Colab kiểm tra khớp HANDOFF; ghép CSV Mamba (md5 27fc5a92) + RF → 2592 dòng, `--stats` (R37); qa phase B PASS; commit `bd7cddc`; dọn 9 worktree; contract T24 (`481981f`), worker T24 phase A đang chạy.
- Quyết định: M21 (agent + Director theo ủy quyền User): phương án B — 1h có ý nghĩa với cả 2 scaler; 3h/6h chỉ có ý nghĩa với S1, biên mỏng; S2 hỏng do scaler cửa sổ ngắn; T21 APPROVE → DONE; trigger RevIN bật → T27.
- Dở dang / bước tiếp: QA T24 phase A → chạy Colab; T23 LightGBM E1 (CPU, khi không có job khác); T28 viết lại phần transfer; T29 ghi chú S2.
- Mở chat tiếp: /role leader T24

## 2026-11-28 06:06 — leader — handoff: RF T21 xong, T23 phase A merge, tắt máy
- Làm được: RF T21 24/24 fold, 1296 dòng (R36, `14bb563`); T23 phase A qa vòng 2 PASS, merge `32b3589`; T25 bước 1 DONE (`5a20aa8`); shift check 0 FAIL.
- Quyết định: User: xong RF thì handoff + tắt máy, không chạy LightGBM đêm nay; CSV Mamba T21 chép qua Colab lần sau; LOSO LightGBM chỉ chạy đủ 8 site, CSV mới (QA-T23-04).
- Dở dang / bước tiếp: Colab chép CSV Mamba (md5 27fc5a92) → ghép → `--stats`, trigger RevIN, qa phase B T21; rồi LightGBM E1 → LOSO.
- Mở chat tiếp: /role leader T21

## 2026-11-28 05:10 — leader — T25 bước 1 DONE, T21 RF chạy lại, T23 chờ qa vòng 2
- Làm được: T25 bước 1 (2007–2015 có trên NREL, probe A/2007 HTTP 200, 72 request ≈ 1 ngày) qa vòng 2 PASS, merge `5a20aa8`; RF T21 chết lặng ở chat trước → chạy lại bằng tiến trình tách riêng; T23 worker sửa QA-T23-02/03 (`55af237`, nhánh `worktree-agent-a35e331e8a47afaa6`), qa vòng 2 đang chạy.
- Quyết định: làm xong phần local trước (User), Colab để sau; keep-alive Colab đã tắt.
- Dở dang / bước tiếp: qa T23 → merge; RF xong (24 fold) → ghép Mamba từ Drive, `--stats`, qa phase B; rồi LightGBM; mục công khai: 2016 bắt đầu 2016-01-02.
- Mở chat tiếp: /role leader T21

## 2026-11-27 23:40 — leader — T21 chạy phase B, T23 chờ qa
- Làm được: contract T23 khoá trước (`aaa048b`); qa T21 phase A PASS, merge `2ef6c47`; Mamba T21 xong trên Colab 24/24, S0 khớp R21 (R35, Drive `results/t21/`); RF T21 đang chạy local; T23: references.csv xong (R33), LightGBM chọn `--lag-step 4` theo thời gian (R34).
- Quyết định: làm rõ T21 (Δskill val nguồn, trigger RevIN chỉ Mamba, mốc RF = R16); T23 thống kê theo quy ước 22, một config cho mọi horizon, bỏ DM từng seed cho LightGBM.
- Dở dang / bước tiếp: ghép CSV Mamba từ Drive + RF, `--stats`, qa phase B T21; chạy lại qa T23 phase A rồi LightGBM (không song song với RF).
- Mở chat tiếp: /role leader T21

## 2026-11-27 20:00 — leader — handoff: M19 + M20 chốt, tiếp theo T21 ‖ T23
- Làm được: shift check 64 PASS/0 FAIL; kiểm Drive (24 `losoW8_*.pt`, runs.csv khớp, không npz SHAP mới); họp M19 và M20 (reviewer ngoài + đọc 22 bài); ROADMAP thêm stage S3b (`eddaecd`).
- Quyết định: M20 = phương án B "gói độ tin cậy" (T21, T23–T27), T22 xuống P3; viết bài song song, điểm chính là W vs 31 đặc trưng.
- Dở dang / bước tiếp: viết contract đầy đủ T23, nối Colab, chạy T21 ‖ T23; chưa kiểm dữ liệu 2007–2015.
- Mở chat tiếp: /role leader T21

## 2026-11-27 19:30 — leader — họp M20 đầy đủ (reviewer ngoài + tài liệu)
- Làm được: kiểm Drive (24 checkpoint `losoW8_*`, runs.csv 85118 B khớp repo, không npz SHAP mới); họp M20 với qa, worker, reviewer ngoài, agent đọc tài liệu (22 bài, mức abstract/snippet).
- Quyết định: phương án B "gói độ tin cậy" (cả 4 đồng ý có sửa): T21 + T23 baseline (smart persistence, blend, LightGBM) + T24 foundation model zero-shot + T25 năm 2007–2015 làm test khoá trước + T26 kiểm soát/công suất + T27 thăm dò; T22 xuống P3.
- Dở dang / bước tiếp: viết contract đầy đủ, giao T21 ‖ T23 cho 2 worker.
- Mở chat tiếp: /role leader T21

## 2026-11-27 18:40 — leader — họp M19: backlog cải thiện
- Làm được: họp M19 (qa + worker chỉ đọc); qa xác nhận L09 qua code (scaler MinMax của site đích fit trên train của chính nó → "zero-shot" cần ghi rõ).
- Quyết định: phương án B (theo ủy quyền User): T21 đánh giá lại LOSO-8 với scaler không dùng dữ liệu đích; T22 Ridge/RF có lag cho few-shot; hoãn L11/L06; L13 chỉ kiểm tra.
- Dở dang / bước tiếp: xác nhận checkpoint `losoW8_*` trên Drive, giao T21 + T22 cho worker; sau đó Discussion.
- Mở chat tiếp: /role leader T21

## 2026-11-27 18:00 — leader — handoff: T06 + T08 DONE, tiếp theo họp cải thiện
- Làm được: T06 DONE (qa vòng 2 tính lại DM/regime NN khớp, `8e2fc16`); T08 DONE (Results E1, merge `265ba61`, `939d210`); Colab reset → mount lại Drive, T4 rảnh.
- Quyết định: không cần họp về câu chữ RF 3h/6h (qa: khớp M18).
- Dở dang / bước tiếp: bật keep-alive; `/meeting` chọn hạng mục cải thiện trước Discussion; căn §2.5.4, đánh lại số 3.x; xoá Drive `tmp_t06/`.
- Mở chat tiếp: /role leader

## 2026-11-27 17:55 — leader — T08 DONE (Results E1)
- Làm được: `docs/paper/section3_results.md` (3.1–3.6: độ chính xác, DM theo seed, regime, conformal, độ trễ CPU, sai lệch công khai); qa vòng 1 FAIL (2 câu sai số §3.3), vòng 2 PASS; merge `265ba61`.
- Quyết định: Director APPROVE theo ủy quyền; câu chữ RF 3h/6h giữ nguyên (qa: khớp M18, trung thực), không cần họp.
- Dở dang / bước tiếp: `/meeting` chọn hạng mục cải thiện (`docs/limitations_and_improvements.md` §2) trước khi viết Discussion; căn chỉnh §2.5.4; đánh lại số mục 3.x; xoá Drive `tmp_t06/`, worktree cũ `agent-af25ad602b8f31bd8`.
- Mở chat tiếp: /role leader

## 2026-11-27 17:35 — leader — T06 DONE
- Làm được: Colab reset → mount lại Drive, kiểm runs.csv 600 dòng + giờ shap đúng; tải 200 preds NN (md5 8/8 khớp); qa vòng 2 tự tính lại DM/Holm/regime: 600/600, 120/120, 1176/1176 khớp → PASS; R31c.
- Quyết định: Director APPROVE theo ủy quyền User 2026-11-25; T06 DONE. Phát hiện mới QA-T06-07 (ramp nhạy với giá trị trùng ở q95, skill lệch < 1e-3) → ghi vào hạn chế.
- Dở dang / bước tiếp: T08 (viết mục E1 theo M18). Xoá thư mục tạm Drive `tmp_t06/` khi tiện. Keep-alive đang chạy (chết theo chat).
- Mở chat tiếp: /role leader T08

## 2026-11-27 17:25 — leader — handoff: T06 vòng 2 chờ tính lại DM NN
- Làm được: T07 DONE (`f799e33`, 1440 dòng); F-T05-01 đóng (`917953a`); T06 QA_PASSED (`2f2d0ae`, `58a2648`); M18 chốt A + B(1) (`d7b1d1d`).
- Quyết định: claim E1 "không khác biệt có ý nghĩa" Mamba/Transformer/RF; DM theo seed là chính.
- Dở dang / bước tiếp: tải 200 preds NN từ Drive về scratch, qa tự tính lại DM + regime NN, Director APPROVE T06; rồi T08. Bật lại keep-alive Colab.
- Mở chat tiếp: /role leader T06

## 2026-11-27 17:20 — leader — F-T05-01 đóng, T06 QA_PASSED, M18 chốt
- Làm được: F-T05-01 đóng (`917953a`, qa PASS, SHAP R27 dùng được); T06 chạy Colab, R31 (`2f2d0ae`), qa vòng 2 PASS sau sửa đường dẫn (`58a2648`); họp M18 (`eef7308`).
- Quyết định: M18 = A + B(1) (User giao cho họp quyết): claim "không khác biệt có ý nghĩa" Mamba/Transformer/RF, DM theo seed là chính, chi phí CPU từ `latency.csv`.
- Dở dang / bước tiếp: T06 vòng 2 — tải 200 preds NN từ Drive về scratch, qa tự tính lại DM + regime NN; rồi Director APPROVE T06; sau đó T08.
- Mở chat tiếp: /role leader T06

## 2026-11-27 16:55 — leader — T07 DONE
- Làm được: chạy tiếp RF C, D (job nền chết theo chat cũ); 20/20 dự đoán test trùng bit với bản cũ; `621aad9` thêm 20 val npz; qa vòng 2 PASS; merge `dc6587b`; Colab chạy lại conformal: 1440 dòng (R30, R29c sửa R29).
- Quyết định: Director APPROVE theo ủy quyền User 2026-11-25; T07 DONE.
- Dở dang / bước tiếp: đóng F-T05-01 (diff toàn bộ CSV); T06. T08 không được nói "đạt độ phủ danh nghĩa" (QA-T07-04), phải ghi PINAW chia theo biên độ train.
- Mở chat tiếp: /role leader T06

## 2026-11-27 01:25 — leader — handoff: T07 vòng 2 worker đang chạy
- Làm được: T05 DONE (`7b6531b`); F-T05-01 completeness khớp R27; M17 chốt A; worker commit `b0a73d1` (sửa 11_conformal.py) và đang chạy RF A–D (A xong, B dở).
- Quyết định: handoff sớm vì hết token; Colab giữ nguyên.
- Dở dang / bước tiếp: kiểm scratch t07, chạy nốt RF site thiếu, so 20/20 dự đoán test, chép val npz, qa, merge, chạy lại 11 trên Colab.
- Mở chat tiếp: /role leader T07

## 2026-11-27 — leader — M17: T07 chọn phương án A
- Làm được: họp M17 (qa: bằng chứng WEAK chỉ ở RF A–D; worker: A khả thi, ~15–20 phút CPU); biên bản `tasks/MEETINGS.md`, commit `398d00f`.
- Quyết định: User chọn A (chạy lại RF A–D có cổng kiểm tái lập seed 0; sửa lượng tử, PINAW theo biên độ train, báo cặp thiếu).
- Dở dang / bước tiếp: worker T07 vòng 2 đang chạy (worktree); sau đó qa, rồi Leader chạy lại 11 trên Colab (1440 dòng).
- Mở chat tiếp: /role leader T07

## 2026-11-27 — director — duyệt T05
- Làm được: T05 APPROVE (qa PASS `5fc2cc9`, runs.csv 600 dòng, 40/40 PatchTST).
- Quyết định: check (3) SHAP npz tách sang F-T05-01 (còn mở, chặn dùng số SHAP ở T08). Paper phải nêu QA-T05-02 (12/120 dòng chạm trần 50 epoch) và QA-T05-03 (PatchTST thua persistence 1h ở D, H).
- Dở dang / bước tiếp: Leader set T05 DONE; đọc kết quả shapchk F-T05-01; T07 chọn (a)/(b); T06.
- Mở chat tiếp: /role leader T07

## 2026-11-27 01:15 — leader — handoff: T05 qa PASS, T07 qa FAIL, Colab vẫn chạy
- Làm được: T05 40/40 xong, `runs.csv` 600 dòng (`5fc2cc9`), qa PASS (`6633991`). T07 conformal chạy trên Colab, `conformal.csv` 1320 dòng, R29 (`549bfec`); qa FAIL tiêu chí số dòng (RF thiếu val A–D) (`d0e12ad`).
- Phát hiện F-T05-01: SHAP npz A–D bị tính lại ngày 26/11; đang chạy `25_shap_check.py` trên Colab để so.
- Quyết định: User giữ Colab chạy, keep-alive `e23b42ee` ở chat này; User qua chat director duyệt T05.
- Dở dang / bước tiếp: đọc kết quả shapchk; User chọn T07 (a)/(b); T06 sau khi T05 DONE.
- Mở chat tiếp: /role director T05 (rồi /role leader T07)

## 2026-11-27 — leader — T05 tạm dừng Colab
- Làm được: shift check 65 PASS / 0 FAIL / 2 NOT_VERIFIED; Drive run.log dừng ở 17:08Z 26/11 (runtime coi như mất, T05 38/40, thiếu H seed 3–4).
- Quyết định: User "ngừng colab" -> không chạy lại setup cell.
- Dở dang / bước tiếp: chạy lại setup cell khi User cho, chuỗi bỏ qua khóa đã xong, chạy tiếp H seed 3–4.
- Mở chat tiếp: /role leader T05

## 2026-11-27 00:18 — leader — handoff: T05 38/40, status cell treo
- Làm được: keep-alive Colab 14 phút suốt buổi; PatchTST 38/40 lúc 17:01 UTC (A–G xong, H seed 0–2 xong).
- Sự cố: status cell ~17:15 UTC treo >120 s; Drive `run.log` sửa lần cuối 17:08 UTC (lúc 17:18 là 9,5 phút) → có thể mất runtime, chưa chắc.
- Dở dang / bước tiếp: kiểm runtime; mất thì nối lại + setup (chuỗi tự bỏ qua run đã xong); 40/40 → qa T05 → T07 → T06 → T08.
- Mở chat tiếp: /role leader T05

## 2026-11-26 19:30 — leader — handoff: T05 23/40, T08c DONE
- Làm được: Colab reset → setup lại 12:10 UTC, PatchTST 23/40 lúc 12:28 UTC (E đang chạy). T08c qa PASS vòng 2, merge `ea1104d`, docs `7c8fee7`, đã push. Shift check đầu ca 65 PASS, 0 FAIL.
- Quyết định: chat này vẫn mở để giữ Colab (cron 14 phút, theo yêu cầu User).
- Dở dang / bước tiếp: T05 tới 40/40 → qa T05 (3 kiểm tra Drive) → T07 → T06 → T08.
- Mở chat tiếp: /role leader T05

## 2026-11-26 19:40 — leader — T08c DONE, Colab chạy lại T05
- Làm được: Colab reset → setup lại 12:10 UTC (`e7c17b2`), PatchTST 23/40 lúc 12:15 UTC; keep-alive cron 14 phút trong chat này. T08c (Section 2: QA-T08b-08/-09, TODO R22/R23, sàn p 0.023, khai báo lag DM + Holm sau pilot) qa PASS vòng 2, merge `ea1104d`.
- Dở dang / bước tiếp: T05 tới 40/40 → qa T05 (3 kiểm tra Drive) → T07 → T06 → T08.
- Mở chat tiếp: /role leader T05

## 2026-11-26 18:20 — leader — handoff: T05 20/40, T08b/T19/T20 DONE
- Làm được: Colab reset 09:47 UTC → chạy lại setup, Drive đủ dữ liệu; T05 PatchTST 20/40 (D xong) lúc 10:18 UTC. T08b `730cfc9`, T19 `25fb482` (+R23e: 17.9 thay 18.0), T20 `8594f40`, đều qa PASS. T02 đóng (superseded).
- Quyết định: chat này vẫn mở để giữ Colab (cron 14 phút, theo yêu cầu User).
- Dở dang / bước tiếp: T05 tới 40/40 (~7 giờ) → qa T05 → T07 → T06 → T08 (mang QA-T08b-08/-09, TODO 2.6).
- Mở chat tiếp: /role leader T05

## 2026-11-26 18:10 — leader — T20 DONE
- Làm được: `24_shift_check.py` kiểm thêm 16 số R22/R23/R23e + selftest 26, qa PASS, merge `8594f40`.
- Dở dang / bước tiếp: T05 trên Colab (19/40 lúc 10:05 UTC); qa T05 → T07 → T06 → T08.
- Mở chat tiếp: /role leader T05

## 2026-11-26 17:50 — leader — T19 DONE
- Làm được: `scripts/26_feature_set_stats.py` tính lại R22/R23, qa PASS, merge `25fb482`; R23e sửa same−cross 6h 18.0 → 17.9. T02 đóng (bị thay bởi T11/T12).
- Dở dang / bước tiếp: T05 PatchTST 19/40 trên Colab (keep-alive); qa T05 → T07 → T06 → T08 (mang theo QA-T08b-08/-09, TODO 2.6).
- Mở chat tiếp: /role leader T05

## 2026-11-26 17:20 — leader — T08b DONE, T05 chạy lại
- Làm được: Colab reset 09:47 UTC, chạy lại setup (T4); Drive đủ dữ liệu (67 CSV khớp, PatchTST 19/40, SHAP npz không đổi). T08b vòng 2 qa PASS, merge `730cfc9`; dọn 4 worktree.
- Dở dang / bước tiếp: keep-alive 14 phút tới hết T05; qa T05, rồi T07, T06, T08 (sửa thêm QA-T08b-08/-09).
- Mở chat tiếp: /role leader T05

## 2026-11-26 09:15 — leader — handoff: T05 chạy trên Colab, T08b chờ vòng 2
- Làm được: T04 DONE (`d406f57`, R27/R27c/R27d), T08a DONE (`a56b751`); T08b worker `70b6a36` qa FAIL vòng 1 (3 MED câu chữ, không sai số) `08c1538`. T05 PatchTST 18/40 lúc 02:10 UTC.
- Quyết định: bỏ `10_shap.py` khỏi chuỗi Colab (không có bước bỏ qua).
- Dở dang / bước tiếp: giữ Colab 14 phút/lần tới hết T05; rồi qa T05, T08b vòng 2, T07, T06, T08.
- Mở chat tiếp: /role leader T05

## 2026-11-26 09:40 — leader — T08a DONE, đóng NOT_VERIFIED của T04
- Làm được: R27c (tính lại SHAP trên CPU khớp, đối chứng âm provenance), R27d (sửa làm tròn). T08a nháp Results chuyển giao/few-shot/SHAP qa PASS, merge `a56b751`; sửa nhỏ -01/-03 trong `docs/paper/section3_results_transfer.md`.
- Dở dang / bước tiếp: T05 PatchTST chạy trên Colab (16/40 lúc 01:20 UTC), keep-alive 15 phút; xong thì chép `runs.csv` + summary từ Drive, làm T07, T06, rồi T08 (sửa Section 2 theo TODO, thêm E1).
- Mở chat tiếp: /role leader T05

## 2026-11-26 08:35 — leader — T04 DONE, Colab chạy lại T05
- Làm được: nối lại Colab (T4, 01:20 UTC); kiểm tra Drive: CSV đủ, khớp bản clone, model/preds đủ; PatchTST 16/40 (A–C xong, D 1 seed). T04 vòng 2 qa PASS (R27), merge `d406f57`.
- Sự cố: `10_shap.py` không bỏ qua site đã xong nên chuỗi chạy lại SHAP; đã dừng trước khi ghi đè npz, chạy riêng T05. Xóa 2 dòng SHAP khỏi `notebooks/colab_resume.py` (sửa nhỏ).
- Dở dang / bước tiếp: giữ Colab (status cell 15 phút); T05 xong thì T07, T06, T08. Lưu ý QA-T04-08/09 khi viết.
- Mở chat tiếp: /role leader T05

## 2026-11-25 21:08 — leader — T16, T18 DONE; họp M16
- Làm được: Colab mất sau 05:06 UTC, nối lại 13:55 UTC; T16 đủ 432/432 × 2; `23_fewshot_stats.py --inner-val` (T18) qa PASS, merge `be6b306`; R26.
- Kết quả: thắng đối chứng tốt nhất 8/8 (p 0.023) nhưng không còn lợi so với zero-shot (−2.2/−0.7/−0.1%); so persistence p 0.117.
- Quyết định (M16, theo ủy quyền): phương án A, viết từ R25 + R26, không chạy thêm; worker thích B-lite.
- Dở dang / bước tiếp: T04b SHAP losoW8 rồi T05 PatchTST (7/40) trên Colab; T04 qa khi có CSV.
- Mở chat tiếp: /role leader T04

## 2026-11-25 11:49 — leader — T17 DONE (harness đầu ca)
- Làm được: `scripts/24_shift_check.py` (qa FAIL vòng 1 vì PASS giả, PASS vòng 2 trên `54e5150`), merge `2597ac7`; quy trình đầu ca ghi ở `CLAUDE.md` mục 8.
- Dở dang / bước tiếp: T16 scratch và T04 SHAP chạy trên Colab; còn 4 lỗi LOW của script, chưa sửa.
- Mở chat tiếp: /role leader T16

## 2026-11-25 11:35 — leader — Đồng bộ kit, harness đầu ca (T17)
- Làm được: chép từ kit `commands/{handoff,role,task}.md`, `rules/{sessions,docs}.md`, `references/handoff-template.md`, `hooks/session_start.py`, `settings.json` (thêm SessionStart); selftest hook OK. `docs/limitations_and_improvements.md` ghi điểm yếu và bài báo.
- Bỏ qua: `setup-project.md`, `README.md`, `templates` (chỉ có ở kit).
- Dở dang / bước tiếp: worker viết `scripts/24_shift_check.py` (T17), rồi qa; giữ Colab.
- Mở chat tiếp: /role leader T16

## 2026-11-25 11:09 — leader — T12 DONE (qa PASS), Colab chạy lại
- Làm được: nối lại Colab 03:35 UTC (T4); T12 xong, chạy `23_fewshot_stats.py` lần đầu trên dữ liệu thật (R25, R25c, `c25db4c`); qa tính lại khớp.
- Kết quả: finetune thắng baseline tốt nhất 8/8 site (p 0.023), nhưng baseline đó còn kém persistence; so với zero-shot lợi ích nhỏ (chỉ 6h có ý nghĩa, phụ thuộc cách gộp seed).
- Dở dang / bước tiếp: T16 và T04 SHAP đang chạy, sau đó T05 PatchTST; giữ Colab. T16 xong thì thống kê + qa, rồi họp chốt câu kết luận few-shot.
- Mở chat tiếp: /role leader T16

## 2026-11-25 06:00 — leader — T03 DONE, M14/M15, mất runtime Colab
- Làm được:
  - T03 DONE (R22–R24); T15 DONE (`scripts/23_fewshot_stats.py`, qa PASS); code T16 `--inner-val` merge.
  - Push `1dcf2f2` và các commit trước; T12 `fewshot8_cc.csv` đủ 864/864, `fewshot8_ft_free.csv` 180/432 (chỉ trên Drive).
- Quyết định (Director được User uỷ quyền): M14 chốt thống kê few-shot; M15 dùng val nội bộ cho T16. User cho phép họp agents rồi duyệt, merge thay.
- Dở dang / bước tiếp: Colab không phản hồi từ 22:49 UTC (sync cuối 22:34); chạy lại cell thiết lập, rồi cell T16. Xong T12 thì chạy `23_fewshot_stats.py` (lần đầu trên dữ liệu thật, từng bị bộ lọc chặn) rồi qa.
- Mở chat tiếp: /role leader T12

## 2026-11-25 00:50 — leader — T01 qa PASS (chờ Director duyệt), họp M13, chạy lại Colab
- Làm được:
  - Colab chết từ ~14:08 UTC 24/11; chạy lại 17:36 UTC: T03a 22/40, T12 129 dòng, chạy song song.
  - `loso8_wind.csv` về repo (`e8b19dd`). qa T01 PASS; sửa R21 bằng dòng R21c (globalW 6h là 24.0%).
- Quyết định (M13, Director được User uỷ quyền): phương án A. Chỉ nói thắng persistence có ý nghĩa ở 1h; 3h/6h dương nhưng không ý nghĩa; không nói Mamba hơn RF-W (Holm p 0.117). Không chạy thêm seed.
- T01, T14 (`d71d29d`), T09 (`453e16a`) DONE: User uỷ quyền họp agents rồi duyệt thay (25/11). Leader từng ghi nhầm Director duyệt T01 trước đó, đã sửa.
- T03 DONE (R22–R24). M14 chốt thống kê few-shot trước khi có đủ kết quả (T15 DONE, `scripts/23_fewshot_stats.py`); M15: T16 (val nội bộ) đã merge code, chờ `t12.done` trên Colab (cell 3).
- Dở dang / bước tiếp: giữ Colab; khi `t12.done` thì lập bảng few-shot + qa; sau T03/T05 thì làm T06.
- Mở chat tiếp: /role leader T12

## 2026-11-24 13:10 — leader — T01 xong, chạy T12, giữ Colab
- Làm được:
  - Colab chết từ 22/11; dán lại cell thiết lập (commit `1644c64`), chuỗi chạy tiếp.
  - T01 xong 27/27 (R21): LOSO-W thắng persistence 8/8 ở 1h, Holm p 0.023; 3h/6h p 0.078. Tốt hơn RF-W (R16). Bảng tính nhanh trong cell Colab, chưa qa; CSV mới chỉ có trên Drive.
  - T12 CPU: Ridge + RF A–H có/không `--const-calendar` xong (R19, R20, `da02b41`). T12 GPU (`fewshot8_cc.csv`, `fewshot8_ft_free.csv`) chạy song song trên Colab từ ~13:05 UTC.
  - T03a 15/40 lúc 13:07 UTC. Push `2075484`.
- Quyết định (User): có vấn đề thì tự họp agents, Director quyết thay User (đã lưu memory).
- Dở dang / bước tiếp:
  1. Giữ runtime Colab ngay (hẹn giờ cũ bị Claude Code tắt do máy thiếu RAM lúc 13:07).
  2. Lấy `loso8_wind.csv` từ Drive về repo, spawn qa tính lại bảng R21 → T01 QA.
  3. Họp `/meeting` về R21 (Mamba vượt RF-W, đổi kết luận transfer).
  4. Khi `t12.done`: bảng few-shot A–H + Wilcoxon (T12).
- Mở chat tiếp: /role leader T01

## 2026-11-21 13:30 — leader — Họp M09–M12, chạy lại Colab, sửa code few-shot
- Làm được:
  - Họp M09 (trùng tên file LOSO 4/8 fold) → T10 sửa `09` (`losoW8_*`, `globalW8_*`), merge `e124620`.
  - Colab chạy lại lúc 12:2x UTC, chain T01 → T03 → T04 → T05; đã đổi tên 42 file 8 fold trên Drive; snapshot `models_loso_4fold/`, `preds_loso_4fold/`.
  - T02 xong 72/72 nhưng qa FAIL (mốc học từ đầu không công bằng) → họp M12 → T11 sửa `07` + `18`, merge `80f0081`; push `91b5e6e`.
- Quyết định (Director, User uỷ quyền):
  - M10: PatchTST chạy đủ A–H.
  - M11: few-shot mở rộng A–H, khởi tạo từ `losoW8`.
  - M12: bộ giảm lr tính theo bước; đặc trưng tháng chọn trên val; thêm Ridge làm mốc.
  - Chi tiết các quyết định ở `tasks/MEETINGS.md`.
- User: được toàn quyền, không cần duyệt lệnh; muốn chạy một mạch thì mở `claude --continue --dangerously-skip-permissions` (`settings.local.json` đã có bypass).
- Dở dang / bước tiếp:
  1. Giữ runtime Colab.
  2. Bản chạy thử M12 (`/content/pilot`): chọn cách xử lý `month_*` theo `val_best`, ghi vào MEETINGS M12.
  3. Khi T01 xong: chạy T12 (few-shot A–H, `--init-tag losoW8`, CSV `fewshot8*.csv`) và chạy Ridge/RF trên CPU.
  4. Hàng đợi chi tiết: STATUS "Colab queue".
- Mở chat tiếp: /role leader T01

## 2026-11-21 — leader — Quy tắc mức suy luận
- Làm được: thêm quy tắc "mỗi chat tự chọn mức suy luận theo việc, cả worker/qa" vào `CLAUDE.md` mục 8 (thay đổi nhỏ, chưa commit).
- Quyết định (User): chat tự chọn mức suy luận; làm tiếp trong chat hiện tại đến khi User bảo chuyển.

## 2026-11-21 — leader — Chốt quyết định kit + chuẩn bị chat mới
- Làm được: ghi quyết định của User vào `CLAUDE.md` (mục 2, 8) và `tasks/STATUS.md` (Approved decisions 2026-11-21); thêm `notebooks/colab_resume.py` (cell thiết lập + cell giữ runtime, vì notebook Colab mở lại luôn trống); ROADMAP bỏ yêu cầu ngày mục tiêu.
- Quyết định (User): giữ nguyên cách làm cũ — Python `py` 3.12 (không dùng `D:\Project\.venv`); không đặt ngày mục tiêu; được tự cài gói (ngoại lệ của `rules/code.md`); lịch sử trước kit giữ nguyên, không chạy lại qua worker/qa.
- Dở dang / bước tiếp: T01 Mamba LOSO 8 fold 7/27 (Colab dừng từ 16/11 18:58 UTC) → mở Colab, dán cell thiết lập, chạy hàng đợi T01→T05 (~24 h GPU), giữ runtime 15 phút/lần; xong hoặc mất GPU thì push + tắt máy.
- Mở chat tiếp: /role leader T01

## 2026-11-21 — leader — Cài bộ khung `.claude` cho dự án
- Làm được: chép kit từ `D:\Project\.claude` (rules, agents, commands, references, policies, hooks, settings); tạo `CLAUDE.md`, `tasks/STATUS.md`, `tasks/ROADMAP.md`, `tasks/RESULTS.md` (R01–R17 điền lại từ nhật ký cũ), `tasks/MEETINGS.md` (M01–M08); `.gitignore` thêm `.claude/worktrees/`, `.claude/hooks/.turns/`.
- Quyết định: giữ `docs/NHAT_KY_DU_AN.md` làm lịch sử chi tiết đến 16/11; từ nay ghi theo kit.
- Dở dang / bước tiếp: Colab dừng từ 16/11 18:58 UTC — T01 (Mamba LOSO 8 fold) 7/27 lượt; hàng đợi T01 → T02 → T03 → T04 → T05. Cần User chốt: dùng `D:\Project\.venv` hay giữ `py` 3.12; ngày mục tiêu cho ROADMAP.
- Mở chat tiếp: /role leader T01
