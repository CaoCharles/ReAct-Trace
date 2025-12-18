"""Benefits Search Tool - 福利查詢工具

提供查詢公司福利資訊的功能。
"""

from langchain_core.tools import tool

# 模擬的福利資料庫
BENEFITS_DATA = {
    "健檢": {
        "title": "員工健康檢查",
        "eligibility": "到職滿6個月之正職員工",
        "content": """
公司提供年度免費健康檢查：
- 基礎健檢：全額補助
- 進階健檢：公司補助 NT$5,000，超出部分自付
- 特約醫院：台大醫院、長庚醫院、馬偕醫院

申請方式：每年 3-5 月開放預約，透過人事系統登記。
        """,
    },
    "保險": {
        "title": "員工團體保險",
        "eligibility": "全體正職員工",
        "content": """
公司提供團體保險：
- 壽險：100萬
- 意外險：200萬
- 醫療險：住院日額 2,000 元
- 癌症險：一次給付 50 萬

眷屬可自費加保，費率優惠。
        """,
    },
    "進修": {
        "title": "教育訓練補助",
        "eligibility": "到職滿1年之正職員工",
        "content": """
外部進修補助：
- 與工作相關課程：全額補助（年度上限 NT$30,000）
- 語言課程：補助 50%（年度上限 NT$15,000）
- 證照考試：通過者全額補助報名費

內部訓練：公司定期舉辦，不扣薪參加。
        """,
    },
    "休閒": {
        "title": "休閒福利",
        "eligibility": "全體員工",
        "content": """
休閒福利：
- 員工旅遊：年度補助 NT$10,000
- 社團活動：公司補助社團經費
- 健身房：特約健身房會員優惠
- 電影票：每季發放 2 張

部門聚餐：每季補助 NT$500/人
        """,
    },
    "獎金": {
        "title": "獎金制度",
        "eligibility": "全體正職員工",
        "content": """
獎金制度：
- 年終獎金：依公司營運狀況，保障 2 個月
- 績效獎金：依個人績效考核發放
- 專案獎金：重大專案完成後發放
- 推薦獎金：成功推薦人才獎勵 NT$10,000-50,000

發放時間：年終獎金於農曆年前發放。
        """,
    },
    "餐飲": {
        "title": "餐飲福利",
        "eligibility": "全體員工",
        "content": """
餐飲福利：
- 午餐補助：每日 NT$80
- 免費飲料：咖啡、茶、果汁
- 免費零食：餅乾、堅果、水果
- 每週五下午茶時間

加班餐費：加班超過 2 小時補助 NT$100。
        """,
    },
}


@tool
def search_benefits(query: str) -> dict:
    """查詢公司福利資訊
    
    Args:
        query: 查詢關鍵字，例如：健檢、保險、進修、獎金
        
    Returns:
        福利資訊
    """
    query_lower = query.lower()
    
    # 關鍵字對應
    keyword_mapping = {
        "健檢": "健檢",
        "體檢": "健檢",
        "健康檢查": "健檢",
        "保險": "保險",
        "團保": "保險",
        "進修": "進修",
        "訓練": "進修",
        "課程": "進修",
        "證照": "進修",
        "休閒": "休閒",
        "旅遊": "休閒",
        "社團": "休閒",
        "獎金": "獎金",
        "年終": "獎金",
        "績效": "獎金",
        "餐飲": "餐飲",
        "午餐": "餐飲",
        "加班餐": "餐飲",
        "福利": None,  # 顯示所有福利
    }
    
    # 如果是「福利」關鍵字，回傳所有福利摘要
    if "福利" in query_lower:
        summaries = [f"• {v['title']}" for v in BENEFITS_DATA.values()]
        return {
            "found": True,
            "title": "公司福利總覽",
            "eligibility": "依各項福利規定",
            "content": "公司提供以下福利：\n" + "\n".join(summaries),
        }
    
    # 尋找匹配的福利
    for keyword, benefit_key in keyword_mapping.items():
        if benefit_key and keyword in query_lower:
            benefit = BENEFITS_DATA.get(benefit_key)
            if benefit:
                return {
                    "found": True,
                    "title": benefit["title"],
                    "eligibility": benefit["eligibility"],
                    "content": benefit["content"].strip(),
                }
    
    # 未找到匹配
    return {
        "found": False,
        "title": None,
        "eligibility": None,
        "content": f"未找到關於「{query}」的福利資訊。請聯繫人資部門進一步諮詢。",
    }


def get_all_benefit_topics() -> list[str]:
    """取得所有可查詢的福利主題"""
    return list(BENEFITS_DATA.keys())
