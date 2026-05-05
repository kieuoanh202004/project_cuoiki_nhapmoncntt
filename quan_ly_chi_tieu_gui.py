import tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime
import json
import os

DATA_FILE = "dulieu_chitieu_gui.json"
app_data = {"transactions": [], "budgets": {}}

# ================= XỬ LÝ DỮ LIỆU (HƯỚNG THỦ TỤC) =================
def load_data():
    """Đọc dữ liệu từ file JSON vào biến toàn cục."""
    global app_data
    try:
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                app_data = json.load(f)
    except Exception as e:
        app_data = {"transactions": [], "budgets": {}}

def save_data():
    """Lưu dữ liệu biến toàn cục xuống file JSON."""
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(app_data, f, ensure_ascii=False, indent=4)

def check_ngan_sach(thang, danh_muc):
    """Kiểm tra và cảnh báo nếu vượt ngân sách đã đặt cho tháng."""
    ns = app_data["budgets"].get(thang, {}).get(danh_muc)
    if ns is not None:
        tong_chi = sum(gd["so_tien"] for gd in app_data["transactions"] 
                       if gd["loai"] == "chi" and gd["ngay"].startswith(thang) and gd["danh_muc"] == danh_muc)
        if tong_chi > ns:
            vuot = tong_chi - ns
            messagebox.showwarning(
                "CẢNH BÁO", 
                f"Vượt ngân sách {danh_muc} tháng {thang}!\nNgân sách: {ns:,.0f} đ\nĐã chi: {tong_chi:,.0f} đ\nVượt: {vuot:,.0f} đ"
            )

def them_giao_dich():
    loai = var_loai.get()
    tien = entry_sotien.get()
    dm = entry_danhmuc.get().strip().capitalize()
    ngay = entry_ngay.get().strip()
    gc = entry_ghichu.get().strip()

    if not tien.isdigit():
        messagebox.showerror("Lỗi", "Số tiền phải là số!")
        return
    if not dm:
        messagebox.showerror("Lỗi", "Danh mục không được để trống!")
        return
        
    if not ngay:
        ngay = datetime.now().strftime("%Y-%m-%d")
        
    app_data["transactions"].append({
        "id": datetime.now().strftime("%Y%m%d%H%M%S"),
        "loai": loai,
        "so_tien": float(tien),
        "danh_muc": dm,
        "ngay": ngay,
        "ghi_chu": gc
    })
    
    save_data()
    messagebox.showinfo("Thành công", f"Đã thêm giao dịch {loai.upper()}!")
    
    entry_sotien.delete(0, tk.END)
    entry_danhmuc.delete(0, tk.END)
    entry_ghichu.delete(0, tk.END)
    
    # Nếu là chi tiêu, gọi hàm cảnh báo ngân sách
    if loai == "chi":
        check_ngan_sach(ngay[:7], dm)
        
    hien_thi_danh_sach()
    tinh_tiet_kiem()

def hien_thi_danh_sach():
    # Xoá bảng cũ
    for row in tree.get_children():
        tree.delete(row)
        
    # Lấy tháng cần lọc
    thang_loc = entry_loc_thang.get().strip()
    
    # Hiển thị lại dữ liệu
    for gd in app_data["transactions"]:
        if thang_loc and not gd["ngay"].startswith(thang_loc):
            continue
            
        d = "+" if gd['loai'] == 'thu' else "-"
        tree.insert("", tk.END, values=(
            gd["ngay"], 
            gd["loai"].upper(), 
            gd["danh_muc"], 
            f"{d}{gd['so_tien']:,.0f} đ", 
            gd["ghi_chu"]
        ))

def load_tat_ca():
    entry_loc_thang.delete(0, tk.END)
    hien_thi_danh_sach()

def thiet_lap_ngan_sach():
    thang = entry_thang_ns.get().strip()
    dm = entry_danhmuc_ns.get().strip().capitalize()
    ns = entry_ns.get().strip()

    if not thang or not dm:
        messagebox.showerror("Lỗi", "Thiếu tháng hoặc danh mục!")
        return
        
    if not ns.isdigit():
        messagebox.showerror("Lỗi", "Số tiền ngân sách phải là số!")
        return
        
    if thang not in app_data["budgets"]:
        app_data["budgets"][thang] = {}
        
    app_data["budgets"][thang][dm] = float(ns)
    save_data()
    messagebox.showinfo("Thành công", f"Đã đặt ngân sách {dm} trong tháng {thang}:\n{float(ns):,.0f} đ")
    entry_danhmuc_ns.delete(0, tk.END)
    entry_ns.delete(0, tk.END)

def tinh_tiet_kiem():
    text_tk.delete(1.0, tk.END)
    # Lấy tập hợp các tháng
    thang_set = {gd["ngay"][:7] for gd in app_data["transactions"]}
    
    if not thang_set:
        text_tk.insert(tk.END, "Chưa có dữ liệu giao dịch để thống kê.")
        return
        
    tong_thu_cd = 0
    tong_chi_cd = 0
    
    for thang in sorted(list(thang_set)):
        thu = sum(gd["so_tien"] for gd in app_data["transactions"] if gd["loai"] == "thu" and gd["ngay"].startswith(thang))
        chi = sum(gd["so_tien"] for gd in app_data["transactions"] if gd["loai"] == "chi" and gd["ngay"].startswith(thang))
        tong_thu_cd += thu
        tong_chi_cd += chi
        
        tiet_kiem = thu - chi
        cd = tong_thu_cd - tong_chi_cd
        
        chuoi = f"=== THÁNG {thang} ===\n"
        chuoi += f" + Tổng thu   : {thu:,.0f} đ\n"
        chuoi += f" - Tổng chi   : {chi:,.0f} đ\n"
        chuoi += f" -> Tiết kiệm : {tiet_kiem:,.0f} đ\n"
        chuoi += f" ==> TỔNG TÍCH LŨY TỚI {thang}: {cd:,.0f} đ\n\n"
        
        text_tk.insert(tk.END, chuoi)

