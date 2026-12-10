# 图像代码表候选与复核记录

候选文件记录识别出的代码、原图证据 ID、版面坐标、候选标签和两次 OCR 模式。坐标为原图像素，国标按零起点 viewer 页索引定位。NSFC 使用原图左半与右半定位。代码与标签两遍一致的记录仍带有待目视复核状态。

正式规范化只收录已在原件核对的转录和修改单。existing_visual_label 字段反映本次 OCR 开始时已登记的目视标签。后续补录的目视条目见 TRANSCRIPTIONS.json，发布版本见 GB_AMENDMENTS.json。 [图像核验审计](audit.json)

可用 render_gb_preview.py 重建 0–104 页，再用 ocr_code_tables.py 处理重建图与基金委原图。运行使用 Tesseract 的 eng 与 chi_sim 模型，模型文件的 SHA-256 见 audit.json。
