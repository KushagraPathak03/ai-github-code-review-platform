"use client";

import { useState, type FormEvent } from "react";

type Finding = {
  fingerprint: string;
  rule_id: string;
  severity: string;
  start_line: number;
  end_line: number;
  description: string;
  evidence: string;
  remediation: string;
};

export default function Home() {
  const [path, setPath] = useState("example.py");
  const [source, setSource] = useState("");
  const [findings, setFindings] = useState<Finding[] | null>(null);
  const [error, setError] = useState("");
  const [pending, setPending] = useState(false);

  async function review(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setPending(true);
    setError("");
    setFindings(null);
    try {
      const response = await fetch("/api/v1/static-reviews", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ path, source }),
        signal: AbortSignal.timeout(10000),
      });
      if (response.status === 422) {
        setError("Enter a relative .py file path and valid source text.");
      } else if (!response.ok) {
        setError("The review could not be completed. Check that the API is running.");
      } else {
        const result: { findings: Finding[] } = await response.json();
        setFindings(result.findings);
      }
    } catch {
      setError("The review request failed or timed out.");
    } finally {
      setPending(false);
    }
  }

  return (
    <main>
      <header>
        <h1>Python static review</h1>
        <p>Check a Python file for syntax errors and common maintainability issues.</p>
      </header>
      <div className="workspace">
        <form onSubmit={review}>
          <label htmlFor="path">Relative file path</label>
          <input id="path" value={path} onChange={(event) => setPath(event.target.value)}
            maxLength={256} required />
          <label htmlFor="source">Python source</label>
          <textarea id="source" value={source} onChange={(event) => setSource(event.target.value)}
            spellCheck={false} maxLength={64000} required />
          <button disabled={pending}>{pending ? "Reviewing…" : "Run static review"}</button>
        </form>
        <section aria-labelledby="findings" aria-live="polite" aria-busy={pending}>
          <h2 id="findings">Findings</h2>
          {error && <p role="alert">{error}</p>}
          {!error && findings === null && <p>{pending ? "Analyzing source…" : "Run a review to see findings."}</p>}
          {findings?.length === 0 && <p>No findings from the enabled rules.</p>}
          {findings?.map((finding) => (
            <article key={finding.fingerprint}>
              <small>{finding.rule_id} · {finding.severity} · Line {finding.start_line}
                {finding.end_line > finding.start_line && `–${finding.end_line}`}</small>
              <h3>{finding.description}</h3>
              <p>{finding.evidence} {finding.remediation}</p>
            </article>
          ))}
        </section>
      </div>
    </main>
  );
}
