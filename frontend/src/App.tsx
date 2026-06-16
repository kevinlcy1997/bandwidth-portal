import { BrowserRouter, Routes, Route } from "react-router-dom";
import { QueryClientProvider } from "@tanstack/react-query";
import { queryClient } from "./api/queryClient";
import { WeekProvider } from "./context/WeekContext";
import { useMe } from "./api/hooks";
import TopNav from "./components/TopNav";
import LoginGate from "./components/LoginGate";
import MyWeek from "./pages/MyWeek";
import TeamBandwidth from "./pages/TeamBandwidth";
import LeadershipRollup from "./pages/LeadershipRollup";
import ProjectsPage from "./pages/ProjectsPage";

function AppShell() {
  const { data, isLoading, isError } = useMe();

  if (isLoading) {
    return (
      <div
        className="min-h-screen flex items-center justify-center"
        style={{ background: "var(--bg)" }}
      >
        <p className="text-lg" style={{ color: "var(--muted)" }}>
          Loading…
        </p>
      </div>
    );
  }

  if (isError || !data) {
    return <LoginGate />;
  }

  return (
    <div className="flex flex-col h-screen" style={{ background: "var(--bg)" }}>
      <TopNav />
      <main className="flex-1 overflow-auto">
        <Routes>
          <Route path="/" element={<MyWeek />} />
          <Route path="/team" element={<TeamBandwidth />} />
          <Route path="/leadership" element={<LeadershipRollup />} />
          <Route path="/projects" element={<ProjectsPage />} />
        </Routes>
      </main>
    </div>
  );
}

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <WeekProvider>
        <BrowserRouter>
          <AppShell />
        </BrowserRouter>
      </WeekProvider>
    </QueryClientProvider>
  );
}
