const http=require('node:http');
const port=Number(process.env.PORT||5010);
http.createServer((req,res)=>{
  const u=new URL(req.url,'http://localhost');
  const count=Number(u.searchParams.get('n') || 1);
  if(u.pathname==='/health') return res.end('v2');
  if(u.pathname!=='/') {res.writeHead(404);return res.end();}
  if(!Number.isInteger(count)||count<1||count>1000){
    res.writeHead(400);return res.end('Use 1..1000');
  }
  const total=count*450;
  const answer=count>=5?Math.round(total*0.9):total; const note='Группам от 5 человек скидка 10 %';
  res.writeHead(200,{'Content-Type':'text/html; charset=utf-8'});
  res.end('<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'+
    '<title>Клуб «Вертикаль»</title><style>body{font:18px/1.5 system-ui;color:#222;max-width:560px;margin:12vh auto;padding:16px}button,input{padding:9px;font:inherit}button{background:#176052;border:none;color:white;cursor:pointer}h2{font-size:30px;color:#176052}</style>'+
    '<small>Клуб «Вертикаль» · v2</small><h1>Билет на скалодром</h1><p>450 ₽ за единицу</p>'+
    '<form><label>Посетителей <input name="n" type="number" min="1" max="1000" required value="'+count+'"></label> <button>Рассчитать</button></form>'+
    '<h2>Итого '+answer+' ₽</h2><p>'+note+'</p></html>');
}).listen(port,process.env.PORT?'0.0.0.0':'127.0.0.1',()=>console.log('http://127.0.0.1:'+port));
