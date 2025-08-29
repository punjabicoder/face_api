import { useState } from "react";
import axios from "axios";

const API = import.meta.env.VITE_API_URL;

export default function EnrollForm() {
  const [name, setName] = useState("");
  const [file, setFile] = useState(null);
  const [msg, setMsg] = useState("");

  const onSubmit = async (e) => {
    e.preventDefault();
    setMsg("");
    if (!name || !file) { setMsg("Please provide a name and an image."); return; }
    const form = new FormData();
    form.append("name", name);
    form.append("image", file);
    try {
      const { data } = await axios.post(`${API}/enroll/`, form, { headers: {"Content-Type":"multipart/form-data"} });
      setMsg(`Enrolled ${data.person.name} with ${data.faces_enrolled} face(s).`);
    } catch (err) {
      setMsg(err.response?.data?.detail || "Failed to enroll.");
    }
  };

  return (
    <form onSubmit={onSubmit}>
      <div style={{ display: "grid", gap: 12 }}>
        <input placeholder="Person name" value={name} onChange={e=>setName(e.target.value)} />
        <input type="file" accept="image/*" onChange={e=>setFile(e.target.files[0])} />
        <button type="submit">Enroll</button>
        {msg && <div>{msg}</div>}
      </div>
    </form>
  );
}
