"""화학식·단위 글자 → 수식 문자열 (기출 표기: 원소 기호·단위는 세리프 로마체, 상태 (aq)(g)(l)(s)와
변수(a, w, V)는 이탤릭, 원자 수는 아래 첨자, 이온 전하는 위 첨자).

    from chemtext import chem
    cv.text(p, chem("a M NaOH(aq)"))      # 공백으로 나눈 낱말마다 변환
    chem("H2O(l)"), chem("SO4^2-"), chem("20 mL"), chem("15V L")
"""
import re

UNITS = {"mL", "L", "mol", "M", "g", "kg", "atm", "K", "kJ", "J", "mmHg", "℃", "pH"}
_STATE = re.compile(r"\((aq|g|l|s)\)")


def _sign(q):
    return q.replace("+", "{+}").replace("-", "{-}")


def _formula(t):
    out, i = [], 0
    while i < len(t):
        m = _STATE.match(t, i)
        if m:
            out.append(m.group(0)); i = m.end(); continue
        m = re.match(r"\^([0-9]*[+-])", t[i:])
        if m:
            out.append("^{" + _sign(m.group(1)) + "}"); i += m.end(); continue
        m = re.match(r"[A-Z][a-z]?", t[i:])
        if m:
            out.append(r"\mathrm{" + m.group(0) + "}"); i += m.end(); continue
        m = re.match(r"[0-9]+", t[i:])
        if m:
            out.append("_{" + m.group(0) + "}"); i += m.end(); continue
        out.append(t[i]); i += 1
    return "".join(out)


def _word(t):
    if t in UNITS:
        return r"\mathrm{" + t + "}"
    if re.fullmatch(r"[0-9.]+", t):
        return t
    m = re.fullmatch(r"([0-9.]*)([a-z]|[A-Z](?=$))", t)
    if m and not re.fullmatch(r"[A-Z]", t):
        return t                                   # 변수: a, w, 15V 아님
    m = re.fullmatch(r"([0-9.]+)([A-Za-z])", t)
    if m:
        return m.group(1) + m.group(2)             # 15V → 15V (변수 이탤릭)
    if re.fullmatch(r"[a-z]", t):
        return t
    return _formula(t)


def chem(s):
    return "$" + r"\ ".join(_word(w) for w in s.split()) + "$"
