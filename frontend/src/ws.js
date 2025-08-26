export function openSummarySocket(jobId, onMessage, onOpen, onClose) {
    const loc = window.location;
    const protocol = loc.protocol === "https:" ? "wss" : "ws";
    const host = loc.hostname + (loc.port ? `:${loc.port}` : "");
    const url = `${protocol}://${host}/ws/summarize/${jobId}/`;
    const ws = new WebSocket(url);
    ws.onopen = (e) => onOpen && onOpen(e);
    ws.onmessage = (e) => {
      const data = JSON.parse(e.data);
      onMessage && onMessage(data);
    };
    ws.onclose = (e) => onClose && onClose(e);
    return ws;
  }
  