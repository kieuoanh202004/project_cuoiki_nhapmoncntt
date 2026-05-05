import json
import os
from datetime import datetime

DATA_FILE = "dulieu_chitieu.json"

def load_data():
    """Đọc dữ liệu từ file JSON. Trả về dict chứa danh sách giao dịch và ngân sách."""
    if not os.path.exists(DATA_FILE):
        return {"transactions": [], "budgets": {}}
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return {"transactions": [], "budgets": {}}

def save_data(data):
    """Lưu dữ liệu vào file JSON."""
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def kiem_tra_ngan_sach(data, ngay_giao_dich, danh_muc):
    """Cảnh báo chi vượt ngân sách. Được gọi mỗi khi thêm mới 'chi'."""
    thang = ngay_giao_dich[:7] # Lấy chuỗi YYYY-MM
    
    # Lấy ngân sách đã thiết lập (nếu có)
    ngan_sach_thang = data["budgets"].get(thang, {})
    ngan_sach_danh_muc = ngan_sach_thang.get(danh_muc)
    
    if ngan_sach_danh_muc is not None:
        # Tính tổng chi của danh mục trong tháng bằng list comprehension và sum
        tong_chi = sum([gd["so_tien"] for gd in data["transactions"] 
                        if gd["loai"] == "chi" and gd["ngay"].startswith(thang) and gd["danh_muc"] == danh_muc])
            
        if tong_chi > ngan_sach_danh_muc:
            vuot = tong_chi - ngan_sach_danh_muc
            print(f"\n[! CẢNH BÁO !] Bạn đã chi vượt ngân sách '{danh_muc}' trong tháng {thang}!")
            print(f"Tổng đã chi: {tong_chi:,.0f} đ / Ngân sách cho phép: {ngan_sach_danh_muc:,.0f} đ")
            print(f"Số tiền vượt mức: {vuot:,.0f} đ\n")

def nhap_giao_dich(data):
    """1. Nhập thu/chi với danh mục"""
    print("\n" + "="*30)
    print("--- THÊM GIAO DỊCH MỚI ---")
    loai_gd = input("Nhập loại giao dịch (thu / chi): ").strip().lower()
    if loai_gd not in ["thu", "chi"]:
        print("Lỗi: Loại giao dịch không hợp lệ!")
        return

    so_tien = input("Nhập số tiền: ")
    if not so_tien.isdigit():
        print("Lỗi: Số tiền phải là số nguyên!")
        return
    so_tien = float(so_tien)

    danh_muc = input("Nhập danh mục (vd: Ăn uống, Học tập, Lương...): ").strip().capitalize()
    ngay_tao = input("Nhập ngày giao dịch (YYYY-MM-DD) hoặc Enter lấy ngày hôm nay: ").strip()
    
    if ngay_tao == "":
        ngay_tao = datetime.now().strftime("%Y-%m-%d")
    else:
        try:
            datetime.strptime(ngay_tao, "%Y-%m-%d")
        except ValueError:
            print("Lỗi: Định dạng ngày không hợp lệ!")
            return
            
    ghi_chu = input("Nhập ghi chú thêm: ").strip()

    # Sử dụng dictionary để lưu trữ thông tin về một giao dịch
    giao_dich_moi = {
        "id": datetime.now().strftime("%Y%m%d%H%M%S"),
        "loai": loai_gd,
        "so_tien": so_tien,
        "danh_muc": danh_muc,
        "ngay": ngay_tao,
        "ghi_chu": ghi_chu
    }

    # Cập nhật danh sách giao dịch
    data["transactions"].append(giao_dich_moi)
    print(f"-> Đã thêm giao dịch [{loai_gd.upper()}] thành công!")
    
    # Kiểm tra cảnh báo ngân sách nếu là Chi
    if loai_gd == "chi":
        kiem_tra_ngan_sach(data, ngay_tao, danh_muc)

def phan_bo_ngan_sach(data):
    """2. Phân bổ ngân sách cho từng danh mục theo tháng."""
    print("\n" + "="*30)
    print("--- PHÂN BỔ NGÂN SÁCH ---")
    thang = input("Nhập tháng để phân bổ ngân sách (YYYY-MM): ").strip()
    try:
        datetime.strptime(thang, "%Y-%m")
    except ValueError:
        print("Lỗi: Định dạng tháng không hợp lệ!")
        return

    danh_muc = input("Nhập danh mục cần đặt ngân sách (vd: Ăn uống): ").strip().capitalize()
    ngan_sach = input(f"Nhập số tiền ngân sách tối đa cho {danh_muc} (tháng {thang}): ")
    
    if not ngan_sach.isdigit():
        print("Lỗi: Số tiền ngân sách phải là số!")
        return

    # Nếu tháng chưa có trong sổ ngân sách thì thêm vào
    if thang not in data["budgets"]:
        data["budgets"][thang] = {}
        
    data["budgets"][thang][danh_muc] = float(ngan_sach)
    print(f"-> Đã thiết lập ngân sách {float(ngan_sach):,.0f} đ cho danh mục '{danh_muc}' vào tháng {thang}.")

