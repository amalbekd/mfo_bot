import json
import os

class FAQService:
    def __init__(self, faq_file_path: str = "data/faq.json"):
        self.faq_file_path = faq_file_path
        self.faq_data = []
        self.load_faq()

    def load_faq(self):
        if os.path.exists(self.faq_file_path):
            with open(self.faq_file_path, "r", encoding="utf-8") as f:
                self.faq_data = json.load(f)

    def get_faq_context_for_llm(self) -> str:
        context = "БАЗА ЗНАНИЙ (FAQ):\n"
        for item in self.faq_data:
            context += f"- Тема: {item['topic']}\n  Ответ (RU): {item['answer_ru']}\n  Ответ (KK): {item['answer_kk']}\n"
        return context
