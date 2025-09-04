from flask import Flask, request, jsonify
import boto3
import os

app = Flask(__name__)

# AWS S3 Configuration
AWS_ACCESS_KEY = "YOUR_ACCESS_KEY"
AWS_SECRET_KEY = "YOUR_SECRET_KEY"
BUCKET_NAME = "your-bucket-name"
s3 = boto3.client('s3', aws_access_key_id=AWS_ACCESS_KEY, aws_secret_access_key=AWS_SECRET_KEY)

# Upload File
@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400

    s3.upload_fileobj(file, BUCKET_NAME, file.filename)
    return jsonify({"message": f"{file.filename} uploaded successfully"}), 200

# List Files
@app.route('/files', methods=['GET'])
def list_files():
    response = s3.list_objects_v2(Bucket=BUCKET_NAME)
    files = [obj['Key'] for obj in response.get('Contents', [])]
    return jsonify({"files": files})

# Download File
@app.route('/download/<filename>', methods=['GET'])
def download_file(filename):
    file_url = s3.generate_presigned_url('get_object',
                                         Params={'Bucket': BUCKET_NAME, 'Key': filename},
                                         ExpiresIn=3600)
    return jsonify({"download_url": file_url})

if __name__ == "__main__":
    app.run(debug=True)
