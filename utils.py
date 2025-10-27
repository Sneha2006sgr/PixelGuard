"""
Utility Functions Module
Helper functions for file operations and data conversion
"""

import os
from typing import Tuple
from PIL import Image


def read_file(file_path: str) -> bytes:
    """
    Read file content as binary data

    Args:
        file_path: Path to the file

    Returns:
        File content as bytes
    """
    with open(file_path, 'rb') as f:
        return f.read()


def write_file(file_path: str, data: bytes) -> None:
    """
    Write binary data to file

    Args:
        file_path: Path to save the file
        data: Binary data to write
    """
    with open(file_path, 'wb') as f:
        f.write(data)


def load_image(file_path: str) -> Image.Image:
    """
    Load image from file

    Args:
        file_path: Path to image file

    Returns:
        PIL Image object

    Raises:
        ValueError: If file is not a valid image
    """
    try:
        image = Image.open(file_path)
        # Verify it's a valid image
        image.verify()
        # Reopen after verify (verify closes the file)
        image = Image.open(file_path)
        return image
    except Exception as e:
        raise ValueError(f"Invalid image file: {str(e)}") from e


def save_image(image: Image.Image, file_path: str, format: str = 'PNG') -> None:
    """
    Save image to file

    Args:
        image: PIL Image object
        file_path: Path to save the image
        format: Image format (PNG or JPEG)
    """
    # Use PNG for lossless compression to preserve hidden data
    image.save(file_path, format=format, quality=100)


def format_file_size(size_bytes: int) -> str:
    """
    Format file size in human-readable format

    Args:
        size_bytes: Size in bytes

    Returns:
        Formatted string (e.g., "1.5 KB")
    """
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.2f} KB"
    else:
        return f"{size_bytes / (1024 * 1024):.2f} MB"


def get_file_extension(file_path: str) -> str:
    """
    Get file extension from file path

    Args:
        file_path: Path to file

    Returns:
        File extension (e.g., '.png')
    """
    return os.path.splitext(file_path)[1].lower()


def validate_image_format(file_path: str) -> bool:
    """
    Validate if file is a supported image format

    Args:
        file_path: Path to image file

    Returns:
        True if supported, False otherwise
    """
    supported_formats = ['.png', '.jpg', '.jpeg', '.bmp']
    extension = get_file_extension(file_path)
    return extension in supported_formats
