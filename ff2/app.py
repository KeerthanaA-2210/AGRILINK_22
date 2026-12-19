import os, sqlite3, csv, re
from datetime import datetime
from functools import wraps
from urllib.parse import quote
import requests
from flask import Flask, request, redirect, session, flash, render_template_string, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from translations import TRANSLATIONS, translate as translate_ui

HERE=os.path.dirname(os.path.abspath(__file__)); DB=os.getenv('DATABASE_PATH',os.path.join(HERE,'agrilink.db')); MANDI_CSV=os.getenv('MANDI_CSV_PATH',os.path.join(HERE,'karnataka_mandi_data.csv'))
app=Flask(__name__); app.secret_key=os.getenv('SECRET_KEY') or ('local-development-only-change-before-deployment' if os.getenv('FLASK_ENV')!='production' else os.urandom(32))

import base64 as _b64
LOGO_PNG=_b64.b64decode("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")
@app.route('/brand-logo.png')
@app.route('/favicon.ico')
def brand_logo():
 """Serves the AgriLink logo from inside the app, so it shows on Render even if the static folder is not deployed."""
 return app.response_class(LOGO_PNG,mimetype='image/png',headers={'Cache-Control':'public, max-age=604800'})
app.config.update(SESSION_COOKIE_HTTPONLY=True,SESSION_COOKIE_SAMESITE='Lax',SESSION_COOKIE_SECURE=(os.getenv('COOKIE_SECURE','').lower()=='true'))

@app.context_processor
def inject_language_tools():
    language = session.get('language', 'en')
    return {
        't': lambda key: translate_ui(key, language),
        'KANNADA_TRANSLATIONS': TRANSLATIONS['kn'],
        'CURRENT_LANGUAGE': language,
    }

CROPS={
'Tomato':('🍅','https://images.unsplash.com/photo-1546094096-0df4bcaaa337?w=900','Vegetable · ತರಕಾರಿ'),
'Onion':('🧅','https://images.unsplash.com/photo-1508747703725-719777637510?w=900','Vegetable · ತರಕಾರಿ'),
'Ragi':('🌾','/static/images/ragi.jpg','Millet · ಸಿರಿಧಾನ್ಯ'),
'Paddy':('🌾','https://kcdn.krishijagran.com/media/9453/rice-1491868_640_pixabay.jpg?upscale=false&width=1280','Grain · ಧಾನ್ಯ'),
'Potato':('🥔','https://images.unsplash.com/photo-1518977676601-b53f82aba655?w=900','Vegetable · ತರಕಾರಿ'),
'Arecanut':('🌴','https://images.unsplash.com/photo-1599940824399-b87987ceb72a?w=900','Plantation crop · ತೋಟದ ಬೆಳೆ'),
'Groundnut':('🥜','https://images.unsplash.com/photo-1567892737950-30c4db37cd89?w=900','Oilseed · ಎಣ್ಣೆಕಾಳು'),
'Maize':('🌽','https://images.unsplash.com/photo-1551754655-cd27e38d2076?w=900','Cereal · ಧಾನ್ಯ')}
def db():
 c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; return c
def q(sql,args=(),one=False):
 c=db(); cur=c.execute(sql,args); rows=cur.fetchall(); c.commit(); c.close(); return (rows[0] if rows else None) if one else rows
def init():
 c=db(); c.executescript('''
 CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,name TEXT NOT NULL,email TEXT UNIQUE NOT NULL,password TEXT NOT NULL,role TEXT NOT NULL,phone TEXT DEFAULT '',location TEXT DEFAULT '',status TEXT DEFAULT 'pending');
 CREATE TABLE IF NOT EXISTS listings(id INTEGER PRIMARY KEY,farmer_id INTEGER NOT NULL,crop TEXT NOT NULL,quantity REAL NOT NULL,quality TEXT DEFAULT '',location TEXT DEFAULT '',price REAL NOT NULL,description TEXT DEFAULT '',status TEXT DEFAULT 'active',created_at TEXT DEFAULT CURRENT_TIMESTAMP);
 CREATE TABLE IF NOT EXISTS offers(id INTEGER PRIMARY KEY,listing_id INTEGER NOT NULL,buyer_id INTEGER NOT NULL,quantity REAL NOT NULL,price REAL NOT NULL,message TEXT DEFAULT '',status TEXT DEFAULT 'pending',transaction_status TEXT DEFAULT 'not_started',created_at TEXT DEFAULT CURRENT_TIMESTAMP);
 CREATE TABLE IF NOT EXISTS complaints(id INTEGER PRIMARY KEY,user_id INTEGER NOT NULL,subject TEXT NOT NULL,message TEXT NOT NULL,status TEXT DEFAULT 'open',created_at TEXT DEFAULT CURRENT_TIMESTAMP);
 CREATE TABLE IF NOT EXISTS buyer_requirements(id INTEGER PRIMARY KEY,buyer_id INTEGER NOT NULL,crop TEXT NOT NULL,quantity REAL NOT NULL,quality TEXT DEFAULT '',location TEXT DEFAULT '',target_price REAL DEFAULT 0,notes TEXT DEFAULT '',status TEXT DEFAULT 'active',created_at TEXT DEFAULT CURRENT_TIMESTAMP);
 CREATE TABLE IF NOT EXISTS market_prices(id INTEGER PRIMARY KEY,state TEXT NOT NULL,district TEXT NOT NULL,market TEXT NOT NULL,commodity TEXT NOT NULL,variety TEXT DEFAULT '',grade TEXT DEFAULT '',arrival_date TEXT NOT NULL,min_price REAL NOT NULL,max_price REAL NOT NULL,modal_price REAL NOT NULL,source TEXT NOT NULL DEFAULT 'data.gov.in / AGMARKNET', UNIQUE(state,district,market,commodity,variety,grade,arrival_date,min_price,max_price,modal_price));
 CREATE INDEX IF NOT EXISTS idx_market_filter ON market_prices(commodity,district,market,arrival_date);
 CREATE TABLE IF NOT EXISTS fpo_groups(id INTEGER PRIMARY KEY, name TEXT NOT NULL, leader_id INTEGER NOT NULL, district TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
 CREATE TABLE IF NOT EXISTS fpo_members(id INTEGER PRIMARY KEY, group_id INTEGER NOT NULL, farmer_id INTEGER NOT NULL, UNIQUE(group_id,farmer_id));
 CREATE TABLE IF NOT EXISTS fpo_contributions(id INTEGER PRIMARY KEY, group_id INTEGER NOT NULL, farmer_id INTEGER NOT NULL, crop TEXT NOT NULL, quantity REAL NOT NULL, quality TEXT DEFAULT '', location TEXT DEFAULT '', published INTEGER NOT NULL DEFAULT 0, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
 CREATE TABLE IF NOT EXISTS buyer_verification(user_id INTEGER PRIMARY KEY, status TEXT NOT NULL DEFAULT 'pending', note TEXT DEFAULT '', updated_at TEXT DEFAULT CURRENT_TIMESTAMP);
 CREATE TABLE IF NOT EXISTS offer_events(id INTEGER PRIMARY KEY, offer_id INTEGER NOT NULL, actor_id INTEGER NOT NULL, event TEXT NOT NULL, note TEXT DEFAULT '', created_at TEXT DEFAULT CURRENT_TIMESTAMP);
 CREATE TABLE IF NOT EXISTS market_sync_log(id INTEGER PRIMARY KEY, source TEXT NOT NULL, fetched_at TEXT DEFAULT CURRENT_TIMESTAMP, records INTEGER DEFAULT 0, status TEXT NOT NULL, message TEXT DEFAULT '');
 CREATE TABLE IF NOT EXISTS price_alerts(id INTEGER PRIMARY KEY, farmer_id INTEGER NOT NULL, commodity TEXT NOT NULL, district TEXT DEFAULT '', target_price REAL NOT NULL, direction TEXT NOT NULL DEFAULT 'above', active INTEGER NOT NULL DEFAULT 1, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
 ''');
 # Safe additive migrations for existing databases
 cols={r[1] for r in c.execute('PRAGMA table_info(listings)').fetchall()}
 if 'reserved_quantity' not in cols: c.execute('ALTER TABLE listings ADD COLUMN reserved_quantity REAL NOT NULL DEFAULT 0')
 ocols={r[1] for r in c.execute('PRAGMA table_info(offers)').fetchall()}
 # Older bundled databases may predate offer timestamps; add them safely.
 if 'created_at' not in ocols: c.execute('ALTER TABLE offers ADD COLUMN created_at TEXT DEFAULT NULL')
 if 'completed_at' not in ocols: c.execute('ALTER TABLE offers ADD COLUMN completed_at TEXT DEFAULT NULL')
 for col, definition in [('variety',"TEXT DEFAULT ''"),('harvest_date',"TEXT DEFAULT ''"),('delivery_date',"TEXT DEFAULT ''"),('packaging',"TEXT DEFAULT ''"),('photo_url',"TEXT DEFAULT ''")]:
  if col not in cols: c.execute(f'ALTER TABLE listings ADD COLUMN {col} {definition}')
 ucols={r[1] for r in c.execute('PRAGMA table_info(users)').fetchall()}
 if 'business_type' not in ucols: c.execute("ALTER TABLE users ADD COLUMN business_type TEXT DEFAULT ''")
 fcols={r[1] for r in c.execute('PRAGMA table_info(fpo_contributions)').fetchall()}
 if 'published' not in fcols: c.execute('ALTER TABLE fpo_contributions ADD COLUMN published INTEGER NOT NULL DEFAULT 0')
 c.execute("UPDATE market_prices SET arrival_date=substr(arrival_date,7,4)||'-'||substr(arrival_date,4,2)||'-'||substr(arrival_date,1,2) WHERE arrival_date GLOB '[0-9][0-9]/[0-9][0-9]/[0-9][0-9][0-9][0-9]'")
 c.commit(); c.close()
init()
def import_mandi_csv():
 """Import the supplied government CSV once; repeated starts do not duplicate rows."""
 if not os.path.isfile(MANDI_CSV):
  app.logger.warning('Mandi CSV not found at %s; market-price database was not populated.', MANDI_CSV)
  return 0
 inserted=0
 with open(MANDI_CSV, 'r', encoding='utf-8-sig', newline='') as f:
  reader=csv.DictReader(f)
  required={'State','District','Market','Commodity','Variety','Grade','Arrival_Date','Min_x0020_Price','Max_x0020_Price','Modal_x0020_Price'}
  if not required.issubset(set(reader.fieldnames or [])):
   app.logger.error('Mandi CSV is missing expected columns; import skipped.')
   return 0
  c=db()
  for row in reader:
   try:
    values=(row['State'].strip(),row['District'].strip(),row['Market'].strip(),row['Commodity'].strip(),row['Variety'].strip(),row['Grade'].strip(),(datetime.strptime(row['Arrival_Date'].strip(),'%d/%m/%Y').strftime('%Y-%m-%d') if '/' in row['Arrival_Date'] else row['Arrival_Date'].strip()),float(row['Min_x0020_Price']),float(row['Max_x0020_Price']),float(row['Modal_x0020_Price']))
    if not all(values[:7]) or min(values[7:]) < 0 or values[7] > values[8] or not values[7] <= values[9] <= values[8]:
     continue
    cur=c.execute("INSERT OR IGNORE INTO market_prices(state,district,market,commodity,variety,grade,arrival_date,min_price,max_price,modal_price) VALUES(?,?,?,?,?,?,?,?,?,?)",values)
    inserted += cur.rowcount
   except (ValueError, TypeError, KeyError):
    continue
  c.commit(); c.close()
 app.logger.info('Imported %s new mandi records from CSV.', inserted)
 return inserted
import_mandi_csv()
def seed():
 demo=[('Ravi Kumar','farmer.ravi@agrilink.demo','Farmer@123','farmer','9876501001','Kolar'),('Lakshmi FPO','fpo.lakshmi@agrilink.demo','Farmer@123','farmer','9876501002','Mysuru'),('Suresh Gowda','farmer.suresh@agrilink.demo','Farmer@123','farmer','9876501003','Hassan'),('FreshCart Wholesale','buyer.freshcart@agrilink.demo','Buyer@123','buyer','9876502001','Bengaluru'),('Metro Foods Procurement','buyer.metro@agrilink.demo','Buyer@123','buyer','9876502002','Bengaluru')]
 for n,e,p,r,ph,loc in demo:
  if not q('SELECT id FROM users WHERE email=?',(e,),True): q('INSERT INTO users(name,email,password,role,phone,location,status) VALUES(?,?,?,?,?,?,?)',(n,e,generate_password_hash(p),r,ph,loc,'active'))
 if not q("SELECT id FROM users WHERE role='admin'",one=True): q('INSERT INTO users(name,email,password,role,status) VALUES(?,?,?,?,?)',('Administrator','admin@agrilink.local',generate_password_hash('Admin@12345'),'admin','active'))
 if not q('SELECT id FROM listings',one=True):
  for email,crop,qty,quality,loc,price,desc in [('farmer.ravi@agrilink.demo','Tomato',85,'Grade A','Kolar APMC',1850,'Freshly harvested; ventilated crates.'),('farmer.ravi@agrilink.demo','Onion',120,'Grade A','Kolar APMC',2450,'Uniform medium bulbs.'),('fpo.lakshmi@agrilink.demo','Ragi',60,'FAQ','Mysuru',3650,'Cleaned and sun-dried FPO lot.'),('fpo.lakshmi@agrilink.demo','Paddy',150,'Grade A','Mysuru',2280,'Moisture checked bulk lot.'),('farmer.suresh@agrilink.demo','Potato',95,'Grade A','Hassan',1720,'Sorted table potatoes.')]:
   u=q('SELECT id FROM users WHERE email=?',(email,),True); q('INSERT INTO listings(farmer_id,crop,quantity,quality,location,price,description) VALUES(?,?,?,?,?,?,?)',(u['id'],crop,qty,quality,loc,price,desc))
 if not q('SELECT id FROM buyer_requirements',one=True):
  u=q('SELECT id FROM users WHERE email=?',('buyer.freshcart@agrilink.demo',),True); q('INSERT INTO buyer_requirements(buyer_id,crop,quantity,quality,location,target_price,notes) VALUES(?,?,?,?,?,?,?)',(u['id'],'Tomato',40,'Grade A','Bengaluru',2100,'Weekly wholesale procurement'))
seed()

def current(): return q('SELECT * FROM users WHERE id=?',(session.get('uid'),),True) if session.get('uid') else None
def login_required(*roles):
 def deco(fn):
  @wraps(fn)
  def wrap(*a,**kw):
   u=current()
   if not u: return redirect(url_for('login'))
   if u['status']!='active': session.clear(); flash('Your account is awaiting admin approval or is disabled.'); return redirect(url_for('login'))
   if u['role'] not in roles: return 'Access denied',403
   return fn(*a,**kw)
  return wrap
 return deco

def img(crop): return CROPS.get(crop,('🌱','https://images.unsplash.com/photo-1500382017468-9049fed747ef?w=900','Farm produce'))
def display_date(value):
 try: return datetime.strptime(value,'%Y-%m-%d').strftime('%d/%m/%Y')
 except (ValueError,TypeError): return value
@app.context_processor
def ctx():
 u=current(); nav=[]
 if u:
  nav=[('Dashboard · ಮುಖಪುಟ','/dashboard'),('Market intelligence · ಮಾರುಕಟ್ಟೆ ಮಾಹಿತಿ','/markets'),('Marketplace · ಬೆಳೆ ಮಾರಾಟ','/listings')]
  if u['role']=='farmer': nav += [('Smart recommendation','/recommendations'),('Price alerts · ಬೆಲೆ ಸೂಚನೆ','/price-alerts'),('Sales history · ಮಾರಾಟದ ಇತಿಹಾಸ','/sales-history'),('Transport estimator · ಸಾಗಣೆ ವೆಚ್ಚ','/transport-estimator'),('Buyer matches','/matches'),('FPO collective selling','/fpo'),('Net return','/net-return'),('Buyer needs','/requirements')]
  if u['role']=='buyer': nav += [('Post requirement','/requirements'),('Verification','/buyer-verification')]
  nav += [('Offers & tracking','/offers')]
  if u['role']=='admin': nav=[('Dashboard','/admin'),('Market intelligence','/markets'),('Marketplace','/listings'),('Buyer needs','/requirements'),('Offers','/offers')]
  if u['role']!='admin': nav += [('Help / report','/report')]
 sidebar_groups=[]
 if u and u['role']=='farmer':
  sidebar_groups=[
   {'title':'Market','icon':'📊','links':[('Market intelligence','/markets'),('Smart recommendation','/recommendations'),('Net return calculator','/net-return'),('Price alerts','/price-alerts')]},
   {'title':'Sell produce','icon':'🌾','links':[('Marketplace','/listings'),('Buyer matches','/matches'),('FPO collective selling','/fpo')]},
   {'title':'Transactions','icon':'🧾','links':[('Offers & tracking','/offers'),('Sales history','/sales-history')]},
   {'title':'Other services','icon':'🛠️','links':[('Transport estimator','/transport-estimator'),('Buyer needs','/requirements'),('Help / report','/report')]}
  ]
 elif u and u['role']=='buyer':
  sidebar_groups=[
   {'title':'Marketplace','icon':'🛒','links':[('Browse produce','/listings'),('Buyer needs','/requirements')]},
   {'title':'Purchasing','icon':'🤝','links':[('Offers & tracking','/offers'),('Buyer verification','/buyer-verification')]},
   {'title':'Support','icon':'🛠️','links':[('Help / report','/report')]}
  ]
 elif u and u['role']=='admin':
  sidebar_groups=[
   {'title':'Management','icon':'⚙️','links':[('Market intelligence','/markets'),('Marketplace','/listings'),('Buyer needs','/requirements'),('Offers','/offers')]}
  ]
 return {'user':u,'nav':nav,'sidebar_groups':sidebar_groups,'crops':CROPS,'cropimg':img,'display_date':display_date}

