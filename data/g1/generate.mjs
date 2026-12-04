// ZAD G1 deterministic generation and structural validation; Node.js >=18, no dependencies.
function build(){
 const H=30,root="data/g1/",version="G1-v1.0.0",origin="synthetic_assumption";
 const out={}, checks=[]; const ck=(ok,name)=>{if(!ok)throw Error("Validation failed: "+name);checks.push(name)};
 const round=(n)=>Math.round(n*1000)/1000,clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
 const rng=seed=>{let x=seed>>>0;if(!x)x=1;return()=>{x^=x<<13;x^=x>>>17;x^=x<<5;return (x>>>0)/4294967296}};
 const pick=(r,lo,hi)=>lo+Math.floor(r()*(hi-lo+1));
 const put=(n,v)=>out[root+n]=JSON.stringify(v,null,2)+"\n";
 const compact=(n,v)=>out[root+n]=JSON.stringify(v)+"\n";
 const csv=(n,rows)=>{const cols=Object.keys(rows[0]);const q=v=>{let s=String(v??"");return /[",\n]/.test(s)?'"'+s.replace(/"/g,'""')+'"':s};out[root+n]=cols.join(",")+"\n"+rows.map(r=>cols.map(c=>q(r[c])).join(",")).join("\n")+"\n"};
 const sku=[
 {id:"rice",name:"White rice",unit:"kg",pack:25,baseCost:3.10,holding:0.018,shortage:5.30,disposal:0.45,life:330,minLife:14,slot:750},
 {id:"sugar",name:"Granulated white sugar",unit:"kg",pack:25,baseCost:2.35,holding:0.014,shortage:4.10,disposal:0.35,life:360,minLife:14,slot:750},
 {id:"oil",name:"Refined sunflower cooking oil",unit:"L",pack:12,baseCost:5.25,holding:0.026,shortage:8.20,disposal:0.75,life:240,minLife:21,slot:480},
 {id:"flour",name:"White wheat flour",unit:"kg",pack:25,baseCost:2.65,holding:0.017,shortage:4.80,disposal:0.45,life:150,minLife:10,slot:600},
 {id:"milk",name:"Unopened shelf-stable UHT milk",unit:"L",pack:12,baseCost:3.85,holding:0.024,shortage:6.60,disposal:0.80,life:120,minLife:10,slot:480}
 ].map(x=>({...x,origin,storage:"ambient_unopened_label_compliant",pack_note:"fictional commercial handling pack; continuous native quantity allowed",life_note:"synthetic remaining life at supplier dispatch, not manufacturer guarantee"}));
 const firms=[{id:"A",name:"Fictional Distributor A",cash:105000,settlementCap:18000},{id:"B",name:"Fictional Distributor B",cash:92000,settlementCap:15000},{id:"C",name:"Fictional Distributor C",cash:116000,settlementCap:20000}].map(x=>({...x,origin}));
 const dem=[[210,125,100,185,95],[230,110,120,155,115],[175,145,95,210,100]];
 const cover=[[9,8,6,5,7],[4,5,5,7,4],[7,10,8,8,9]];
 const groups=["retail","food_service"],foodService=[0.35,0.35,0.45,0.55,0.40];
 const items=[],batches=[],pipeline=[];
 for(let i=0;i<3;i++)for(let k=0;k<5;k++){
   const f=firms[i],p=sku[k],d=dem[i][k],stock=d*cover[i][k],cap=d*18;
   items.push({company:f.id,sku:p.id,unit:p.unit,base_daily_demand:d,food_service_share:foodService[k],storage_capacity_native:cap,initial_stock_native:stock,donor_reserve_native:Math.ceil(d*2),terminal_stock_target_native:Math.ceil(d*2),terminal_shortfall_penalty_qar_per_unit:round(p.shortage*.5),minimum_daily_service_target:0.90,transfer_max_total_native:d*4,origin});
   const parts=[Math.floor(stock*.08),Math.floor(stock*.37)];parts.push(stock-parts[0]-parts[1]);
   [p.minLife+4,Math.floor(p.life*.45),p.life-7].forEach((expiry,j)=>batches.push({batch_id:`${f.id}_${p.id}_${j+1}`,company:f.id,sku:p.id,unit:p.unit,qty:parts[j],expiry_day:expiry,quality:"eligible_assumed",origin}));
   for(let j=0;j<2;j++){const due=[3,8][j];pipeline.push({order_id:`PRE_${f.id}_${p.id}_${j+1}`,company:f.id,sku:p.id,unit:p.unit,supplier:"R",qty:d*([2,3][j]),dispatch_day:0,scheduled_arrival_day:due,expiry_day:p.life,paid_before_horizon:true,origin});}
 }
 const suppliers=[{id:"R",name:"Fictional regular supplier",lead:5,cost_mult:1,capacity_mult:1.15,activation:0},{id:"X",name:"Fictional alternate supplier",lead:8,cost_mult:1.17,capacity_mult:.65,activation:250},{id:"E",name:"Fictional emergency supplier",lead:2,cost_mult:1.42,capacity_mult:.40,activation:180}].map(x=>({...x,origin}));
 const supply=[],access=[];
 for(let k=0;k<5;k++)for(const s of suppliers){
   const d=dem.reduce((a,r)=>a+r[k],0),p=sku[k];
   supply.push({supplier:s.id,sku:p.id,unit:p.unit,base_shared_daily_capacity:Math.floor(d*s.capacity_mult),base_quote_qar_per_unit:round(p.baseCost*s.cost_mult),base_quoted_lead_days:s.lead,activation_fee_qar_per_company_supplier_horizon:s.activation,origin});
   for(let i=0;i<3;i++)access.push({company:firms[i].id,supplier:s.id,sku:p.id,unit:p.unit,eligible:true,base_link_daily_capacity:Math.ceil(dem[i][k]*(s.id==="R"?1.5:s.id==="X"?1:.8)),origin});
 }
 const arcs=[],rights=[];
 for(let i=0;i<3;i++)for(let j=0;j<3;j++)if(i!==j){
   arcs.push({from:firms[i].id,to:firms[j].id,lead_days:i+j===2?2:1,shared_handling_slots_per_day:2.5,origin});
   for(let k=0;k<5;k++)rights.push({from:firms[i].id,to:firms[j].id,sku:sku[k].id,unit:sku[k].unit,authorized_conditional:true,day_start:1,day_end:30,max_dispatch_per_day:Math.floor(dem[i][k]*.8),max_dispatch_horizon:dem[i][k]*2,transfer_cash_qar_per_unit:round(.14+(.04*k)+(.03*(i+j))),minimum_remaining_life_on_receipt:sku[k].minLife,origin});
 }
 const sharedStorage=firms.map((f,i)=>({company:f.id,handling_slots_capacity:round(items.filter(x=>x.company===f.id).reduce((a,x)=>a+x.storage_capacity_native/sku.find(p=>p.id===x.sku).slot,0)*.86),origin}));
 const families=[
 {id:"normal",p:.20,description:"ordinary variation, no disruption"},
 {id:"local_B",p:.20,description:"B-only access and incoming receipt constraints, local demand pressure"},
 {id:"temporary",p:.20,description:"shared temporary regular-supplier reduction"},
 {id:"prolonged",p:.15,description:"longer shared reduction and cost pressure"},
 {id:"demand_surge",p:.15,description:"demand shock with relatively accessible supply"},
 {id:"market_wide",p:.10,description:"correlated regular, alternative and emergency constraints"}
 ];
 const cols=["day","global_demand_pm","regular_capacity_pm","alternate_capacity_pm","emergency_capacity_pm","price_pm","regular_delay_days","alternate_delay_days","emergency_delay_days","B_demand_pm","B_regular_access_pm","transfer_capacity_pm","rice_demand_pm","sugar_demand_pm","oil_demand_pm","flour_demand_pm","milk_demand_pm","observation_node"];
 const configs=[];
 for(let f=0;f<families.length;f++)for(let v=0;v<2;v++)configs.push({id:`P${String(f*2+v+1).padStart(2,"0")}`,split:"planning",family:families[f].id,probability:families[f].p/2,seed:10000+f*100+v,onset:5,end:v===0?15:25,variant:v});
 const selector=rng(9102026);
 for(let n=0;n<400;n++){
   const seed=200000+n*103, r=rng(seed),u=selector();let a=0,f=families.find(x=>(a+=x.p)>u)||families[5],onset=pick(r,3,10),duration=f.id==="normal"?0:pick(r,5,24);
   configs.push({id:`E${String(n+1).padStart(3,"0")}`,split:"evaluation",family:f.id,probability:1/400,seed,onset,end:Math.min(30,onset+duration-1),variant:pick(r,0,1)});
 }
 const stresses=[
 ["S01","normal","No disruption deterministic control",{}],
 ["S02","market_wide","Market-wide supply scarcity",{}],
 ["S03","local_B","Localized access disruption",{}],
 ["S04","demand_surge","Strong demand increase",{}],
 ["S05","market_wide","No new supply throughout horizon",{no_new_supply:true}],
 ["S06","temporary","Transfer network unavailable",{no_transfers:true}],
 ["S07","prolonged","Zero new procurement/transfer cash",{zero_cash:true}],
 ["S08","normal","Near-expiry initial batch stress",{near_expiry:true}]
 ];
 for(let i=0;i<stresses.length;i++){const [id,family,description,overrides]=stresses[i];configs.push({id,split:"stress",family,description,probability:null,seed:800000+i*109,onset:1,end:30,variant:1,overrides});}
 // integer per-mille factors; independent PRNG for each day keyed to observed branch.
 function factors(c,t){
   const fi=families.findIndex(f=>f.id===c.family);
   const phase=t<5?0:t<12?1:2;
   const seed=c.split==="planning"?(phase===0?1000+t:phase===1?50000+fi*1000+t:90000+fi*1000+c.variant*100+t):c.seed+t*7919;
   const r=rng(seed), noise=()=>pick(r,-25,25)+pick(r,-25,25);
   let d=1000,reg=1000,alt=1000,em=1000,price=1000,rd=0,ad=0,ed=0,bd=1000,ba=1000,tr=1000,pd=[1000,1000,1000,1000,1000];
   const active=t>=c.onset&&t<=c.end&&c.family!=="normal";
   const severe=c.split==="planning"&&t<12?false:c.variant===1;
   if(active){
     switch(c.family){
       case "local_B": bd=severe?1270:1180;ba=severe?250:500;price=1080;break;
       case "temporary": d=1080;reg=severe?420:620;alt=920;price=1150;rd=3;break;
       case "prolonged": d=1110;reg=severe?250:430;alt=780;em=900;price=1230;rd=6;ad=2;break;
       case "demand_surge": d=severe?1450:1280;price=1140;pd=[1100,1050,1080,1120,1180];break;
       case "market_wide": d=severe?1280:1180;reg=severe?120:280;alt=severe?360:520;em=severe?480:650;price=1450;rd=8;ad=4;ed=2;tr=700;break;
     }
   }
   if(c.id==="S01")return [t,1000,1000,1000,1000,1000,0,0,0,1000,1000,1000,1000,1000,1000,1000,1000,`${c.id}_${t}`];
   if(c.id==="S04")d=1700;
   d=clamp(d+noise(),500,1800);reg=clamp(reg+noise(),0,1100);alt=clamp(alt+noise(),0,1100);em=clamp(em+noise(),0,1100);price=clamp(price+noise(),900,1800);bd=clamp(bd+noise(),700,1600);ba=clamp(ba+noise(),0,1100);pd=pd.map(v=>clamp(v+noise(),800,1450));
   if(c.overrides?.no_new_supply)reg=alt=em=0;if(c.overrides?.no_transfers)tr=0;
   const node=c.split==="planning"?(phase===0?`COMMON_D${t}`:phase===1?`${c.family}_D${t}`:`${c.id}_D${t}`):`${c.id}_D${t}`;
   return [t,d,reg,alt,em,price,rd,ad,ed,bd,ba,tr,...pd,node];
 }
 const scenarioData=configs.map(c=>({meta:c,days:Array.from({length:H},(_,i)=>factors(c,i+1))}));
 // Full expansion of observations and ex-post precommitted arrivals; algorithm consumes rows using current day only.
 function expand(sc){
   const demand=[],quotes=[],links=[],transfer=[],receipts=[];
   for(const row of sc.days){const [t,d,reg,alt,em,price,rd,ad,ed,bd,ba,tr,...rest]=row,pm=rest.slice(0,5),node=rest[5];
     const weekday=[1000,1010,1020,1030,1080,900,930][(t-1)%7];
     for(const it of items){const k=sku.findIndex(x=>x.id===it.sku);const total=Math.round(it.base_daily_demand*d/1000*(it.company==="B"?bd/1000:1)*pm[k]/1000*weekday/1000);
       const fs=Math.round(total*it.food_service_share);
       for(const [g,q] of [["retail",total-fs],["food_service",fs]])demand.push({scenario:sc.meta.id,day:t,node,company:it.company,sku:it.sku,group:g,unit:it.unit,demand:q,origin:"synthetic_generated"});
     }
     for(const s of supply){const j=["R","X","E"].indexOf(s.supplier),cap=[reg,alt,em][j],delay=[rd,ad,ed][j],lead=s.base_quoted_lead_days+delay;quotes.push({scenario:sc.meta.id,day:t,node,supplier:s.supplier,sku:s.sku,unit:s.unit,shared_capacity:Math.floor(s.base_shared_daily_capacity*cap/1000),quote_qar_per_unit:round(s.base_quote_qar_per_unit*price/1000),lead_days:lead,arrival_day_if_ordered:t+lead,expiry_day_if_ordered:t+sku.find(p=>p.id===s.sku).life,origin:"synthetic_generated"});}
     for(const a of access)links.push({scenario:sc.meta.id,day:t,node,company:a.company,supplier:a.supplier,sku:a.sku,unit:a.unit,link_capacity:Math.floor(a.base_link_daily_capacity*(a.company==="B"&&a.supplier==="R"?ba/1000:1)),origin:"synthetic_generated"});
     for(const a of arcs)transfer.push({scenario:sc.meta.id,day:t,node,from:a.from,to:a.to,handling_slots:round(a.shared_handling_slots_per_day*tr/1000),lead_days:a.lead_days,origin:"synthetic_generated"});
   }
   for(const p of pipeline){let arrive=null;for(let t=p.scheduled_arrival_day;t<=H;t++){const row=sc.days[t-1];if(row[2]>=450&&(p.company!=="B"||row[10]>=600)){arrive=t;break;}}receipts.push({...p,scenario:sc.meta.id,actual_arrival_day:arrive,receipt_status:arrive===null?"pending_end_horizon":"arrived",origin:"synthetic_generated"});}
   return {demand,quotes,links,transfer,receipts};
 }
 // Data audit. These validate inputs and observation structure, NOT optimal solutions.
 ck(sku.length===5&&firms.length===3&&items.length===15,"5 SKUs / 3 firms / 15 company-SKU records");
 ck(new Set(sku.map(x=>x.id)).size===5&&new Set(firms.map(x=>x.id)).size===3,"unique SKU and company IDs");
 ck(items.every(it=>batches.filter(b=>b.company===it.company&&b.sku===it.sku).reduce((s,b)=>s+b.qty,0)===it.initial_stock_native&&it.initial_stock_native<=it.storage_capacity_native),"batch totals reconcile with opening inventory and SKU capacity");
 ck(sharedStorage.every(w=>items.filter(i=>i.company===w.company).reduce((a,i)=>a+i.initial_stock_native/sku.find(s=>s.id===i.sku).slot,0)<=w.handling_slots_capacity),"opening stock fits shared warehouse slots");
 ck(items.every(x=>x.donor_reserve_native>=0&&x.donor_reserve_native<=x.initial_stock_native&&x.terminal_stock_target_native<=x.storage_capacity_native),"initial reserve and terminal targets valid");
 ck(batches.every(b=>b.qty>0&&b.expiry_day>0&&sku.find(x=>x.id===b.sku).unit===b.unit),"positive eligible opening batches and native units");
 ck(new Set(batches.map(x=>x.batch_id)).size===batches.length&&new Set(pipeline.map(x=>x.order_id)).size===pipeline.length,"unique batch and committed order IDs");
 ck(pipeline.every(p=>p.qty>0&&p.dispatch_day===0&&p.scheduled_arrival_day>=1&&p.expiry_day>H&&p.paid_before_horizon),"committed receipts dated and paid before horizon");
 ck(supply.length===15&&access.length===45&&supply.every(s=>s.base_quote_qar_per_unit>0&&s.base_shared_daily_capacity>=0&&s.base_quoted_lead_days>=1),"shared supplier quotes and eligible links");
 ck(arcs.length===6&&rights.length===30&&rights.every(r=>r.from!==r.to&&r.max_dispatch_per_day<=r.max_dispatch_horizon&&r.minimum_remaining_life_on_receipt>0),"directed transfer rights and limits");
 ck(configs.filter(s=>s.split==="planning").length===12&&configs.filter(s=>s.split==="evaluation").length===400&&configs.filter(s=>s.split==="stress").length===8,"12 planning, 400 held-out, 8 stress scenarios");
 ck(new Set(configs.map(x=>x.id)).size===420&&new Set(configs.map(x=>x.seed)).size===420,"disjoint scenario IDs and seeds");
 for(const sp of ["planning","evaluation"])ck(Math.abs(configs.filter(x=>x.split===sp).reduce((a,x)=>a+x.probability,0)-1)<1e-10,`${sp} weights sum to one`);
 ck(configs.filter(x=>x.split==="stress").every(x=>x.probability===null),"stress cases excluded from probability weights");
 ck(scenarioData.every(s=>s.days.length===H&&s.days.every((r,i)=>r.length===cols.length&&r[0]===i+1&&r.slice(1,17).every(x=>Number.isInteger(x)&&x>=0))),"all scenario days and factors well-formed");
 const planning=scenarioData.filter(s=>s.meta.split==="planning");
 const histories=new Map();
 for(const s of planning)for(let d=0;d<H;d++){const row=s.days[d],key=row[17],prefix=JSON.stringify(s.days.slice(0,d+1));if(histories.has(key)&&histories.get(key)!==prefix)throw Error("Information leak at "+key);histories.set(key,prefix);}
 ck(histories.size===4+6*7+12*19,"planning nodes have identical full observed factor prefixes before branching");
 let totals={demand:0,quotes:0,links:0,transfer:0,receipts:0},extrema={minDailyDemand:Infinity,maxDailyDemand:0,minQuote:Infinity,maxQuote:0,maxLead:0,pendingReceipts:0};
 for(const sc of scenarioData){
   const e=expand(sc);
   for(const [k,rows] of Object.entries(e))totals[k]+=rows.length;
   if(e.demand.length!==H*15*2||e.quotes.length!==H*15||e.links.length!==H*45||e.transfer.length!==H*6||e.receipts.length!==30)throw Error("bad expanded size "+sc.meta.id);
   for(const r of e.demand){if(!Number.isInteger(r.demand)||r.demand<0||r.unit!==sku.find(p=>p.id===r.sku).unit)throw Error("demand");extrema.minDailyDemand=Math.min(extrema.minDailyDemand,r.demand);extrema.maxDailyDemand=Math.max(extrema.maxDailyDemand,r.demand);}
   for(const r of e.quotes){if(r.shared_capacity<0||r.quote_qar_per_unit<=0||r.lead_days<1||r.arrival_day_if_ordered!==r.day+r.lead_days||r.expiry_day_if_ordered<=r.arrival_day_if_ordered)throw Error("quote");extrema.minQuote=Math.min(extrema.minQuote,r.quote_qar_per_unit);extrema.maxQuote=Math.max(extrema.maxQuote,r.quote_qar_per_unit);extrema.maxLead=Math.max(extrema.maxLead,r.lead_days);}
   if(e.links.some(r=>r.link_capacity<0)||e.transfer.some(r=>r.handling_slots<0||r.lead_days<1))throw Error("link");
   for(const p of e.receipts){if(p.actual_arrival_day===null){extrema.pendingReceipts++;continue;}if(p.actual_arrival_day<p.scheduled_arrival_day||p.actual_arrival_day>H||p.actual_arrival_day>=p.expiry_day)throw Error("receipt");}
   // All precommitted qty accounted as received or outstanding; no loss or duplicate event.
   if(new Set(e.receipts.map(x=>x.order_id)).size!==pipeline.length)throw Error("duplicate receipt");
   if(sc.meta.overrides?.no_new_supply&&e.quotes.some(r=>r.shared_capacity!==0))throw Error("zero supply stress");
   if(sc.meta.overrides?.no_transfers&&e.transfer.some(r=>r.handling_slots!==0))throw Error("zero transfer stress");
 }
 ck(true,"expanded all 420 scenarios: demand, quotes, link caps, transfer caps and receipt timing validated");
 ck(totals.demand===378000&&totals.quotes===189000&&totals.links===567000&&totals.transfer===75600&&totals.receipts===12600,"expanded row counts match dimensions");
 ck(JSON.stringify(scenarioData.map(s=>s.days))===JSON.stringify(configs.map(c=>Array.from({length:H},(_,i)=>factors(c,i+1)))),"deterministic factor regeneration identical");
 // Save compact canonical matrices and reference tables; expanded tables generated on demand.
 const meta={version,origin,horizon_days:H,decision_interval_days:1,groups,firm_count:3,sku_count:5,planning_count:12,evaluation_count:400,stress_count:8,evaluation_selector_seed:9102026,scenario_units:"per-mille factors (1000=1.0); delays in days",factor_columns:cols,probability_note:"illustrative design weights; not estimated Qatar shock probabilities",families,config_notes:"Do not expose family, seed, split or future path to policy. Ex-post evaluator only.",event_order:"start day: observe current customer orders, due receipts or nonarrival, current quotes and authorized transfer link conditions; then choose purchases, fulfill demand, dispatch transfers; end day age/expiry and holding. All new orders and transfers arrive no earlier than next day.",budget:"cash budgets per firm for orders, supplier activation and sender-paid transfer costs; precommitted orders already paid; settlement separate bounded zero-sum account; holding/disposal and shortage penalties economic costs only",terminal:"soft terminal on-hand service target, no new arrivals after day 30 in fixed-horizon baseline; retain exogenous pending pipeline; test horizon sensitivity later",demand:"lost sales, not backorders; groups equal weight absent evidence; per-SKU normalized deficits, no mixing kg/L",protection:"conditional on positive dispatch, donor post-fulfillment stock must cover reserve; service and financial comparison to same-information optimized independent policy; no unconditional minimum stock in scarcity",storage:"per SKU capacity and shared handling slots, both hard; slots are fictional capacity conversion, not measured density",quote:"current quote capacity, price and lead are observed; lead fixed at acceptance in synthetic model; no future quote visibility; pending order receipt rule ex-post only",expiry:"expiry_day is first unusable day; stock usable only with required remaining life; supplier life at order/dispatch synthetic; age in transit; near-expiry stress modifies initial expiry to day 2 for first batches",transfer:"sender pays modeled transport; shared arc handling slots and per-SKU/per-arc/per-donor limits; 1 or 2 day lead; both approvals assumed only as simulated eligibility, actual human authorization not established"};
 put("metadata.json",meta);csv("commodities.csv",sku);csv("companies.csv",firms);csv("company_sku.csv",items);csv("initial_batches.csv",batches);csv("committed_orders.csv",pipeline);csv("suppliers.csv",suppliers);csv("supplier_sku.csv",supply);csv("supplier_access.csv",access);csv("transfer_arcs.csv",arcs);csv("transfer_rights.csv",rights);csv("warehouse_capacity.csv",sharedStorage);
 csv("scenario_manifest.csv",configs.map(c=>({scenario:c.id,split:c.split,family:c.family,probability:c.probability,seed:c.seed,onset:c.onset,end:c.end,variant:c.variant,description:c.description||"",overrides:JSON.stringify(c.overrides||{}),origin:"synthetic_generated"})));
 compact("planning.json",planning);compact("stress.json",scenarioData.filter(s=>s.meta.split==="stress"));
 const ev=scenarioData.filter(s=>s.meta.split==="evaluation");for(let i=0;i<10;i++)compact(`evaluation/eval_${String(i+1).padStart(2,"0")}.json`,ev.slice(i*40,(i+1)*40));
 const source="https://wits.worldbank.org/trade/comtrade/en/country/QAT/year/2024/tradeflow/Imports/partner/ALL/product/";
 csv("national_context.csv",[
 ["rice","1006","Rice",214290000,201724.07],["sugar","170199","Solid cane or beet sugar, nes",84090300,58830.55],["flour","110100","Wheat or meslin flour",27773200,16314.30],["oil","151219","Sunflower-seed and safflower oil excluding crude",10627500,13168.14],["milk","040120","Unconcentrated milk and cream, >1% and <=6% fat",3423650,5788.51]
 ].map(([sku,hs,category,kg,usd_k])=>({sku,hs,category,year:2024,reporter:"Qatar",partner:"World",kg,usd_thousands:usd_k,source_url:source+hs,source_date:"2026-12-04",origin:"public_trade_context_only",restriction:"Not company demand, stock, procurement price or UHT-specific quantity"})));
 const sample=expand(planning[0]);for(const [k,v] of Object.entries(sample))csv("example/P01_"+k+".csv",v);
 const report={version,result:"PASS — structural data checks only",counts:{firms:3,commodities:5,company_skus:15,initial_batches:batches.length,committed_orders:pipeline.length,supplier_sku:supply.length,supplier_access:access.length,directed_arcs:arcs.length,transfer_rights:rights.length,planning:12,evaluation:400,stress:8,scenario_days:420*H,planning_observation_nodes:histories.size,expanded_rows:totals},evaluation_family_counts:Object.fromEntries(families.map(f=>[f.id,ev.filter(s=>s.meta.family===f.id).length])),extrema,checks,limitations:["No optimization, calibration, real business data, customer validation or independent domain review.","Stress overrides applied by consumer as defined in data contract; near-expiry and zero-cash are not ordinary probability scenarios.","Scenario manifests contain ex-post future information; must not feed into current-day policy."]};
 put("validation_report.json",report);return {files:out,report,expand,scenarioData};
}
import fs from "node:fs";
import path from "node:path";
import {fileURLToPath} from "node:url";
const here=path.dirname(fileURLToPath(import.meta.url));
const b=build();
if(process.argv.includes("--export")){
 const pos=process.argv.indexOf("--export");const id=process.argv[pos+1];
 const s=b.scenarioData.find(x=>x.meta.id===id);
 if(!s)throw Error("Use a scenario ID P01-P12, E001-E400, or S01-S08");
 const dir=process.argv[pos+2]||path.join(here,"exports",id);
 fs.mkdirSync(dir,{recursive:true});
 const rows=b.expand(s);
 const escapeCSV=v=>{const t=String(v??"");return /[",\n]/.test(t)?'"'+t.replace(/"/g,'""')+'"':t};
 for(const [name,records] of Object.entries(rows)){
  const cols=Object.keys(records[0]);
  fs.writeFileSync(path.join(dir,name+".csv"),cols.join(",")+"\n"+records.map(r=>cols.map(c=>escapeCSV(r[c])).join(",")).join("\n")+"\n");
 }
 fs.writeFileSync(path.join(dir,"scenario_meta.json"),JSON.stringify(s.meta,null,2)+"\n");
 console.log("Exported",id,dir,"Apply scenario overrides from scenario_meta.json; do not expose future rows to the policy.");
}
else if(process.argv.includes("--check")){let bad=[];for(const [p,c] of Object.entries(b.files)){const f=path.join(here,p.slice("data/g1/".length));if(!fs.existsSync(f)||fs.readFileSync(f,"utf8")!==c)bad.push(p);}if(bad.length){console.error("Mismatch",bad);process.exitCode=1;}else console.log("PASS: all canonical generated files match",b.report);}
else {for(const [p,c] of Object.entries(b.files)){const f=path.join(here,p.slice("data/g1/".length));fs.mkdirSync(path.dirname(f),{recursive:true});fs.writeFileSync(f,c);}console.log(b.report);}
