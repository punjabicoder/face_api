import { useEffect, useRef, useState } from "react";
import axios from "axios";

const API = import.meta.env.VITE_API_URL;

export default function RecognizeForm() {
  const [file, setFile] = useState(null);
  const [imgUrl, setImgUrl] = useState("");
  const [result, setResult] = useState(null);
  const imgRef = useRef(null);

  useEffect(() => {
    if (!file) { setImgUrl(""); setResult(null); return; }
    const url = URL.createObjectURL(file);
    setImgUrl(url);
    return () => URL.revokeObjectURL(url);
  }, [file]);

  const onRecognize = async () => {
    setResult(null);
    if (!file) return;
    const form = new FormData();
    form.append("image", file);
    try {
      const { data } = await axios.post(`${API}/recognize/`, form, { headers: {"Content-Type":"multipart/form-data"} });
      setResult(data);
    } catch (err) {
      alert(err.response?.data?.detail || "Recognition failed.");
    }
  };

  const boxes = (() => {
    if (!result || !imgRef.current) return [];
    const naturalW = result.image_size?.width || imgRef.current.naturalWidth;
    const naturalH = result.image_size?.height || imgRef.current.naturalHeight;
    const displayW = imgRef.current.clientWidth;
    const displayH = imgRef.current.clientHeight;
    const sx = displayW / naturalW;
    const sy = displayH / naturalH;

    return result.faces.map(f => {
      const { top, right, bottom, left } = f.box;
      return {
        left: left * sx,
        top:  top * sy,
        width: (right - left) * sx,
        height:(bottom - top) * sy,
        label: `${f.label} (${Math.round(f.confidence*100)}%)`,
        raw: f
      };
    });
  })();

  return (
    <div style={{ display: "grid", gap: 12 }}>
      <input type="file" accept="image/*" onChange={e=>setFile(e.target.files[0])} />
      <button onClick={onRecognize} disabled={!file}>Recognize</button>

      <div style={{ position: "relative", maxWidth: 720 }}>
        {imgUrl && <img ref={imgRef} src={imgUrl} alt="preview" style={{ width: "100%", display: "block" }} />}
        {/* overlay */}
        {boxes.map((b, i) => (
          <div key={i}
               style={{
                 position:"absolute", left:b.left, top:b.top, width:b.width, height:b.height,
                 border:"2px solid", boxSizing:"border-box", pointerEvents:"none"
               }}>
            <div style={{
              position:"absolute", left:0, top:-22, padding:"2px 4px",
              background:"rgba(0,0,0,0.6)", color:"#fff", fontSize:12
            }}>{b.label}</div>
          </div>
        ))}
      </div>

      {result?.faces?.length > 0 && (
        <div>
          <h3>Detections</h3>
          <ul>
            {result.faces.map((f, i) => (
              <li key={i}>
                {f.label} — dist {f.distance} — conf {Math.round(f.confidence*100)}%
                &nbsp;[top:{f.box.top}, left:{f.box.left}, bottom:{f.box.bottom}, right:{f.box.right}]
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
