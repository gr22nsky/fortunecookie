import sajupy
from typing import Dict, Any, List

class SajuEngine:
    # 오행 매핑
    STEM_ELEMENTS = {
        '甲': 'Wood', '乙': 'Wood',
        '丙': 'Fire', '丁': 'Fire',
        '戊': 'Earth', '己': 'Earth',
        '庚': 'Metal', '辛': 'Metal',
        '壬': 'Water', '癸': 'Water'
    }
    BRANCH_ELEMENTS = {
        '寅': 'Wood', '卯': 'Wood',
        '巳': 'Fire', '午': 'Fire',
        '申': 'Metal', '酉': 'Metal',
        '亥': 'Water', '子': 'Water',
        '辰': 'Earth', '戌': 'Earth', '丑': 'Earth', '未': 'Earth'
    }
    
    # 음양 매핑 (0: 음, 1: 양)
    STEM_YINYANG = {
        '甲': 1, '丙': 1, '戊': 1, '庚': 1, '壬': 1,
        '乙': 0, '丁': 0, '己': 0, '辛': 0, '癸': 0
    }
    BRANCH_YINYANG = {
        '子': 1, '寅': 1, '辰': 1, '午': 1, '申': 1, '戌': 1,
        '丑': 0, '卯': 0, '巳': 0, '未': 0, '酉': 0, '亥': 0
    }

    ELEMENT_RELATIONS = {
        'Wood': {'produces': 'Fire', 'controls': 'Earth', 'produced_by': 'Water', 'controlled_by': 'Metal'},
        'Fire': {'produces': 'Earth', 'controls': 'Metal', 'produced_by': 'Wood', 'controlled_by': 'Water'},
        'Earth': {'produces': 'Metal', 'controls': 'Water', 'produced_by': 'Fire', 'controlled_by': 'Wood'},
        'Metal': {'produces': 'Water', 'controls': 'Wood', 'produced_by': 'Earth', 'controlled_by': 'Fire'},
        'Water': {'produces': 'Wood', 'controls': 'Fire', 'produced_by': 'Metal', 'controlled_by': 'Earth'}
    }

    def __init__(self):
        pass

    def get_ten_god(self, day_stem: str, target_stem_or_branch: str, is_stem: bool = True) -> str:
        day_elem = self.STEM_ELEMENTS[day_stem]
        day_yin = self.STEM_YINYANG[day_stem]
        
        target_elem = self.STEM_ELEMENTS[target_stem_or_branch] if is_stem else self.BRANCH_ELEMENTS[target_stem_or_branch]
        target_yin = self.STEM_YINYANG[target_stem_or_branch] if is_stem else self.BRANCH_YINYANG[target_stem_or_branch]

        if day_elem == target_elem:
            return "비견" if day_yin == target_yin else "겁재"
        elif self.ELEMENT_RELATIONS[day_elem]['produces'] == target_elem:
            return "식신" if day_yin == target_yin else "상관"
        elif self.ELEMENT_RELATIONS[day_elem]['controls'] == target_elem:
            return "편재" if day_yin == target_yin else "정재"
        elif self.ELEMENT_RELATIONS[target_elem]['controls'] == day_elem:
            return "편관" if day_yin == target_yin else "정관"
        elif self.ELEMENT_RELATIONS[target_elem]['produces'] == day_elem:
            return "편인" if day_yin == target_yin else "정인"
        return "N/A"

    def analyze_full_saju(self, year, month, day, hour, minute=0, is_solar=True, birthplace=None) -> Dict[str, Any]:
        # sajupy 기본 계산
        # README: No solar time, early zi time = True, KST (utc_offset=9)
        base = sajupy.calculate_saju(
            year=year, month=month, day=day, hour=hour, minute=minute,
            use_solar_time=False, utc_offset=9, early_zi_time=True
        )
        
        day_stem = base['day_stem']
        
        pillars = [
            (base['year_stem'], base['year_branch']),
            (base['month_stem'], base['month_branch']),
            (base['day_stem'], base['day_branch']),
            (base['hour_stem'], base['hour_branch'])
        ]
        
        # 오행 분포
        elements_count = {"Wood": 0, "Fire": 0, "Earth": 0, "Metal": 0, "Water": 0}
        ten_gods = []
        
        for i, (s, b) in enumerate(pillars):
            elements_count[self.STEM_ELEMENTS[s]] += 1
            elements_count[self.BRANCH_ELEMENTS[b]] += 1
            
            # 십성 계산 (일간인 본인은 제외하거나 비견으로 표시)
            if i == 2: # Day Pillar
                ten_gods.append({"stem": "본인", "branch": self.get_ten_god(day_stem, b, False)})
            else:
                ten_gods.append({
                    "stem": self.get_ten_god(day_stem, s, True),
                    "branch": self.get_ten_god(day_stem, b, False)
                })

        # 신강/신약 판정 (단순화: 월지 가중치 등 반영)
        # 월지 득령 여부 확인
        month_branch = base['month_branch']
        month_elem = self.BRANCH_ELEMENTS[month_branch]
        day_elem = self.STEM_ELEMENTS[day_stem]
        
        is_deuk_ryeong = (month_elem == day_elem or self.ELEMENT_RELATIONS[month_elem]['produces'] == day_elem)
        
        # 점수제 (간단히 8자 중 본인 편인/비겁 개수 + 월지 가중치)
        score = 0
        for s, b in pillars:
            s_god = self.get_ten_god(day_stem, s, True)
            b_god = self.get_ten_god(day_stem, b, False)
            if s_god in ["비견", "겁재", "편인", "정인"]: score += 10
            if b_god in ["비견", "겁재", "편인", "정인"]: score += 10
        
        if is_deuk_ryeong: score += 20 # 월지 득령 가중치
        
        strength = "중화"
        if score > 60: strength = "신강"
        elif score < 40: strength = "신약"

        # 용신/희신 결정 (단순 룰: 강하면 설기/억제, 약하면 보완)
        if strength == "신강":
            yong = self.ELEMENT_RELATIONS[day_elem]['controls'] # 재성
            hee = self.ELEMENT_RELATIONS[day_elem]['produces'] # 식상
            gi = self.ELEMENT_RELATIONS[day_elem]['produced_by'] # 인성
            gu = day_elem # 비겁
        else: # 신약 포함
            yong = self.ELEMENT_RELATIONS[day_elem]['produced_by'] # 인성
            hee = day_elem # 비겁
            gi = self.ELEMENT_RELATIONS[day_elem]['controls'] # 재성
            gu = self.ELEMENT_RELATIONS[day_elem]['produces'] # 식상

        return {
            "pillars": {
                "year": base['year_pillar'],
                "month": base['month_pillar'],
                "day": base['day_pillar'],
                "hour": base['hour_pillar']
            },
            "elements": elements_count,
            "ten_gods": ten_gods,
            "strength": {"level": strength, "score": score},
            "useful": {"yong": yong, "hee": hee, "gi": gi, "gu": gu},
            "birthplace": birthplace,
            "raw": base
        }

    def get_yearly_fortune(self, profile_saju: Dict[str, Any], year: int) -> Dict[str, Any]:
        year_base = sajupy.calculate_saju(year, 6, 15, 12, 0) # 연운 기준
        day_stem = profile_saju['raw']['day_stem']
        target_pillar = year_base['year_pillar']
        target_stem = year_base['year_stem']
        target_branch = year_base['year_branch']
        
        return {
            "year": year,
            "ganji": target_pillar,
            "ten_god": f"{self.get_ten_god(day_stem, target_stem, True)}/{self.get_ten_god(day_stem, target_branch, False)}",
            "score": 80
        }

    def get_monthly_fortune(self, profile_saju: Dict[str, Any], year: int, month: int) -> Dict[str, Any]:
        month_base = sajupy.calculate_saju(year, month, 15, 12, 0) # 월운 기준
        day_stem = profile_saju['raw']['day_stem']
        target_pillar = month_base['month_pillar']
        target_stem = month_base['month_stem']
        target_branch = month_base['month_branch']
        
        return {
            "year": year,
            "month": month,
            "ganji": target_pillar,
            "ten_god": f"{self.get_ten_god(day_stem, target_stem, True)}/{self.get_ten_god(day_stem, target_branch, False)}",
            "score": 70
        }

    def get_daily_fortune(self, profile_saju: Dict[str, Any], today_date: str) -> Dict[str, Any]:
        # today_date: YYYY-MM-DD
        y, m, d = map(int, today_date.split('-'))
        today_base = sajupy.calculate_saju(y, m, d, 12, 0) # 정오 기준 일운
        
        # 원국과 일운의 관계 (충/합 등은 나중에 고도화)
        # 여기서는 단순히 일운의 간지와 십성만 반환
        day_stem = profile_saju['raw']['day_stem']
        today_pillar = today_base['day_pillar']
        today_stem = today_base['day_stem']
        today_branch = today_base['day_branch']
        
        ten_god_stem = self.get_ten_god(day_stem, today_stem, True)
        ten_god_branch = self.get_ten_god(day_stem, today_branch, False)
        
        return {
            "date": today_date,
            "ganji": today_pillar,
            "ten_god": f"{ten_god_stem}/{ten_god_branch}",
            "score": 75 # 임시 점수
        }

    def analyze_compatibility(self, saju1: Dict[str, Any], saju2: Dict[str, Any]) -> Dict[str, Any]:
        # 단순 궁합 로직: 오행 보완 및 일간 관계
        elem1 = self.STEM_ELEMENTS[saju1['raw']['day_stem']]
        elem2 = self.STEM_ELEMENTS[saju2['raw']['day_stem']]
        
        # 오행 보완성 (상생 관계 등)
        score = 70
        if self.ELEMENT_RELATIONS[elem1]['produces'] == elem2 or self.ELEMENT_RELATIONS[elem2]['produces'] == elem1:
            score += 15
        elif self.ELEMENT_RELATIONS[elem1]['controls'] == elem2 or self.ELEMENT_RELATIONS[elem2]['controls'] == elem1:
            score -= 10
            
        return {
            "score": score,
            "summary": f"{elem1}과 {elem2}의 만남",
            "highlights": ["오행의 흐름", "일간의 조화"]
        }
