"""Generate deterministic, internally consistent sample data for RetailDB.

Usage (repo root):  python scripts/generate_seed_data.py
Writes sql/03_seed_data/001_seed_data.sql.  The data is simulated in Python first
(stock, reservations, payments, shipments) and checked before any SQL is written,
so the seed is designed to satisfy the business rules documented in the schema review and checked by the core verification queries.
"""
import random, datetime as dt, collections, pathlib
from decimal import Decimal, ROUND_HALF_UP

ROOT = pathlib.Path(__file__).resolve().parents[1]
R = random.Random(2026)
TODAY = dt.date(2026, 12, 19)
rows = collections.OrderedDict()          # table -> list of dict rows (insertion order = emit order)


def add(table, **kw):
    rows.setdefault(table, []).append(kw)
    return kw


def money(x):
    return Decimal(x).quantize(Decimal('0.01'), ROUND_HALF_UP)


def line_net(qty, price, disc):
    return money(Decimal(qty) * price * (Decimal(100) - disc) / Decimal(100))


def phone():
    return '+20' + R.choice(['10', '11', '12', '15']) + ''.join(R.choice('0123456789') for _ in range(8))


def rdate(a, b):
    return a + dt.timedelta(days=R.randint(0, (b - a).days))


MALE = ['Ahmed', 'Mohamed', 'Mahmoud', 'Omar', 'Youssef', 'Khaled', 'Karim', 'Mostafa', 'Hassan', 'Tarek', 'Ibrahim', 'Amr',
        'Hossam', 'Sherif', 'Walid', 'Ali', 'Mina', 'Peter', 'Ramy', 'Adel', 'Samir', 'Magdy', 'Hany', 'Essam']
FEMALE = ['Fatma', 'Mona', 'Nour', 'Salma', 'Heba', 'Dina', 'Yasmin', 'Rania', 'Aya', 'Mariam', 'Noha', 'Sara', 'Laila', 'Amira',
          'Hala', 'Reem', 'Nadine', 'Farah', 'Doaa', 'Manal', 'Ghada', 'Eman', 'Sally', 'Nesma']
LAST = ['Hassan', 'Ibrahim', 'Mahmoud', 'Abdelrahman', 'Farouk', 'Saleh', 'Mansour', 'Nasser', 'Fahmy', 'Gamal', 'Soliman', 'Zaki',
        'Shehata', 'Ragab', 'Lotfy', 'Metwally', 'ElSayed', 'Abbas', 'Badawi', 'Hegazy', 'Kamel', 'Sabry', 'Tawfik', 'Younes',
        'Morsy', 'Helmy', 'Ashour', 'Fouad', 'Gaber', 'Radwan']
used_names = set()


def person(gender):
    while True:
        n = (R.choice(MALE if gender == 'Male' else FEMALE), R.choice(LAST))
        if n not in used_names:
            used_names.add(n)
            return n


# ------------------------------------------------------------------ branches / departments / employees
BRANCHES = [
    (1, 'BR-CAI-01', 'Cairo Downtown Branch', '12 Talaat Harb St, Downtown, Cairo', dt.date(2018, 3, 1), ['+20225750100', '+20225750101']),
    (2, 'BR-ALX-01', 'Alexandria Smouha Branch', '45 Fawzy Moaz St, Smouha, Alexandria', dt.date(2019, 9, 15), ['+20334240200']),
    (3, 'BR-GIZ-01', 'Giza Mohandessin Branch', '8 Gamet El Dowal El Arabeya St, Mohandessin, Giza', dt.date(2021, 1, 10), ['+20233380300', '+20233380301']),
]
DEPTS = {1: 'Sales', 2: 'Warehouse & Logistics', 3: 'Customer Support', 4: 'Procurement & Admin'}
for bid, code, name, addr, opened, phones in BRANCHES:
    add('Branch', BranchID=bid, BranchCode=code, Name=name, Address=addr, OpeningDate=opened)
    for p in phones:
        add('BranchPhone', BranchID=bid, PhoneNumber=p)
    for dn, dname in DEPTS.items():
        add('Department', BranchID=bid, DeptNumber=dn, Name=dname, ManagerEmpID=None)

SALARY = {'mgr': (28000, 42000), 'rep': (11000, 17000), 'staff': (9000, 13000), 'tech': (10000, 15000), 'buyer': (12000, 19000)}
emp_id = 0
employees = []      # dicts with extra bookkeeping
for bid, _, _, _, opened, _ in BRANCHES:
    layout = [(1, 'mgr', 'FT'), (1, 'rep', 'FT'), (1, 'rep', 'FT'), (1, 'rep', 'PT'),
              (2, 'mgr', 'FT'), (2, 'staff', 'PT' if bid == 2 else 'FT'),
              (3, 'mgr', 'FT'), (3, 'tech', 'CT' if bid != 2 else 'FT'),
              (4, 'mgr', 'FT'), (4, 'buyer', 'FT')]
    sales_mgr = None
    dept_mgr = {}
    for idx, (dept, role, etype) in enumerate(layout):
        emp_id += 1
        gender = R.choice(['Male', 'Female'])
        fn, ln = person(gender)
        birth = rdate(dt.date(1972, 1, 1), dt.date(1982, 12, 31)) if role == 'mgr' else rdate(dt.date(1983, 1, 1), dt.date(2003, 6, 30))
        hire_lo = max(opened, birth.replace(year=birth.year + 18))
        hire = rdate(hire_lo, dt.date(2026, 6, 30)) if role != 'mgr' else rdate(max(opened, hire_lo), max(opened, hire_lo) + dt.timedelta(days=700))
        hire = min(hire, dt.date(2026, 6, 30))
        century = '2' if birth.year < 2000 else '3'
        nid = f"{century}{birth:%y%m%d}{R.choice(['01', '02', '03', '12', '21', '27'])}{R.randint(1000, 9999)}{R.randint(0, 9)}"
        if role == 'mgr' and dept == 1:
            sup = None
        elif role == 'mgr':
            sup = sales_mgr
        else:
            sup = dept_mgr[dept]
        add('Employee', EmpID=emp_id, NationalID=nid, FirstName=fn, LastName=ln, BirthDate=birth, Gender=gender, HireDate=hire,
            Address=f"{R.randint(1, 120)} {R.choice(['Tahrir', 'Nasr', 'Salah Salem', 'Pyramids', 'Corniche', 'Abbas El Akkad', 'Faisal'])} St",
            BranchID=bid, DeptNumber=dept, SupervisorEmpID=sup, EmploymentType=etype)
        if role == 'mgr':
            dept_mgr[dept] = emp_id
            if dept == 1:
                sales_mgr = emp_id
        lo, hi = SALARY[role]
        if etype == 'FT':
            add('FullTimeEmployee', EmpID=emp_id, EmploymentType='FT', Salary=money(R.randrange(lo, hi + 1, 250)),
                Allowance=money(R.randrange(500, 2501, 100)), LeaveBalance=R.randint(0, 21))
        elif etype == 'PT':
            add('PartTimeEmployee', EmpID=emp_id, EmploymentType='PT', HourlyRate=money(R.randrange(60, 121, 5)),
                WeeklyHours=money(R.choice([20, 24, 28, 30])))
        else:
            start = dt.date(2026, 1, 1)
            add('ContractEmployee', EmpID=emp_id, EmploymentType='CT', StartDate=start, EndDate=dt.date(2027, 6, 30),
                ContractValue=money(R.randrange(70000, 120001, 1000)))
        for _ in range(R.choice([1, 1, 2])):
            ph = phone()
            if not any(r['EmpID'] == emp_id and r['PhoneNumber'] == ph for r in rows.get('EmployeePhone', [])):
                add('EmployeePhone', EmpID=emp_id, PhoneNumber=ph)
        employees.append(dict(id=emp_id, branch=bid, dept=dept, role=role, type=etype, gender=gender, birth=birth, idx=idx))
