# from pyzbar.pyzbar import decode
# import cv2

# cap = cv2.VideoCapture(0)

# while True:
#     ret, frame = cap.read()
#     if not ret:
#         break

#     barcodes = decode(frame)
#     for barcode in barcodes:
#         print("Detected:", barcode.data.decode("utf-8"))

#     cv2.imshow("Scanner", frame)
#     if cv2.waitKey(1) & 0xFF == ord("q"):
#         break

# cap.release()
# cv2.destroyAllWindows()
from flask import Flask, render_template, Response, jsonify
import cv2
from pyzbar.pyzbar import decode

app = Flask(__name__)
cap = cv2.VideoCapture(0)
latest_roll = ""

students = {"101": "Alice", "102": "Bob", "103": "Charlie"}

def generate_frames():
    global latest_roll
    while True:
        ret, frame = cap.read()
        if not ret:
            continue

        for barcode in decode(frame):
            roll = barcode.data.decode("utf-8")
            latest_roll = roll
            x, y, w, h = barcode.rect
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)

        ret, buffer = cv2.imencode(".jpg", frame)
        frame_bytes = buffer.tobytes()
        yield (b"--frame\r\n"
               b"Content-Type: image/jpeg\r\n\r\n" + frame_bytes + b"\r\n")

@app.route("/video")
def video():
    return Response(generate_frames(),
                    mimetype="multipart/x-mixed-replace; boundary=frame")

# Endpoint to get latest roll number
@app.route("/roll")
def roll():
    global latest_roll
    return jsonify({"roll": latest_roll})

@app.route("/")
def index():
    return render_template("index.html")

if __name__ == "__main__":
    app.run(host='0.0.0.0', debug=True)
