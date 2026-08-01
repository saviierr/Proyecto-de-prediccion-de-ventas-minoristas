import Sidebar from "./Sidebar.jsx";
import Topbar from "./Topbar.jsx";

export default function AppShell({ children }) {
  return (
    <div className="app-shell shell-enter">
      <Sidebar />
      <main>
        <Topbar />
        <div className="content">{children}</div>
      </main>
    </div>
  );
}
