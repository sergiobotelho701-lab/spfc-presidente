"""Governança e política interna do SPFC: Poderes do Estatuto (Art. 3º), 260 conselheiros individuais e votações nominais."""

import random
from copy import deepcopy
from . import data, statute


def generate_councilors(factions: list[dict], president_name: str, vice_name: str, seed: int = 2027) -> list[dict]:
    """Gera individualmente os 260 membros do Conselho Deliberativo (160 vitalícios + 100 eleitos).

    Cada membro tem: matrícula, nome, gênero ('M'/'F'), idade, tipo ('vitalicio'/'eleito'),
    facção, cargo no CD/clube, apoio individual e último voto (campo `personality` reservado para v2).
    """
    rng = random.Random(seed)
    used_names = set()
    councilors = []

    # Membros reais/fixos conhecidos (Mesa Diretora, Diretoria Eleita, 3 do CA, líderes de grupo)
    fixed_entries = [
        {"name": president_name, "gender": "M", "age": 44, "type": "vitalicio", "faction": "base", "role": "Presidente Eleito"},
        {"name": vice_name, "gender": "M", "age": 52, "type": "vitalicio", "faction": "base", "role": "Vice-Presidente Eleito"},
        {"name": data.MESA["presidente"], "gender": "M", "age": 56, "type": "vitalicio", "faction": "base", "role": "Presidente do CD"},
        {"name": data.MESA["vice"], "gender": "M", "age": 49, "type": "vitalicio", "faction": "tradicao", "role": "Vice-Presidente do CD"},
        {"name": data.MESA["sec1"], "gender": "M", "age": 47, "type": "eleito", "faction": "base", "role": "1º Secretário do CD"},
        {"name": data.MESA["sec2"], "gender": "F", "age": 42, "type": "eleito", "faction": "renovacao", "role": "2ª Secretária do CD"},
        {"name": data.CA_FROM_CD[0]["name"], "gender": "M", "age": 53, "type": "vitalicio", "faction": "tradicao", "role": "Membro do CA (CD)"},
        {"name": data.CA_FROM_CD[1]["name"], "gender": "M", "age": 58, "type": "vitalicio", "faction": "base", "role": "Membro do CA (CD)"},
        {"name": data.CA_FROM_CD[2]["name"], "gender": "M", "age": 61, "type": "eleito", "faction": "renovacao", "role": "Membro do CA (CD)"},
    ]
    for f in factions:
        g = "F" if f["leader"].split()[0] in data.FEMALE_FIRST_NAMES else "M"
        fixed_entries.append({
            "name": f["leader"], "gender": g, "age": rng.randint(46, 66),
            "type": "vitalicio" if f["id"] in ("base", "tradicao", "anterior") else "eleito",
            "faction": f["id"], "role": f"Líder — {f['name']}",
        })

    # Contadores restantes por facção e tipo
    rem_v = {f["id"]: f["seats_v"] for f in factions}
    rem_e = {f["id"]: f["seats_e"] for f in factions}
    base_sup = {f["id"]: f["support"] for f in factions}

    matricula_v = 10120
    matricula_e = 42100

    def next_name(gender: str) -> str:
        firsts = data.FEMALE_FIRST_NAMES if gender == "F" else data.MALE_FIRST_NAMES
        for _ in range(50):
            s1 = rng.choice(data.COUNCILOR_SURNAMES)
            s2 = rng.choice(data.COUNCILOR_SURNAMES)
            if s1 == s2:
                continue
            cand = f"{rng.choice(firsts)} {s1} {s2}"
            if cand not in used_names:
                used_names.add(cand)
                return cand
        return f"{rng.choice(firsts)} {rng.choice(data.COUNCILOR_SURNAMES)} {rng.randint(1, 99)}"

    for fx in fixed_entries:
        used_names.add(fx["name"])
        fid = fx["faction"]
        if fx["type"] == "vitalicio":
            rem_v[fid] = max(0, rem_v[fid] - 1)
            mat = matricula_v
            matricula_v += rng.randint(18, 65)
        else:
            rem_e[fid] = max(0, rem_e[fid] - 1)
            mat = matricula_e
            matricula_e += rng.randint(45, 160)
        councilors.append({
            "id": mat,
            "name": fx["name"],
            "gender": fx["gender"],
            "age": fx["age"],
            "type": fx["type"],
            "faction": fid,
            "role": fx["role"],
            "support": max(10, min(98, round(base_sup[fid] + rng.uniform(-6, 6), 1))),
            "personality": None,  # reservado para próxima versão
            "last_vote": None,
        })

    # Preenche todos os assentos restantes (vitalícios e eleitos)
    for f in factions:
        fid = f["id"]
        for _ in range(rem_v[fid]):
            # Vitalícios: mínimo 35 anos (Art. 55 §1º 'b'), maioria entre 46 e 79 anos
            gender = "F" if rng.random() < 0.16 else "M"
            age = rng.randint(44, 79) if rng.random() < 0.85 else rng.randint(36, 43)
            mat = matricula_v
            matricula_v += rng.randint(15, 70)
            councilors.append({
                "id": mat,
                "name": next_name(gender),
                "gender": gender,
                "age": age,
                "type": "vitalicio",
                "faction": fid,
                "role": "Conselheiro Vitalício",
                "support": max(8, min(96, round(base_sup[fid] + rng.gauss(0, 8.5), 1))),
                "personality": None,
                "last_vote": None,
            })

        for _ in range(rem_e[fid]):
            # Eleitos: mínimo 18 anos e 8 anos de matrícula (Art. 53 §1º), típico 28–68 anos
            gender = "F" if rng.random() < 0.28 else "M"
            age = rng.randint(28, 68)
            mat = matricula_e
            matricula_e += rng.randint(40, 180)
            councilors.append({
                "id": mat,
                "name": next_name(gender),
                "gender": gender,
                "age": age,
                "type": "eleito",
                "faction": fid,
                "role": "Conselheiro Eleito",
                "support": max(8, min(96, round(base_sup[fid] + rng.gauss(0, 9.0), 1))),
                "personality": None,
                "last_vote": None,
            })

    councilors.sort(key=lambda c: (0 if c["type"] == "vitalicio" else 1, c["id"]))
    return councilors


