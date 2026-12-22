import {el,group,page,api,button} from './app.js';

const clock = value => new Date(value).toLocaleString('zh-CN',{hour12:false});
function scenarios(initial) {
  const selector = el('select');
  selector.setAttribute('aria-label','工况');
  for(const [key,title] of [['normal','平稳运行'],['cooling','循环水异常'],['loss','燃机信号中断']])
    selector.add(new Option(title,key,false,key===initial));
  return selector;
}
export function alarms(user, active) {
  const mode=scenarios('cooling'), list=el('div'), status=el('p');
  let revision=0,timer;
  page.append(el('div','EVENTS　/　P01','eyebrow'),group('div','row',el('h1','报警追溯'),mode),
    el('p','每 5 秒更新当前和上一轮演练。按同一工况中的出现顺序关联，因果关系需人工核实。'),status,list);
  async function refresh() {
    if (!active()) return;
    const id=++revision, scenario=mode.value;
    clearTimeout(timer);
    try {
      const result=await api('alarms?scenario='+scenario);
      if(!active()||id!==revision) return;
      const events=result.events;
      status.textContent=clock(result.utc)+'　·　'+events.filter(e=>!e.clear).length+' 条未恢复　·　'+
        events.filter(e=>!e.ack).length+' 条未确认';
      status.className='stamp';
      list.replaceChildren();
      if(!events.length) list.append(el('p','此工况下暂无可见报警。','panel'));
      for(const e of events) {
        const label = e.first===null?'信号无效':e.first+' '+e.unit+'　（阈值 '+e.condition+'）';
        const state = el('b',e.clear?'已恢复':e.severity+' · 未恢复',e.clear?'ok':'warn');
        const row=group('article','panel event',group('div','row',el('strong',e.title),state),
          el('small',e.point+'　·　首次触发 '+label),el('p','发生 '+clock(e.start)+(e.clear?'　→　恢复 '+clock(e.clear):'')));
        if(e.related.length) row.append(el('p','同组先行事件　'+e.related.join(' → ')));
        if(e.ack) row.append(el('small',e.ack.by+' 已确认　'+clock(e.ack.at)));
        else if(user.role==='operator') {
          const ack=button('确认已读',async()=>{
            ack.disabled=true;
            try {await api('alarms/'+encodeURIComponent(e.id)+'/ack?scenario='+scenario,{}); refresh();}
            catch(err){row.append(el('span',err.message,'warn'));ack.disabled=false;}
          },'outline');
          row.append(ack);
        } else row.append(el('small','等待运行员确认'));
        list.append(row);
      }
    } catch(err) {
      if(!active()||id!==revision) return;
      list.replaceChildren(); status.textContent=err.message; status.className='warn';
    }
    if(active()&&id===revision) timer=setTimeout(refresh,5000);
  }
  mode.onchange=()=>{list.replaceChildren();refresh();}; refresh();
}

export function assistant(user,active) {
  const mode=scenarios('normal'), input=el('input'), submit=el('button','查询'), result=el('section');
  input.placeholder='例如：近五分钟燃机出力平均值'; input.maxLength=120; input.required=true;
  input.setAttribute('aria-label','指标问题');
  const choices=el('div',undefined,'controls');
  const form=group('form','panel',group('div','ask',mode,input,submit),choices);
  result.setAttribute('aria-live','polite');
  for(const q of ['现在全厂出力是多少','近五分钟循环泵振动最高值','燃机出力平均值','烟气氧量趋势','给煤流量'])
    choices.append(button(q,()=>{input.value=q;form.requestSubmit();},'outline'));
  for(const b of choices.children) b.type='button';
  page.append(el('div','METRIC SEARCH　/　P01','eyebrow'),el('h1','运行助手'),
    el('p','本机中文测点检索。查询单项当前值，或近五分钟的平均、最大、最小、首尾变化。只读仿真数据。'),form,result);
  let revision=0;
  form.oninput=()=>{revision++;result.replaceChildren();};
  form.onsubmit=async event=>{
    event.preventDefault(); const id=++revision;
    const question=input.value.trim(), scenario=mode.value;
    result.replaceChildren(el('p','查询中…'));
    try {
      const r=await api('ask',{question,scenario});
      if(!active()||id!==revision)return;
      const title=r.name+' · '+(r.count===1?'当前值':'近五分钟'+r.stat);
      const value=r.value===null?'没有可用测值':(r.stat==='变化'&&r.value>0?'+':'')+r.value+' '+r.unit;
      result.replaceChildren(group('article','panel',el('small',title),el('h2',value),
        el('p',r.point+'　·　'+r.source+'　·　'+mode.selectedOptions[0].text),
        el('p',clock(r.from)+(r.count===1?'':' 至 '+clock(r.to))),
        el('small','有效样本 '+r.valid+' / '+r.count+(r.valid<r.count?'　信号缺失，未补零':''),r.valid<r.count?'warn':'')));
    } catch(err){if(id===revision)result.replaceChildren(el('p',err.message,'warn'));}
  };
}

