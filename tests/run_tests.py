import csv,pathlib
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parent.parent
res=[];log=[]
def book(p,i,s,sl,t):
    p.fill('#booking_id',i)
    for k,v in (('service',s),('slot',sl),('technician',t)): p.select_option('#'+k,v)
    p.click('#save')
with sync_playwright() as pw:
    br=pw.chromium.launch();ctx=br.new_context(viewport={'width':390,'height':760});p=ctx.new_page()
    errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
    p.goto((root/'output/index.html').as_uri())
    def state(): return f"msg='{p.inner_text('#msg')}', bookings={p.inner_text('#bn')}, queued={p.inner_text('#qn')}"
    def check(tid,name,expected,msg,b,q):
        ok=p.inner_text('#msg')==msg and p.inner_text('#bn')==str(b) and p.inner_text('#qn')==str(q)
        shot=f'evidence/{tid}.png';p.screenshot(path=str(root/shot))
        res.append([tid,name,expected,state(),'PASS' if ok else 'FAIL',shot]);log.append(f"{tid} {res[-1][4]} {state()}")
    def reset(): p.click('#reset')
    book(p,'BOOKING-0025','Repair','14:00','Tech-B')
    check('T01','Normal input','Booked; 25 bookings','Booked BOOKING-0025',25,0)
    reset();p.fill('#booking_id','BOOKING-0025');p.click('#save')
    check('T02','Missing or empty input','Rejected, missing fields named','Missing: service, slot, technician',24,0)
    reset();book(p,'BOOKING-0025','Repair','09:00','Tech-B')
    check('T03','Constraint violation: busy technician','Rejected','Tech-B already has an active booking at 09:00',24,0)
    reset();book(p,'abc','Repair','14:00','Tech-B')
    check('T04','Invalid ID format','Rejected','Booking ID must look like BOOKING-0001',24,0)
    reset();book(p,'BOOKING-0001','Repair','14:00','Tech-B')
    check('T05','Duplicate ID','Rejected','Duplicate booking ID',24,0)
    reset();p.click('#toggle');book(p,'BOOKING-0025','Repair','14:00','Tech-B')
    check('T06','Offline booking (simulated)','Queued, not added','Queued BOOKING-0025',24,1)
    p.reload()
    check('T07','Queue survives reload','Synced on reload (online); 25 bookings, 0 queued','Synced 1, failed 0',25,0)
    reset();p.click('#toggle');book(p,'BOOKING-0025','Repair','14:00','Tech-B');p.click('#toggle')
    check('T08','Reconnect sync (simulated)','Queued booking added','Synced 1, failed 0',25,0)
    reset();ctx.set_offline(True);p.wait_for_timeout(200);book(p,'BOOKING-0025','Repair','14:00','Tech-B')
    check('T09','Browser network offline','Queued, not added','Queued BOOKING-0025',24,1)
    ctx.set_offline(False);p.wait_for_timeout(200)
    check('T10','Browser network restored','Auto sync','Synced 1, failed 0',25,0)
    br.close()
log.append(f"page errors: {errors}")
with open(root/'output/validation-results.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow('test_id,test_case,expected,observed,pass_fail,evidence'.split(','));w.writerows(res)
(root/'evidence/test-log.txt').write_text('\n'.join(log)+'\n');print('\n'.join(log))
