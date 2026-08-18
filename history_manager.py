import json
import os
from datetime import datetime
from config import HISTORY_FILE

def load_history():
    """지난번 수집 이력 로드"""
    if not os.path.exists(HISTORY_FILE):
        return {
            "last_search_time": None,
            "searched_ids": []
        }
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"[경고] 히스토리 파일 읽기 실패: {e}")
        return {"last_search_time": None, "searched_ids": []}

def save_history(searched_ids, last_time=None):
    """수집 이력 업데이트 및 저장"""
    history = load_history()
    existing_ids = set(history.get("searched_ids", []))
    existing_ids.update(searched_ids)
    
    current_time = last_time or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    new_history = {
        "last_search_time": current_time,
        "searched_ids": list(existing_ids)
    }
    
    try:
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(new_history, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"[에러] 히스토리 파일 저장 실패: {e}")

def filter_new_announcements(announcements, searched_ids):
    """기존 수집 ID와 비교하여 신규 공고만 필터링"""
    searched_set = set(searched_ids)
    new_items = []
    for item in announcements:
        item_id = str(item.get("id"))
        if item_id not in searched_set:
            new_items.append(item)
    return new_items
