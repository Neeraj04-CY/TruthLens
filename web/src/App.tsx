import { Navigate, Route, Routes } from "react-router-dom";
import AnalyzePage from "@/pages/AnalyzePage";
import LandingPage from "@/pages/LandingPage";
import ReportPage from "@/pages/ReportPage";
import UploadPage from "@/pages/UploadPage";

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Navigate to="/landing" replace />} />
      <Route path="/landing" element={<LandingPage />} />
      <Route path="/upload" element={<UploadPage />} />
      <Route path="/analyze" element={<AnalyzePage />} />
      <Route path="/report" element={<ReportPage />} />
    </Routes>
  );
}
