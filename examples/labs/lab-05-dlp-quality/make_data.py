#!/usr/bin/env python3
"""Generate data.jsonl. All identifiers are synthetic.

INN values start with region code 00, which is not assigned. Cards are public test PANs.
The SNILS is the example number widely used in documentation.
"""
import json
import pathlib


def inn10(body):
    weights = (2, 4, 10, 3, 5, 9, 4, 6, 8)
    return body + str(sum(int(d) * w for d, w in zip(body, weights)) % 11 % 10)


def inn12(body):
    first = (7, 2, 4, 10, 3, 5, 9, 4, 6, 8)
    body += str(sum(int(d) * w for d, w in zip(body, first)) % 11 % 10)
    second = (3, *first)
    return body + str(sum(int(d) * w for d, w in zip(body, second)) % 11 % 10)


def wrong(value):
    return value[:-1] + str((int(value[-1]) + 1) % 10)


A, B, C, D = inn12("0012345678"), inn12("0098765432"), inn10("001234567"), inn10("009876543")
CARD, CARD2, SNILS = "4111111111111111", "5555555555554444", "11223344595"
WIDE = {ord(str(d)): chr(0xFF10 + d) for d in range(10)}  # fullwidth digits
ROWS = [
    # text, expected [(kind, digits)]
    (f"ИНН клиента {A}, просьба перезвонить", [("inn", A)]),
    (f"инн:{B}", [("inn", B)]),
    (f"Реквизиты ООО: ИНН {C}, КПП 001201001", [("inn", C)]),
    (f"Поставщик {D} подтвердил отгрузку", [("inn", D)]),
    (f"ИНН {A[:4]} {A[4:8]} {A[8:]}", [("inn", A)]),
    (f"ИНН {B[:4]}\u00a0{B[4:8]}\u00a0{B[8:]}", [("inn", B)]),
    ("ИНН " + "\u200b".join(A), [("inn", A)]),
    (f"ИНН {B.translate(WIDE)}", [("inn", B)]),
    (f"Два договора: {A} и {B}", [("inn", A), ("inn", B)]),
    ("СНИЛС 112-233-445 95", [("snils", SNILS)]),
    ("снилс 11223344595", [("snils", SNILS)]),
    ("СНИЛС 112 233 445 95 указан в анкете", [("snils", SNILS)]),
    ("Карта 4111 1111 1111 1111 не проходит", [("card", CARD)]),
    ("Карта 5555-5555-5555-4444", [("card", CARD2)]),
    (f"PAN={CARD}", [("card", CARD)]),
    ("Оплата с 5555 5555 5555 4444, срок 12/29", [("card", CARD2)]),
    (f"Клиент {A}, карта 4111 1111 1111 1111", [("inn", A), ("card", CARD)]),
    # Hard negatives: the same length, but not an identifier.
    (f"Заказ {wrong(A)} доставлен", []),
    (f"Номер накладной {wrong(B)}", []),
    (f"Артикул {wrong(C)}", []),
    (f"Заявка {wrong(D)} закрыта", []),
    ("Трек-номер 4111111111111112", []),
    ("Лицевой счёт 5555555555554445", []),
    ("Код партии 11223344596", []),
    ("Хеш 4f1111111111111111aa", []),
    (f"UUID 7a{A}ff не относится к клиенту", []),
    ("Сумма 1 250 000 рублей, срок 30 дней", []),
    ("Встреча 25.12.2026 в 10:30, комната 1204", []),
    ("Версия 3.13.18, сборка 20261225", []),
    (f"Идентификатор сессии 9{A}7731", []),
]

if __name__ == "__main__":
    path = pathlib.Path(__file__).with_name("data.jsonl")
    with path.open("w", encoding="utf-8") as out:
        for text, expected in ROWS:
            out.write(json.dumps({"text": text, "expected": expected}, ensure_ascii=False) + "\n")
