const API_URL = process.env.REACT_APP_API_URL || "http://127.0.0.1:8000/api/predict/";

export async function sendImageFile(file) {
  const form = new FormData();
  form.append("image", file);
  const res = await fetch(API_URL, { method: "POST", body: form });
  return await res.json();
}
