#!/usr/bin/env python3

import argparse
from PIL import Image, ImagePalette
from os.path import exists


def process_file(filename, width, height, has_palette):
    input_file = open(filename, 'rb')
    input_data = input_file.read()
    input_file.close()

    image_data = bytearray(width * height)
    row_size = ((width + 15) // 16) * 2
    plane_size = row_size * height
    plane_count = 5

    for p in range(plane_count):
        plane_data = input_data[p * plane_size:(p + 1) * plane_size]
        for y in range(height):
            bit_count = 0
            offset = 0
            for x in range(width):
                if bit_count == 0:
                    bit_data = plane_data[y * row_size + offset]
                    bit_count = 8
                    offset += 1
                bit_count -= 1
                bit = bit_data >> bit_count & 1
                image_data[y * width + x] = image_data[y * width + x] | bit << p

    if has_palette:
        color_count = 32
        palette_data = bytearray(color_count * 3)
        palette_offset = len(input_data) - color_count * 2
        for p in range(color_count):
            palette_data[3 * p] = input_data[palette_offset + p * 2] << 4
            palette_data[3 * p + 1] = (input_data[palette_offset + p * 2 + 1] >> 4) << 4
            palette_data[3 * p + 2] = (input_data[palette_offset + p * 2 + 1] & 0x0F) << 4

        img = Image.frombytes('P', (width, height), image_data)
        img.putpalette(ImagePalette.ImagePalette('RGB', palette_data))
        img.save(f'{filename}.png')
    else:
        for i in range(len(image_data)):
            image_data[i] <<= 3
        img = Image.frombytes('L', (width, height), image_data)
        img.save(f'{filename}.png')


parser = argparse.ArgumentParser(description='Extract Amiga images from Dylan Dog: Through the Looking Glass data files')
parser.add_argument('catalog_filepath', help='full path to catalog file I0')
parser.add_argument('file_id', type=int)

args = parser.parse_args()

try:
    catalog_file = open(args.catalog_filepath, 'rb')
    catalog_data = catalog_file.read()
    catalog_file.close()

except FileNotFoundError:
    print('Unable to find catalog file. Aborting.')
    exit(1)

if args.file_id < 1 or args.file_id > 66:
    print('File ID must be in range [1..66]. Aborting.')
    exit(2)

offset = (args.file_id - 1) * 8
width = int.from_bytes(catalog_data[offset:offset + 2])
height = catalog_data[offset + 4]
has_palette = catalog_data[offset + 7] != 2

for suffix in ('', 'e', 'i'):
    filename = f'I{args.file_id}{suffix}_'
    print(f'Looking for data file {filename}...')
    if exists(filename):
        print(f'Found file {filename}, processing...')
        process_file(filename, width, height, has_palette)
else:
    print('Data file not found. Aborting.')
    exit(3)

print('Done.')
