import { BrowserRouter } from "react-router-dom";
import { AuthProvider } from "./shared/stores/authStore";
import { AppRouter } from "./app/router";
import "./App.css";

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <AppRouter />
      </AuthProvider>
    </BrowserRouter>
  );
}
