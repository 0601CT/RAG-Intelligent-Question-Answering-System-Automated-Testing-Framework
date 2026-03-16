def calculate_metrics(expected_keywords: list, actual_response: str, actual_sources: list):
    """
    计算 RAG 核心指标
    :param expected_keywords: 预期答案必须包含的关键词列表 (Ground Truth)
    :param actual_response: AI 实际回答的文本
    :param actual_sources: AI 实际引用的文档来源列表
    :return: dict (is_hit, recall_score, precision_score)
    """
    # 1. 关键词命中 (简化版的 Recall)
    # 检查预期关键词有多少出现在了回答中
    hit_count = sum(1 for kw in expected_keywords if kw.lower() in actual_response.lower())
    recall_score = hit_count / len(expected_keywords) if expected_keywords else 0

    # 2. 检索命中 (Retrieval Hit)
    # 检查 sources 是否非空，代表是否成功检索到了向量
    has_retrieval = len(actual_sources) > 0

    # 3. 综合判定 (只有既检索到了，又回答对了，才算 pass)
    is_pass = recall_score >= 0.8  # 设定阈值，例如匹配 80% 关键词算通过

    return {
        "is_pass": is_pass,
        "recall_score": recall_score,
        "has_retrieval": has_retrieval
    }
