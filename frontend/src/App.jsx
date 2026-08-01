import { Routes, Route } from "react-router-dom";
import AppShell from "./components/layout/AppShell.jsx";
import InicioPage from "./routes/InicioPage.jsx";
import PrediccionPage from "./routes/PrediccionPage.jsx";
import ComparacionPage from "./routes/ComparacionPage.jsx";
import ContextoPage from "./routes/ContextoPage.jsx";

export default function App() {
  return (
    <AppShell>
      <Routes>
        <Route path="/" element={<InicioPage />} />
        <Route path="/prediccion" element={<PrediccionPage />} />
        <Route path="/comparacion" element={<ComparacionPage />} />
        <Route path="/contexto" element={<ContextoPage />} />
      </Routes>
    </AppShell>
  );
}
