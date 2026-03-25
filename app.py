import os
import json
from flask import Flask, render_template, request, send_file, jsonify
from huffman import compress, decompress
from werkzeug.utils import secure_filename

app = Flask(__name__)

UPLOAD_FOLDER = 'uploads'
COMPRESSED_FOLDER = 'compressed'
DECOMPRESSED_FOLDER = 'decompressed'

for folder in [UPLOAD_FOLDER, COMPRESSED_FOLDER, DECOMPRESSED_FOLDER]:
    os.makedirs(folder, exist_ok=True)

ALLOWED_EXTENSIONS = {
    'txt', 'log', 'csv', 'json', 'xml', 'html', 'css',
    'js', 'py', 'java', 'cpp', 'c', 'md', 'ts', 'yaml', 'yml', 'ini', 'cfg'
}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def format_size(size_bytes):
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 ** 2:
        return f"{size_bytes / 1024:.1f} KB"
    else:
        return f"{size_bytes / (1024 ** 2):.1f} MB"


# ── Pages ────────────────────────────────────────────────────────────────────

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/compress')
def compress_page():
    return render_template('compress.html')

@app.route('/decompress')
def decompress_page():
    return render_template('decompress.html')


# ── API: Compress ─────────────────────────────────────────────────────────────

@app.route('/api/compress', methods=['POST'])
def compress_route():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400

        file = request.files['file']

        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400

        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type. Only text-based files are allowed.'}), 400

        filename = secure_filename(file.filename)
        base_name = filename.rsplit('.', 1)[0] if '.' in filename else filename
        input_path = os.path.join(UPLOAD_FOLDER, filename)
        output_filename = base_name + '.huff'
        output_path = os.path.join(COMPRESSED_FOLDER, output_filename)

        file.save(input_path)
        original_size = os.path.getsize(input_path)

        stats = compress(input_path, output_path)
        compressed_size = os.path.getsize(output_path)

        # Clean up upload
        try:
            os.remove(input_path)
        except OSError:
            pass

        ratio = ((original_size - compressed_size) / original_size * 100) if original_size else 0

        response = send_file(
            output_path,
            as_attachment=True,
            download_name=output_filename,
            mimetype='application/octet-stream'
        )
        response.headers['X-Original-Size'] = str(original_size)
        response.headers['X-Compressed-Size'] = str(compressed_size)
        response.headers['X-Compression-Ratio'] = str(round(ratio, 2))
        response.headers['X-Original-Size-Human'] = format_size(original_size)
        response.headers['X-Compressed-Size-Human'] = format_size(compressed_size)
        return response

    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': f'Processing error: {str(e)}'}), 500


# ── API: Decompress ───────────────────────────────────────────────────────────

@app.route('/api/decompress', methods=['POST'])
def decompress_route():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400

        file = request.files['file']

        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400

        filename = secure_filename(file.filename)
        base_name = filename.rsplit('.', 1)[0] if '.' in filename else filename
        input_path = os.path.join(UPLOAD_FOLDER, filename)
        output_filename = base_name + '_decompressed.txt'
        output_path = os.path.join(DECOMPRESSED_FOLDER, output_filename)

        file.save(input_path)

        decompress(input_path, output_path)

        compressed_size = os.path.getsize(input_path)
        decompressed_size = os.path.getsize(output_path)

        # Clean up upload
        try:
            os.remove(input_path)
        except OSError:
            pass

        response = send_file(
            output_path,
            as_attachment=True,
            download_name=output_filename,
            mimetype='text/plain'
        )
        response.headers['X-Compressed-Size'] = str(compressed_size)
        response.headers['X-Decompressed-Size'] = str(decompressed_size)
        response.headers['X-Compressed-Size-Human'] = format_size(compressed_size)
        response.headers['X-Decompressed-Size-Human'] = format_size(decompressed_size)
        return response

    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': f'Processing error: {str(e)}'}), 500


if __name__ == '__main__':
    app.run(debug=True, port=5000)
