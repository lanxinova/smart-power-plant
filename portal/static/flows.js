import {el, group, page, api} from './app.js';

function panel(kind, title, intro, fields, active) {
  const form = group('form','panel',el('h2',title),el('p',intro));
  const submit = el('button','读取上游并试算');
  const output = el('div'); output.setAttribute('aria-live','polite');
  const controls = el('div',undefined,'controls');
  for (const [name,label,value,min,max] of fields) {
    const input = el('input');
    Object.assign(input,{name,type:'number',min,max,step:'0.1',value,required:true});
    controls.append(group('label','',el('small',label+' · MW'),input));
  }
  form.append(controls,submit,output);
  form.oninput=()=>output.replaceChildren();
  form.onsubmit=async event=>{
    event.preventDefault();
    const body = Object.fromEntries([...new FormData(form)].map(([k,v])=>[k,Number(v)]));
    submit.disabled=true;
    controls.querySelectorAll('input').forEach(node=>node.disabled=true);
    output.replaceChildren(el('p','正在读取、核验和计算…'));
    try {
      const result=await api('flows/'+kind,body);
      if(!active()) return;
      const grid=el('div',undefined,'grid');
      for (const [label,value] of Object.entries(result.metrics))
        grid.append(group('div','metric',el('small',label),el('strong',value)));
      const trace=group('details','',el('summary','追溯来源与摘要'),
        el('p',result.source),el('p',(kind==='coal'?'出场证据 / 化验依据':'计量 / 色谱记录')+'　'+result.ids.join(' / ')),
        el('code',result.digest));
      output.replaceChildren(grid,trace);
      for (const warning of result.warnings || []) output.append(el('p',String(warning),'warn'));
    } catch(err){ output.replaceChildren(el('p',err.message,'warn')); }
    finally {
      submit.disabled=false;
      controls.querySelectorAll('input').forEach(node=>node.disabled=false);
    }
  };
  return form;
}
export function flows(user,active) {
  page.append(el('div','INTEGRATION　/　2026-12-01','eyebrow'),el('h1','跨系统试算'),
    el('p','使用固定演练样本。燃煤侧保存可重复引用的凭证，两条线都不写运行快照。'));
  if(!user.flows.length) {page.append(el('p','账号没有试算权限，或未启用演练样本。','warn')); return;}
  if(user.flows.includes('coal')) page.append(panel('coal','煤质与煤场 → 燃煤能效',
    'OUT-1 出场 10 吨，按 FIFO 关联两份化验。给煤量固定 240 t/h，厂用电 30 MW。仅作供煤场景估算。',
    [['load','U-01 负荷',560,400,600]],active));
  if(user.flows.includes('gas')) page.append(panel('gas','燃气计量 → 燃机性能',
    'MS-01 计量与 GC-01 色谱相差 5 分钟。标况气量 65,000 Nm³/h，低位热值 35.88 MJ/Nm³。',
    [['gt','GT-01 燃机出力',265,50,298],['st','ST-01 汽机出力',120,0,130]],active));
}