BASE=r'''<!doctype html><html lang="en"><head><link rel="icon" type="image/png" href="/brand-logo.png?v=3"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#174b35"><title>{{title}} | AgriLink</title><style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@500;600;700;800&display=swap');:root{--forest:#174b35;--green:#2e8054;--lime:#e0f0bd;--ink:#203128;--muted:#6f7e73;--line:#e4ebe3;--paper:#f5f8f2;--white:#fff;--shadow:0 10px 30px #173d2510}*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:15px 'DM Sans',sans-serif;line-height:1.55}header{position:sticky;top:0;z-index:30;background:var(--forest);color:white;padding:16px max(4%,calc((100% - 1220px)/2));padding-left:76px;display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap}header>div:last-child{flex:0 0 auto;white-space:nowrap}.brand{font:800 25px Manrope,sans-serif;letter-spacing:-1px;flex:0 1 auto;min-width:max-content;white-space:nowrap;position:relative;z-index:1;display:flex;align-items:center;gap:10px}.brand-logo{width:42px;height:42px;object-fit:contain;padding:4px;border-radius:13px;background:linear-gradient(145deg,#f5f9e6,#cde6a0);flex:0 0 auto}.brand small{display:block;font:500 10px 'DM Sans';letter-spacing:1.5px;text-transform:uppercase;color:#d5e6d8}.header-menu-toggle{position:absolute;top:50%;left:16px;transform:translateY(-50%);z-index:32;display:inline-flex;align-items:center;justify-content:center;background:#e0f0bd;color:#174b35;border:0;border-radius:10px;padding:9px 12px;font-size:20px;line-height:1;min-width:44px;min-height:44px;box-shadow:0 2px 8px #092b1b22}.header-menu-toggle:focus-visible{outline:3px solid #fff;outline-offset:3px}.app-layout{display:flex;align-items:stretch;min-height:calc(100vh - 82px)}.sidebar{width:258px;flex:0 0 258px;background:#fff;border-right:1px solid var(--line);padding:18px 13px;position:sticky;top:0;height:calc(100vh - 0px);overflow-y:auto;transition:width .2s,flex-basis .2s}.sidebar-label{font-size:10px;letter-spacing:1.3px;text-transform:uppercase;color:#8a988e;font-weight:800;padding:0 12px 10px}.sidebar a{display:flex;align-items:center;gap:10px;color:#52685a;text-decoration:none;font-size:13px;font-weight:700;padding:10px 12px;border-radius:10px;margin:2px 0}.sidebar a:hover,.sidebar a.active{background:#edf5eb;color:var(--forest)}.sidebar a.active{box-shadow:inset 3px 0 #2e8054}.sidebar details{margin:5px 0}.sidebar summary{list-style:none;cursor:pointer;display:flex;align-items:center;gap:9px;padding:11px 12px;border-radius:10px;color:#385443;font-size:13px;font-weight:800}.sidebar summary::-webkit-details-marker{display:none}.sidebar summary:after{content:'⌄';margin-left:auto;color:#829187}.sidebar details[open]>summary:after{content:'⌃'}.sidebar summary:hover{background:#f4f8f2}.sidebar .sub-links{padding-left:13px}.sidebar .sub-links a{font-size:12px;font-weight:600;padding:8px 10px}.app-layout.sidebar-collapsed .sidebar{width:76px;flex-basis:76px;padding-left:9px;padding-right:9px}.app-layout.sidebar-collapsed .sidebar-label,.app-layout.sidebar-collapsed .sidebar summary,.app-layout.sidebar-collapsed .sidebar>a{font-size:0;justify-content:center;padding-left:8px;padding-right:8px}.app-layout.sidebar-collapsed .sidebar summary>span:first-child,.app-layout.sidebar-collapsed .sidebar>a span{font-size:19px}.app-layout.sidebar-collapsed .sidebar summary:after{display:none}.app-layout.sidebar-collapsed .sidebar details{position:relative}.app-layout.sidebar-collapsed .sidebar summary{font-size:0;justify-content:center;padding:11px 8px}.app-layout.sidebar-collapsed .sidebar summary>span:first-child{font-size:19px}.app-layout.sidebar-collapsed .sidebar .sub-links{display:none;position:absolute;left:58px;top:0;min-width:210px;padding:8px;background:#fff;border:1px solid var(--line);border-radius:12px;box-shadow:0 10px 28px #173d2522;z-index:40}.app-layout.sidebar-collapsed .sidebar details:hover .sub-links,.app-layout.sidebar-collapsed .sidebar details:focus-within .sub-links,.app-layout.sidebar-collapsed .sidebar details[open] .sub-links{display:block}.app-layout.sidebar-collapsed .sidebar summary{cursor:pointer}.main-area{min-width:0;flex:1}.main-area main{max-width:1220px;margin:28px auto;padding:0 24px;min-height:70vh}main{max-width:1220px;margin:28px auto;padding:0 20px;min-height:70vh}h1,h2,h3{font-family:Manrope,sans-serif;letter-spacing:-.5px;color:var(--forest)}h1{font-size:clamp(25px,4vw,36px);margin:0 0 5px}h2{font-size:19px;margin:0 0 12px}.sub{color:var(--muted);margin:0 0 22px;font-size:14px}.panel,.card{background:white;border:1px solid var(--line);border-radius:18px;padding:21px;box-shadow:var(--shadow);margin-bottom:17px}.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(165px,1fr));gap:14px;margin:20px 0}.metric{font:800 28px Manrope;color:var(--green);margin-top:5px}.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}.formgrid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 14px}.full{grid-column:1/-1}label{display:block;font-size:12px;font-weight:800;color:#506458;margin-top:8px}input,select,textarea{width:100%;padding:12px;border:1px solid #d8e3d9;border-radius:10px;background:#fff;font:inherit;margin:5px 0 12px;color:var(--ink)}input:focus,select:focus,textarea:focus{outline:3px solid #e1f0e4;border-color:#6aa67c}button,.btn{display:inline-flex;align-items:center;justify-content:center;border:0;border-radius:10px;background:var(--green);color:white;padding:11px 16px;font-weight:800;font-size:13px;text-decoration:none;cursor:pointer}button:hover,.btn:hover{background:var(--forest)}.alt{background:var(--lime)!important;color:var(--forest)!important}.danger{background:#a8443b!important}.muted{color:var(--muted);font-size:13px}.flash{padding:12px 15px;background:#fff4d9;border:1px solid #f0dfb5;border-radius:11px;margin:12px 0}.badge{display:inline-block;background:#eaf4e9;color:#276143;padding:5px 9px;border-radius:20px;font-size:11px;font-weight:800}.badge.warn{background:#fff1d5;color:#805a15}.tablewrap{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:13px;min-width:650px}th,td{text-align:left;padding:12px 10px;border-bottom:1px solid var(--line);vertical-align:middle}th{font-size:11px;text-transform:uppercase;letter-spacing:.6px;color:#718077;background:#fafcf9}.cropgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:14px}.cropcard{overflow:hidden;border:1px solid var(--line);border-radius:15px;background:white}.cropcard img{width:100%;height:125px;object-fit:cover;display:block}.cropbody{padding:13px}.cropbody h3{margin:0 0 5px;font-size:16px}.hero{background:linear-gradient(110deg,#174b35eF,#286b49dd),url('https://images.unsplash.com/photo-1500382017468-9049fed747ef?w=1600') center/cover;border-radius:20px;color:white;padding:28px;margin-bottom:20px}.hero h1{color:white}.hero p{max-width:670px;color:#e1eee3}.hero .btn{background:#e0f0bd;color:#174b35}.step{display:flex;gap:12px;align-items:flex-start;padding:10px 0}.step b{background:#eaf4e9;color:#276143;border-radius:50%;min-width:28px;height:28px;display:grid;place-items:center}.timeline{display:flex;gap:8px;flex-wrap:wrap}.timeline span{background:#eef4ec;border-radius:9px;padding:7px 10px;font-size:12px;font-weight:700}footer{text-align:center;color:#7b887f;padding:24px;border-top:1px solid var(--line);font-size:12px;margin-top:35px}.tools{display:flex;gap:7px;flex-wrap:wrap;justify-content:flex-end;margin-bottom:12px}.empty{padding:26px;text-align:center;background:#fafcf9;border-radius:12px;color:var(--muted)}.price{font:800 22px Manrope;color:var(--green)}@media(max-width:820px){header{gap:10px;padding:13px 12px 13px 70px;align-items:flex-start}.brand{font-size:22px;max-width:100%;min-width:max-content}.brand small{font-size:8px;letter-spacing:.8px}header>div:last-child{white-space:normal;font-size:12px}.app-layout{display:block}.sidebar{position:fixed;z-index:20;left:0;top:0;bottom:0;height:100dvh;width:min(82vw,290px);transform:translateX(-105%);transition:transform .22s ease;box-shadow:12px 0 35px #102b1b22}.app-layout.sidebar-open .sidebar{transform:translateX(0)}.sidebar-backdrop{display:none;position:fixed;inset:0;background:#102b1b66;z-index:19}.app-layout.sidebar-open .sidebar-backdrop{display:block}.main-area main{padding:0 13px;margin:19px auto}.grid,.formgrid{grid-template-columns:1fr}.full{grid-column:auto}.panel{padding:16px}.hero{padding:21px}}

.eyebrow{display:inline-block;color:var(--green);font-size:10px;font-weight:800;letter-spacing:1.5px;margin-bottom:7px}.market-heading{display:flex;justify-content:space-between;align-items:flex-end;gap:18px;flex-wrap:wrap;margin-bottom:18px}.kn-title{font-size:.72em;color:var(--muted);font-weight:600}.source-pill{display:inline-flex;align-items:center;gap:8px;background:#eaf4e9;color:#276143;border:1px solid #d8e9d7;padding:9px 12px;border-radius:30px;font-size:12px;font-weight:800}.source-dot{width:8px;height:8px;border-radius:50%;background:#d49b30}.market-metrics{grid-template-columns:repeat(4,minmax(0,1fr));margin:14px 0}.metric-card{margin:0;padding:16px}.metric-card .metric{font-size:25px}.metric-date{font-size:19px!important}.metric-note{font-size:11px;color:var(--muted);margin-top:3px}.section-heading{display:flex;justify-content:space-between;align-items:flex-start;gap:12px;flex-wrap:wrap}.section-heading h2{margin-bottom:3px}.reset-link{font-size:12px;color:var(--green);font-weight:800;text-decoration:none;padding:8px}.market-filter-panel{padding:20px}.market-filters{grid-template-columns:repeat(4,minmax(0,1fr));align-items:end}.market-filters label{margin-top:0}.filter-actions{display:flex;gap:8px;align-items:center;flex-wrap:wrap;padding-bottom:12px}.filter-actions button{white-space:nowrap}.market-table-wrap{margin-top:12px}.market-table{min-width:900px}.market-table th{white-space:nowrap}.market-table td{font-size:12px}.modal-price{color:var(--green);font-size:13px}.table-sub{display:block;font-size:11px}.pagination{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;padding:16px 0}.pagination>div{display:flex;gap:8px}.data-disclaimer{margin-top:14px;padding:14px 16px;border-radius:12px;background:#f5f8f2;border:1px solid var(--line);font-size:12px;color:var(--muted)}.data-disclaimer strong{color:var(--forest)}.data-disclaimer p{margin:5px 0 0}.empty p{margin:5px 0 14px}@media(max-width:900px){.market-metrics{grid-template-columns:repeat(2,minmax(0,1fr))}.market-filters{grid-template-columns:repeat(2,minmax(0,1fr))}}@media(max-width:560px){.market-metrics{grid-template-columns:repeat(2,minmax(0,1fr));gap:9px}.metric-card{padding:13px}.market-filters{grid-template-columns:1fr}.filter-actions{padding-bottom:0}.market-heading{align-items:flex-start}.source-pill{font-size:11px}}
</style></head><body><header>{% if user %}<button class="header-menu-toggle" type="button" aria-label="Open navigation menu" aria-controls="appSidebar" aria-expanded="false" onclick="toggleSidebar()">☰</button>{% endif %}<div class="brand"><img class="brand-logo" src="/brand-logo.png?v=3" alt="AgriLink logo"> AgriLink <small>ಕರ್ನಾಟಕ ರೈತರಿಗೆ ಮಾರುಕಟ್ಟೆ ಸಂಪರ್ಕ · Smart market linkage</small></div><div>{% if user %}<b>{{user.name}}</b> · {{user.role|title}} &nbsp; <a class="btn alt" href="/logout">Logout / ನಿರ್ಗಮಿಸಿ</a>{% else %}<a class="btn alt" href="/login">Login / ಲಾಗಿನ್</a>{% endif %}</div></header>{% if user %}<div class="app-layout" id="appLayout"><div class="sidebar-backdrop" onclick="toggleSidebar(false)"></div><aside class="sidebar" id="appSidebar" aria-label="Main navigation"><div class="sidebar-label">Navigation</div><a class="{{ 'active' if request.path=='/dashboard' or request.path=='/admin' else '' }}" href="{{ '/admin' if user.role=='admin' else '/dashboard' }}"><span translate="no">⌂</span>Dashboard</a>{% for group in sidebar_groups %}<details open><summary><span translate="no">{{group.icon}}</span><span class="nav-group-title">{{group.title}}</span></summary><div class="sub-links">{% for label,link in group.links %}<a class="{{ 'active' if request.path==link else '' }}" href="{{link}}">{{label}}</a>{% endfor %}</div></details>{% endfor %}</aside><div class="main-area">{% endif %}<main><div class="tools"><button class="alt" onclick="setLang('kn')">ಕನ್ನಡಕ್ಕೆ ಅನುವಾದಿಸಿ</button><button class="alt" onclick="setLang('en')">English</button>{% if user %}<button class="alt" onclick="readKannada()">🔊 ಕನ್ನಡದಲ್ಲಿ ಕೇಳಿ</button><button class="alt" onclick="stopVoice()">■ Stop</button>{% endif %}</div>{% for m in get_flashed_messages() %}<div class="flash">{{m}}</div>{% endfor %}{% block body %}{% endblock %}</main><footer>AgriLink · Karnataka-focused academic market-linkage platform · Verify market quotations before making a sale decision.</footer><script>const AGRILINK_KN={{ KANNADA_TRANSLATIONS|tojson }};
const AGRILINK_ORIGINALS=new WeakMap();
const AGRILINK_RENDERED=new WeakMap();
const AGRILINK_ATTR_ORIGINALS=new WeakMap();
function translateAgriText(value){let out=value;const keys=Object.keys(AGRILINK_KN).sort((a,b)=>b.length-a.length);for(const key of keys){if(!key)continue;const escaped=key.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');const wordKey=/^[A-Za-z][A-Za-z /&'’-]*[A-Za-z]$/.test(key);const pattern=wordKey?new RegExp('(?<![A-Za-z])'+escaped+'(?![A-Za-z])','g'):new RegExp(escaped,'g');out=out.replace(pattern,AGRILINK_KN[key]);}return out;}
function translateAgriNode(node,lang){if(!node||node.nodeType!==Node.TEXT_NODE)return;const parent=node.parentElement;if(!parent||parent.closest('script,style,textarea,[translate="no"]'))return;if(!node.nodeValue.trim())return;if(!AGRILINK_ORIGINALS.has(node))AGRILINK_ORIGINALS.set(node,node.nodeValue);else if(AGRILINK_RENDERED.has(node)&&node.nodeValue!==AGRILINK_RENDERED.get(node)){AGRILINK_ORIGINALS.set(node,node.nodeValue);}const original=AGRILINK_ORIGINALS.get(node);const rendered=lang==='kn'?translateAgriText(original):original;if(node.nodeValue!==rendered)node.nodeValue=rendered;AGRILINK_RENDERED.set(node,rendered);}
function translateAgriAttributes(el,lang){if(!el||el.nodeType!==Node.ELEMENT_NODE||el.closest('script,style,textarea,[translate="no"]'))return;const attrs=['placeholder','title','aria-label'];if(el.matches('input[type="button"],input[type="submit"],input[type="reset"]'))attrs.push('value');for(const attr of attrs){if(!el.hasAttribute(attr))continue;let saved=AGRILINK_ATTR_ORIGINALS.get(el);if(!saved){saved={};AGRILINK_ATTR_ORIGINALS.set(el,saved);}if(!(attr in saved))saved[attr]=el.getAttribute(attr)||'';else if(el.getAttribute(attr)!==(lang==='kn'?translateAgriText(saved[attr]):saved[attr])&&el.getAttribute(attr)!==saved[attr])saved[attr]=el.getAttribute(attr)||'';const original=saved[attr];const translated=lang==='kn'?translateAgriText(original):original;if(el.getAttribute(attr)!==translated)el.setAttribute(attr,translated);}}
function translateAgriTree(root,lang){if(!root)return;if(root.nodeType===Node.TEXT_NODE){translateAgriNode(root,lang);return;}if(root.nodeType===Node.ELEMENT_NODE)translateAgriAttributes(root,lang);const walker=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);let node;while(node=walker.nextNode())translateAgriNode(node,lang);if(root.querySelectorAll)root.querySelectorAll('*').forEach(el=>translateAgriAttributes(el,lang));}
function applyAgriLinkLanguage(lang){const kn=lang==='kn';document.documentElement.lang=kn?'kn':'en';translateAgriTree(document.body,lang);if(document.title){if(!document.documentElement.dataset.agrilinkTitle)document.documentElement.dataset.agrilinkTitle=document.title;document.title=kn?translateAgriText(document.documentElement.dataset.agrilinkTitle):document.documentElement.dataset.agrilinkTitle;}}
function setLang(l){localStorage.setItem('agrilink-language',l);applyAgriLinkLanguage(l);fetch('/set-language/'+encodeURIComponent(l),{credentials:'same-origin'}).catch(()=>{});}
document.addEventListener('DOMContentLoaded',()=>{applyAgriLinkLanguage(localStorage.getItem('agrilink-language')||'en');const observer=new MutationObserver(records=>{const lang=localStorage.getItem('agrilink-language')||'en';for(const record of records){if(record.type==='characterData')translateAgriNode(record.target,lang);if(record.type==='attributes')translateAgriAttributes(record.target,lang);for(const added of record.addedNodes)translateAgriTree(added,lang);}});observer.observe(document.body,{subtree:true,childList:true,characterData:true,attributes:true,attributeFilter:['placeholder','title','aria-label','value']});});
function readKannada(){if(!('speechSynthesis'in window)){alert('Speech playback is not supported in this browser.');return}speechSynthesis.cancel();let u=new SpeechSynthesisUtterance(document.querySelector('main').innerText);u.lang='kn-IN';let v=speechSynthesis.getVoices().find(x=>x.lang&&x.lang.toLowerCase().startsWith('kn'));if(v)u.voice=v;speechSynthesis.speak(u)}function stopVoice(){if('speechSynthesis'in window)speechSynthesis.cancel()}function voiceSearch(){let S=window.SpeechRecognition||window.webkitSpeechRecognition;if(!S){alert('Use Chrome or Edge and allow microphone access.');return}let r=new S();r.lang='kn-IN';r.onresult=e=>{let t=e.results[0][0].transcript;let c=document.querySelector('[name=crop]')||document.querySelector('[name=commodity]');if(c){if(/ಟೊಮೆಟೊ|ಟೊಮ್ಯಾಟೊ/.test(t))c.value='Tomato';else if(/ಈರುಳ್ಳಿ/.test(t))c.value='Onion';else if(/ರಾಗಿ/.test(t))c.value='Ragi';else if(/ಭತ್ತ|ಅಕ್ಕಿ/.test(t))c.value='Paddy';else if(/ಆಲೂಗಡ್ಡೆ/.test(t))c.value='Potato'}let d=document.querySelector('[name=district]');if(d){let m=t.match(/ಕೋಲಾರ|ಬೆಂಗಳೂರು|ರಾಮನಗರ|ಚಿಕ್ಕಬಳ್ಳಾಪುರ|ಹುಬ್ಬಳ್ಳಿ|ದಾವಣಗೆರೆ|ಮೈಸೂರು|ಹಾಸನ/);if(m)d.value=m[0]}};r.onerror=()=>alert('Could not recognise speech. Try again.');r.start()} </script><script>function toggleSidebar(force){let layout=document.getElementById('appLayout');if(!layout)return;let b=document.querySelector('.header-menu-toggle');if(window.matchMedia('(max-width: 820px)').matches){let open=typeof force==='boolean'?force:!layout.classList.contains('sidebar-open');layout.classList.toggle('sidebar-open',open);if(b)b.setAttribute('aria-expanded',String(open))}else{let collapsed=typeof force==='boolean'?!force:!layout.classList.contains('sidebar-collapsed');layout.classList.toggle('sidebar-collapsed',collapsed);if(b)b.setAttribute('aria-expanded',String(!collapsed))}}document.addEventListener('keydown',e=>{if(e.key==='Escape')toggleSidebar(false)});document.querySelectorAll('.sidebar a').forEach(a=>a.addEventListener('click',()=>toggleSidebar(false)));</script>{% if user %}</div></div>{% endif %}</body></html>'''
LOGIN=r'''{% extends 'base' %}{% block body %}<section class="panel" style="max-width:500px;margin:35px auto"><h1>Welcome back</h1><p class="sub">Sign in to your farmer, buyer or admin workspace.</p><form method="post"><label>Email address</label><input name="email" type="email" autocomplete="username" required><label>Password</label><input name="password" type="password" autocomplete="current-password" required><button style="width:100%">Login</button></form><p>New to AgriLink? <a href="/register">Create an account</a></p><p class="muted">New accounts are activated after administrator approval.</p></section>{% endblock %}'''
REGISTER=r'''{% extends 'base' %}{% block body %}<section class="panel" style="max-width:700px;margin:auto"><h1>Create your AgriLink account</h1><p class="sub">ರೈತರು / FPOಗಳು ಮತ್ತು ಖರೀದಿದಾರರು ಇಲ್ಲಿ ನೋಂದಾಯಿಸಬಹುದು. Admin approval is required before login.</p><form method="post" class="formgrid"><div><label>Name / FPO / Business name</label><input name="name" required></div><div><label>Email</label><input name="email" type="email" required></div><div><label>Password (minimum 8 characters)</label><input name="password" type="password" minlength="8" required></div><div><label>Account type</label><select name="role"><option value="farmer">Farmer / FPO – ರೈತರು</option><option value="buyer">Buyer – ಖರೀದಿದಾರರು</option></select></div><div><label>Mobile number</label><input name="phone" inputmode="tel"></div><div><label>District / Town</label><input name="location" placeholder="e.g. Kolar, Mysuru, Hassan"></div><div class="full"><button>Create account</button></div></form></section>{% endblock %}'''
DASH=r'''{% extends 'base' %}{% block body %}<section class="hero"><h1>{{heading}}</h1><p>{{intro}}</p><a class="btn" href="{{primary_url}}">{{primary}}</a></section><div class="cards">{% for k,v in metrics %}<div class="card"><div class="muted">{{k}}</div><div class="metric">{{v}}</div></div>{% endfor %}</div><div class="grid"><section class="panel"><h2>{{left_title}}</h2>{{left|safe}}</section><section class="panel"><h2>{{right_title}}</h2>{{right|safe}}</section></div>{% if user.role=='farmer' %}<section class="panel"><h2>ಬೆಳೆಗಳನ್ನು ಗುರುತಿಸಿ · Crop guide</h2><p class="muted">Choose a crop to explore its market quotations and available buyer demand.</p><div class="cropgrid">{% for crop,(emoji,url,desc) in crops.items() %}<a class="cropcard" href="/markets?commodity={{crop}}" style="text-decoration:none;color:inherit"><img src="{{url}}" alt="{{crop}} crop" loading="lazy"><div class="cropbody"><h3>{{emoji}} {{crop}}</h3><span class="muted">{{desc}}</span></div></a>{% endfor %}</div></section>{% endif %}{% endblock %}'''
MARKETS=r'''{% extends 'base' %}{% block body %}
<div class="market-heading"><div><span class="eyebrow">KARNATAKA · AGRICULTURAL MARKETS</span><h1>Market intelligence <span class="kn-title">ಮಾರುಕಟ್ಟೆ ಮಾಹಿತಿ</span></h1><p class="sub">Explore government-reported mandi prices and compare markets before deciding where to sell.</p></div><div class="source-pill"><span class="source-dot"></span> Government dataset · data.gov.in / AGMARKNET</div></div>
<div class="cards market-metrics"><div class="card metric-card"><div class="muted">Price records</div><div class="metric">{{stats.records}}</div><div class="metric-note">Available in this dataset</div></div><div class="card metric-card"><div class="muted">Districts covered</div><div class="metric">{{stats.districts}}</div><div class="metric-note">Across Karnataka</div></div><div class="card metric-card"><div class="muted">Markets covered</div><div class="metric">{{stats.markets}}</div><div class="metric-note">APMC / market entries</div></div><div class="card metric-card"><div class="muted">Latest observation</div><div class="metric metric-date">{{display_date(stats.latest)}}</div><div class="metric-note">Date in source records</div></div></div>
<section class="panel market-filter-panel"><div class="section-heading"><div><h2>Find market prices</h2><p class="muted">Filter by crop, district and market.</p></div><a class="reset-link" href="/markets">Reset filters ↺</a></div><form method="get" class="formgrid market-filters"><div><label for="commodity">Crop / commodity</label><select id="commodity" name="commodity"><option value="">All commodities</option>{% for c in commodities %}<option value="{{c}}" {% if commodity==c %}selected{% endif %}>{{c}}</option>{% endfor %}</select></div><div><label for="district">District</label><select id="district" name="district"><option value="">All districts</option>{% for d in districts %}<option value="{{d}}" {% if district==d %}selected{% endif %}>{{d}}</option>{% endfor %}</select></div><div><label for="market">Market</label><select id="market" name="market"><option value="">All markets</option>{% for m in markets %}<option value="{{m}}" {% if market==m %}selected{% endif %}>{{m}}</option>{% endfor %}</select></div><div class="filter-actions"><button type="submit">Apply filters</button><button type="button" class="alt" onclick="voiceSearch()">🎙 ಕನ್ನಡದಲ್ಲಿ ಹುಡುಕಿ</button></div></form></section>
<section class="panel"><div class="section-heading results-heading"><div><h2>Market price results</h2><p class="muted">{{total}} matching records · Prices shown in ₹ per quintal.</p></div><span class="badge">{{source_label}}</span></div>
{% if rows %}<div class="tablewrap market-table-wrap"><table class="market-table"><thead><tr><th>Commodity</th><th>Market</th><th>District</th><th>Min price</th><th>Max price</th><th>Modal price</th><th>Variety / grade</th><th>Arrival date</th></tr></thead><tbody>{% for r in rows %}<tr><td><strong>{{r.commodity}}</strong></td><td>{{r.market}}</td><td>{{r.district}}</td><td>₹{{'{:,.0f}'.format(r.min_price)}}</td><td>₹{{'{:,.0f}'.format(r.max_price)}}</td><td><strong class="modal-price">₹{{'{:,.0f}'.format(r.modal_price)}}</strong></td><td>{{r.variety}}{% if r.grade %}<span class="muted table-sub"> · {{r.grade}}</span>{% endif %}</td><td>{{display_date(r.arrival_date)}}</td></tr>{% endfor %}</tbody></table></div>
<div class="pagination"><span class="muted">Showing {{start}}–{{end}} of {{total}}</span><div>{% if page>1 %}<a class="btn alt" href="{{url_for('markets',commodity=commodity,district=district,market=market,page=page-1)}}">← Previous</a>{% endif %}{% if page<pages %}<a class="btn" href="{{url_for('markets',commodity=commodity,district=district,market=market,page=page+1)}}">Next →</a>{% endif %}</div></div>
{% else %}<div class="empty"><strong>No matching market records</strong><p>Try clearing one or more filters.</p><a class="btn alt" href="/markets">Clear filters</a></div>{% endif %}
<div class="data-disclaimer"><strong>Data transparency</strong><p>{{freshness_message}}</p><p>Source: data.gov.in / AGMARKNET. These are reported market observations, not second-by-second live quotes. Confirm crop grade, unit, fees and current rates with the relevant market before trading.</p></div></section>
{% endblock %}'''
LISTINGS=r'''{% extends 'base' %}{% block body %}<h1>Produce marketplace · ಬೆಳೆ ಮಾರಾಟ</h1><p class="sub">Farmers publish available produce. Buyers browse lots and send an offer. Quantity is in quintals; price is ₹/quintal.</p>{% if user.role=='farmer' %}<section class="panel"><h2>➕ Add your produce</h2><form method="post" class="formgrid"><div><label>Crop</label><select name="crop">{% for c in crops %}<option>{{c}}</option>{% endfor %}</select></div><div><label>Available quantity (quintals)</label><input name="quantity" type="number" min="0.1" step="0.1" required></div><div><label>Quality / Grade</label><select name="quality"><option>Grade A</option><option>Grade B</option><option>FAQ</option><option>Organic (self-declared)</option><option>Other</option></select></div><div><label>Village / APMC / District</label><input name="location" value="{{user.location}}" required></div><div><label>Expected price ₹/quintal</label><input name="price" type="number" min="1" step="1" required></div><div><label>Variety (optional)</label><input name="variety" placeholder="e.g. Hybrid / local variety"></div><div><label>Harvest date</label><input name="harvest_date" type="date"></div><div><label>Expected delivery date</label><input name="delivery_date" type="date"></div><div><label>Packaging</label><input name="packaging" placeholder="Crates / bags / loose"></div><div class="full"><label>Produce photo URL (optional)</label><input name="photo_url" type="url" placeholder="https://... (public image link)"></div><div class="full"><label>Harvest / availability details</label><input name="description" placeholder="Harvest date, packing, quality notes"></div><div class="full"><button>Publish produce lot</button></div></form></section>{% endif %}<section class="panel"><h2>{% if user.role=='farmer' %}My produce lots{% else %}Available produce lots{% endif %}</h2><div class="cropgrid">{% for l in rows %}<article class="cropcard"><img src="{{l.photo_url or cropimg(l.crop)[1]}}" alt="{{l.crop}}" loading="lazy"><div class="cropbody"><h3>{{cropimg(l.crop)[0]}} {{l.crop}}</h3><p><b>{% if user.role=='buyer' %}{{l.available_quantity}}{% else %}{{l.quantity}}{% endif %} quintals</b> · {{l.quality or 'Grade not specified'}}</p><div class="price">₹{{l.price}} <small style="font-size:11px">/ quintal</small></div><p class="muted">📍 {{l.location}} · {{l.farmer}}{% if l.verified_buyer %} · <span class="badge">Verified buyer</span>{% endif %}</p><p class="muted">{{l.description}}</p><p class="muted">Variety: {{l.variety or 'Not specified'}} · Harvest: {{l.harvest_date or 'Not specified'}} · Delivery: {{l.delivery_date or 'To be agreed'}} · Packaging: {{l.packaging or 'Not specified'}}</p>{% if user.role=='buyer' %}<a class="btn" href="/offer/{{l.id}}">Make an offer</a>{% elif user.role=='farmer' %}<span class="badge">{{l.status}}</span> {% if l.status=='active' %}<form method="post" action="/listing/{{l.id}}/close" style="display:inline"><button class="danger">Close listing</button></form>{% endif %}{% endif %}</div></article>{% else %}<div class="empty">No active produce lots available.</div>{% endfor %}</div></section>{% endblock %}'''
OFFER=r'''{% extends 'base' %}{% block body %}<section class="panel" style="max-width:650px;margin:auto"><h1>Send purchase offer</h1><p class="sub">{{listing.crop}} · {{listing.available_quantity}} q available · {{listing.location}} · asking ₹{{listing.price}}/q</p><form method="post"><label>Quantity you want (quintals)</label><input name="quantity" type="number" min="0.1" max="{{listing.available_quantity}}" step="0.1" required><label>Your offer price ₹/quintal</label><input name="price" type="number" min="1" required><label>Message / pickup details</label><textarea name="message" rows="3" placeholder="Share quality requirements or pickup plan"></textarea><button>Send offer to farmer</button></form></section>{% endblock %}'''
REQUIREMENTS=r'''{% extends 'base' %}{% block body %}<h1>Buyer requirements · ಖರೀದಿದಾರರ ಬೇಡಿಕೆ</h1><p class="sub">Buyers post what they need. Farmers can compare these requirements with their available produce.</p>{% if user.role=='buyer' %}<section class="panel"><h2>Post a buying requirement</h2><form method="post" class="formgrid"><div><label>Crop</label><select name="crop">{% for c in crops %}<option>{{c}}</option>{% endfor %}</select></div><div><label>Required quantity (quintals)</label><input name="quantity" type="number" min="0.1" step="0.1" required></div><div><label>Required quality</label><input name="quality" placeholder="Grade A / FAQ"></div><div><label>Delivery / pickup district</label><input name="location" value="{{user.location}}" required></div><div><label>Target price ₹/quintal (optional)</label><input name="target_price" type="number" min="0" step="1" value="0"></div><div><label>Other requirements</label><input name="notes" placeholder="Packaging, delivery window etc."></div><div class="full"><button>Publish requirement</button></div></form></section>{% endif %}<section class="panel"><h2>{% if user.role=='buyer' %}My buying requirements{% else %}Buyer demand board{% endif %}</h2>{% for r in rows %}<div class="card" style="margin-bottom:12px"><h3>{{cropimg(r.crop)[0]}} {{r.crop}} · {{r.quantity}} quintals</h3><p>Quality: {{r.quality or 'Flexible'}} · Location: {{r.location}} · Target: {% if r.target_price %}₹{{r.target_price}}/q{% else %}Open to offers{% endif %}</p><p class="muted">Buyer: {{r.buyer}} · <span class="badge {{'warn' if r.buyer_verification!='verified' else ''}}">{{r.buyer_verification or 'unverified'}}</span> · {{r.notes}}</p>{% if user.role=='farmer' %}{% set matched=matches.get(r.crop,False) %}<span class="badge">{{'Matches your listed crop' if matched else 'Potential market demand'}}</span>{% endif %}</div>{% else %}<div class="empty">No active buyer requirements yet.</div>{% endfor %}</section>{% endblock %}'''
OFFERS=r'''{% extends 'base' %}{% block body %}<h1>Offers & transaction tracking</h1><p class="sub">Accept or reject offers, then coordinate pickup and payment directly. AgriLink does not process payments or arrange transport.</p>{% for o in rows %}<section class="panel"><div class="grid"><div><h2>{{cropimg(o.crop)[0]}} {{o.crop}}</h2><p>{{o.quantity}} q at <b>₹{{o.price}}/q</b></p><p class="muted">Farmer: {{o.farmer}} · Buyer: {{o.buyer}} · Buyer verification: {{o.buyer_verification}}</p><span class="badge {{'warn' if o.status=='pending' else ''}}">Offer: {{o.status}}</span></div><div><h2>Transaction progress</h2><div class="timeline"><span>1 · Offer</span><span>2 · Accepted</span><span>3 · Pickup scheduled</span><span>4 · Dispatched</span><span>5 · Delivered</span><span>6 · Completed</span></div><p class="muted">Current stage: {{o.transaction_status}}</p></div></div>{% if user.role=='farmer' and o.farmer_id==user.id and o.status=='pending' %}<form method="post" action="/offer-action/{{o.id}}/accepted" style="display:inline"><button>Accept offer</button></form> <form method="post" action="/offer-action/{{o.id}}/rejected" style="display:inline"><button class="danger">Reject</button></form>{% endif %}{% if o.status=='accepted' and user.role in ('farmer','buyer') %}<hr><h3>Contact details unlocked after acceptance</h3>{% if user.role=='farmer' %}<p>Buyer: {{o.buyer}} · {{o.buyer_phone}} · {{o.buyer_location}}</p>{% if o.buyer_phone %}<a class="btn" href="https://wa.me/91{{o.buyer_phone[-10:]}}" target="_blank" rel="noopener">WhatsApp buyer</a>{% endif %}{% else %}<p>Farmer: {{o.farmer}} · {{o.farmer_phone}} · {{o.farmer_location}}</p>{% if o.farmer_phone %}<a class="btn" href="https://wa.me/91{{o.farmer_phone[-10:]}}" target="_blank" rel="noopener">WhatsApp farmer</a>{% endif %}{% endif %}<p class="muted">Confirm final quantity, quality, pickup, delivery and payment terms directly with the other party.</p>{% if o.transaction_status!='completed' %}<form method="post" action="/transaction/{{o.id}}/pickup_scheduled" style="display:inline"><button class="alt">Pickup scheduled</button></form> <form method="post" action="/transaction/{{o.id}}/dispatched" style="display:inline"><button class="alt">Dispatched</button></form> <form method="post" action="/transaction/{{o.id}}/delivered" style="display:inline"><button class="alt">Delivered</button></form> <form method="post" action="/transaction/{{o.id}}/completed" style="display:inline"><button>Mark completed</button></form>{% endif %}{% endif %}</section>{% else %}<div class="empty">No offers yet. Buyers can send offers from the marketplace.</div>{% endfor %}{% endblock %}'''
CALC=r'''{% extends 'base' %}{% block body %}<section class="panel" style="max-width:760px;margin:auto"><h1>Net return calculator · ನಿವ್ವಳ ಆದಾಯ</h1><p class="sub">Estimate what may remain after costs. This is a planning estimate, not a guaranteed earning.</p><form method="post" class="formgrid"><div><label>Crop quantity (quintals)</label><input name="quantity" type="number" min="0.1" step="0.1" required></div><div><label>Expected selling price ₹/quintal</label><input name="price" type="number" min="0" required></div><div><label>Transport cost ₹</label><input name="transport" type="number" min="0" value="0"></div><div><label>Storage / handling ₹</label><input name="handling" type="number" min="0" value="0"></div><div><label>Other costs ₹</label><input name="other" type="number" min="0" value="0"></div><div><label>Expected loss / wastage % (optional)</label><input name="loss" type="number" min="0" max="100" step="0.1" value="0"></div><div class="full"><button>Calculate estimated net return</button></div></form>{% if result %}<div class="cards"><div class="card"><div class="muted">Gross sale value after expected loss</div><div class="metric">₹{{'%.2f'|format(result.gross)}}</div></div><div class="card"><div class="muted">Total expenses</div><div class="metric">₹{{'%.2f'|format(result.costs)}}</div></div><div class="card"><div class="muted">Estimated net return</div><div class="metric">₹{{'%.2f'|format(result.net)}}</div></div></div><p class="muted">Calculation: quantity × (1 − loss%) × price − transport − storage/handling − other costs.</p>{% endif %}</section>{% endblock %}'''
ADMIN=r'''{% extends 'base' %}{% block body %}<h1>Admin control centre</h1><p class="sub">Review registrations, monitor marketplace activity and resolve user reports.</p><div class="cards">{% for k,v in metrics %}<div class="card"><div class="muted">{{k}}</div><div class="metric">{{v}}</div></div>{% endfor %}</div><section class="panel"><h2>Account approvals</h2><div class="tablewrap"><table><tr><th>Name</th><th>Email</th><th>Role</th><th>Phone</th><th>District</th><th>Status</th><th>Action</th></tr>{% for u in users %}<tr><td>{{u.name}}</td><td>{{u.email}}</td><td>{{u.role}}</td><td>{{u.phone}}</td><td>{{u.location}}</td><td>{{u.status}}</td><td>{% if u.role!='admin' %}<form method="post" action="/admin/user/{{u.id}}"><select name="status"><option value="active" {% if u.status=='active' %}selected{% endif %}>Approve / Enable</option><option value="pending" {% if u.status=='pending' %}selected{% endif %}>Pending</option><option value="disabled" {% if u.status=='disabled' %}selected{% endif %}>Disable</option></select><button>Save</button></form>{% endif %}</td></tr>{% endfor %}</table></div></section><section class="panel"><h2>Market data refresh</h2><p class="muted">Fetch latest published Karnataka mandi records from data.gov.in. Configure DATA_GOV_API_KEY in the deployment environment. This is not second-by-second live pricing.</p><form method="post" action="/admin/refresh-market-data"><button>Refresh mandi data</button></form></section><section class="panel"><h2>Buyer verification requests</h2>{% for v in verifications %}<div class="card"><b>{{v.name}}</b> · {{v.email}} · <span class="badge {{'warn' if v.status!='verified' else ''}}">{{v.status}}</span><p class="muted">{{v.note}}</p><form method="post" action="/admin/buyer-verification/{{v.user_id}}"><select name="status"><option value="pending">Pending</option><option value="verified">Verified</option><option value="rejected">Rejected</option></select><button>Update</button></form></div>{% else %}<p class="muted">No buyer verification requests.</p>{% endfor %}</section><section class="panel"><h2>Open complaints</h2>{% for c in complaints %}<div class="card"><b>{{c.subject}}</b><p>{{c.message}}</p><p class="muted">{{c.name}} · {{c.email}}</p><form method="post" action="/admin/complaint/{{c.id}}"><button>Mark resolved</button></form></div>{% else %}<div class="empty">No open complaints.</div>{% endfor %}</section>{% endblock %}'''
REPORT=r'''{% extends 'base' %}{% block body %}<section class="panel" style="max-width:650px;margin:auto"><h1>Help & report a problem</h1><p class="sub">Tell the AgriLink administrator what went wrong or what should improve.</p><form method="post"><label>Issue category / subject</label><select name="subject"><option>Login or account issue</option><option>Market price issue</option><option>Listing or offer issue</option><option>Kannada / voice feature</option><option>Other feedback</option></select><label>Describe the issue</label><textarea name="message" rows="5" required></textarea><button>Send report</button></form></section>{% endblock %}'''

