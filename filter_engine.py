def parse_year_string(year_str):
    """연차 문자열에서 포함된 숫자/키워드 추출 (예: '3년이내' -> 3, '예비창업자' -> 0)"""
    if "예비" in year_str:
        return 0
    if "전체" in year_str:
        return 99
    import re
    match = re.search(r'\d+', year_str)
    if match:
        return int(match.group())
    return 99

def match_company_year(item_year_req, user_years):
    """회사 연차 조건 스마트 매칭 (유연한 비교)"""
    if "전체" in user_years or "전체" in item_year_req:
        return True
    
    # 1. 단순 부분 문자열 포함 여부
    for req in user_years:
        clean_user_req = req.replace("창업", "").replace("차", "").strip()
        clean_item_req = item_year_req.replace("창업", "").replace("차", "").strip()
        
        if clean_user_req in clean_item_req or clean_item_req in clean_user_req:
            return True
        
        # 2. 숫자로 연차 커버리지 파악 (예: 사용자가 3년이내 선택 시 예비창업자(0) 및 3년이내 포함)
        u_num = parse_year_string(clean_user_req)
        i_num = parse_year_string(clean_item_req)
        
        if u_num != 99 and i_num != 99:
            if i_num <= u_num:
                return True
                
    return False

def match_keyword(title, user_keywords):
    """키워드 조건 매칭 (대소문자 무시)"""
    if not user_keywords:
        return True
    
    title_lower = title.lower()
    for kw in user_keywords:
        if kw.lower() in title_lower:
            return True
    return False

def match_region(item_region, user_regions):
    """지역 조건 매칭"""
    if "전국" in user_regions or "전국" in item_region:
        return True
    
    for reg in user_regions:
        if reg in item_region or item_region in reg:
            return True
    return False

def filter_announcements(announcements, years, keywords, regions):
    """사용자가 입력한 복수 조건에 맞춰 필터링"""
    filtered = []
    for item in announcements:
        year_match = match_company_year(item.get("year_req", ""), years)
        kw_match = match_keyword(item.get("title", ""), keywords)
        reg_match = match_region(item.get("region", ""), regions)
        
        if year_match and kw_match and reg_match:
            filtered.append(item)
            
    return filtered
