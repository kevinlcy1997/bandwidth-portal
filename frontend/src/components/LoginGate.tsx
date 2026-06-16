import { useState } from "react";
import { useRegister, useLogin } from "../api/hooks";
import { AxiosError } from "axios";

export default function LoginGate() {
  const [mode, setMode] = useState<"login" | "register">("login");
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  const register = useRegister();
  const login = useLogin();

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setError("");

    if (mode === "register") {
      register.mutate(
        { name, email, password },
        {
          onError: (err) => {
            const msg =
              err instanceof AxiosError
                ? err.response?.data?.detail ?? "Registration failed"
                : "Registration failed";
            setError(String(msg));
          },
        },
      );
    } else {
      login.mutate(
        { email, password },
        {
          onError: (err) => {
            const msg =
              err instanceof AxiosError
                ? err.response?.data?.detail ?? "Login failed"
                : "Login failed";
            setError(String(msg));
          },
        },
      );
    }
  };

  const isPending = register.isPending || login.isPending;

  return (
    <div
      className="min-h-screen flex items-center justify-center"
      style={{ background: "var(--bg)" }}
    >
      <form
        onSubmit={handleSubmit}
        className="rounded-xl p-8 w-full max-w-sm shadow-xl"
        style={{ background: "var(--panel)" }}
      >
        <h2
          className="text-xl font-bold mb-1"
          style={{ color: "var(--text)" }}
        >
          Bandwidth Portal
        </h2>
        <p className="text-sm mb-5" style={{ color: "var(--muted)" }}>
          {mode === "login" ? "Sign in to continue" : "Create your account"}
        </p>

        {error && (
          <p className="text-sm mb-3 px-3 py-2 rounded-lg" style={{ color: "var(--red)", background: "rgba(231,76,60,0.1)" }}>
            {error}
          </p>
        )}

        <div className="space-y-3">
          {mode === "register" && (
            <input
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="Full name"
              required
              className="modal-input"
            />
          )}
          <input
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            type="email"
            placeholder="Email"
            required
            className="modal-input"
          />
          <input
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            type="password"
            placeholder="Password"
            required
            minLength={8}
            className="modal-input"
          />
        </div>

        <button
          type="submit"
          disabled={isPending}
          className="w-full mt-5 py-2.5 rounded-lg text-sm font-medium transition-colors disabled:opacity-50"
          style={{ background: "var(--accent)", color: "#fff" }}
        >
          {isPending
            ? "Please wait…"
            : mode === "login"
              ? "Sign In"
              : "Create Account"}
        </button>

        <p className="text-center text-xs mt-4" style={{ color: "var(--muted)" }}>
          {mode === "login" ? (
            <>
              No account?{" "}
              <button
                type="button"
                onClick={() => { setMode("register"); setError(""); }}
                className="underline"
                style={{ color: "var(--accent)" }}
              >
                Register
              </button>
            </>
          ) : (
            <>
              Already have an account?{" "}
              <button
                type="button"
                onClick={() => { setMode("login"); setError(""); }}
                className="underline"
                style={{ color: "var(--accent)" }}
              >
                Sign in
              </button>
            </>
          )}
        </p>
      </form>
    </div>
  );
}
