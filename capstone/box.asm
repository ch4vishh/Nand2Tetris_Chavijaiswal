// Box.asm
// K = 11 -> Start row = 11, Height = 20 rows (rows 11..30),
// Width = 16 * ((11 mod 4) + 1) = 64 pixels (4 words per row from left edge).
// Shows black box while any key is pressed (KBD != 0); clears when released.

(MAIN)
    @KBD
    D=M
    @DRAW
    D;JNE       // Key pressed -> draw black box
    @CLEAR
    0;JMP       // No key pressed -> clear box

(DRAW)
    @0
    D=A-1       // D = -1 (1111111111111111 in binary)
    @fill
    M=D
    @RENDER
    0;JMP

(CLEAR)
    @0
    D=A         // D = 0 (0000000000000000 in binary)
    @fill
    M=D
    @RENDER
    0;JMP

(RENDER)
    @11
    D=A
    @row
    M=D         // row = 11

(ROW_LOOP)
    @row
    D=M
    @31
    D=D-A       // row - 31
    @MAIN
    D;JGE       // Done after row 30 (20 rows total: 11..30)

    // Compute addr = SCREEN + 32 * row
    @row
    D=M
    @temp
    M=D         // temp = row

    @temp
    D=M
    D=D+M
    @temp
    M=D         // temp = 2 * row

    @temp
    D=M
    D=D+M
    @temp
    M=D         // temp = 4 * row

    @temp
    D=M
    D=D+M
    @temp
    M=D         // temp = 8 * row

    @temp
    D=M
    D=D+M
    @temp
    M=D         // temp = 16 * row

    @temp
    D=M
    D=D+M       // D = 32 * row
    @SCREEN
    D=D+A       // D = 16384 + 32 * row
    @addr
    M=D

    // Inner loop over 4 words (64 pixels / 16 bits = 4 words)
    @0
    D=A
    @col
    M=D         // col = 0

(COL_LOOP)
    @col
    D=M
    @4
    D=D-A       // col - 4
    @NEXT_ROW
    D;JGE       // Done 4 words for this row

    @fill
    D=M
    @addr
    A=M
    M=D         // RAM[addr] = fill

    @addr
    M=M+1       // addr++
    @col
    M=M+1       // col++
    @COL_LOOP
    0;JMP

(NEXT_ROW)
    @row
    M=M+1       // row++
    @ROW_LOOP
    0;JMP