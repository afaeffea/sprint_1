from PIL import Image
from pyzbar.pyzbar import decode

def decode_qr_from_image(path: str) -> str:
    try:
        image = Image.open(path)
        decoded_objects = decode(image)
        if decoded_objects:
            return decoded_objects[0].data.decode("utf-8")
        return "Не удалось распознать QR-код"
    except Exception as e:
        return f"Ошибка: {e}"
