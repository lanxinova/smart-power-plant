import {alarms,assistant,economics} from './operations.js';
import {flows} from './flows.js';
import {dashboard} from './telemetry.js';
export const $ = selector => document.querySelector(selector);
export const page = $('#page');
let user, revision = 0;
const screens = new Map();
export function register(key, title, render) {
  screens.set(key, render);
  const a = el('a', title); a.href = '#' + key; $('#nav').append(a);
}
export function el(tag, text, cls) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (cls) node.className = cls;
  return node;
}
export function group(tag, cls, ...children) {
  const node = el(tag, undefined, cls); node.append(...children); return node;
}
export function button(label, action, cls) {
  const btn = el('button', label, cls); btn.onclick = action; return btn;
}
export async function api(path, data) {
  const options = data === undefined ? {} : {
    method: 'POST', headers: {'X-Plant':'1','Content-Type':'application/json'}, body: JSON.stringify(data)
  };
  options.signal = AbortSignal.timeout(path.startsWith('flows/') ? 35000 : 13000);
  let res;
  try { res = await fetch('/api/' + path, options); }
  catch { throw Error('连接中断或超时，请检查门户服务'); }
  if (res.status === 401 && path !== 'login') signedOut();
  const result = await res.json();
  if (!res.ok) throw Error(typeof result.detail === 'string' ? result.detail : '请求失败，请检查输入');
  return result;
}
function signedOut() {
  revision++; user = null; page.replaceChildren();
  $('#identity').textContent = ''; $('#shell').hidden = true; $('#login').hidden = false;
  $('#signin').reset();
}
function signedIn(profile) {
  user = profile; $('#login').hidden = true; $('#shell').hidden = false;
  $('#identity').textContent = user.name + (user.role === 'operator' ? ' · 运行员' : ' · 观察员');
  route();
}
$('#signin').onsubmit = async e => {
  e.preventDefault(); $('#error').textContent = ''; $('#signin button').disabled = true;
  try { signedIn(await api('login', Object.fromEntries(new FormData(e.target)))); }
  catch(err) { $('#error').textContent = err.message; }
  finally { $('#signin input[type=password]').value = ''; $('#signin button').disabled = false; }
};
$('#logout').onclick = async () => {
  try { await api('logout', {}); signedOut(); location.hash = ''; }
  catch { alert('退出请求未完成，请检查连接后重试'); }
};
function modules() {
  page.append(el('div','WORKSPACES','eyebrow'),el('h1','专业工作台'),
    el('p','选择专业查看最新业务汇总。权限由门户账号分配。'));
  for (const title of new Set(user.modules.map(m => m.group))) {
    const grid = el('div', undefined, 'grid');
    page.append(el('h3',title),grid);
    for (const m of user.modules.filter(m => m.group === title)) {
      const link = group('a','tile',el('strong',m.title),el('small',m.configured?'查看汇总　↗':'未配置'));
      link.href = '#modules/' + m.id; grid.append(link);
    }
  }
}
async function detail(m, active) {
  const back = el('a','←　全部专业'); back.href = '#modules';
  const body = el('section','读取中…','panel');
  page.append(back, group('div','row',el('h1',m.title),button('刷新',route)), body);
  try {
    const result = await api('modules/' + m.id);
    if (!active()) return;
    const grid = el('div',undefined,'grid');
    for (const x of result.metrics) {
      grid.append(group('div','metric',el('small',x.label),
        el('strong',x.value === null ? '暂无数据' : x.value.toLocaleString('zh-CN',{maximumFractionDigits:5}))));
    }
    body.replaceChildren(grid, el('p','读取时间　' + new Date(result.received).toLocaleString()),
      el('small',m.id + '　·　' + result.source));
  } catch(err) { if (active()) body.replaceChildren(el('p',err.message,'warn')); }
}
function route() {
  if (!user) return;
  const id = ++revision;
  const [key, sub] = location.hash.slice(1).split('/');
  page.replaceChildren();
  const active = () => revision === id;
  for (const link of document.querySelectorAll('nav a'))
    link.classList.toggle('on',link.hash === '#' + (key || 'modules'));
  if (screens.has(key)) return screens.get(key)(user, active);
  const module = user.modules.find(m => m.id === sub);
  if (module) return detail(module,active);
  modules();
}
window.addEventListener('hashchange',route);
window.addEventListener('pageshow',e => { if (e.persisted) location.reload(); });
register('dashboard','运行驾驶舱',dashboard);
register('flows','跨系统试算',flows);
register('alarms','报警追溯',alarms);
register('assistant','运行助手',assistant);
register('cost','成本比选',economics);
api('me').then(signedIn).catch(signedOut);