SPLASH=r'''<!doctype html>
<html lang="{{ 'kn' if CURRENT_LANGUAGE == 'kn' else 'en' }}">
<head><link rel="icon" type="image/png" href="/brand-logo.png?v=3">
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#123c2b">
<title>AgriLink | Smarter Markets. Stronger Farmers.</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@500;600;700;800&display=swap" rel="stylesheet">
<style>
:root{--forest:#103b2a;--deep:#071f17;--green:#2d7950;--lime:#dff0b8;--white:#fff}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;min-height:100vh;background:var(--deep);color:var(--white);font-family:'DM Sans',Arial,sans-serif;overflow-x:hidden}a{-webkit-tap-highlight-color:transparent}
.splash{min-height:100svh;position:relative;isolation:isolate;display:grid;grid-template-columns:minmax(0,1.04fr) minmax(0,.96fr);overflow:hidden;background:radial-gradient(ellipse at 78% 42%,#347c50 0%,#174b35 34%,#09281d 78%)}
.splash:before{content:"";position:absolute;inset:-2%;z-index:-3;background:linear-gradient(90deg,rgba(5,25,17,.97) 0%,rgba(8,39,26,.91) 43%,rgba(9,43,29,.44) 100%),url('https://images.unsplash.com/photo-1500382017468-9049fed747ef?w=2000') center/cover;transform:scale(1.04);animation:backdrop-drift 28s ease-in-out infinite alternate}
.splash:after{content:"";position:absolute;z-index:-2;width:700px;height:700px;border:1px solid #ffffff13;border-radius:50%;right:-240px;bottom:-390px;box-shadow:0 0 0 75px #ffffff08,0 0 0 150px #ffffff05,0 0 0 225px #ffffff03;pointer-events:none}
.topbar{position:absolute;z-index:10;top:0;left:0;right:0;padding:25px clamp(22px,5vw,76px);display:flex;justify-content:flex-end;align-items:center;gap:16px}
.lang-wrap{display:flex;align-items:center;gap:9px;padding:7px 10px;border:1px solid #ffffff38;border-radius:30px;background:#0a2a1d66;backdrop-filter:blur(12px);font-size:12px;color:#e8f1e7}.lang-wrap label{font-size:11px;color:#c5d8c8}.lang-wrap button{border:0;background:transparent;color:#e8f1e7;font:700 12px 'DM Sans';padding:5px 7px;border-radius:18px;cursor:pointer}.lang-wrap button[aria-pressed="true"]{background:var(--lime);color:var(--forest)}.lang-wrap button:focus-visible,.skip:focus-visible,.cta:focus-visible{outline:3px solid #fff;outline-offset:4px}.skip{color:#e8f1e7;text-decoration:none;font-size:12px;font-weight:700;padding:8px 10px;border-radius:20px}.skip:hover{color:var(--lime)}
.copy{position:relative;z-index:2;min-width:0;width:100%;padding:clamp(112px,13vh,150px) clamp(25px,6.3vw,92px) 84px;display:flex;flex-direction:column;justify-content:center;align-items:flex-start;max-width:900px}
.brand{display:flex;align-items:center;gap:13px;font:800 clamp(29px,3.6vw,43px) Manrope,sans-serif;letter-spacing:-1.8px;animation:rise-in .8s both}.brand-mark{width:49px;height:49px;display:grid;place-items:center;border-radius:16px;background:linear-gradient(145deg,#f5f9e6,#cde6a0);color:#174b35;box-shadow:0 12px 34px #061b1255,inset 0 1px 0 #fff}.brand-mark img{width:39px;height:37px;object-fit:contain;display:block}
.kicker{display:flex;align-items:center;gap:10px;margin:clamp(30px,5vh,55px) 0 15px;color:#d8efb4;font-size:11px;letter-spacing:2.5px;text-transform:uppercase;font-weight:800;animation:rise-in .8s .12s both}.kicker:before{content:"";width:29px;height:1px;background:#d8efb4;box-shadow:0 0 12px #d8efb4}
h1{font:800 clamp(42px,5.25vw,75px)/1.06 Manrope,sans-serif;letter-spacing:-3.2px;margin:0 0 22px;max-width:760px;overflow-wrap:anywhere;animation:rise-in .8s .2s both}h1 span{color:#d9edb2;text-shadow:0 5px 28px #c8e9a522}.intro{max-width:590px;color:#e5eee7;font-size:clamp(15px,1.3vw,18px);line-height:1.9;margin:0;overflow-wrap:anywhere;animation:rise-in .8s .3s both}
.actions{display:flex;align-items:center;gap:13px;flex-wrap:wrap;margin-top:32px;animation:rise-in .8s .4s both}.cta{display:inline-flex;align-items:center;justify-content:center;gap:13px;min-height:54px;padding:0 24px;border-radius:13px;text-decoration:none;font-size:13px;font-weight:800;transition:transform .22s,box-shadow .22s,background .22s}.cta-primary{background:linear-gradient(135deg,#e9f6ce,#cde99b);color:var(--forest);box-shadow:0 13px 32px #061b1255,inset 0 1px 0 #fff}.cta-primary:hover{transform:translateY(-4px);box-shadow:0 20px 40px #061b1277;background:#f1f9df}.cta-secondary{border:1px solid #ffffff70;color:#fff;background:#ffffff10;backdrop-filter:blur(8px)}.cta-secondary:hover{transform:translateY(-4px);background:#ffffff20}.cta .arrow{font-size:18px;transition:transform .2s}.cta-primary:hover .arrow{transform:translateX(5px)}
.trust-row{display:flex;gap:20px;flex-wrap:wrap;margin-top:45px;color:#d9e7dc;font-size:12px;animation:rise-in .8s .52s both}.trust-row span{display:flex;align-items:center;gap:8px}.trust-row b{color:var(--lime);font-size:18px;font-weight:800}
.art{display:flex;align-items:center;justify-content:center;padding:112px clamp(34px,5vw,76px) 75px 20px;position:relative;min-width:0;animation:art-in 1s .15s both}.photo-card{position:relative;width:min(100%,535px);aspect-ratio:4/5;max-height:700px;border-radius:34px;overflow:hidden;background:#244b32;box-shadow:0 38px 110px #061b1290,0 0 0 1px #ffffff42;transform:rotate(1deg);isolation:isolate}.photo-card:before{content:"";position:absolute;inset:0;z-index:-2;background:linear-gradient(180deg,#ffffff00 25%,rgba(5,28,18,.88) 100%),url('https://images.unsplash.com/photo-1500382017468-9049fed747ef?w=1200') center/cover;animation:photo-breathe 18s ease-in-out infinite alternate}.photo-card:after{content:"";position:absolute;inset:-40% -80%;z-index:-1;background:linear-gradient(110deg,transparent 42%,#ffffff1c 49%,transparent 56%);transform:translateX(-55%);animation:light-sweep 9s ease-in-out infinite}
.photo-copy{position:absolute;z-index:1;left:clamp(22px,3vw,34px);right:clamp(22px,3vw,34px);bottom:clamp(24px,4vw,38px)}.photo-copy small{color:#d9edb2;text-transform:uppercase;letter-spacing:2px;font-size:10px;font-weight:800}.photo-copy h2{font:800 clamp(25px,3vw,38px)/1.13 Manrope,sans-serif;letter-spacing:-1px;margin:10px 0}.photo-copy p{font-size:13px;line-height:1.75;color:#e3eee5;margin:0;max-width:360px;overflow-wrap:anywhere}
.float-card{position:absolute;z-index:3;display:flex;align-items:center;gap:11px;padding:14px 17px;border:1px solid #ffffffa8;border-radius:17px;background:linear-gradient(135deg,#fffffffa,#edf5e9f2);color:#174b35;box-shadow:0 20px 50px #061b1266;backdrop-filter:blur(16px);animation:float-y 5.5s ease-in-out infinite}.float-card.one{left:-18px;top:20%;animation-delay:-1.5s}.float-card.two{right:5px;bottom:19%;animation-delay:-3.2s}.float-icon{width:39px;height:39px;display:grid;place-items:center;border-radius:12px;background:#e8f2dc;font-size:20px}.float-text{font-size:11px;font-weight:800;white-space:normal;line-height:1.3}.float-text small{display:block;margin-top:4px;color:#718276;font-size:9px;font-weight:600}
.orbit{position:absolute;z-index:-1;width:190px;height:190px;border:1px solid #dff0b833;border-radius:50%;right:4%;top:15%;animation:orbit-spin 25s linear infinite}.orbit:before,.orbit:after{content:"";position:absolute;width:10px;height:10px;border-radius:50%;background:#dff0b8;box-shadow:0 0 22px #dff0b8}.orbit:before{top:25px;left:28px}.orbit:after{right:12px;bottom:40px;width:6px;height:6px;background:#fff}.leaf{position:absolute;z-index:-1;color:#dff0b8;opacity:.2;font-size:52px;pointer-events:none;animation:leaf-drift 12s ease-in-out infinite}.leaf.l1{right:8%;top:11%}.leaf.l2{left:10%;bottom:10%;font-size:31px;animation-delay:-5s}.bottom-note{position:absolute;z-index:2;left:clamp(25px,6.3vw,92px);bottom:22px;color:#c4d6c8;font-size:10px;letter-spacing:.5px}
@keyframes rise-in{from{opacity:0;transform:translateY(24px)}to{opacity:1;transform:translateY(0)}}@keyframes art-in{from{opacity:0;transform:translateX(35px) scale(.96)}to{opacity:1;transform:translateX(0) scale(1)}}@keyframes float-y{0%,100%{transform:translateY(0) rotate(0)}50%{transform:translateY(-14px) rotate(-1deg)}}@keyframes backdrop-drift{from{transform:scale(1.04) translate3d(0,0,0)}to{transform:scale(1.11) translate3d(-1.3%,.5%,0)}}@keyframes orbit-spin{to{transform:rotate(360deg)}}@keyframes leaf-drift{0%,100%{transform:translate3d(0,0,0) rotate(-8deg)}50%{transform:translate3d(13px,-21px,0) rotate(10deg)}}@keyframes photo-breathe{from{transform:scale(1)}to{transform:scale(1.09)}}@keyframes light-sweep{0%,45%{transform:translateX(-65%)}75%,100%{transform:translateX(65%)}}
/* Kannada uses a dedicated stacked layout so longer words never sit underneath the hero image. */
html[lang="kn"] .splash{grid-template-columns:minmax(0,1fr);overflow:visible}html[lang="kn"] .copy{max-width:980px;padding:125px clamp(25px,8vw,110px) 38px}html[lang="kn"] h1{font-size:clamp(40px,5.4vw,70px);letter-spacing:-1.5px;line-height:1.28;max-width:100%}html[lang="kn"] .intro{max-width:850px;line-height:2}html[lang="kn"] .trust-row{margin-top:32px}html[lang="kn"] .art{padding:32px clamp(30px,9vw,120px) 95px}html[lang="kn"] .photo-card{width:min(100%,1050px);aspect-ratio:16/7;max-height:none}html[lang="kn"] .float-card.one{left:clamp(8px,5vw,60px);top:12%}html[lang="kn"] .float-card.two{right:clamp(8px,5vw,60px);bottom:13%}html[lang="kn"] .bottom-note{position:relative;left:auto;bottom:auto;padding:0 25px 22px}
@media(max-width:950px){.splash{grid-template-columns:minmax(0,1fr)}.copy{max-width:none;padding:112px 7vw 30px}.kicker{margin-top:38px}h1{font-size:clamp(43px,8vw,68px)}.art{padding:35px 8vw 85px}.photo-card{width:min(100%,760px);aspect-ratio:16/9;max-height:none}.float-card.one{left:5px;top:-12px}.float-card.two{right:5px;bottom:15%}.trust-row{margin-top:35px}.bottom-note{bottom:18px}html[lang="kn"] .copy{padding:112px 7vw 30px}html[lang="kn"] .art{padding:35px 8vw 85px}}
@media(max-width:520px){.topbar{padding:17px 15px;gap:7px}.lang-wrap{gap:3px;padding:5px 7px}.lang-wrap label{display:none}.skip{font-size:11px}.copy,html[lang="kn"] .copy{padding:92px 22px 20px}.brand{font-size:30px}.brand-mark{width:42px;height:42px}.kicker{font-size:9px;letter-spacing:1.5px;margin-top:32px;line-height:1.8}h1,html[lang="kn"] h1{font-size:clamp(37px,10vw,52px);letter-spacing:-1.7px;line-height:1.25}.intro{font-size:14px;line-height:1.9}.actions{gap:9px;margin-top:25px}.cta{min-height:48px;padding:0 15px;font-size:12px}.trust-row{gap:12px 17px;font-size:11px;margin-top:27px}.art,html[lang="kn"] .art{padding:30px 22px 75px}.photo-card,html[lang="kn"] .photo-card{aspect-ratio:4/3;border-radius:24px}.photo-copy{left:18px;right:18px;bottom:19px}.photo-copy h2{font-size:24px}.photo-copy p{font-size:11px}.float-card{padding:8px 10px;gap:7px;border-radius:12px}.float-card.one{left:4px;top:-15px}.float-card.two{right:4px;bottom:9%}.float-text{font-size:9px}.float-text small{font-size:8px}.float-icon{width:29px;height:29px;font-size:16px}.bottom-note{left:22px;font-size:9px}html[lang="kn"] .bottom-note{padding:0 22px 18px}}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{animation-duration:.01ms!important;animation-iteration-count:1!important;scroll-behavior:auto!important;transition-duration:.01ms!important}}
</style>
</head>
<body>
<main class="splash">
 <nav class="topbar" aria-label="{{ 'ಭಾಷೆ ಆಯ್ಕೆ' if CURRENT_LANGUAGE == 'kn' else 'Language and navigation' }}">
  <div class="lang-wrap"><label for="language-buttons">{{ 'ಭಾಷೆ' if CURRENT_LANGUAGE == 'kn' else 'Language' }}</label><div id="language-buttons"><button type="button" onclick="chooseLanguage('en')" aria-pressed="{{ 'true' if CURRENT_LANGUAGE != 'kn' else 'false' }}">English</button><button type="button" onclick="chooseLanguage('kn')" aria-pressed="{{ 'true' if CURRENT_LANGUAGE == 'kn' else 'false' }}">ಕನ್ನಡ</button></div></div>
  <a class="skip" href="/login">{{ 'ಮುಂದುವರಿಸಿ' if CURRENT_LANGUAGE == 'kn' else 'Skip intro' }} ↗</a>
 </nav>
 <section class="copy">
  <div class="brand"><span class="brand-mark" aria-hidden="true"><img src="/brand-logo.png?v=3" alt=""></span>AgriLink</div>
  <div class="kicker">{{ 'ಸ್ಮಾರ್ಟ್ ಮಾರುಕಟ್ಟೆಗಳು. ಬಲಿಷ್ಠ ರೈತರು.' if CURRENT_LANGUAGE == 'kn' else 'Smarter markets. Stronger farmers.' }}</div>
  <h1>{% if CURRENT_LANGUAGE == 'kn' %}ಉತ್ತಮವಾಗಿ ಬೆಳೆಸಿ.<br><span>ಬುದ್ಧಿವಂತಿಕೆಯಿಂದ ಮಾರಿ.</span>{% else %}Grow better.<br><span>Sell smarter.</span>{% endif %}</h1>
  <p class="intro">{% if CURRENT_LANGUAGE == 'kn' %}ಮಾರುಕಟ್ಟೆ ಬೆಲೆಗಳನ್ನು ತಿಳಿಯಲು, ಮಾರಾಟದ ಅವಕಾಶಗಳನ್ನು ಹೋಲಿಸಲು ಮತ್ತು ಖರೀದಿದಾರರೊಂದಿಗೆ ಸಂಪರ್ಕ ಸಾಧಿಸಲು ರೈತರು ಹಾಗೂ ರೈತ ಉತ್ಪಾದಕರ ಸಂಘಗಳಿಗೆ ಸರಳ ವೇದಿಕೆ.{% else %}A simpler way for farmers and FPOs to explore market prices, compare selling opportunities and connect with buyers.{% endif %}</p>
  <div class="actions"><a class="cta cta-primary" href="/login">{{ 'ಲಾಗಿನ್ ಮಾಡಿ' if CURRENT_LANGUAGE == 'kn' else 'Sign in' }} <span class="arrow" aria-hidden="true">→</span></a><a class="cta cta-secondary" href="/register">{{ 'ಖಾತೆ ರಚಿಸಿ' if CURRENT_LANGUAGE == 'kn' else 'Create an account' }}</a></div>
  <div class="trust-row"><span><b>⌁</b>{{ 'ಮಾರುಕಟ್ಟೆ ಮಾಹಿತಿ' if CURRENT_LANGUAGE == 'kn' else 'Market insights' }}</span><span><b>↔</b>{{ 'ಖರೀದಿದಾರರ ಸಂಪರ್ಕ' if CURRENT_LANGUAGE == 'kn' else 'Buyer connections' }}</span><span><b>₹</b>{{ 'ಉತ್ತಮ ಬೆಲೆ ಮಾಹಿತಿ' if CURRENT_LANGUAGE == 'kn' else 'Price discovery' }}</span></div>
 </section>
 <section class="art" aria-label="{{ 'ಕೃಷಿ ಮತ್ತು ಮಾರುಕಟ್ಟೆ' if CURRENT_LANGUAGE == 'kn' else 'Agriculture and market connections' }}">
  <div class="orbit" aria-hidden="true"></div><div class="leaf l1" aria-hidden="true">✦</div><div class="leaf l2" aria-hidden="true">✧</div>
  <div class="photo-card"><div class="photo-copy"><small>{{ 'ಹೊಲದಿಂದ ಮಾರುಕಟ್ಟೆಗೆ' if CURRENT_LANGUAGE == 'kn' else 'From farm to market' }}</small><h2>{% if CURRENT_LANGUAGE == 'kn' %}ನಿಮ್ಮ ಬೆಳೆ.<br>ನಿಮ್ಮ ಆಯ್ಕೆಗಳು.{% else %}Your produce.<br>Your choices.{% endif %}</h2><p>{{ 'ಮಾಹಿತಿಯನ್ನು ಹೋಲಿಸಿ. ಖರೀದಿದಾರರನ್ನು ಕಂಡುಕೊಳ್ಳಿ. ತಿಳಿದ ನಿರ್ಧಾರಗಳನ್ನು ತೆಗೆದುಕೊಳ್ಳಿ.' if CURRENT_LANGUAGE == 'kn' else 'Compare information. Discover buyers. Make informed decisions.' }}</p></div></div>
  <div class="float-card one"><span class="float-icon">🌾</span><span class="float-text">{{ 'ಬೆಳೆ ಮಾಹಿತಿ' if CURRENT_LANGUAGE == 'kn' else 'Produce insights' }}<small>{{ 'ಮಾಹಿತಿಯುಕ್ತ ನಿರ್ಧಾರಗಳು' if CURRENT_LANGUAGE == 'kn' else 'Informed decisions' }}</small></span></div>
  <div class="float-card two"><span class="float-icon">🤝</span><span class="float-text">{{ 'ಮಾರುಕಟ್ಟೆ ಸಂಪರ್ಕ' if CURRENT_LANGUAGE == 'kn' else 'Market connections' }}<small>{{ 'ರೈತರು ಮತ್ತು ಖರೀದಿದಾರರು' if CURRENT_LANGUAGE == 'kn' else 'Farmers and buyers' }}</small></span></div>
 </section>
 <div class="bottom-note">AgriLink · {{ 'ರೈತರು ಮತ್ತು ಮಾರುಕಟ್ಟೆಗಳನ್ನು ಸಂಪರ್ಕಿಸುವುದು' if CURRENT_LANGUAGE == 'kn' else 'Connecting farmers to better markets' }}</div>
</main>
<script>
function chooseLanguage(language){
 if(!['en','kn'].includes(language)) return;
 try{localStorage.setItem('agrilink-language',language);}catch(e){}
 window.location.href='/set-language/'+language+'?next=/';
}
</script>
</body></html>
'''

