"""Decidable MISRA C checks. Each rule has a violating sample and a clean sample."""

from __future__ import annotations

import re

from misra_tidy.builders import Rule, call_any, include_any, pattern

_OK = "void f(void) { return; }\n"


def _names_sharing_prefix(stripped: str, width: int) -> list[str]:
    names = re.findall(r"\b(?:void|int|static)\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(", stripped)
    seen: dict[str, str] = {}
    hits: list[str] = []
    for name in names:
        key = name[:width].lower()
        if key in seen and seen[key] != name:
            hits.append(name)
        seen[key] = name
    return hits


def _rule(bad: str, good: str, detect) -> Rule:
    return Rule(bad, good, detect)


RULES: dict[str, Rule] = {
    "D4.6": pattern(
        "short x;\n",
        "typedef int s32;\ns32 x;\n",
        r"\b(?:short|long|unsigned|signed)\b",
    ),
    "D4.7": pattern(
        "int g(void);\nvoid f(void) { g(); }\n",
        "int g(void);\nvoid f(void) { if (g() != 0) { return; } }\n",
        r"\{\s*[A-Za-z_][A-Za-z0-9_]*\s*\([^;]*\)\s*;",
    ),
    "D4.8": pattern(
        "struct Hidden { int a; };\nvoid f(struct Hidden *p);\n",
        "struct Hidden;\nvoid f(struct Hidden *p);\n",
        r"struct\s+[A-Za-z_][A-Za-z0-9_]*\s*\{",
    ),
    "D4.9": pattern(
        "#define ADD(a, b) ((a) + (b))\n",
        "#define ADD 1\n",
        r"#\s*define\s+[A-Za-z_][A-Za-z0-9_]*\s*\(",
    ),
    "D4.10": pattern(
        "int x;\n",
        "#ifndef H\n#define H\nint x;\n#endif\n",
        r"\A(?![\s\S]*#\s*ifndef)[\s\S]+\Z",
    ),
    "D4.12": call_any(
        "void *p = malloc(1);\n",
        _OK,
        ("malloc", "calloc", "realloc", "aligned_alloc", "free"),
    ),
    "D5.3": call_any(
        "thrd_create(0, 0, 0);\n",
        _OK,
        ("thrd_create", "pthread_create"),
    ),
    "R1.5": call_any("gets(buf);\n", _OK, ("gets",)),
    "R2.1": pattern(
        "void f(void) { return; x = 1; }\n",
        _OK,
        r"\breturn\s*;[^}]*\b[A-Za-z_][A-Za-z0-9_]*\s*=",
    ),
    "R2.2": pattern(
        "void f(void) { x = 1; x = 2; }\n",
        "void f(void) { x = 1; use(x); }\n",
        r"\b([A-Za-z_][A-Za-z0-9_]*)\s*=[^;]*;\s*\1\s*=",
    ),
    "R2.3": _rule(
        "typedef int unused_type_t;\nvoid f(void) { return; }\n",
        "typedef int used_type_t;\nvoid f(used_type_t x) { (void)x; }\n",
        lambda s: [
            name
            for name in re.findall(r"typedef\s+[^;]*\s([A-Za-z_][A-Za-z0-9_]*)\s*;", s)
            if len(re.findall(r"\b" + name + r"\b", s)) == 1
        ],
    ),
    "R2.4": _rule(
        "struct unused_tag { int a; };\nvoid f(void) { return; }\n",
        "struct used_tag { int a; };\nvoid f(struct used_tag *p) { (void)p; }\n",
        lambda s: [
            name
            for name in re.findall(r"\b(?:struct|union|enum)\s+([A-Za-z_][A-Za-z0-9_]*)\s*\{", s)
            if len(re.findall(r"\b" + name + r"\b", s)) == 1
        ],
    ),
    "R2.5": _rule(
        "#define UNUSED_MACRO 1\nvoid f(void) { return; }\n",
        "#define USED_MACRO 1\nint x = USED_MACRO;\n",
        lambda s: [
            name
            for name in re.findall(r"#\s*define\s+([A-Za-z_][A-Za-z0-9_]*)", s)
            if len(re.findall(r"\b" + name + r"\b", s)) == 1
        ],
    ),
    "R2.6": _rule(
        "void f(void) { unused_label: return; }\n",
        "void f(void) { used_label: goto used_label; }\n",
        lambda s: [
            name
            for name in re.findall(r"\b([A-Za-z_][A-Za-z0-9_]*)\s*:", s)
            if name not in {"default", "case"}
            and not re.search(r"\bgoto\s+" + name + r"\b", s)
        ],
    ),
    "R2.7": _rule(
        "void f(int unused_param) { return; }\n",
        "void f(int used_param) { (void)used_param; }\n",
        lambda s: [
            name
            for name in re.findall(r"\b[A-Za-z_][A-Za-z0-9_]*\s+([A-Za-z_][A-Za-z0-9_]*)\s*\)", s)
            if len(re.findall(r"\b" + name + r"\b", s)) == 1
        ],
    ),
    "R2.8": _rule(
        "static int unused_object;\nvoid f(void) { return; }\n",
        "static int used_object;\nvoid f(void) { used_object = 1; }\n",
        lambda s: [
            name
            for name in re.findall(r"\bstatic\s+[A-Za-z_][A-Za-z0-9_\s]*\s([A-Za-z_][A-Za-z0-9_]*)\s*;", s)
            if len(re.findall(r"\b" + name + r"\b", s)) == 1
        ],
    ),
    "R3.1": pattern("/* outer /* inner */ */\n", "/* comment */\n", r"/\*.*/\*"),
    "R3.2": pattern("// continued \\\nnext\n", "// comment\n", r"//[^\n]*\\"),
    "R4.1": pattern('char c = "\\x1";\n', 'char c[] = "ok";\n', r"\\x[0-9A-Fa-f](?![0-9A-Fa-f])"),
    "R4.2": pattern("??=define X 1\n", "#define X 1\n", r"\?\?[=(/)'<!>-]"),
    "R5.1": _rule(
        "void abcdefghij_one(void);\nvoid abcdefghij_two(void);\n",
        "void alpha(void);\nvoid beta(void);\n",
        lambda s: _names_sharing_prefix(s, 10),
    ),
    "R5.2": pattern(
        "void f(void) { int name; { int name; } }\n",
        "void f(void) { int name; { int other; } }\n",
        r"\{\s*int\s+([A-Za-z_][A-Za-z0-9_]*)\s*;[^{}]*\{\s*int\s+\1\s*;",
    ),
    "R5.3": pattern(
        "typedef int name;\nvoid f(void) { int name; }\n",
        "typedef int name_t;\nvoid f(void) { int name; }\n",
        r"typedef\s+[A-Za-z0-9_]+\s+([A-Za-z_][A-Za-z0-9_]*)\s*;[\s\S]*\bint\s+\1\s*;",
    ),
    "R5.4": pattern(
        "#define NAME 1\nint NAME;\n",
        "#define VALUE 1\nint name;\n",
        r"#\s*define\s+([A-Z0-9_]+)[\s\S]*\bint\s+\1\s*;",
    ),
    "R5.5": pattern(
        "#define name 1\nint name;\n",
        "#define VALUE 1\nint name;\n",
        r"#\s*define\s+([a-z_][A-Za-z0-9_]*)[\s\S]*\bint\s+\1\s*;",
    ),
    "R5.6": pattern(
        "typedef int dup;\ntypedef int dup;\n",
        "typedef int one;\ntypedef int two;\n",
        r"typedef\s+int\s+([A-Za-z_][A-Za-z0-9_]*)\s*;[\s\S]*typedef\s+int\s+\1\s*;",
    ),
    "R5.7": pattern(
        "struct tag { int a; };\nstruct tag { int b; };\n",
        "struct tag { int a; };\n",
        r"struct\s+([A-Za-z_][A-Za-z0-9_]*)\s*\{[\s\S]*struct\s+\1\s*\{",
    ),
    "R5.8": pattern(
        "int object;\nvoid f(void) { int object; }\n",
        "int object;\nvoid f(void) { object = 1; }\n",
        r"\bint\s+([A-Za-z_][A-Za-z0-9_]*)\s*;[\s\S]*\bint\s+\1\s*;",
    ),
    "R5.9": pattern(
        "static int object;\nstatic int object;\n",
        "static int object;\n",
        r"\bstatic\s+int\s+([A-Za-z_][A-Za-z0-9_]*)\s*;[\s\S]*\bstatic\s+int\s+\1\s*;",
    ),
    "R6.1": pattern(
        "struct S { int field : 2; };\n",
        "struct S { unsigned field : 2; };\n",
        r"\bint\s+[A-Za-z_][A-Za-z0-9_]*\s*:\s*[0-9]+",
    ),
    "R6.2": pattern(
        "struct S { signed field : 1; };\n",
        "struct S { unsigned field : 1; };\n",
        r"\bsigned\s+[A-Za-z_][A-Za-z0-9_]*\s*:\s*1\b",
    ),
    "R6.3": pattern(
        "union U { int field : 2; };\n",
        "struct S { unsigned field : 2; };\n",
        r"\bunion\b[\s\S]*:\s*[0-9]+",
    ),
    "R7.1": pattern("int x = 012;\n", "int x = 12;\n", r"\b0[0-7]{2,}\b"),
    "R7.2": pattern("unsigned x = 1u;\n", "unsigned x = 1U;\n", r"\b[0-9]+u\b"),
    "R7.3": pattern("long x = 1l;\n", "long x = 1L;\n", r"\b[0-9]+l\b"),
    "R7.4": pattern(
        'const char *s = "a" "b";\n',
        'const char *s = "ab";\n',
        r'"[^"]*"\s+"[^"]*"',
    ),
    "R7.5": pattern(
        'char *s = "text";\n',
        'const char *s = "text";\n',
        r"(?<!const )char\s*\*\s*[A-Za-z_][A-Za-z0-9_]*\s*=\s*\"",
    ),
    "R7.6": call_any("int x = INT8_C(1);\n", "int x = 1;\n", ("INT8_C", "UINT8_C", "INT16_C", "UINT16_C")),
    "R8.1": pattern("f(void) { return; }\n", "void f(void) { return; }\n", r"(?m)^[A-Za-z_][A-Za-z0-9_]*\s*\([^)]*\)\s*\{"),
    "R8.2": pattern(
        "typedef int (func)(int);\n",
        "typedef int func(int);\n",
        r"typedef\s+int\s*\(\s*[A-Za-z_]",
    ),
    "R8.3": pattern(
        "void f(int a);\nvoid f(int b) { (void)b; }\n",
        "void f(int a);\nvoid f(int a) { (void)a; }\n",
        r"void\s+f\s*\(\s*int\s+([A-Za-z_][A-Za-z0-9_]*)\s*\)\s*;[\s\S]*void\s+f\s*\(\s*int\s+(?!\1\b)",
    ),
    "R8.4": pattern(
        "void external(void) { return; }\n",
        "void external(void);\nvoid external(void) { return; }\n",
        r"\Avoid\s+external\s*\(void\)\s*\{",
    ),
    "R8.5": pattern(
        "int object = 1;\n",
        "extern int object;\n",
        r"\bint\s+[A-Za-z_][A-Za-z0-9_]*\s*=",
    ),
    "R8.6": pattern(
        "extern void missing(void);\n",
        "void missing(void) { return; }\n",
        r"\bextern\s+void\s+[A-Za-z_][A-Za-z0-9_]*\s*\([^)]*\)\s*;",
    ),
    "R8.7": pattern(
        "void once(void) { return; }\nvoid f(void) { once(); }\n",
        "static void once(void) { return; }\nvoid f(void) { once(); }\n",
        r"(?m)^void\s+once\s*\(void\)\s*\{",
    ),
    "R8.8": pattern(
        "static int only;\n",
        "int shared;\n",
        r"\bstatic\s+int\s+[A-Za-z_][A-Za-z0-9_]*\s*;",
    ),
    "R8.9": pattern(
        "int local_only;\nvoid f(void) { local_only = 1; }\n",
        "void f(void) { int local_only; local_only = 1; }\n",
        r"(?m)^int\s+local_only\s*;",
    ),
    "R8.10": pattern(
        "inline void f(void) { return; }\n",
        "static inline void f(void) { return; }\n",
        r"(?<!static )inline\s+void",
    ),
    "R8.11": pattern(
        "extern int array[];\n",
        "extern int array[4];\n",
        r"\bextern\s+int\s+[A-Za-z_][A-Za-z0-9_]*\s*\[\s*\]",
    ),
    "R8.12": pattern(
        "enum E { A = 1, B = 1 };\n",
        "enum E { A = 1, B = 2 };\n",
        r"enum\s+[A-Za-z_][A-Za-z0-9_]*\s*\{[^}]*\b([A-Za-z0-9_]+)\s*=\s*([0-9]+)[^}]*\b[A-Za-z0-9_]+\s*=\s*\2\b",
    ),
    "R8.13": pattern(
        "void f(int *p) { return; }\n",
        "void f(const int *p) { return; }\n",
        r"void\s+f\s*\(\s*int\s*\*",
    ),
    "R8.14": pattern(
        "void f(int * restrict p);\n",
        "void f(int *p);\n",
        r"\brestrict\b",
    ),
    "R8.15": pattern(
        "_Alignas(4) int a;\n_Alignas(8) int a;\n",
        "_Alignas(4) int a;\n",
        r"_Alignas\s*\(\s*4\s*\)[\s\S]*_Alignas\s*\(\s*8\s*\)",
    ),
    "R8.16": pattern(
        "void f();\n",
        "void f(void);\n",
        r"\bvoid\s+[A-Za-z_][A-Za-z0-9_]*\s*\(\s*\)",
    ),
    "R8.17": pattern(
        "void (*fp)();\n",
        "void (*fp)(void);\n",
        r"\(\s*\*\s*[A-Za-z_][A-Za-z0-9_]*\s*\)\s*\(\s*\)",
    ),
    "R9.1": pattern(
        "void f(void) { int x; use(x); }\n",
        "void f(void) { int x = 0; use(x); }\n",
        r"\bint\s+[A-Za-z_][A-Za-z0-9_]*\s*;",
    ),
    "R9.2": pattern(
        "int a[2] = { 1 };\n",
        "int a[2] = { 1, 2 };\n",
        r"\[\s*2\s*\]\s*=\s*\{\s*[^,}]+\s*\}",
    ),
    "R9.3": pattern(
        "int a[2] = { 0 };\n",
        "int a[2] = { 0, 0 };\n",
        r"=\s*\{\s*0\s*\}",
    ),
    "R9.4": pattern(
        "struct S { int a; int b; } v = { .a = 1, .a = 2 };\n",
        "struct S { int a; int b; } v = { .a = 1, .b = 2 };\n",
        r"\.\s*([A-Za-z_][A-Za-z0-9_]*)\s*=[^}]*\.\s*\1\s*=",
    ),
    "R9.5": pattern(
        "int a[] = { [0] = 1, 2 };\n",
        "int a[] = { [0] = 1, [1] = 2 };\n",
        r"\[[0-9]+\]\s*=\s*[0-9]+\s*,\s*[0-9]+",
    ),
    "R9.6": pattern(
        "struct S { struct { int a; } inner; } v = { .inner.a = 1, 2 };\n",
        "struct S { int a; } v = { .a = 1 };\n",
        r"\.[A-Za-z0-9_]+\.[A-Za-z0-9_]+\s*=",
    ),
    "R9.7": pattern(
        "_Atomic int value;\n",
        "_Atomic int value = 0;\n",
        r"_Atomic\s+int\s+[A-Za-z_][A-Za-z0-9_]*\s*;",
    ),
    "R10.1": pattern(
        "void f(void) { _Bool b = 1; int x = b << 1; }\n",
        "void f(void) { unsigned x = 1u; }\n",
        r"<<",
    ),
    "R10.2": pattern(
        'void f(void) { char c = "a" + 1; }\n',
        "void f(void) { int x = 1 + 1; }\n",
        r'"[^"]*"\s*\+',
    ),
    "R10.3": pattern(
        "void f(void) { unsigned char c = 256; }\n",
        "void f(void) { unsigned int c = 256; }\n",
        r"\bunsigned\s+char\b",
    ),
    "R10.4": pattern(
        "void f(void) { int x = 1 + 1u; }\n",
        "void f(void) { unsigned x = 1U + 1U; }\n",
        r"\b[0-9]+\s*\+\s*[0-9]+u\b",
    ),
    "R10.5": pattern(
        "void f(void) { _Bool b = 2; }\n",
        "void f(void) { int b = 2; }\n",
        r"_Bool\s+[A-Za-z_][A-Za-z0-9_]*\s*=\s*[0-9]+",
    ),
    "R10.6": pattern(
        "void f(void) { long x = 1 + 2; }\n",
        "void f(void) { long x = 1L + 2L; }\n",
        r"\blong\s+[A-Za-z_][A-Za-z0-9_]*\s*=\s*[0-9]+\s*\+",
    ),
    "R10.7": pattern(
        "void f(void) { long x = (1 + 2) * 1L; }\n",
        "void f(void) { long x = (1L + 2L) * 1L; }\n",
        r"\(\s*[0-9]+\s*\+\s*[0-9]+\s*\)\s*\*",
    ),
    "R10.8": pattern(
        "void f(void) { unsigned char c = (unsigned char)(1 + 2); }\n",
        "void f(void) { int c = 1 + 2; }\n",
        r"\(\s*unsigned\s+char\s*\)",
    ),
    "R11.1": pattern(
        "void f(void); void g(void) { void (*fp)(void) = f; int *p = (int *)fp; }\n",
        "void f(void); void g(void) { void (*fp)(void) = f; (void)fp; }\n",
        r"\(\s*int\s*\*\s*\)",
    ),
    "R11.2": pattern(
        "void f(void) { int x; void *p = &x; int **q = (int **)p; }\n",
        "void f(void) { int *p = 0; (void)p; }\n",
        r"\(\s*int\s*\*\*\s*\)",
    ),
    "R11.3": pattern(
        "void f(void) { int x; char *p = (char *)&x; }\n",
        "void f(void) { int x; int *p = &x; }\n",
        r"\(\s*char\s*\*\s*\)",
    ),
    "R11.4": pattern(
        "void f(void) { int *p = (int *)0x1000; }\n",
        "void f(void) { int x = 0; (void)x; }\n",
        r"\(\s*int\s*\*\s*\)\s*0x",
    ),
    "R11.5": pattern(
        "void f(void) { void *p = 0; int *q = p; }\n",
        "void f(void) { int *q = 0; (void)q; }\n",
        r"\bvoid\s*\*\s*[A-Za-z_][A-Za-z0-9_]*\s*=",
    ),
    "R11.6": pattern(
        "void f(void) { void *p = (void *)1; }\n",
        "void f(void) { int x = 1; (void)x; }\n",
        r"\(\s*void\s*\*\s*\)",
    ),
    "R11.7": pattern(
        "void f(void) { int x; void *p = &x; }\n",
        "void f(void) { int x; int *p = &x; }\n",
        r"\bvoid\s*\*\s*[A-Za-z_][A-Za-z0-9_]*\s*=\s*&",
    ),
    "R11.8": pattern(
        "void f(const int *p) { int *q = (int *)p; }\n",
        "void f(const int *p) { const int *q = p; (void)q; }\n",
        r"\(\s*int\s*\*\s*\)\s*[A-Za-z_]",
    ),
    "R11.9": pattern(
        "void f(void) { int *p = 0; }\n",
        "void f(void) { int *p = (void *)0; (void)p; }\n",
        r"\*\s*[A-Za-z_][A-Za-z0-9_]*\s*=\s*0\s*;",
    ),
    "R11.10": pattern(
        "void f(_Atomic int *p) { int *q = (int *)p; }\n",
        "void f(int *p) { int *q = p; (void)q; }\n",
        r"_Atomic",
    ),
    "R12.1": pattern(
        "void f(void) { int x = 1 + 2 << 3; }\n",
        "void f(void) { int x = (1 + 2) << 3; }\n",
        r"[0-9]\s*\+\s*[0-9]\s*<<",
    ),
    "R12.2": pattern(
        "void f(void) { unsigned x = 1u << 40; }\n",
        "void f(void) { unsigned x = 1u << 1; }\n",
        r"<<\s*([3-9][0-9]|[1-9][0-9]{2,})\b",
    ),
    "R12.3": pattern(
        "void f(void) { int x = (1, 2); }\n",
        "void f(void) { int x = 2; }\n",
        r"\([^()\n]*,[^()\n]*\)",
    ),
    "R12.4": pattern(
        "int g(void);\nvoid f(void) { if (g() && g()) { return; } }\n",
        "void f(void) { if (1 && 0) { return; } }\n",
        r"\bif\s*\([^)]*\([^)]*\)[^)]*&&",
    ),
    "R12.5": pattern(
        "void f(void) { int x = sizeof(int); }\n",
        "void f(void) { int x = 4; (void)x; }\n",
        r"\bsizeof\s*\(",
    ),
    "R12.6": pattern(
        "struct S { int a; }; void f(struct S *p) { int x = p->a; }\n",
        "void f(void) { int a = 1; int x = a; }\n",
        r"->",
    ),
    "R13.1": pattern(
        "int g(void); void f(void) { int a[1] = { g() }; }\n",
        "void f(void) { int a[1] = { 1 }; }\n",
        r"=\s*\{\s*[A-Za-z_][A-Za-z0-9_]*\s*\(",
    ),
    "R13.2": pattern(
        "void f(void) { int x = 0; int y = x++ + x; }\n",
        "void f(void) { int x = 0; x++; int y = x; }\n",
        r"([A-Za-z_][A-Za-z0-9_]*)\s*\+\+[^\n;]*\1",
    ),
    "R13.3": pattern(
        "void f(void) { int x = 0; int y = ++x; }\n",
        "void f(void) { int x = 0; x = x + 1; }\n",
        r"\+\+|--",
    ),
    "R13.4": pattern(
        "void f(void) { int x; if ((x = 1) != 0) { return; } }\n",
        "void f(void) { int x; x = 1; if (x != 0) { return; } }\n",
        r"\bif\s*\(\s*\(",
    ),
    "R13.5": pattern(
        "int g(void); void f(void) { if (1 && g()) { return; } }\n",
        "void f(void) { if (1 && 1) { return; } }\n",
        r"&&\s*[A-Za-z_][A-Za-z0-9_]*\s*\(",
    ),
    "R13.6": pattern(
        "void f(void) { int x = sizeof(int++); }\n",
        "void f(void) { int x = sizeof(int); }\n",
        r"sizeof\s*\([^)]*\+\+",
    ),
    "R14.1": pattern(
        "void f(void) { for (int i = 0; i < 1; ++i) { } }\n",
        "void f(void) { return; }\n",
        r"\bfor\s*\(",
    ),
    "R14.2": pattern(
        "void f(void) { for (int i = 0; i < 1; i = 0) { } }\n",
        "void f(void) { for (int i = 0; i < 1; i++) { } }\n",
        r"for\s*\([^;]*;[^;]*;\s*[A-Za-z_][A-Za-z0-9_]*\s*=",
    ),
    "R14.3": pattern(
        "void f(void) { if (1) { return; } }\n",
        "void f(int c) { if (c) { return; } }\n",
        r"\bif\s*\(\s*[01]\s*\)",
    ),
    "R14.4": pattern(
        "void f(int x) { if (x) { return; } }\n",
        "void f(int x) { if (x != 0) { return; } }\n",
        r"\bif\s*\(\s*[A-Za-z_][A-Za-z0-9_]*\s*\)",
    ),
    "R15.1": pattern("void f(void) { goto L; L: return; }\n", _OK, r"\bgoto\b"),
    "R15.2": pattern(
        "void f(void) { L: goto L; }\n",
        "void f(void) { goto L; L: return; }\n",
        r"\b([A-Za-z_][A-Za-z0-9_]*)\s*:\s*goto\s+\1\b",
    ),
    "R15.3": pattern(
        "void f(void) { goto L; { L: return; } }\n",
        "void f(void) { L: goto L; }\n",
        r"goto\s+([A-Za-z_][A-Za-z0-9_]*)\s*;\s*\{\s*\1\s*:",
    ),
    "R15.4": pattern(
        "void f(int x) { int i; for (i = 0; i < x; i++) { break; } }\n",
        _OK,
        r"\bbreak\s*;",
    ),
    "R15.5": pattern(
        "void f(int x) { if (x) { return; } return; }\n",
        "void f(void) { return; }\n",
        r"return[\s\S]*return",
    ),
    "R15.6": pattern(
        "void f(int x) { if (x) return; }\n",
        "void f(int x) { if (x) { return; } }\n",
        r"\bif\s*\([^)]*\)\s*[A-Za-z_]",
    ),
    "R15.7": pattern(
        "void f(int x) { if (x) { return; } else if (x) { return; } }\n",
        "void f(int x) { if (x) { return; } else { return; } }\n",
        r"else\s+if[\s\S]*\}\s*(?!else)",
    ),
    "R16.1": pattern(
        "void f(int x) { switch (x) { case 1: x = 1; } }\n",
        "void f(int x) { switch (x) { case 1: x = 1; break; default: break; } }\n",
        r"case\s+[0-9]+\s*:[^;]*;\s*\}",
    ),
    "R16.2": pattern(
        "void f(int x) { switch (x) { case 1: if (x) { case 2: break; } break; } }\n",
        "void f(int x) { switch (x) { case 1: break; default: break; } }\n",
        r"case[\s\S]*case",
    ),
    "R16.3": pattern(
        "void f(int x) { switch (x) { case 1: x = 1; case 2: break; default: break; } }\n",
        "void f(int x) { switch (x) { case 1: break; default: break; } }\n",
        r"case\s+[0-9]+\s*:[^;]*;\s*case",
    ),
    "R16.4": pattern(
        "void f(int x) { switch (x) { case 1: break; } }\n",
        "void f(int x) { switch (x) { case 1: break; default: break; } }\n",
        r"switch\s*\([^)]*\)\s*\{(?![\s\S]*\bdefault\b)",
    ),
    "R16.5": pattern(
        "void f(int x) { switch (x) { default: break; } }\n",
        "void f(int x) { switch (x) { case 1: break; default: break; } }\n",
        r"switch\s*\([^)]*\)\s*\{\s*default",
    ),
    "R16.6": pattern(
        "void f(int x) { switch (x) { case 1: break; default: break; } }\n",
        "void f(int x) { if (x == 1) { return; } }\n",
        r"\bswitch\s*\(",
    ),
    "R16.7": pattern(
        "void f(_Bool b) { switch (b) { default: break; } }\n",
        "void f(int b) { switch (b) { default: break; } }\n",
        r"\b_Bool\b",
    ),
    "R17.1": include_any("#include <stdarg.h>\n", "#include <stddef.h>\n", ("stdarg.h",)),
    "R17.2": pattern(
        "void f(void) { f(); }\n",
        _OK,
        r"void\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(void\)\s*\{\s*\1\s*\(",
    ),
    "R17.3": pattern(
        "void f(void) { undeclared(); }\n",
        "void declared(void); void f(void) { declared(); }\n",
        r"\bundeclared\s*\(",
    ),
    "R17.4": pattern(
        "int f(int x) { if (x) { return 1; } }\n",
        "int f(int x) { if (x) { return 1; } return 0; }\n",
        r"int\s+f\s*\([^)]*\)\s*\{(?![\s\S]*return\s+0)",
    ),
    "R17.5": pattern(
        "void f(int *p) { (void)p; }\nvoid g(void) { int a[2]; f(a); }\n",
        "void f(int *p) { (void)p; }\nvoid g(void) { int a; f(&a); }\n",
        r"\[\s*[0-9]+\s*\]\s*;\s*[A-Za-z_][A-Za-z0-9_]*\s*\(\s*[A-Za-z_]",
    ),
    "R17.6": pattern(
        "void f(int a[static 4]);\n",
        "void f(int *a);\n",
        r"\[\s*static\b",
    ),
    "R17.7": pattern(
        "int g(void); void f(void) { g(); }\n",
        "int g(void); void f(void) { int x = g(); (void)x; }\n",
        r"\{\s*[A-Za-z_][A-Za-z0-9_]*\s*\(\s*\)\s*;",
    ),
    "R17.8": pattern(
        "void f(int p) { p = 1; }\n",
        "void f(int p) { int local = p; local = 1; }\n",
        r"void\s+f\s*\(\s*int\s+([A-Za-z_][A-Za-z0-9_]*)\s*\)\s*\{\s*\1\s*=",
    ),
    "R17.9": pattern(
        "void f(void) { int x = 0; int *p = &x; *p = 1; }\n",
        "void f(void) { int x = 0; (void)x; }\n",
        r"&\s*[A-Za-z_][A-Za-z0-9_]*",
    ),
    "R17.10": pattern(
        "_Noreturn void f(void) { return; }\n",
        "void f(void) { return; }\n",
        r"_Noreturn",
    ),
    "R17.11": pattern(
        "void f(int (*p)(void)) { (void)p; }\n",
        "void f(void) { return; }\n",
        r"\(\s*\*\s*[A-Za-z_][A-Za-z0-9_]*\s*\)",
    ),
    "R17.12": pattern(
        "int f(void); void g(void) { int (*p)(void) = f; (void)p; }\n",
        _OK,
        r"=\s*[A-Za-z_][A-Za-z0-9_]*\s*;",
    ),
    "R17.13": pattern(
        "void f(int *p) { int *q = p++; }\n",
        "void f(int *p) { int *q = p; (void)q; }\n",
        r"[A-Za-z_][A-Za-z0-9_]*\s*\+\+",
    ),
    "R18.1": pattern(
        "void f(int *p) { int x = p[1]; }\n",
        "void f(int *p) { int x = *p; }\n",
        r"\[[0-9]+\]",
    ),
    "R18.2": pattern(
        "void f(int *a, int *b) { int n = b - a; }\n",
        "void f(int *a) { int n = *a; }\n",
        r"-\s*[A-Za-z_][A-Za-z0-9_]*\s*;",
    ),
    "R18.3": pattern(
        "void f(int *a, int *b) { if (a < b) { return; } }\n",
        "void f(int a, int b) { if (a < b) { return; } }\n",
        r"int\s*\*\s*[A-Za-z_][A-Za-z0-9_]*\s*,\s*int\s*\*",
    ),
    "R18.4": pattern(
        "void f(int *p) { int *q = p + 1; }\n",
        "void f(int *p) { int *q = p; }\n",
        r"\+\s*1",
    ),
    "R18.5": pattern(
        "void f(int ***p) { (void)p; }\n",
        "void f(int *p) { (void)p; }\n",
        r"\*\s*\*\s*\*",
    ),
    "R18.6": pattern(
        "int *f(void) { int x; return &x; }\n",
        "int *f(int *p) { return p; }\n",
        r"return\s+&",
    ),
    "R18.7": pattern(
        "void f(int a[]) { (void)a; }\n",
        "void f(int *a) { (void)a; }\n",
        r"\[\s*\]",
    ),
    "R18.8": pattern(
        "void f(int n) { int a[n]; (void)a; }\n",
        "void f(void) { int a[4]; (void)a; }\n",
        r"\[\s*[A-Za-z_][A-Za-z0-9_]*\s*\]",
    ),
    "R18.9": pattern(
        "int *f(void) { int a[2]; return a; }\n",
        "int f(void) { return 1; }\n",
        r"return\s+[A-Za-z_][A-Za-z0-9_]*\s*;",
    ),
    "R18.10": pattern(
        "void f(int a[*]);\n",
        "void f(int *a);\n",
        r"\[\s*\*\s*\]",
    ),
    "R19.1": pattern(
        "union U { int a; float b; };\n",
        "struct S { int a; float b; };\n",
        r"\bunion\b",
    ),
    "R19.2": pattern(
        "union U { int a; float b; } u;\nvoid f(void) { u.a = 1; u.b = 0; }\n",
        "struct S { int a; } s;\nvoid f(void) { s.a = 1; }\n",
        r"\bunion\b",
    ),
    "R20.1": pattern(
        "int x;\n#include <stddef.h>\n",
        "#include <stddef.h>\nint x;\n",
        r";\s*#\s*include",
    ),
    "R20.2": pattern(
        '#include "a\\b.h"\n',
        "#include <stddef.h>\n",
        r"#\s*include\s*\"[^\"]*\\",
    ),
    "R20.3": pattern(
        "#include <stddef.h\n",
        "#include <stddef.h>\n",
        r"#\s*include\s*<[^>\n]*\n",
    ),
    "R20.4": pattern(
        "#define int long\n",
        "#define VALUE 1\n",
        r"#\s*define\s+(?:int|void|char|float|double|long|short)\b",
    ),
    "R20.5": pattern("#undef VALUE\n", "#define VALUE 1\n", r"#\s*undef\b"),
    "R20.6": pattern(
        "#define GLUE(a, b) a ## b\n",
        "#define VALUE 1\n",
        r"##",
    ),
    "R20.7": pattern(
        "#define BAD(x) x + 1\n",
        "#define GOOD(x) ((x) + 1)\n",
        r"#\s*define\s+[A-Za-z0-9_]+\(x\)\s*x\s*\+",
    ),
    "R20.8": pattern(
        "#if UNKNOWN\n#endif\n",
        "#if 0\n#endif\n",
        r"#\s*if\s+[A-Za-z_]",
    ),
    "R20.9": pattern(
        "#if defined(X)\n#endif\n",
        "#ifdef X\n#endif\n",
        r"#\s*if\s+defined\s*\(",
    ),
    "R20.10": pattern("#define S(x) #x\n", "#define VALUE 1\n", r"#\s*define[\s\S]*#\s*[A-Za-z_]"),
    "R20.11": pattern(
        "#define BAD(x) #x ## y\n",
        "#define VALUE 1\n",
        r"#\s*[A-Za-z0-9_]+\s*##",
    ),
    "R20.12": pattern(
        "#define BAD(x) x + #x\n",
        "#define VALUE 1\n",
        r"#\s*define\s+[A-Za-z0-9_]+\(x\)\s*x[\s\S]*#\s*x",
    ),
    "R20.13": pattern("#unknown\n", "#define VALUE 1\n", r"#\s*unknown\b"),
    "R20.14": pattern("#else\n", "#if 0\n#else\n#endif\n", r"\A\s*#\s*else\b"),
    "R21.1": pattern("#define _BAD 1\n", "#define VALUE 1\n", r"#\s*define\s+_"),
    "R21.2": pattern("#define errno 1\n", "#define VALUE 1\n", r"#\s*define\s+errno\b"),
    "R21.3": call_any("malloc(1);\n", _OK, ("malloc", "calloc", "realloc", "free", "aligned_alloc")),
    "R21.4": include_any("#include <setjmp.h>\n", "#include <stddef.h>\n", ("setjmp.h",)),
    "R21.5": include_any("#include <signal.h>\n", "#include <stddef.h>\n", ("signal.h",)),
    "R21.6": call_any("atoi(s);\n", _OK, ("atof", "atoi", "atol", "atoll")),
    "R21.7": call_any("atof(s);\n", _OK, ("atof", "atoff")),
    "R21.8": call_any("abort();\n", _OK, ("abort", "exit", "getenv", "system")),
    "R21.9": call_any("bsearch(0, 0, 0, 0, 0);\n", _OK, ("bsearch", "qsort")),
    "R21.10": include_any("#include <time.h>\n", "#include <stddef.h>\n", ("time.h",)),
    "R21.11": include_any("#include <tgmath.h>\n", "#include <stddef.h>\n", ("tgmath.h",)),
    "R21.12": include_any("#include <fenv.h>\n", "#include <stddef.h>\n", ("fenv.h",)),
    "R21.13": call_any("isdigit(*s);\n", _OK, ("isdigit", "isalpha", "tolower")),
    "R21.14": call_any("strcmp(a, b);\n", _OK, ("strcmp", "strncmp", "strcpy")),
    "R21.15": call_any("memcpy(a, b, 1);\n", _OK, ("memcpy", "memcmp", "memmove")),
    "R21.16": call_any("memcpy(a, b, 1);\n", _OK, ("memcpy", "memcmp")),
    "R21.17": pattern(
        "void f(void) { fopen(0, 0); }\n",
        "void f(void) { if (fopen(0, 0) != 0) { return; } }\n",
        r"\{\s*fopen\s*\(",
    ),
    "R21.18": call_any("strncpy(a, b, 1);\n", _OK, ("strncpy", "strncat")),
    "R21.19": call_any("localeconv();\n", _OK, ("localeconv", "setlocale", "getenv", "strerror")),
    "R21.20": call_any("asctime(0);\n", _OK, ("asctime", "ctime", "gmtime", "localtime")),
    "R21.21": call_any("system(s);\n", _OK, ("system",)),
    "R21.22": include_any("#include <tgmath.h>\n", "#include <stddef.h>\n", ("tgmath.h",)),
    "R21.23": call_any("pow(1, 2);\n", _OK, ("pow", "fmax", "fmin")),
    "R21.24": call_any("rand();\n", _OK, ("rand", "srand")),
    "R21.25": include_any("#include <threads.h>\n", "#include <stddef.h>\n", ("threads.h",)),
    "R21.26": call_any("mtx_timedlock(0, 0);\n", _OK, ("mtx_timedlock", "cnd_timedwait", "thrd_sleep")),
    "R22.1": call_any("malloc(1);\n", _OK, ("malloc", "fopen")),
    "R22.2": call_any("free(p);\n", _OK, ("free",)),
    "R22.3": call_any("fopen(a, b);\n", _OK, ("fopen",)),
    "R22.4": pattern(
        "void f(void) { FILE *fp; fputs(\"\", fp); }\n",
        _OK,
        r"\bfputs\s*\(",
    ),
    "R22.5": pattern(
        "void f(FILE *fp) { fp->flags = 0; }\n",
        "void f(FILE *fp) { fclose(fp); }\n",
        r"\bFILE\s*\*[\s\S]*->",
    ),
    "R22.6": pattern(
        "void f(FILE *fp) { fclose(fp); fgetc(fp); }\n",
        "void f(FILE *fp) { fgetc(fp); }\n",
        r"fclose[\s\S]*fgetc",
    ),
    "R22.7": pattern(
        "void f(FILE *fp) { if (fgetc(fp) == 1) { return; } }\n",
        "void f(FILE *fp) { int c = fgetc(fp); if (c == EOF) { return; } }\n",
        r"fgetc\s*\([^)]*\)\s*==",
    ),
    "R22.8": pattern("errno = 1;\n", _OK, r"\berrno\s*="),
    "R22.9": pattern(
        "void f(void) { errno = 0; }\n",
        _OK,
        r"\berrno\b",
    ),
    "R22.10": pattern(
        "void f(void) { errno = 1; if (errno != 0) { return; } }\n",
        _OK,
        r"\berrno\b",
    ),
    "R22.11": call_any("thrd_create(0, 0, 0);\n", _OK, ("thrd_create",)),
    "R22.12": call_any("tss_create(0, 0);\n", _OK, ("tss_create",)),
    "R22.13": call_any("mtx_init(0, 0);\n", _OK, ("mtx_init",)),
    "R22.14": call_any("cnd_init(0);\n", _OK, ("cnd_init",)),
    "R22.15": call_any("mtx_lock(0);\n", _OK, ("mtx_lock", "mtx_unlock")),
    "R22.16": call_any("cnd_wait(0, 0);\n", _OK, ("cnd_wait", "cnd_signal")),
    "R22.17": call_any("atomic_store(0, 0);\n", _OK, ("atomic_store", "atomic_load")),
    "R22.18": pattern(
        "void f(_Atomic int *p) { *p = 1; }\n",
        "void f(int *p) { *p = 1; }\n",
        r"_Atomic",
    ),
    "R22.19": call_any("atomic_fetch_add(0, 1);\n", _OK, ("atomic_fetch_add",)),
    "R22.20": call_any("kill_dependency(x);\n", _OK, ("kill_dependency",)),
    "R23.1": pattern(
        "void f(int x) { int y = _Generic(x, int: 1); }\n",
        _OK,
        r"_Generic\s*\(",
    ),
    "R23.2": pattern(
        "int g(void); void f(void) { int y = _Generic(g(), int: 1); }\n",
        "void f(int x) { int y = _Generic(x, int: 1); }\n",
        r"_Generic\s*\(\s*[A-Za-z_][A-Za-z0-9_]*\s*\(",
    ),
    "R23.3": pattern(
        "void f(int x) { int y = _Generic(x, int: 1, int: 2); }\n",
        "void f(int x) { int y = _Generic(x, int: 1, default: 2); }\n",
        r"_Generic\s*\([^)]*\bint\s*:[^)]*\bint\s*:",
    ),
    "R23.4": pattern(
        "void f(int x) { int y = _Generic(x, void: 1); }\n",
        "void f(int x) { int y = _Generic(x, int: 1); }\n",
        r"_Generic\s*\([^)]*\bvoid\s*:",
    ),
    "R23.5": pattern(
        "void f(int x) { int y = _Generic(x, int: 1, default: 2, char: 3); }\n",
        "void f(int x) { int y = _Generic(x, int: 1, default: 2); }\n",
        r"default\s*:[^)]*,",
    ),
    "R23.6": pattern(
        "void f(int x) { int y = _Generic((int)x, int: 1); }\n",
        "void f(int x) { int y = _Generic(x, int: 1); }\n",
        r"_Generic\s*\(\s*\(",
    ),
    "R23.7": pattern(
        "#define BAD(x) _Generic(x, int: 1)\n",
        "#define VALUE 1\n",
        r"#\s*define[\s\S]*_Generic",
    ),
    "R23.8": pattern(
        "void f(int x) { int y = _Generic(x, int: 1, default: 2, char: 3); }\n",
        "void f(int x) { int y = _Generic(x, default: 2, int: 1); }\n",
        r"int\s*:\s*[0-9]+\s*,\s*default",
    ),
}
