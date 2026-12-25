"""Write bytes as a JSON file holding one gzipped, base64 string.

Some hosts will not serve .bin files to every visitor. They all serve JSON.
"""
import base64, gzip, json

def pack(path, data):
    with open(path, 'w') as f: json.dump({'gzip': base64.b64encode(gzip.compress(data, 9)).decode()}, f)
