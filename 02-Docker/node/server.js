const http = require("node:http");
http.createServer((req,res)=>{
  res.writeHead(200,{"Content-Type":"application/json; charset=utf-8"});
  res.end(JSON.stringify({club:"Клуб «Вертикаль»", task:"Разминка", mode: process.env.NODE_ENV || "development"})+"\n");
}).listen(3000,"0.0.0.0");
