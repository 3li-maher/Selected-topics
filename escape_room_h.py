# CIPHER ESCAPE ROOM - a console game: decrypt 4 clues to escape.
# Each door uses a different cipher: Rail Fence, Vigenere, Affine, Vernam.
# Wrong answers give hints. After 3 hints, a 4th wrong answer fails the door.


# ---------- 1) Rail Fence (3 rails) ----------
def rail_fence(text, decrypt=False):
    pattern = [0, 1, 2, 1]                  # rail of each letter: 0,1,2,1,0,1,2,1,...
    # positions in the order we READ them: rail 0 first, then rail 1, then rail 2
    order = sorted(range(len(text)), key=lambda i: pattern[i % 4])
    if not decrypt:
        return ''.join(text[i] for i in order)
    result = [''] * len(text)
    for pos, i in enumerate(order):
        result[i] = text[pos]               # put each letter back in its original place
    return ''.join(result)


# ---------- 2) Vigenere ----------
def vigenere(text, key, decrypt=False):
    sign = -1 if decrypt else 1             # add the shift to encrypt, subtract to decrypt
    result = ''
    for i, ch in enumerate(text):
        shift = ord(key[i % len(key)]) - 65     # key letter -> number (A=0, B=1, ...)
        result += chr((ord(ch) - 65 + sign * shift) % 26 + 65)
    return result


# ---------- 3) Affine ----------
def affine(text, a, b, decrypt=False):
    result = ''
    for ch in text:
        x = ord(ch) - 65                    # letter -> number (A=0 ... Z=25)
        if decrypt:
            x = (pow(a, -1, 26) * (x - b)) % 26     # p = a_inv * (c - b) mod 26
        else:
            x = (a * x + b) % 26                    # c = (a * p + b) mod 26
        result += chr(x + 65)
    return result


# ---------- 4) Vernam (XOR) ----------
def vernam(text, key):                      # key must be as long as the text
    # XOR is its own inverse, so the same function encrypts AND decrypts
    return ''.join(chr(ord(t) ^ ord(k)) for t, k in zip(text, key))


# ---------- The game ----------
# each level: (method, secret word, 3 hints, encrypt function, decrypt function)
levels = [
    ("Rail Fence, 3 rails", "LIBRARY",
     ["Write the letters in a zigzag on 3 rails: rail 0, 1, 2, 1, 0, 1, 2, 1, ...",
      "The cipher is the rail 0 letters, then the rail 1 letters, then the rail 2 letters.",
      "To decrypt: count the letters of each rail, cut the cipher into 3 pieces, put them back in the zigzag."],
     lambda t: rail_fence(t), lambda c: rail_fence(c, True)),

    ("Vigenere, key = DOOR", "SECRETKEY",
     ["Each key letter is a shift (A=0, B=1, ...): D=3, O=14, O=14, R=17.",
      "The key repeats under the cipher letters: DOOR DOOR D...",
      "Decrypt each letter: P = (C - shift) mod 26. Example: first letter V=21, 21 - 3 = 18 -> S."],
     lambda t: vigenere(t, "DOOR"), lambda c: vigenere(c, "DOOR", True)),

    ("Affine, a = 5, b = 8", "WINDOW",
     ["Encryption formula: C = (5*P + 8) mod 26, with A=0 ... Z=25.",
      "To decrypt you need the inverse of 5 mod 26: the x where (5 * x) mod 26 = 1.",
      "The inverse of 5 is 21, so P = 21 * (C - 8) mod 26. Example: O=14 -> 21 * 6 = 126 mod 26 = 22 -> W."],
     lambda t: affine(t, 5, 8), lambda c: affine(c, 5, 8, True)),

    ("Vernam (XOR), key = QWERTYU", "ESCAPED",
     ["Vernam = XOR between each message letter and a key letter (key as long as the message).",
      "Use the ASCII codes of the key: Q=81, W=87, E=69, R=82, T=84, Y=89, U=85.",
      "Decrypt: number XOR key code. Example: 20 XOR 81 = 69 -> 'E'."],
     lambda t: vernam(t, "QWERTYU"), lambda c: vernam(c, "QWERTYU")),
]

print("=== CIPHER ESCAPE ROOM ===")
print("You are locked in! Decrypt each clue to open the next door.")
print("Wrong answers give you hints. Fail 3 doors or more and you stay locked in.\n")

fails = 0                                   # how many doors the player failed
for number, (method, secret, hints, encrypt, decrypt) in enumerate(levels, 1):
    cipher = encrypt(secret)
    # Vernam output has unprintable characters, so show it as numbers
    shown = cipher if cipher.isalpha() else [ord(c) for c in cipher]
    print(f"Door {number} - method: {method}")
    print("Encrypted clue:", shown)

    wrong = 0
    while True:
        answer = input("Your answer: ").strip().upper()
        if answer == secret:
            print("Door opened!")
            break
        wrong += 1
        if wrong <= 3:                      # wrong answers 1, 2, 3 -> hints 1, 2, 3
            print(f"Wrong! Hint {wrong}/3: {hints[wrong - 1]}")
        else:                               # 4th wrong answer -> fail, show the answer
            print("You failed this door. The answer was:", decrypt(cipher))
            fails += 1
            break
    print(f"Failed doors so far: {fails}\n")

if fails < 3:
    print(f"You escaped! (failed doors: {fails}/4)")
else:
    print(f"The doors stay locked... you are trapped! (failed doors: {fails}/4)")