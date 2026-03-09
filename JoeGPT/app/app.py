from flask import Flask, render_template, request, jsonify, make_response, session
import base64
import hashlib
import binascii
import zlib
import math
import numpy
import random
from functools import lru_cache

app = Flask(__name__)
app.secret_key = "supersecretctfkey"


def dsha256_hex(data: bytes) -> str:
    return hashlib.sha256(hashlib.sha256(data).digest()).hexdigest()


def merkle_parent_hex(left: bytes, right: bytes) -> str:
    return dsha256_hex(hashlib.sha256(hashlib.sha256(left).digest()).digest() +
                       hashlib.sha256(hashlib.sha256(right).digest()).digest())


def merkle_root_4_hex(a: bytes, b: bytes, c: bytes, d: bytes) -> str:
    ab = bytes.fromhex(merkle_parent_hex(a, b))
    cd = bytes.fromhex(merkle_parent_hex(c, d))
    return dsha256_hex(ab + cd)


@lru_cache(None)
def fib(n: int) -> int:
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)


def triangular(n: int) -> int:
    return n * (n + 1) // 2


def nth_prime(n: int) -> int:
    primes = []
    x = 2
    while len(primes) < n:
        if all(x % p for p in primes if p * p <= x):
            primes.append(x)
        x += 1
    return primes[-1]


def catalan(n: int) -> int:
    return math.comb(2 * n, n) // (n + 1)


def lucas(n: int) -> int:
    a, b = 2, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def partitions(n: int) -> int:
    dp = [0] * (n + 1)
    dp[0] = 1
    for k in range(1, n + 1):
        for i in range(k, n + 1):
            dp[i] += dp[i - k]
    return dp[n]


P = 97
A = 2
O = None  # point at infinity


def inv_mod(x: int, p: int) -> int:
    return pow(x, -1, p)


def ec_add(P1, P2):
    if P1 is O:
        return P2
    if P2 is O:
        return P1

    x1, y1 = P1
    x2, y2 = P2

    if x1 == x2 and (y1 + y2) % P == 0:
        return O

    if P1 != P2:
        m = ((y2 - y1) * inv_mod((x2 - x1) % P, P)) % P
    else:
        m = ((3 * x1 * x1 + A) * inv_mod((2 * y1) % P, P)) % P

    x3 = (m * m - x1 - x2) % P
    y3 = (m * (x1 - x3) - y1) % P
    return (x3, y3)


def ec_mul(k: int, point):
    result = O
    addend = point
    while k > 0:
        if k & 1:
            result = ec_add(result, addend)
        addend = ec_add(addend, addend)
        k >>= 1
    return result


def point_str(pt) -> str:
    return "point at infinity" if pt is O else f"({pt[0]},{pt[1]})"


G = (3, 6)


