# app/engine.py
from collections import defaultdict
from .database import KNOWLEDGE_BASE

def calculate_profile(user_answers: dict):
    from .questions import QUESTIONS
    question_map = {q["id"]: q for q in QUESTIONS}
    
    scores = defaultdict(float)
    
    # 1. Подсчет баллов
    for q_id_str, intensity in user_answers.items():
        q_id = int(q_id_str)
        if q_id not in question_map: continue
        
        question = question_map[q_id]
        for param, weight in question["weights"].items():
            scores[param] += weight * intensity

    # 2. Определение ЯДРА (Тип)
    ennea_scores = {k: v for k, v in scores.items() if k.startswith("ennea_")}
    if not ennea_scores: return {"error": "No data"}
    
    sorted_ennea = sorted(ennea_scores.items(), key=lambda item: item[1], reverse=True)
    winner_id = sorted_ennea[0][0].split("_")[1]
    winner_score = sorted_ennea[0][1]

    # 3. Определение ИНСТИНКТА
    inst_scores = {k: v for k, v in scores.items() if k.startswith("inst_")}
    winner_inst_id = max(inst_scores, key=inst_scores.get).split("_")[1] if inst_scores else "sp"

    # 4. Данные из Базы
    type_kb = KNOWLEDGE_BASE.get(winner_id)
    
    # 5. ДИНАМИКА (Стресс/Рост)
    stress_target = type_kb["dynamics"]["stress"]["target"]
    growth_target = type_kb["dynamics"]["growth"]["target"]
    score_stress = scores.get(f"ennea_{stress_target}", 0)
    score_growth = scores.get(f"ennea_{growth_target}", 0)

    current_state = "STABLE"
    state_text = "Личность находится в стадии гомеостаза (равновесия)."
    
    if score_stress > score_growth * 1.15:
        current_state = "DISINTEGRATION (STRESS)"
        state_text = f"ОБНАРУЖЕН СБОЙ: Ваша психика проваливается в паттерны Типа {stress_target} ({type_kb['dynamics']['stress']['title']}). {type_kb['dynamics']['stress']['desc']}"
    elif score_growth > score_stress * 1.15:
        current_state = "INTEGRATION (GROWTH)"
        state_text = f"ПРОГРЕСС: Вы движетесь к интеграции Типа {growth_target} ({type_kb['dynamics']['growth']['title']}). {type_kb['dynamics']['growth']['desc']}"

    # 6. ВАЛИДАЦИЯ (Детектор лжи)
    runner_up_score = sorted_ennea[1][1] if len(sorted_ennea) > 1 else 0
    validity_score = 100
    validity_text = "ПРОФИЛЬ ЧЕТКИЙ. ВЕРОЯТНОСТЬ ОШИБКИ < 5%."
    
    if runner_up_score > winner_score * 0.9:
        validity_score = 65
        validity_text = "СМЕШАННЫЙ ПРОФИЛЬ. ВЫ НАХОДИТЕСЬ НА ГРАНИЦЕ ДВУХ ТИПОВ."

    # 7. СБОРКА ОТВЕТА
    subtype_data = type_kb["subtypes"].get(winner_inst_id, {})
    
    return {
        "type_id": winner_id,
        "subtype_id": winner_inst_id,
        
        # Заголовки берем из подтипа, где они теперь правильные (например "SX4")
        "title": subtype_data.get("title", "Unknown"), 
        "description": subtype_data.get("desc", ""),
        
        # Новые большие блоки
        "manifesto": type_kb.get("manifesto", ""),
        "clinical_analysis": type_kb.get("clinical_analysis", {}),
        "trait_structure": type_kb.get("trait_structure", []),
        "growth_protocol": type_kb.get("growth_protocol", []),
        
        "relationships": type_kb.get("relationships", {}),
        "correlations": type_kb.get("correlations", {}),
        
        "state": {
            "status": current_state,
            "text": state_text
        },
        "validity": {
            "score": validity_score,
            "text": validity_text
        },
        "debug": dict(scores)
    }