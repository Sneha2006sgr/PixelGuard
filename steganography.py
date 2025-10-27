"""
LSB Steganography Module
Implements Least Significant Bit embedding and extraction
"""

from PIL import Image
import io


class SteganographyHandler:
    """Handles LSB steganography operations"""

    HEADER_SIZE = 4  # 4 bytes for data length
    MAX_FILE_SIZE = 10 * 1024  # 10 KB limit

    @staticmethod
    def calculate_capacity(image: Image.Image) -> int:
        """
        Calculate maximum data capacity in bytes

        Args:
            image: PIL Image object

        Returns:
            Maximum capacity in bytes
        """
        width, height = image.size
        # 3 color channels (RGB), 1 bit per channel = 3 bits per pixel
        # 8 bits = 1 byte
        total_bits = width * height * 3
        total_bytes = total_bits // 8
        # Subtract header size
        return total_bytes - SteganographyHandler.HEADER_SIZE

    @staticmethod
    def embed_data(image: Image.Image, data: bytes) -> Image.Image:
        """
        Embed data into image using LSB steganography

        Args:
            image: Cover image (PIL Image)
            data: Binary data to embed

        Returns:
            Stego-image with embedded data

        Raises:
            ValueError: If data is too large for the image
        """
        # Convert image to RGB if not already
        if image.mode != 'RGB':
            image = image.convert('RGB')

        # Check capacity
        capacity = SteganographyHandler.calculate_capacity(image)
        if len(data) > capacity:
            raise ValueError(f"Data size ({len(data)} bytes) exceeds image capacity ({capacity} bytes)")

        if len(data) > SteganographyHandler.MAX_FILE_SIZE:
            raise ValueError(f"Data size exceeds 10 KB limit")

        # Create a copy of the image
        stego_image = image.copy()
        pixels = stego_image.load()
        width, height = stego_image.size

        # Prepare data: length header (4 bytes) + actual data
        data_length = len(data)
        header = data_length.to_bytes(SteganographyHandler.HEADER_SIZE, byteorder='big')
        full_data = header + data

        # Convert data to binary string
        binary_data = ''.join(format(byte, '08b') for byte in full_data)
        data_index = 0
        data_len = len(binary_data)

        # Embed data into LSBs
        for y in range(height):
            for x in range(width):
                if data_index >= data_len:
                    break

                pixel = list(pixels[x, y])

                # Modify LSB of each color channel
                for i in range(3):  # R, G, B
                    if data_index < data_len:
                        # Clear LSB and set new bit
                        pixel[i] = (pixel[i] & 0xFE) | int(binary_data[data_index])
                        data_index += 1

                pixels[x, y] = tuple(pixel)

            if data_index >= data_len:
                break

        return stego_image

    @staticmethod
    def extract_data(image: Image.Image) -> bytes:
        """
        Extract hidden data from stego-image

        Args:
            image: Stego-image (PIL Image)

        Returns:
            Extracted binary data

        Raises:
            ValueError: If extraction fails or data is corrupted
        """
        # Convert image to RGB if not already
        if image.mode != 'RGB':
            image = image.convert('RGB')

        pixels = image.load()
        width, height = image.size

        binary_data = []

        # Extract all LSBs
        for y in range(height):
            for x in range(width):
                pixel = pixels[x, y]

                # Extract LSB from each color channel
                for i in range(3):  # R, G, B
                    binary_data.append(str(pixel[i] & 1))

        # Convert binary string to bytes
        binary_string = ''.join(binary_data)

        # Extract length header (first 4 bytes)
        header_bits = binary_string[:SteganographyHandler.HEADER_SIZE * 8]
        header_bytes = bytes(int(header_bits[i:i+8], 2) for i in range(0, len(header_bits), 8))
        data_length = int.from_bytes(header_bytes, byteorder='big')

        # Validate data length
        if data_length <= 0 or data_length > SteganographyHandler.MAX_FILE_SIZE:
            raise ValueError("Invalid data length. Image may not contain hidden data or is corrupted.")

        # Extract actual data
        data_start = SteganographyHandler.HEADER_SIZE * 8
        data_end = data_start + (data_length * 8)

        if data_end > len(binary_string):
            raise ValueError("Data extraction error. Insufficient data in image.")

        data_bits = binary_string[data_start:data_end]
        data_bytes = bytes(int(data_bits[i:i+8], 2) for i in range(0, len(data_bits), 8))

        return data_bytes
