#!/usr/bin/env bash
set -e
python tests/build_binary.py tests/examples/copy_array.hex copy_array.bin
python main.py --program copy_array.bin --dump memory.json --start 128 --end 172
