# 阅读记录与使用边界

## 核心论文

由NVIDIA官方研究入口定位《You don't need long context》。完整阅读可提取的正文、参考文献及附录A至G，包含表格与图注；对关键成本及质量表格进行PDF交叉核对。完整文字阅读不等于所有图像逐像素分析，也不等于复现论文。PDF标注2026年11月4日，arXiv v1提交日期为11月3日；报告保留两者。

## 并行阅读的范围

产品方向读取项目构思方法、用户讨论与收购公告；技术方向读取官方工程文章及相关论文；生态方向读取竞品README、关键文档、少量相关实现与议题。主研究另外复核核心论文、周榜及两项README。各代理的全文标记只适用于指定文档，不延伸到整个仓库。

合并后有 104 条来源记录、102 个不同URL。以下是原样阅读深度标签及数量，避免把“搜到”计为“全读”。

| 阅读标签 | 记录数 |
| --- | ---: |
| abstract_and_introduction | 1 |
| abstract_only | 2 |
| code_range_220_340 | 1 |
| full_article | 1 |
| full_code_file | 2 |
| full_document | 4 |
| full_extracted_article | 5 |
| full_extracted_cookbook | 1 |
| full_extracted_document | 2 |
| full_extracted_paper_including_appendices | 1 |
| full_extracted_paper_text | 4 |
| full_extracted_paper_text_with_image_gap | 1 |
| full_extracted_specification | 2 |
| full_issue_body | 7 |
| full_main_text_only | 1 |
| full_readme | 17 |
| issue_extracted_full | 7 |
| official_abstract_page | 1 |
| official_article_full | 5 |
| official_release_full | 1 |
| partial_paper_text | 1 |
| relevant_official_entry | 1 |
| relevant_sections | 10 |
| repository_metadata | 15 |
| repository_readme_full | 3 |
| selected_comments_from_full_page | 1 |
| skill_file_full | 1 |
| targeted_official_sections | 1 |
| thread_extracted_full | 1 |
| visible_listing_full | 1 |
| visible_post_and_comments | 3 |

## 需要特别保留的反证

- N01：服务端成本与零售API费用不同；紧预算在部分模型上明显退化。
- E系列：相邻项目已经实现账本、交接、预算与验证中的多个能力，不能用低star忽略先行工作。
- P10及P11：讨论作者对费用或上下文来源作了撤回或修正，报告不能只摘录最初数字。
- P21：已核查的是Astral与OpenAI的收购协议公告，未把其自动写成已完成交割。
- N04：Google组织下的EGM仓库声明不属于受官方支持产品；其真人决策流程没有直接移植。

## 尚未完成

没有访谈真实用户、获取付费意向、复现外部论文、跑真实宿主连续接手、开展真实模型质量和账单对照，或检查全部竞品代码。后续执行计划对这些事项分别设置条件和验收，不在本次阅读状态中冒记完成。

## 记录方法

正文引用的来源ID以SOURCE_LEDGER为准；动态元数据保留获取日期与可得的文件SHA。发现阶段来源可以提示下一步研究，但未读细节不进入已证实技术结论。所有原创设计与目标阈值均是提案。
