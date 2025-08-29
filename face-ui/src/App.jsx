import { useState } from "react";
import EnrollForm from "./EnrollForm";
import RecognizeForm from "./RecognizeForm";

export default function App() {
  const [tab, setTab] = useState("recognize");
  return (
    <div style={{ maxWidth: 960, margin: "40px auto", padding: 16 }}>
      <h1>Face Recognition Demo</h1>
      <div style={{ display: "flex", gap: 8, marginBottom: 16 }}>
        <button onClick={() => setTab("recognize")} disabled={tab==="recognize"}>Recognize</button>
        <button onClick={() => setTab("enroll")} disabled={tab==="enroll"}>Enroll</button>
      </div>
      {tab === "recognize" ? <RecognizeForm /> : <EnrollForm />}
      <footer style={{ marginTop: 32, opacity: 0.7 }}>
        <small>For dev use only. Threshold 0.6; HOG detector.</small>
      </footer>
    </div>
  );
}