const fields = [
  ['demand','净供电需求 · MW',750,420,960], ['coal_now','原燃煤净出力 · MW',480,300,570],
  ['movement','最大调整量 · MW',60,0,270], ['coal_price','原煤价 · 元/t',850,0,10000],
  ['gas_price','燃气价 · 元/Nm³',2.4,0,30], ['tariff','上网电价 · 元/MWh',425,-1000,5000]
];
const columns = {coal_mw:'燃煤净出力 · MW',gas_mw:'联合循环净出力 · MW',coal_t:'耗煤量 · t',
  gas_nm3:'用气量 · Nm³',coal_cost:'煤费 · 元',gas_cost:'气费 · 元',variable:'其他变动成本 · 元',
  cost:'总变动成本 · 元',unit_cost:'单位供电成本 · 元/MWh',margin:'边际收益 · 元'};
export function economics(user,active) {
  const grid=el('div',undefined,'cost-inputs'), submit=el('button','比选一小时方案'),result=el('section');
  const form=group('form','panel',grid,submit);
  for(const [name,label,value,min,max] of fields){
    const input=el('input');
    Object.assign(input,{type:'number',name,value,min,max,required:true,step:name==='gas_price'?'0.001':['coal_price','tariff'].includes(name)?'0.01':'1'});
    grid.append(group('label','',el('small',label),input));
  }
  const assumptions=group('details','panel',el('summary','计算假设与边界'),
    el('p','以 1 MW 为步长，保持需求不变。燃煤净出力 C 为 300–570 MW，联合循环 G 为 120–390 MW，两侧调整量相同。'),
    el('p','单小时原煤用量 0.41C + 0.00032(C−510)² 吨，用气 178G + 0.12(G−340)² Nm³。另计 23C + 14G 元变动成本。'),
    el('p','固定需求下电价只影响边际收益。未计启停、备用、碳价与固定成本。系数仅供仿真。'));
  page.append(el('div','ECONOMICS　/　1 H','eyebrow'),el('h1','发电成本比选'),
    el('p','按净出力分配负荷。假设两台机组均在运行，所有价格和耗量均为演练输入。'),form,result,assumptions);
  let revision=0;
  form.oninput=()=>{revision++;result.replaceChildren();};
  form.onsubmit=async event=>{
    event.preventDefault(); const id=++revision;
    const body=Object.fromEntries([...new FormData(form)].map(([k,v])=>[k,Number(v)]));
    try {
      const r=await api('cost',body);
      if(!active()||id!==revision)return;
      const table=el('table'), line=(tag,...cells)=>group('tr','',...cells.map(c=>el(tag,c)));
      table.append(group('thead','',line('th','指标','原方案','最低成本方案')));
      const rows=el('tbody');
      for(const [key,label] of Object.entries(columns)) rows.append(line('td',label,
        r.base[key].toLocaleString('zh-CN'),r.best[key].toLocaleString('zh-CN')));
      table.append(rows);
      result.replaceChildren(group('div','panel',el('small','单小时模拟成本差额'),
        el('h2',r.difference.toLocaleString('zh-CN')+' 元'),
        el('p','共 '+r.cases+' 个可行方案　·　燃煤可调范围 '+r.lower+'–'+r.upper+' MW'),table));
    } catch(err){if(id===revision)result.replaceChildren(el('p',err.message,'warn'));}
  };
}
