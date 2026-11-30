import React, { useState, useEffect } from "react";
import { createRoot } from "react-dom/client";
import { rule, sample, choices, label } from "./model";
import type { Role, Entry, Rule, Sample, Case } from "./model";
import "./style.css";

async function api(path: string, auth: string, body?: unknown) {
  const res = await fetch("/api/" + path, {
    method: body === undefined ? "GET" : "POST",
    headers: { Authorization: auth, "Content-Type": "application/json" },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  const data = await res.json();
  if (!res.ok)
    throw Error(
      Array.isArray(data.detail)
        ? data.detail
            .map(
              (e: { loc: string[]; msg: string }) =>
                e.loc.slice(1).join(".") + " " + e.msg,
            )
            .join("；")
        : data.detail,
    );
  return data;
}
function Editor({
  initial,
  save,
}: {
  initial: Entry;
  save: (data: Entry) => Promise<void>;
}) {
  const [fields, set] = useState<Entry>({ ...initial }),
    [busy, setBusy] = useState(false);
  return (
    <form
      onSubmit={async (e) => {
        e.preventDefault();
        setBusy(true);
        try {
          await save(fields);
        } finally {
          setBusy(false);
        }
      }}
    >
      <fieldset>
        <legend>
          {"version" in initial ? "发布标准版本" : "登记化验样品"}
        </legend>
        <div className="fields">
          {Object.keys(initial)
            .filter(
              (k) => !k.startsWith("lower_") || fields.operator === "outside",
            )
            .filter(
              (k) =>
                !k.startsWith("instrument_") || fields.basis === "deviation",
            )
            .map((k) => {
              const change = (raw: string) => {
                const number =
                  typeof initial[k] === "number" || k === "instrument_value";
                set((current) => {
                  const next = {
                    ...current,
                    [k]: raw === "" ? null : number ? Number(raw) : raw,
                  };
                  if (k === "operator" && raw !== "outside")
                    for (const f of [
                      "lower_standard",
                      "lower_warning",
                      "lower_abnormal",
                    ])
                      next[f] = null;
                  if (
                    k === "basis" &&
                    raw === "reading" &&
                    "instrument_id" in current
                  ) {
                    next.instrument_id = null;
                    next.instrument_value = null;
                  }
                  return next;
                });
              };
              return (
                <label key={k}>
                  {label(k)}
                  {choices[k] ? (
                    <select
                      value={String(fields[k])}
                      onChange={(e) => change(e.target.value)}
                    >
                      {choices[k].map((x) => (
                        <option key={x} value={x}>
                          {label(x)}
                        </option>
                      ))}
                    </select>
                  ) : (
                    <input
                      required
                      value={fields[k] ?? ""}
                      type={
                        typeof initial[k] === "number" ||
                        k === "instrument_value"
                          ? "number"
                          : k === "effective_from"
                            ? "date"
                            : "text"
                      }
                      step="any"
                      onChange={(e) => change(e.target.value)}
                    />
                  )}
                </label>
              );
            })}
        </div>
        <button disabled={busy}>保存</button>
      </fieldset>
    </form>
  );
}
function Workspace({
  role,
  auth,
  logout,
}: {
  role: Role;
  auth: string;
  logout: () => void;
}) {
  const [tab, T] = useState("samples"),
    [rules, R] = useState<Rule[]>([]),
    [samples, S] = useState<Sample[]>([]),
    [cases, C] = useState<Case[]>([]),
    [logs, L] = useState<
      {
        id: string;
        actor: string;
        action: string;
        subject: string;
        occurred_at: string;
      }[]
    >([]),
    [err, E] = useState(""),
    [note, N] = useState<Record<string, string>>({});
  const refresh = async () => {
    const [r, s, c] = await Promise.all(
      ["rules", "samples", "cases"].map((p) => api(p, auth)),
    );
    R(r);
    S(s);
    C(c);
    if (role === "supervisor") L(await api("audit", auth));
  };
  useEffect(() => {
    refresh().catch((e) => E(e.message));
  }, [auth]);
  const save = async (path: string, body: unknown) => {
    try {
      await api(path, auth, body);
      await refresh();
      E("已保存");
    } catch (e) {
      E(String(e));
      await refresh().catch(() => undefined);
    }
  };
  const names: Record<string, string> = {
    samples: "化验记录",
    rules: "标准库",
    cases: "异常处理",
    audit: "审计",
  };
  return (
    <>
      <header>
        <h1>化学监督工作台</h1>
        <span>
          {label(role)}　<button onClick={logout}>退出</button>
        </span>
      </header>
      <nav>
        {Object.entries(names)
          .filter(([k]) => k !== "audit" || role === "supervisor")
          .map(([k, n]) => (
            <button
              aria-pressed={tab === k}
              key={k}
              onClick={() => {
                T(k);
                E("");
              }}
            >
              {n}
            </button>
          ))}
      </nav>
      <main>
        <h2>{names[tab]}</h2>
        <p role="status">{err}</p>
        {tab === "rules" && (
          <>
            {role === "supervisor" && (
              <Editor initial={rule} save={(v) => save("rules", v)} />
            )}{" "}
            {rules.map((r) => (
              <details key={r.id}>
                <summary>
                  {r.point} · {r.indicator} · v{r.version} · {r.effective_from}
                </summary>
                <p>
                  {r.source} § {r.clause}
                </p>
                <pre>{JSON.stringify(r, null, 2)}</pre>
              </details>
            ))}
          </>
        )}
        {tab === "samples" && (
          <>
            {role === "analyst" && (
              <Editor initial={sample} save={(v) => save("samples", v)} />
            )}{" "}
            {samples.map((s) => (
              <details key={s.sample_no}>
                <summary>
                  {s.sample_no} · {s.value} {s.unit} · {label(s.judgment)}
                </summary>
                <p>
                  评价值 {s.evaluated_value}　依据 {s.rule.source} §{" "}
                  {s.rule.clause} v{s.rule.version}
                </p>
                <p>
                  采样时间 {s.sampled_at} · 方法 {s.method}
                </p>
                {s.instrument_id && (
                  <p>
                    配对仪表 {s.instrument_id} · 仪表值 {s.instrument_value}{" "}
                    {s.unit}
                  </p>
                )}
                <pre>{JSON.stringify(s.rule, null, 2)}</pre>
              </details>
            ))}
          </>
        )}
        {tab === "cases" &&
          cases.map((c) => (
            <section key={c.sample_no}>
              <h3>
                {c.sample_no} · {label(c.status)}
              </h3>
              <p>
                {c.level} 级　期限 {new Date(c.due_at).toLocaleString()}{" "}
                {c.overdue ? "已超期" : ""}
              </p>
              <ol>
                {c.history.map((h, i) => (
                  <li key={i}>
                    {label(h.action)} · {label(h.actor)} · {h.note}
                  </li>
                ))}
              </ol>
              {role !== "viewer" && c.status !== "archived" && (
                <>
                  <label>
                    报告或处理意见
                    <input
                      value={note[c.sample_no] ?? ""}
                      onChange={(e) =>
                        N({ ...note, [c.sample_no]: e.target.value })
                      }
                    />
                  </label>
                  {[
                    ["report", "analyst", "open"],
                    ["review", "reviewer", "reported"],
                    ["approve", "supervisor", "reviewed"],
                    ["archive", "supervisor", "approved"],
                    ["escalate", "reviewer", "*"],
                    ["escalate", "supervisor", "*"],
                  ]
                    .filter(
                      ([, r, s]) =>
                        r === role &&
                        (s === c.status ||
                          (s === "*" &&
                            c.level < 3 &&
                            c.status !== "approved")),
                    )
                    .map(([action]) => (
                      <button
                        key={action}
                        disabled={!note[c.sample_no]?.trim()}
                        onClick={() =>
                          save(
                            "cases/" +
                              encodeURIComponent(c.sample_no) +
                              "/actions",
                            {
                              action,
                              revision: c.revision,
                              note: note[c.sample_no],
                            },
                          )
                        }
                      >
                        {label(action)}
                      </button>
                    ))}
                </>
              )}
            </section>
          ))}
        {tab === "audit" &&
          logs.map((l) => (
            <p key={l.id}>
              {l.occurred_at} · {label(l.actor)} · {l.action} · {l.subject}
            </p>
          ))}
      </main>
    </>
  );
}
function App() {
  const [role, R] = useState<Role>("viewer"),
    [pass, P] = useState(""),
    [auth, A] = useState(""),
    [error, E] = useState("");
  if (auth)
    return (
      <Workspace
        auth={auth}
        role={role}
        logout={() => {
          A("");
          P("");
        }}
      />
    );
  return (
    <main className="login">
      <h1>化学监督工作台</h1>
      <p>离线培训与模拟化验</p>
      <form
        onSubmit={async (e) => {
          e.preventDefault();
          try {
            const a = "Basic " + btoa(role + ":" + pass);
            await api("me", a);
            A(a);
            E("");
          } catch (e) {
            E(String(e));
          }
        }}
      >
        <label>
          角色
          <select value={role} onChange={(e) => R(e.target.value as Role)}>
            {["viewer", "analyst", "reviewer", "supervisor"].map((r) => (
              <option key={r} value={r}>
                {label(r)}
              </option>
            ))}
          </select>
        </label>
        <label>
          密码
          <input
            type="password"
            required
            value={pass}
            onChange={(e) => P(e.target.value)}
          />
        </label>
        <button>登录</button>
        <p role="alert">{error}</p>
      </form>
    </main>
  );
}
createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
);
