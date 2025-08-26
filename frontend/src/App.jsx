import React, {useState} from "react";
import UploadPanel from "./components/UploadPanel";
import LiveSummary from "./components/LiveSummary";

export default function App(){
  const [jobId, setJobId] = useState(null);
  return (
    <div style={{padding:20}}>
      <h1>Multi-Modal Summarizer</h1>
      <UploadPanel onSubmit={(id)=>setJobId(id)} />
      {jobId && <LiveSummary jobId={jobId} />}
    </div>
  );
}
