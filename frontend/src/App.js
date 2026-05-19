import React, { useState } from "react";

import "./App.css";

function App() {

  const [file, setFile] = useState(null);

  const [question, setQuestion] = useState("");

  const [answer, setAnswer] = useState("");

  const [fileType, setFileType] = useState("");

  const [summary, setSummary] = useState("");

  const [startTime, setStartTime] = useState(null);

  const [mediaURL, setMediaURL] = useState("");

  const [darkMode, setDarkMode] = useState(true);


  // =========================
  // UPLOAD FILE
  // =========================

  const uploadFile = async () => {

    if (!file) {

      alert("Please select a file");

      return;
    }

    const formData = new FormData();

    formData.append("file", file);

    const fileName = file.name.toLowerCase();

    const isAudio =
      fileName.endsWith(".mp3") ||
      fileName.endsWith(".wav") ||
      fileName.endsWith(".m4a");

    const isPDF =
      fileName.endsWith(".pdf");

    const isVideo =
      fileName.endsWith(".mp4") ||
      fileName.endsWith(".mov") ||
      fileName.endsWith(".avi");

    let url = "";

    // AUDIO
    if (isAudio) {

      url = "http://127.0.0.1:8000/upload-audio";

      setFileType("audio");
    }

    // VIDEO
    else if (isVideo) {

      url = "http://127.0.0.1:8000/upload-video";

      setFileType("video");
    }

    // PDF
    else if (isPDF) {

      url = "http://127.0.0.1:8000/upload";

      setFileType("pdf");
    }

    else {

      alert("Unsupported file type");

      return;
    }

    const response = await fetch(url, {

      method: "POST",

      body: formData
    });

    const data = await response.json();

    console.log(data);

    alert("File uploaded successfully");
  };


  // =========================
  // GENERATE SUMMARY
  // =========================

  const generateSummary = async () => {

    const response = await fetch(
      "http://127.0.0.1:8000/generate-summary"
    );

    const data = await response.json();

    setSummary(data.summary);
  };


  // =========================
  // ASK QUESTION
  // =========================

  const askQuestion = async () => {

    let chatUrl = "";

    // AUDIO
    if (fileType === "audio") {

      chatUrl = "http://127.0.0.1:8000/audio-chat";
    }

    // VIDEO
    else if (fileType === "video") {

      chatUrl = "http://127.0.0.1:8000/audio-chat";
    }

    // PDF
    else if (fileType === "pdf") {

      chatUrl = "http://127.0.0.1:8000/chat";
    }

    else {

      alert("Please upload a file first");

      return;
    }

    const response = await fetch(chatUrl, {

      method: "POST",

      headers: {
        "Content-Type": "application/json"
      },

      body: JSON.stringify({
        question: question
      })
    });

    const data = await response.json();

    console.log(data);

    // AUDIO OR VIDEO
    if (
      fileType === "audio" ||
      fileType === "video"
    ) {

      setStartTime(data.start);

      setAnswer(
        `
Answer:
${data.answer}

Start Time:
${data.start}

End Time:
${data.end}
`
      );
    }

    // PDF
    else {

      setAnswer(data.answer);
    }
  };


  // =========================
  // PLAY MEDIA
  // =========================

  const playRelevantPart = () => {

    const mediaPlayer =
      document.getElementById("mediaPlayer");

    if (!mediaPlayer) {

      alert("No media player found");

      return;
    }

    mediaPlayer.currentTime = startTime;

    mediaPlayer.play();
  };


  return (

    <div className={darkMode ? "app dark" : "app light"}>

      {/* HEADER */}

      <div className="header">

        <h1>
          RAG Multimodal Chatbot
        </h1>

        <button
          className="theme-btn"
          onClick={() =>
            setDarkMode(!darkMode)
          }
        >
          {darkMode ? "☀ Light" : "🌙 Dark"}
        </button>

      </div>


      {/* UPLOAD SECTION */}

      <div className="upload-bar">

        <input
          type="file"
          onChange={(e) => {

            const selectedFile =
              e.target.files[0];

            setFile(selectedFile);

            setMediaURL(
              URL.createObjectURL(selectedFile)
            );

            // RESET UI
            setSummary("");

            setAnswer("");

            setStartTime(null);
          }}
        />

        <button onClick={uploadFile}>
          Upload
        </button>

        <button onClick={generateSummary}>
          Generate Summary
        </button>

      </div>


      {/* DASHBOARD */}

      <div className="dashboard">


        {/* SUMMARY PANEL */}

        <div className="panel summary-panel">

          <h2>Summary</h2>

          <div className="scroll-box">

            <pre>{summary}</pre>

          </div>

        </div>


        {/* CHAT PANEL */}

        <div className="panel chat-panel">

          <h2>Ask Questions</h2>

          <div className="question-box">

            <input
              type="text"
              placeholder="Ask question..."
              value={question}
              onChange={(e) =>
                setQuestion(e.target.value)
              }
            />

            <button onClick={askQuestion}>
              Ask
            </button>

          </div>

          <div className="scroll-box answer-box">

            <pre>{answer}</pre>

          </div>

        </div>


        {/* MEDIA PANEL */}

        <div className="panel media-panel">

          <h2>Uploaded Media</h2>

          {
            fileType === "audio" && (

              <audio
                id="mediaPlayer"
                controls
                src={mediaURL}
              />
            )
          }

          {
            fileType === "video" && (

              <video
                id="mediaPlayer"
                controls
                src={mediaURL}
              />
            )
          }

          {
            startTime !== null && (

              <button
                className="play-btn"
                onClick={playRelevantPart}
              >

                ▶ Play Relevant Part

              </button>
            )
          }

        </div>

      </div>

    </div>
  );
}

export default App;