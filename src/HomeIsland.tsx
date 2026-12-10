import HomeCommunications from "./HomeCommunications";
import SurveyPopup from "./SurveyPopup";
import {useFavorites,favoriteKey} from "./favorites";
import {catalog} from "./django-navigation";
import {Star,ChevronRight} from "lucide-react";
export default function HomeIsland(){
 const favorites=useFavorites();
 const savedMaterials=Object.values(catalog).flat().filter(m=>m.namespace!=="references"&&favorites.keys.includes(favoriteKey(m)));
 return <><SurveyPopup/><HomeCommunications/>{savedMaterials.length>0&&<section className="favorites-list"><h2>Избранное</h2>{savedMaterials.map(m=><div className="favorite-row" key={favoriteKey(m)}><a className="tool-row" href={m.url}><span className="tool-copy"><strong>{m.title}</strong><small>{m.description}</small></span><span className="favorite-open" aria-hidden="true"><ChevronRight size={20}/></span></a><button type="button" className="favorite-toggle" aria-label={"Удалить из избранного: "+m.title} aria-pressed={true} onClick={()=>favorites.toggle(m)}><Star size={20} fill="currentColor"/></button></div>)}</section>}</>;
}
