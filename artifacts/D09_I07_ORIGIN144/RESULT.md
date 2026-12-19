# A I-07 有限自然生产验收入口：实际2448全史及既有预填夹具
输入 7e3fd17804c12d8a29a6ead1946cd4d2f1a0e3a2。本轮读取实际HEAD、AGENTS/README/CHARTER/CURRENT/HANDOFF、D05 §6.5/7/9、D06/D07及D09；沿用Bridge39 doctor PASS和上一轮已经实际校验的原件，不重复宿主试验或推进。原M5完整CORE SHA e8a13146289e9aabc1bd39d7e67314b17c4bea18a42c25827a540b5ddc42a766；实际g8包SHA 6499246edbf92071fc93aa65c6b5a11544efbb12f47080e4cb87766afb813771；原版本观察器SHA 0efc900c0948e9e8aa934d17b73fc20bf7307a75cb3a809af7b1272638454a8d；上一轮I06 result.json SHA 813a191ec01d85e455c76e33bf742c09ace86b920aae26ca99b6d515fe7fa673。固定源不改，零机器推进/新权威事务/新参考。

A实际构造并两次运行production.py，首运行2.12秒/RSS194056KiB，完整结果222718B，SHA a05824d91e577e52fb2cd8a9c9b38b443f92f71b881235e797b7931c27edefe3，两次逐字节相同；源码和summary.json与本地Git blob核对。直接消费原历史、原材料观察器及I06材料流的固定摘要，按原(run,root,index,unit,ordinal)事件身份建立驻留(handle slot,epoch)、空ALLOC、owner首填、历史最后写/改、SEAL后态和后续FETCH记录。真实2448单元的材料版本导出SHA e39dbb29…与I06全量逐字节身份一致。真实144次ALLOC指令FETCH：1次advance、143次refuse。单元14原ALLOC给(1,1)全空92格，owner(0,1)，到末端仍92 HOLE、无owner首填、无SEAL/FETCH/释放。单元538 GATE修改程序49格0→1，直到末端无已记录材料读取消费；单元2102 GATE修改内容33格0→1，2113原INPUT覆盖，之前无已记录材料读取消费。不是完整控制/资源因果证明，不能从没有该材料读收据推出无任何潜在未来作用。五个原有预填合法夹具各187单元复算，四个已有预填体发生SEAL及FETCH，但全部完整空分配生产=0、自然生产=0；缺SEAL篡改在固定可信原头下拒绝。实际完整自然生产0，仅是144拍窗口内事实。这里的last_versions是历史末次材料写/改记录，非已释放对象的当前有效性。完整正例及全部合法端口、生命周期/控制/资源、功能/递归证书、后生生产、ArmSpec与完整I07验收仍OPEN；不能把有限负例和统计器当作生产性因果充分证书。D对2448终点及本新增程序独立审查待完成；M5保持唯一正式权威，9a有界、9b/10及I1/I2未过。

## 实际复算
从已存原M5完整CORE和既有远端g8原件，在仓库根执行：
    python3 -B artifacts/D09_I07_ORIGIN144/production.py /actual/ASM_M5_ORIGIN128_complete_CORE.zip artifacts/D09_M7_TAIL_ADMISSION_PREREG/m7tg_2448 design artifacts/D09_I06_ORIGIN144/result.json /tmp/new_i07_result.json
    sha256sum /tmp/new_i07_result.json
核上述完整result SHA与summary.json。本轮完整结果为纯派生数据，可由精确源码与现有原件重建；无需将222718B派生全量再镜像，原事件/账本不删除。用户明确要求外部计算须具体授权；故本轮另签发 [EXTERNAL_AUTHORIZATION.md](EXTERNAL_AUTHORIZATION.md)，仅将2448全部真实微动作语义核验和控制/资源依赖认证、I-06候选提交交给稳定计算宿主；A继续承担I07构造与最终裁决，D仍独立。禁止新自然单元、反事实执行和旧授权复跑。
