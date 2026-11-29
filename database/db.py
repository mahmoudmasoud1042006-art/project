import mysql.connector
from datetime import date, datetime

class Database:
    def __init__(self):
        # 1. نتصل بالسيرفر من غير داتابيز الأول عشان نعملها لو مش موجودة
        temp_conn = mysql.connector.connect(host="localhost", user="root", password="")
        temp_cursor = temp_conn.cursor()
        temp_cursor.execute("CREATE DATABASE IF NOT EXISTS fitzone CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci")
        temp_conn.commit()
        temp_cursor.close()
        temp_conn.close()

        # 2. نتصل بالداتابيز عادي
        self.conn = mysql.connector.connect(host="localhost", user="root", password="", database="fitzone")
        self.cursor = self.conn.cursor()
        self.create_tables()
        self.seed_default_plans()

    def create_tables(self):
        self.cursor.execute("""CREATE TABLE IF NOT EXISTS members (
            id INT AUTO_INCREMENT PRIMARY KEY, 
            name VARCHAR(255) NOT NULL, phone VARCHAR(50) DEFAULT '', 
            age INT, code VARCHAR(20) UNIQUE, 
            photo_path VARCHAR(255) DEFAULT '', created_at VARCHAR(20) DEFAULT '')""")
        self.cursor.execute("""CREATE TABLE IF NOT EXISTS trainers (
            id INT AUTO_INCREMENT PRIMARY KEY, 
            name VARCHAR(255) NOT NULL, phone VARCHAR(50) DEFAULT '', 
            specialization VARCHAR(255) DEFAULT '', salary DOUBLE DEFAULT 0, 
            code VARCHAR(20) UNIQUE, photo_path VARCHAR(255) DEFAULT '', 
            created_at VARCHAR(20) DEFAULT '')""")
        self.cursor.execute("""CREATE TABLE IF NOT EXISTS plans (
            id INT AUTO_INCREMENT PRIMARY KEY, 
            name VARCHAR(255) NOT NULL, duration_months INT DEFAULT 1, 
            price DOUBLE DEFAULT 0, is_active INT DEFAULT 1)""")
        self.cursor.execute("""CREATE TABLE IF NOT EXISTS memberships (
            id INT AUTO_INCREMENT PRIMARY KEY, member_id INT NOT NULL, 
            plan_name VARCHAR(255) DEFAULT '', start_date VARCHAR(20) DEFAULT '', 
            end_date VARCHAR(20) DEFAULT '', status VARCHAR(20) DEFAULT 'Active', 
            price DOUBLE DEFAULT 0, 
            FOREIGN KEY(member_id) REFERENCES members(id) ON DELETE CASCADE)""")
        self.cursor.execute("""CREATE TABLE IF NOT EXISTS payments (
            id INT AUTO_INCREMENT PRIMARY KEY, member_id INT NOT NULL, 
            amount DOUBLE DEFAULT 0, date VARCHAR(20) DEFAULT '', membership_id INT, 
            FOREIGN KEY(member_id) REFERENCES members(id) ON DELETE CASCADE)""")
        self.cursor.execute("""CREATE TABLE IF NOT EXISTS attendance (
            id INT AUTO_INCREMENT PRIMARY KEY, member_id INT NOT NULL, 
            date VARCHAR(20) DEFAULT '', time VARCHAR(20) DEFAULT '', 
            FOREIGN KEY(member_id) REFERENCES members(id) ON DELETE CASCADE)""")
        self.cursor.execute("""CREATE TABLE IF NOT EXISTS trainer_attendance (
            id INT AUTO_INCREMENT PRIMARY KEY, trainer_id INT NOT NULL, 
            date VARCHAR(20) DEFAULT '', time VARCHAR(20) DEFAULT '', 
            FOREIGN KEY(trainer_id) REFERENCES trainers(id) ON DELETE CASCADE)""")
        self.conn.commit()

    def seed_default_plans(self):
        self.cursor.execute("SELECT COUNT(*) FROM plans")
        if self.cursor.fetchone()[0] == 0:
            for n,m,p in [("شهري",1,500),("ربع سنوي - 3 شهور",3,1300),("نصف سنوي - 6 شهور",6,2400),("سنوي - 12 شهر",12,4200)]:
                self.cursor.execute("INSERT INTO plans (name, duration_months, price, is_active) VALUES (%s,%s,%s,1)", (n,m,p))
            self.conn.commit()

    def generate_member_code(self):
        self.cursor.execute("SELECT MAX(id) FROM members"); nxt=(self.cursor.fetchone()[0] or 0)+1
        while True:
            code=f"FZ-{nxt:05d}"; self.cursor.execute("SELECT id FROM members WHERE code=%s", (code,))
            if not self.cursor.fetchone(): return code
            nxt+=1
    def generate_trainer_code(self):
        self.cursor.execute("SELECT MAX(id) FROM trainers"); nxt=(self.cursor.fetchone()[0] or 0)+1
        while True:
            code=f"TR-{nxt:05d}"; self.cursor.execute("SELECT id FROM trainers WHERE code=%s", (code,))
            if not self.cursor.fetchone(): return code
            nxt+=1

    def get_statistics(self):
        today=date.today().isoformat()
        self.cursor.execute("SELECT COUNT(*) FROM members"); tm=self.cursor.fetchone()[0] or 0
        self.cursor.execute("SELECT COUNT(*) FROM memberships WHERE status='Active' AND end_date >= %s", (today,)); ac=self.cursor.fetchone()[0] or 0
        self.cursor.execute("SELECT COALESCE(SUM(amount),0) FROM payments"); rev=self.cursor.fetchone()[0] or 0
        self.cursor.execute("SELECT COUNT(*) FROM trainers"); tt=self.cursor.fetchone()[0] or 0
        self.cursor.execute("SELECT COUNT(*) FROM attendance WHERE date=%s", (today,)); ta=self.cursor.fetchone()[0] or 0
        return {"total_members":tm,"active_memberships":ac,"total_revenue":rev,"total_trainers":tt,"today_attendance":ta}

    def get_members_detailed(self):
        self.cursor.execute("SELECT id,name,phone,age,code,photo_path FROM members ORDER BY id ASC"); return self.cursor.fetchall()
    def search_member(self, term):
        t=f"%{term}%"; self.cursor.execute("SELECT id,name,phone,age,code,photo_path FROM members WHERE name LIKE %s OR phone LIKE %s OR code LIKE %s OR CAST(id AS CHAR) LIKE %s ORDER BY id ASC",(t,t,t,t)); return self.cursor.fetchall()
    def get_member_by_code(self, code):
        self.cursor.execute("SELECT id,name,phone,age,code,photo_path FROM members WHERE code=%s", (code,)); return self.cursor.fetchone()
    def get_member_by_short_code(self, txt):
        txt=str(txt).strip().upper()
        if txt.isdigit():
            self.cursor.execute("SELECT id,name,phone,age,code,photo_path FROM members WHERE id=%s", (int(txt),))
            r=self.cursor.fetchone()
            if r: return r
            txt=f"FZ-{int(txt):05d}"
        return self.get_member_by_code(txt)
    def add_member(self, name, phone="", age=None):
        code=self.generate_member_code(); self.cursor.execute("INSERT INTO members (name,phone,age,code,created_at) VALUES (%s,%s,%s,%s,%s)", (name,phone,age,code,date.today().isoformat())); self.conn.commit(); return self.cursor.lastrowid
    def delete_member(self, mid):
        self.cursor.execute("DELETE FROM members WHERE id=%s", (mid,)); self.conn.commit()
    def update_member_photo(self, member_id, photo_path):
        self.cursor.execute("UPDATE members SET photo_path=%s WHERE id=%s", (photo_path, member_id)); self.conn.commit()

    def get_trainers_detailed(self):
        self.cursor.execute("SELECT id,name,phone,specialization,salary,code,photo_path FROM trainers ORDER BY id ASC"); return self.cursor.fetchall()
    def get_trainer_by_code(self, code):
        self.cursor.execute("SELECT id,name,phone,specialization,salary,code,photo_path FROM trainers WHERE code=%s", (code,)); return self.cursor.fetchone()
    def get_trainer_by_short_code(self, txt):
        txt=str(txt).strip().upper()
        if txt.isdigit():
            self.cursor.execute("SELECT id,name,phone,specialization,salary,code,photo_path FROM trainers WHERE id=%s", (int(txt),))
            r=self.cursor.fetchone()
            if r: return r
            txt=f"TR-{int(txt):05d}"
        return self.get_trainer_by_code(txt)
    def add_trainer(self, name, phone="", spec="", salary=0):
        code=self.generate_trainer_code(); self.cursor.execute("INSERT INTO trainers (name,phone,specialization,salary,code,created_at) VALUES (%s,%s,%s,%s,%s,%s)", (name,phone,spec,salary,code,date.today().isoformat())); self.conn.commit(); return self.cursor.lastrowid
    def delete_trainer(self, tid):
        self.cursor.execute("DELETE FROM trainers WHERE id=%s", (tid,)); self.conn.commit()
    def update_trainer_photo(self, trainer_id, photo_path):
        self.cursor.execute("UPDATE trainers SET photo_path=%s WHERE id=%s", (photo_path, trainer_id)); self.conn.commit()

    def get_plans(self, active_only=False):
        if active_only: self.cursor.execute("SELECT id,name,duration_months,price,is_active FROM plans WHERE is_active=1 ORDER BY price ASC")
        else: self.cursor.execute("SELECT id,name,duration_months,price,is_active FROM plans ORDER BY id ASC")
        return self.cursor.fetchall()
    def add_plan(self, name, months, price):
        self.cursor.execute("INSERT INTO plans (name,duration_months,price,is_active) VALUES (%s,%s,%s,1)", (name,months,price)); self.conn.commit(); return self.cursor.lastrowid
    def get_memberships(self):
        self.cursor.execute("SELECT m.id,m.member_id,mem.name,m.plan_name,m.start_date,m.end_date,m.status,m.price FROM memberships m LEFT JOIN members mem ON mem.id=m.member_id ORDER BY m.id DESC"); return self.cursor.fetchall()
    def add_membership(self, member_id, plan_name, start_date, end_date, price):
        self.cursor.execute("UPDATE memberships SET status='Expired' WHERE member_id=%s AND status='Active'", (member_id,)); self.cursor.execute("INSERT INTO memberships (member_id,plan_name,start_date,end_date,status,price) VALUES (%s,%s,%s,%s, 'Active',%s)", (member_id,plan_name,start_date,end_date,price)); self.conn.commit(); return self.cursor.lastrowid
    def get_payments(self):
        self.cursor.execute("SELECT p.id,p.member_id,mem.name,p.amount,p.date,p.membership_id FROM payments p LEFT JOIN members mem ON mem.id=p.member_id ORDER BY p.id DESC"); return self.cursor.fetchall()
    def add_payment(self, member_id, amount, pay_date, membership_id=None):
        self.cursor.execute("INSERT INTO payments (member_id,amount,date,membership_id) VALUES (%s,%s,%s,%s)", (member_id,amount,pay_date,membership_id)); self.conn.commit(); return self.cursor.lastrowid
    def clear_all_payments(self):
        self.cursor.execute("DELETE FROM payments"); self.conn.commit()
    def record_attendance(self, member_id):
        now=datetime.now(); self.cursor.execute("INSERT INTO attendance (member_id,date,time) VALUES (%s,%s,%s)", (member_id,now.date().isoformat(),now.strftime("%H:%M:%S"))); self.conn.commit(); return self.cursor.lastrowid
    def record_trainer_attendance(self, trainer_id):
        now=datetime.now(); self.cursor.execute("INSERT INTO trainer_attendance (trainer_id,date,time) VALUES (%s,%s,%s)", (trainer_id,now.date().isoformat(),now.strftime("%H:%M:%S"))); self.conn.commit(); return self.cursor.lastrowid
    def get_all_attendance(self):
        rows=[]; self.cursor.execute("SELECT 'عضو',a.id,a.member_id,m.name,m.code,a.date,a.time FROM attendance a LEFT JOIN members m ON m.id=a.member_id ORDER BY a.date DESC, a.time DESC"); rows.extend(self.cursor.fetchall())
        self.cursor.execute("SELECT 'مدرب',t.id,t.trainer_id,tr.name,tr.code,t.date,t.time FROM trainer_attendance t LEFT JOIN trainers tr ON tr.id=t.trainer_id ORDER BY t.date DESC, t.time DESC"); rows.extend(self.cursor.fetchall())
        rows.sort(key=lambda x:(str(x[5]),str(x[6])), reverse=True); return rows