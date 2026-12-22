import {el, group, page, api, button} from './app.js';

const total = 'P01.BUS01.P';
const power = [total,'P01.CU01.P','P01.GT01.P','P01.ST01.P'];
const showTime = frame => new Date(frame.utc).toLocaleTimeString('zh-CN',{hour12:false});
const display = v => v === null ? '信号中断' : v.toLocaleString('zh-CN',{maximumFractionDigits:3});
function svg(tag, attrs, text) {
  const node = document.createElementNS('http://www.w3.org/2000/svg',tag);
  for (const [name,val] of Object.entries(attrs)) node.setAttribute(name,val);
  if (text !== undefined) node.textContent = text;
  return node;
}
function chart(frames,key) {
  const values = frames.map(f=>f.values[key].value);
  const valid = values.filter(x=>x!==null);
  if (!valid.length) return el('p','当前时段没有有效测值','warn');
  const min = Math.min(...valid), max = Math.max(...valid), pad = (max-min)*.08 || .01;
  const low = min-pad, high = max+pad;
  const x = i => 66 + 690*i/(values.length-1);
  const y = v => 20+180*(high-v)/(high-low);
  const plot = svg('svg',{viewBox:'0 0 780 244',role:'img','aria-label':key+' 最近五分钟趋势'});
  for (let i=0;i<=4;i++) {
    const val = low + (high-low)*i/4;
    plot.append(svg('path',{d:'M66 '+y(val)+' H756',stroke:'#dee8eb'}),
      svg('text',{x:58,y:y(val)+4,'text-anchor':'end'},Number(val.toPrecision(5))));
  }
  for (const i of [0,15,30,45,59])
    plot.append(svg('text',{x:x(i)-8,y:230,'text-anchor':'middle'},showTime(frames[i])));
  let path = '';
  values.forEach((v,i)=>{
    if (v === null) {
      plot.append(svg('rect',{x:x(i)-5,y:20,width:10,height:180,fill:'#ffebd8'}));
      return;
    }
    path += (values[i-1] == null ? 'M' : 'L') + x(i)+' '+y(v)+' ';
    const dot = svg('circle',{cx:x(i),cy:y(v),r:2.6,fill:'#008578'});
    dot.append(svg('title',{},showTime(frames[i])+'　'+v)); plot.append(dot);
  });
  plot.append(svg('path',{d:path,stroke:'#008578','stroke-width':2.5,fill:'none'}));
  return plot;
}
export function dashboard(user,active) {
  let data, key = total, end, seq = 0, timer;
  const status = el('span','正在连接…');
  const mode = el('select'); mode.setAttribute('aria-label','工况');
  for (const [id,label] of [['normal','平稳运行'],['cooling','循环水异常'],['loss','燃机信号中断']])
    mode.add(new Option(label,id));
  const live = button('返回实时',()=>{end=undefined; load();},'outline');
  const replay = button('回放',()=>{
    const t = data.frames.at(-1).epoch;
    end = t - t%600 - 300; load();
  });
  const previous = button('前 5 分钟',()=>{end=data.frames.at(-1).epoch-300;load();},'outline');
  const controls = group('div','controls',mode,replay,previous,live);
  const body = el('div');
  page.append(el('div','OPERATIONS　/　P01','eyebrow'),
    group('div','row',el('h1','运行驾驶舱'),controls),status,body);
  function draw() {
    const {frames, points} = data, last = frames.at(-1);
    if (!points[key]) key = Object.keys(points)[0];
    const grid = el('div',undefined,'grid powers');
    for (const id of power.filter(id=>points[id])) {
      const v = last.values[id].value;
      const card = button('',()=>{key=id;draw();},'metric'+(key===id?' selected':''));
      card.append(el('small',points[id].name+' · MW'),el('strong',display(v),v===null?'warn':''));
      grid.append(card);
    }
    const p = points[key];
    const picker = el('select'); picker.setAttribute('aria-label','趋势测点');
    for (const [id,opt] of Object.entries(points)) picker.add(new Option(opt.name,id,false,key===id));
    picker.onchange=()=>{key=picker.value;draw();};
    const trend = group('section','panel trend',group('div','row',el('strong','五分钟趋势 · '+p.unit),picker),
      chart(frames,key),el('small',key+'　·　'+p.source+'　·　橙色区域为无效信号，曲线不补零'));
    const list = group('section','panel pointlist',el('strong','设备与测点'));
    for (const [id,opt] of Object.entries(points)) {
      const val = last.values[id].value;
      const item = button('',()=>{key=id;draw();},id===key?'chosen':'');
      item.append(el('span',opt.name),el('b',display(val)+(val===null?'':' '+opt.unit),val===null?'warn':''));
      list.append(item);
    }
    const dict = el('details',undefined,'panel');
    dict.append(el('summary','测点字典 · '+data.schema));
    for (const [id,opt] of Object.entries(points))
      dict.append(group('div','dictionary',el('code',id),el('span',opt.name),el('span',opt.low+' – '+opt.high+' '+opt.unit),el('small',opt.source)));
    dict.open = body.querySelector('details')?.open || false;
    const scroll = body.querySelector('.pointlist')?.scrollTop || 0;
    body.replaceChildren(grid,group('div','columns',trend,list),dict);
    list.scrollTop=scroll;
  }
  async function load() {
    clearTimeout(timer);
    if (!active()) return;
    const request=++seq;
    live.disabled=!end;
    replay.disabled=previous.disabled=true;
    if (data && (mode.value!==data.scenario || end!==undefined || data.replay)) {
      status.textContent='正在读取…'; body.replaceChildren();
    }
    try {
      const params = new URLSearchParams({scenario:mode.value});
      if (end) params.set('end',end);
      const result = await api('telemetry?'+params);
      if (request!==seq || !active()) return;
      data = result;
      live.disabled=!end;
      status.className='stamp';
      status.textContent=(end?'历史回放':'连续仿真')+'　·　'+new Date(data.frames.at(-1).utc).toLocaleString('zh-CN',{month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',second:'2-digit'})+
        '　·　5 秒采样　·　'+mode.selectedOptions[0].text;
      draw(); replay.disabled=previous.disabled=false;
    } catch(e) {
      if (request!==seq || !active()) return;
      body.replaceChildren(); status.className='warn'; status.textContent='读取中断 · '+e.message;
    }
    if (!end && active() && request===seq) timer=setTimeout(load,5000);
  }
  mode.onchange=load; load();
}
