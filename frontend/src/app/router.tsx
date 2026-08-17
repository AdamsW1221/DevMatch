import { Routes, Route } from "react-router-dom";
import { ProtectedRoute } from "../shared/components/ProtectedRoute";
import { LoginPage } from "../features/auth/components/LoginPage";
import { AuthCallback } from "../features/auth/components/AuthCallback";
import { AuthError } from "../features/auth/components/AuthError";
import { DashboardPage } from "../features/profile/pages/DashboardPage";
import { AnalyzePage } from "../features/profile/pages/AnalyzePage";
import { JobsPage } from "../features/jobs/pages/JobsPage";

export function AppRouter() {
  return (
    <Routes>
      {/* Public */}
      <Route path="/" element={<LoginPage />} />
      <Route path="/auth/callback" element={<AuthCallback />} />
      <Route path="/auth/error" element={<AuthError />} />

      {/* Protected */}
      <Route path="/dashboard" element={<ProtectedRoute><DashboardPage /></ProtectedRoute>} />
      <Route path="/dashboard/analyze" element={<ProtectedRoute><AnalyzePage /></ProtectedRoute>} />
      <Route path="/jobs" element={<ProtectedRoute><JobsPage /></ProtectedRoute>} />

      {/* Fallback */}
      <Route path="*" element={<LoginPage />} />
    </Routes>
  );
}
