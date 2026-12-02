import unittest
from pathlib import Path

from src.cpu import create_machine, dump_memory, run_machine
from src.errors import MachineError


COPY_HEX_PATH = Path(__file__).parent / "examples" / "copy_array.hex"
LOAD_CONST_BYTES = bytes.fromhex("D5 12 20 00")
POW_BYTES = bytes.fromhex("87 25 45 05")


def read_copy_program() -> bytes:
    """Read the binary test program from its text hex fixture."""
    return bytes.fromhex(COPY_HEX_PATH.read_text(encoding="utf-8"))


class CpuTests(unittest.TestCase):
    def test_copy_array_program(self):
        machine = run_machine(create_machine(read_copy_program()))
        dump = dump_memory(machine, 128, 172)
        values = [cell["value"] for cell in dump["memory"]]
        expected = [10, 20, 30, 0, 0, 0, 0, 0, 10, 20, 30, 0]
        self.assertEqual(values, expected)

    def test_unified_memory_contains_program_bytes(self):
        machine = create_machine(LOAD_CONST_BYTES)
        self.assertEqual(
            machine.memory[:len(LOAD_CONST_BYTES)],
            LOAD_CONST_BYTES,
        )

    def test_load_constant_updates_register(self):
        machine = run_machine(create_machine(LOAD_CONST_BYTES))
        self.assertEqual(machine.registers[8], 75)

    def test_pow_not_in_stage_three(self):
        machine = create_machine(POW_BYTES)
        with self.assertRaises(MachineError):
            run_machine(machine)

    def test_empty_program_is_rejected(self):
        with self.assertRaises(MachineError):
            create_machine(b"")

    def test_truncated_instruction_is_rejected(self):
        machine = create_machine(bytes([21, 0]))
        with self.assertRaises(MachineError):
            run_machine(machine)

    def test_invalid_dump_range(self):
        machine = create_machine(LOAD_CONST_BYTES)
        with self.assertRaises(MachineError):
            dump_memory(machine, 5, 12)


if __name__ == "__main__":
    unittest.main()
