import { Link, NavLink, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate("/");
  };

  const linkClass = ({ isActive }: { isActive: boolean }) =>
    `px-3 py-2 rounded-lg text-sm font-medium transition ${
      isActive ? "bg-leaf-100 text-leaf-800" : "text-leaf-700 hover:bg-leaf-50"
    }`;

  return (
    <header className="sticky top-0 z-50 border-b border-leaf-100 bg-white/90 backdrop-blur">
      <nav className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3">
        <Link to="/" className="flex items-center gap-2 text-xl font-extrabold text-leaf-700">
          <span className="text-2xl">🌿</span> PlantCare<span className="text-leaf-500">AI</span>
        </Link>
        <div className="flex items-center gap-1">
          <NavLink to="/" className={linkClass} end>
            Accueil
          </NavLink>
          <NavLink to="/diseases" className={linkClass}>
            Centre des maladies
          </NavLink>
          {user && (
            <>
              <NavLink to="/dashboard" className={linkClass}>
                Dashboard
              </NavLink>
              <NavLink to="/assistant" className={linkClass}>
                Assistant IA
              </NavLink>
            </>
          )}
        </div>
        <div className="flex items-center gap-2">
          {user ? (
            <>
              <NavLink to="/profile" className={linkClass}>
                {user.first_name}
              </NavLink>
              <button onClick={handleLogout} className="btn-outline py-1.5 text-sm">
                Déconnexion
              </button>
            </>
          ) : (
            <>
              <Link to="/login" className="btn-outline py-1.5 text-sm">
                Connexion
              </Link>
              <Link to="/register" className="btn-primary py-1.5 text-sm">
                Inscription
              </Link>
            </>
          )}
        </div>
      </nav>
    </header>
  );
}