def create_initial_politics(president_name: str = data.PRESIDENT_DEFAULT, vice_name: str = data.VICE_DEFAULT) -> dict:
    factions = deepcopy(data.FACTIONS)
    councilors = generate_councilors(factions, president_name, vice_name)

    ca_members = [
        {"name": president_name, "origem": "Diretoria Eleita", "cargo": "Presidente do CA",
         "alinhamento": 100, "rigor": 50, "independente": False, "remuneracao": 0.0},
        {"name": vice_name, "origem": "Diretoria Eleita", "cargo": "Vice-Presidente do CA",
         "alinhamento": 90, "rigor": 55, "independente": False, "remuneracao": 0.0},
    ]
    for m in data.CA_FROM_CD:
        ca_members.append({**deepcopy(m), "cargo": "Conselheiro (CD)", "independente": False, "remuneracao": 0.0})
    ca_members.append({**deepcopy(data.CA_FROM_CONSULTIVO), "cargo": "Conselheiro (Consultivo)",
                       "independente": False, "remuneracao": 0.0})

    # Diretorias Sociais (Art. 119): seleciona conselheiros reais da lista gerada
    def pick_member_for_social(fid: str, used_ids: set):
        cands = [c for c in councilors if c["faction"] == fid and c["id"] not in used_ids and c["role"].startswith("Conselheiro")]
        return cands[0] if cands else None

    social_dirs = []
    used_social = set()
    for i, post in enumerate(data.SOCIAL_POSTS):
        if i == 0:
            c = pick_member_for_social("base", used_social)
        elif i == 1:
            c = pick_member_for_social("tradicao", used_social)
        else:
            c = None
        if c:
            used_social.add(c["id"])
            c["role"] = post
            social_dirs.append({"post": post, "councilor_id": c["id"], "name": c["name"], "faction": c["faction"]})
        else:
            social_dirs.append({"post": post, "councilor_id": None, "name": None, "faction": None})

    return {
        "mesa": deepcopy(data.MESA),
        "factions": factions,
        "councilors": councilors,
        "ca_members": ca_members,
        "independent_pool": deepcopy(data.INDEPENDENT_CANDIDATES),
        "consultivo": {
            "presidente": "José Augusto Lacerda",
            "secretario": "Álvaro Penteado Neto",
            "membros_natos": len(data.CONSULTIVO_MEMBERS),
            "humor": 64,
            "last_opinion": "Apoia a reestruturação financeira desde que preservada a identidade do clube.",
        },
        "fiscal": {
            "presidente": "Maurício Teixeira Neves",
            "vice": "Cláudia Rezende Prado",
            "titulares": 5,
            "suplentes": 5,
            "rigor": 72,
            "last_opinion": "Balanço de 2026 aguarda deliberação no Conselho Deliberativo (até 31/03).",
        },
        "cf_alert_level": 25,
        "executives": deepcopy(data.EXEC_INITIAL),
        "exec_candidates": [deepcopy(data.EXEC_PENDING)] + deepcopy(data.EXEC_CANDIDATES),
        "social_directors": social_dirs,
        "pending_reform": None,
        "vote_log": [],
        "impeachment_risk": 5,
        "political_actions_left": 2,
        "last_reuniao_cd": "2026-12-10",
    }