def loc_giao_dich(data):
    """4. Lọc giao dịch theo tháng, danh mục."""
    print("\n" + "="*30)
    print("--- LỌC GIAO DỊCH ---")
    thang_loc = input("Nhập tháng để lọc (YYYY-MM) hoặc bấm Enter bỏ qua: ").strip()
    danh_muc_loc = input("Nhập danh mục để lọc hoặc bấm Enter bỏ qua: ").strip().capitalize()
    
    ket_qua = data["transactions"]
    
    # Lọc qua các điều kiện
    if thang_loc:
        ket_qua = [gd for gd in ket_qua if gd["ngay"].startswith(thang_loc)]
    if danh_muc_loc:
        ket_qua = [gd for gd in ket_qua if gd["danh_muc"] == danh_muc_loc]
        
    if not ket_qua:
        print("=> Không tìm thấy giao dịch nào phù hợp với bộ lọc!")
        return
        
    print(f"\n=> TÌM THẤY {len(ket_qua)} GIAO DỊCH:")
    # Tuple để hiển thị thông tin dạng bảng đơn giản
    mau_in = "{:<12} | {:<4} | {:<15} | {:<15} | {}"
    print(mau_in.format("Ngày", "Loại", "Danh Mục", "Số Tiền", "Ghi chú"))
    print("-" * 65)
    for gd in ket_qua:
        dau = "+" if gd['loai'] == 'thu' else "-"
        tien_str = f"{dau}{gd['so_tien']:,.0f} đ"
        print(mau_in.format(gd['ngay'], gd['loai'].upper(), gd['danh_muc'], tien_str, gd['ghi_chu']))

def tinh_khoan_tiet_kiem(data):
    """5. Tính khoản tiết kiệm được sau mỗi tháng (cộng dồn từ các tháng trước)."""
    print("\n" + "="*30)
    print("--- THỐNG KÊ TIẾT KIỆM CỘNG DỒN ---")
    
    # Gom nhóm các tháng bằng Set (set comprehension) để tránh trùng lặp
    thang_set = {gd["ngay"][:7] for gd in data["transactions"]}
    # Chuyển set về list và sắp xếp
    danh_sach_thang = sorted(list(thang_set))
    
    if not danh_sach_thang:
        print("Chưa có bất kỳ giao dịch nào để thống kê!")
        return

    tong_thu_cong_don = 0
    tong_chi_cong_don = 0
    
    for thang in danh_sach_thang:
        # Sử dụng tuple kết hợp sum ()
        thu_thang = sum((gd["so_tien"] for gd in data["transactions"] if gd["loai"] == "thu" and gd["ngay"].startswith(thang)))
        chi_thang = sum((gd["so_tien"] for gd in data["transactions"] if gd["loai"] == "chi" and gd["ngay"].startswith(thang)))
        
        # Công thức tính tiết kiệm
        tiet_kiem_thang = thu_thang - chi_thang
        
        # Cộng dồn qua các tháng
        tong_thu_cong_don += thu_thang
        tong_chi_cong_don += chi_thang
        tiet_kiem_cong_don = tong_thu_cong_don - tong_chi_cong_don
        
        print(f"\n[ THÁNG {thang} ]")
        print(f"  + Tổng thu:    {thu_thang:,.0f} đ")
        print(f"  - Tổng chi:    {chi_thang:,.0f} đ")
        print(f"  => Dư tháng này: {tiet_kiem_thang:,.0f} đ")
        print(f"  ==> TỔNG TIẾT KIỆM CỘNG DỒN (Tới tháng {thang}): {tiet_kiem_cong_don:,.0f} đ")
        print("-" * 40)

def hien_thi_menu():
    """Hiển thị menu điều khiển bằng String Formatting"""
    menu_chinh = """
==================================================
        ỨNG DỤNG QUẢN LÝ CHI TIÊU CÁ NHÂN
==================================================
1. Thêm giao dịch (Thu / Chi)
2. Phân bổ ngân sách theo tháng
3. Xem / Lọc giao dịch
4. Tính tiền tiết kiệm và Thống kê
5. Xóa toàn bộ dữ liệu (Reset)
0. Thoát chương trình
==================================================
"""
    print(menu_chinh)

def main():
    """Hàm chạy chương trình chính sử dụng Lập trình thủ tục"""
    # Khởi tạo dữ liệu
    bien_du_lieu = load_data()
    
    while True:
        hien_thi_menu()
        lua_chon = input("Mời bạn chọn chức năng (0-5): ").strip()
        
        if lua_chon == "1":
            nhap_giao_dich(bien_du_lieu)
            save_data(bien_du_lieu)
            
        elif lua_chon == "2":
            phan_bo_ngan_sach(bien_du_lieu)
            save_data(bien_du_lieu)
            
        elif lua_chon == "3":
            loc_giao_dich(bien_du_lieu)
            
        elif lua_chon == "4":
            tinh_khoan_tiet_kiem(bien_du_lieu)
            
        elif lua_chon == "5":
            xac_nhan = input("Bạn có chắc muốn xóa tất cả dữ liệu? (y/n): ")
            if xac_nhan.lower() == 'y':
                bien_du_lieu = {"transactions": [], "budgets": {}}
                save_data(bien_du_lieu)
                print("Đã xóa dữ liệu!")
                
        elif lua_chon == "0":
            print("Cảm ơn bạn đã sử dụng chương trình!")
            break
            
        else:
            print("Lựa chọn không hợp lệ. Vui lòng nhập lại!")

if __name__ == "__main__":
    main()
