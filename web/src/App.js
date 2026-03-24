import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import { Navigate, Route, Routes } from "react-router-dom";
import AnalyzePage from "@/pages/AnalyzePage";
import LandingPage from "@/pages/LandingPage";
import ReportPage from "@/pages/ReportPage";
import UploadPage from "@/pages/UploadPage";
export default function App() {
    return (_jsxs(Routes, { children: [_jsx(Route, { path: "/", element: _jsx(Navigate, { to: "/landing", replace: true }) }), _jsx(Route, { path: "/landing", element: _jsx(LandingPage, {}) }), _jsx(Route, { path: "/upload", element: _jsx(UploadPage, {}) }), _jsx(Route, { path: "/analyze", element: _jsx(AnalyzePage, {}) }), _jsx(Route, { path: "/report", element: _jsx(ReportPage, {}) })] }));
}
