# -*- coding: utf-8 -*-
"""Quy tắc hoa hồng Core & Neo — TB 710/2026/CV-AFFINA (hiệu lực 01/11/2026) + bảng DS Hoa Hồng T11-2026.
Dữ liệu này chỉ đi vào gói mã hóa của từng tài khoản, không nằm trong index.html công khai.
sp[tên sản phẩm trong dashboard] = [thưởng DSA bán mới, thưởng DSA tái tục, hệ số G1, nhóm 'G1'/'G2', ghi chú]"""
SP = {
 'Affina 100':[.18,.13,1.0,'G1',''],
 'Sức Khoẻ Tâm An (SKTA)':[.18,.13,1.0,'G1',''],
 'Affina_Sống_Khỏe':[.18,.13,.8,'G1',''],
 'Affina Care':[.13,.13,.5,'G1','Bảng chỉ ghi Affina Care tái tục (13%, G1 50%); đơn mới tạm tính như tái tục'],
 'Bảo Việt An Gia':[.18,.18,.05,'G1',''],
 'Bảo Việt InterCare':[.18,.18,.05,'G1',''],
 'Bảo Việt Tâm Bình':[.18,.18,.05,'G1',''],
 'MIC Care':[.18,.18,.05,'G1',''],
 'VBI Care':[.18,.18,.05,'G1','Tạm tính mức 7–<50 tuổi (18%); dưới 7 tuổi 14%, trên 50 tuổi 16%'],
 'Sức khoẻ khác (Healthcare, Medical Care, Foundation…)':[.16,.12,.05,'G1','Tạm tính theo Liberty (mới 16%, tái tục 12%); các nhà BH khác có mức khác'],
 'Tai nạn cá nhân / 24-7':[.24,.24,.05,'G1','Tạm tính 24% (PVI); AAA/MIC 28%, Bảo Việt 20%'],
 'Bảo hiểm du lịch':[.30,.30,.10,'G1','Tạm tính 30%; Cathay/AAA trong nước 40%, VBI 25%'],
 'TNDS xe máy':[.65,.65,0,'G2','Tạm tính 65% (PVI Digital 60%)'],
 'Lái/phụ xe & người ngồi trên xe':[.65,.65,0,'G2',''],
 'TNDS ô tô':[.45,.45,0,'G2','Tạm tính 45% (DBV Nghệ An/PVI Digital); các nhà BH khác 2–40%'],
 'Vật chất xe ô tô':[.12,.12,0,'G2','Tạm tính 12%; các nhà BH khác 8–16%'],
}
HH = dict(
 from_ym=2026*12+10,                 # T11/2026
 ch=['Core Agency','Neo'],           # kênh CTV áp dụng TB 710
 sp=SP,
 ov={'1':.02,'2':.01,'3':.005},      # thưởng quản lý G2: BDM / BDD / VCD
 tg={'1':200_000_000,'2':450_000_000},  # chỉ tiêu phí G1 quy đổi / tháng
 sup=20_000_000,                     # phí hỗ trợ tối đa BDM, BDD
 kpib=[[2.0,15_000_000],[1.5,10_000_000],[1.0,5_000_000]],   # thưởng KPI tháng BDM
 vcd=.03,                            # VCD năm đầu: 3% phí G1 quy đổi
 team=2_000_000,                     # thưởng đội ngũ BDD: 2tr / BDM trực tiếp khi cả hai ≥ 80% KPI
)
