(() => {
 const React = window.React;
 const draftail = window.draftail;
 if (!React || !draftail) return;
 class Source extends React.Component {
   constructor(props) { super(props); this.state={q:"",results:[],error:""}; }
   async search(q) {
     this.setState({q,results:[],error:""});
     const script=document.querySelector("script[data-search-url]");
     if(!script){this.setState({error:"Поиск недоступен"});return;}
     try {
       const response=await fetch(script.dataset.searchUrl+"?"+new URLSearchParams({q}),{credentials:"same-origin"});
       if(!response.ok)throw Error();
       const data=await response.json();
       if(this.state.q===q)this.setState({results:data.results});
     }catch(e){this.setState({error:"Ошибка поиска"});}
   }
   choose(item) {
     const {editorState,entityType,onComplete}=this.props;
     const content=editorState.getCurrentContent().createEntity(entityType.type,"MUTABLE",{namespace:item.namespace,id:String(item.id)});
     const key=content.getLastCreatedEntityKey();
     const selection=editorState.getSelection();
     const next=selection.isCollapsed()?window.DraftJS.Modifier.insertText(content,selection,item.title,undefined,key):window.DraftJS.Modifier.applyEntity(content,selection,key);
     onComplete(window.DraftJS.EditorState.push(editorState,next,"apply-entity"));
   }
   render(){
     return React.createElement("div",{role:"dialog","aria-label":"Материал PULSE",style:{background:"var(--w-color-surface-page, white)",padding:"16px"}},
       React.createElement("input",{type:"search",placeholder:"Название или ID",value:this.state.q,onChange:e=>this.search(e.target.value)}),
       React.createElement("button",{type:"button",onClick:this.props.onClose},"Отмена"),
       React.createElement("p",{role:"status"},this.state.error),
       ...this.state.results.map(item=>React.createElement("button",{type:"button",key:item.namespace+item.id,onClick:()=>this.choose(item),style:{display:"block"}},item.title+" · "+item.status)));
   }
 }
 const Decorator=props=>React.createElement("span",{style:{textDecoration:"underline"}},props.children);
 draftail.registerPlugin({type:"PULSE_MATERIAL",source:Source,decorator:Decorator},"entityTypes");
})();