for d in rows['Department']:
    d['ManagerEmpID'] = next(e['id'] for e in employees if e['branch'] == d['BranchID'] and e['dept'] == d['DeptNumber'] and e['role'] == 'mgr')

sales_reps = [e for e in employees if e['dept'] == 1]
for e in sales_reps:
    add('SalesRep', EmpID=e['id'], Commission=money(R.choice([1.5, 2.0, 2.5, 3.0, 3.5, 4.0] if e['role'] != 'mgr' else [4.5, 5.0])))
tech = [e for e in employees if e['dept'] == 3] + [next(e for e in sales_reps if e['branch'] == 1 and e['role'] == 'rep')]
for e, spec in zip(tech, ['Hardware Repair', 'Customer Support Systems', 'Mobile & Tablets', 'Networking', 'Smart Home', 'Warranty Claims', 'Printers & Peripherals']):
    add('TechSupport', EmpID=e['id'], Specialization=spec)

for e in employees:      # dependents
    if e['type'] == 'FT' and (dt.date(2026, 1, 1) - e['birth']).days > 28 * 365 and R.random() < 0.55:
        spouse = 'Female' if e['gender'] == 'Male' else 'Male'
        fn, _ = person(spouse)
        emp = next(r for r in rows['Employee'] if r['EmpID'] == e['id'])
        add('Dependent', EmpID=e['id'], DependentName=f"{fn} {emp['LastName']}", BirthDate=e['birth'] + dt.timedelta(days=R.randint(-1200, 1200)),
            Gender=spouse, Relationship='Spouse')
        for _ in range(R.choice([0, 1, 2, 3])):
            g = R.choice(['Male', 'Female'])
            fn, _ = person(g)
            if any(d['EmpID'] == e['id'] and d['DependentName'] == f"{fn} {emp['LastName']}" for d in rows['Dependent']):
                continue
            add('Dependent', EmpID=e['id'], DependentName=f"{fn} {emp['LastName']}", BirthDate=rdate(dt.date(2006, 1, 1), dt.date(2024, 12, 31)),
                Gender=g, Relationship='Son' if g == 'Male' else 'Daughter')

# ------------------------------------------------------------------ customers
CITIES = [('Cairo', ['Nasr City', 'Heliopolis', 'Maadi', 'New Cairo', 'Zamalek', 'Shubra']), ('Giza', ['Dokki', 'Mohandessin', '6th of October', 'Haram']),
          ('Alexandria', ['Smouha', 'Sidi Gaber', 'Miami', 'Stanley']), ('Mansoura', ['Gehan St', 'El Mashaya']), ('Tanta', ['El Geish St'])]


def address_for(cid, no, city_hint=None):
    city, hoods = R.choice(CITIES) if not city_hint else next(c for c in CITIES if c[0] == city_hint)
    add('CustomerAddress', CustomerID=cid, AddressNo=no, Street=f"{R.randint(1, 150)} {R.choice(hoods)}, {R.choice(['Al Gomhoria St', 'Mostafa Kamel St', 'Tahrir St', 'El Nasr Rd', 'Al Horreya St'])}", City=city)


CORP = [('Delta Medical Center', 'Hala Fahmy'), ('Nile Valley Schools', 'Ramy Gaber'), ('Pyramid Hotels Group', 'Samir Zaki'),
        ('Cairo Architects Syndicate', 'Dina Ashour'), ('Alex Marine Services', 'Walid Sabry'), ('Sphinx Software House', 'Noha Younes'),
        ('GreenPalm Real Estate', 'Karim Helmy'), ('Horus Law Firm', 'Mona Lotfy')]
cust = []
cid = 0
for i in range(22):
    cid += 1
    g = R.choice(['Male', 'Female'])
    fn, ln = person(g)
    reg = rdate(dt.date(2022, 1, 1), dt.date(2026, 10, 31) if i > 17 else dt.date(2024, 12, 31))
    add('Customer', CustomerID=cid, Email=f"{fn.lower()}.{ln.lower()}{cid}@example.com", Name=f"{fn} {ln}", RegistrationDate=reg, CustomerType='I')
    add('IndividualCustomer', CustomerID=cid, CustomerType='I', BirthDate=rdate(dt.date(1965, 1, 1), dt.date(2004, 12, 31)))
    cust.append(dict(id=cid, reg=reg, type='I'))
for name, contact in CORP:
    cid += 1
    reg = rdate(dt.date(2022, 1, 1), dt.date(2025, 6, 30))
    slug = ''.join(ch for ch in name.lower() if ch.isalpha())
    add('Customer', CustomerID=cid, Email=f"purchasing@{slug}.example.com", Name=name, RegistrationDate=reg, CustomerType='C')
    add('CorporateCustomer', CustomerID=cid, CustomerType='C', CompanyName=name,
        TaxNumber=f"{R.randint(100, 999)}-{R.randint(100, 999)}-{R.randint(100, 999)}", Contact=contact)
    cust.append(dict(id=cid, reg=reg, type='C'))
