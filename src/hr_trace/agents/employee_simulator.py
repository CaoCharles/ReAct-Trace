"""Employee Simulator - 員工模擬器

用於測試和訓練的員工模擬器。
"""

import random


class EmployeeSimulator:
    """員工模擬器
    
    模擬員工提問，用於：
    - 系統測試
    - 壓力測試
    - HR 新人訓練
    """
    
    # 模擬問題庫
    SAMPLE_QUESTIONS = {
        "leave": [
            "我想請特休，要怎麼申請？",
            "我還有幾天特休可以用？",
            "病假需要附證明嗎？",
            "事假最多可以請幾天？",
            "我下週想請三天假去旅行，該請什麼假？",
        ],
        "attendance": [
            "我這個月的出勤紀錄正確嗎？",
            "加班費怎麼計算？",
            "我上週六加班，可以換補休嗎？",
            "遲到會扣薪嗎？",
        ],
        "salary": [
            "薪資什麼時候發？",
            "我的薪資單怎麼看？",
            "年終獎金什麼時候發？",
            "加班費什麼時候入帳？",
        ],
        "benefits": [
            "公司有什麼福利？",
            "年度健檢怎麼預約？",
            "公司有提供進修補助嗎？",
            "團保包含哪些項目？",
            "員工旅遊補助多少？",
        ],
        "onboarding": [
            "新人報到要帶什麼？",
            "試用期多長？",
            "什麼時候開始有特休？",
        ],
        "offboarding": [
            "離職要提前多久說？",
            "離職手續怎麼辦？",
            "離職後什麼時候可以拿到離職證明？",
        ],
        "policy": [
            "在家工作有什麼規定？",
            "穿著有什麼規定嗎？",
            "可以在外兼職嗎？",
        ],
    }
    
    def __init__(
        self,
        employee_id: str = "E001",
        name: str = "測試員工",
        scenario_type: str | None = None,
    ):
        """初始化員工模擬器
        
        Args:
            employee_id: 員工編號
            name: 員工姓名
            scenario_type: 指定場景類型（None 為隨機）
        """
        self.employee_id = employee_id
        self.name = name
        self.scenario_type = scenario_type
    
    def generate_question(self) -> tuple[str, str]:
        """生成模擬問題
        
        Returns:
            (場景類型, 問題內容)
        """
        if self.scenario_type:
            scenario = self.scenario_type
        else:
            scenario = random.choice(list(self.SAMPLE_QUESTIONS.keys()))
        
        questions = self.SAMPLE_QUESTIONS.get(scenario, [])
        question = random.choice(questions) if questions else "請問有什麼人資問題可以幫忙？"
        
        return scenario, question
    
    def generate_followup(self, response: str) -> str | None:
        """根據回覆生成追問
        
        Args:
            response: AI 的回覆
            
        Returns:
            追問內容（None 表示不追問）
        """
        followups = [
            "可以再說明清楚一點嗎？",
            "這個規定在哪裡可以查到？",
            "如果有特殊情況怎麼辦？",
            "謝謝，我了解了。",
            None,  # 不追問
            None,
        ]
        return random.choice(followups)


def create_test_scenario() -> dict:
    """建立測試場景
    
    Returns:
        包含測試用員工問題的場景
    """
    scenarios = [
        {
            "name": "詢問特休假",
            "employee_id": "E001",
            "messages": [
                "我想問一下特休假的規定",
                "我還有幾天可以用？",
            ],
        },
        {
            "name": "查詢福利",
            "employee_id": "E002",
            "messages": [
                "公司有什麼福利？",
                "健檢怎麼預約？",
            ],
        },
        {
            "name": "離職諮詢",
            "employee_id": "E003",
            "messages": [
                "我想離職，需要提前多久說？",
            ],
        },
    ]
    return random.choice(scenarios)
