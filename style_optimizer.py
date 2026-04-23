"""
style_optimizer.py
对日语文本进行风格化润色：调用词库核对术语，然后用 Claude 改写为指定风格。

用法（通过 main.py）：
  python main.py style "テキスト" --style report
  python main.py style "テキスト" --style sns --verbose

支持风格：
  formal    — 正式产品文案（SBI 書き言葉体，默认）
  marketing — 营销推广文案（楽天口語体）
  report    — 证券研报/分析报告体（客観・三人称）
  sns       — 社交媒体/短文案体（Twitter/LINE 风格）
"""

import os
import re
import json
from dataclasses import dataclass, field
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

GLOSSARY_MD = Path(__file__).parent / "glossary" / "glossary.md"

# ── 风格指南 ─────────────────────────────────────────────────

STYLE_GUIDES = {
    "formal": (
        "风格：正式产品文案，参照SBI証券（HYPER SBI）的书面表达习惯。\n"
        "要求：使用書き言葉体（だ/である体），术语表达规范统一，"
        "句子结构严谨，避免口语化或模糊表达，不使用感叹号或表情符号。"
    ),
    "marketing": (
        "风格：营销推广文案，参照楽天証券（MarketSpeed II）的口语化表达习惯。\n"
        "要求：使用です/ます体，语气亲切自然，句子简洁有力，"
        "允许适度口语化表达，可使用感叹号增强感染力，强调用户利益和行动号召。"
    ),
    "report": (
        "风格：证券研报/市场分析报告体，参照野村証券・大和証券的机构报告表达习惯。\n"
        "要求：\n"
        "・使用客观三人称视角，避免主观断言\n"
        "・多用「〜と考えられる」「〜と見られる」「〜見込みだ」「〜リスクがある」等推测表达\n"
        "・数值和数据需明确标注，百分比用半角%\n"
        "・段落结构清晰，重要观点在段首提出\n"
        "・语体为書き言葉体，专业严谨，不使用口语或感叹号"
    ),
    "sns": (
        "风格：社交媒体短文案（Twitter/LINE/X），用于金融产品推广。\n"
        "要求：\n"
        "・句子短，每句不超过25字，整体不超过140字\n"
        "・使用二人称（あなた/みなさん），直接和读者对话\n"
        "・突出核心利益，一句话说清价值\n"
        "・结尾含自然的行动号召（例：「今すぐチェック！」「詳しくはこちら▶」）\n"
        "・语气轻松友好，可使用1-2个表情符号，但不过多\n"
        "・使用です/ます体"
    ),
}

STYLE_LABELS = {
    "formal": "正式体（SBI書き言葉）",
    "marketing": "营销体（楽天口語）",
    "report": "研报体（野村/大和証券）",
    "sns": "社交媒体体（Twitter/LINE）",
}


# ── 结果数据类 ────────────────────────────────────────────────

@dataclass
class StyleResult:
    original: str
    styled: str
    style: str
    changes: list[str] = field(default_factory=list)   # 改动摘要
    score: int = 0                                       # 改动幅度 0-100


# ── 词库加载（复用 pre_processor 逻辑）──────────────────────

_glossary_cache: dict | None = None


def _get_glossary() -> dict:
    """加载词库，返回 {ja: ja} 用于日语文本匹配（保留原词确认术语一致性）"""
    global _glossary_cache
    if _glossary_cache is not None:
        return _glossary_cache

    glossary = {}
    if not GLOSSARY_MD.exists():
        return glossary

    for line in GLOSSARY_MD.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|") or re.match(r"^\|[-| ]+\|", line):
            continue
        cols = [c.strip() for c in line.strip("|").split("|")]
        if len(cols) >= 2 and cols[1]:  # cols[1] = 日语
            ja = cols[1].strip()
            if ja and ja not in ("日語", "読み方"):
                glossary[ja] = ja

    _glossary_cache = glossary
    return glossary


def _find_terms_in_text(text: str, glossary: dict) -> list[str]:
    """在日语文本中查找出现的词库术语（用于 prompt 注入）"""
    found = []
    for ja_term in glossary:
        if ja_term in text and ja_term not in found:
            found.append(ja_term)
    return found[:30]  # 最多取30个，避免 prompt 过长


# ── 核心风格化函数 ────────────────────────────────────────────

def optimize(text: str, style: str = "formal") -> StyleResult:
    """
    对日语文本进行风格化润色。

    参数：
      text:  待处理的日语文本
      style: 目标风格（formal/marketing/report/sns）

    返回：StyleResult
    """
    import anthropic
    import httpx

    if style not in STYLE_GUIDES:
        raise ValueError(f"不支持的风格：{style}，可选：{list(STYLE_GUIDES.keys())}")

    glossary = _get_glossary()
    terms_in_text = _find_terms_in_text(text, glossary)

    style_guide = STYLE_GUIDES[style]
    terms_note = (
        "・以下术语已在词库中有标准译法，风格化时必须原样保留，不得替换：\n"
        + "  " + "、".join(terms_in_text)
        if terms_in_text
        else "・文中未检测到词库收录的标准术语。"
    )

    system_prompt = f"""你是一位专业的日语金融文案编辑。
你的任务是将输入的日语文本改写为指定风格，同时保持原意准确、术语统一。

{style_guide}

术语保护规则：
{terms_note}

输出规则：
1. 只输出 JSON，不要输出其他内容
2. JSON 格式（严格遵守）：
{{
  "styled": "改写后的完整日语文本",
  "changes": ["改动说明1", "改动说明2"],
  "score": 65
}}
3. changes 为具体改动说明（如「文末をだ/である体に統一」「推測表現を追加」），无改动写 []
4. score 为改动幅度 0-100（0=原文已符合风格无需修改，100=大幅重写）"""

    user_prompt = f"""## 原文（日語）
{text}

## 改写要求
将以上日语文本改写为「{STYLE_LABELS.get(style, style)}」风格。
保持原意，只调整表达方式和用词，不添加原文没有的信息。"""

    client = anthropic.Anthropic(
        api_key=os.getenv("ANTHROPIC_API_KEY"),
        base_url=os.getenv("ANTHROPIC_BASE_URL"),
        http_client=httpx.Client(trust_env=False),
    )

    message = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=2048,
        system=system_prompt,
        messages=[{"role": "user", "content": user_prompt}],
    )

    raw = message.content[0].text.strip()
    match = re.search(r"\{.*\}", raw, re.DOTALL)
    if not match:
        return StyleResult(original=text, styled=text, style=style,
                           changes=["[风格化解析失败，返回原文]"], score=0)

    try:
        data = json.loads(match.group())
    except json.JSONDecodeError:
        return StyleResult(original=text, styled=text, style=style,
                           changes=["[风格化解析失败，返回原文]"], score=0)

    return StyleResult(
        original=text,
        styled=data.get("styled", text),
        style=style,
        changes=data.get("changes", []),
        score=data.get("score", 0),
    )
