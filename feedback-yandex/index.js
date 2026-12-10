const crypto = require("node:crypto");
const categories = ["Новый функционал","Калькуляторы и шкалы","Клинические материалы","Документы","Дизайн и удобство использования","Другое"];
exports.handler = async (event) => {
 const env = process.env;
 const headers = Object.fromEntries(Object.entries(event.headers || {}).map(([k,v])=>[k.toLowerCase(),v]));
 const origin = headers.origin || "";
 const allowed = new Set((env.ALLOWED_ORIGINS || "https://pulse-air.ru,https://dev.pulse-air.ru").split(",").map(x=>x.trim()));
 const response = (statusCode,message) => ({statusCode,headers:{"Content-Type":"application/json; charset=utf-8","Cache-Control":"no-store","Vary":"Origin",...(allowed.has(origin)?{"Access-Control-Allow-Origin":origin,"Access-Control-Allow-Methods":"POST, OPTIONS","Access-Control-Allow-Headers":"Content-Type"}:{})},body:JSON.stringify({message})});
 if(!allowed.has(origin))return response(403,"Forbidden");
 if(event.httpMethod==="OPTIONS")return {...response(204,""),body:""};
 if(event.httpMethod!=="POST")return response(405,"Method not allowed");
 const raw=Buffer.from(event.body||"",event.isBase64Encoded?"base64":"utf8");
 if(raw.length>12000)return response(413,"Too large");
 let data;try{data=JSON.parse(raw.toString("utf8"))}catch{return response(400,"Invalid JSON")}
 if(!data||typeof data!=="object"||Array.isArray(data))return response(400,"Invalid fields");
 const {type="error",category="",title="",description="",contact="",captchaToken=""}=data;
 if(![type,category,title,description,contact,captchaToken].every(x=>typeof x==="string")||!["error","idea"].includes(type)||!title.trim()||!description.trim()||title.length>120||description.length>4000||contact.length>200||(type==="idea"&&!categories.includes(category)))return response(400,"Invalid fields");
 if(!env.SMARTCAPTCHA_SERVER_KEY||!env.GITHUB_TOKEN||!env.TELEGRAM_BOT_TOKEN||!env.TELEGRAM_CHAT_ID||!env.FEEDBACK_PRIVATE_REPO)return response(503,"Not configured");
 try{
 const captcha=await fetch("https://smartcaptcha.yandexcloud.net/validate",{method:"POST",body:new URLSearchParams({secret:env.SMARTCAPTCHA_SERVER_KEY,token:captchaToken}),signal:AbortSignal.timeout(5000)});
 if(!captcha.ok)return response(503,"Captcha unavailable");
 if((await captcha.json()).status!=="ok")return response(403,"Captcha rejected");
 const ghHeaders={Authorization:"Bearer "+env.GITHUB_TOKEN,Accept:"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28","User-Agent":"PULSE-Feedback","Content-Type":"application/json"};
 const base="https://api.github.com/repos/"+env.FEEDBACK_PRIVATE_REPO;
 const repo=await fetch(base,{headers:ghHeaders,signal:AbortSignal.timeout(5000)});
 if(!repo.ok||!(await repo.json()).private)return response(503,"Private storage required");
 const id=crypto.randomUUID();
 const saved=await fetch(base+"/issues",{method:"POST",headers:ghHeaders,body:JSON.stringify({title:"[Feedback] "+title.trim(),body:"ID: "+id+"\nТип: "+type+"\nКатегория: "+category+"\n\n"+description.trim()+"\n\nКонтакт: "+(contact.trim()||"не указан"),labels:["feedback","notification-pending"]}),signal:AbortSignal.timeout(8000)});
 if(!saved.ok)return response(502,"Storage failed");
 const issue=await saved.json();
 try{
 const notified=await fetch("https://api.telegram.org/bot"+env.TELEGRAM_BOT_TOKEN+"/sendMessage",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({chat_id:env.TELEGRAM_CHAT_ID,text:("PULSE — "+title+"\n"+description+"\nКонтакты: "+contact+"\n"+issue.html_url).slice(0,4000),disable_web_page_preview:true}),signal:AbortSignal.timeout(5000)});
 if(!notified.ok || !(await notified.json()).ok)console.warn("Feedback notification failed",id);
 else await fetch(base+"/issues/"+issue.number+"/labels/notification-pending",{method:"DELETE",headers:ghHeaders,signal:AbortSignal.timeout(5000)});
 }catch{console.warn("Feedback notification failed",id)}
 return response(200,"OK");
 }catch{ return response(503,"Service unavailable"); }
};
