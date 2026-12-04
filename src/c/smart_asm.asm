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
    mov r8, rdi
    vpxor ymm1, ymm1, ymm1
    ; First load is aligned so it can never cross a page boundary.
    mov rcx, rdi
    and rcx, -32
    vmovdqa ymm0, [rcx]
    vpcmpeqb ymm0, ymm0, ymm1
    vpmovmskb edx, ymm0
    mov ecx, edi
    and ecx, 31
    shr edx, cl
    test edx, edx
    jnz .first
    lea rdi, [rdi + 32]
    and rdi, -32
.loop:
    vmovdqa ymm0, [rdi]
    vpcmpeqb ymm0, ymm0, ymm1
    vpmovmskb edx, ymm0
    test edx, edx
    jnz .found
    add rdi, 32
    jmp .loop
.first:
    bsf rax, rdx
    vzeroupper
    ret
.found:
    bsf edx, edx
    lea rax, [rdi + rdx]
    sub rax, r8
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