def sync_faction_counts(pol: dict) -> None:
    """Recalcula assentos e apoio médio de cada facção a partir dos 260 conselheiros individuais."""
    by_f = {f["id"]: {"e": 0, "v": 0, "sup": []} for f in pol["factions"]}
    for c in pol["councilors"]:
        fid = c["faction"]
        if fid in by_f:
            if c["type"] == "eleito":
                by_f[fid]["e"] += 1
            else:
                by_f[fid]["v"] += 1
            by_f[fid]["sup"].append(c["support"])
    for f in pol["factions"]:
        info = by_f[f["id"]]
        f["seats_e"] = info["e"]
        f["seats_v"] = info["v"]
        if info["sup"]:
            f["support"] = round(sum(info["sup"]) / len(info["sup"]), 1)


def cd_approval_pct(state: dict) -> float:
    cs = state["politics"]["councilors"]
    if not cs:
        return 50.0
    return round(sum(c["support"] for c in cs) / len(cs), 1)


def shift_faction_support(state: dict, faction_id: str, delta: float) -> None:
    """Aplica variação de apoio em todos os conselheiros individuais de um grupo."""
    for c in state["politics"]["councilors"]:
        if c["faction"] == faction_id:
            c["support"] = max(5.0, min(98.0, round(c["support"] + delta + random.uniform(-1.2, 1.2), 1)))
    sync_faction_counts(state["politics"])


def ca_required_independents(state: dict) -> int:
    return state["statute"]["ca_independentes"]


def ca_current_independents(state: dict) -> int:
    return sum(1 for m in state["politics"]["ca_members"] if m.get("independente"))


def simulate_ca_vote(state: dict, title: str, tech_merit: float = 0.0, gov_bonus: float = 0.0) -> dict:
    """Simula votação colegiada no Conselho de Administração (Art. 105 §4º)."""
    pol = state["politics"]
    st = state["statute"]
    members = pol["ca_members"]
    yes_list, no_list = [], []
    gov = state["metrics"]["governanca"]

    for m in members:
        if m.get("origem") == "Diretoria Eleita":
            yes_list.append(m["name"])
            continue
        base = m.get("alinhamento", 55)
        rigor = m.get("rigor", 65) / 100.0
        fac_id = m.get("faction")
        if fac_id:
            fac = next((f for f in pol["factions"] if f["id"] == fac_id), None)
            if fac:
                base = (base * 0.5) + (fac["support"] * 0.5)
        prob = base + tech_merit * (0.6 + rigor) + (gov - 55) * 0.35 + gov_bonus
        prob = max(8.0, min(95.0, prob))
        if random.uniform(0, 100) <= prob:
            yes_list.append(m["name"])
        else:
            no_list.append(m["name"])

    yes_n, no_n = len(yes_list), len(no_list)
    casting = False
    if yes_n > no_n:
        approved = True
    elif yes_n == no_n and st["ca_presidente_membro"]:
        approved = True
        casting = True
    else:
        approved = False

    res = {
        "orgao": "Conselho de Administração",
        "date": state["date"],
        "title": title,
        "yes": yes_n,
        "no": no_n,
        "casting_vote": casting,
        "approved": approved,
        "yes_names": yes_list,
        "no_names": no_list,
    }
    pol["vote_log"].insert(0, res)
    pol["vote_log"] = pol["vote_log"][:25]
    return res


