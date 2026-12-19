#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CipherBreaker Web - Flask backend
Bọc class Core (core.py) thành các API JSON để giao diện web (templates/index.html) gọi qua fetch().
Không sửa logic mã hóa/thám mã gốc — chỉ thêm lớp giao tiếp HTTP.
"""

from flask import Flask, request, jsonify, render_template
from core import Core

app = Flask(__name__, template_folder='utils/template')

# Khởi tạo 1 Core dùng chung cho toàn bộ server (tương đương lúc main.py chạy `core = Core()`)
core = Core()
core.initialize(verbose=False)


def bad_request(msg):
    return jsonify({'success': False, 'error': msg}), 400


@app.route('/')
def index():
    return render_template('index.html', ciphers=core.get_cipher_list())


# ---------- MÃ HÓA / GIẢI MÃ ----------

def _extract_key(cipher_type, data):
    """Chuẩn hoá key nhận từ JSON body theo đúng định dạng Core cần."""
    if cipher_type == 'caesar':
        return int(data.get('key', 3)) % 26
    if cipher_type == 'affine':
        a = int(data.get('a', 5))
        b = int(data.get('b', 8))
        return (a, b)
    # vigenere / playfair / monoalphabetic dùng key dạng chuỗi
    key = (data.get('key') or '').strip().upper()
    return key


@app.route('/api/encrypt', methods=['POST'])
def api_encrypt():
    data = request.get_json(force=True) or {}
    cipher_type = data.get('cipher_type')
    plaintext = data.get('text', '')
    if cipher_type not in core.get_cipher_list():
        return bad_request(f'Cipher không hợp lệ: {cipher_type}')
    if not plaintext:
        return bad_request('Thiếu văn bản cần mã hóa')
    key = _extract_key(cipher_type, data)
    result = core.encrypt(plaintext, cipher_type, key)
    return jsonify(result)


@app.route('/api/decrypt', methods=['POST'])
def api_decrypt():
    data = request.get_json(force=True) or {}
    cipher_type = data.get('cipher_type')
    ciphertext = data.get('text', '')
    if cipher_type not in core.get_cipher_list():
        return bad_request(f'Cipher không hợp lệ: {cipher_type}')
    if not ciphertext:
        return bad_request('Thiếu văn bản cần giải mã')
    key = _extract_key(cipher_type, data)
    result = core.decrypt(ciphertext, cipher_type, key)
    return jsonify(result)


# ---------- THÁM MÃ (CRYPTANALYSIS) ----------

@app.route('/api/break/<cipher_type>', methods=['POST'])
def api_break(cipher_type):
    data = request.get_json(force=True) or {}
    ciphertext = data.get('text', '')
    if not ciphertext:
        return bad_request('Thiếu văn bản cần thám mã')

    top_n = int(data.get('top_n', 5))

    if cipher_type == 'caesar':
        result = core.break_caesar(ciphertext, top_n=top_n)
    elif cipher_type == 'affine':
        result = core.break_affine(ciphertext, top_n=top_n)
    elif cipher_type == 'vigenere':
        max_len = int(data.get('max_key_len', 20))
        result = core.break_vigenere(ciphertext, max_key_len=max_len)
    elif cipher_type == 'playfair':
        result = core.break_playfair(ciphertext, top_n=top_n)
    elif cipher_type == 'monoalphabetic':
        method = data.get('method', 'frequency')
        result = core.break_monoalphabetic(ciphertext, method=method)
    elif cipher_type == 'all':
        result = core.break_all(ciphertext)
    else:
        return bad_request(f'Không hỗ trợ thám mã: {cipher_type}')

    return jsonify(result)


# ---------- PHÂN TÍCH VĂN BẢN ----------

@app.route('/api/analyze', methods=['POST'])
def api_analyze():
    data = request.get_json(force=True) or {}
    text = data.get('text', '')
    if not text:
        return bad_request('Thiếu văn bản cần phân tích')
    result = core.analyze_text(text)
    return jsonify(result)


# ---------- THỐNG KÊ ----------

@app.route('/api/stats', methods=['GET'])
def api_stats():
    return jsonify(core.get_stats())


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
