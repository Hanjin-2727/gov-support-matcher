import os
from datetime import datetime
import json
import sys

# Windows 콘솔 인코딩 대응
if sys.platform.startswith('win'):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

def print_section_header(title):
    print("\n" + "="*80)
    print(f"  [공고] {title}")
    print("="*80)

def display_results(current_items, predicted_items, years, keywords, regions):
    """콘솔 출력"""
    print_section_header(f"정부지원사업 & 조달청 공고 자동 알림 리포트 ({datetime.now().strftime('%Y-%m-%d %H:%M')})")
    print(f"[검색 조건] 연차: {', '.join(years)} | 키워드: {', '.join(keywords)} | 지역: {', '.join(regions)}")
    
    # 1. 공고 중인 전체 지원사업 (최신순)
    print_section_header(f"1. 현재 공고 중인 지원사업 및 조달청 입찰 (최신 공고순 - 총 {len(current_items)}건)")
    if not current_items:
        print("   조건에 맞는 공고 지원사업이 없습니다.")
    else:
        for idx, item in enumerate(current_items, 1):
            print(f" [{idx}] [{item['source']}] {item['title']}")
            print(f"     - 주관기관: {item['org']} | 신청자격: {item['year_req']} | 지역: {item['region']}")
            print(f"     - 공고일/접수기간: {item['start_date']} ~ {item['end_date']}")
            print(f"     - 링크: {item['url']}\n")

    # 2. 공고 예상 사업 출력 (최신 예상일 순)
    print_section_header(f"2. 향후 1~3개월 내 공고 예상 사업 (작년 동기 공고 기반 - 총 {len(predicted_items)}건)")
    if not predicted_items:
        print("   예상 범위 내 공고 예정 사업이 없습니다.")
    else:
        for idx, item in enumerate(predicted_items, 1):
            print(f" [{idx}] [{item['source']}] {item['title']}")
            print(f"     - 주관기관: {item['org']} | 예상지역: {item['region']}")
            print(f"     - 작년 공고일: {item['last_year_date']}  ->  [올해 예상 공고일]: {item['expected_date']}")
            print(f"     - 링크: {item['url']}\n")

def export_to_html(current_items, predicted_items, years, keywords, regions, output_filepath):
    """HTML 보고서 생성"""
    html_content = f"""
    <!DOCTYPE html>
    <html lang="ko">
    <head>
        <meta charset="UTF-8">
        <title>정부지원사업 & 조달청 공고 자동 알림 보고서</title>
        <style>
            body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #f4f7f6; margin: 0; padding: 20px; color: #333; }}
            .container {{ max-width: 1000px; margin: 0 auto; background: #fff; padding: 30px; border-radius: 12px; box-shadow: 0 4px 15px rgba(0,0,0,0.08); }}
            h1 {{ color: #1e3a8a; border-bottom: 3px solid #3b82f6; padding-bottom: 10px; font-size: 24px; }}
            h2 {{ color: #0f766e; margin-top: 30px; font-size: 18px; border-left: 4px solid #14b8a6; padding-left: 10px; }}
            .cond-box {{ background: #eff6ff; border: 1px solid #bfdbfe; padding: 15px; border-radius: 8px; margin-bottom: 25px; }}
            .card {{ background: #fafafa; border: 1px solid #e5e7eb; border-radius: 8px; padding: 15px; margin-bottom: 12px; transition: transform 0.2s; }}
            .card:hover {{ transform: translateY(-2px); box-shadow: 0 4px 8px rgba(0,0,0,0.05); }}
            .badge {{ display: inline-block; padding: 4px 8px; font-size: 12px; font-weight: bold; border-radius: 4px; color: #fff; background: #3b82f6; margin-right: 6px; }}
            .badge-g2b {{ background: #059669; }}
            .badge-predict {{ background: #d97706; }}
            .meta {{ font-size: 13px; color: #6b7280; margin-top: 8px; }}
            .link-btn {{ display: inline-block; margin-top: 10px; padding: 6px 12px; background: #2563eb; color: #fff; text-decoration: none; border-radius: 4px; font-size: 13px; }}
            .link-btn:hover {{ background: #1d4ed8; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🚀 정부지원사업 & 조달청 공고 자동 알림 리포트</h1>
            <div class="cond-box">
                <strong>📌 검색 조건:</strong><br>
                - 🏢 연차: {', '.join(years)}<br>
                - 🏷️ 키워드: {', '.join(keywords)}<br>
                - 📍 지역: {', '.join(regions)}<br>
                <small style="color: #64748b;">생성시각: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</small>
            </div>

            <h2>1. 현재 공고 중인 지원사업 및 조달청 입찰 (최신순 - {len(current_items)}건)</h2>
    """

    if not current_items:
        html_content += "<p style='color:#9ca3af;'>조건에 맞는 공고 지원사업이 없습니다.</p>"
    else:
        for item in current_items:
            badge_class = "badge-g2b" if "조달청" in item['source'] else ""
            html_content += f"""
            <div class="card">
                <div><span class="badge {badge_class}">{item['source']}</span><strong>{item['title']}</strong></div>
                <div class="meta">
                    주관기관: {item['org']} | 신청자격: {item['year_req']} | 지역: {item['region']}<br>
                    공고일/접수기간: {item['start_date']} ~ {item['end_date']}
                </div>
                <a href="{item['url']}" target="_blank" class="link-btn">공고 보기</a>
            </div>
            """

    html_content += f"""
            <h2>2. 향후 1~3개월 내 공고 예상 사업 (작년 동기 기반 - {len(predicted_items)}건)</h2>
    """

    if not predicted_items:
        html_content += "<p style='color:#9ca3af;'>예상 범위 내 공고 예정 사업이 없습니다.</p>"
    else:
        for item in predicted_items:
            html_content += f"""
            <div class="card">
                <div><span class="badge badge-predict">{item['source']}</span><strong>{item['title']}</strong></div>
                <div class="meta">
                    주관기관: {item['org']} | 지역: {item['region']}<br>
                    📅 작년 공고일: {item['last_year_date']} ➔ <strong style="color:#d97706;">올해 예상 공고일: {item['expected_date']}</strong>
                </div>
                <a href="{item['url']}" target="_blank" class="link-btn">관련 사이트</a>
            </div>
            """

    html_content += """
        </div>
    </body>
    </html>
    """

    with open(output_filepath, "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"\n[성공] HTML 리포트가 생성되었습니다: {output_filepath}")
