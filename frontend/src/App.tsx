import { useState } from 'react';
import { BrowserRouter as Router, Routes, Route, Link, useLocation } from 'react-router-dom';
import { Gift, Calculator, Menu, X } from 'lucide-react';
import Wishlist from './pages/Wishlist';
import HaulBuilder from './pages/HaulBuilder';

function NavItem({
  to,
  icon: Icon,
  label,
  onClick,
}: {
  to: string;
  icon: typeof Gift;
  label: string;
  onClick?: () => void;
}) {
  const location = useLocation();
  const isActive = location.pathname === to;

  return (
    <Link
      to={to}
      onClick={onClick}
      className={`flex items-center gap-3 px-4 py-3 rounded-lg transition-colors ${
        isActive
          ? 'bg-purple-600 text-white'
          : 'text-purple-200 hover:bg-purple-800 hover:text-white'
      }`}
    >
      <Icon size={20} />
      <span className="font-medium">{label}</span>
    </Link>
  );
}

export default function App() {
  const [isSidebarOpen, setIsSidebarOpen] = useState(false);

  return (
    <Router>
      <div className="flex flex-col md:flex-row min-h-screen bg-gray-100">
        {/* Mobile Header */}
        <header className="md:hidden flex items-center justify-between p-4 bg-purple-900 text-white shadow-md">
          <div className="flex items-center gap-2">
            <Gift className="text-purple-400" />
            <span className="font-bold text-lg">Wishlist</span>
          </div>
          <button
            onClick={() => setIsSidebarOpen(!isSidebarOpen)}
            className="p-2 -mr-2"
          >
            {isSidebarOpen ? <X /> : <Menu />}
          </button>
        </header>

        {/* Sidebar */}
        <aside
          className={`
            ${
              isSidebarOpen ? 'translate-x-0' : 'translate-x-full'
            }
            md:translate-x-0 fixed md:static inset-y-0 right-0 md:left-0 z-50
            w-64 bg-purple-900 text-purple-300 transition-transform duration-300 ease-in-out
            flex flex-col shadow-xl
          `}
        >
          <div className="md:flex items-center gap-3 p-6 border-b border-purple-800 hidden">
            <Gift size={28} className="text-purple-400" />
            <span className="font-bold text-xl text-white">Wishlist</span>
          </div>

          <nav className="flex-1 p-4 space-y-2 mt-4">
            <NavItem
              to="/"
              icon={Gift}
              label="Wishlist"
              onClick={() => setIsSidebarOpen(false)}
            />
            <NavItem
              to="/haul"
              icon={Calculator}
              label="Haul Builder"
              onClick={() => setIsSidebarOpen(false)}
            />
          </nav>

          <div className="p-4 border-t border-purple-800 text-xs text-center text-purple-500">
            &copy; 2026 Füvesi Magor
          </div>
        </aside>

        {/* Overlay for mobile sidebar */}
        {isSidebarOpen && (
          <div
            className="fixed inset-0 bg-black bg-opacity-50 z-40 md:hidden"
            onClick={() => setIsSidebarOpen(false)}
          />
        )}

        {/* Main Content */}
        <main className="flex-1 overflow-auto p-4 md:p-8">
          <div className="max-w-7xl mx-auto">
            <Routes>
              <Route path="/" element={<Wishlist />} />
              <Route path="/haul" element={<HaulBuilder />} />
            </Routes>
          </div>
        </main>
      </div>
    </Router>
  );
}
