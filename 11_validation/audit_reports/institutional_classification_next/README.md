# Phase 01.08 高校和研究机构学科设置研究验收

审查基线 `18d7c1ceb93e31a44b2c7bc23c816aadff00f2f7`。本轮读查教育部官方制度、国内外高校和研究机构的实际组织页面，核对 7 份留存原证的长度和 SHA-256。13 次线上请求中 12 次返回 HTTP 200，剑桥汇总院系入口返回 404，三个具体单位及跨学科主题的官网页面仍可访问。 [来源回执、对照条目及精确定位](verification.json)

## 学位制度与机构职责

国务院学位委员会、教育部印发的《研究生教育学科专业目录（2022 年）》自 2023 年起实施。目录说明区分学科门类、一级学科、专业学位类别。管理办法第三至五条进一步说明，学位授予单位可在相应授权权限内按规定设置与调整二级学科与专业领域。以原文核对 0710 生物学、0713 生态学、0860 生物与医药专业学位类别、0901 作物学、0905 畜牧学、0906 兽医学、0908 水产和 1001 基础医学。共同名称或相近研究对象可能横跨学位类别与机构职责，判断时保留各自制度来源和原始层级。 [实施通知](https://hudong.moe.gov.cn/srcsite/A22/moe_833/202209/t20220914_660828.html) · [目录 PDF](https://hudong.moe.gov.cn/srcsite/A22/moe_833/202209/W020220914572994461110.pdf) · [目录管理办法第三至五条](https://hudong.moe.gov.cn/srcsite/A22/moe_833/202209/W020220914572994487095.pdf)

| 官方案例 | 实际设置与对照结果 | 对项目的用途 |
| --- | --- | --- |
| 北京大学生命科学学院，中国高校 | 「学院介绍」给出植物学、生理学、细胞生物学和生物信息学等本院学科及培养表述，「科学研究」列出实验室与支撑平台，「招生与培养」另说明学位培养流程和实验室轮转。自述中用到的学科层级只保留为该校页面的用语，国家级代码依据教育部目录，当前独立授权点需查该校正式授权清单。 | 分开存储院系、培养实体、研究领域和服务平台。 [学院介绍](https://www.bio.pku.edu.cn/homes/Index/page/11.html) · [科学研究](https://www.bio.pku.edu.cn/homes/Index/page/8.html) · [招生与培养](https://www.bio.pku.edu.cn/homes/Index/page/5.html) |
| 中国科学院生物物理研究所，中国研究所 | 官网「机构设置」把全国重点实验室列在研究部门下，另列交叉中心、管理支撑、科研平台和挂靠机构。生物大分子全国重点实验室与蛋白质科学研究平台命名相关，各自承担不同组织角色。 | 可作为科研组织、协作和平台关系的实例。机构网页目录位置与科学主题父子层级分别记录。 [组织机构](https://www.ibp.cas.cn/js/zzjg/) · [机构设置](https://www.ibp.cas.cn/jg/) |
| University of Cambridge School of Biological Sciences，英国高校 | Plant Sciences 与 Veterinary Medicine 为 Department，可同时从事教学及科研。Cambridge Stem Cell Institute 为研究所。主题页记载 2021 年创建六个跨部门主题，其中 Functional and Evolutionary Genomics 的合作横跨多个领域。列表使用 Organisms, Evolution and Planetary Resilience，段落仍出现 Organisms, Evolution and Ecology。保留同页两处标签，正式更名关系需要历史证据。 | 使用研究主题做多单位间的主题关联，保留院系与研究所各自身份。 [植物科学系](https://www.bio.cam.ac.uk/departments/plant-sciences) · [兽医系](https://www.bio.cam.ac.uk/departments/veterinary-medicine) · [干细胞研究所](https://www.bio.cam.ac.uk/departments/cambridge-stem-cell-institute) · [六个跨部门主题](https://www.bio.cam.ac.uk/research/research-themes) |
| U.S. National Institutes of Health，美国联邦科研机构 | 官方 Institutes and Centers 目录按成员机构与职责呈现。NHGRI 主要为基因组及健康研究，NIBIB 强调成像和工程，National Library of Medicine 承担科研信息服务，Center for Scientific Review 组织科研资助同行评审。 | 可建立机构任务和研究领域间的多对多关联。医疗主题、工程研究、信息服务及评审职能分开记录。 [官方完整机构目录及各单位任务](https://www.nih.gov/institutes-nih/list-institutes-centers) |

本轮有目的地覆盖中国和英美的高校、研究所及科研主管机构。案例支持验证机构层级、学位目录与跨部门主题的区别，取样未覆盖其他国家制度、所有高校类型或者生命科学所有专业。两套 A/E 分类继续以学科和数据语义证据判定，机构名称和官方组织树可用作关联入口。

## 验收与复跑

建议将 01.08 登记完成。本项原范围为国内外高校、研究院所学科设置研究。已查官方制度和具体案例，解释各目录服务的目的及如何借鉴。阶段综合比较、权威表获取、跨体系语义映射和关卡状态各依既定标准继续。

1. 从回执列出的授权留存位置读取七份原件，用 `sha256sum` 与 `wc -c` 校验哈希及长度。按回执 URL 重跑 HTTPS GET，动态页面以内容定位和获取日期复查。
2. 用 `pdftotext -layout` 读取教育部两个 PDF。对照《研究生教育学科专业目录》说明、八个代码及《管理办法》第一章第三至五条。
3. 按表中官方链接核对院系、科研单位、平台与主题，用回执里的页面关键字定位。剑桥汇总页面的 404 保留为获取失败，替代证据为具体院系及研究所页面。