@app.route('/')
def home(): return redirect('/dashboard') if current() else render_template_string(SPLASH)
@app.route('/login',methods=['GET','POST'])
def login():
 if request.method=='POST':
  u=q('SELECT * FROM users WHERE email=?',(request.form.get('email','').strip().lower(),),True)
  if u and check_password_hash(u['password'],request.form.get('password','')):
   if u['status']!='active': flash('Your account is awaiting admin approval or has been disabled.'); return redirect('/login')
   session.clear(); session['uid']=u['id']; return redirect('/dashboard')
  flash('Invalid email or password.')
 return render_template_string(LOGIN,title='Login')
@app.route('/register',methods=['GET','POST'])
def register():
 if request.method=='POST':
  f=request.form; name=f.get('name','').strip(); email=f.get('email','').strip().lower(); password=f.get('password',''); role=f.get('role','')
  if not name or not re.fullmatch(r"[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+", email) or len(password)<8 or role not in ('farmer','buyer'): flash('Please enter a valid email, a password of at least 8 characters, your name and an allowed account type.')
  elif q('SELECT id FROM users WHERE email=?',(email,),True): flash('An account with this email already exists.')
  else:
   q('INSERT INTO users(name,email,password,role,phone,location,status) VALUES(?,?,?,?,?,?,?)',(name,email,generate_password_hash(password),role,f.get('phone','').strip(),f.get('location','').strip(),'pending')); flash('Registration submitted. The administrator must approve your account before login.'); return redirect('/login')
 return render_template_string(REGISTER,title='Register')