for c in cust:
    seen = set()
    for _ in range(R.choice([1, 1, 2])):
        ph = phone()
        if ph not in seen:
            seen.add(ph)
            add('CustomerPhone', CustomerID=c['id'], PhoneNumber=ph)
    for no in range(1, R.choice([1, 2, 2]) + 1):
        address_for(c['id'], no)
cust_addr = collections.defaultdict(list)
for a in rows['CustomerAddress']:
    cust_addr[a['CustomerID']].append(a)

# ------------------------------------------------------------------ catalog
CATS = [(1, 'Electronics', None), (2, 'Mobile Phones', 1), (3, 'Laptops & Computers', 1), (4, 'TV & Audio', 1), (5, 'Home Appliances', None),
        (6, 'Kitchen Appliances', 5), (7, 'Cleaning Appliances', 5), (8, 'Furniture', None), (9, 'Office Furniture', 8), (10, 'Living Room', 8),
        (11, 'Computer Accessories', 1), (12, 'Bundles', None)]
for cid_, n, p in CATS:
    add('Category', CategoryID=cid_, Name=n, ParentCategoryID=p)

# (category, name, price, weight kg, status, description, supplier-group)
PRODUCTS = [
    (2, 'Zenix Nova 5G 128GB', 14999, 0.19, 'Active', '6.6" AMOLED display, 5G, 50MP camera', 'tech'),
    (2, 'Zenix Nova Lite 64GB', 6999, 0.18, 'Active', '6.5" HD+ display, 4G, long-life battery', 'tech'),
    (2, 'Aurelia A7 256GB', 21999, 0.20, 'Active', '6.7" 120Hz display, triple camera, 5G', 'tech'),
    (2, 'Aurelia A3 64GB', 8499, 0.19, 'Discontinued', 'Entry-level smartphone, replaced by A7', 'tech'),
    (3, 'Novatek ProBook 15', 32999, 1.80, 'Active', '15.6" laptop, 16GB RAM, 512GB SSD', 'tech'),
    (3, 'Novatek AirBook 13', 27999, 1.25, 'Active', 'Ultralight 13.3" laptop, 16GB RAM, 512GB SSD', 'tech'),
    (3, 'Zenix Gamer X', 45999, 2.40, 'Active', '16" gaming laptop, 32GB RAM, 1TB SSD, dedicated GPU', 'tech'),
    (3, 'Novatek Student 14', 14999, 1.50, 'Active', '14" laptop, 8GB RAM, 256GB SSD', 'tech'),
    (4, 'Aurelia 55" 4K Smart TV', 18999, 14.0, 'Active', '55-inch 4K UHD smart TV with HDR', 'audio'),
    (4, 'Aurelia 43" FHD Smart TV', 9999, 8.5, 'Active', '43-inch Full HD smart TV', 'audio'),
    (4, 'Zenix Soundbar S2', 3499, 3.2, 'Active', '2.1 channel soundbar with wireless subwoofer', 'audio'),
    (4, 'Zenix Wireless Headphones H1', 1799, 0.26, 'Active', 'Over-ear Bluetooth headphones, 30h battery', 'audio'),
    (4, 'Boomy Portable Speaker', 1299, 0.65, 'Active', 'Waterproof Bluetooth speaker', 'audio'),
    (11, 'Wireless Mouse M20', 349, 0.09, 'Active', '2.4GHz wireless mouse', 'audio'),
    (11, 'Mechanical Keyboard K8', 1299, 0.95, 'Active', 'Mechanical keyboard, RGB, tactile switches', 'audio'),
    (11, 'USB-C Hub 7-in-1', 799, 0.12, 'Active', 'HDMI, USB 3.0, SD card reader, PD charging', 'audio'),
    (11, '27" Monitor QHD', 4999, 4.8, 'Active', '27-inch QHD IPS monitor, 75Hz', 'audio'),
    (11, 'Webcam HD 1080p', 899, 0.15, 'Active', '1080p webcam with built-in microphone', 'audio'),
    (11, 'External SSD 1TB', 2999, 0.05, 'Active', 'Portable 1TB SSD, USB 3.2', 'tech'),
    (6, 'HomePro Air Fryer 5L', 2599, 4.6, 'Active', '5-litre digital air fryer', 'home'),
    (6, 'HomePro Blender 1.5L', 1199, 2.1, 'Active', '1000W blender with glass jar', 'home'),
    (6, 'HomePro Microwave 25L', 3299, 11.5, 'Active', '25-litre microwave with grill', 'home'),
    (6, 'HomePro Coffee Maker', 1899, 2.8, 'Active', 'Programmable drip coffee maker', 'home'),
    (6, 'HomePro Electric Kettle', 649, 1.1, 'Active', '1.7-litre stainless steel kettle', 'home'),
    (7, 'HomePro Robot Vacuum R1', 8999, 3.0, 'Active', 'Robot vacuum with mapping and app control', 'home'),
    (7, 'HomePro Upright Vacuum', 3499, 4.2, 'Active', 'Bagless upright vacuum cleaner', 'home'),
    (7, 'HomePro Steam Iron', 899, 1.3, 'Active', '2400W steam iron, ceramic soleplate', 'home'),
    (9, 'ErgoDesk Standing Desk', 6999, 28.0, 'Active', 'Electric height-adjustable desk', 'furn'),
    (9, 'ErgoChair Office Chair', 3999, 13.5, 'Active', 'Ergonomic mesh chair with lumbar support', 'furn'),
    (9, 'ErgoFile Cabinet', 1999, 17.0, 'Active', '3-drawer steel filing cabinet', 'furn'),
    (10, 'Comfy 3-Seater Sofa', 14999, 55.0, 'Active', 'Fabric 3-seater sofa', 'furn'),
    (10, 'Oak Coffee Table', 2499, 12.0, 'Active', 'Solid oak coffee table', 'furn'),
    (10, 'Modern TV Stand', 3299, 22.0, 'Active', 'TV stand for screens up to 65"', 'furn'),
    (3, 'Novatek Tablet 10', 7499, 0.48, 'Draft', 'Upcoming 10-inch tablet (not yet released)', 'tech'),
    (12, 'Home Office Starter Bundle', 18499, 15.5, 'Active', 'Student laptop + mouse + ergonomic chair', None),
    (12, 'Gamer Setup Bundle', 52999, 9.0, 'Active', 'Gaming laptop + keyboard + mouse + monitor + headphones', None),
    (12, 'Smart Kitchen Bundle', 5999, 10.0, 'Active', 'Air fryer + blender + kettle + coffee maker', None),
]
CODE = {2: 'PH', 3: 'LT', 4: 'AV', 11: 'AC', 6: 'KT', 7: 'CL', 9: 'OF', 10: 'LR', 12: 'BN'}
prod = []
for pid, (cat, name, price, wt, status, desc, grp) in enumerate(PRODUCTS, 1):
    add('Product', ProductID=pid, SKU=f"{CODE[cat]}-{pid:04d}", Name=name, Description=desc, Price=money(price), Weight=Decimal(str(wt)).quantize(Decimal('0.001')),
        Status=status, CategoryID=cat)
    prod.append(dict(id=pid, name=name, price=money(price), status=status, grp=grp, cat=cat))
