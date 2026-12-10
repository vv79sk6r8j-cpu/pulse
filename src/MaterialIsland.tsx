import {initialPage, routes, calculatorTexts} from "./django-navigation";
import EarlyScaleTool from "./scales/ScaleTool";
import QsofaTool from "./scales/QsofaTool";
import {qsofaTexts} from "./scales/qsofa-texts";
import GcsTool from "./scales/gcs";
import AsaTool from "./scales/asa";
import FourTool from "./scales/four";
import SofaTool from "./scales/sofa";
import IbwTool from "./calculators/ibw";
import RenalTool from "./calculators/renal";
import InfusionTool from "./calculators/infusion";
import KdigoTool from "./scales/kdigo";
import DocumentViewer,{documentTemplates,type DocumentId} from "./documents/DocumentViewer";
import PeArticle from "./PeArticle";
import {ArrowLeft} from "lucide-react";
export default function MaterialIsland(){
 const back=()=>window.location.assign(routes["Шкалы и расчёты"]);
 switch(initialPage){
 case "GCS":return <GcsTool onBack={back}/>;
 case "RASS":return <EarlyScaleTool kind="RASS" texts={qsofaTexts} onBack={back}/>;
 case "qSOFA":return <QsofaTool texts={calculatorTexts} onBack={back}/>;
 case "ASA":return <AsaTool onBack={back}/>;
 case "FOUR":return <FourTool onBack={back}/>;
 case "SOFA":return <SofaTool onBack={back}/>;
 case "IBW":return <IbwTool onBack={back}/>;
 case "Renal":return <RenalTool onBack={back}/>;
 case "Infusion":return <InfusionTool onBack={back}/>;
 case "KDIGO":return <KdigoTool onBack={back}/>;
 case "PE":return <><a className="back" href={routes["Теория"]}><ArrowLeft size={17}/> Все статьи</a><PeArticle/></>;
 default:return documentTemplates.some(d=>d.id===initialPage)?<DocumentViewer id={initialPage as DocumentId} onBack={()=>window.location.assign(routes["Документы"])}/>:<p role="status">Материал недоступен.</p>;
 }
}
