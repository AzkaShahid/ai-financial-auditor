import {
  BrowserRouter,
  Routes,
  Route,
  Navigate,
} from "react-router-dom";

import { Toaster } from "react-hot-toast";

import Layout from "./components/Layout";

import Dashboard from "./pages/Dashboard";
import UploadDocument from "./pages/UploadDocument";
import AuditRecords from "./pages/AuditRecords";
import AuditDetails from "./pages/AuditDetails";
import ReviewCenter from "./pages/ReviewCenter";
import AIInsights from "./pages/AIInsights";

export default function App() {
  return (
    <BrowserRouter>
      <Toaster position="top-right" />

      <Routes>
        <Route element={<Layout />}>
          <Route index element={<Dashboard />} />

          <Route
            path="upload"
            element={<UploadDocument />}
          />

          <Route
            path="audits"
            element={<AuditRecords />}
          />

          <Route
            path="audits/:id"
            element={<AuditDetails />}
          />

          <Route
            path="reviews"
            element={<ReviewCenter />}
          />

          <Route
            path="insights"
            element={<AIInsights />}
          />

          <Route
            path="*"
            element={<Navigate to="/" replace />}
          />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}