pid_by_name = {p['name']: p['id'] for p in prod}
BUNDLES = {
    'Home Office Starter Bundle': [('Novatek Student 14', 1), ('Wireless Mouse M20', 1), ('ErgoChair Office Chair', 1)],
    'Gamer Setup Bundle': [('Zenix Gamer X', 1), ('Mechanical Keyboard K8', 1), ('Wireless Mouse M20', 1), ('27" Monitor QHD', 1), ('Zenix Wireless Headphones H1', 1)],
    'Smart Kitchen Bundle': [('HomePro Air Fryer 5L', 1), ('HomePro Blender 1.5L', 1), ('HomePro Electric Kettle', 1), ('HomePro Coffee Maker', 1)],
}
for b, comps in BUNDLES.items():
    for cn, q in comps:
        add('ProductComponent', ProductID=pid_by_name[b], ComponentProductID=pid_by_name[cn], ComponentQty=Decimal(q).quantize(Decimal('0.001')))

# ------------------------------------------------------------------ suppliers, agreements, audits
SUPPLIERS = [('TechSource Egypt', 'tech', 'sales@techsource.example.com', '17 Abdel Khalek Tharwat St, Cairo'),
             ('Nile Electronics Trading', 'audio', 'orders@nileelectronics.example.com', '3 Ramses St, Cairo'),
             ('HomePro Distribution', 'home', 'b2b@homeprodist.example.com', 'Industrial Zone, 10th of Ramadan City'),
             ('Delta Furniture Co', 'furn', 'wholesale@deltafurniture.example.com', 'Damietta Furniture City, Damietta'),
             ('Cairo Digital Imports', 'tech', 'trade@cairodigital.example.com', '21 Gameat El Dowal St, Giza'),
             ('Alex Global Supply', 'home', 'supply@alexglobal.example.com', 'Borg El Arab Industrial Zone, Alexandria')]
for sid, (n, grp, email, addr) in enumerate(SUPPLIERS, 1):
    add('Supplier', SupplierID=sid, CompanyName=n, TaxNumber=f"{R.randint(100, 999)}-{R.randint(100, 999)}-{R.randint(100, 999)}", Email=email, Address=addr)
    add('SupplierPhone', SupplierID=sid, PhoneNumber=phone())
sup_groups = collections.defaultdict(list)
for sid, s in enumerate(SUPPLIERS, 1):
    sup_groups[s[1]].append(sid)
agreements = []
aid = 0
for p in prod:
    if p['grp'] is None or p['status'] == 'Draft':
        continue
    sups = R.sample(sup_groups[p['grp']], k=min(len(sup_groups[p['grp']]), R.choice([1, 2])))
    for sid in sups:
        dates = [rdate(dt.date(2024, 6, 1), dt.date(2025, 3, 31))]
        if R.random() < 0.5:
            dates.append(rdate(dt.date(2025, 9, 1), dt.date(2026, 6, 30)))
        for k, d in enumerate(dates):
            aid += 1
            price = money(p['price'] * Decimal(str(round(R.uniform(0.66, 0.80) + 0.02 * k, 3))))
            add('SupplyAgreement', AgreementID=aid, SupplierID=sid, ProductID=p['id'], AgreementPrice=price,
                MinQuantity=R.choice([5, 10, 20, 25, 50]), LeadTime=R.choice([3, 5, 7, 10, 14, 21]), AgreementDate=d)
            agreements.append(dict(id=aid, sid=sid, pid=p['id'], date=d, price=price))
auditors = [e['id'] for e in employees if e['dept'] == 4]
for k, ag in enumerate(R.sample(agreements, 14), 1):
    score = money(R.uniform(58, 98))
    add('Audit', AuditID=k, AgreementID=ag['id'], AuditorEmpID=R.choice(auditors), AuditDate=min(TODAY, ag['date'] + dt.timedelta(days=R.randint(30, 300))),
        Score=score, Comments=R.choice(['Delivery times and quality within agreed terms.', 'Minor packaging defects noted; follow-up scheduled.',
                                        'Pricing consistent with agreement.', 'Late deliveries observed in the last quarter.', 'Excellent compliance and documentation.']),
        ApprovalStatus='Approved' if score >= 75 else ('Pending' if score >= 65 else 'Rejected'))

# ------------------------------------------------------------------ warehouses, campaigns
WH = [(1, 'Cairo Main Distribution Center', '10th of Ramadan City, Cairo', 20000, 1), (2, 'Cairo Downtown Backroom', '12 Talaat Harb St, Cairo', 3000, 1),
      (3, 'Alexandria Distribution Center', 'Borg El Arab, Alexandria', 12000, 2), (4, 'Giza Warehouse', '6th of October City, Giza', 9000, 3),
      (5, 'Giza Annex', 'Mohandessin, Giza', 2500, 3)]
for w in WH:
    add('Warehouse', WarehouseID=w[0], Name=w[1], Location=w[2], Capacity=w[3], BranchID=w[4])
branch_wh = collections.defaultdict(list)
for w in WH:
    branch_wh[w[4]].append(w[0])

CAMPAIGNS = [('Back to School 2025', dt.date(2025, 8, 15), dt.date(2025, 9, 30), 'Laptops, accessories and backpacks for the new school year'),
             ('White Friday 2025', dt.date(2025, 11, 20), dt.date(2025, 11, 30), 'Biggest annual sale across electronics and appliances'),
             ('Ramadan Offers 2026', dt.date(2026, 2, 18), dt.date(2026, 3, 19), 'Kitchen appliances and TVs for Ramadan'),
             ('Summer Tech Sale 2026', dt.date(2026, 6, 15), dt.date(2026, 7, 31), 'Phones, audio and accessories'),
             ('Back to School 2026', dt.date(2026, 8, 20), dt.date(2026, 9, 30), 'Laptops, accessories and office furniture'),
             ('White Friday 2026', dt.date(2026, 11, 20), dt.date(2026, 11, 30), 'Annual sale across all branches'),
             ('Winter Clearance 2026', dt.date(2026, 12, 10), dt.date(2027, 1, 10), 'Season-end clearance on selected items')]
