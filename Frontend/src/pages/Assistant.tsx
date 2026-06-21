import { useRef, useState, useEffect } from "react";
import { sendChat } from "../api/endpoints";
import { getErrorMessage } from "../utils/error";

interface Message {
  role: "user" | "bot";
  text: string;
  suggestions?: string[];
}

export default function Assistant() {
  const [messages, setMessages] = useState<Message[]>([
    {
      role: "bot",
      text:
        "Bonjour ! Je suis l'assistant IA de PlantCare (100% local). Posez-moi une " +
        "question sur une maladie, un traitement ou l'utilisation de l'application.",
      suggestions: [
        "Quels sont les symptômes du mildiou de la tomate ?",
        "Comment faire un diagnostic par image ?",
        "Comment exporter un rapport PDF ?",
      ],
    },
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const endRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const ask = async (text: string) => {
    if (!text.trim()) return;
    setMessages((m) => [...m, { role: "user", text }]);
    setInput("");
    setLoading(true);
    try {
      const res = await sendChat(text);
      setMessages((m) => [
        ...m,
        { role: "bot", text: res.answer, suggestions: res.suggestions },
      ]);
    } catch (err) {
      setMessages((m) => [...m, { role: "bot", text: getErrorMessage(err) }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="mx-auto max-w-3xl px-4 py-8">
      <h1 className="text-3xl font-bold text-leaf-900">Assistant IA spécialisé 🤖</h1>
      <p className="mt-1 text-leaf-600">
        spaCy + recherche sémantique locale — aucune donnée envoyée vers un service externe.
      </p>

      <div className="card mt-6 flex h-[60vh] flex-col">
        <div className="flex-1 space-y-4 overflow-y-auto pr-2">
          {messages.map((m, idx) => (
            <div
              key={idx}
              className={`flex ${m.role === "user" ? "justify-end" : "justify-start"}`}
            >
              <div
                className={`max-w-[80%] whitespace-pre-line rounded-2xl px-4 py-2 text-sm ${
                  m.role === "user"
                    ? "bg-leaf-600 text-white"
                    : "bg-leaf-50 text-leaf-800 ring-1 ring-leaf-100"
                }`}
              >
                {m.text}
                {m.suggestions && m.suggestions.length > 0 && (
                  <div className="mt-2 flex flex-wrap gap-2">
                    {m.suggestions.map((s) => (
                      <button
                        key={s}
                        onClick={() => ask(s)}
                        className="rounded-full bg-white px-3 py-1 text-xs text-leaf-700 ring-1 ring-leaf-200 hover:bg-leaf-100"
                      >
                        {s}
                      </button>
                    ))}
                  </div>
                )}
              </div>
            </div>
          ))}
          {loading && <div className="text-sm text-leaf-500">L'assistant réfléchit…</div>}
          <div ref={endRef} />
        </div>

        <form
          className="mt-4 flex gap-2"
          onSubmit={(e) => {
            e.preventDefault();
            ask(input);
          }}
        >
          <input
            className="input"
            placeholder="Posez votre question…"
            value={input}
            onChange={(e) => setInput(e.target.value)}
          />
          <button className="btn-primary" disabled={loading}>
            Envoyer
          </button>
        </form>
      </div>
    </div>
  );
}
