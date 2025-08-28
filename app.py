from flask import Flask, render_template, request, jsonify, send_from_directory
from stego_utils import encode_message, decode_message
from werkzeug.utils import secure_filename
import os

# Initialize Flask
app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = "uploads"

# Make sure uploads folder exists
if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/encode", methods=["POST"])
def encode():
    try:
        if "image" not in request.files or "message" not in request.form:
            return jsonify({"success": False, "error": "No file or message provided"})

        image = request.files["image"]
        message = request.form["message"]

        if image.filename == "":
            return jsonify({"success": False, "error": "No selected file"})

        filename = secure_filename(image.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        image.save(filepath)

        # Save encoded image
        output_filename = "encoded_" + filename
        output_path = os.path.join(app.config['UPLOAD_FOLDER'], output_filename)

        encode_message(filepath, message, output_path)

        return jsonify({"success": True, "output": output_filename})

    except Exception as e:
        return jsonify({"success": False, "error": f"Encoding failed: {str(e)}"})


@app.route("/decode", methods=["POST"])
def decode():
    try:
        if "image" not in request.files:
            return jsonify({"success": False, "error": "No file uploaded"})

        image = request.files["image"]

        if image.filename == "":
            return jsonify({"success": False, "error": "No selected file"})

        filename = secure_filename(image.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        image.save(filepath)

        try:
            hidden_message = decode_message(filepath)
            return jsonify({"success": True, "message": hidden_message})
        except Exception as decode_err:
            return jsonify({"success": False, "error": f"Decoding failed: {str(decode_err)}"})

    except Exception as e:
        return jsonify({"success": False, "error": f"Server error: {str(e)}"})


# Serve uploaded files
@app.route("/uploads/<filename>")
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)


if __name__ == "__main__":
    app.run(debug=True)
