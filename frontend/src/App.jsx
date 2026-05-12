import { useState } from 'react';

const API_URL = 'http://127.0.0.1:8000/recommend';

function App() {
  const [problem, setProblem] = useState('I forget topics after reading.');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  async function handleSubmit(event) {
    event.preventDefault();
    setLoading(true);
    setError('');
    setResult(null);

    try {
      const response = await fetch(API_URL, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ problem }),
      });

      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || 'Something went wrong.');
      }
      setResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="page">
      <section className="hero">
        <p className="eyebrow">AI Study Coach</p>
        <h1>Study Technique Recommendation Agent</h1>
        <p>
          Enter a student problem. The agent explores multiple reasoning paths,
          scores possible techniques, and recommends the best learning method.
        </p>
      </section>

      <form className="card form" onSubmit={handleSubmit}>
        <label htmlFor="problem">Student problem</label>
        <textarea
          id="problem"
          value={problem}
          onChange={(event) => setProblem(event.target.value)}
          placeholder="Example: I understand lectures but cannot solve exam questions."
          rows="5"
        />
        <button disabled={loading || problem.trim().length < 5}>
          {loading ? 'Thinking...' : 'Get Recommendation'}
        </button>
      </form>

      {error && <div className="error">{error}</div>}

      {result && (
        <section className="result-grid">
          <div className="card full">
            <h2>Problem Identified</h2>
            <p>{result.problem_identified}</p>
          </div>

          <div className="card full">
            <h2>Reasoning Paths</h2>
            <div className="paths">
              {result.reasoning_paths.map((item, index) => (
                <article className="path" key={`${item.path}-${index}`}>
                  <div className="path-header">
                    <h3>{item.path}</h3>
                    <span>{item.score}/10</span>
                  </div>
                  <p><strong>Diagnosis:</strong> {item.diagnosis}</p>
                  <p><strong>Method:</strong> {item.possible_method}</p>
                  <p><strong>Why:</strong> {item.why}</p>
                </article>
              ))}
            </div>
          </div>

          <div className="card full recommendation">
            <h2>Final Recommendation</h2>
            <p>{result.final_recommendation}</p>
          </div>

          <div className="card full">
            <h2>Action Plan</h2>
            <ol>
              {result.action_plan.map((step, index) => (
                <li key={`${step}-${index}`}>{step}</li>
              ))}
            </ol>
          </div>

          {result.caution && (
            <div className="card full caution">
              <h2>Caution</h2>
              <p>{result.caution}</p>
            </div>
          )}
        </section>
      )}
    </main>
  );
}

export default App;
