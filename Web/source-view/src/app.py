from flask import Flask, Response, abort, request
import os


app = Flask(__name__)
BASE_DIR = os.path.dirname(__file__)
FILES_DIR = os.path.join(BASE_DIR, "files")


@app.get("/")
def index() -> str:
    return """
    <h1>source-view</h1>
    <p>Try the downloader:</p>
    <ul>
      <li><a href="/download?file=notes.txt">notes.txt</a></li>
      <li><a href="/download?file=todo.txt">todo.txt</a></li>
    </ul>
    """


@app.get("/download")
def download() -> Response:
    name = request.args.get("file", "notes.txt")
    path = os.path.join(FILES_DIR, name)
    if not os.path.exists(path):
        abort(404)
    with open(path, "rb") as handle:
        return Response(handle.read(), mimetype="text/plain")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
