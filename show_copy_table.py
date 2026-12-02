import json
from pathlib import Path

SOURCE_ADDRESSES = (128, 132, 136)
TARGET_ADDRESSES = (160, 164, 168)


def load_memory(path: Path) -> dict[int, int]:
    document = json.loads(path.read_text(encoding="utf-8"))
    return {
        cell["address"]: cell["value"]
        for cell in document["memory"]
    }


def main() -> int:
    memory = load_memory(Path("memory.json"))
    print("Исходный адрес | Значение | Целевой адрес | Значение | Проверка")
    print("-" * 69)

    all_copied = True
    for source, target in zip(SOURCE_ADDRESSES, TARGET_ADDRESSES):
        source_value = memory[source]
        target_value = memory[target]
        copied = source_value == target_value
        status = "OK" if copied else "ОШИБКА"
        all_copied = all_copied and copied
        print(
            f"{source:14} | {source_value:8} | "
            f"{target:13} | {target_value:8} | {status}"
        )

    if all_copied:
        print("\nКопирование массива выполнено правильно.")
        return 0

    print("\nОбнаружено несовпадение значений.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