def tao_giao_dien():
    global var_loai, entry_sotien, entry_danhmuc, entry_ngay, entry_ghichu
    global tree, text_tk, entry_loc_thang
    global entry_thang_ns, entry_danhmuc_ns, entry_ns
    
    root = tk.Tk()
    root.title("Ứng dụng quản lý chi tiêu (GUI)")
    root.geometry("850x600")

    notebook = ttk.Notebook(root)
    notebook.pack(expand=True, fill='both', padx=5, pady=5)

    tab1 = ttk.Frame(notebook)
    notebook.add(tab1, text="Giao dịch & Bộ Lọc")
    
    frame_nhap = tk.LabelFrame(tab1, text="Thêm Giao Dịch", padx=10, pady=10)
    frame_nhap.pack(fill="x", padx=10, pady=5)

    tk.Label(frame_nhap, text="Loại:").grid(row=0, column=0, sticky="w", pady=2)
    var_loai = tk.StringVar(value="chi")
    tk.Radiobutton(frame_nhap, text="Chi (Tiêu tiền)", variable=var_loai, value="chi").grid(row=0, column=1, sticky="w")
    tk.Radiobutton(frame_nhap, text="Thu (Kiếm tiền)", variable=var_loai, value="thu").grid(row=0, column=2, sticky="w")

    tk.Label(frame_nhap, text="Số tiền:").grid(row=1, column=0, sticky="w", pady=2)
    entry_sotien = ttk.Entry(frame_nhap, width=30)
    entry_sotien.grid(row=1, column=1, columnspan=2)

    tk.Label(frame_nhap, text="Danh mục:").grid(row=2, column=0, sticky="w", pady=2)
    entry_danhmuc = ttk.Entry(frame_nhap, width=30)
    entry_danhmuc.grid(row=2, column=1, columnspan=2)

    tk.Label(frame_nhap, text="Ngày(YYYY-MM-DD):").grid(row=3, column=0, sticky="w", pady=2)
    entry_ngay = ttk.Entry(frame_nhap, width=30)
    entry_ngay.grid(row=3, column=1, columnspan=2)
    tk.Label(frame_nhap, text="(Trống để lấy hôm nay)").grid(row=3, column=3, sticky="w", padx=5)

    tk.Label(frame_nhap, text="Ghi chú:").grid(row=4, column=0, sticky="w", pady=2)
    entry_ghichu = ttk.Entry(frame_nhap, width=30)
    entry_ghichu.grid(row=4, column=1, columnspan=2)

    ttk.Button(frame_nhap, text="Lưu Giao Dịch", command=them_giao_dich).grid(row=5, column=1, pady=10)

    frame_loc = tk.Frame(tab1)
    frame_loc.pack(fill="x", padx=10, pady=5)
    tk.Label(frame_loc, text="Lọc theo tháng (YYYY-MM):").pack(side="left")
    entry_loc_thang = ttk.Entry(frame_loc, width=15)
    entry_loc_thang.pack(side="left", padx=5)
    ttk.Button(frame_loc, text="Tìm kiếm", command=hien_thi_danh_sach).pack(side="left")
    ttk.Button(frame_loc, text="Tất cả", command=load_tat_ca).pack(side="left", padx=5)

    tree = ttk.Treeview(tab1, columns=("Ngay", "Loai", "DanhMuc", "SoTien", "GhiChu"), show="headings", height=8)
    for col, txt in zip(tree["columns"], ["Ngày", "Loại", "Danh mục", "Số tiền", "Ghi chú"]):
        tree.heading(col, text=txt)
    tree.column("Loai", width=60, anchor="center")
    tree.column("SoTien", anchor="e")
    tree.pack(expand=True, fill="both", padx=10, pady=5)

    tab2 = ttk.Frame(notebook)
    notebook.add(tab2, text="Ngân sách & Thống kê")

    frame_ns = tk.LabelFrame(tab2, text="Phân Bổ Ngân Sách", padx=10, pady=10)
    frame_ns.pack(fill="x", padx=10, pady=10)

    tk.Label(frame_ns, text="Tháng (YYYY-MM):").grid(row=0, column=0, padx=5, pady=5)
    entry_thang_ns = ttk.Entry(frame_ns, width=15)
    entry_thang_ns.grid(row=0, column=1, padx=5, pady=5)

    tk.Label(frame_ns, text="Danh mục:").grid(row=0, column=2, padx=5, pady=5)
    entry_danhmuc_ns = ttk.Entry(frame_ns, width=20)
    entry_danhmuc_ns.grid(row=0, column=3, padx=5, pady=5)

    tk.Label(frame_ns, text="Số tiền:").grid(row=1, column=0, padx=5, pady=5)
    entry_ns = ttk.Entry(frame_ns, width=15)
    entry_ns.grid(row=1, column=1, padx=5, pady=5)

    ttk.Button(frame_ns, text="Thiết lập ngân sách", command=thiet_lap_ngan_sach).grid(row=1, column=3, pady=5)

    frame_tk = tk.LabelFrame(tab2, text="Báo Cáo Tiến Trình & Tiết Kiệm (Cộng Dồn)", padx=10, pady=10)
    frame_tk.pack(fill="both", expand=True, padx=10, pady=5)
    
    text_tk = tk.Text(frame_tk, font=("Consolas", 10))
    text_tk.pack(fill="both", expand=True)

    load_data()
    hien_thi_danh_sach()
    tinh_tiet_kiem()
    
    root.mainloop()

if __name__ == "__main__":
    tao_giao_dien()
