from consts import DEFAULT_UNIVERSAL_SET


def _detect_set_type(elements: list | tuple, fallback: str = "unordered") -> str:
    if len(elements) > 0 and all(isinstance(el, tuple) and len(el) == 2 for el in elements):
        return "graphics"
    return fallback


def get_intersection(A: tuple, B: tuple) -> tuple[bool, tuple]:
    if (A[1] == "correspondence") != (B[1] == "correspondence"):
        return False, ((), "error")

    if A[1] == "correspondence":
        X = get_intersection((A[0][0], "unordered"), (B[0][0], "unordered"))[1][0]
        Y = get_intersection((A[0][1], "unordered"), (B[0][1], "unordered"))[1][0]
        G = get_intersection((A[0][2], "graphics"), (B[0][2], "graphics"))[1][0]
        return True, ((X, Y, G), "correspondence")

    C = [a for a in A[0] if a in B[0]]
    res_type = A[1] if A[1] == B[1] else _detect_set_type(C, "unordered")
    return True, (tuple(C), res_type)


def get_union(A: tuple, B: tuple) -> tuple[bool, tuple]:
    if (A[1] == "correspondence") != (B[1] == "correspondence"):
        return False, ((), "error")

    if A[1] == "correspondence":
        X = get_union((A[0][0], "unordered"), (B[0][0], "unordered"))[1][0]
        Y = get_union((A[0][1], "unordered"), (B[0][1], "unordered"))[1][0]
        G = get_union((A[0][2], "graphics"), (B[0][2], "graphics"))[1][0]
        return True, ((X, Y, G), "correspondence")

    C = list(A[0])
    for b in B[0]:
        if b not in C:
            C.append(b)
    res_type = A[1] if A[1] == B[1] else _detect_set_type(C, "unordered")
    return True, (tuple(C), res_type)


def get_difference(A: tuple, B: tuple) -> tuple[bool, tuple]:
    if (A[1] == "correspondence") != (B[1] == "correspondence"):
        return False, ((), "error")

    if A[1] == "correspondence":
        X = get_difference((A[0][0], "unordered"), (B[0][0], "unordered"))[1][0]
        Y = get_difference((A[0][1], "unordered"), (B[0][1], "unordered"))[1][0]
        G = get_difference((A[0][2], "graphics"), (B[0][2], "graphics"))[1][0]
        return True, ((X, Y, G), "correspondence")

    C = [a for a in A[0] if a not in B[0]]
    res_type = A[1] if A[1] == B[1] else _detect_set_type(C, "unordered")
    return True, (tuple(C), res_type)


def get_symmetric_difference(A: tuple, B: tuple) -> tuple[bool, tuple]:
    ok1, diff1 = get_difference(A, B)
    if not ok1:
        return False, ((), "error")
    ok2, diff2 = get_difference(B, A)
    if not ok2:
        return False, ((), "error")
    return get_union(diff1, diff2)


def get_complement(A: tuple, U: tuple = None) -> tuple[bool, tuple]:
    if A[1] == "correspondence":
        U_corr = get_decartic_multiple((A[0][0], "unordered"), (A[0][1], "unordered"))[1]
        result = get_difference(U_corr, (A[0][2], "graphics"))[1][0]
        return True, ((A[0][0], A[0][1], result), "correspondence")

    if U is None:
        U = DEFAULT_UNIVERSAL_SET
    if U[1] == "correspondence":
        return False, ((), "error")
    if A[1] == "graphics" and U[1] == "unordered":
        U = get_decartic_multiple(U, U)[1]

    return get_difference(U, A)


def get_projection(A: tuple, mode: int = 0) -> tuple[bool, tuple]:
    if mode not in (1, 2) or A[1] not in ("unordered", "graphics", "correspondence"):
        return False, ((), "error")

    if A[1] == "correspondence":
        proj = A[0][mode - 1]
        return True, (proj, _detect_set_type(proj, "unordered"))
    
    B = []
    for el in A[0]:
        if isinstance(el, tuple):
            if len(el) >= mode and el[mode - 1] not in B:
                B.append(el[mode - 1])
        else:
            if mode == 1 and el not in B:
                B.append(el)

    return True, (tuple(B), _detect_set_type(B, "unordered"))



def get_composition(A: tuple, B: tuple) -> tuple[bool, tuple]:
    if A[1] != B[1] or A[1] == "unordered":
        return False, ((), "error")

    if A[1] == "correspondence":
        G_comp = get_composition((A[0][2], "graphics"), (B[0][2], "graphics"))[1][0]
        return True, ((A[0][0], B[0][1], G_comp), "correspondence")

    C = []
    for a, i in A[0]:
        for j, b in B[0]:
            if i == j and (a, b) not in C:
                C.append((a, b))
    return True, (tuple(C), "graphics")


def get_inversion(A: tuple) -> tuple[bool, tuple]:
    if A[1] == "unordered":
        return False, ((), "error")

    if A[1] == "correspondence":
        G_inv = get_inversion((A[0][2], "graphics"))[1][0]
        return True, ((A[0][1], A[0][0], G_inv), "correspondence")

    C = []
    for pair in A[0]:
        inv_pair = (pair[1], pair[0])
        if inv_pair not in C:
            C.append(inv_pair)
    return True, (tuple(C), "graphics")


def get_image(A: tuple, B: tuple) -> tuple[bool, tuple]:
    if A[1] != "correspondence" or B[1] not in ("unordered", "graphics"):
        return False, ((), "error")

    C = []
    for pair in A[0][2]:
        if pair[0] in B[0] and pair[1] not in C:
            C.append(pair[1])
    return True, (tuple(C), _detect_set_type(C, "unordered"))


def get_preimage(A: tuple, B: tuple) -> tuple[bool, tuple]:
    if A[1] != "correspondence" or B[1] not in ("unordered", "graphics"):
        return False, ((), "error")

    C = []
    for pair in A[0][2]:
        if pair[1] in B[0] and pair[0] not in C:
            C.append(pair[0])
    return True, (tuple(C), _detect_set_type(C, "unordered"))


def get_decartic_multiple(A: tuple, B: tuple) -> tuple[bool, tuple]:
    if (A[1] == "correspondence") != (B[1] == "correspondence"):
        return False, ((), "error")

    if A[1] == "correspondence":
        X_NEW = get_decartic_multiple((A[0][0], "unordered"), (B[0][0], "unordered"))[1][0]
        Y_NEW = get_decartic_multiple((A[0][1], "unordered"), (B[0][1], "unordered"))[1][0]

        C = []
        for first_pair in A[0][2]:
            for second_pair in B[0][2]:
                pair = ((first_pair[0], second_pair[0]), (first_pair[1], second_pair[1]))
                if pair not in C:
                    C.append(pair)
        return True, ((X_NEW, Y_NEW, tuple(C)), "correspondence")

    C = []
    for a in A[0]:
        for b in B[0]:
            if (a, b) not in C:
                C.append((a, b))
    return True, (tuple(C), "graphics")