def simulate_cd_vote(
    state: dict,
    title: str,
    quorum_type: str = "simples",
    faction_weights: dict | None = None,
    merit_bonus: float = 0.0,
    procedure: str = "nominal",
    invert_support: bool = False,
) -> dict:
    """Simula votação NOMINAL de cada um dos 260 conselheiros do Conselho Deliberativo (Art. 58-61).

    Diferencia explicitamente:
      - 'Sim' (Favorável — verde)
      - 'Não' (Contrário — vermelho)
      - 'Abstenção' (Abstenção / Ausente / Impedido — cinza/âmbar)
    Guarda `seat_votes` (mapa id->voto) e `last_cd_vote` para visualização imediata no Hemiciclo.
    """
    pol = state["politics"]
    st = state["statute"]
    faction_weights = faction_weights or {}
    fac_stats = {
        f["id"]: {"faction": f["name"], "seats": 0, "present": 0, "yes": 0, "no": 0, "abstain": 0}
        for f in pol["factions"]
    }

    total_yes = 0
    total_no = 0
    total_abstain = 0
    total_absent = 0
    seat_votes: dict[str, str] = {}

    for c in pol["councilors"]:
        fid = c["faction"]
        if fid in fac_stats:
            fac_stats[fid]["seats"] += 1

        # Impedimento estatutário (Art. 72 § único): Diretoria Eleita não vota em matéria de interesse próprio
        if c["role"] in ("Presidente Eleito", "Vice-Presidente Eleito"):
            c["last_vote"] = "Abstenção"
            seat_votes[str(c["id"])] = "Abstenção"
            total_abstain += 1
            if fid in fac_stats:
                fac_stats[fid]["abstain"] += 1
            continue

        # Presença individual (vitalícios muito idosos faltam ligeiramente mais)
        attend_prob = 0.91 if c["type"] == "eleito" else (0.85 if c["age"] >= 70 else 0.90)
        if random.random() > attend_prob:
            c["last_vote"] = "Abstenção"
            seat_votes[str(c["id"])] = "Abstenção"
            total_abstain += 1
            total_absent += 1
            if fid in fac_stats:
                fac_stats[fid]["abstain"] += 1
            continue

        if fid in fac_stats:
            fac_stats[fid]["present"] += 1

        sup = (100.0 - c["support"]) if invert_support else c["support"]
        vital_mod = -4.0 if (c["type"] == "vitalicio" and quorum_type == "qualificado_75") else 0.0
        prob = sup + faction_weights.get(fid, 0.0) + merit_bonus + vital_mod
        prob = max(4.0, min(96.0, prob))

        # Abstenção explícita em plenário (maior quando o conselheiro está dividido entre 42% e 58%)
        abstain_prob = 0.09 if 42.0 <= prob <= 58.0 else 0.035
        if random.random() < abstain_prob:
            c["last_vote"] = "Abstenção"
            seat_votes[str(c["id"])] = "Abstenção"
            total_abstain += 1
            if fid in fac_stats:
                fac_stats[fid]["abstain"] += 1
            continue

        if random.uniform(0, 100) <= prob:
            c["last_vote"] = "Sim"
            seat_votes[str(c["id"])] = "Sim"
            total_yes += 1
            if fid in fac_stats:
                fac_stats[fid]["yes"] += 1
        else:
            c["last_vote"] = "Não"
            seat_votes[str(c["id"])] = "Não"
            total_no += 1
            if fid in fac_stats:
                fac_stats[fid]["no"] += 1

    valid_votes = total_yes + total_no
    needed = statute.required_votes_cd(st, quorum_type, present=max(1, valid_votes))
    approved = total_yes >= needed
    total_seats = statute.cd_total_seats(st)

    quorum_labels = {
        "simples": f"Maioria simples ({needed} de {valid_votes} votos válidos)",
        "absoluta": f"Maioria absoluta ({needed} de {total_seats} membros)",
        "dois_tercos": f"Quórum de 2/3 ({needed} de {total_seats} membros)",
        "qualificado_75": f"Quórum qualificado 75% ({needed} de {total_seats} membros)",
    }

    res = {
        "id": f"vote_{state['date']}_{len(pol.get('vote_log', [])) + 1}",
        "orgao": "Conselho Deliberativo",
        "date": state["date"],
        "title": title,
        "procedure": procedure,
        "yes": total_yes,
        "no": total_no,
        "abstain": total_abstain,
        "absent": total_abstain,  # compatibilidade v6
        "absent_only": total_absent,
        "needed": needed,
        "total_seats": total_seats,
        "quorum_type": quorum_type,
        "quorum_label": quorum_labels.get(quorum_type, quorum_type),
        "approved": approved,
        "breakdown": list(fac_stats.values()),
        "seat_votes": seat_votes,
    }
    pol["vote_log"].insert(0, res)
    pol["vote_log"] = pol["vote_log"][:25]
    pol["last_cd_vote"] = {k: v for k, v in res.items() if k != "seat_votes"}
    pol["last_cd_vote_id"] = res["id"]
    return res


