import { useState, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { getErrorMessage } from "../utils/error";

export default function Register() {
  const { register } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({
    first_name: "",
    last_name: "",
    email: "",
    password: "",
  });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const update = (key: keyof typeof form) => (e: { target: { value: string } }) =>
    setForm((f) => ({ ...f, [key]: e.target.value }));

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      await register(form);
      navigate("/dashboard");
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="mx-auto flex max-w-md flex-col px-4 py-16">
      <div className="card">
        <h1 className="text-2xl font-bold text-leaf-900">Inscription</h1>
        <form onSubmit={handleSubmit} className="mt-6 space-y-4">
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="label">Prénom</label>
              <input className="input" value={form.first_name} onChange={update("first_name")} required />
            </div>
            <div>
              <label className="label">Nom</label>
              <input className="input" value={form.last_name} onChange={update("last_name")} required />
            </div>
          </div>
          <div>
            <label className="label">Email</label>
            <input type="email" className="input" value={form.email} onChange={update("email")} required />
          </div>
          <div>
            <label className="label">Mot de passe (min. 6 caractères)</label>
            <input
              type="password"
              className="input"
              value={form.password}
              onChange={update("password")}
              minLength={6}
              required
            />
          </div>
          {error && <p className="text-sm text-red-600">{error}</p>}
          <button type="submit" className="btn-primary w-full" disabled={loading}>
            {loading ? "Création…" : "Créer mon compte"}
          </button>
        </form>
        <p className="mt-4 text-center text-sm text-leaf-600">
          Déjà inscrit ?{" "}
          <Link to="/login" className="font-semibold text-leaf-700">
            Connectez-vous
          </Link>
        </p>
      </div>
    </div>
  );
}
