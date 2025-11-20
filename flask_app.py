import flask
import os
import numpy as np
from flask import Flask, render_template, request, jsonify
from utils.crawl_result import get_respond
from utils.extend import getName
# from utils.videoto3D import Videoto3D # dont use for product
from utils.videoto3D_v2 import Videoto3D
from utils.load_tf import I3D_Model
from utils.label_mapping import get_mapping
import base64
import sys
from utils.split_video_sequence import Splitor
import tensorflow as tf

# Khởi tạo model
try:
    model = I3D_Model('models')
    videoto3D = Videoto3D(224, 224, 3, 32)
    splitor = Splitor(224, 224, 'models_activate')
    CLASSES = get_mapping()
    print("--- Load model AI thành công! ---")
except Exception as e:
    print(f"--- Cảnh báo: Không thể load model AI ({e}) ---")
    model = None

app = Flask(__name__)

# --- HÀM XỬ LÝ CHÍNH ĐÃ ĐƯỢC SỬA LỖI ---
def get_result(keyword):
    try:
        # Hàm này bây giờ trả về Vimeo ID (ví dụ: 676619829)
        id_video = get_respond(keyword)
        if id_video is not None:
            # QUAN TRỌNG: Chỉ trả về ID, KHÔNG thêm link YouTube vào trước nữa
            URL = id_video
            status = 'true'
            return URL, status
        else:
            result = 'Không có từ cần tra trong cơ sở dữ liệu.'
            status = 'false'
            return result, status
    except Exception as e:
        print(f"Lỗi hệ thống trong get_result: {e}")
        result = 'Hệ thống gặp sự cố'
        status = 'false'
        return result, status

def predict(path_video):
    if model is None: return "Model chưa load", 0.0
    X = videoto3D.covert2array(path_video)
    pred = model.predict([X])[0]
    argsort = np.argsort(pred)
    idex_max = argsort[-1]
    label = CLASSES[str(idex_max)]
    coff = pred[idex_max]
    return label, coff

def predict_sequence(path_video_sequence):
    if model is None: return "Model chưa load", 0.0
    splitor.split_video(path_video_sequence)
    arr_frame = splitor.get_arr_frame()
    pred = model.predict(arr_frame)
    idx_max = np.argmax(pred, axis=1)
    words = ""
    conff = 0
    for i, idx in enumerate(idx_max):
        words += CLASSES[str(idx)] + " , "
        conff += pred[i][idx]
    splitor.sub_video = []
    return words, conff/arr_frame.shape[0]

@app.route("/", methods=['GET'])
def main():
    return render_template('index.html')

@app.route('/vnsl', methods=['POST', 'GET'])
def vn_sl():
    if request.method == 'POST':
        keyword = request.form.get('keyword')
        print(f"Nhận yêu cầu tìm kiếm: {keyword}")
        result, status = get_result(keyword)
        
        # Kết quả trả về bây giờ chỉ là ID video (ví dụ: '676619829')
        respond = {'src': result, 'success': status}
        print(f"--- Trả về JSON cho client: {respond} ---") 
        return jsonify(respond)
        
    return "Không hỗ trợ phương thức get"

@app.route('/slvn', methods=['POST'])
def sl_vn():
    if request.method == 'POST':
        try:
            blod_data = request.form['data']
            blod_data = blod_data.split(',')[1]
            video_string = base64.b64decode(blod_data)
            name = getName('mp4')
            
            if not os.path.exists('video'):
                os.makedirs('video')
                
            file_path = os.path.join('video', name)
            with open(file_path, 'wb') as f_vid:
                f_vid.write(video_string)

            label, coff = predict(file_path)
            return jsonify({'label': label, 'conff': str(coff), 'success': 'true'})
        except Exception as e:
            print(f"Lỗi predict: {e}")
            return jsonify({'success': 'false', 'error': str(e)})

@app.route('/slvn-sequence', methods=['POST'])
def sl_vn_sequence():
    if request.method == 'POST':
        try:
            blod_data = request.form['data']
            blod_data = blod_data.split(',')[1]
            video_string = base64.b64decode(blod_data)
            name = getName('mp4')
            
            if not os.path.exists('video'):
                os.makedirs('video')

            file_path = os.path.join('video', name)
            with open(file_path, 'wb') as f_vid:
                f_vid.write(video_string)

            label, coff = predict_sequence(file_path)
            return jsonify({'label': label, 'conff': str(coff), 'success': 'true'})
        except Exception as e:
             print(f"Lỗi predict sequence: {e}")
             return jsonify({'success': 'false', 'error': str(e)})

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000, debug=False)