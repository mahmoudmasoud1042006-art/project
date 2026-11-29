import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import date, timedelta, datetime
from PIL import Image, ImageTk
import os, shutil
from database.db import Database

BG = "#EEF2F7"
SIDEBAR_BG = "#0F172A"
PRIMARY = "#2563EB"
GREEN = "#059669"
RED = "#DC2626"
ORANGE = "#EA580C"
TEXT_DARK = "#0F172A"
TEXT_GRAY = "#64748B"

LANGS = {
    "ar": {"dashboard":"لوحة التحكم","members":"الأعضاء","trainers":"المدربين","memberships":"الاشتراكات","payments":"المدفوعات والإيرادات","attendance":"تسجيل الحضور","plans":"الخطط والأسعار","lang_btn":"🌐 English","search":"بحث:","add_member":"إضافة عضو","add_trainer":"إضافة مدرب","delete":"حذف المحدد","list_members":"قائمة الأعضاء","list_trainers":"قائمة المدربين","list_payments":"قائمة المدفوعات","list_att":"قائمة الحضور","total_rev":"إجمالي الإيرادات","clear":"🗑️ مسح كل المدفوعات","add_pay":"إضافة دفع","new_sub":"اشتراك جديد","add_plan":"إضافة خطة","att_btn":"تسجيل حضور","code":"الكود","type":"النوع","member":"عضو","trainer":"مدرب","type_1":"اكتب 1 بس","photo_member":"📷 إضافة / تغيير صورة العضو","photo_trainer":"📷 إضافة / تغيير صورة المدرب","pick_photo":"📷 اختر صورة","no_photo":"👤  مفيش صورة","photo_picked":"  ✅ تم اختيار الصورة"},
    "en": {"dashboard":"Dashboard","members":"Members","trainers":"Trainers","memberships":"Memberships","payments":"Payments","attendance":"Attendance","plans":"Plans & Prices","lang_btn":"🌐 عربي","search":"Search:","add_member":"Add Member","add_trainer":"Add Trainer","delete":"Delete Selected","list_members":"Members List","list_trainers":"Trainers List","list_payments":"Payments List","list_att":"Attendance List","total_rev":"Total Revenue","clear":"🗑️ Clear All Payments","add_pay":"Add Payment","new_sub":"New Membership","add_plan":"Add Plan","att_btn":"Check In","code":"Code","type":"Type","member":"Member","trainer":"Trainer","type_1":"Type 1 only","photo_member":"📷 Add / Change Member Photo","photo_trainer":"📷 Add / Change Trainer Photo","pick_photo":"📷 Pick Photo","no_photo":"👤  No Photo","photo_picked":"  ✅ Photo Selected"},
}

