import { useState, type FormEvent } from "react";
import { useAuth } from "../context/AuthContext";
import { changePassword, updateProfile } from "../api/endpoints";
import { getErrorMessage } from "../utils/error";

export default function Profile() {
  const { user, setUser } = useAuth();
  const [profile, setProfile] = useState({
    first_name: user?.first_name ?? "",
    last_name: user?.last_name ?? "",
    email: user?.email ?? "",
  });
  const [pwd, setPwd] = useState({ current_password: "", new_password: "" });
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");

  const saveProfile = async (e: FormEvent) => {
    e.preventDefault();
    setMsg("");
    setErr("");
    try {
      const updated = await updateProfile(profile);
      setUser(updated);
      setMsg("Profil mis à jour.");
    } catch (error) {
      setErr(getErrorMessage(error));
    }
  };

  const savePassword = async (e: FormEvent) => {
    e.preventDefault();
    setMsg("");
    setErr("");
    try {
      await changePassword(pwd.current_password, pwd.new_password);
      setPwd({ current_password: "", new_password: "" });
      setMsg("Mot de passe modifié.");
    } catch (error) {
      setErr(getErrorMessage(error));
    }
  };

  return (
    <div className="mx-auto max-w-3xl px-4 py-10">
      <h1 className="text-3xl font-bold text-leaf-900">Mon profil</h1>
      {msg && <p className="mt-4 rounded-lg bg-leaf-100 p-3 text-leaf-800">{msg}</p>}
      {err && <p className="mt-4 rounded-lg bg-red-50 p-3 text-red-700">{err}</p>}

      <form onSubmit={saveProfile} className="card mt-6 space-y-4">
        <h2 className="text-xl font-bold text-leaf-800">Informations</h2>
        <div className="grid grid-cols-2 gap-3">
          <div>
            <label className="label">Prénom</label>
            <input
              className="input"
              value={profile.first_name}
              onChange={(e) => setProfile({ ...profile, first_name: e.target.value })}
            />
          </div>
          <div>
            <label className="label">Nom</label>
            <input
              className="input"
              value={profile.last_name}
              onChange={(e) => setProfile({ ...profile, last_name: e.target.value })}
            />
          </div>
        </div>
        <div>
          <label className="label">Email</label>
          <input
            type="email"
            className="input"
            value={profile.email}
            onChange={(e) => setProfile({ ...profile, email: e.target.value })}
          />
        </div>
        <button className="btn-primary">Enregistrer</button>
      </form>

      <form onSubmit={savePassword} className="card mt-6 space-y-4">
        <h2 className="text-xl font-bold text-leaf-800">Changer le mot de passe</h2>
        <div>
          <label className="label">Mot de passe actuel</label>
          <input
            type="password"
            className="input"
            value={pwd.current_password}
            onChange={(e) => setPwd({ ...pwd, current_password: e.target.value })}
            required
          />
        </div>
        <div>
          <label className="label">Nouveau mot de passe</label>
          <input
            type="password"
            className="input"
            value={pwd.new_password}
            onChange={(e) => setPwd({ ...pwd, new_password: e.target.value })}
            minLength={6}
            required
          />
        </div>
        <button className="btn-primary">Modifier le mot de passe</button>
      </form>
    </div>
  );
}