def simulate_age_vote(state: dict, title: str, base_support: float = 55.0) -> dict:
    """Simula votação em Assembleia Geral Extraordinária de Associados (Art. 41-50)."""
    assoc = state["metrics"]["associados"]
    gov = state["metrics"]["governanca"]
    pct_yes = max(15.0, min(88.0, base_support + (assoc - 55) * 0.45 + (gov - 55) * 0.2 + random.uniform(-5, 5)))
    voters = random.randint(2400, 4200)
    yes = int(round(voters * (pct_yes / 100.0)))
    no = voters - yes
    approved = yes > no
    res = {
        "orgao": "Assembleia Geral (Associados)",
        "date": state["date"],
        "title": title,
        "yes": yes,
        "no": no,
        "needed": voters // 2 + 1,
        "quorum_label": f"Maioria simples dos presentes ({voters} sócios votantes)",
        "approved": approved,
    }
    state["politics"]["vote_log"].insert(0, res)
    state["politics"]["vote_log"] = state["politics"]["vote_log"][:25]
    return res


def update_factions_monthly(state: dict) -> None:
    """Atualiza apoio individual dos 260 conselheiros conforme esporte, finanças, orçamento social, governança e cargos."""
    pol = state["politics"]
    met = state["metrics"]
    fin = state["finance"]
    fb = state["football"]

    posts_by_fac = {}
    for sd in pol["social_directors"]:
        if sd["faction"]:
            posts_by_fac[sd["faction"]] = posts_by_fac.get(sd["faction"], 0) + 1

    # Impacto do orçamento do Clube Social sobre associados e conselheiros tradicionalistas
    social_ratio = fin["budget"].get("Clube social (custeio)", 90.0) / 90.0
    if social_ratio < 0.85:
        met["associados"] = max(5, round(met["associados"] - (0.85 - social_ratio) * 18))
    elif social_ratio > 1.1:
        met["associados"] = min(100, round(met["associados"] + (social_ratio - 1.1) * 10))

    sport_sig = (met["torcida"] - 52) / 35.0
    fin_sig = -0.8 if fin["salary_delay_months"] > 0 else (0.5 if fin["cash"] > 35 else 0.0)
    gov_sig = (met["governanca"] - 55) / 35.0
    trad_sig = (-0.5 if state["statute"]["modelo_saf"] != "associacao" else 0.2) + (social_ratio - 1.0) * 1.2

    fac_targets = {}
    for f in pol["factions"]:
        p = f["prefs"]
        cargos_sig = (posts_by_fac.get(f["id"], 0) - 0.5) * 0.6
        target = 52 + f["bias"] + (
            p.get("esporte", 1.0) * sport_sig * 12
            + p.get("financas", 1.0) * fin_sig * 11
            + p.get("governanca", 0.5) * gov_sig * 12
            + p.get("tradicao", 0.0) * trad_sig * 10
            + p.get("cargos", 0.5) * cargos_sig * 9
        )
        fac_targets[f["id"]] = max(10.0, min(95.0, target))

    for c in pol["councilors"]:
        tgt = fac_targets.get(c["faction"], 50.0)
        # Pequeno ruído individual preservando heterogeneidade entre os 260 conselheiros
        c["support"] = max(5.0, min(98.0, round(c["support"] * 0.80 + tgt * 0.20 + random.uniform(-1.5, 1.5), 1)))

    sync_faction_counts(pol)

    cons = pol["consultivo"]
    cons_target = max(15, min(95, 55 + (met["governanca"] - 55) * 0.4 + sport_sig * 10 + trad_sig * 8))
    cons["humor"] = round(cons["humor"] * 0.8 + cons_target * 0.2, 1)

    cd_sup = cd_approval_pct(state)
    risk = 0
    if cd_sup < 42:
        risk += (42 - cd_sup) * 1.5
    if fin["salary_delay_months"] >= 2:
        risk += 18
    if pol["cf_alert_level"] >= 60:
        risk += 20
    if fb["streak"] <= -4:
        risk += 10
    pol["impeachment_risk"] = int(max(0, min(100, round(risk))))
