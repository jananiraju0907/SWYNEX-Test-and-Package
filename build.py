import csv,json
rows=list(csv.DictReader(open('input/practice-data.csv')))
html='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Field Service Booking - Demo</title><style>
body{font-family:system-ui,sans-serif;margin:0 auto;max-width:640px;padding:12px;color:#172033;background:#fff}
input,select,button{font:inherit;width:100%;box-sizing:border-box;padding:9px;margin:3px 0 9px}
button{background:#2563c9;color:#fff;border:0;border-radius:6px}
#net,#msg{padding:9px;border-radius:6px;background:#e7f5ea}#net.off,#msg.err{background:#fde8e8}
.wrap{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:13px}td,th{border:1px solid #ccd;padding:4px;text-align:left}
</style><h2>Field Service Booking</h2><p><small>Synthetic practice data only</small></p>
<div id="net"></div><button id="toggle">Simulate offline / online</button>
<label>Booking ID<input id="booking_id"></label><label>Service<select id="service"></select></label>
<label>Slot<select id="slot"></select></label><label>Technician<select id="technician"></select></label>
<button id="save">Book</button><div id="msg">Ready</div>
<h3>Queued offline (<span id="qn">0</span>)</h3><div class="wrap"><table id="queue"></table></div>
<h3>Bookings (<span id="bn"></span>)</h3><div class="wrap"><table id="list"></table></div>
<button id="reset">Reset demo</button>
<script>
const SEED=__DATA__, F=["booking_id","service","slot","status","technician"];
const OPT={service:["Installation","Repair","Consultation"],slot:["09:00","10:30","14:00"],technician:["Tech-A","Tech-B","Tech-C"]};
const $=id=>document.getElementById(id);
let bookings=[...SEED],queue=[],simOff=false;
try{const s=JSON.parse(localStorage.getItem("fsb"));if(s){bookings=s.bookings;queue=s.queue}}catch(e){}
const offline=()=>simOff||!navigator.onLine;
const keep=()=>{try{localStorage.setItem("fsb",JSON.stringify({bookings,queue}))}catch(e){}};
function validate(b,others){
 const miss=["booking_id","service","slot","technician"].filter(k=>!b[k]);
 if(miss.length)return "Missing: "+miss.join(", ");
 if(!/^BOOKING-\\d{4}$/.test(b.booking_id))return "Booking ID must look like BOOKING-0001";
 for(const k in OPT)if(!OPT[k].includes(b[k]))return "Invalid "+k;
 if(others.some(o=>o.booking_id===b.booking_id))return "Duplicate booking ID";
 if(others.some(o=>o.status!=="closed"&&o.technician===b.technician&&o.slot===b.slot))return b.technician+" already has an active booking at "+b.slot;
 return "";
}
const clearForm=()=>{for(const k in OPT)$(k).value=""};
const say=(t,err)=>{$("msg").textContent=t;$("msg").className=err?"err":""};
function table(id,rows){$(id).innerHTML=rows.length?"<tr>"+F.map(f=>"<th>"+f+"</th>").join("")+"</tr>"+rows.map(r=>"<tr>"+F.map(f=>"<td>"+r[f]+"</td>").join("")+"</tr>").join(""):""}
function nextId(){const n=Math.max(0,...bookings.concat(queue).map(b=>+b.booking_id.slice(8)))+1;return "BOOKING-"+String(n).padStart(4,"0")}
function render(){
 $("net").textContent=offline()?"OFFLINE: new bookings are queued":"ONLINE";$("net").className=offline()?"off":"";
 $("qn").textContent=queue.length;$("bn").textContent=bookings.length;table("queue",queue);table("list",[...bookings].reverse());
}
function sync(){
 if(offline()||!queue.length)return;
 const left=[];let ok=0;
 for(const b of queue){if(validate(b,bookings))left.push(b);else{bookings.push(b);ok++}}
 queue=left;keep();say("Synced "+ok+", failed "+left.length,left.length>0);
}
$("save").onclick=()=>{
 const b={booking_id:$("booking_id").value.trim(),service:$("service").value,slot:$("slot").value,status:"pending",technician:$("technician").value};
 const e=validate(b,bookings.concat(queue));
 if(e)return say(e,true);
 (offline()?queue:bookings).push(b);keep();say((offline()?"Queued ":"Booked ")+b.booking_id);$("booking_id").value=nextId();clearForm();render();
};
$("toggle").onclick=()=>{simOff=!simOff;sync();render()};
addEventListener("online",()=>{sync();render()});addEventListener("offline",render);
$("reset").onclick=()=>{bookings=[...SEED];queue=[];keep();$("booking_id").value=nextId();say("Demo reset");clearForm();render()};
for(const k in OPT)$(k).innerHTML='<option value="">Select</option>'+OPT[k].map(v=>"<option>"+v+"</option>").join("");
sync();$("booking_id").value=nextId();clearForm();render();
</script></html>'''
open('output/index.html','w').write(html.replace('__DATA__',json.dumps(rows)))
