; smart_asm.asm v1.1 - AVX2, imul, unroll 4x
; Build: nasm -f elf64 smart_asm.asm -o smart_asm.o
global smart_strlen_asm
global smart_memcpy_asm
global smart_hash_asm
global smart_vec_add_asm
section .text
smart_strlen_asm:
    test rdi, rdi
    jz .null
    vpxor ymm1, ymm1, ymm1
    xor ecx, ecx
.loop:
    vmovdqu ymm0, [rdi + rcx]
    vpcmpeqb ymm0, ymm0, ymm1
    vpmovmskb eax, ymm0
    test eax, eax
    jnz .found
    add rcx, 32
    jmp .loop
.found:
    bsf eax, eax
    add rax, rcx
    vzeroupper
    ret
.null:
    xor eax, eax
    ret
smart_memcpy_asm:
    mov rax, rdi
    mov rcx, rdx
    test rcx, rcx
    jz .done
    rep movsb
.done:
    ret
smart_hash_asm:
    test rdi, rdi
    jz .null
    mov rax, 14695981039346656037
    test rsi, rsi
    jz .done
    xor rcx, rcx
    mov r8, 1099511628211
.loop:
    movzx r9d, byte [rdi + rcx]
    xor rax, r9
    imul rax, r8
    inc rcx
    cmp rcx, rsi
    jb .loop
.done:
    ret
.null:
    xor eax, eax
    ret
smart_vec_add_asm:
    test rcx, rcx
    jz .done
    xor rax, rax
.unroll32:
    cmp rcx, 32
    jb .unroll8
    vmovups ymm0, [rsi + rax*4]
    vmovups ymm1, [rdx + rax*4]
    vaddps ymm0, ymm0, ymm1
    vmovups [rdi + rax*4], ymm0
    vmovups ymm0, [rsi + rax*4 + 32]
    vmovups ymm1, [rdx + rax*4 + 32]
    vaddps ymm0, ymm0, ymm1
    vmovups [rdi + rax*4 + 32], ymm0
    vmovups ymm0, [rsi + rax*4 + 64]
    vmovups ymm1, [rdx + rax*4 + 64]
    vaddps ymm0, ymm0, ymm1
    vmovups [rdi + rax*4 + 64], ymm0
    vmovups ymm0, [rsi + rax*4 + 96]
    vmovups ymm1, [rdx + rax*4 + 96]
    vaddps ymm0, ymm0, ymm1
    vmovups [rdi + rax*4 + 96], ymm0
    add rax, 32
    sub rcx, 32
    jmp .unroll32
.unroll8:
    cmp rcx, 8
    jb .scalar
    vmovups ymm0, [rsi + rax*4]
    vmovups ymm1, [rdx + rax*4]
    vaddps ymm0, ymm0, ymm1
    vmovups [rdi + rax*4], ymm0
    add rax, 8
    sub rcx, 8
    jmp .unroll8
.scalar:
    test rcx, rcx
    jz .done
    movss xmm0, [rsi + rax*4]
    addss xmm0, [rdx + rax*4]
    movss [rdi + rax*4], xmm0
    inc rax
    dec rcx
    jmp .scalar
.done:
    vzeroupper
    ret
