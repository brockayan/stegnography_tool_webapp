from PIL import Image, ImageFile

# Allow truncated images to load without crashing
ImageFile.LOAD_TRUNCATED_IMAGES = True  


# ===================== HELPERS =====================
def _message_to_bin(message: str) -> str:
    """Convert text message to binary string."""
    return ''.join([format(ord(i), "08b") for i in message])


def _bin_to_message(binary_data: str) -> str:
    """Convert binary string back to text."""
    chars = []
    for i in range(0, len(binary_data), 8):
        byte = binary_data[i:i+8]
        if len(byte) == 8:
            chars.append(chr(int(byte, 2)))
    return ''.join(chars)


# ===================== ENCODING =====================
def encode_message(input_path: str, message: str, output_path: str) -> bool:
    """Embed a secret message into an image and save as PNG."""
    img = Image.open(input_path).convert("RGB")
    encoded = img.copy()
    width, height = img.size
    index = 0

    # Add delimiter to detect end of message
    message += "====="
    binary_message = _message_to_bin(message)
    message_length = len(binary_message)

    for row in range(height):
        for col in range(width):
            if index < message_length:
                r, g, b = img.getpixel((col, row))

                if index < message_length:
                    r = (r & ~1) | int(binary_message[index])
                    index += 1
                if index < message_length:
                    g = (g & ~1) | int(binary_message[index])
                    index += 1
                if index < message_length:
                    b = (b & ~1) | int(binary_message[index])
                    index += 1

                encoded.putpixel((col, row), (r, g, b))
            else:
                break
        if index >= message_length:
            break

    encoded.save(output_path, format="PNG")  # always save as PNG
    return True


# ===================== DECODING =====================
def decode_message(input_path: str) -> str:
    """Extract hidden message from an image."""
    img = Image.open(input_path).convert("RGB")
    binary_data = ""
    width, height = img.size

    for row in range(height):
        for col in range(width):
            r, g, b = img.getpixel((col, row))
            binary_data += str(r & 1)
            binary_data += str(g & 1)
            binary_data += str(b & 1)

    # Break into 8-bit chunks
    all_bytes = [binary_data[i:i+8] for i in range(0, len(binary_data), 8)]

    decoded_data = ""
    for byte in all_bytes:
        if len(byte) < 8:
            continue
        decoded_data += chr(int(byte, 2))
        if decoded_data.endswith("====="):
            return decoded_data.replace("=====", "")

    return "No hidden message found"
