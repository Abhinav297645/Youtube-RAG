import os
from flask import Flask, render_template, request, jsonify, session

from rag.transcript import get_transcript
from rag.chunker import chunk_text
from rag.vector_store import build_vector_store, load_vector_store, video_already_indexed
from rag.qa_chain import get_answer

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "dev-secret-change-me")

os.makedirs("data/chroma_store", exist_ok=True)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/process", methods=["POST"])
def process_video():
    url = request.form.get("youtube_url", "").strip()
    if not url:
        return jsonify({"status": "error", "message": "Please provide a YouTube URL."}), 400

    try:
        video_id, full_text, _ = get_transcript(url)

        already_indexed = video_already_indexed(video_id)
        chunks = chunk_text(full_text)
        build_vector_store(video_id, chunks)

        session["video_id"] = video_id

        return jsonify({
            "status": "success",
            "video_id": video_id,
            "num_chunks": len(chunks),
            "reused_existing": already_indexed,
        })
    except ValueError as e:
        return jsonify({"status": "error", "message": str(e)}), 400
    except Exception as e:
        return jsonify({"status": "error", "message": f"Unexpected error: {e}"}), 500


@app.route("/chat", methods=["GET"])
def chat():
    video_id = session.get("video_id")
    if not video_id:
        return render_template("index.html", error="Process a video first.")
    return render_template("chat.html", video_id=video_id)


@app.route("/ask", methods=["POST"])
def ask():
    payload = request.get_json(silent=True) or {}
    query = (payload.get("question") or payload.get("query") or request.form.get("query") or "").strip()
    video_id = session.get("video_id")

    if not video_id:
        return jsonify({"error": "No video processed yet. Go back and paste a link."}), 400
    if not query:
        return jsonify({"error": "Please type a question."}), 400

    try:
        store, filter_dict = load_vector_store(video_id)
        answer, sources = get_answer(store, filter_dict, query)
        return jsonify({"answer": answer})
    except Exception as e:
        return jsonify({"error": f"Failed to get an answer: {e}"}), 500


@app.route("/reset", methods=["POST"])
def reset():
    session.pop("video_id", None)
    return jsonify({"status": "success"})


if __name__ == "__main__":
    app.run(debug=True)
