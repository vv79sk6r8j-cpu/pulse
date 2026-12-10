import React from "react";
import { createRoot } from "react-dom/client";
import App from "./App";
import HomeIsland from "./HomeIsland";
import MaterialIsland from "./MaterialIsland";
import "./styles.css";
const root=document.getElementById("root")!;
createRoot(root).render(<React.StrictMode>{root.dataset.island==="home"?<HomeIsland/>:root.dataset.island==="material"?<MaterialIsland/>:<App/>}</React.StrictMode>);
