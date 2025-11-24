import React, { useRef, useState } from "react";

export default function Capture({ onFile }) {
  const videoRef = useRef(null);
  const canvasRef = useRef(null);
  const [streaming, setStreaming] = useState(false);

  async function startCamera() {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "environment" }, audio: false });
      videoRef.current.srcObject = stream;
      await videoRef.current.play();
      setStreaming(true);
    } catch (e) {
      alert("Camera access denied or not available");
    }
  }

  function stopCamera() {
    const stream = videoRef.current?.srcObject;
    if (stream) stream.getTracks().forEach(t => t.stop());
    if (videoRef.current) videoRef.current.srcObject = null;
    setStreaming(false);
  }

  function capture() {
    const video = videoRef.current;
    const canvas = canvasRef.current;
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    canvas.getContext("2d").drawImage(video, 0, 0);
    canvas.toBlob((blob) => {
      const file = new File([blob], "capture.png", { type: "image/png" });
      onFile(file);
    }, "image/png");
  }

  function onFileInput(e) {
    const file = e.target.files[0];
    if (file) onFile(file);
  }

  return (
    <div>
      <div style={{ marginBottom: 8 }}>
        <button onClick={startCamera}>Start Camera</button>
        <button onClick={stopCamera} style={{ marginLeft: 8 }}>Stop Camera</button>
        <button onClick={capture} style={{ marginLeft: 8 }}>Capture</button>
      </div>

      <div>
        <video ref={videoRef} style={{ width: 360, height: 270, background: "#000" }} />
      </div>

      <canvas ref={canvasRef} style={{ display: "none" }} />

      <div style={{ marginTop: 12 }}>
        <input type="file" accept="image/*" onChange={onFileInput} />
      </div>
    </div>
  );
}
