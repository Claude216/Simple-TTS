from docx2python import docx2python

# 提取文档内容
doc_result = docx2python("/Users/claudeli/Project/Simple-TTS/listening_problem.docx")
# 获取所有正文文本（通常会保留更多的格式线索）
body_text = doc_result.text
print(body_text)

# 你还可以探索其他属性，如 doc_result.document 来获取更结构化的信息