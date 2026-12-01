import struct
import zlib


def save_image_to_png(filename, image):
    def chunk(chunk_type, data):
        content = chunk_type + data
        return (
            struct.pack(">I", len(data))
            + content
            + struct.pack(">I", zlib.crc32(content) & 0xFFFFFFFF)
        )

    width = image.width
    height = image.height
    row_size = width * 4
    pixel_data = bytearray()

    # Tak jak w oryginale: pierwszy wiersz bufora zapisany na dole obrazu.
    for y in range(height - 1, -1, -1):
        start = y * row_size
        pixel_data.append(0)
        pixel_data.extend(image.screen[start:start + row_size])

    with open(filename, "wb") as file:
        file.write(b"\x89PNG\r\n\x1a\n")
        file.write(chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)))
        file.write(chunk(b"IDAT", zlib.compress(pixel_data)))
        file.write(chunk(b"IEND", b""))

    return 0
