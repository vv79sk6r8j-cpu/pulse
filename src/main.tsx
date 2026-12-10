import React from "react";
import { createRoot } from "react-dom/client";
import "./styles.css";
const root=document.getElementById("root")!;
const mount=async()=>{
 const {default: Component}=await (root.dataset.island==="home"?import("./HomeIsland"):root.dataset.island==="material"?import("./MaterialIsland"):import("./App"));
 createRoot(root).render(<React.StrictMode><Component/></React.StrictMode>);
};
void mount().catch(()=>{root.textContent="Не удалось загрузить интерфейс. Обновите страницу.";});
