import React, {useEffect, useState, useRef} from "react";
import { openSummarySocket } from "../ws";

export default function LiveSummary({jobId}) {
  const [messages, setMessages] = useState([]);
  const wsRef = useRef(null);

  useEffect(() => {
    if (!jobId) return;
    wsRef.current = openSummarySocket(jobId, (data) => {
      setMessages(prev => [...prev, data]);
    });
    return () => wsRef.current && wsRef.current.close();
  }, [jobId]);

  return (
    <div>
      <h3>Live Summary Stream</h3>
      <div style={{whiteSpace:"pre-wrap",border:"1px solid #ddd", padding:10, maxHeight:400, overflow:"auto"}}>
        {messages.map((m, i) => (<div key={i}><strong>{m.type}</strong>: {m.text || JSON.stringify(m)}</div>))}
      </div>
    </div>
  );
}