@app.route('/set-language/<language>')
def set_language(language):
 if language in ('en', 'kn'):
  session['language'] = language
 return redirect(request.referrer or url_for('home'))

@app.route('/logout')
def logout(): session.clear(); return redirect('/login')
@app.route('/dashboard')
@login_required('farmer','buyer','admin')
def dashboard():
 u=current()
 if u['role']=='admin': return redirect('/admin')
 if u['role']=='farmer':
  lots=q('SELECT COUNT(*) n FROM listings WHERE farmer_id=? AND status="active"',(u['id'],),True)['n']; offers=q('SELECT COUNT(*) n FROM offers o JOIN listings l ON l.id=o.listing_id WHERE l.farmer_id=? AND o.status="pending"',(u['id'],),True)['n']; needs=q('SELECT COUNT(*) n FROM buyer_requirements WHERE status="active"',one=True)['n']
  left=f'<p>Publish produce, compare local mandi rates and review buyer offers.</p><a class="btn" href="/listings">Manage my produce</a>'
  right=f'<p>{needs} active buyer requirements are listed. Check if they match your crop.</p><a class="btn alt" href="/requirements">View buyer demand</a>'
  data=dict(heading='Your farm, connected to the market',intro='Check prices, understand buyer demand and decide what works for your produce. ನಿಮ್ಮ ಬೆಳೆ, ಮಾರುಕಟ್ಟೆ ಮತ್ತು ಖರೀದಿದಾರರನ್ನು ಒಂದೇ ಸ್ಥಳದಲ್ಲಿ ಸಂಪರ್ಕಿಸಿ.',primary='Explore market prices',primary_url='/markets',metrics=[('Active produce lots',lots),('Pending offers',offers),('Buyer requirements',needs)],left_title='Manage produce',right_title='Buyer demand',left=left,right=right)
 else:
  lots=q('SELECT COUNT(*) n FROM listings WHERE status="active"',one=True)['n']; offers=q('SELECT COUNT(*) n FROM offers WHERE buyer_id=?',(u['id'],),True)['n']; req=q('SELECT COUNT(*) n FROM buyer_requirements WHERE buyer_id=? AND status="active"',(u['id'],),True)['n']
  data=dict(heading='Source produce with more clarity',intro='Browse Karnataka produce lots, publish buying requirements and manage your supplier offers.',primary='Browse available produce',primary_url='/listings',metrics=[('Available lots',lots),('My offers',offers),('My requirements',req)],left_title='Find produce',right_title='Buying requirements',left='<p>Browse produce listed by farmers and FPOs.</p><a class="btn" href="/listings">Browse marketplace</a>',right='<p>Tell farmers what crop, quantity and quality you need.</p><a class="btn alt" href="/requirements">Post a requirement</a>')
 return render_template_string(DASH,title='Dashboard',**data)