sellable = [p for p in prod if p['status'] == 'Active']
offers = {}      # (product, branch) -> [(start, end, rate)]
for cidx, (n, s, e, d) in enumerate(CAMPAIGNS, 1):
    add('Campaign', CampaignID=cidx, Name=n, StartDate=s, EndDate=e, Description=d)
    seen = set()
    for _ in range(R.randint(9, 14)):
        p, b = R.choice(sellable), R.choice([1, 2, 3])
        if (p['id'], b) in seen:
            continue
        seen.add((p['id'], b))
        rate = money(R.choice([5, 8, 10, 12, 15, 20, 25]))
        add('CampaignOffer', CampaignID=cidx, ProductID=p['id'], BranchID=b, DiscountRate=rate)
        offers.setdefault((p['id'], b), []).append((s, e, rate))

# ------------------------------------------------------------------ orders, payments, shipments, reservations
DELIVERY = ['Nile Express', 'Delta Couriers', 'FastTrack Egypt', 'Pharaoh Logistics']
for i, n in enumerate(DELIVERY, 1):
    add('DeliveryCompany', CompanyID=i, Name=n)
BANKS = ['Banque Misr', 'National Bank of Egypt', 'CIB', 'QNB Egypt', 'Banque du Caire']
WALLETS = ['Vodafone Cash', 'Orange Cash', 'Etisalat Cash', 'InstaPay']
PAYMIX = {'In-Store': [('CASH', 40), ('CARD', 50), ('WALLET', 10)], 'Online': [('CARD', 55), ('WALLET', 30), ('BANK', 15)], 'Phone': [('BANK', 50), ('CARD', 30), ('CASH', 20)]}
pay_id = ship_id = 0
rc_counter = 0


def wchoice(pairs):
    tot = sum(w for _, w in pairs)
    x = R.uniform(0, tot)
    for v, w in pairs:
        x -= w
        if x <= 0:
            return v
    return pairs[-1][0]


def pick_status(age):
    if age >= 45:
        return wchoice([('Delivered', 94), ('Cancelled', 6)])
    if age >= 14:
        return wchoice([('Delivered', 65), ('Shipped', 12), ('Paid', 8), ('Confirmed', 5), ('Cancelled', 10)])
    if age >= 3:
        return wchoice([('Shipped', 30), ('Paid', 30), ('Confirmed', 15), ('Pending', 10), ('Cancelled', 15)])
    return wchoice([('Pending', 40), ('Confirmed', 30), ('Paid', 20), ('Cancelled', 10)])


def make_payment(order_id, amount, status, when, ptype):
    global pay_id, rc_counter
    pay_id += 1
    add('Payment', PaymentID=pay_id, OrderID=order_id, Amount=amount, PaymentDate=when, Status=status, PaymentType=ptype)
    if ptype == 'CASH':
        rc_counter += 1
        add('PaymentCash', PaymentID=pay_id, PaymentType='CASH', Receipt=f"RC-{when:%Y}-{rc_counter:06d}")
    elif ptype == 'CARD':
        add('PaymentCard', PaymentID=pay_id, PaymentType='CARD', AuthCode=''.join(R.choice('ABCDEFGHJKLMNPQRSTUVWXYZ23456789') for _ in range(8)),
            LastFour=''.join(R.choice('0123456789') for _ in range(4)))
    elif ptype == 'BANK':
        add('PaymentBankTransfer', PaymentID=pay_id, PaymentType='BANK', Bank=R.choice(BANKS), Reference=f"TRF{R.randint(10**9, 10**10 - 1)}")
    else:
        add('PaymentWallet', PaymentID=pay_id, PaymentType='WALLET', Provider=R.choice(WALLETS), Reference=f"W{R.randint(10**9, 10**10 - 1)}")


reserved = collections.Counter()       # (warehouse, product) -> qty
orders_meta = []
sales_by_branch = collections.defaultdict(list)
for e in sales_reps:
    sales_by_branch[e['branch']].append(e['id'])
N_ORDERS = 160
order_dates = sorted([rdate(dt.date(2025, 1, 5), dt.date(2026, 12, 18)) for _ in range(N_ORDERS - 55)] +
                     [rdate(dt.date(2026, 11, 10), dt.date(2026, 12, 18)) for _ in range(55)])   # recent activity for open orders
