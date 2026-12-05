"use strict";var edaEsbuildExportName=(()=>{
var __defProp=Object.defineProperty;var __getOwnPropDesc=Object.getOwnPropertyDescriptor;var __getOwnPropNames=Object.getOwnPropertyNames;var __hasOwnProp=Object.prototype.hasOwnProperty;
var __export=(target,all)=>{for(var name in all)__defProp(target,name,{get:all[name],enumerable:!0})},__copyProps=(to,from,except,desc)=>{if(from&&typeof from=="object"||typeof from=="function")for(let key of __getOwnPropNames(from))!__hasOwnProp.call(to,key)&&key!==except&&__defProp(to,key,{get:()=>from[key],enumerable:!(desc=__getOwnPropDesc(from,key))||desc.enumerable});return to};
var __toCommonJS=mod=>__copyProps(__defProp({},"__esModule",{value:!0}),mod);
var index_exports={};
__export(index_exports,{activate:()=>activate,deactivate:()=>deactivate,applyNoahDesignRules:()=>applyNoahDesignRules,exportNoahDrcSnapshot:()=>exportNoahDrcSnapshot,connectNoahDaemon:()=>connectNoahMenu,setupNoahB1Planes:()=>setupNoahB1Planes});

var VERSION="1.0.5";
var DAEMON_URL="ws://127.0.0.1:27189";
var RULE_NAME="Noah_JLCPCB_4L_FOC";
var SOCK_ID="noah-direct-control-sock";
var handle=null,opened=false,retryT=null,fallbackT=null,stopped=false,seq=0,lastRx=0,wdT=null;

function getEda(){return typeof eda!=="undefined"&&eda?eda:globalThis}
function rp(o,p){try{return o&&o[p]}catch(_){return undefined}}
function wsApi(){return typeof SYS_WebSocket!=="undefined"?SYS_WebSocket:rp(getEda(),"sys_WebSocket")}
function timerApi(){return typeof SYS_Timer!=="undefined"?SYS_Timer:rp(getEda(),"sys_Timer")}
function showToast(msg,type){
  try{const e=getEda();
    const m=typeof SYS_Message!=="undefined"?SYS_Message:rp(e,"sys_Message");
    if(m&&m.showToastMessage){m.showToastMessage(msg,type||"info");return}
    const t=rp(e,"sys_ToastMessage");if(t&&t.showMessage){t.showMessage(msg,3)}
  }catch(_){}
}
function schedTimeout(fn,ms){
  const t=timerApi();
  if(t&&t.setTimeoutTimer){const id="noah:"+(++seq);try{if(t.setTimeoutTimer(id,ms,fn)!==false)return{src:"eda",id:id}}catch(_){}}
  return{src:"native",h:setTimeout(fn,ms)};
}
function cancelTimeout(h){
  if(!h)return;
  if(h.src==="eda"){try{const t=timerApi();t&&t.clearTimeoutTimer&&t.clearTimeoutTimer(h.id)}catch(_){}return}
  try{clearTimeout(h.h)}catch(_){}
}
function clone(o){return o==null?o:JSON.parse(JSON.stringify(o))}

// ---------------------------------------------------------------- transport
function rawSend(str){
  if(!handle||!opened)return false;
  try{
    if(handle.type==="register"){wsApi().send(handle.id,str)}else{handle.raw.send(str)}
    return true;
  }catch(_){return false}
}
function send(obj){return rawSend(JSON.stringify(obj))}
function closeHandle(h){
  if(!h)return;
  try{if(h.type==="register"){const w=wsApi();w&&w.close&&w.close(h.id)}else if(h.raw&&h.raw.close){h.raw.close()}}catch(_){}
}
function onMessageText(text){
  lastRx=Date.now();
  let m;try{m=JSON.parse(text)}catch(_){return}
  if(!m||m.id==null)return;
  handleCmd(m).then(r=>send({type:"response",id:m.id,ok:true,result:r}),err=>send({type:"response",id:m.id,ok:false,error:String(err&&err.message||err)}));
}
function onOpen(){
  if(opened)return;
  opened=true;lastRx=Date.now();cancelTimeout(fallbackT);fallbackT=null;startWatchdog();
  send({type:"hello",ext:"noah-direct-control",version:VERSION,transport:handle&&handle.type});
  showToast("Noah daemon connected","info");
}
function onClosed(){
  if(handle){opened=false;handle=null;}
  scheduleRetry();
}
function startTransport(skipRegister){
  const w=wsApi();
  if(!skipRegister&&w&&w.register&&w.send){
    try{
      handle={type:"register",id:SOCK_ID+"-"+(++seq)};
      opened=false;
      w.register(handle.id,DAEMON_URL,ev=>onMessageText(String(ev&&typeof ev==="object"&&"data" in ev?ev.data:ev)),onOpen);
      const h=handle;
      fallbackT=schedTimeout(()=>{if(opened||handle!==h)return;closeHandle(h);handle=null;startTransport(true)},700);
      return;
    }catch(_){handle=null}
  }
  if(w&&w.create){
    try{
      const raw=w.create(DAEMON_URL);handle={type:"create",raw:raw};opened=false;
      raw.onopen=onOpen;raw.onmessage=ev=>onMessageText(String(ev&&typeof ev==="object"&&"data" in ev?ev.data:ev));raw.onclose=onClosed;raw.onerror=()=>{try{raw.close()}catch(_){}};
      return;
    }catch(_){handle=null}
  }
  if(typeof globalThis.WebSocket==="function"){
    try{
      const raw=new globalThis.WebSocket(DAEMON_URL);handle={type:"browser",raw:raw};opened=false;
      raw.onopen=onOpen;raw.onmessage=ev=>onMessageText(String(ev.data));raw.onclose=onClosed;raw.onerror=()=>{try{raw.close()}catch(_){}};
      return;
    }catch(_){handle=null}
  }
  scheduleRetry();
}
function scheduleRetry(){
  if(stopped||retryT)return;
  retryT=schedTimeout(()=>{retryT=null;if(!opened)connectNoahDaemon()},4000);
}
function startWatchdog(){
  cancelTimeout(wdT);
  wdT=schedTimeout(()=>{
    wdT=null;
    if(stopped)return;
    if(opened&&Date.now()-lastRx>25000){
      closeHandle(handle);handle=null;opened=false;
      connectNoahDaemon();return;
    }
    if(opened)startWatchdog();
  },10000);
}
function forceReconnect(){closeHandle(handle);handle=null;opened=false;cancelTimeout(fallbackT);fallbackT=null;connectNoahDaemon()}
function connectNoahDaemon(){
  if(stopped)return;
  if(opened)return;
  if(handle){closeHandle(handle);handle=null}
  cancelTimeout(fallbackT);fallbackT=null;
  startTransport(false);
  // retry loop even if open callback never fires
  if(!retryT)retryT=schedTimeout(()=>{retryT=null;if(!opened)connectNoahDaemon()},6000);
}

// ---------------------------------------------------------------- DRC helpers
function collectMatrices(node,path,out,depth){
  if(!node||typeof node!=="object"||depth>8)return;
  if(Array.isArray(node.table)&&Array.isArray(node.table[0])){out.push({path:path,m:node});return}
  if(node.tables&&node.tables["1"]&&Array.isArray(node.tables["1"].content)&&Array.isArray(node.tables["1"].content[0])){
    // EasyEDA 4.x schema: table lives in tables["1"].content; expose it through a proxy-like object
    const holder=node.tables["1"];
    out.push({path:path,m:{get table(){return holder.content},set table(v){holder.content=v},isSetDefault:node.isSetDefault}});return}
  for(const k of Object.keys(node))collectMatrices(node[k],path+"/"+k,out,depth+1);
}
function matricesOf(cfg){
  if(!cfg||typeof cfg!=="object")return[];
  const root=cfg.config&&typeof cfg.config==="object"?cfg.config:cfg;
  const sp=root.Spacing;if(!sp||typeof sp!=="object")return[];
  const out=[];collectMatrices(sp["Safe Spacing"]||sp,"Spacing",out,0);return out;
}
function positives(table){const v=[];for(const r of table)for(const x of r)if(typeof x==="number"&&x>0)v.push(x);return v}
function detectUnit(minPos){
  if(minPos<0.35)return{unit:"mm",target:0.127,thr:0.22};
  if(minPos<=1.2)return{unit:"10mil",target:0.5,thr:0.85};
  return{unit:"mil",target:5.0,thr:8.5};
}
function patchSpacing(cfg){
  const root=cfg.config&&typeof cfg.config==="object"?cfg.config:cfg;
  const mats=matricesOf(cfg);const report=[];
  for(const it of mats){
    const pos=positives(it.m.table);if(!pos.length)continue;
    const minPos=Math.min.apply(null,pos),maxPos=Math.max.apply(null,pos);
    const d=detectUnit(minPos);let changed=0;
    it.m.table=it.m.table.map(r=>r.map(x=>{if(typeof x==="number"&&x>0&&x<d.thr&&x>d.target){changed++;return d.target}return x}));
    report.push({path:it.path,unit:d.unit,minBefore:minPos,maxBefore:maxPos,target:d.target,changed:changed,isSetDefault:it.m.isSetDefault});
  }
  const flags=[];
  (function walk(n,p,dep){
    if(!n||typeof n!=="object"||dep>8)return;
    for(const k of Object.keys(n)){
      const v=n[k];
      if(/sameFootprint|footprintPad|innerPad|padInFootprint/i.test(k)){
        if(v===true){n[k]=false;flags.push(p+"/"+k)}
        else if(v&&typeof v==="object"&&v.check===true){v.check=false;flags.push(p+"/"+k+".check")}
      }
      walk(v,p+"/"+k,dep+1);
    }
  })(root,"",0);
  return{patched:cfg,root:root,matrices:report,flags:flags};
}
async function safe(fn){try{return await fn()}catch(err){return{__error:String(err&&err.message||err)}}}

async function isPcbActive(e){
  try{
    const doc=e.dmt_SelectControl&&e.dmt_SelectControl.getCurrentDocumentInfo?await e.dmt_SelectControl.getCurrentDocumentInfo():null;
    return !!(doc&&doc.documentType===3);
  }catch(_){return false}
}

async function applyNoahDesignRules(){
  const e=getEda();const drc=e.pcb_Drc;const rep={ok:false,version:VERSION,steps:[]};
  try{
    if(!(await isPcbActive(e))){
      rep.error="Skipped: active EasyEDA tab is not a PCB document (documentType !== 3).";
      send({type:"event",event:"apply_rules_result",result:rep});
      return rep;
    }
    rep.currentName=await safe(()=>drc.getCurrentRuleConfigurationName());
    const cands=[];
    const cur=await safe(()=>drc.getCurrentRuleConfiguration&&drc.getCurrentRuleConfiguration());
    cands.push({src:"getCurrentRuleConfiguration",cfg:cur});
    if(typeof rep.currentName==="string")cands.push({src:"getRuleConfiguration(current)",cfg:await safe(()=>drc.getRuleConfiguration(rep.currentName))});
    cands.push({src:"getRuleConfiguration(JLCPCB)",cfg:await safe(()=>drc.getRuleConfiguration("JLCPCB Capability(Multiple Layers Board)"))});
    const all=await safe(()=>drc.getAllRuleConfigurations&&drc.getAllRuleConfigurations());
    rep.allConfigurationsShape=Array.isArray(all)?all.map(x=>typeof x==="string"?x:Object.keys(x||{})):(all&&typeof all==="object"?Object.keys(all):String(all));
    if(Array.isArray(all)){
      for(const x of all){
        if(x&&typeof x==="object"&&matricesOf(x).length)cands.push({src:"getAllRuleConfigurations[obj]",cfg:x});
        else if(typeof x==="string"&&/JLC/i.test(x))cands.push({src:"getRuleConfiguration("+x+")",cfg:await safe(()=>drc.getRuleConfiguration(x))});
      }
    }else if(all&&typeof all==="object"){
      for(const k of Object.keys(all)){if(matricesOf(all[k]).length)cands.push({src:"getAllRuleConfigurations."+k,cfg:all[k]})}
    }
    rep.candidates=cands.map(c=>({src:c.src,matrices:matricesOf(c.cfg).length,keys:c.cfg&&typeof c.cfg==="object"?Object.keys(c.cfg).slice(0,12):String(c.cfg)}));
    const pick=cands.find(c=>matricesOf(c.cfg).length>0);
    if(!pick){
      // GUARD: never overwrite with an empty config
      rep.error="No candidate rule configuration exposes Spacing/Safe Spacing matrices; nothing was changed.";
      rep.debugRaw={current:clone(cur),all:clone(all)};
      send({type:"event",event:"apply_rules_result",result:rep});
      showToast("Noah: no spacing matrices found; nothing changed","warning");
      return rep;
    }
    rep.pickedSource=pick.src;rep.rawBefore=clone(pick.cfg);
    const p=patchSpacing(clone(pick.cfg));
    rep.matrices=p.matrices;rep.flagsDisabled=p.flags;
    const changedTotal=p.matrices.reduce((a,b)=>a+b.changed,0);
    rep.changedTotal=changedTotal;
    if(changedTotal===0&&p.flags.length===0){
      rep.note="Spacing already <= target or nothing matched; configuration not rewritten.";
    }else{
      const inner=p.patched.config&&typeof p.patched.config==="object"?p.patched.config:p.patched;
      let saved=false;
      for(const payload of [inner,p.patched]){
        const r=await safe(()=>drc.saveRuleConfiguration(payload,RULE_NAME,true));
        rep.steps.push({save:r});
        if(!(r&&r.__error)){saved=true;break}
      }
      rep.saved=saved;
      if(saved&&drc.setAsDefaultRuleConfiguration)rep.steps.push({setDefault:await safe(()=>drc.setAsDefaultRuleConfiguration(RULE_NAME))});
      if(drc.overwriteCurrentRuleConfiguration){
        let r=await safe(()=>drc.overwriteCurrentRuleConfiguration(inner));
        if(r&&r.__error)r=await safe(()=>drc.overwriteCurrentRuleConfiguration(p.patched));
        rep.steps.push({overwrite:r});
      }
    }
    const classes=[
      ["Power_Motor",["VM","SHA","SHB","SHC","SPA","SPB","SPC"],{r:255,g:107,b:107,alpha:1}],
      ["Power_Logic",["+5V","+3V3","BUCK_SW"],{r:255,g:209,b:102,alpha:1}],
      ["FOC_Sense_SPI",["SOA","SOB","SOC","DRV_SCLK","DRV_MOSI","DRV_MISO","DRV_CS","ENC_CLK","ENC_MISO","ENC_CS"],{r:78,g:205,b:196,alpha:1}]];
    rep.netClasses=[];
    for(const c of classes){rep.netClasses.push({name:c[0],r:await safe(()=>drc.createNetClass(c[0],c[1],c[2]))})}
    const pairs=[["USB_DIFF","USB_D+","USB_D-"],["CAN_DIFF","CAN_H","CAN_L"]];
    rep.diffPairs=[];
    for(const d of pairs){rep.diffPairs.push({name:d[0],r:await safe(()=>drc.createDifferentialPair(d[0],d[1],d[2]))})}
    rep.verifyRuleName=await safe(()=>drc.getCurrentRuleConfigurationName());
    rep.verifyNetClasses=await safe(()=>drc.getAllNetClasses&&drc.getAllNetClasses());
    rep.verifyDiffPairs=await safe(()=>drc.getAllDifferentialPairs&&drc.getAllDifferentialPairs());
    const after=await safe(()=>drc.getCurrentRuleConfiguration&&drc.getCurrentRuleConfiguration());
    rep.matricesAfter=matricesOf(after).map(it=>({path:it.path,min:Math.min.apply(null,positives(it.m.table).concat([1e9]))}));
    let res=await safe(()=>drc.check(false,false,true));
    if(res&&res.__error)res=await safe(()=>drc.check(false,true,true));
    rep.drcCount=Array.isArray(res)?res.length:(res&&res.__error?res:res);
    rep.ok=true;
    showToast("Noah DRC rules done: changed "+changedTotal+" cells","success");
  }catch(err){rep.error=String(err&&err.stack||err);showToast("Noah DRC failed: "+err,"error")}
  send({type:"event",event:"apply_rules_result",result:rep});
  return rep;
}

async function exportNoahDrcSnapshot(){
  const drc=getEda().pcb_Drc;
  const out={name:await safe(()=>drc.getCurrentRuleConfigurationName()),current:await safe(()=>drc.getCurrentRuleConfiguration&&drc.getCurrentRuleConfiguration())};
  out.netClasses=await safe(()=>drc.getAllNetClasses&&drc.getAllNetClasses());
  out.diffPairs=await safe(()=>drc.getAllDifferentialPairs&&drc.getAllDifferentialPairs());
  send({type:"event",event:"snapshot",result:out});
  showToast("Noah DRC snapshot sent","info");
  return out;
}

async function materialize(v,e){
  if(Array.isArray(v))return Promise.all(v.map(x=>materialize(x,e)));
  if(v&&typeof v==="object"){
    if("$polygon" in v)return await e.pcb_MathPolygon.createPolygon(v.$polygon);
    if("$complexPolygon" in v)return await e.pcb_MathPolygon.createComplexPolygon(v.$complexPolygon);
    const o={};for(const k of Object.keys(v))o[k]=await materialize(v[k],e);return o;
  }
  return v;
}
async function mkPoly(e,src){
  let last;
  for(const fn of ["createComplexPolygon","createPolygon"]){
    try{const p=await e.pcb_MathPolygon[fn](src);if(p)return{poly:p,fn:fn}}catch(err){last=err}
  }
  throw last||new Error("polygon create failed");
}
async function setupNoahB1Planes(){
  const e=getEda();const rep={ok:false,steps:[]};
  try{
    if(!(await isPcbActive(e))){
      rep.error="Skipped: active EasyEDA tab is not a PCB document (documentType !== 3).";
      send({type:"event",event:"setup_b1_result",result:rep});
      return rep;
    }
    for(const p of (await e.pcb_PrimitivePour.getAll())||[]){
      let id,ly;try{id=p.primitiveId||p.getState_PrimitiveId();ly=p.layer!==undefined?p.layer:p.getState_Layer()}catch(_){}
      if(id&&(ly===15||ly===16))try{await e.pcb_PrimitivePour.delete(id)}catch(_){}
    }
    for(const r of (await e.pcb_PrimitiveRegion.getAll())||[]){
      let id,nm;try{id=r.primitiveId||r.getState_PrimitiveId();nm=r.regionName||(r.getState_RegionName&&r.getState_RegionName())}catch(_){}
      if(id&&nm==="ANTENNA_KEEPOUT_U3")try{await e.pcb_PrimitiveRegion.delete(id)}catch(_){}
    }
    // antenna keepout (multi-layer, no wires/fills/pours/inner electrical)
    let reg=null;
    for(const fn of ["createPolygon","createComplexPolygon"]){
      try{
        const poly=await e.pcb_MathPolygon[fn](fn==="createPolygon"?["R",-360,1240,720,268,0,0]:[["R",-360,1240,720,268,0,0]]);
        reg=await e.pcb_PrimitiveRegion.create(12,poly,[5,6,7,8],"ANTENNA_KEEPOUT_U3",0.2,false);
        rep.steps.push({region:fn,ok:!!reg});if(reg)break;
      }catch(err){rep.steps.push({regionErr:fn+": "+String(err&&err.message||err)})}
    }
    const src=["R",-1200,972,2400,2172,0,0];
    const made=[];
    for(const [net,layer,name] of [["GND",15,"POUR_GND_IN1"],["VM",16,"POUR_VM_IN2"]]){
      let ok=false;
      for(const fn of ["createComplexPolygon","createPolygon"]){
        try{
          const poly=await e.pcb_MathPolygon[fn](fn==="createComplexPolygon"?[src]:src);
          const p=await e.pcb_PrimitivePour.create(net,layer,poly,"solid",false,name,0,8.0,false);
          if(p){made.push(p);ok=true;rep.steps.push({pour:name,fn:fn});break}
        }catch(err){rep.steps.push({pourErr:name+" "+fn+": "+String(err&&err.message||err)})}
      }
    }
    for(const p of made){try{if(p&&p.rebuildCopperRegion)await p.rebuildCopperRegion()}catch(err){rep.steps.push({rebuildErr:String(err&&err.message||err)})}}
    try{await e.pcb_PrimitivePour.rebuildAllCopperRegions()}catch(err){rep.steps.push({rebuildAllErr:String(err&&err.message||err)})}
    const pours=await e.pcb_PrimitivePour.getAll();
    let poured=[];try{poured=await e.pcb_PrimitivePoured.getAll()}catch(_){}
    rep.poursCount=(pours||[]).length;rep.pouredCount=(poured||[]).length;
    try{await e.pcb_Drc.check(false,true,true)}catch(_){}
    rep.ok=rep.poursCount>=2;
    showToast(rep.ok?"Noah B-1 GND/VM planes ready":"Noah B-1 planes incomplete","info");
  }catch(err){rep.error=String(err&&err.stack||err)}
  send({type:"event",event:"setup_b1_result",result:rep});
  return rep;
}
async function handleCmd(m){
  const e=getEda();const a=m.args||{};
  switch(m.cmd){
    case"ping":return{pong:true,version:VERSION};
    case"get_components_slim":{
      const all=await e.pcb_PrimitiveComponent.getAll();
      const out=[];
      for(const c of all){
        let id,d,x,y,r,l;
        try{id=c.getState_PrimitiveId?c.getState_PrimitiveId():c.primitiveId;d=c.getState_Designator?c.getState_Designator():c.designator;x=c.getState_X?c.getState_X():c.x;y=c.getState_Y?c.getState_Y():c.y;r=c.getState_Rotation?c.getState_Rotation():c.rotation;l=c.getState_Layer?c.getState_Layer():c.layer}catch(_){}
        out.push({primitiveId:id,designator:d,x:x,y:y,rotation:r,layer:l});
      }
      return out;
    }
    case"apply_placement_batch":{
      const res=[];
      for(const it of (a.items||[])){
        const prop={x:it.x,y:it.y,rotation:it.rotation};
        if(it.layer)prop.layer=it.layer;
        try{const r=await e.pcb_PrimitiveComponent.modify(it.primitiveId,prop);res.push({d:it.designator,ok:r!==false})}catch(err){res.push({d:it.designator,err:String(err&&err.message||err)})}
      }
      showToast("Noah optimal placement applied","success");
      return res;
    }
    case"apply_rules":return await applyNoahDesignRules();
    case"get_rules_raw":return await exportNoahDrcSnapshot();
    case"drc_check":return await e.pcb_Drc.check(a.strict||false,a.ui||false,true);
    case"list_eda_apis":{const o={};for(const k of Object.keys(e))try{o[k]=Object.keys(e[k]||{})}catch(_){o[k]=[]}return o}
    case"setup_b1_planes":return await setupNoahB1Planes();
    case"batch_create":{
      const out=[];
      for(const it of (a.items||[])){
        const mod=e[it.module];if(!mod||typeof mod.create!=="function"){out.push({ok:false,err:"no such module"});continue}
        try{const r=await mod.create.apply(mod,await materialize(it.params||[],e));out.push({ok:true,primitiveId:r&&r.primitiveId})}
        catch(err){out.push({ok:false,err:String(err&&err.message||err)})}
      }
      return out;
    }
    case"batch_delete":{
      const out=[];
      for(const it of (a.items||[])){
        const mod=e[it.module];if(!mod||typeof mod.delete!=="function"){out.push({ok:false});continue}
        try{await mod.delete(it.id);out.push({ok:true})}catch(err){out.push({ok:false,err:String(err&&err.message||err)})}
      }
      return out;
    }
    case"call_api":{
      const mod=e[a.module];if(!mod||typeof mod[a.method]!=="function")throw new Error("no such api "+a.module+"."+a.method);
      return await mod[a.method].apply(mod,await materialize(a.params||[],e));
    }
    default:throw new Error("unknown cmd "+m.cmd);
  }
}

function connectNoahMenu(){stopped=false;forceReconnect()}
function activate(){stopped=false;connectNoahDaemon()}
function deactivate(){stopped=true;cancelTimeout(wdT);wdT=null;cancelTimeout(retryT);retryT=null;cancelTimeout(fallbackT);fallbackT=null;closeHandle(handle);handle=null;opened=false}

function expose(){
  const fns={activate,deactivate,applyNoahDesignRules,exportNoahDrcSnapshot,connectNoahDaemon:connectNoahMenu,setupNoahB1Planes};
  try{const api=getEda();for(const k of Object.keys(fns))try{api[k]=fns[k]}catch(_){}}catch(_){}
  for(const k of Object.keys(fns))globalThis[k]=fns[k];
}
expose();
activate();
return __toCommonJS(index_exports);})();
