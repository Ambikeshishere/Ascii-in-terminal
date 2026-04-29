import os
import shutil
import time
from PIL import Image, ImageEnhance, ImageFilter
from colorama import init

init()

ASCII_CHARS = " .'`^\",:;Il!i~+_-?][}{1)(|\\/*tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$"

def get_terminal_size():
    return shutil.get_terminal_size((100, 40))

def resize_image(image, new_width):
    width, height = image.size
    ratio = height / width
    new_height = int(new_width * ratio * 0.55)
    return image.resize((new_width, new_height))

def grayscale(image):
    return image.convert("L")

def enhance_image(image):
    image = ImageEnhance.Contrast(image).enhance(1.6)
    image = ImageEnhance.Sharpness(image).enhance(1.4)
    return image

def adaptive_brightness(image):
    return ImageEnhance.Brightness(image).enhance(1.2)

def edge_detect(image):
    return image.filter(ImageFilter.FIND_EDGES)

def pixel_to_ascii_char(pixel):
    scale = len(ASCII_CHARS) - 1
    return ASCII_CHARS[pixel * scale // 255]

def rgb_to_ansi(r, g, b):
    return f"\033[38;2;{r};{g};{b}m"

def clear_terminal():
    os.system('cls' if os.name == 'nt' else 'clear')

def image_to_ascii_terminal(image_path):
    try:
        image = Image.open(image_path).convert("RGB")
    except Exception as e:
        print("Error loading image:", e)
        return

    term_width, term_height = get_terminal_size()
    new_width = term_width - 10

    image = resize_image(image, new_width)
    image = enhance_image(image)
    image = adaptive_brightness(image)

    gray = grayscale(image)
    edges = edge_detect(gray)

    pixels_gray = list(gray.getdata()) # pyright: ignore[reportArgumentType]
    pixels_edge = list(edges.getdata()) # pyright: ignore[reportArgumentType]
    pixels_color = list(image.getdata()) # pyright: ignore[reportArgumentType]

    width, height = image.size

    buffer = [[" " for _ in range(width)] for _ in range(height)]
    color_buffer = [["" for _ in range(width)] for _ in range(height)]

    total_pixels = width * height
    delay = 1 / total_pixels if total_pixels > 0 else 0

    clear_terminal()

    for i in range(total_pixels):
        y = i // width
        x = i % width

        g = pixels_gray[i]
        e = pixels_edge[i]
        r, g_col, b = pixels_color[i]

        char = "@" if e > 50 else pixel_to_ascii_char(g)
        color = rgb_to_ansi(r, g_col, b)

        buffer[y][x] = char
        color_buffer[y][x] = color

        output = ""
        for row in range(height):
            line = ""
            for col in range(width):
                c = buffer[row][col]
                colr = color_buffer[row][col]
                line += f"{colr}{c}\033[0m"
            padding = max((term_width - len(line)) // 2, 0)
            output += " " * padding + line + "\n"

        print("\033[H" + output, end="")
        time.sleep(delay)

if __name__ == "__main__":
    path = "image.jpg"
    image_to_ascii_terminal(path)