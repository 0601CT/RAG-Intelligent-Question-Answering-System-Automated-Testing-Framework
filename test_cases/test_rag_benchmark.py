import pytest
import allure
from tests.utils.metrics import calculate_metrics

@allure.feature("RAG 算法效果评测")
class TestRAGBenchmark:

    @allure.story("垂直领域问答准确率测试")
    def test_batch_rag_accuracy(self, api_client, dataset, prepare_knowledge_base):
        """
        数据驱动测试：批量运行 Golden Dataset 中的所有用例
        """
        results_summary = {"total": 0, "pass": 0, "latencies": []}

        # 遍历数据集
        for case in dataset:
            results_summary["total"] += 1
            
            with allure.step(f"评测 Case: {case['question']}"):
                # 1. 获取该用例对应的文档 ID
                doc_id = prepare_knowledge_base.get(case['document_filename'])
                
                # 2. 发送请求 (带耗时统计)
                payload = {
                    "message": case['question'],
                    "selected_docs": [doc_id]
                }
                response = api_client.post("/chat/send", json=payload)
                resp_data = response.json()
                
                # 3. 计算指标
                metrics = calculate_metrics(
                    expected_keywords=case['expected_keywords'],
                    actual_response=resp_data.get("content", ""),
                    actual_sources=resp_data.get("sources", []) # 注意：sources 现在是字符串，可能需要 json.loads
                )

                # 4. 记录耗时
                results_summary["latencies"].append(response.latency_ms)

                # 5. Allure 报告丰富化 (Bad Case 分析关键)
                self._attach_report(case, resp_data, metrics, response.latency_ms)

                # 6. 软断言 (Soft Assertion)
                # 即使失败也不立即停止，而是统计 failure，方便跑完所有数据看整体召回率
                if metrics["is_pass"]:
                    results_summary["pass"] += 1
                else:
                    # 标记为 Bad Case
                    allure.attach("❌ 低召回 Case", name="Status", attachment_type=allure.attachment_type.TEXT)

        # === 最终质量门禁 ===
        final_accuracy = (results_summary["pass"] / results_summary["total"]) * 100
        avg_latency = sum(results_summary["latencies"]) / len(results_summary["latencies"])
        
        print(f"\n======== 评测报告 ========")
        print(f"Top-3 召回准确率: {final_accuracy:.2f}%")
        print(f"平均响应耗时: {avg_latency:.2f}ms")
        
        # 简历中提到的 "协助验证提升至 95%"
        # 如果低于 95%，测试失败，倒逼研发去调优算法
        assert final_accuracy >= 95, f"当前召回率 {final_accuracy}% 未达标 (目标 95%)"

    def _attach_report(self, case, resp_data, metrics, latency):
        """生成详细的可视化报告"""
        report_detail = f"""
        **问题**: {case['question']}
        **预期关键词**: {case['expected_keywords']}
        **AI 回答**: {resp_data.get('content')}
        **检索来源**: {resp_data.get('sources')}
        -----------------------------
        **耗时**: {latency:.2f}ms
        **关键词匹配度**: {metrics['recall_score'] * 100}%
        **检索命中**: {metrics['has_retrieval']}
        """
        allure.attach(report_detail, name="评测详情", attachment_type=allure.attachment_type.TEXT)
