chrome.action.onClicked.addListener((tab) => {
    // ask content script for transcript and then POST to backend (or show popup)
    chrome.scripting.executeScript({
      target: { tabId: tab.id },
      func: () => {
        // communicate with content script
        return new Promise((resolve) => {
          chrome.tabs.sendMessage(tab.id, "capture_transcript", (response) => {
            resolve(response);
          });
        });
      }
    }).then((results) => {
      const resp = results[0].result;
      if (resp && resp.transcript) {
        // send to backend submit endpoint
        fetch("http://localhost:8000/api/submit/", {
          method: "POST",
          headers: {"Content-Type":"application/json"},
          body: JSON.stringify({source_type:"video", source_meta:{url:document.location.href, title:document.title}, text: resp.transcript})
        }).then(r=>r.json()).then(data=>{
          console.log("job created:", data.job_id);
          alert("Summarization job created: " + data.job_id);
        });
      } else {
        alert("Transcript not found on this page. Open 'Show transcript' in YouTube or paste transcript manually.");
      }
    });
  });
  