class FitZoneApp:
    def __init__(self, root):
        self.root = root
        self.root.title("FitZone - Fitness Management")
        self.root.state('zoomed')
        self.root.configure(bg=BG)
        self.db = Database()
        self.lang = "ar"
        self.current_page = "dashboard"
        self.last_att_photo = None
        self.last_att_name = ""
        self.temp_member_photo = ""
        self.temp_trainer_photo = ""
        self.show_splash()

    def T(self, k):
        return LANGS[self.lang].get(k, k)
    def toggle_lang(self):
        self.lang = "en" if self.lang == "ar" else "ar"
        getattr(self, f"show_{self.current_page}")()

    # ===== الصور =====
    def choose_photo(self, kind, person_id):
        path = filedialog.askopenfilename(title="اختر صورة", filetypes=[("Images", "*.png *.jpg *.jpeg")])
        if not path: return
        os.makedirs("photos", exist_ok=True)
        ext = os.path.splitext(path)[1]
        new_path = f"photos/{kind}_{person_id}{ext}"
        shutil.copy(path, new_path)
        if kind == "member": self.db.update_member_photo(person_id, new_path)
        else: self.db.update_trainer_photo(person_id, new_path)
        messagebox.showinfo("تم", "اتحفظت الصورة ✅")
        self.goto(self.current_page)

    def save_photo_for_new(self, kind, person_id, temp_path):
        if not temp_path: return
        os.makedirs("photos", exist_ok=True)
        ext = os.path.splitext(temp_path)[1]
        new_path = f"photos/{kind}_{person_id}{ext}"
        shutil.copy(temp_path, new_path)
        if kind == "member": self.db.update_member_photo(person_id, new_path)
        else: self.db.update_trainer_photo(person_id, new_path)

    def load_photo(self, path, size=(80, 80)):
        try:
            if not path or not os.path.exists(path): return None
            img = Image.open(path).resize(size)
            return ImageTk.PhotoImage(img)
        except: return None

    def show_big_photo(self, path, name):
        if not path or not os.path.exists(path):
            messagebox.showinfo("مفيش صورة", "الشخص ده لسه ملوش صورة"); return
        win = tk.Toplevel(self.root)
        win.title(name)
        win.geometry("440x500")
        win.configure(bg="white")
        img = Image.open(path)
        img.thumbnail((400, 400))
        photo = ImageTk.PhotoImage(img)
        lbl = tk.Label(win, image=photo, bg="white")
        lbl.image = photo
        lbl.pack(expand=True, pady=10)
        tk.Label(win, text=name, font=("Segoe UI", 15, "bold"), bg="white").pack(pady=10)
        tk.Button(win, text="إغلاق", bg=PRIMARY, fg="white", font=("Segoe UI", 11, "bold"), relief="flat", padx=20, command=win.destroy).pack(pady=10)

    def show_splash(self):
        for w in self.root.winfo_children(): w.destroy()
        f = tk.Frame(self.root, bg=SIDEBAR_BG)
        f.pack(fill="both", expand=True)
        tk.Label(f, text="Welcome to", font=("Segoe UI", 26), bg=SIDEBAR_BG, fg="white").pack(expand=True, anchor="s", pady=(0,2))
        tk.Label(f, text="FitZone", font=("Segoe UI", 64, "bold"), bg=SIDEBAR_BG, fg=PRIMARY).pack(anchor="n")
        tk.Label(f, text="FITNESS  •  STRENGTH  •  DISCIPLINE", font=("Segoe UI", 11), bg=SIDEBAR_BG, fg="#94A3B8").pack(pady=12)
        tk.Label(f, text="Loading...", font=("Segoe UI", 11), bg=SIDEBAR_BG, fg="#64748B").pack(pady=10)
        self.root.after(3000, self.build_main)

    def build_main(self):
        for w in self.root.winfo_children(): w.destroy()
        sidebar = tk.Frame(self.root, bg=SIDEBAR_BG, width=260)
        sidebar.pack(side="right", fill="y")
        sidebar.pack_propagate(False)
        tk.Label(sidebar, text="🏋️ FitZone", font=("Segoe UI", 24, "bold"), bg=SIDEBAR_BG, fg="white").pack(pady=(18,2))
        tk.Label(sidebar, text="FITNESS MANAGEMENT", font=("Segoe UI", 9), bg=SIDEBAR_BG, fg="#94A3B8").pack(pady=(0,18))
        tk.Button(sidebar, text=self.T("lang_btn"), bg="white", fg=TEXT_DARK, font=("Segoe UI", 11, "bold"), relief="flat", pady=8, command=self.toggle_lang).pack(fill="x", padx=16, pady=(0,16))
        menus = [("🏠  " + self.T("dashboard"), "dashboard"), ("👥  " + self.T("members"), "members"), ("💪  " + self.T("trainers"), "trainers"), ("📋  " + self.T("memberships"), "memberships"), ("💰  " + self.T("payments"), "payments"), ("✅  " + self.T("attendance"), "attendance"), ("⚙️  " + self.T("plans"), "plans")]
        for txt, page in menus:
            is_active = (self.current_page == page)
            bg = PRIMARY if is_active else "#1E293B"
            tk.Button(sidebar, text=txt, bg=bg, fg="white", font=("Segoe UI", 12), relief="flat", anchor="e", pady=11, activebackground=PRIMARY, command=lambda p=page: self.goto(p)).pack(fill="x", padx=14, pady=3)
        tk.Label(sidebar, text=datetime.now().strftime("%d %B %Y"), font=("Segoe UI", 10), bg=SIDEBAR_BG, fg="#94A3B8").pack(side="bottom", pady=14)
        self.main_frame = tk.Frame(self.root, bg=BG)
        self.main_frame.pack(side="left", fill="both", expand=True)
        header = tk.Frame(self.main_frame, bg="white", height=62)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="FitZone  •  " + self.T(self.current_page), font=("Segoe UI", 15, "bold"), bg="white", fg=TEXT_DARK).pack(side="left", padx=22)
        tk.Button(header, text=self.T("lang_btn"), bg=BG, fg=TEXT_DARK, font=("Segoe UI", 10, "bold"), relief="flat", padx=14, pady=6, command=self.toggle_lang).pack(side="right", padx=18)
        tk.Label(header, text="👤 Admin", font=("Segoe UI", 11), bg="white", fg=TEXT_GRAY).pack(side="right", padx=6)
        self.content = tk.Frame(self.main_frame, bg=BG)
        self.content.pack(fill="both", expand=True)
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", font=("Segoe UI", 11), rowheight=34, background="white", fieldbackground="white", borderwidth=0)
        style.configure("Treeview.Heading", font=("Segoe UI", 11, "bold"), background=SIDEBAR_BG, foreground="white", relief="flat", padding=8)
        style.map("Treeview", background=[("selected", PRIMARY)])
        self.show_page_content()

    def goto(self, page):
        self.current_page = page
        self.build_main()
    def new_page(self):
        for w in self.content.winfo_children(): w.destroy()
        f = tk.Frame(self.content, bg=BG)
        f.pack(fill="both", expand=True)
        return f
    def make_table(self, parent, cols_defs, rows):
        outer = tk.Frame(parent, bg=BG)
        outer.pack(fill="both", expand=True, padx=22, pady=(0,18))
        table_frame = tk.Frame(outer, bg="white", relief="solid", borderwidth=1)
        table_frame.pack(fill="both", expand=True)
        cols = [c for c, _ in cols_defs]
        tree = ttk.Treeview(table_frame, columns=cols, show="headings", selectmode="browse")
        for c, t in cols_defs:
            tree.heading(c, text=t); tree.column(c, anchor="center", width=140, stretch=True)
        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=vsb.set)
        tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")
        def _on_wheel(e): tree.yview_scroll(int(-1*(e.delta/120)), "units")
        tree.bind("<MouseWheel>", _on_wheel)
        tree.bind("<Button-4>", lambda e: tree.yview_scroll(-1, "units"))
        tree.bind("<Button-5>", lambda e: tree.yview_scroll(1, "units"))
        for idx, r in enumerate(rows):
            tag = "even" if idx % 2 == 0 else "odd"
            tree.insert("", "end", values=r, tags=(tag,))
        tree.tag_configure("even", background="white")
        tree.tag_configure("odd", background="#F8FAFC")
        return tree
    def card(self, parent, title, value, color):
        c = tk.Frame(parent, bg="white", relief="solid", borderwidth=1)
        c.pack(side="left", padx=7, expand=True, fill="x")
        tk.Frame(c, bg=color, height=4).pack(fill="x")
        tk.Label(c, text=title, bg="white", fg=TEXT_GRAY, font=("Segoe UI", 11)).pack(anchor="w", padx=14, pady=(10,2))
        tk.Label(c, text=str(value), bg="white", fg=TEXT_DARK, font=("Segoe UI", 22, "bold")).pack(anchor="w", padx=14, pady=(0,12))
        return c
    def show_page_content(self):
        getattr(self, f"show_{self.current_page}_body")()

    def show_dashboard_body(self):
        f = self.new_page()
        s = self.db.get_statistics()
        cf = tk.Frame(f, bg=BG); cf.pack(fill="x", padx=22, pady=14)
        self.card(cf, "👥  " + ("إجمالي الأعضاء" if self.lang=="ar" else "Total Members"), s["total_members"], PRIMARY)
        self.card(cf, "✅  " + ("اشتراكات نشطة" if self.lang=="ar" else "Active"), s["active_memberships"], GREEN)
        self.card(cf, "💰  " + self.T("total_rev"), f"{s['total_revenue']} EGP", ORANGE)
        self.card(cf, "💪  " + ("المدربين" if self.lang=="ar" else "Trainers"), s["total_trainers"], "#7C3AED")
        tk.Label(f, text="📋  " + ("الاشتراكات الأخيرة" if self.lang=="ar" else "Recent Memberships"), font=("Segoe UI", 13, "bold"), bg=BG, fg=TEXT_DARK).pack(anchor="w", padx=22, pady=(4,8))
        rows = [(r[2], r[3], r[4], r[5], r[6]) for r in self.db.get_memberships()[:30]]
        self.make_table(f, [("member","العضو" if self.lang=="ar" else "Member"),("plan","الخطة" if self.lang=="ar" else "Plan"),("start","البداية" if self.lang=="ar" else "Start"),("end","النهاية" if self.lang=="ar" else "End"),("status","الحالة" if self.lang=="ar" else "Status")], rows)

    def show_members_body(self):
        f = self.new_page()
        top = tk.Frame(f, bg=BG); top.pack(fill="x", padx=22, pady=10)
        tk.Label(top, text=self.T("search"), bg=BG, font=("Segoe UI", 11)).pack(side="left", padx=5)
        search_e = tk.Entry(top, width=32, font=("Segoe UI", 11), relief="solid", borderwidth=1); search_e.pack(side="left", padx=5)
        # ===== معاينة الصورة اللي اختارها وهو بيسجل =====
        self.member_photo_preview = tk.Label(f, text=self.T("no_photo"), bg="white", font=("Segoe UI", 10), fg=TEXT_GRAY, anchor="w")
        self.member_photo_preview.pack(fill="x", padx=22, pady=(2,0))
        self.member_photo_preview.image = None
        form = tk.Frame(f, bg="white", relief="solid", borderwidth=1); form.pack(fill="x", padx=22, pady=6)
        tk.Label(form, text="الاسم" if self.lang=="ar" else "Name", bg="white", font=("Segoe UI", 11)).grid(row=0, column=0, padx=6, pady=12)
        name_e = tk.Entry(form, width=26, font=("Segoe UI", 11)); name_e.grid(row=0, column=1, padx=5)
        tk.Label(form, text="الهاتف" if self.lang=="ar" else "Phone", bg="white", font=("Segoe UI", 11)).grid(row=0, column=2, padx=6)
        phone_e = tk.Entry(form, width=18, font=("Segoe UI", 11)); phone_e.grid(row=0, column=3, padx=5)
        tk.Label(form, text="العمر" if self.lang=="ar" else "Age", bg="white", font=("Segoe UI", 11)).grid(row=0, column=4, padx=6)
        age_e = tk.Entry(form, width=7, font=("Segoe UI", 11)); age_e.grid(row=0, column=5, padx=5)
        def pick_member_photo():
            path = filedialog.askopenfilename(title="اختر صورة العضو", filetypes=[("Images", "*.png *.jpg *.jpeg")])
            if path:
                self.temp_member_photo = path
                p = self.load_photo(path, size=(55, 55))
                if p:
                    self.member_photo_preview.configure(image=p, text=self.T("photo_picked"))
                    self.member_photo_preview.image = p
        tk.Button(form, text=self.T("pick_photo"), bg=PRIMARY, fg="white", font=("Segoe UI", 10, "bold"), relief="flat", padx=12, pady=5, command=pick_member_photo).grid(row=0, column=6, padx=6)
        def add():
            if not name_e.get().strip(): messagebox.showwarning("تنبيه", "اكتب الاسم"); return
            try: age = int(age_e.get()) if age_e.get() else None
            except: age = None
            new_id = self.db.add_member(name_e.get().strip(), phone_e.get().strip(), age)
            self.save_photo_for_new("member", new_id, self.temp_member_photo)
            self.temp_member_photo = ""
            self.goto("members")
        tk.Button(form, text=self.T("add_member"), bg=GREEN, fg="white", font=("Segoe UI", 11, "bold"), relief="flat", padx=16, pady=6, command=add).grid(row=0, column=7, padx=12)
        tk.Label(f, text=self.T("list_members"), font=("Segoe UI", 13, "bold"), bg=BG, fg=TEXT_DARK).pack(anchor="w", padx=22, pady=(8,6))
        tree = self.make_table(f, [("id","ID"),("name","الاسم" if self.lang=="ar" else "Name"),("phone","الهاتف" if self.lang=="ar" else "Phone"),("age","العمر" if self.lang=="ar" else "Age"),("code","الكود" if self.lang=="ar" else "Code")], [r[:5] for r in self.db.get_members_detailed()])
        def do_search(e=None):
            txt = search_e.get().strip()
            rows = self.db.get_members_detailed() if not txt else self.db.search_member(txt)
            for i in tree.get_children(): tree.delete(i)
            for idx, r in enumerate(rows): tree.insert("", "end", values=r[:5], tags=("even" if idx%2==0 else "odd",))
        search_e.bind("<KeyRelease>", do_search)
        btns = tk.Frame(f, bg=BG); btns.pack(fill="x", padx=22, pady=(0,10))
        def add_photo_member():
            sel = tree.selection()
            if not sel: messagebox.showwarning("تنبيه", "اختار العضو الأول من القايمة"); return
            mid = tree.item(sel[0])["values"][0]
            self.choose_photo("member", mid)
        tk.Button(btns, text=self.T("photo_member"), bg=PRIMARY, fg="white", font=("Segoe UI", 10, "bold"), relief="flat", padx=14, pady=6, command=add_photo_member).pack(side="left", padx=(0,8))
        def delete_sel():
            sel = tree.selection()
            if not sel: return
            mid = tree.item(sel[0])["values"][0]
            if messagebox.askyesno("تأكيد", "تمسح العضو ده؟"):
                self.db.delete_member(mid); self.goto("members")
        tk.Button(btns, text=self.T("delete"), bg=RED, fg="white", font=("Segoe UI", 10, "bold"), relief="flat", padx=14, pady=6, command=delete_sel).pack(side="left")

    def show_trainers_body(self):
        f = self.new_page()
        self.trainer_photo_preview = tk.Label(f, text=self.T("no_photo"), bg="white", font=("Segoe UI", 10), fg=TEXT_GRAY, anchor="w")
        self.trainer_photo_preview.pack(fill="x", padx=22, pady=(8,0))
        self.trainer_photo_preview.image = None
        form = tk.Frame(f, bg="white", relief="solid", borderwidth=1); form.pack(fill="x", padx=22, pady=10)
        tk.Label(form, text="الاسم" if self.lang=="ar" else "Name", bg="white").grid(row=0, column=0, padx=5, pady=12)
        name_e = tk.Entry(form, width=24); name_e.grid(row=0, column=1, padx=5)
        tk.Label(form, text="الهاتف" if self.lang=="ar" else "Phone", bg="white").grid(row=0, column=2, padx=5)
        phone_e = tk.Entry(form, width=16); phone_e.grid(row=0, column=3, padx=5)
        tk.Label(form, text="التخصص" if self.lang=="ar" else "Spec", bg="white").grid(row=0, column=4, padx=5)
        spec_e = tk.Entry(form, width=14); spec_e.grid(row=0, column=5, padx=5)
        tk.Label(form, text="المرتب" if self.lang=="ar" else "Salary", bg="white").grid(row=0, column=6, padx=5)
        sal_e = tk.Entry(form, width=10); sal_e.grid(row=0, column=7, padx=5)
        def pick_trainer_photo():
            path = filedialog.askopenfilename(title="اختر صورة المدرب", filetypes=[("Images", "*.png *.jpg *.jpeg")])
            if path:
                self.temp_trainer_photo = path
                p = self.load_photo(path, size=(55, 55))
                if p:
                    self.trainer_photo_preview.configure(image=p, text=self.T("photo_picked"))
                    self.trainer_photo_preview.image = p
        tk.Button(form, text=self.T("pick_photo"), bg=PRIMARY, fg="white", font=("Segoe UI", 10, "bold"), relief="flat", padx=12, pady=5, command=pick_trainer_photo).grid(row=0, column=8, padx=6)
        def add():
            if not name_e.get().strip(): messagebox.showwarning("تنبيه", "اكتب الاسم"); return
            try: sal = float(sal_e.get()) if sal_e.get() else 0
            except: sal = 0
            new_id = self.db.add_trainer(name_e.get().strip(), phone_e.get().strip(), spec_e.get().strip(), sal)
            self.save_photo_for_new("trainer", new_id, self.temp_trainer_photo)
            self.temp_trainer_photo = ""
            self.goto("trainers")
        tk.Button(form, text=self.T("add_trainer"), bg=GREEN, fg="white", font=("Segoe UI", 11, "bold"), relief="flat", padx=14, command=add).grid(row=0, column=9, padx=8)
        tk.Label(f, text=self.T("list_trainers"), font=("Segoe UI", 13, "bold"), bg=BG).pack(anchor="w", padx=22, pady=(6,6))
        tree = self.make_table(f, [("id","ID"),("name","الاسم" if self.lang=="ar" else "Name"),("phone","الهاتف" if self.lang=="ar" else "Phone"),("spec","التخصص" if self.lang=="ar" else "Spec"),("salary","المرتب" if self.lang=="ar" else "Salary"),("code","الكود" if self.lang=="ar" else "Code")], [r[:6] for r in self.db.get_trainers_detailed()])
        btns = tk.Frame(f, bg=BG); btns.pack(fill="x", padx=22, pady=(0,10))
        def add_photo_trainer():
            sel = tree.selection()
            if not sel: messagebox.showwarning("تنبيه", "اختار المدرب الأول من القايمة"); return
            tid = tree.item(sel[0])["values"][0]
            self.choose_photo("trainer", tid)
        tk.Button(btns, text=self.T("photo_trainer"), bg=PRIMARY, fg="white", font=("Segoe UI", 10, "bold"), relief="flat", padx=14, pady=6, command=add_photo_trainer).pack(side="left", padx=(0,8))
        def delete_sel():
            sel = tree.selection()
            if not sel: return
            tid = tree.item(sel[0])["values"][0]
            if messagebox.askyesno("تأكيد", "تمسح المدرب ده؟"):
                self.db.delete_trainer(tid); self.goto("trainers")
        tk.Button(btns, text=self.T("delete"), bg=RED, fg="white", relief="flat", padx=14, pady=6, command=delete_sel).pack(side="left")

    def show_memberships_body(self):
        f = self.new_page()
        members = self.db.get_members_detailed(); plans = self.db.get_plans(active_only=True)
        form = tk.Frame(f, bg="white", relief="solid", borderwidth=1); form.pack(fill="x", padx=22, pady=10)
        tk.Label(form, text="العضو" if self.lang=="ar" else "Member", bg="white").grid(row=0, column=0, padx=5, pady=12)
        mem_cb = ttk.Combobox(form, values=[f"{m[0]} - {m[1]}" for m in members], width=28, state="readonly"); mem_cb.grid(row=0, column=1, padx=5)
        if members: mem_cb.current(0)
        tk.Label(form, text="الخطة" if self.lang=="ar" else "Plan", bg="white").grid(row=0, column=2, padx=5)
        plan_cb = ttk.Combobox(form, values=[f"{p[1]} - {p[3]} EGP" for p in plans], width=28, state="readonly"); plan_cb.grid(row=0, column=3, padx=5)
        if plans: plan_cb.current(0)
        def add():
            if not members or not plans: messagebox.showwarning("تنبيه", "ضيف عضو وخطة الأول"); return
            mid = int(mem_cb.get().split(" - ")[0]); plan = plans[plan_cb.current()]
            start = date.today(); end = start + timedelta(days=30*plan[2])
            self.db.add_membership(mid, plan[1], start.isoformat(), end.isoformat(), plan[3])
            self.db.add_payment(mid, plan[3], start.isoformat())
            messagebox.showinfo("تم", "تم الاشتراك"); self.goto("memberships")
        tk.Button(form, text=self.T("new_sub"), bg=GREEN, fg="white", font=("Segoe UI", 11, "bold"), relief="flat", padx=14, command=add).grid(row=0, column=4, padx=10)
        rows = [(r[0], r[2], r[3], r[4], r[5], r[6], r[7]) for r in self.db.get_memberships()]
        self.make_table(f, [("id","ID"),("member","العضو" if self.lang=="ar" else "Member"),("plan","الخطة" if self.lang=="ar" else "Plan"),("start","البداية" if self.lang=="ar" else "Start"),("end","النهاية" if self.lang=="ar" else "End"),("status","الحالة" if self.lang=="ar" else "Status"),("price","السعر" if self.lang=="ar" else "Price")], rows)

    def show_payments_body(self):
        f = self.new_page()
        s = self.db.get_statistics()
        top = tk.Frame(f, bg=BG); top.pack(fill="x", padx=22, pady=10)
        tk.Label(top, text=f"{self.T('total_rev')}:  {s['total_revenue']} EGP", font=("Segoe UI", 16, "bold"), bg=BG, fg=GREEN).pack(side="left")
        def do_clear():
            if messagebox.askyesno("تأكيد", "متأكد عاوز تمسح كل المدفوعات؟"):
                self.db.clear_all_payments(); self.goto("payments"); messagebox.showinfo("تم", "اتمسحت كل المدفوعات")
        tk.Button(top, text=self.T("clear"), bg=RED, fg="white", font=("Segoe UI", 11, "bold"), relief="flat", padx=14, pady=7, command=do_clear).pack(side="right")
        members = self.db.get_members_detailed()
        form = tk.Frame(f, bg="white", relief="solid", borderwidth=1); form.pack(fill="x", padx=22, pady=6)
        tk.Label(form, text="العضو" if self.lang=="ar" else "Member", bg="white").grid(row=0, column=0, padx=5, pady=12)
        mem_cb = ttk.Combobox(form, values=[f"{m[0]} - {m[1]}" for m in members], width=28, state="readonly"); mem_cb.grid(row=0, column=1, padx=5)
        if members: mem_cb.current(0)
        tk.Label(form, text="المبلغ" if self.lang=="ar" else "Amount", bg="white").grid(row=0, column=2, padx=5)
        amt_e = tk.Entry(form, width=15); amt_e.grid(row=0, column=3, padx=5)
        def add_pay():
            if not members: return
            try: amt = float(amt_e.get())
            except: messagebox.showwarning("تنبيه", "اكتب مبلغ صح"); return
            mid = int(mem_cb.get().split(" - ")[0]); self.db.add_payment(mid, amt, date.today().isoformat()); self.goto("payments")
        tk.Button(form, text=self.T("add_pay"), bg=GREEN, fg="white", font=("Segoe UI", 11, "bold"), relief="flat", padx=14, command=add_pay).grid(row=0, column=4, padx=10)
        tk.Label(f, text=self.T("list_payments"), font=("Segoe UI", 13, "bold"), bg=BG).pack(anchor="w", padx=22, pady=(8,6))
        rows = [(r[0], r[2] or f"ID {r[1]}", r[3], r[4]) for r in self.db.get_payments()]
        self.make_table(f, [("id","ID"),("member","العضو" if self.lang=="ar" else "Member"),("amount","المبلغ" if self.lang=="ar" else "Amount"),("date","التاريخ" if self.lang=="ar" else "Date")], rows)

    def show_attendance_body(self):
        f = self.new_page()
        photo_frame = tk.Frame(f, bg="white", relief="solid", borderwidth=1)
        photo_frame.pack(fill="x", padx=22, pady=(10,6))
        self.att_photo_lbl = tk.Label(photo_frame, text="👤  " + ("الصورة هتظهر هنا بعد تسجيل الحضور - دوس عليها عشان تكبر" if self.lang=="ar" else "Photo will appear here after check-in - click to enlarge"), bg="white", font=("Segoe UI", 11), fg=TEXT_GRAY)
        self.att_photo_lbl.pack(side="left", padx=12, pady=10)
        self.att_photo_lbl.image = None
        self.att_name_lbl = tk.Label(photo_frame, text="", bg="white", font=("Segoe UI", 13, "bold"))
        self.att_name_lbl.pack(side="left", padx=10)
        if self.last_att_photo:
            self._show_att_photo_ui(self.last_att_photo, self.last_att_name)
        self.att_type = tk.StringVar(value="عضو")
        rf = tk.Frame(f, bg=BG); rf.pack(fill="x", padx=22, pady=8)
        tk.Label(rf, text=self.T("type")+":", font=("Segoe UI", 12, "bold"), bg=BG).pack(side="left", padx=5)
        tk.Radiobutton(rf, text=self.T("member"), variable=self.att_type, value="عضو", font=("Segoe UI", 12), bg=BG).pack(side="left", padx=10)
        tk.Radiobutton(rf, text=self.T("trainer"), variable=self.att_type, value="مدرب", font=("Segoe UI", 12), bg=BG).pack(side="left", padx=10)
        form = tk.Frame(f, bg="white", relief="solid", borderwidth=1); form.pack(fill="x", padx=22, pady=5)
        tk.Label(form, text=self.T("code"), bg="white", font=("Segoe UI", 12)).pack(side="left", padx=12, pady=14)
        code_e = tk.Entry(form, width=28, font=("Segoe UI", 13), justify="center"); code_e.pack(side="left", padx=5)
        tk.Label(form, text=self.T("type_1"), bg="white", fg=TEXT_GRAY, font=("Segoe UI", 10)).pack(side="left", padx=5)
        def do_att():
            code = code_e.get().strip()
            if not code: messagebox.showwarning("تنبيه", "اكتب الكود"); return
            if self.att_type.get() == "عضو":
                m = self.db.get_member_by_short_code(code)
                if m:
                    self.db.record_attendance(m[0])
                    self.last_att_photo = m[5] if len(m) > 5 else ""
                    self.last_att_name = m[1]
                    self.goto("attendance")
                    messagebox.showinfo("تم", f"أهلا {m[1]} ✅")
                else: messagebox.showerror("خطأ", "الرقم مش موجود")
            else:
                t = self.db.get_trainer_by_short_code(code)
                if t:
                    self.db.record_trainer_attendance(t[0])
                    self.last_att_photo = t[6] if len(t) > 6 else ""
                    self.last_att_name = t[1]
                    self.goto("attendance")
                    messagebox.showinfo("تم", f"أهلا كابتن {t[1]} ✅")
                else: messagebox.showerror("خطأ", "الرقم مش موجود")
        tk.Button(form, text=self.T("att_btn"), bg=PRIMARY, fg="white", font=("Segoe UI", 11, "bold"), relief="flat", padx=18, pady=7, command=do_att).pack(side="left", padx=14)
        code_e.bind("<Return>", lambda e: do_att())
        tk.Label(f, text=self.T("list_att"), font=("Segoe UI", 13, "bold"), bg=BG).pack(anchor="w", padx=22, pady=(10,6))
        rows = [(r[0], r[3], r[4], r[5], r[6]) for r in self.db.get_all_attendance()]
        self.make_table(f, [("type","النوع" if self.lang=="ar" else "Type"),("name","الاسم" if self.lang=="ar" else "Name"),("code","الكود" if self.lang=="ar" else "Code"),("date","التاريخ" if self.lang=="ar" else "Date"),("time","الوقت" if self.lang=="ar" else "Time")], rows)

    def _show_att_photo_ui(self, path, name):
        p = self.load_photo(path, size=(80, 80))
        if p:
            self.att_photo_lbl.configure(image=p, text="")
            self.att_photo_lbl.image = p
            self.att_photo_lbl.bind("<Button-1>", lambda e: self.show_big_photo(path, name))
            self.att_photo_lbl.configure(cursor="hand2")
        else:
            self.att_photo_lbl.configure(image="", text="👤  " + ("مفيش صورة - ضيف صورة من صفحة الأعضاء / المدربين" if self.lang=="ar" else "No photo - add from Members / Trainers"))
            self.att_photo_lbl.image = None
        self.att_name_lbl.configure(text=f"  {name}  -  دوس على الصورة عشان تكبر")

    def show_plans_body(self):
        f = self.new_page()
        form = tk.Frame(f, bg="white", relief="solid", borderwidth=1); form.pack(fill="x", padx=22, pady=10)
        tk.Label(form, text="اسم الخطة" if self.lang=="ar" else "Plan Name", bg="white").grid(row=0, column=0, padx=5, pady=12)
        name_e = tk.Entry(form, width=24); name_e.grid(row=0, column=1, padx=5)
        tk.Label(form, text="الشهور" if self.lang=="ar" else "Months", bg="white").grid(row=0, column=2, padx=5)
        mon_e = tk.Entry(form, width=8); mon_e.grid(row=0, column=3, padx=5)
        tk.Label(form, text="السعر" if self.lang=="ar" else "Price", bg="white").grid(row=0, column=4, padx=5)
        price_e = tk.Entry(form, width=12); price_e.grid(row=0, column=5, padx=5)
        def add():
            try: self.db.add_plan(name_e.get().strip(), int(mon_e.get()), float(price_e.get())); self.goto("plans")
            except: messagebox.showwarning("تنبيه", "اكتب بيانات صح")
        tk.Button(form, text=self.T("add_plan"), bg=GREEN, fg="white", relief="flat", padx=14, command=add).grid(row=0, column=6, padx=10)
        rows = [r[:4] for r in self.db.get_plans()]
        self.make_table(f, [("id","ID"),("name","الخطة" if self.lang=="ar" else "Plan"),("months","الشهور" if self.lang=="ar" else "Months"),("price","السعر" if self.lang=="ar" else "Price")], rows)

    def show_dashboard(self): self.goto("dashboard")
    def show_members(self): self.goto("members")
    def show_trainers(self): self.goto("trainers")
    def show_memberships(self): self.goto("memberships")
    def show_payments(self): self.goto("payments")
    def show_attendance(self): self.goto("attendance")
    def show_plans(self): self.goto("plans")

if __name__ == "__main__":
    root = tk.Tk()
    app = FitZoneApp(root)
    root.mainloop()