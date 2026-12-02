from __future__ import annotations

from dataclasses import dataclass, field

from src.errors import MachineError

MEMORY_SIZE = 65536
REGISTER_COUNT = 128
WORD_SIZE = 4
MIN_ADDRESS = 0
OPCODE_WIDTH = 6
OPCODE_MASK = (1 << OPCODE_WIDTH) - 1

LOAD_CONST_CODE = 21
READ_CODE = 16
STORE_CODE = 0
POW_CODE = 7

INSTRUCTION_LAYOUTS = {
    LOAD_CONST_CODE: (("A", 6), ("B", 12), ("C", 7)),
    READ_CODE: (("A", 6), ("B", 16), ("C", 7)),
    STORE_CODE: (("A", 6), ("B", 7), ("C", 7)),
    POW_CODE: (("A", 6), ("B", 7), ("C", 10), ("D", 7)),
}

INSTRUCTION_SIZES = {
    LOAD_CONST_CODE: 4,
    READ_CODE: 4,
    STORE_CODE: 3,
    POW_CODE: 4,
}


@dataclass
class Machine:
    """Unified byte memory, register file and instruction pointer."""

    memory: bytearray
    program_size: int
    registers: list[int] = field(
        default_factory=lambda: [MIN_ADDRESS] * REGISTER_COUNT
    )
    program_counter: int = MIN_ADDRESS
    executed_instructions: int = MIN_ADDRESS


def create_machine(program: bytes) -> Machine:
    """Load machine code at address zero in the unified memory."""
    if not program:
        raise MachineError("Бинарная программа пуста")
    if len(program) > MEMORY_SIZE:
        raise MachineError("Программа превышает размер памяти УВМ")
    memory = bytearray(MEMORY_SIZE)
    memory[:len(program)] = program
    return Machine(memory=memory, program_size=len(program))


def _read_word(memory: bytearray, address: int) -> int:
    """Read one little-endian word from unified memory."""
    end_address = address + WORD_SIZE
    if address < MIN_ADDRESS or end_address > len(memory):
        raise MachineError(f"Чтение за границами памяти: {address}")
    return int.from_bytes(memory[address:end_address], "little")


def _write_word(memory: bytearray, address: int, value: int) -> None:
    """Write one little-endian word into unified memory."""
    end_address = address + WORD_SIZE
    if address < MIN_ADDRESS or end_address > len(memory):
        raise MachineError(f"Запись за границами памяти: {address}")
    memory[address:end_address] = value.to_bytes(WORD_SIZE, "little")


def _decode_instruction(
    memory: bytearray,
    pc: int,
    program_size: int,
) -> tuple[int, dict, int]:
    """Decode an instruction at the supplied program counter."""
    opcode = memory[pc] & OPCODE_MASK
    if opcode not in INSTRUCTION_LAYOUTS:
        raise MachineError(f"Неизвестный код операции: {opcode}")

    size = INSTRUCTION_SIZES[opcode]
    end_address = pc + size
    if end_address > program_size:
        raise MachineError("Команда выходит за границы бинарной программы")

    packed = int.from_bytes(memory[pc:end_address], "little")
    fields = {}
    shift = MIN_ADDRESS
    for name, width in INSTRUCTION_LAYOUTS[opcode]:
        mask = (1 << width) - 1
        fields[name] = (packed >> shift) & mask
        shift += width
    return opcode, fields, size


def _execute_instruction(machine: Machine, opcode: int, fields: dict) -> None:
    """Execute one supported instruction of stage 3."""
    if opcode == LOAD_CONST_CODE:
        machine.registers[fields["C"]] = fields["B"]
        return
    if opcode == READ_CODE:
        machine.registers[fields["C"]] = _read_word(
            machine.memory,
            fields["B"],
        )
        return
    if opcode == STORE_CODE:
        address = machine.registers[fields["C"]]
        value = machine.registers[fields["B"]]
        _write_word(machine.memory, address, value)
        return
    raise MachineError("Команда POW относится к следующему этапу")


def run_machine(machine: Machine) -> Machine:
    """Execute instructions until the end of the loaded program."""
    while machine.program_counter < machine.program_size:
        opcode, fields, size = _decode_instruction(
            machine.memory,
            machine.program_counter,
            machine.program_size,
        )
        _execute_instruction(machine, opcode, fields)
        machine.program_counter += size
        machine.executed_instructions += 1
    return machine


def dump_memory(machine: Machine, start: int, end: int) -> dict:
    """Create a JSON-ready dump of aligned inclusive word addresses."""
    if start < MIN_ADDRESS or end >= MEMORY_SIZE or start > end:
        raise MachineError("Некорректный диапазон памяти для дампа")
    if start % WORD_SIZE or end % WORD_SIZE:
        raise MachineError("Адреса дампа должны быть кратны размеру слова")

    cells = []
    for address in range(start, end + WORD_SIZE, WORD_SIZE):
        cells.append({
            "address": address,
            "value": _read_word(machine.memory, address),
        })
    return {
        "start_address": start,
        "end_address": end,
        "executed_instructions": machine.executed_instructions,
        "memory": cells,
    }
