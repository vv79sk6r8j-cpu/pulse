if(window.katex){
 document.querySelectorAll(".theory-formula").forEach(el=>{
  const source=el.textContent;
  try{window.katex.render(source,el,{displayMode:true,throwOnError:true,trust:false,maxExpand:1000,maxSize:20});}
  catch{el.textContent=source;el.setAttribute("title","Ошибка синтаксиса LaTeX");}
 });
 if(window.renderMathInElement)window.renderMathInElement(document.querySelector("main"),{delimiters:[{left:"\\(",right:"\\)",display:false},{left:"\\[",right:"\\]",display:true}],throwOnError:false,trust:false,maxExpand:1000,maxSize:20});
}