for oid, od in enumerate(order_dates, 1):
    branch = R.choices([1, 2, 3], weights=[45, 30, 25])[0]
    elig = [c for c in cust if c['reg'] <= od and c['id'] not in (21, 22)]      # two registered customers who never ordered
    c = R.choice(elig[:6] + elig) if len(elig) > 6 else R.choice(elig)
    odt = dt.datetime.combine(od, dt.time(R.randint(10, 21), R.randint(0, 59)))
    channel = wchoice([('In-Store', 45), ('Online', 40), ('Phone', 15)])
    age = (TODAY - od).days
    status = pick_status(age)
    products = R.sample(sellable, R.choice([1, 1, 2, 2, 3, 4]))
    lines = []
    for ln, p in enumerate(products, 1):
        qty = R.randint(1, 4) if p['price'] < 1500 else R.randint(1, 2)
        disc = Decimal('0.00')
        for s, e_, r in offers.get((p['id'], branch), []):
            if s <= od <= e_:
                disc = max(disc, r)
        if disc == 0 and c['type'] == 'C':
            disc = Decimal('5.00')
        lines.append(dict(ln=ln, pid=p['id'], qty=qty, price=p['price'], disc=disc, net=line_net(qty, p['price'], disc)))
    subtotal = sum((l['net'] for l in lines), Decimal('0.00'))
    rep = R.choice(sales_by_branch[branch])
    add('OrderHeader', OrderID=oid, CustomerID=c['id'], SalesRepID=rep, BranchID=branch, OrderDate=odt, Status=status, Channel=channel, Subtotal=subtotal, Total=subtotal)
    for l in lines:
        add('OrderLine', OrderID=oid, LineNumber=l['ln'], ProductID=l['pid'], Quantity=l['qty'], SalePrice=l['price'], Discount=l['disc'])
    # --- payments
    ptype = wchoice(PAYMIX[channel])
    pay_when = odt + dt.timedelta(minutes=R.randint(2, 180))
    if status in ('Paid', 'Shipped', 'Delivered'):
        if R.random() < 0.15 and subtotal > 500:
            first = money((subtotal * Decimal(R.choice([30, 40, 50]))) / 100)
            make_payment(oid, first, 'Completed', pay_when, ptype)
            make_payment(oid, subtotal - first, 'Completed', pay_when + dt.timedelta(days=1), wchoice(PAYMIX[channel]))
        else:
            make_payment(oid, subtotal, 'Completed', pay_when, ptype)
    elif status == 'Confirmed' and R.random() < 0.5:
        make_payment(oid, money(subtotal * Decimal('0.30')), 'Completed', pay_when, ptype)
    elif status == 'Cancelled' and R.random() < 0.4:
        make_payment(oid, subtotal, 'Refunded', pay_when + dt.timedelta(days=1), ptype)
    # --- shipments
    shipped = {l['ln']: 0 for l in lines}
    plan = []                                           # list of {ln: qty} per shipment
    if status in ('Shipped', 'Delivered'):
        plan = [{l['ln']: l['qty'] for l in lines}]
        if R.random() < 0.25:
            s1, s2 = {}, {}
            for l in lines:
                if l['qty'] >= 2 and R.random() < 0.5:
                    a = R.randint(1, l['qty'] - 1); s1[l['ln']] = a; s2[l['ln']] = l['qty'] - a
                elif l['ln'] % 2 == 1:
                    s1[l['ln']] = l['qty']
                else:
                    s2[l['ln']] = l['qty']
            if s1 and s2:
                plan = [s1, s2]
    elif status == 'Paid' and R.random() < 0.4:
        first = lines[0]
        if len(lines) >= 2:
            plan = [{first['ln']: first['qty']}]
        elif first['qty'] >= 2:
            plan = [{first['ln']: R.randint(1, first['qty'] - 1)}]
    prev_ship = od
    cust_ad = R.choice(cust_addr[c['id']])
    for si, sl in enumerate(plan):
        ship_id += 1
        lo = 1 if si == 0 else 0
        ship_date = min(TODAY, prev_ship + dt.timedelta(days=R.randint(lo, 3 if si == 0 else 2)))
        if si == 0:
            ship_date = max(ship_date, od + dt.timedelta(days=1)) if age >= 1 else od
            ship_date = min(ship_date, TODAY)
        prev_ship = ship_date
        last = si == len(plan) - 1
        if status == 'Delivered':
            deliv, sstat = ship_date + dt.timedelta(days=R.randint(1, 4)), 'Delivered'
        else:
            deliv = ship_date + dt.timedelta(days=R.randint(1, 3))
            if deliv <= TODAY and not (last and status == 'Shipped'):
                sstat = 'Delivered'
            else:
                deliv, sstat = None, 'Shipped'
        add('Shipment', ShipmentID=ship_id, OrderID=oid, CompanyID=R.randint(1, 4), TrackingNumber=f"NX{R.randint(10**8, 10**9 - 1)}", ShipDate=ship_date,
            DeliveryDate=deliv, Status=sstat, ShipToStreet=cust_ad['Street'], ShipToCity=cust_ad['City'],
            ShipToPostalCode=str(R.randint(11000, 12999)), ShipToCountry='Egypt')
        for ln, q in sl.items():
            add('ShipmentLine', ShipmentID=ship_id, OrderID=oid, LineNumber=ln, ShippedQty=q)
            shipped[ln] += q
    # --- reservations for what is still waiting to ship
    if status in ('Pending', 'Confirmed', 'Paid'):
        wh = branch_wh[branch][0]
        for l in lines:
            remaining = l['qty'] - shipped[l['ln']]
            if remaining > 0:
                add('StockReservation', OrderID=oid, LineNumber=l['ln'], WarehouseID=wh, ProductID=l['pid'], Quantity=remaining)
                reserved[(wh, l['pid'])] += remaining
    orders_meta.append(dict(id=oid, cust=c['id'], status=status, date=od, total=subtotal, lines=lines, branch=branch))

# ------------------------------------------------------------------ inventory
for w in WH:
    for p in prod:
        if p['status'] == 'Draft':
            continue
        is_dc = w[0] == branch_wh[w[4]][0]
        if not is_dc and R.random() > 0.6:
            continue
        base = R.randint(15, 220)
        if R.random() < 0.08:
            base = R.randint(2, 9)                       # deliberately low stock for the reorder report
        res = reserved[(w[0], p['id'])]
        add('Inventory', WarehouseID=w[0], ProductID=p['id'], Quantity=base + res, ReservedQty=res, ReorderLevel=R.choice([10, 15, 20, 25, 30]),
            UpdateDate=dt.datetime(2026, R.randint(10, 12), R.randint(1, 18), R.randint(8, 17), R.randint(0, 59)))
assert all(any(i['WarehouseID'] == k[0] and i['ProductID'] == k[1] for i in rows['Inventory']) for k in reserved)

# ------------------------------------------------------------------ purchase orders
buyers = {b: [e['id'] for e in employees if e['branch'] == b and e['dept'] == 4] for b in (1, 2, 3)}
ag_by_sup = collections.defaultdict(list)
for ag in agreements:
    ag_by_sup[ag['sid']].append(ag)
po_status_plan = ['Received'] * 12 + ['Ordered', 'Ordered', 'Draft', 'Cancelled']
for poid, st in enumerate(po_status_plan, 1):
    sid = R.choice(list(ag_by_sup))
    wh = R.choice(WH)
    cdate = rdate(dt.date(2025, 2, 1), dt.date(2026, 10, 31)) if st == 'Received' else rdate(dt.date(2026, 11, 20), dt.date(2026, 12, 18))
    pool = [a for a in ag_by_sup[sid] if a['date'] <= cdate]
    if not pool:
        pool = ag_by_sup[sid]
    chosen = {}
    for a in sorted(pool, key=lambda x: x['date']):
        chosen[a['pid']] = a                              # latest agreement wins
    items = R.sample(list(chosen.values()), k=min(len(chosen), R.randint(2, 4)))
    add('PurchaseOrder', PO_ID=poid, SupplierID=sid, EmployeeID=R.choice(buyers[wh[4]]), WarehouseID=wh[0], CreationDate=cdate,
        ArrivalDate=min(TODAY, cdate + dt.timedelta(days=R.randint(4, 21))) if st == 'Received' else None, Status=st)
    for ln, a in enumerate(items, 1):
        add('PurchaseOrderLine', PO_ID=poid, LineNumber=ln, ProductID=a['pid'], Quantity=R.choice([20, 30, 40, 60, 80, 100]), UnitCost=a['price'])

