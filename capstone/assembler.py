import sys
from pathlib import Path

PREDEFINED_SYMBOLS = {
    "SP": 0,
    "LCL": 1,
    "ARG": 2,
    "THIS": 3,
    "THAT": 4,
    **{f"R{i}": i for i in range(16)},
    "SCREEN": 16384,
    "KBD": 24576,
}

COMP_TABLE = {
    # a = 0
    "0": "0101010",
    "1": "0111111",
    "-1": "0111010",
    "D": "0001100",
    "A": "0110000",
    "!D": "0001101",
    "!A": "0110001",
    "-D": "0001111",
    "-A": "0110011",
    "D+1": "0011111",
    "A+1": "0110111",
    "D-1": "0001110",
    "A-1": "0110010",
    "D+A": "0000010",
    "D-A": "0010011",
    "A-D": "0000111",
    "D&A": "0000000",
    "D|A": "0010101",
    # a = 1
    "M": "1110000",
    "!M": "1110001",
    "-M": "1110011",
    "M+1": "1110111",
    "M-1": "1110010",
    "D+M": "1000010",
    "D-M": "1010011",
    "M-D": "1000111",
    "D&M": "1000000",
    "D|M": "1010101",
}

DEST_TABLE = {
    "": "000",
    "M": "001",
    "D": "010",
    "MD": "011",
    "DM": "011",
    "A": "100",
    "AM": "101",
    "MA": "101",
    "AD": "110",
    "DA": "110",
    "AMD": "111",
    "ADM": "111",
    "MAD": "111",
    "MDA": "111",
    "DAM": "111",
    "DMA": "111",
}

JUMP_TABLE = {
    "": "000",
    "JGT": "001",
    "JEQ": "010",
    "JGE": "011",
    "JLT": "100",
    "JNE": "101",
    "JLE": "110",
    "JMP": "111",
}


def clean_line(raw: str) -> str:
    no_comment = raw.split("//", 1)[0]
    return no_comment.strip()


def first_pass(lines: list[str]) -> dict[str, int]:
    symbols = dict(PREDEFINED_SYMBOLS)
    seen_labels: set[str] = set()
    rom_address = 0

    for line in lines:
        cleaned = clean_line(line)
        if not cleaned:
            continue
        if cleaned.startswith("(") and cleaned.endswith(")"):
            label = cleaned[1:-1].strip()
            if label in seen_labels:
                print(f"Warning: duplicate label '({label})' found at ROM line {rom_address}.")
            seen_labels.add(label)
            if label not in symbols:
                symbols[label] = rom_address
        else:
            rom_address += 1

    return symbols


def parse_c_instruction(instr: str) -> str:
    dest_part = ""
    rest = instr
    if "=" in rest:
        dest_part, rest = rest.split("=", 1)

    comp_part = rest
    jump_part = ""
    if ";" in rest:
        comp_part, jump_part = rest.split(";", 1)

    comp_bits = COMP_TABLE[comp_part.strip()]
    dest_bits = DEST_TABLE[dest_part.strip()]
    jump_bits = JUMP_TABLE[jump_part.strip()]
    return f"111{comp_bits}{dest_bits}{jump_bits}"


def second_pass(lines: list[str], symbols: dict[str, int]) -> list[str]:
    binary_lines: list[str] = []
    next_var_addr = 16

    for line in lines:
        cleaned = clean_line(line)
        if not cleaned or (cleaned.startswith("(") and cleaned.endswith(")")):
            continue

        if cleaned.startswith("@"):
            operand = cleaned[1:].strip()
            if operand.isdigit():
                addr = int(operand)
            else:
                if operand not in symbols:
                    symbols[operand] = next_var_addr
                    next_var_addr += 1
                addr = symbols[operand]
            binary_lines.append(f"0{addr:015b}")
        else:
            binary_lines.append(parse_c_instruction(cleaned))

    return binary_lines


def assemble(asm_path: Path) -> Path:
    lines = asm_path.read_text(encoding="utf-8").splitlines()
    symbols = first_pass(lines)
    hack_lines = second_pass(lines, symbols)
    out_path = asm_path.with_suffix(".hack")
    out_path.write_text("\n".join(hack_lines) + "\n", encoding="utf-8")
    return out_path


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python assembler.py <Program.asm>")
        sys.exit(1)
    output_file = assemble(Path(sys.argv[1]))
    print(f"Assembled -> {output_file}")