@app.route('/markets')
@login_required('farmer','buyer','admin')
def markets():
 commodity=request.args.get('commodity','').strip()
 district=request.args.get('district','').strip()
 market=request.args.get('market','').strip()
 try: page=max(1,int(request.args.get('page','1')))
 except ValueError: page=1
 per_page=30
 stats=q("SELECT COUNT(*) records,COUNT(DISTINCT district) districts,COUNT(DISTINCT market) markets,MAX(arrival_date) latest FROM market_prices",one=True)
 commodities=[r['commodity'] for r in q('SELECT DISTINCT commodity FROM market_prices ORDER BY commodity')]
 districts=[r['district'] for r in q('SELECT DISTINCT district FROM market_prices ORDER BY district')]
 markets_list=[r['market'] for r in q('SELECT DISTINCT market FROM market_prices ORDER BY market')]
 clauses=[]; args=[]
 if commodity: clauses.append('commodity=?'); args.append(commodity)
 if district: clauses.append('district=?'); args.append(district)
 if market: clauses.append('market=?'); args.append(market)
 where=(' WHERE '+' AND '.join(clauses)) if clauses else ''
 total=q('SELECT COUNT(*) n FROM market_prices'+where,args,True)['n']
 pages=max(1,(total+per_page-1)//per_page)
 if page>pages: page=pages
 rows=q('SELECT * FROM market_prices'+where+' ORDER BY arrival_date DESC,commodity,market LIMIT ? OFFSET ?',args+[per_page,(page-1)*per_page])
 latest=stats['latest'] or 'Not available'
 sources=q('SELECT source,COUNT(*) n FROM market_prices GROUP BY source ORDER BY n DESC'); source_label=' + '.join(x['source'] for x in sources) if sources else 'No source'
 sync=q('SELECT fetched_at,status,message FROM market_sync_log ORDER BY id DESC LIMIT 1',one=True)
 freshness=(f'{stats["records"]} stored records. Latest observation date: {latest}. Sources: {source_label}. '+(f'Last API attempt: {sync["fetched_at"]} ({sync["status"]}). {sync["message"]}' if sync else 'The supplied CSV is a dated snapshot; configure DATA_GOV_API_KEY and refresh to retrieve newer published records.'))
 return render_template_string(MARKETS,title='Market intelligence',commodity=commodity,district=district,market=market,commodities=commodities,districts=districts,markets=markets_list,rows=rows,total=total,page=page,pages=pages,start=((page-1)*per_page+1 if total else 0),end=min(page*per_page,total),stats=stats,source_label=source_label,freshness_message=freshness)
@app.route('/listings',methods=['GET','POST'])
@login_required('farmer','buyer','admin')
def listings():
 u=current()
 if request.method=='POST' and u['role']=='farmer':
  f=request.form
  try: qty=float(f.get('quantity')); price=float(f.get('price'))
  except: qty=price=0
  if qty<=0 or price<=0: flash('Enter a valid quantity and price.')
  else: q('INSERT INTO listings(farmer_id,crop,quantity,quality,location,price,description,variety,harvest_date,delivery_date,packaging,photo_url) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)',(u['id'],f.get('crop'),qty,f.get('quality'),f.get('location','').strip(),price,f.get('description','').strip(),f.get('variety','').strip(),f.get('harvest_date',''),f.get('delivery_date',''),f.get('packaging','').strip(),f.get('photo_url','').strip())); flash('Your produce lot has been published.'); return redirect('/listings')
 if u['role']=='farmer': rows=q('SELECT l.*,u.name farmer FROM listings l JOIN users u ON u.id=l.farmer_id WHERE l.farmer_id=? ORDER BY l.id DESC',(u['id'],))
 else: rows=q('SELECT l.*,u.name farmer,(l.quantity-COALESCE(l.reserved_quantity,0)) available_quantity FROM listings l JOIN users u ON u.id=l.farmer_id WHERE l.status="active" AND (l.quantity-COALESCE(l.reserved_quantity,0))>0 ORDER BY l.id DESC')
 return render_template_string(LISTINGS,title='Marketplace',rows=rows)
@app.route('/listing/<int:lid>/close',methods=['POST'])
@login_required('farmer')
def close_listing(lid):
 l=q('SELECT * FROM listings WHERE id=?',(lid,),True)
 if not l or l['farmer_id']!=current()['id']: return 'Not found',404
 q('UPDATE listings SET status="closed" WHERE id=?',(lid,)); flash('Listing closed.'); return redirect('/listings')
@app.route('/offer/<int:lid>',methods=['GET','POST'])
@login_required('buyer')
def offer(lid):
 l=q('SELECT l.*,u.name farmer,(l.quantity-COALESCE(l.reserved_quantity,0)) available_quantity FROM listings l JOIN users u ON u.id=l.farmer_id WHERE l.id=? AND l.status="active"',(lid,),True)
 if not l or l['available_quantity']<=0:return 'Listing not found or no unreserved quantity remains',404
 if request.method=='POST':
  try: qty=float(request.form['quantity']); price=float(request.form['price'])
  except: qty=price=0
  if qty<=0 or qty>l['available_quantity'] or price<=0: flash('Check quantity and offer price.')
  else:q('INSERT INTO offers(listing_id,buyer_id,quantity,price,message) VALUES(?,?,?,?,?)',(lid,current()['id'],qty,price,request.form.get('message',''))); flash('Offer sent to farmer.'); return redirect('/offers')
 return render_template_string(OFFER,title='Send offer',listing=l)
@app.route('/requirements',methods=['GET','POST'])
@login_required('farmer','buyer','admin')
def requirements():
 u=current()
 if request.method=='POST' and u['role']=='buyer':
  f=request.form
  try: qty=float(f['quantity']); target=float(f.get('target_price') or 0)
  except: qty=target=0
  if qty<=0: flash('Enter a valid required quantity.')
  else:q('INSERT INTO buyer_requirements(buyer_id,crop,quantity,quality,location,target_price,notes) VALUES(?,?,?,?,?,?,?)',(u['id'],f['crop'],qty,f.get('quality'),f.get('location'),target,f.get('notes'))); flash('Buying requirement published.'); return redirect('/requirements')
 if u['role']=='buyer': rows=q('SELECT r.*,u.name buyer FROM buyer_requirements r JOIN users u ON u.id=r.buyer_id WHERE r.buyer_id=? ORDER BY r.id DESC',(u['id'],))
 else: rows=q("SELECT r.*,u.name buyer,COALESCE(v.status,'unverified') buyer_verification FROM buyer_requirements r JOIN users u ON u.id=r.buyer_id LEFT JOIN buyer_verification v ON v.user_id=u.id WHERE r.status='active' ORDER BY r.id DESC")
 mycrops={x['crop'] for x in q('SELECT crop FROM listings WHERE farmer_id=? AND status="active"',(u['id'],))} if u['role']=='farmer' else set()
 return render_template_string(REQUIREMENTS,title='Buyer requirements',rows=rows,matches={x: x in mycrops for x in CROPS})
@app.route('/offers')
@login_required('farmer','buyer','admin')
def offers():
 u=current(); sql='''SELECT o.*,l.crop,l.farmer_id,f.name farmer,f.phone farmer_phone,f.location farmer_location,b.name buyer,b.phone buyer_phone,b.location buyer_location,COALESCE(v.status,'unverified') buyer_verification FROM offers o JOIN listings l ON l.id=o.listing_id JOIN users f ON f.id=l.farmer_id JOIN users b ON b.id=o.buyer_id LEFT JOIN buyer_verification v ON v.user_id=b.id'''
 if u['role']=='farmer': rows=q(sql+' WHERE l.farmer_id=? ORDER BY o.id DESC',(u['id'],))
 elif u['role']=='buyer': rows=q(sql+' WHERE o.buyer_id=? ORDER BY o.id DESC',(u['id'],))
 else: rows=q(sql+' ORDER BY o.id DESC')
 return render_template_string(OFFERS,title='Offers',rows=rows)
@app.route('/offer-action/<int:oid>/<action>',methods=['POST'])
@login_required('farmer')
def offer_action(oid,action):
 if action not in ('accepted','rejected'):return 'Invalid action',400
 c=db(); c.isolation_level=None
 try:
  c.execute('BEGIN IMMEDIATE')
  o=c.execute('SELECT o.*,l.farmer_id,l.quantity AS lot_quantity,l.reserved_quantity AS lot_reserved FROM offers o JOIN listings l ON l.id=o.listing_id WHERE o.id=?',(oid,)).fetchone()
  if not o or o['farmer_id']!=current()['id']:
   c.execute('ROLLBACK'); return 'Not found',404
  if o['status']!='pending':
   c.execute('ROLLBACK'); flash('This offer was already processed.')
  elif action=='accepted':
   available=float(o['lot_quantity'])-float(o['lot_reserved'] or 0)
   if float(o['quantity'])>available+0.00001:
    c.execute('ROLLBACK'); flash('Not enough unreserved quantity remains for this offer.')
   else:
    c.execute('UPDATE listings SET reserved_quantity=COALESCE(reserved_quantity,0)+? WHERE id=?',(o['quantity'],o['listing_id']))
    c.execute('UPDATE offers SET status="accepted",transaction_status="accepted" WHERE id=?',(oid,))
    c.execute('UPDATE offers SET status="rejected" WHERE listing_id=? AND id!=? AND status="pending" AND quantity>?',(o['listing_id'],oid,available-float(o['quantity'])+0.00001))
    c.execute('INSERT INTO offer_events(offer_id,actor_id,event) VALUES(?,?,?)',(oid,current()['id'],'accepted')); c.execute('COMMIT'); flash('Offer accepted and quantity reserved.')
  else:
   c.execute('UPDATE offers SET status="rejected" WHERE id=?',(oid,)); c.execute('INSERT INTO offer_events(offer_id,actor_id,event) VALUES(?,?,?)',(oid,current()['id'],'rejected')); c.execute('COMMIT'); flash('Offer rejected.')
 finally: c.close()
 return redirect('/offers')

@app.route('/transaction/<int:oid>/<status>',methods=['POST'])
@login_required('farmer','buyer')
def transaction(oid,status):
 if status not in ('in_progress','pickup_scheduled','dispatched','delivered','completed'):return 'Invalid status',400
 o=q('SELECT o.*,l.farmer_id FROM offers o JOIN listings l ON l.id=o.listing_id WHERE o.id=?',(oid,),True); u=current()
 if not o or u['id'] not in (o['farmer_id'],o['buyer_id']):return 'Not found',404
 if o['status']!='accepted':return 'Offer must be accepted first',400
 stages=['accepted','pickup_scheduled','dispatched','delivered','completed']
 current_stage=o['transaction_status'] if o['transaction_status'] in stages else 'accepted'
 if status not in stages or stages.index(status)!=stages.index(current_stage)+1: flash('Move one step at a time through the transaction stages.')
 elif status=='completed' and u['role']!='farmer': flash('The farmer must confirm completion after delivery.')
 else:
  q('UPDATE offers SET transaction_status=?, completed_at=CASE WHEN ?="completed" THEN CURRENT_TIMESTAMP ELSE completed_at END WHERE id=?',(status,status,oid)); flash('Transaction progress updated.')
  if status=='completed': q('UPDATE listings SET reserved_quantity=MAX(0,reserved_quantity-(SELECT quantity FROM offers WHERE id=?)),quantity=MAX(0,quantity-(SELECT quantity FROM offers WHERE id=?)),status=CASE WHEN quantity-(SELECT quantity FROM offers WHERE id=?)<=0 THEN "closed" ELSE status END WHERE id=(SELECT listing_id FROM offers WHERE id=?)',(oid,oid,oid,oid))
 return redirect('/offers')
@app.route('/net-return',methods=['GET','POST'])
@login_required('farmer')
def net_return():
 result=None
 if request.method=='POST':
  try:
   qty=float(request.form['quantity']); price=float(request.form['price']); transport=float(request.form.get('transport') or 0); handling=float(request.form.get('handling') or 0); other=float(request.form.get('other') or 0); loss=float(request.form.get('loss') or 0)
   if qty<=0 or min(price,transport,handling,other,loss)<0 or loss>100:raise ValueError
   gross=qty*(1-loss/100)*price; costs=transport+handling+other; result={'gross':gross,'costs':costs,'net':gross-costs}
  except:flash('Please enter valid values. Loss must be between 0 and 100%.')
 return render_template_string(CALC,title='Net return',result=result)
@app.route('/report',methods=['GET','POST'])
@login_required('farmer','buyer')
def report():
 if request.method=='POST':
  if not request.form.get('message','').strip():flash('Please describe the issue.')
  else:q('INSERT INTO complaints(user_id,subject,message) VALUES(?,?,?)',(current()['id'],request.form.get('subject','Other'),request.form['message'].strip())); flash('Your report was sent to the administrator.'); return redirect('/dashboard')
 return render_template_string(REPORT,title='Help')
@app.route('/admin/refresh-market-data',methods=['POST'])
@login_required('admin')
def refresh_market_data():
    api_key=os.getenv('DATA_GOV_API_KEY','').strip()
    resource=os.getenv('DATA_GOV_RESOURCE_ID','9ef84268-d588-465a-a308-a864a43d0070').strip()
    if not api_key:
        q('INSERT INTO market_sync_log(source,status,message) VALUES(?,?,?)',('data.gov.in','not_configured','Set DATA_GOV_API_KEY in the deployment environment.'))
        flash('API key is not configured. Existing CSV data remains available; configure DATA_GOV_API_KEY in Render.')
        return redirect('/admin')
    endpoint=f'https://api.data.gov.in/resource/{resource}'; inserted=0; offset=0; limit=1000
    try:
        for _ in range(10):
            response=requests.get(endpoint,params={'api-key':api_key,'format':'json','limit':limit,'offset':offset,'filters[state.keyword]':'Karnataka'},timeout=25)
            response.raise_for_status(); payload=response.json(); records=payload.get('records',[])
            if not isinstance(records,list): raise ValueError('API response did not contain records.')
            if not records: break
            c=db()
            for r in records:
                try:
                    vals=(str(r.get('state','Karnataka')).strip(),str(r.get('district','')).strip(),str(r.get('market','')).strip(),str(r.get('commodity','')).strip(),str(r.get('variety','')).strip(),str(r.get('grade','')).strip(),(datetime.strptime(str(r.get('arrival_date','')).strip(),'%d/%m/%Y').strftime('%Y-%m-%d') if '/' in str(r.get('arrival_date','')) else str(r.get('arrival_date','')).strip()),float(str(r.get('min_price','0')).replace(',','')),float(str(r.get('max_price','0')).replace(',','')),float(str(r.get('modal_price','0')).replace(',','')))
                    if not all(vals[:7]) or min(vals[7:])<0 or vals[7]>vals[8] or not vals[7]<=vals[9]<=vals[8]: continue
                    cur=c.execute('INSERT OR IGNORE INTO market_prices(state,district,market,commodity,variety,grade,arrival_date,min_price,max_price,modal_price,source) VALUES(?,?,?,?,?,?,?,?,?,?,?)',vals+('data.gov.in API',)); inserted+=cur.rowcount
                except (ValueError,TypeError): continue
            c.commit(); c.close(); offset+=len(records)
            if offset>=int(payload.get('total',offset) or offset) or len(records)<limit: break
        q('INSERT INTO market_sync_log(source,records,status,message) VALUES(?,?,?,?)',('data.gov.in API',inserted,'success',f'Fetched {offset} records; {inserted} new records inserted.'))
        flash(f'Market data refresh completed. {inserted} new records added.')
    except Exception:
        app.logger.exception('Market data refresh failed')
        q('INSERT INTO market_sync_log(source,status,message) VALUES(?,?,?)',('data.gov.in API','failed','API request failed; existing records retained.'))
        flash('API refresh failed. Existing CSV/database records were retained. Check API key, access and resource fields.')
    return redirect('/admin')

@app.route('/admin')
@login_required('admin')
def admin():
 users=q('SELECT * FROM users ORDER BY id DESC'); complaints=q('SELECT c.*,u.name,u.email FROM complaints c JOIN users u ON u.id=c.user_id WHERE c.status="open" ORDER BY c.id DESC'); verifications=q('SELECT v.*,u.name,u.email FROM buyer_verification v JOIN users u ON u.id=v.user_id ORDER BY v.updated_at DESC')
 metrics=[('Total accounts',len(users)),('Farmers / FPOs',sum(x['role']=='farmer' for x in users)),('Buyers',sum(x['role']=='buyer' for x in users)),('Pending approvals',sum(x['status']=='pending' for x in users)),('Active listings',q('SELECT COUNT(*) n FROM listings WHERE status="active"',one=True)['n']),('Open reports',len(complaints))]
 return render_template_string(ADMIN,title='Admin',users=users,complaints=complaints,verifications=verifications,metrics=metrics)
@app.route('/admin/user/<int:uid>',methods=['POST'])
@login_required('admin')
def admin_user(uid):
 s=request.form.get('status')
 if s not in ('active','pending','disabled'):return 'Invalid status',400
 q("UPDATE users SET status=? WHERE id=? AND role!='admin'",(s,uid)); flash('Account status updated.'); return redirect('/admin')
@app.route('/admin/complaint/<int:cid>',methods=['POST'])
@login_required('admin')
def admin_complaint(cid):q('UPDATE complaints SET status="resolved" WHERE id=?',(cid,)); flash('Report marked resolved.'); return redirect('/admin')

# -------------------- Practical project enhancements --------------------
MATCHES_PAGE=r'''{% extends 'base' %}{% block body %}<h1>Smart buyer matches</h1><p class="sub">Matches are ranked using crop, available quantity, quality and delivery location. A match is a lead, not a confirmed purchase.</p>{% for m in matches %}<section class="panel"><div class="section-heading"><div><h2>{{m.crop}} · {{m.quantity}} quintals</h2><p class="muted">Buyer: {{m.buyer}} · {{m.location}}</p></div><span class="badge">{{m.score}}% match</span></div><p>Quality: {{m.quality or 'Flexible'}} · Target price: {% if m.target_price %}₹{{m.target_price}}/q{% else %}Open{% endif %}</p><p class="muted">{{m.notes}}</p><p><span class="badge {{'warn' if m.verification!='verified' else ''}}">Buyer: {{m.verification}}</span></p></section>{% else %}<div class="empty">No close buyer matches yet. Add a produce lot or check the buyer demand board.</div>{% endfor %}{% endblock %}'''
RECOMMEND_PAGE=r'''{% extends 'base' %}{% block body %}
<div class="market-heading"><div><span class="eyebrow">FARMER DECISION SUPPORT</span><h1>Smart market recommendation · ಉತ್ತಮ ಮಾರುಕಟ್ಟೆ</h1><p class="sub">AgriLink estimates market-wise transport using district-centre distance approximations and one shared rate. Review estimates before travelling.</p></div></div>
<section class="panel"><h2>1. Your produce and location</h2><form method="post" class="formgrid"><div><label>Crop</label><select name="crop">{% for c in crops_list %}<option value="{{c}}" {% if c==crop %}selected{% endif %}>{{c}}</option>{% endfor %}</select></div><div><label>Quantity (quintals)</label><input name="quantity" type="number" min="0.1" step="0.1" value="{{quantity}}" required></div><div><label>Your district</label><select name="origin_district" required><option value="">Choose your district</option>{% for d in districts %}<option value="{{d}}" {% if d==origin_district %}selected{% endif %}>{{d}}</option>{% endfor %}</select></div><div><label>Expected post-harvest loss (%)</label><input name="loss" type="number" min="0" max="100" step="0.1" value="{{loss}}" required></div>
<div class="full"><h2>2. Enter your usual cost rates once</h2><div class="grid"><div><label>Transport rate (₹ per quintal per km)</label><input name="transport_rate" type="number" min="0" step="0.01" value="{{transport_rate if transport_rate is not none else ''}}" placeholder="Enter your actual estimate" required></div><div><label>Storage + handling (₹ per quintal)</label><input name="handling_rate" type="number" min="0" step="0.01" value="{{handling_rate if handling_rate is not none else ''}}" placeholder="Enter your actual estimate" required></div><div><label>Approx. distance to a market in your own district (km)</label><input name="local_distance" type="number" min="0" step="0.1" value="{{local_distance if local_distance is not none else ''}}" placeholder="Use a local route estimate" required></div></div><p class="muted">You enter these rates only once. Transport is estimated separately for each market using approximate district-centre distance. Use your transporter’s actual quote whenever available.</p><button type="submit">Find best estimated market</button></div></form></section>
{% if error %}<section class="panel"><p class="badge warn">{{error}}</p></section>{% endif %}
{% if ranked %}<section class="panel"><h2>Best estimated market</h2>{% if recommendation %}<div class="card" style="border:2px solid #23845b;background:#eef8f1;padding:18px;margin:12px 0"><span class="badge">BEST ESTIMATED NET RETURN</span><h2 style="margin:8px 0">{{recommendation.market}} · {{recommendation.district}}</h2><div style="font-size:1.8rem;font-weight:800;color:#176b45">₹{{'%.2f'|format(recommendation.net)}}</div><p>Estimated net return for {{quantity}} quintals after expected loss and estimated costs.</p><p class="muted">Why selected: highest estimated net return among the {{ranked|length}} compared markets{% if outlier_note %} (a price that looks unusually high was left out, see below){% endif %}, after estimated transport ({{recommendation.distance_km}} km) and storage/handling.</p></div>{% else %}<p class="badge warn">No reliable winner can be highlighted.</p><p>{{recommendation_note}}</p>{% endif %}{% if outlier_note %}<p class="badge warn">Check this price first</p><p>{{outlier_note}}</p>{% endif %}<div class="tablewrap"><table><tr><th>Rank</th><th>Market / District</th><th>Modal price</th><th>Approx. distance</th><th>Estimated transport</th><th>Storage / handling</th><th>Estimated net return</th></tr>{% for r in ranked %}<tr><td>{{loop.index}}</td><td><b>{{r.market}}</b>{% if r.unusual %} <span class="badge warn">check price</span>{% endif %}<br>{{r.district}}</td><td>₹{{'%.2f'|format(r.price)}}/q<br><small>{{r.date}}</small></td><td>{{r.distance_km}} km</td><td>₹{{'%.2f'|format(r.transport)}}</td><td>₹{{'%.2f'|format(r.handling)}}</td><td><b class="price">₹{{'%.2f'|format(r.net)}}</b></td></tr>{% endfor %}</table></div><p class="data-disclaimer"><strong>Comparison basis:</strong> Markets are compared using the same available variety and grade combination. If no matching combination exists in at least two markets, AgriLink does not produce a winner. <strong>Accuracy note:</strong> Distances are approximate estimates between district centres, not live road-route distances. The transport estimate uses your rate input; it is not a carrier quote. District-centre estimates can differ from your village, actual route, tolls, return trip, loading and vehicle capacity. Confirm current market price and actual transport costs before choosing a market. Only market observations dated within the last 7 days can qualify for the recommended winner.</p></section>{% endif %}
{% endblock %}'''
FPO_PAGE=r'''{% extends 'base' %}{% block body %}<h1>FPO & collective selling</h1><p class="sub">Create a simple group and record member produce contributions for aggregation. This prototype records group quantities; it does not create a legally registered FPO.</p><section class="panel"><h2>Create a producer group</h2><form method="post" class="formgrid"><div><label>Group name</label><input name="group_name" required placeholder="e.g. Kolar Tomato Producers"></div><div><label>District</label><input name="district" value="{{user.location}}" required></div><div class="full"><button>Create group</button></div></form></section>{% for g in groups %}<section class="panel"><h2>{{g.name}}</h2><p class="muted">District: {{g.district}} · Members: {{g.members}} · Aggregated quantity: {{g.total_qty}} quintals</p><form method="post" action="/fpo/{{g.id}}/contribute" class="formgrid"><div><label>Crop</label><select name="crop">{% for c in crops %}<option>{{c}}</option>{% endfor %}</select></div><div><label>Quantity (quintals)</label><input name="quantity" type="number" min="0.1" step="0.1" required></div><div><label>Quality / grade</label><input name="quality" placeholder="Grade A / FAQ"></div><div><label>Collection location</label><input name="location" value="{{user.location}}"></div><div class="full"><button>Add my contribution</button></div></form><h3>Contributions</h3>{% for c in g.contributions %}<p>{{c.farmer}} · {{c.crop}} · {{c.quantity}} q · {{c.quality}} · {{c.location}}</p>{% else %}<p class="muted">No contributions recorded yet.</p>{% endfor %}<form method="post" action="/fpo/{{g.id}}/publish" class="formgrid"><div><label>Crop to publish</label><select name="crop">{% for c in crops %}<option>{{c}}</option>{% endfor %}</select></div><div><label>Expected selling price ₹/quintal</label><input name="price" type="number" min="1" required></div><div><label>Quality</label><input name="quality" placeholder="Grade A / FAQ"></div><div><label>Collection location</label><input name="location" value="{{g.district}}"></div><div class="full"><button>Publish aggregated crop lot</button></div></form></section>{% else %}<div class="empty">No producer groups created yet.</div>{% endfor %}<section class="panel"><h2>Find producer groups</h2>{% for g in available %}<div class="card"><b>{{g.name}}</b> · {{g.district}} · {{g.members}} members<form method="post" action="/fpo/{{g.id}}/join"><button class="alt">Join group</button></form></div>{% else %}<p class="muted">No other groups are available.</p>{% endfor %}</section>{% endblock %}'''
VERIFY_PAGE=r'''{% extends 'base' %}{% block body %}<section class="panel" style="max-width:700px;margin:auto"><h1>Buyer verification</h1><p class="sub">Verification is reviewed by the AgriLink administrator. Until approval, your profile is shown as unverified.</p><p>Current status: <span class="badge {{'warn' if status!='verified' else ''}}">{{status|title}}</span></p><form method="post"><label>Business type</label><select name="business_type"><option>Wholesaler / trader</option><option>Processor</option><option>Retailer</option><option>Hotel / restaurant</option><option>Institutional buyer</option><option>Other</option></select><label>Business details / registration reference (do not enter sensitive IDs)</label><textarea name="note" rows="4" placeholder="Business name, public website, town, type of procurement"></textarea><button>Submit for review</button></form></section>{% endblock %}'''


@app.route('/matches')
@login_required('farmer')
def smart_matches():
    u=current(); listings=q("SELECT * FROM listings WHERE farmer_id=? AND status='active'",(u['id'],)); out=[]
    reqs=q("SELECT r.*,u.name buyer,COALESCE(v.status,'unverified') verification FROM buyer_requirements r JOIN users u ON u.id=r.buyer_id LEFT JOIN buyer_verification v ON v.user_id=u.id WHERE r.status='active'")
    for l in listings:
        for r in reqs:
            if l['crop'].lower()!=r['crop'].lower(): continue
            score=55
            if not r['quality'] or not l['quality'] or r['quality'].lower() in l['quality'].lower(): score+=20
            elif r['quality'].lower() not in ('any','flexible'): score-=15
            if l['quantity']>=r['quantity']: score+=15
            else: score+=int(15*l['quantity']/max(r['quantity'],0.1))
            if r['location'] and l['location'] and any(x in l['location'].lower() for x in r['location'].lower().split()): score+=10
            out.append(dict(crop=l['crop'],quantity=l['quantity'],buyer=r['buyer'],location=r['location'],quality=r['quality'],target_price=r['target_price'],notes=r['notes'],verification=r['verification'],score=max(0,min(100,score))))
    out.sort(key=lambda x:x['score'],reverse=True)
    return render_template_string(MATCHES_PAGE,title='Buyer matches',matches=out)

# Approximate Karnataka district-headquarter coordinates (latitude, longitude).
# These are for indicative distance estimation only, not road navigation.
DISTRICT_COORDS={
 'Bagalkot':(16.18,75.70),'Ballari':(15.14,76.92),'Belagavi':(15.85,74.50),'Bengaluru':(12.97,77.59),'Bengaluru Rural':(13.29,77.54),'Bengaluru South':(12.97,77.59),'Bidar':(17.91,77.52),'Chamarajanagar':(11.92,76.94),'Chikkaballapur':(13.44,78.06),'Chikkamagaluru':(13.32,75.77),'Chitradurga':(14.23,76.40),'Dakshina Kannada':(12.87,74.88),'Davanagere':(14.47,75.92),'Dharwad':(15.46,75.01),'Gadag':(15.43,75.63),'Hassan':(13.00,76.10),'Haveri':(14.79,75.40),'Kalaburagi':(17.33,76.83),'Kodagu':(12.42,75.74),'Kolar':(13.14,78.13),'Koppal':(15.35,76.15),'Mandya':(12.52,76.90),'Mysuru':(12.30,76.65),'Raichur':(16.21,77.36),'Ramanagara':(12.72,77.28),'Shivamogga':(13.93,75.57),'Tumakuru':(13.34,77.10),'Udupi':(13.34,74.75),'Uttara Kannada':(14.80,74.13),'Vijayapura':(16.83,75.71),'Vijayanagara':(15.27,76.39),'Yadgir':(16.77,77.14)
}
def district_key(name):
    n=(name or '').strip().lower()
    aliases={'mysore':'Mysuru','shimoga':'Shivamogga','bellary':'Ballari','belgaum':'Belagavi','gulbarga':'Kalaburagi','dakshina kannada':'Dakshina Kannada','uttara kannada':'Uttara Kannada','davanagere':'Davanagere','davangere':'Davanagere','chickballapur':'Chikkaballapur','chikmagalur':'Chikkamagaluru'}
    for k,v in aliases.items():
        if n==k:return v
    for k in DISTRICT_COORDS:
        if n==k.lower():return k
    return None
def approx_road_km(origin,destination):
    import math
    a,b=district_key(origin),district_key(destination)
    if not a or not b:return None
    lat1,lon1=map(math.radians,DISTRICT_COORDS[a]); lat2,lon2=map(math.radians,DISTRICT_COORDS[b])
    dlat=lat2-lat1; dlon=lon2-lon1
    h=math.sin(dlat/2)**2+math.cos(lat1)*math.cos(lat2)*math.sin(dlon/2)**2
    straight=6371*2*math.asin(math.sqrt(h))
    return round(straight*1.25,1) # indicative road-distance factor only

@app.route('/recommendations',methods=['GET','POST'])
@login_required('farmer')
def recommendations():
    u=current(); crop=request.values.get('crop','Tomato')
    try:
        quantity=float(request.values.get('quantity','10')); loss=float(request.values.get('loss','2'))
        transport_raw=request.values.get('transport_rate','').strip(); handling_raw=request.values.get('handling_rate','').strip(); local_raw=request.values.get('local_distance','').strip()
        transport_rate=float(transport_raw) if transport_raw else None; handling_rate=float(handling_raw) if handling_raw else None; local_distance=float(local_raw) if local_raw else None
        if quantity<=0 or not 0<=loss<=100 or (transport_rate is not None and transport_rate<0) or (handling_rate is not None and handling_rate<0) or (local_distance is not None and local_distance<0): raise ValueError
    except (TypeError,ValueError):
        quantity,loss,transport_rate,handling_rate,local_distance=10,2,None,None,None
    districts=[r['district'] for r in q('SELECT DISTINCT district FROM market_prices ORDER BY district')]
    origin=request.values.get('origin_district',u['location'] or '')
    if origin not in districts: origin=next((d for d in districts if district_key(d)==district_key(u['location'])), '')
    crops_list=[r['commodity'] for r in q('SELECT DISTINCT commodity FROM market_prices ORDER BY commodity')]
    if crop not in crops_list and crops_list: crop=crops_list[0]
    rows=q('SELECT * FROM market_prices WHERE commodity=? ORDER BY arrival_date DESC,id DESC',(crop,)); latest={}
    # Keep the latest observation for each market + variety + grade so comparisons are like-for-like.
    for row in rows:
        key=(row['district'].strip().lower(),row['market'].strip().lower(),(row['variety'] or '').strip().lower(),(row['grade'] or '').strip().lower())
        if key not in latest: latest[key]=row
    # Compare only a variety/grade combination represented in at least two markets.
    pair_markets={}
    for row in latest.values():
        pair=((row['variety'] or '').strip().lower(),(row['grade'] or '').strip().lower())
        pair_markets.setdefault(pair,set()).add((row['district'].strip().lower(),row['market'].strip().lower()))
    comparable_pair=max((pair for pair,markets_for_pair in pair_markets.items() if len(markets_for_pair)>=2),key=lambda pair:len(pair_markets[pair]),default=None)
    comparable_rows=[row for row in latest.values() if comparable_pair is not None and ((row['variety'] or '').strip().lower(),(row['grade'] or '').strip().lower())==comparable_pair]
    results=[]; today=datetime.utcnow().date()
    for row in comparable_rows:
        try: age=(today-datetime.strptime(row['arrival_date'],'%Y-%m-%d').date()).days
        except (TypeError,ValueError): age=None
        dist=local_distance if district_key(origin) and district_key(origin)==district_key(row['district']) else approx_road_km(origin,row['district'])
        results.append(dict(id=row['id'],market=row['market'],district=row['district'],variety=row['variety'] or 'Not specified',grade=row['grade'] or 'Not specified',price=float(row['modal_price']),date=display_date(row['arrival_date']),age_days=age,distance_km=dist))
    ranked=[]; error=None; recommendation=None; recommendation_note=''; outlier_note=''
    if not results:error='No comparable variety and grade are currently available in at least two markets for this crop. Choose another crop or refresh the dataset.'
    elif request.method=='POST':
        if transport_rate is None or handling_rate is None or local_distance is None or not origin:
            error='Choose your district and enter your transport rate, storage/handling rate, and approximate local-market distance once to calculate a responsible estimate.'
        else:
            saleable=quantity*(1-loss/100)
            for r in results:
                if r['distance_km'] is None: continue
                r['transport']=r['distance_km']*transport_rate*saleable
                r['handling']=handling_rate*saleable
                r['saleable']=saleable; r['gross']=saleable*r['price']; r['net']=r['gross']-r['transport']-r['handling']
            ranked=sorted([r for r in results if r.get('net') is not None],key=lambda x:(0 if x['age_days'] is not None and 0<=x['age_days']<=7 else 1,-x['net'],x['market']))
            import statistics
            med=statistics.median([r['price'] for r in ranked]) if len(ranked)>=4 else None
            for r in ranked: r['unusual']=bool(med and r['price']>1.5*med)
            fresh=[r for r in ranked if r['age_days'] is not None and 0<=r['age_days']<=7]
            if len(ranked)<2: recommendation_note='Fewer than two markets have supported district-distance estimates. No winner is shown.'
            elif len(fresh)<2: recommendation_note='Fewer than two markets have observations dated within the last 7 days. Refresh market data before relying on a comparison.'
            else:
                trusted=sorted([r for r in fresh if not r['unusual']],key=lambda x:(-x['net'],x['market']))
                flagged=sorted([r for r in fresh if r['unusual']],key=lambda x:(-x['net'],x['market']))
                if trusted: recommendation=trusted[0]
                else: recommendation_note='Every compared market has a price that looks unusually high compared with the others. Confirm prices with the APMC before choosing.'
                if flagged and (not trusted or flagged[0]['net']>trusted[0]['net']):
                    f0=flagged[0]; extra=(f0['net']-trusted[0]['net']) if trusted else None
                    outlier_note='%s shows Rs %.0f per quintal, about %.1f times the usual Rs %.0f in the other markets, so it was not used for the recommendation.%s Confirm the price with the APMC before travelling there.'%(f0['market'],f0['price'],f0['price']/med,med,(' If that price is correct you would keep about Rs %.0f more there.'%extra) if extra else '')
            if len(ranked)<len(results): error='Some markets were excluded because their district name could not be matched to the built-in district-centre estimates. No cost has been invented for those markets.'
    return render_template_string(RECOMMEND_PAGE,title='Smart recommendation',crops_list=crops_list,crop=crop,quantity=quantity,loss=loss,results=results,ranked=ranked,recommendation=recommendation,recommendation_note=recommendation_note,outlier_note=outlier_note,error=error,districts=districts,origin_district=origin,transport_rate=transport_rate,handling_rate=handling_rate,local_distance=local_distance)

@app.route('/fpo',methods=['GET','POST'])
@login_required('farmer')
def fpo():
    u=current()
    if request.method=='POST':
        name=request.form.get('group_name','').strip(); district=request.form.get('district','').strip()
        if not name or not district: flash('Enter a group name and district.')
        else:
            c=db(); cur=c.execute('INSERT INTO fpo_groups(name,leader_id,district) VALUES(?,?,?)',(name,u['id'],district)); gid=cur.lastrowid; c.execute('INSERT INTO fpo_members(group_id,farmer_id) VALUES(?,?)',(gid,u['id'])); c.commit(); c.close(); flash('Producer group created.'); return redirect('/fpo')
    groups=q('SELECT g.*,COUNT(DISTINCT m.farmer_id) members,COALESCE(SUM(c.quantity),0) total_qty FROM fpo_groups g JOIN fpo_members m ON m.group_id=g.id LEFT JOIN fpo_contributions c ON c.group_id=g.id WHERE g.leader_id=? OR g.id IN (SELECT group_id FROM fpo_members WHERE farmer_id=?) GROUP BY g.id',(u['id'],u['id']))
    data=[]
    for g in groups:
        d=dict(g); d['contributions']=q('SELECT c.*,u.name farmer FROM fpo_contributions c JOIN users u ON u.id=c.farmer_id WHERE c.group_id=? ORDER BY c.id DESC',(g['id'],)); data.append(d)
    available=q('SELECT g.*,COUNT(m.id) members FROM fpo_groups g LEFT JOIN fpo_members m ON m.group_id=g.id WHERE g.id NOT IN (SELECT group_id FROM fpo_members WHERE farmer_id=?) GROUP BY g.id',(u['id'],)); return render_template_string(FPO_PAGE,title='FPO aggregation',groups=data,available=available)

@app.route('/fpo/<int:gid>/contribute',methods=['POST'])
@login_required('farmer')
def fpo_contribute(gid):
    u=current(); member=q('SELECT id FROM fpo_members WHERE group_id=? AND farmer_id=?',(gid,u['id']),True)
    if not member: return 'You are not a member of this group',403
    try: qty=float(request.form.get('quantity','0'))
    except ValueError: qty=0
    if qty<=0: flash('Enter a valid contribution quantity.')
    else: q('INSERT INTO fpo_contributions(group_id,farmer_id,crop,quantity,quality,location) VALUES(?,?,?,?,?,?)',(gid,u['id'],request.form.get('crop',''),qty,request.form.get('quality',''),request.form.get('location',''))); flash('Contribution recorded.')
    return redirect('/fpo')

@app.route('/fpo/<int:gid>/publish',methods=['POST'])
@login_required('farmer')
def fpo_publish(gid):
    u=current(); member=q('SELECT id FROM fpo_members WHERE group_id=? AND farmer_id=?',(gid,u['id']),True)
    if not member: return 'You are not a member of this group',403
    crop=request.form.get('crop','').strip()
    try: price=float(request.form.get('price','0'))
    except ValueError: price=0
    group=q('SELECT * FROM fpo_groups WHERE id=?',(gid,),True)
    total=q('SELECT COALESCE(SUM(quantity),0) n FROM fpo_contributions WHERE group_id=? AND crop=? AND published=0',(gid,crop),True)['n']
    if not group or total<=0 or price<=0:
        flash('Add member contributions for this crop and enter a valid price before publishing.')
    else:
        q('INSERT INTO listings(farmer_id,crop,quantity,quality,location,price,description) VALUES(?,?,?,?,?,?,?)',(group['leader_id'],crop,total,request.form.get('quality',''),request.form.get('location',group['district']),price,f'Collective lot from {group["name"]}; aggregated member contributions.'))
        q('UPDATE fpo_contributions SET published=1 WHERE group_id=? AND crop=? AND published=0',(gid,crop)); flash(f'Collective {crop} lot published with {total:g} quintals.')
    return redirect('/fpo')

@app.route('/fpo/<int:gid>/join',methods=['POST'])
@login_required('farmer')
def fpo_join(gid):
    if not q('SELECT id FROM fpo_groups WHERE id=?',(gid,),True): return 'Group not found',404
    if not q('SELECT id FROM fpo_members WHERE group_id=? AND farmer_id=?',(gid,current()['id']),True):
        q('INSERT INTO fpo_members(group_id,farmer_id) VALUES(?,?)',(gid,current()['id'])); flash('You joined the producer group. You can now record your contribution.')
    return redirect('/fpo')

@app.route('/buyer-verification',methods=['GET','POST'])
@login_required('buyer')
def buyer_verification():
    u=current(); row=q('SELECT * FROM buyer_verification WHERE user_id=?',(u['id'],),True)
    if request.method=='POST':
        q('INSERT INTO buyer_verification(user_id,status,note) VALUES(?,?,?) ON CONFLICT(user_id) DO UPDATE SET status="pending",note=excluded.note,updated_at=CURRENT_TIMESTAMP',(u['id'],'pending',request.form.get('business_type','')+' | '+request.form.get('note','').strip())); flash('Verification details submitted for admin review.'); return redirect('/buyer-verification')
    status=row['status'] if row else 'not submitted'
    return render_template_string(VERIFY_PAGE,title='Buyer verification',status=status)

@app.route('/admin/buyer-verification/<int:uid>',methods=['POST'])
@login_required('admin')
def admin_buyer_verification(uid):
    status=request.form.get('status')
    if status not in ('pending','verified','rejected'): return 'Invalid status',400
    q('INSERT INTO buyer_verification(user_id,status) VALUES(?,?) ON CONFLICT(user_id) DO UPDATE SET status=excluded.status,updated_at=CURRENT_TIMESTAMP',(uid,status)); flash('Buyer verification status updated.'); return redirect('/admin')




PRICE_ALERT_PAGE=r'''{% extends 'base' %}{% block body %}<h1>Price alerts · ಬೆಲೆ ಎಚ್ಚರಿಕೆಗಳು</h1><p class="sub">Set a target price for a crop. AgriLink checks stored mandi observations when you open this page; it does not send SMS or guarantee live alerts.</p><section class="panel"><h2>Create an alert</h2><form method="post" class="formgrid"><div><label>Crop / commodity</label><select name="commodity" required>{% for c in crops_list %}<option>{{c}}</option>{% endfor %}</select></div><div><label>District (optional)</label><select name="district"><option value="">Any Karnataka district</option>{% for d in districts %}<option>{{d}}</option>{% endfor %}</select></div><div><label>Target price (₹/quintal)</label><input name="target_price" type="number" min="1" step="1" required></div><div><label>Alert when modal price is</label><select name="direction"><option value="above">At or above target</option><option value="below">At or below target</option></select></div><div class="full"><button>Create price alert</button></div></form></section><section class="panel"><h2>Your alerts</h2>{% for a in alerts %}<div class="card"><b>{{a.commodity}}</b> · {{a.district or 'All districts'}} · ₹{{a.target_price}}/q · {{'At/above' if a.direction=='above' else 'At/below'}} target<br>{% if a.hit %}<span class="badge">Target met: {{a.hit.market}} (₹{{a.hit.modal_price}}/q, {{display_date(a.hit.arrival_date)}})</span>{% else %}<span class="badge warn">No matching stored price yet</span>{% endif %}<form method="post" action="/price-alerts/{{a.id}}/delete"><button class="danger">Delete alert</button></form></div>{% else %}<p class="muted">No alerts created yet.</p>{% endfor %}</section><p class="data-disclaimer">ಕನ್ನಡ: ಬೆಳೆ ಮತ್ತು ಗುರಿ ಬೆಲೆಯನ್ನು ಆಯ್ಕೆಮಾಡಿ. ಸಂಗ್ರಹಿಸಿದ ಮಾರುಕಟ್ಟೆ ದರಗಳನ್ನು ಈ ಪುಟ ತೆರೆದಾಗ ಪರಿಶೀಲಿಸಲಾಗುತ್ತದೆ. SMS ಸೂಚನೆಗಳನ್ನು ಕಳುಹಿಸಲಾಗುವುದಿಲ್ಲ.</p>{% endblock %}'''

SALES_PAGE=r'''{% extends 'base' %}{% block body %}<h1>Sales history · ಮಾರಾಟದ ಇತಿಹಾಸ</h1><p class="sub">Completed transactions confirmed in AgriLink. Pending, rejected or incomplete offers are not counted as completed sales.</p><section class="panel"><div class="cards"><div class="card"><span class="muted">Completed transactions</span><div class="metric">{{summary.count}}</div></div><div class="card"><span class="muted">Total quantity</span><div class="metric">{{'%.1f'|format(summary.quantity)}} q</div></div><div class="card"><span class="muted">Recorded sale value</span><div class="metric">₹{{'{:,.0f}'.format(summary.value)}}</div></div></div><div class="tablewrap"><table><tr><th>Completed on</th><th>Crop</th><th>Quantity</th><th>Price / q</th><th>Recorded value</th><th>Buyer</th></tr>{% for r in rows %}<tr><td>{{r.completed_at or r.created_at}}</td><td>{{r.crop}}</td><td>{{r.quantity}} q</td><td>₹{{r.price}}</td><td>₹{{'{:,.0f}'.format(r.quantity*r.price)}}</td><td>{{r.buyer}}</td></tr>{% else %}<tr><td colspan="6">No completed transactions yet. Complete an accepted offer to build your sales history.</td></tr>{% endfor %}</table></div><p class="data-disclaimer">This is the agreed offer value recorded by the app, not verified payment receipt or audited income. AgriLink does not process payments.</p><p>ಕನ್ನಡ: ಪೂರ್ಣಗೊಂಡ ವ್ಯವಹಾರಗಳ ಪ್ರಮಾಣ ಮತ್ತು ದಾಖಲಾದ ಮಾರಾಟ ಮೌಲ್ಯವನ್ನು ಇಲ್ಲಿ ವೀಕ್ಷಿಸಿ.</p></section>{% endblock %}'''

TRANSPORT_PAGE=r'''{% extends 'base' %}{% block body %}<h1>Transport cost estimator · ಸಾಗಣೆ ವೆಚ್ಚ ಅಂದಾಜು</h1><p class="sub">Estimate transport from your own distance and rate inputs. The app does not fetch road distance or carrier quotations.</p><section class="panel"><form method="get" class="formgrid"><div><label>One-way distance (km)</label><input name="distance" type="number" min="0" step="0.1" value="{{distance}}" required></div><div><label>Transport rate (₹ per vehicle-km)</label><input name="rate" type="number" min="0" step="0.1" value="{{rate}}" required></div><div><label>Number of trips</label><input name="trips" type="number" min="1" step="1" value="{{trips}}" required></div><div><label>Additional loading / unloading (₹)</label><input name="handling" type="number" min="0" step="1" value="{{handling}}"></div><div class="full"><button>Estimate transport cost</button></div></form></section>{% if estimate is not none %}<section class="panel"><h2>Estimated transport cost</h2><div class="price">₹{{'{:,.2f}'.format(estimate)}}</div><p>{{distance}} km × {{rate}} ₹/vehicle-km × {{trips}} trip(s) + ₹{{handling}} handling</p><p class="muted">Confirm whether the carrier rate includes return travel, tolls, waiting, loading and taxes. Avoid double-counting items already included in the quote.</p></section>{% endif %}<p>ಕನ್ನಡ: ದೂರ, ವಾಹನದ ದರ ಮತ್ತು ಪ್ರಯಾಣಗಳ ಸಂಖ್ಯೆಯನ್ನು ನಮೂದಿಸಿ ಸಾಗಣೆ ವೆಚ್ಚವನ್ನು ಅಂದಾಜಿಸಿ.</p>{% endblock %}'''

app.jinja_loader=__import__('jinja2').DictLoader({'base':BASE,'login':LOGIN,'register':REGISTER,'dash':DASH,'markets':MARKETS,'listings':LISTINGS,'offer':OFFER,'requirements':REQUIREMENTS,'offers':OFFERS,'calc':CALC,'admin':ADMIN,'report':REPORT,'matches':MATCHES_PAGE,'recommend':RECOMMEND_PAGE,'fpo':FPO_PAGE,'verify':VERIFY_PAGE,'price_alerts':PRICE_ALERT_PAGE,'sales_history':SALES_PAGE,'transport_estimator':TRANSPORT_PAGE})

@app.route('/price-alerts',methods=['GET','POST'])
@login_required('farmer')
def price_alerts():
    u=current()
    if request.method=='POST':
        try: target=float(request.form.get('target_price','0'))
        except ValueError: target=0
        direction=request.form.get('direction','above'); commodity=request.form.get('commodity','').strip(); district=request.form.get('district','').strip()
        valid=q('SELECT commodity FROM market_prices WHERE commodity=? LIMIT 1',(commodity,),True)
        if target<=0 or direction not in ('above','below') or not valid: flash('Enter a valid crop, target price and direction.')
        else: q('INSERT INTO price_alerts(farmer_id,commodity,district,target_price,direction) VALUES(?,?,?,?,?)',(u['id'],commodity,district,target,direction)); flash('Price alert created.'); return redirect('/price-alerts')
    crops_list=[r['commodity'] for r in q('SELECT DISTINCT commodity FROM market_prices ORDER BY commodity')]
    districts=[r['district'] for r in q('SELECT DISTINCT district FROM market_prices ORDER BY district')]
    alerts=[]
    for a in q('SELECT * FROM price_alerts WHERE farmer_id=? AND active=1 ORDER BY id DESC',(u['id'],)):
        cond='>=' if a['direction']=='above' else '<='
        sql='''SELECT mp.* FROM market_prices mp WHERE mp.commodity=? AND (?="" OR mp.district=?) AND mp.arrival_date=(SELECT MAX(x.arrival_date) FROM market_prices x WHERE x.commodity=mp.commodity AND x.district=mp.district AND x.market=mp.market AND x.variety=mp.variety AND x.grade=mp.grade) ORDER BY mp.arrival_date DESC'''
        candidates=q(sql,(a['commodity'],a['district'],a['district']))
        hit=next((r for r in candidates if (float(r['modal_price']) >= float(a['target_price']) if a['direction']=='above' else float(r['modal_price']) <= float(a['target_price']))),None)
        d=dict(a); d['hit']=hit; alerts.append(d)
    return render_template_string(PRICE_ALERT_PAGE,title='Price alerts',alerts=alerts,crops_list=crops_list,districts=districts)

@app.route('/price-alerts/<int:aid>/delete',methods=['POST'])
@login_required('farmer')
def delete_price_alert(aid):
    q('DELETE FROM price_alerts WHERE id=? AND farmer_id=?',(aid,current()['id'])); flash('Price alert deleted.'); return redirect('/price-alerts')

@app.route('/sales-history')
@login_required('farmer')
def sales_history():
    u=current(); rows=q('SELECT o.*,l.crop,b.name buyer FROM offers o JOIN listings l ON l.id=o.listing_id JOIN users b ON b.id=o.buyer_id WHERE l.farmer_id=? AND o.status="accepted" AND o.transaction_status="completed" ORDER BY COALESCE(o.completed_at,o.created_at) DESC',(u['id'],))
    summary={'count':len(rows),'quantity':sum(float(r['quantity']) for r in rows),'value':sum(float(r['quantity'])*float(r['price']) for r in rows)}
    return render_template_string(SALES_PAGE,title='Sales history',rows=rows,summary=summary)

@app.route('/transport-estimator')
@login_required('farmer')
def transport_estimator():
    try:
        distance=max(0,float(request.args.get('distance','0'))); rate=max(0,float(request.args.get('rate','0'))); trips=max(1,int(request.args.get('trips','1'))); handling=max(0,float(request.args.get('handling','0')))
        estimate=distance*rate*trips+handling if request.args else None
    except ValueError:
        distance,rate,trips,handling,estimate=0,0,1,0,None; flash('Please enter valid non-negative values.')
    return render_template_string(TRANSPORT_PAGE,title='Transport estimator',distance=distance,rate=rate,trips=trips,handling=handling,estimate=estimate)

@app.route('/health')
def health():return {'status':'ok','service':'AgriLink'}
if __name__=='__main__':app.run(host='0.0.0.0',port=int(os.getenv('PORT',5000)),debug=False)
