# A · 委方目录清理实际验收

输入 38577b24f293277aa5e8b9b217251dde58411b5c。删除当前工作树下 R0、R1、src/world.py、src/g0a、src/g1（含兼容别名），以及只依赖旧实现的 verify_world、verify_age_boundary、verify_architecture、verify_g1 四个专用测试。原件可从[固定输入提交](https://github.com/www51cy/chatgpt_asm/tree/38577b24f293277aa5e8b9b217251dde58411b5c/bases/U1-R)恢复；历史报告、账本及SHA清单保留。旧测试在其历史版本中运行；现行基本投影复算直接使用共享内核，不增加公开机器入口。

验收：verify_unified.py直接调用u1r及共享基础投影，原归档结果JSON逐字节一致；verify_single_engine.py验证五处旧源码路径实际不存在、world/g0a/g1不可导入、独立根320拍；verify_repair.py保留548组宽字符原解释器对照，改为使用删除前独立历史world.py（Git blob bb1ce5a1a022864189e7813c17a283c16b8c6789）实算的有序(cells,token,output)规范JSON SHA256 0877a628cd28c0529650e76eae3b2c6ad81bc256cc0c226d0fb8908783166e9b，避免维持第二份机器源码。所有548组在删除前逐项与现行物理对照一致，删除后固定摘要仍一致。verify_closure.py输出与原closure_result.json逐字节一致；现行8模块源文件无修改。详见[实际回归](cleanup_regression.json)。

冻结基座及原始证据不删除；本次是工作目录清理，不是历史重写、物理修改、新自然计算、能力提升或独立D审计。
