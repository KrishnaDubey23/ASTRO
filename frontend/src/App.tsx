import { Link, Route, Routes } from "react-router-dom";
import { BirthPage } from "./pages/BirthPage";
import { ChartPage } from "./pages/ChartPage";

export default function App() {
  return (
    <div className="min-h-screen">
      <header className="border-b border-line">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-5 py-4">
          <Link to="/" className="font-serif text-2xl">
            Kundli
          </Link>
          <p className="text-xs text-muted">Lahiri sidereal · D1–D60</p>
        </div>
      </header>
      <Routes>
        <Route path="/" element={<BirthPage />} />
        <Route path="/kundli/:chartId" element={<ChartPage />} />
      </Routes>
    </div>
  );
}
