
"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { supabase } from "@/lib/supabase";

export default function Login() {
  const router = useRouter();

  const [mode, setMode] = useState<"in" | "up">("in");
  const [email, setEmail] = useState("");
  const [pw, setPw] = useState("");
  const [msg, setMsg] = useState("");
  const [busy, setBusy] = useState(false);

  async function go(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setMsg("");

    try {
      const { error, data } =
        mode === "in"
          ? await supabase.auth.signInWithPassword({
              email,
              password: pw,
            })
          : await supabase.auth.signUp({
              email,
              password: pw,
            });

      if (error) {
        setMsg(error.message);
        return;
      }

      if (mode === "up" && !data.session) {
        setMsg("Check your email to confirm your account, then sign in.");
        return;
      }

      router.replace("/");
    } catch {
      setMsg("Supabase is not configured. Use the local demo option below.");
    } finally {
      setBusy(false);
    }
  }

  function continueDemo() {
    router.replace("/");
  }

  return (
    <main className="min-h-screen grid place-items-center p-4">
      <form
        onSubmit={go}
        className="w-full max-w-sm bg-white border border-pale rounded p-5 space-y-3"
      >
        <div>
          <h1 className="text-lg font-semibold">DejaVu-AI</h1>
          <p className="text-ink/60">
            Ask once. Remember intelligently.
          </p>
        </div>

        <label className="block">
          Email
          <input
            className="in mt-1"
            type="email"
            required
            value={email}
            onChange={(e) => setEmail(e.target.value)}
          />
        </label>

        <label className="block">
          Password
          <input
            className="in mt-1"
            type="password"
            required
            minLength={8}
            value={pw}
            onChange={(e) => setPw(e.target.value)}
          />
        </label>

        {msg && (
          <p role="alert" className="text-red-700 text-sm">
            {msg}
          </p>
        )}

        <button className="btn w-full" disabled={busy}>
          {busy
            ? "Please wait..."
            : mode === "in"
              ? "Sign in"
              : "Create account"}
        </button>

        <button
          type="button"
          className="underline text-ink/70 text-sm"
          onClick={() => {
            setMode(mode === "in" ? "up" : "in");
            setMsg("");
          }}
        >
          {mode === "in"
            ? "Need an account? Register"
            : "Have an account? Sign in"}
        </button>

        <div className="border-t border-pale pt-3 space-y-2">
          <p className="text-center text-sm text-ink/60">
            Just exploring the project?
          </p>

          <button
            type="button"
            onClick={continueDemo}
            className="btn w-full"
          >
            Continue to Demo
          </button>

          <p className="text-xs text-center text-ink/50">
            Local development demo mode
          </p>
        </div>
      </form>
    </main>
  );
}
