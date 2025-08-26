// When YouTube page loads, try to scrape the transcript element (YouTube UI can vary).
function getTranscriptText() {
    // this is a best-effort: YouTube's transcript DOM changes; the extension may use the player API or the "open transcript" UI.
    const transcriptElems = document.querySelectorAll("#transcript-segment-list ytd-transcript-segment-renderer");
    if (transcriptElems && transcriptElems.length) {
      return Array.from(transcriptElems).map(e => e.innerText).join("\n");
    }
    // fallback: try to read expanded subtitles lines
    const captions = document.querySelectorAll(".captions-text span");
    if (captions.length) {
      return Array.from(captions).map(s => s.innerText).join(" ");
    }
    return null;
  }
  
  chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
    if (msg === "capture_transcript") {
      const text = getTranscriptText();
      sendResponse({ transcript: text });
    }
  });

  