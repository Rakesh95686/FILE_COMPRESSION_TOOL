import heapq
import pickle
from collections import Counter


class Node:
    def __init__(self, char, freq):
        self.char = char
        self.freq = freq
        self.left = None
        self.right = None

    def __lt__(self, other):
        if self.freq == other.freq:
            # Tiebreak by char to ensure deterministic ordering
            a = self.char if self.char is not None else ''
            b = other.char if other.char is not None else ''
            return a < b
        return self.freq < other.freq


def build_tree(text):
    """Build Huffman tree from text."""
    if not text:
        raise ValueError("Cannot compress empty file")

    frequency = Counter(text)

    # Single unique character case
    if len(frequency) == 1:
        char = list(frequency.keys())[0]
        root = Node(char, frequency[char])
        return root

    heap = [Node(char, freq) for char, freq in frequency.items()]
    heapq.heapify(heap)

    while len(heap) > 1:
        left = heapq.heappop(heap)
        right = heapq.heappop(heap)
        merged = Node(None, left.freq + right.freq)
        merged.left = left
        merged.right = right
        heapq.heappush(heap, merged)

    return heap[0]


def build_codes(root):
    """Generate Huffman codes from tree."""
    if root is None:
        return {}

    # Single character case
    if root.char is not None:
        return {root.char: '0'}

    codes = {}

    def generate_code(node, current_code):
        if node is None:
            return
        if node.char is not None:
            codes[node.char] = current_code if current_code else '0'
            return
        generate_code(node.left, current_code + '0')
        generate_code(node.right, current_code + '1')

    generate_code(root, '')
    return codes


def compress(input_path, output_path):
    """Compress a text file using Huffman coding."""
    with open(input_path, 'r', encoding='utf-8', errors='replace') as f:
        text = f.read()

    if not text:
        raise ValueError("Cannot compress empty file")

    root = build_tree(text)
    codes = build_codes(root)

    # Encode the text
    encoded_text = ''.join(codes[char] for char in text)

    # Calculate padding needed to make bit length a multiple of 8
    padding = (8 - len(encoded_text) % 8) % 8
    encoded_text += '0' * padding

    # Convert to bytes
    b = bytearray()
    for i in range(0, len(encoded_text), 8):
        byte = encoded_text[i:i + 8]
        b.append(int(byte, 2))

    # Write compressed file:
    #   [1 byte padding] [pickled codes dict] [compressed bytes]
    with open(output_path, 'wb') as out:
        out.write(bytes([padding]))
        pickle.dump(codes, out)
        out.write(b)

    original_size = len(text.encode('utf-8'))
    compressed_size = len(b) + 1  # +1 for padding byte (approximate)
    ratio = ((original_size - compressed_size) / original_size * 100) if original_size else 0
    return {
        'original_size': original_size,
        'compressed_size': compressed_size,
        'ratio': round(ratio, 2)
    }


def decompress(input_path, output_path):
    """Decompress a Huffman encoded .huff file."""
    with open(input_path, 'rb') as f:
        padding_byte = f.read(1)
        if not padding_byte:
            raise ValueError("Invalid or corrupted .huff file")
        padding = padding_byte[0]

        try:
            codes = pickle.load(f)
        except Exception:
            raise ValueError("Could not read Huffman codes — file may be corrupted")

        compressed_data = f.read()

    if not compressed_data:
        raise ValueError("No compressed data found in file")

    # Reverse the codes dictionary
    reversed_codes = {v: k for k, v in codes.items()}

    # Convert bytes to bit string
    bit_string = ''.join(f'{byte:08b}' for byte in compressed_data)

    # Remove padding bits from the end
    if padding > 0:
        bit_string = bit_string[:-padding]

    # Decode the bit string
    decoded_text = []
    current_bits = ''

    for bit in bit_string:
        current_bits += bit
        if current_bits in reversed_codes:
            decoded_text.append(reversed_codes[current_bits])
            current_bits = ''

    if current_bits:
        raise ValueError("Decompression failed: bit stream has leftover bits — file may be corrupted")

    with open(output_path, 'w', encoding='utf-8') as out:
        out.write(''.join(decoded_text))
