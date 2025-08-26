import React, {useState} from "react";

export default function UploadPanel({onSubmit}) {
  const [text, setText] = useState("");
  const [sourceType, setSourceType] = useState("text");
  const handleSubmit = async () => {
    // call backend to create job
    const resp = await fetch("/api/submit/", {
      method: "POST",
      headers: {"Content-Type":"application/json"},
      body: JSON.stringify({source_type: sourceType, source_meta:{}, text})
    });
    const data = await resp.json();
    onSubmit(data.job_id);
  };
  return (
    <div>
      <h3>Paste transcript or paste a YouTube URL (extension auto-captures)</h3>
      <select value={sourceType} onChange={e=>setSourceType(e.target.value)}>
        <option value="text">Text</option>
        <option value="video">Video</option>
        <option value="pdf">PDF</option>
      </select>
      <textarea rows={12} cols={80} value={text} onChange={e=>setText(e.target.value)} />
      <div>
        <button onClick={handleSubmit}>Submit for Summarization</button>
      </div>
    </div>
  );
}

