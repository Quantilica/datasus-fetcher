"""Tipos da extensão Rust (PYO3) que o pacote usa.

O módulo é um `.so` compilado (``src/lib.rs``); sem o stub o pyright não enxerga
``decompress``/``decompress_bytes``. Os nomes e assinaturas espelham
``#[pyfunction]`` de ``src/lib.rs``.
"""

def decompress(input_path: str, output_path: str) -> int: ...
def decompress_bytes(input_bytes: bytes) -> bytes: ...
