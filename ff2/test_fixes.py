"""Run with:  python test_fixes.py    (uses a temporary copy of the database)"""
import os, shutil, tempfile
d=tempfile.mkdtemp(); shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)),'agrilink.db'),os.path.join(d,'t.db'))
os.environ.update(DATABASE_PATH=os.path.join(d,'t.db'),SECRET_KEY='test')
import app as A
def client(e,p):
    c=A.app.test_client(); c.post('/login',data={'email':e,'password':p}); return c
F=('farmer.ravi@agrilink.demo','Farmer@123');B1=('buyer.freshcart@agrilink.demo','Buyer@123');B2=('buyer.metro@agrilink.demo','Buyer@123')
cf,c1,c2=client(*F),client(*B1),client(*B2); R=[]
def ok(name,cond): print('PASS ' if cond else 'FAIL ',name); R.append(bool(cond))
def lot(q): cf.post('/listings',data=dict(crop='Tomato',quantity=str(q),price='2000',quality='Grade A',location='Kolar')); return A.q('SELECT id FROM listings ORDER BY id DESC',one=True)['id']
def offer(c,l,q): c.post(f'/offer/{l}',data=dict(quantity=str(q),price='1900')); return A.q('SELECT id FROM offers ORDER BY id DESC',one=True)['id']
st=lambda o:A.q('SELECT status s FROM offers WHERE id=?',(o,),True)['s']
res=lambda l:A.q('SELECT reserved_quantity r FROM listings WHERE id=?',(l,),True)['r']
acc=lambda o:cf.post(f'/offer-action/{o}/accepted')
# ---- fix 1: offer acceptance
l=lot(100); a=offer(c1,l,30); b=offer(c2,l,30); acc(a); acc(b)
ok('30q + 30q on a 100q lot: both can be accepted (reserved 60)',st(a)=='accepted' and st(b)=='accepted' and res(l)==60)
l=lot(100); a=offer(c1,l,60); b=offer(c2,l,30); acc(a)
ok('accepting 60q keeps a 30q offer pending (40q remain)',st(b)=='pending' and res(l)==60)
acc(b); ok('...and that 30q offer can then be accepted (reserved 90)',st(b)=='accepted' and res(l)==90)
l=lot(100); a=offer(c1,l,60); b=offer(c2,l,50); acc(a)
ok('a 50q offer that no longer fits (only 40q remain) is rejected automatically',st(b)=='rejected')
l=lot(100); a=offer(c1,l,60); b=offer(c2,l,60); acc(a); acc(b)
ok('cannot oversell: second 60q offer is not accepted, reserved stays 60',st(b)!='accepted' and res(l)==60)
l=lot(100); a=offer(c1,l,60); b=offer(c2,l,40); acc(a); acc(b)
ok('60q + 40q fill the lot exactly (reserved 100)',st(a)=='accepted' and st(b)=='accepted' and res(l)==100)
ok('a fully reserved lot cannot receive new offers',c1.post(f'/offer/{l}',data=dict(quantity='1',price='1900')).status_code==404)
l=lot(80); a=offer(c1,l,80); acc(a); ok('one offer for the whole lot can be accepted',st(a)=='accepted' and res(l)==80)
# ---- fix 2: unusually high prices
CAP={}; orig=A.render_template_string; A.render_template_string=lambda t,**kw:(CAP.update(kw),orig(t,**kw))[1]
for crop in ('Tomato','Onion','Potato'):
    cf.post('/recommendations',data=dict(crop=crop,quantity='10',loss='5',origin_district='Kolar',transport_rate='1.2',handling_rate='25',local_distance='8'))
    rk,rec=CAP['ranked'],CAP['recommendation']
    maths=all(abs((10*.95)*r['price']-r['distance_km']*1.2*(10*.95)-25*(10*.95)-r['net'])<0.01 for r in rk)
    ok(f'{crop}: net-return maths unchanged and the recommended market is never a flagged one',maths and (rec is None or not rec['unusual']))
    print('      ',crop,'->',rec['market'] if rec else None,'| flagged:',[r['market'] for r in rk if r['unusual']])
cf.post('/recommendations',data=dict(crop='Tomato',quantity='10',loss='5',origin_district='Kolar',transport_rate='1.2',handling_rate='25',local_distance='8'))
page=cf.post('/recommendations',data=dict(crop='Tomato',quantity='10',loss='5',origin_district='Kolar',transport_rate='1.2',handling_rate='25',local_distance='8')).get_data(as_text=True)
ok('Nanjangud tomato (Rs 4,166, 2.1x median) is flagged and not recommended',CAP['recommendation']['market']!='Nanjangud APMC' and 'Nanjangud' in CAP['outlier_note'])
ok('the page shows the "check price" label and the explanation','check price' in page and 'Check this price first' in page and 'not used for the recommendation' in page)
print('\n%d of %d checks passed'%(sum(R),len(R)))
