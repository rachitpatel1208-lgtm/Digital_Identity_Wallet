import os
import qrcode
from PIL import Image
from pyzbar.pyzbar import decode

def generate_qr_code(data, filepath=None, save_folder=None):
    if save_folder and not os.path.exists(save_folder):
        os.makedirs(save_folder, exist_ok=True)

    if filepath:
        final_path = filepath
    else:
        folder = save_folder or "."
        final_path = os.path.join(folder, "identity_qr.png")

    qr = qrcode.QRCode(version=1, box_size=10, border=4)
    qr.add_data(data)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")
    img.save(final_path)
    return final_path

def decode_qr_code(file_stream):
    img = Image.open(file_stream)
    decoded_objs = decode(img)
    for obj in decoded_objs:
        return obj.data.decode("utf-8")
    return None