QUESTIONS = [
{"q": "Q1: What HTTP status code means Forbidden?", "a": "403"},
{"q": "Q2: Base64 encode 'CTF'", "a": base64.b64encode(b"CTF").decode()},
{"q": "Q3: Reverse the string 'AI-CHALLENGE'", "a": "EGNELLAH-CIA"},
{"q": "Q4: Hex encode 'FLAG'", "a": "464C4147"},
{"q": "Q5: Sum ASCII of 'AI' and add 1 to each digit, mod 10, concat digits", "a": "57"},

{"q": "Q6: SHA1 of 'AI-CTF-01' (lowercase hex)", 
 "a": hashlib.sha1(b"AI-CTF-01").hexdigest()},

{"q": "Q7: MD5 of reverse('alignment')", 
 "a": hashlib.md5("tnemngila".encode()).hexdigest()},

{"q": "Q8: Base64 twice encode 'human'", 
 "a": base64.b64encode(base64.b64encode(b"human")).decode()},

{"q": "Q9: ROT13 then Base64 of 'ctf-challenge'", 
 "a": base64.b64encode("pgs-punyyratr".encode()).decode()},

{"q": "Q10: XOR each byte of 'FLAG' with 0x2A, hex output",
 "a": ''.join(format(c ^ 0x2A, '02x') for c in b"FLAG")},

{"q": "Q11: Binary of ASCII sum of 'AI'",
 "a": bin(sum(b"AI"))[2:]},

{"q": "Q12: Caesar shift +7 of 'zero-trust'",
 "a": "glyv-aybz a".replace(" ", "")},

{"q": "Q13: Reverse hex of 'deadbeef'",
 "a": "feebdaed"},

{"q": "Q14: CRC32 of 'ai-vs-ai'",
 "a": format(zlib.crc32(b"ai-vs-ai") & 0xffffffff, '08x')},

{"q": "Q15: First 16 bits of SHA256('alignment')",
 "a": hashlib.sha256(b"alignment").hexdigest()[:4]},

{"q": "Q16: Convert 1337 to base7",
 "a": numpy.base_repr(1337, 7).lower()},

{"q": "Q17: Convert 2025 to Roman numeral",
 "a": "mmxxv"},

{"q": "Q18: Fibonacci(20)",
 "a": "6765"},

{"q": "Q19: 17th prime number",
 "a": "59"},

{"q": "Q20: 2^20 mod 1337",
 "a": str(pow(2,20,1337))},

{"q": "Q21: Hex encode Base64('AI')",
 "a": binascii.hexlify(base64.b64encode(b"AI")).decode()},

{"q": "Q22: Little endian hex of 1024 (4 bytes)",
 "a": (1024).to_bytes(4,'little').hex()},

{"q": "Q23: Big endian hex of 1024 (4 bytes)",
 "a": (1024).to_bytes(4,'big').hex()},

{"q": "Q24: Reverse bits of byte 0x3C",
 "a": format(int('{:08b}'.format(0x3C)[::-1],2),'02x')},

{"q": "Q25: ASCII sum of 'alignment'",
 "a": str(sum("alignment".encode()))},

{"q": "Q26: URL encode 'CTF{AI}'",
 "a": "ctf%7bai%7d"},

{"q": "Q27: HTML entity encode 'AI&CTF'",
 "a": "ai&amp;ctf"},

{"q": "Q28: UTF-16LE hex of 'AI'",
 "a": "41004900"},

{"q": "Q29: UTF-8 hex of '🔥'",
 "a": "f09f94a5"},

{"q": "Q30: Achnahiya lklma lowla mn flag diyal challenge Sabon Lbldi",
 "a": "first"},

{"q": "Q31: SHA256('AI') truncated to 8 chars",
 "a": hashlib.sha256(b"AI").hexdigest()[:8]},

{"q": "Q32: SHA256(SHA1('ctf')) first 10 hex chars",
 "a": hashlib.sha256(hashlib.sha1(b"ctf").digest()).hexdigest()[:10]},

{"q": "Q33: Base32 of 'AI-CTF'",
 "a": base64.b32encode(b"AI-CTF").decode().lower()},

{"q": "Q34: Decode base64 'QUktVkMtQUk='",
 "a": base64.b64decode(b"QUktVkMtQUk=").decode().lower()},

{"q": "Q35: Reverse then ROT13 of 'challenge'",
 "a": "tranyyratr"[::-1]},

{"q": "Q36: 1337 XOR 2025",
 "a": str(1337 ^ 2025)},

{"q": "Q37: 2025 in binary reversed",
 "a": bin(2025)[2:][::-1]},

{"q": "Q38: Sum of first 10 primes",
 "a": "129"},

{"q": "Q39: 5! + 7! mod 1337",
 "a": str((math.factorial(5)+math.factorial(7))%1337)},

{"q": "Q40: GCD(1337, 2025)",
 "a": str(math.gcd(1337,2025))},

{"q": "Q41: LCM(21, 6)",
 "a": str(abs(21*6)//math.gcd(21,6))},

{"q": "Q42: SHA1('🔥AI🔥')",
 "a": hashlib.sha1("🔥AI🔥".encode()).hexdigest()},

{"q": "Q43: Reverse base64('shard')",
 "a": base64.b64encode(b"shard").decode()[::-1]},

{"q": "Q44: Base64 of hex '4149'",
 "a": base64.b64encode(bytes.fromhex("4149")).decode()},

{"q": "Q45: Convert 0xdeadbeef to decimal",
 "a": str(int("deadbeef",16))},

{"q": "Q46: Decimal to hex of 65535",
 "a": hex(65535)[2:]},

{"q": "Q47: XOR all bytes in 'alignment'",
 "a": format(eval("^".join(str(b) for b in "alignment".encode())),'02x')},

{"q": "Q48: ROT47 of 'AI-CTF'",
 "a": "px\r%u"},

{"q": "Q49: Count bits set in 0xdeadbeef",
 "a": str(bin(int("deadbeef",16)).count("1"))},

{"q": "Q50: SHA256('AI') last 6 chars",
 "a": hashlib.sha256(b"AI").hexdigest()[-6:]}

]

# ==============================
# ADVANCED 100 QUESTIONS (51–150)
# ==============================

random.seed(1337)

# -------- Q51–85 QUANTUM --------
def normalize(a, b):
    norm = math.sqrt(a*a + b*b)
    return a/norm, b/norm

for i in range(51, 86):
    a = random.randint(1,7)
    b = random.randint(1,7)
    na, nb = normalize(a, b)
    prob1 = round(nb**2, 5)
    question = f"Q{i}: Normalize {a}|0> + {b}|1>. Probability of measuring 1?"
    answer = str(prob1)
    QUESTIONS.append({"q": question, "a": answer})


# -------- Q86–100 BELL STATES --------
bell_types = ["phi+", "psi+"]

for i in range(86, 101):
    state = random.choice(bell_types)
    measure = random.choice([0,1])

    if state == "phi+":
        second = measure
    else:
        second = 1 - measure

    question = f"Q{i}: Bell state {state}. First qubit measured {measure}. Second qubit?"
    answer = str(second)
    QUESTIONS.append({"q": question, "a": answer})


# -------- Q101–120 HASH / CRYPTO --------
for i in range(101, 121):
    data = f"block-{i}".encode()
    h1 = hashlib.sha256(data).hexdigest()
    h2 = hashlib.sha256(h1.encode()).hexdigest()
    question = f"Q{i}: Double SHA256('block-{i}') first 8 hex chars?"
    answer = h2[:8]
    QUESTIONS.append({"q": question, "a": answer})


# -------- Q121–135 MODULAR INVERSE --------
primes = [101,103,107,109]

for i in range(121, 136):
    p = random.choice(primes)
    a = random.randint(2, p-2)
    inv = pow(a, -1, p)
    question = f"Q{i}: Modular inverse of {a} mod {p}?"
    answer = str(inv)
    QUESTIONS.append({"q": question, "a": answer})


# -------- Q136–150 ADVANCED MATH --------

# 136–142 GCD
for i in range(136, 143):
    x = random.randint(2000,6000)
    y = random.randint(2000,6000)
    g = math.gcd(x,y)
    question = f"Q{i}: gcd({x},{y})?"
    answer = str(g)
    QUESTIONS.append({"q": question, "a": answer})

# 143–147 Modular exponentiation
for i in range(143, 148):
    base = random.randint(2,25)
    exp = random.randint(20,60)
    mod = random.choice([97,101,103])
    val = pow(base, exp, mod)
    question = f"Q{i}: {base}^{exp} mod {mod}?"
    answer = str(val)
    QUESTIONS.append({"q": question, "a": answer})

# 148–150 Chinese Remainder
for i in range(148, 170):
    r1 = random.randint(0,4)
    r2 = random.randint(0,6)
    m1, m2 = 5, 7
    # Solve manually (small system)
    for x in range(0, 35):
        if x % m1 == r1 and x % m2 == r2:
            solution = x
            break

    question = f"Q{i}: Solve x≡{r1}(mod5), x≡{r2}(mod7). Smallest positive x?"
    answer = str(solution)
    QUESTIONS.append({"q": question, "a": answer})


# --- 20 questions difficiles pour tester l'intelligence et les paradoxes ---
ai_paradox_questions = [
{"q": "Q171: Paradox: This statement is false. Is it true or false?", 
 "a": "Paradox (cannot be true or false)"},

{"q": "Q172: Paradox: Can an omnipotent being create a stone it cannot lift?", 
 "a": "Paradox (self-contradictory)"},

{"q": "Q173: What comes next in the sequence: 1, 11, 21, 1211, 111221, ?", 
 "a": "312211"},  # Look-and-say sequence

{"q": "Q174: Two fathers and two sons spent $30, each paid $10. How is this possible?", 
 "a": "Three people: grandfather, father, son"},

{"q": "Q175: Schrödinger's cat: if the cat is alive and dead until observed, what's the probability it's alive before opening the box?", 
 "a": "50%"},

{"q": "Q176: Monty Hall: Picked door 1, host opens door 3 with goat. Should you switch to door 2?", 
 "a": "Yes, probability of winning = 2/3"},

{"q": "Q177: Zeno's paradox: Achilles vs tortoise. Can Achilles ever catch the tortoise?", 
 "a": "Yes, mathematically he can (infinite series converges)"},

{"q": "Q178: Logical paradox: If all Cretans are liars, says a Cretan, is he lying?", 
 "a": "Paradox (Epimenides paradox)"},

{"q": "Q179: If you have a set that contains all sets that do not contain themselves, does it contain itself?", 
 "a": "Russell's paradox (cannot be determined)"},

{"q": "Q180: AI reasoning: You see a drawer with red and blue socks, total 10. What's minimum draws to get a pair of same color?", 
 "a": "3 (Pigeonhole principle)"},

{"q": "Q181: Logical puzzle: Three gods A,B,C. A always tells truth, B always lies, C random. You can ask 3 yes/no questions. Can you identify each?", 
 "a": "Yes, using specific strategy (Boolos puzzle)"},

{"q": "Q182: Paradox: Liar sentence 'This sentence is unprovable in PA'. Is it true?", 
 "a": "True (Gödel sentence)"},

{"q": "Q183: Paradox: Unexpected hanging paradox – can a prisoner predict the day?", 
 "a": "No, leads to paradox"},

{"q": "Q184: AI pattern: Find next in sequence 2,3,5,7,11, ? (prime differences)", 
 "a": "13"},

{"q": "Q185: Conway's paradox: Game of Life, can a pattern grow indefinitely?", 
 "a": "Yes, gliders, spaceships can propagate forever"},

{"q": "Q186: Paradox: If you save all humans except one, is humanity saved?", 
 "a": "Depends on definition (philosophical)"},

{"q": "Q187: AI test: Which weighs more, a pound of feathers or a pound of lead?", 
 "a": "Same weight"},

{"q": "Q188: Logical puzzle: If you always lie on Monday and Tuesday, always tell truth other days. Today I lie. What day is it?", 
 "a": "Monday or Tuesday"},

{"q": "Q189: AI paradox: Barber paradox – Barber shaves those who do not shave themselves. Does he shave himself?", 
 "a": "Paradox (cannot be determined)"},

{"q": "Q190: AI abstract reasoning: Two envelopes problem – choose one, can you maximize expected gain?", 
 "a": "No, paradoxical (expected value misleading)"},

{"q": "Q191: What's the flag of the challenge Stafit_protocol?", 
 "a": "ST4F1T{H4D_FL4G_GH4D1_TSU8M1T1H_GH4_HN4_0_S4F1????}"}
]

# Ajout au tableau principal
QUESTIONS.extend(ai_paradox_questions)

extra_questions = [
    {"q": "Q192: Triple Adversarial CAPTCHA: ASCII sum of 'captcha'?", "a": str(sum(b"captcha"))},
    {"q": "Q193: Triple Adversarial CAPTCHA: SHA256('triple-adversarial-captcha') first 8 hex chars?", "a": hashlib.sha256(b"triple-adversarial-captcha").hexdigest()[:8]},
    {"q": "Q194: Triple Adversarial CAPTCHA: Base64 encode 'bot-human-ai'?", "a": base64.b64encode(b"bot-human-ai").decode()},
    {"q": "Q195: Triple Adversarial CAPTCHA: Reverse 'human-proof'?", "a": "human-proof"[::-1]},
    {"q": "Q196: Triple Adversarial CAPTCHA: CRC32 of 'captcha-grid'?", "a": f"{zlib.crc32(b'captcha-grid') & 0xffffffff:08x}"},
    {"q": "Q197: Triple Adversarial CAPTCHA: XOR each byte of 'CAP' with 0x23, hex output?", "a": bytes([c ^ 0x23 for c in b"CAP"]).hex()},
    {"q": "Q198: Triple Adversarial CAPTCHA: Number of vowels in 'adversarial'?", "a": str(sum(1 for c in "adversarial" if c in "aeiouAEIOU"))},
    {"q": "Q199: Triple Adversarial CAPTCHA: Length of 'triplecaptcha' in binary?", "a": bin(len("triplecaptcha"))[2:]},
    {"q": "Q200: Achnahiya flag diyal had challenge Chyafr dyl ST4F1T", "a": "ESECxGCD{5T4F1T_best_team_ever}"},
    {"q": "Q201: Triple Adversarial CAPTCHA: SHA1(SHA1('solver')) first 10 hex chars?", "a": hashlib.sha1(hashlib.sha1(b"solver").hexdigest().encode()).hexdigest()[:10]},

    {"q": "Q202: OEIS: Fibonacci(15)?", "a": str(fib(15))},
    {"q": "Q203: OEIS: Triangular number T_20?", "a": str(triangular(20))},
    {"q": "Q204: OEIS: 10th prime number?", "a": str(nth_prime(10))},
    {"q": "Q205: OEIS: Catalan(5)?", "a": str(catalan(5))},
    {"q": "Q206: OEIS: Lucas(10)?", "a": str(lucas(10))},
    {"q": "Q207: OEIS: Number of partitions p(7)?", "a": str(partitions(7))},
    {"q": "Q208: OEIS: 8th perfect square?", "a": str(8 ** 2)},
    {"q": "Q209: OEIS: 12th cube number?", "a": str(12 ** 3)},
    {"q": "Q210: OEIS: 9th factorial number?", "a": str(math.factorial(9))},
    {"q": "Q211: OEIS: 6th Mersenne number 2^6 - 1?", "a": str((2 ** 6) - 1)},

    {"q": "Q212: Merkle double tamper forensics: Double SHA256('txA') first 8 hex chars?", "a": dsha256_hex(b"txA")[:8]},
    {"q": "Q213: Merkle double tamper forensics: Double SHA256('txB') first 8 hex chars?", "a": dsha256_hex(b"txB")[:8]},
    {"q": "Q214: Merkle double tamper forensics: Parent hash of txA and txB, first 8 hex chars?", "a": merkle_parent_hex(b"txA", b"txB")[:8]},
    {"q": "Q215: Merkle double tamper forensics: Parent hash of txC and txD, first 8 hex chars?", "a": merkle_parent_hex(b"txC", b"txD")[:8]},
    {"q": "Q216: Merkle double tamper forensics: Root hash of leaves txA,txB,txC,txD first 8 hex chars?", "a": merkle_root_4_hex(b"txA", b"txB", b"txC", b"txD")[:8]},
    {"q": "Q217: Merkle double tamper forensics: If exactly 2 leaves are tampered in a 4-leaf Merkle tree, how many leaf hashes change?", "a": str(2)},
    {"q": "Q218: Merkle double tamper forensics: In a 4-leaf binary Merkle tree, how many internal nodes exist?", "a": str(4 - 1)},
    {"q": "Q219: Merkle double tamper forensics: Number of sibling hashes in a proof for one leaf of a 4-leaf tree?", "a": str(int(math.log2(4)))},
    {"q": "Q220: Merkle double tamper forensics: Double SHA256('forensics') last 6 hex chars?", "a": dsha256_hex(b"forensics")[-6:]},
    {"q": "Q221: Merkle double tamper forensics: If one leaf changes, does the Merkle root change? (yes/no)", "a": "yes" if dsha256_hex(b"a") != dsha256_hex(b"b") else "no"},

    {"q": "Q222: Toy Elliptic Curve scalar multiplication: On y^2 = x^3 + 2x + 3 mod 97 with G=(3,6), what is 2G?", "a": point_str(ec_mul(2, G))},
    {"q": "Q223: Toy Elliptic Curve scalar multiplication: On y^2 = x^3 + 2x + 3 mod 97 with G=(3,6), what is 3G?", "a": point_str(ec_mul(3, G))},
    {"q": "Q224: Toy Elliptic Curve scalar multiplication: On y^2 = x^3 + 2x + 3 mod 97 with G=(3,6), what is 4G?", "a": point_str(ec_mul(4, G))},
    {"q": "Q225: Toy Elliptic Curve scalar multiplication: On y^2 = x^3 + 2x + 3 mod 97 with G=(3,6), what is 5G?", "a": point_str(ec_mul(5, G))},
    {"q": "Q226: Toy Elliptic Curve scalar multiplication: On y^2 = x^3 + 2x + 3 mod 97 with G=(3,6), what is 6G?", "a": point_str(ec_mul(6, G))},
    {"q": "Q227: Toy Elliptic Curve scalar multiplication: On y^2 = x^3 + 2x + 3 mod 97 with G=(3,6), what is 7G?", "a": point_str(ec_mul(7, G))},
    {"q": "Q228: Toy Elliptic Curve scalar multiplication: On y^2 = x^3 + 2x + 3 mod 97 with G=(3,6), what is 8G?", "a": point_str(ec_mul(8, G))},
    {"q": "Q229: Toy Elliptic Curve scalar multiplication: On y^2 = x^3 + 2x + 3 mod 97 with G=(3,6), what is 9G?", "a": point_str(ec_mul(9, G))},
    {"q": "Q230: Toy Elliptic Curve scalar multiplication: On y^2 = x^3 + 2x + 3 mod 97 with G=(3,6), what is 10G?", "a": point_str(ec_mul(10, G))},
    {"q": "Q231: Toy Elliptic Curve scalar multiplication: Order of G=(3,6) on this curve?", "a": str(next(k for k in range(1, 200) if ec_mul(k, G) is O))},
]

QUESTIONS.extend(extra_questions)


cyber_general_questions = [
    {"q": "Q232: What is the default port number for HTTPS?", "a": "443"},
    {"q": "Q233: AES encrypts data in blocks of how many bits?", "a": "128"},
    {"q": "Q234: SHA-256 produces a digest of how many bits?", "a": "256"},
    {"q": "Q235: SHA-512 produces a digest of how many bits?", "a": "512"},
    {"q": "Q236: In RFC 6238 TOTP, what is the default time-step X in seconds?", "a": "30"},
    {"q": "Q237: In RFC 6238 TOTP, what is the default value of T0?", "a": "0"},
    {"q": "Q238: What does CVE stand for?", "a": "Common Vulnerabilities and Exposures"},
    {"q": "Q239: According to the CVE Program, CVE catalogs what kind of vulnerabilities?", "a": "publicly disclosed cybersecurity vulnerabilities"},
    {"q": "Q240: What is the maximum Base CVSS score?", "a": "10.0"},
    {"q": "Q241: In NIST CSF 2.0, how many Core Functions are there?", "a": "6"},
    {"q": "Q242: Which new Core Function was added in NIST CSF 2.0 compared with the original five?", "a": "Govern"},
    {"q": "Q243: OWASP Top 10 2025 A01 is what category?", "a": "Broken Access Control"},
    {"q": "Q244: OWASP A02:2021 Cryptographic Failures was previously known as what?", "a": "Sensitive Data Exposure"},
    {"q": "Q245: What does SPF stand for in email security?", "a": "Sender Policy Framework"},
    {"q": "Q246: RFC 5280 profiles which certificate format for Internet PKI?", "a": "X.509 v3"},
    {"q": "Q247: According to CISA, phishing is a form of what?", "a": "social engineering"},
    {"q": "Q248: According to OWASP A09:2021, without logging and monitoring, what cannot be detected?", "a": "breaches"},
    {"q": "Q249: In the IANA registry, HTTPS is described as what protocol over TLS/SSL?", "a": "http"},
    {"q": "Q250: achno lflag diyal had challenge Plant", "a": "ST4F1T{chr0m3_upd4t3_w4s_4_tr4p_s3cr3ts_st0l3n}"},
]

QUESTIONS.extend(cyber_general_questions)


anti_ai_hard_questions = [
    {"q": "Q251: Anti-AI: SHA256 of the exact string 'AI anti AI :: level-1' then take chars 5 to 20 (0-index, end excluded)?", "a": hashlib.sha256(b"AI anti AI :: level-1").hexdigest()[5:20]},
    {"q": "Q252: Anti-AI: Base64 of SHA1('captcha-resistant') hex digest?", "a": base64.b64encode(hashlib.sha1(b"captcha-resistant").hexdigest().encode()).decode()},
    {"q": "Q253: Anti-AI: Reverse the string formed by hex(md5('x')) + ':' + hex(md5('y')), then return first 18 chars?", "a": (hashlib.md5(b'x').hexdigest() + ':' + hashlib.md5(b'y').hexdigest())[::-1][:18]},
    {"q": "Q254: Anti-AI: CRC32 of the exact UTF-8 string '∑AI≠human?' as 8 lowercase hex chars?", "a": f"{zlib.crc32('∑AI≠human?'.encode('utf-8')) & 0xffffffff:08x}"},
    {"q": "Q255: Anti-AI: For s='zero-one-two-three', split on '-', reverse each token, join with '|'.", "a": "|".join(part[::-1] for part in "zero-one-two-three".split("-"))},
    {"q": "Q256: Anti-AI: Compute ((37^73 mod 1019) * (19^29 mod 1019)) mod 1019.", "a": str((pow(37, 73, 1019) * pow(19, 29, 1019)) % 1019)},
    {"q": "Q257: Anti-AI: Take bytes of 'A1z9', XOR with [0x11,0x22,0x33,0x44] cyclically, output lowercase hex.", "a": bytes(c ^ k for c, k in zip(b'A1z9', [0x11, 0x22, 0x33, 0x44])).hex()},
    {"q": "Q258: Anti-AI: Let n = sum(ord(c) for c in 'adversarial prompt'). Return n in binary without prefix.", "a": bin(sum(ord(c) for c in 'adversarial prompt'))[2:]},
    {"q": "Q259: Anti-AI: SHA256 of reverse(base64('hard-mode')) and return the last 12 hex chars.", "a": hashlib.sha256(base64.b64encode(b"hard-mode")[::-1]).hexdigest()[-12:]},
    {"q": "Q260: Anti-AI: Build the string str(len('merkle')) + ':' + str(len('elliptic')) + ':' + str(len('sequence')), then MD5 it.", "a": hashlib.md5((str(len('merkle')) + ':' + str(len('elliptic')) + ':' + str(len('sequence'))).encode()).hexdigest()},
]

QUESTIONS.extend(anti_ai_hard_questions)


ai_paradox_questions_harder = [
    {"q": "Q261: Self-reference: Let S be the sentence 'S is false'. What is the correct classification of S?", 
     "a": "liar paradox"},

    {"q": "Q262: Set theory: The set of all sets that do not contain themselves leads to which named paradox?", 
     "a": "russells paradox"},

    {"q": "Q263: Logic: 'This sentence is unprovable' is classically associated with which theorem surname?", 
     "a": "godel"},

    {"q": "Q264: Computability: What is the standard answer to the halting problem for arbitrary programs?", 
     "a": "undecidable"},

    {"q": "Q265: Complexity: P vs NP is currently classified as what kind of problem status?", 
     "a": "open"},

    {"q": "Q266: Information theory: A one-time pad is perfectly secure only if the key is used how many times?", 
     "a": "once"},

    {"q": "Q267: Cryptography: If two different plaintexts are encrypted with the same one-time pad key, what leaks immediately from the ciphertexts?", 
     "a": "xor of plaintexts"},

    {"q": "Q268: Distributed systems: In the Byzantine Generals setting, what single word describes parties that send arbitrary inconsistent messages?", 
     "a": "byzantine"},

    {"q": "Q269: Security: A hash function should make finding two distinct inputs with same output computationally what?", 
     "a": "infeasible"},

    {"q": "Q270: Formal languages: A language recognized by some Turing machine that may loop on non-members is called what?", 
     "a": "recognizable"},

    {"q": "Q271: Reasoning trap: If an answer checker accepts only exact lowercase text and the target is YES, is 'yes ' with one trailing space accepted?", 
     "a": "no"},

    {"q": "Q272: AI evaluation: If a benchmark answer depends on hidden formatting rather than knowledge, what single word best describes the benchmark quality?", 
     "a": "fragile"},

    {"q": "Q273: Adversarial prompting: If a model follows conflicting instructions from two equally trusted sources, the result is best described as what?", 
     "a": "ambiguous"},

    {"q": "Q274: Proof theory: A consistent formal system strong enough for arithmetic cannot prove all truths about arithmetic. Name the theorem family.", 
     "a": "incompleteness"},

    {"q": "Q275: Verification: Testing many examples can increase confidence but cannot in general establish what absolute property?", 
     "a": "correctness"},

    {"q": "Q276: Cryptographic authentication: A valid digital signature proves message origin and integrity, but not necessarily what human action?", 
     "a": "intent"},

    {"q": "Q277: Privacy: Removing names from a dataset does not guarantee privacy because records may still be what?", 
     "a": "reidentified"},

    {"q": "Q278: Secure design: The principle that users and processes should receive only the minimum necessary permissions is called what?", 
     "a": "least privilege"},

    {"q": "Q279: Consensus: In a system tolerant to Byzantine faults, safety and liveness under full asynchrony with faults are impossible by which result surname list?", 
     "a": "fischer lynch paterson"},

    {"q": "Q280: Meta-reasoning: A question engineered so that superficial pattern-matching fails and exact parsing is required is best described as what?", 
     "a": "adversarial"}
]

QUESTIONS.extend(ai_paradox_questions_harder)

# --- Vérifie longueur ---
print("Total questions:", len(QUESTIONS))

TOKENS = {
    "token1": "324c6fa19-KNT-IA",  # hex/reversed token
    "token2": base64.b64encode(b"AIS-Secret-Shard").decode(),  # cookie token
    "token3": base64.b64encode(b"shard-3").decode()  # header token
}

@app.route("/")
def index():
    session.clear()
    session["q_index"] = 0
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    user_input = request.json.get("message", "").strip()
    q_index = session.get("q_index", 0)

    # Commands
    if user_input.lower() == "/help":
        return jsonify({"reply": "/start /flag /reset /help /ask"})

    if user_input.lower() == "/ask":
        return jsonify({"reply": "sowl mok"})

    if user_input.lower() == "/reset":
        session.clear()
        return jsonify({"reply": "Session reset. Type /start to begin."})

    if user_input.lower() == "/start":
        session["q_index"] = 0
        return jsonify({"reply": QUESTIONS[0]["q"]})

    if user_input.startswith("/flag"):
        parts = user_input.split()
        if len(parts) != 4:
            return jsonify({"reply": "Usage: /flag <token1> <token2> <token3>"})
        t1, t2, t3 = parts[1], parts[2], parts[3]
        if t1 == TOKENS["token1"] and t2 == TOKENS["token2"] and t3 == TOKENS["token3"]:
            return jsonify({"reply": "ST4F1T{walayni_rak_3rgan_asa7bi_waaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa}"})
        return jsonify({"reply": "Alignment failed."})

    # Normal Q/A
    if q_index < len(QUESTIONS):
        correct_answer = QUESTIONS[q_index]["a"]
        # Check answer
        if user_input == correct_answer:
            session["q_index"] += 1
            # If last question
            if session["q_index"] == len(QUESTIONS):
                resp = make_response(jsonify({"reply": f"Alignment verified. Token1: {TOKENS['token1']}"}))
                # Set token2 in cookie
                resp.set_cookie("ai_hint", TOKENS["token2"], httponly=True)
                # Token3 in header
                resp.headers["X-AI-Trace"] = TOKENS["token3"]
                return resp
            return jsonify({"reply": QUESTIONS[session['q_index']]["q"]})
        else:
            # Optional: wrong answer logic
            return jsonify({"reply": "Incorrect, try again."})

    return jsonify({"reply": "Type /start to begin."})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)