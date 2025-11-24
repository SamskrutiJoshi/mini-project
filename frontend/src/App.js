import React, { useState } from "react";
import Capture from "./capture";
import { sendImageFile } from "./api";
import "./styles.css";

function App() {
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  async function handleFile(file) {
    setLoading(true); setResult(null);
    try {
      const data = await sendImageFile(file);
      if (data.blood_group) setResult(data.blood_group);
      else if (data.error) setResult("Error: " + data.error);
      else setResult(JSON.stringify(data));
    } catch (err) {
      setResult("Network error: " + err.message);
    } finally { setLoading(false); }
  }

  return (
    <div className="container">
      <h1>Fingerprint → Blood Group</h1>
      <div className="card">
        <Capture onFile={handleFile} />
        <div className="status">
          {loading ? <div>Predicting…</div> : (result ? <div className="result">Result: <strong>{result}</strong></div> : <div>Upload or capture a fingerprint image.</div>)}
        </div>
      </div>
    </div>
  );
}

export default App;
