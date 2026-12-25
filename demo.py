import csv,json
from pathlib import Path
rows=list(csv.DictReader(open('results.csv')))
page="""<!doctype html><html lang="ru"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Чтение GTIN-13</title>
<style>
*{box-sizing:border-box}body{background:#edf2f6;color:#152943;font:16px/1.5 system-ui;margin:5vh auto;max-width:880px;padding:0 16px}
article{background:white;border-radius:20px;padding:clamp(12px,4vw,36px);box-shadow:0 6px 24px #102e4310}
select,button{font:inherit;padding:9px;border:1px solid #bccada;border-radius:9px;background:white;color:inherit;max-width:100%}
button{cursor:pointer}button:hover{background:#dcebf5}nav{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
img{display:block;width:min(100%,520px);margin:24px auto 12px}
h1{font-size:clamp(24px,4vw,34px);margin:4px 0 20px}p,small{color:#516780}
table{width:100%;border-collapse:collapse;text-align:left}td,th{padding:10px 4px;border-bottom:1px solid #e1e9ee}
td,code{font:clamp(11px,2.4vw,22px) monospace}th{font-size:clamp(11px,2vw,16px)}td{color:#007361}
.bad{color:#ae3d23}#truth{text-align:center}#status{background:#eef6fa;border-radius:10px;padding:12px}
</style><article><small>КОМПЬЮТЕРНОЕ ЗРЕНИЕ · GTIN-13</small>
<h1>Как контрольная цифра меняет ответ</h1>
<nav><select id="part"><option value="1">Основная</option><option value="2">Независимая</option><option value="0">Пилотная</option></select>
<select id="filter"><option>Успешная коррекция</option><option>Ошибочное совпадение</option><option>Модели расходятся</option><option>Все строки</option></select>
<button id="prev" aria-label="Назад">←</button><button id="next" aria-label="Вперёд">→</button><small id="count"></small></nav>
<section id="card"><img id="photo" alt="Исходная строка"><div id="truth"></div>
<p id="info"></p><table><thead><tr><th>Метод</th><th>PP-OCRv4</th><th>PP-OCRv5</th></tr></thead><tbody id="output"></tbody></table>
<p id="status"></p></section>
<small>Показаны сохранённые результаты. Зелёный цвет означает полное совпадение с эталоном.</small></article>
<script>
const data=DATASET;
const el=id=>document.getElementById(id);
let group=[],i=0;
function refresh(){
 const n=Number(el('part').value), f=el('filter').selectedIndex;
 group=data.slice(1200*n,1200*n+1200).filter(r=>[
 ['4','5'].some(v=>r['length'+v]!==r.truth&&r['full'+v]===r.truth),
 r.full4===r.full5&&r.full4!==r.truth,r.full4!==r.full5,true][f]);
 i=0;show()
}
function show(){
 const r=group[i];el('card').hidden=!r;
 el('count').textContent=r?(i+1)+' / '+group.length:'Нет примеров';
 if(!r)return;
 el('photo').src=r.file;el('truth').textContent='Эталон  '+r.truth;
 el('info').textContent=[r.file,r.font,'Размытие '+r.sigma+' px','Шум '+r.noise].join(' · ');
 el('output').replaceChildren();
 for(const [k,name] of Object.entries({raw:'Все знаки',digits:'Цифры',length:'Длина 13',full:'Сумма'})){
 const tr=el('output').insertRow();tr.appendChild(document.createElement('th')).textContent=name;
 for(const v of ['4','5']){const c=tr.insertCell();c.textContent=r[k+v]||'∅';if(c.textContent!==r.truth)c.className='bad'}
 }
 el('status').textContent=r.full4!==r.full5?'Ответы расходятся. Нужна проверка.':
 'Модели совпали. '+(r.full4===r.truth?'Код верен. ':'Код ошибочен. ')+
 ([r.length4,r.length5].includes(r.full4)?'Правило стабильности принимает код.':'Правило стабильности отклоняет код.')
}
for(const id of ['part','filter'])el(id).onchange=refresh;
for(const [id,d] of [['prev',-1],['next',1]])el(id).onclick=()=>{if(group.length){i=(i+d+group.length)%group.length;show()}};
refresh()
</script></html>"""
Path('demo.html').write_text(page.replace('DATASET',json.dumps(rows).replace('</','<\\/')))