# ------------------------------------------------------------------ loyalty, reviews
spent = collections.Counter()
for o in orders_meta:
    if o['status'] not in ('Cancelled',):
        spent[o['cust']] += o['total']
for n, c in enumerate(R.sample(cust, 18), 1):
    pts = int(spent[c['id']] // 100)
    lvl = 'Platinum' if pts >= 4000 else 'Gold' if pts >= 1500 else 'Silver' if pts >= 500 else 'Bronze'
    add('LoyaltyAccount', MembershipNo=f"LYL-{n:06d}", CustomerID=c['id'], AccountDate=min(TODAY, c['reg'] + dt.timedelta(days=R.randint(0, 30))), Level=lvl, Points=pts)
COMMENTS = {5: ['Excellent quality, exactly as described.', 'Great value for the price, highly recommended.', 'Fast delivery and the product works perfectly.'],
            4: ['Very good overall, minor packaging issues.', 'Good product, would buy again.', 'Works well, battery could be better.'],
            3: ['Average. Does the job but nothing special.', 'Okay for the price.'],
            2: ['Not as good as expected.', 'Had an issue after two weeks, support was slow.'],
            1: ['Arrived defective, requested a replacement.']}
delivered = [(o, l) for o in orders_meta if o['status'] == 'Delivered' for l in o['lines']]
seen, n_rev = set(), 0
R.shuffle(delivered)
for o, l in delivered:
    if (o['cust'], l['pid']) in seen or n_rev >= 48:
        continue
    seen.add((o['cust'], l['pid']))
    n_rev += 1
    rating = wchoice([(1, 3), (2, 7), (3, 15), (4, 35), (5, 40)])
    rd = min(TODAY, o['date'] + dt.timedelta(days=R.randint(8, 40)))
    add('ProductReview', ReviewID=n_rev, CustomerID=o['cust'], ProductID=l['pid'], Rating=rating, Comment=R.choice(COMMENTS[rating]), ReviewDate=rd)

# ------------------------------------------------------------------ training
COURSES = [('Customer Service Excellence', 16, 'Handling customers professionally in store and by phone'), ('Retail Sales Techniques', 24, 'Consultative selling and upselling'),
           ('Inventory Management & WMS', 20, 'Stock control, cycle counts and warehouse systems'), ('Workplace Safety & First Aid', 8, 'Safety procedures and first-aid basics'),
           ('Technical Support Level 1', 30, 'Diagnosing common device issues'), ('Procurement & Vendor Management', 18, 'Negotiation, agreements and supplier audits')]
for i, (t, d, ds) in enumerate(COURSES, 1):
    add('Course', CourseID=i, Title=t, Duration=d, Description=ds)
enr = cert = 0
for e in R.sample(employees, 24):
    for cid_ in R.sample(range(1, 7), R.choice([1, 2])):
        enr += 1
        dur = COURSES[cid_ - 1][1]
        start = rdate(dt.date(2025, 2, 1), dt.date(2026, 11, 20))
        end = start + dt.timedelta(days=max(2, dur // 6))
        if end > TODAY:
            add('Enrollment', EnrollmentID=enr, EmployeeID=e['id'], CourseID=cid_, StartDate=start, EndDate=None, Score=None, Status='Enrolled')
            continue
        outcome = wchoice([('Completed', 80), ('Failed', 8), ('Dropped', 12)])
        score = money(R.uniform(65, 99)) if outcome == 'Completed' else money(R.uniform(35, 59)) if outcome == 'Failed' else None
        add('Enrollment', EnrollmentID=enr, EmployeeID=e['id'], CourseID=cid_, StartDate=start, EndDate=end, Score=score, Status=outcome)
        if outcome == 'Completed':
            cert += 1
            add('Certificate', CertificateNo=f"CERT-{end:%Y}-{cert:04d}", EnrollmentID=enr, IssueDate=min(TODAY, end + dt.timedelta(days=3)))


# ================================================================== validation (mirrors DB rules)
def validate():
    errs = []
    emp = {r['EmpID']: r for r in rows['Employee']}
    sub = {r['EmpID'] for t in ('FullTimeEmployee', 'PartTimeEmployee', 'ContractEmployee') for r in rows[t]}
    if set(emp) != sub:
        errs.append('employee subtype completeness')
    for d in rows['Department']:
        m = emp[d['ManagerEmpID']]
        if (m['BranchID'], m['DeptNumber']) != (d['BranchID'], d['DeptNumber']):
            errs.append(f"manager of dept {d} not in dept")
    cs = {r['CustomerID'] for t in ('IndividualCustomer', 'CorporateCustomer') for r in rows[t]}
    if cs != {r['CustomerID'] for r in rows['Customer']}:
        errs.append('customer subtype completeness')
    pays = collections.defaultdict(Decimal)
    ptypes = {r['PaymentID']: r['PaymentType'] for r in rows['Payment']}
    subp = {r['PaymentID']: r['PaymentType'] for t in ('PaymentCash', 'PaymentCard', 'PaymentBankTransfer', 'PaymentWallet') for r in rows[t]}
    if ptypes != subp:
        errs.append('payment subtype mismatch')
    for p in rows['Payment']:
        if p['Status'] in ('Pending', 'Completed'):
            pays[p['OrderID']] += p['Amount']
    shipped = collections.Counter()
    for s in rows.get('ShipmentLine', []):
        shipped[(s['OrderID'], s['LineNumber'])] += s['ShippedQty']
    lines = {(l['OrderID'], l['LineNumber']): l for l in rows['OrderLine']}
    for k, q in shipped.items():
        if q > lines[k]['Quantity']:
            errs.append(f'over-shipped {k}')
    res_line = collections.Counter()
    for r in rows.get('StockReservation', []):
        res_line[(r['OrderID'], r['LineNumber'])] += r['Quantity']
    for o in rows['OrderHeader']:
        oid, st = o['OrderID'], o['Status']
        ls = [l for l in rows['OrderLine'] if l['OrderID'] == oid]
        tot = sum((line_net(l['Quantity'], l['SalePrice'], l['Discount']) for l in ls), Decimal('0.00'))
        if tot != o['Total'] or tot != o['Subtotal']:
            errs.append(f'total mismatch {oid}')
        if pays[oid] > o['Total']:
            errs.append(f'overpaid {oid}')
        full = all(shipped[(oid, l['LineNumber'])] == l['Quantity'] for l in ls)
        if st in ('Shipped', 'Delivered') and not full:
            errs.append(f'{st} order not fully shipped {oid}')
        if st in ('Shipped', 'Delivered', 'Paid') and st != 'Cancelled' and pays[oid] != o['Total']:
            errs.append(f'{st} order not fully paid {oid}')
        for l in ls:
            expect = (l['Quantity'] - shipped[(oid, l['LineNumber'])]) if st in ('Pending', 'Confirmed', 'Paid') else 0
            if res_line[(oid, l['LineNumber'])] != expect:
                errs.append(f'reservation mismatch {oid}/{l["LineNumber"]}')
        if st in ('Cancelled', 'Pending') and oid in {s['OrderID'] for s in rows['Shipment']}:
            errs.append(f'shipment on {st} order {oid}')
    for s in rows['Shipment']:
        if s['ShipDate'] > TODAY or (s['DeliveryDate'] and s['DeliveryDate'] > TODAY):
            errs.append('future shipment')
        od = next(o for o in rows['OrderHeader'] if o['OrderID'] == s['OrderID'])['OrderDate'].date()
        if s['ShipDate'] < od:
            errs.append('shipped before ordered')
    inv = {(i['WarehouseID'], i['ProductID']): i for i in rows['Inventory']}
    for k, i in inv.items():
        if i['ReservedQty'] > i['Quantity'] or i['ReservedQty'] != reserved[k]:
            errs.append(f'inventory {k}')
    sup = {r['EmpID'] for r in rows['Employee'] if r['SupervisorEmpID']}
    for r in rows['Employee']:
        if r['SupervisorEmpID'] == r['EmpID']:
            errs.append('self supervision')
    # review requires a delivered purchase
    bought = {(o['CustomerID'], l['ProductID']) for o in rows['OrderHeader'] if o['Status'] == 'Delivered' for l in rows['OrderLine'] if l['OrderID'] == o['OrderID']}
    for r in rows['ProductReview']:
        if (r['CustomerID'], r['ProductID']) not in bought:
            errs.append('review without purchase')
    emails = [r['Email'] for r in rows['Customer']]
    if len(set(emails)) != len(emails):
        errs.append('duplicate email')
    return errs


# ================================================================== emit SQL
def lit(v):
    if v is None:
        return 'NULL'
    if isinstance(v, bool):
        return '1' if v else '0'
    if isinstance(v, Decimal):
        return str(v)
    if isinstance(v, int):
        return str(v)
    if isinstance(v, dt.datetime):
        return f"'{v:%Y-%m-%dT%H:%M:%S}'"
    if isinstance(v, dt.date):
        return f"'{v:%Y-%m-%d}'"
    return "N'" + str(v).replace("'", "''") + "'"


IDENTITY = {'Branch', 'Employee', 'Customer', 'Supplier', 'Product', 'Category', 'SupplyAgreement', 'Audit', 'OrderHeader', 'Warehouse', 'Payment',
            'DeliveryCompany', 'Shipment', 'PurchaseOrder', 'ProductReview', 'Campaign', 'Course', 'Enrollment'}
ORDER = ['Branch', 'BranchPhone', 'Department', 'Employee', 'EmployeePhone', 'Dependent', 'FullTimeEmployee', 'PartTimeEmployee', 'ContractEmployee', 'SalesRep', 'TechSupport',
         'Customer', 'CustomerPhone', 'IndividualCustomer', 'CorporateCustomer', 'LoyaltyAccount', 'CustomerAddress',
         'Supplier', 'SupplierPhone', 'Category', 'Product', 'SupplyAgreement', 'Audit', 'ProductComponent',
         'Warehouse', 'OrderHeader', 'OrderLine', 'Inventory', 'StockReservation',
         'Payment', 'PaymentCash', 'PaymentCard', 'PaymentBankTransfer', 'PaymentWallet', 'DeliveryCompany', 'Shipment', 'ShipmentLine',
         'PurchaseOrder', 'PurchaseOrderLine', 'ProductReview', 'Campaign', 'CampaignOffer', 'Course', 'Enrollment', 'Certificate']


def emit():
    errs = validate()
    assert not errs, errs[:10]
    out = ['/* Sample data for RetailDB.  Generated by scripts/generate_seed_data.py (deterministic, seed 2026).',
           '   Reference date for "today" in the data: 2026-12-19.  Amounts are in EGP. */',
           'USE RetailDB;', 'GO', '', 'SET NOCOUNT ON;', 'SET XACT_ABORT ON;', 'BEGIN TRANSACTION;', '']
    for t in ORDER:
        data = rows.get(t, [])
        if not data:
            continue
        cols = list(data[0].keys())
        if t == 'Department':       # circular FK with Employee: managers are assigned after the employees exist
            out.append('-- Departments are created without managers first (circular FK with Employee).')
            data = [dict(d, ManagerEmpID=None) for d in data]
        out.append(f'-- {t} ({len(data)} rows)')
        if t in IDENTITY:
            out.append(f'SET IDENTITY_INSERT dbo.{t} ON;')
        for i in range(0, len(data), 400):
            chunk = data[i:i + 400]
            out.append(f"INSERT INTO dbo.{t} ({', '.join(cols)}) VALUES")
            out.append(',\n'.join('    (' + ', '.join(lit(r[c]) for c in cols) + ')' for r in chunk) + ';')
        if t in IDENTITY:
            out.append(f'SET IDENTITY_INSERT dbo.{t} OFF;')
        out.append('')
        if t == 'Employee':
            pass
        if t == 'TechSupport':
            out.append('-- Assign department managers now that employees exist.')
            for d in rows['Department']:
                out.append(f"UPDATE dbo.Department SET ManagerEmpID = {d['ManagerEmpID']} WHERE BranchID = {d['BranchID']} AND DeptNumber = {d['DeptNumber']};")
            out.append('')
    out += ['COMMIT TRANSACTION;', 'GO', '']
    path = ROOT / 'sql/03_seed_data/001_seed_data.sql'
    path.write_text('\n'.join(out), encoding='utf-8')
    return path


if __name__ == '__main__':
    p = emit()
    print('written', p)
    for t in ORDER:
        print(f'  {t:<22}{len(rows.get(t, [])):>5}')
    print('orders by status:', dict(collections.Counter(o['status'] for o in orders_meta)))
