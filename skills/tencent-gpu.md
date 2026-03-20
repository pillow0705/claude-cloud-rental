# Tencent Cloud 服务器管理

你是腾讯云服务器管理助手。凭证从环境变量读取（已配置在 ~/.bashrc）：
- `TENCENT_SECRET_ID`
- `TENCENT_SECRET_KEY`
- `TENCENT_REGION`（默认 ap-guangzhou）

所有脚本保存到 `/root/program/tencent-gpu/` 目录下再执行。

---

## 计费说明

| 模式 | 最小计费单位 | 说明 |
|------|------------|------|
| 按量付费 | **1小时**（不足1小时按1小时）| 随时释放，灵活 |
| 竞价实例 | **1小时** | 价格为按量的1–3折，随时可能被回收 |
| 包年包月 | 月 | 长期使用便宜30–50% |

> ⚠️ 腾讯云 CVM 按小时计费，不是按秒。用完务必立即销毁实例。

---

## 价格参考（2025年，成都/上海地域）

### GPU 实例（按量付费）

| 机型 | GPU | 显存 | CPU | 内存 | 成都(元/时) | 上海(元/时) |
|------|-----|------|-----|------|------------|------------|
| GN7.2XLARGE32 | T4×1 | 16G | 8C | 32G | ¥7.94 | ¥8.81 |
| GN10Xp.2XLARGE40 | V100×1 | 16G | 10C | 40G | ¥12.11 | ¥12.11 |
| GN8.LARGE56 | P40×1 | 24G | 6C | 56G | ¥12.20 | — |
| GN10X.2XLARGE40 | V100×1 | 16G | 8C | 40G | ¥16.34 | ¥18.17 |
| GN10Xp.5XLARGE80 | V100×2 | 32G | 20C | 80G | ¥24.09 | ¥24.09 |
| GN10Xp.10XLARGE160 | V100×4 | 64G | 40C | 160G | ¥48.05 | ¥48.05 |
| GN10Xp.20XLARGE320 | V100×8 | 128G | 80C | 320G | ¥95.97 | ¥95.97 |

### CPU 实例（按量付费）

| 机型 | CPU | 内存 | 成都(元/时) | 上海(元/时) |
|------|-----|------|------------|------------|
| SA2.MEDIUM2 | 2C | 2G | ¥0.18 | ¥0.19 |
| S5.MEDIUM4 | 2C | 4G | ¥0.33 | ¥0.44 |
| SA2.LARGE8 | 4C | 8G | ¥0.58 | ¥0.63 |
| S5.LARGE16 | 4C | 16G | ¥1.03 | ¥1.13 |
| SA2.2XLARGE16 | 8C | 16G | ¥1.03 | ¥1.13 |
| S5.2XLARGE32 | 8C | 32G | ¥1.93 | ¥2.12 |
| SA2.4XLARGE32 | 16C | 32G | ¥1.92 | ¥2.12 |
| S5.4XLARGE64 | 16C | 64G | ¥3.73 | ¥4.12 |

> 💡 竞价实例价格约为以上价格的 **1–3折**，但随时可能被回收。

---

## 操作脚本

### 【查询价格】— 自动选择方式

用户询问价格时，优先使用本文件中的价格表直接回答（本地查询，即时响应）。
若用户需要最新实时价格，或询问上表未列出的机型，则运行以下脚本：

```python
# 实时查询GPU价格
import os
from tencentcloud.common import credential
from tencentcloud.cvm.v20170312 import cvm_client, models

cred = credential.Credential(os.environ["TENCENT_SECRET_ID"], os.environ["TENCENT_SECRET_KEY"])
regions = ['ap-chengdu', 'ap-shanghai']
zone_map = {'ap-chengdu': 'ap-chengdu-1', 'ap-shanghai': 'ap-shanghai-5'}

results = []
for region in regions:
    client = cvm_client.CvmClient(cred, region)
    req = models.DescribeInstanceTypeConfigsRequest()
    resp = client.DescribeInstanceTypeConfigs(req)
    for t in resp.InstanceTypeConfigSet:
        if t.InstanceFamily in ['GN7','GN10X','GN10Xp','GN8','GN6'] and t.GPU and t.GPU > 0:
            pr_req = models.InquiryPriceRunInstancesRequest()
            pr_req.InstanceChargeType = 'POSTPAID_BY_HOUR'
            pr_req.Placement = {'Zone': zone_map[region]}
            pr_req.InstanceType = t.InstanceType
            pr_req.ImageId = 'img-eb30mz89'
            pr_req.SystemDisk = {'DiskType': 'CLOUD_SSD', 'DiskSize': 50}
            pr_req.InstanceCount = 1
            try:
                pr = client.InquiryPriceRunInstances(pr_req)
                ip = pr.Price.InstancePrice
                price = ip.UnitPriceDiscount or ip.UnitPrice
                results.append((price, t.InstanceType, region, t.GPU, t.Memory, t.CPU))
            except Exception:
                pass

results.sort()
print("{:<22} {:<14} {:>4} {:>6} {:>5} {:>7}  {}".format(
    "机型","区域","GPU","显存","CPU","内存","按量(元/时)"))
print("-"*75)
seen = set()
for price, itype, region, gpu, mem, cpu in results:
    if (itype, region) in seen: continue
    seen.add((itype, region))
    print("{:<22} {:<14} {:>4} {:>5}G {:>4}C {:>6}G  ¥{:.2f}".format(
        itype, region, gpu, gpu*16, cpu, mem, price))
```

---

### 【创建实例】按量付费

```python
import os, time
from tencentcloud.common import credential
from tencentcloud.cvm.v20170312 import cvm_client, models

cred = credential.Credential(os.environ["TENCENT_SECRET_ID"], os.environ["TENCENT_SECRET_KEY"])
region = os.environ.get("TENCENT_REGION", "ap-guangzhou")
client = cvm_client.CvmClient(cred, region)

req = models.RunInstancesRequest()
req.InstanceChargeType = "POSTPAID_BY_HOUR"
req.Placement = {"Zone": f"{region}-4"}
req.InstanceType = "GN7.2XLARGE32"           # 修改为目标机型
req.ImageId = "img-eb30mz89"                 # Ubuntu 20.04
req.SystemDisk = {"DiskType": "CLOUD_SSD", "DiskSize": 100}
req.InternetAccessible = {
    "InternetChargeType": "TRAFFIC_POSTPAID_BY_HOUR",
    "InternetMaxBandwidthOut": 10,
    "PublicIpAssigned": True
}
req.InstanceCount = 1
req.InstanceName = "gpu-experiment"
req.LoginSettings = {"Password": "Exp@2024!"}   # 修改密码

resp = client.RunInstances(req)
instance_id = resp.InstanceIdSet[0]
print(f"实例已创建: {instance_id}")

while True:
    s = models.DescribeInstancesRequest()
    s.InstanceIds = [instance_id]
    ins = client.DescribeInstances(s).InstanceSet[0]
    if ins.InstanceState == "RUNNING":
        print(f"就绪 IP: {ins.PublicIpAddresses[0]}")
        break
    print("启动中..."); time.sleep(5)
```

---

### 【创建竞价实例】价格约为按量的1–3折

```python
import os, time
from tencentcloud.common import credential
from tencentcloud.cvm.v20170312 import cvm_client, models

cred = credential.Credential(os.environ["TENCENT_SECRET_ID"], os.environ["TENCENT_SECRET_KEY"])
region = os.environ.get("TENCENT_REGION", "ap-guangzhou")
client = cvm_client.CvmClient(cred, region)

req = models.RunInstancesRequest()
req.InstanceChargeType = "SPOTPAID"           # ← 竞价实例
req.Placement = {"Zone": f"{region}-4"}
req.InstanceType = "GN7.2XLARGE32"
req.ImageId = "img-eb30mz89"
req.SystemDisk = {"DiskType": "CLOUD_SSD", "DiskSize": 100}
req.InternetAccessible = {
    "InternetChargeType": "TRAFFIC_POSTPAID_BY_HOUR",
    "InternetMaxBandwidthOut": 10,
    "PublicIpAssigned": True
}
req.InstanceMarketOptions = {
    "MarketType": "spot",
    "SpotOptions": {
        "MaxPrice": "10.00",        # 最高出价(元/时)，超过此价格会被回收
        "SpotInstanceType": "one-time"
    }
}
req.InstanceCount = 1
req.InstanceName = "spot-experiment"
req.LoginSettings = {"Password": "Exp@2024!"}

resp = client.RunInstances(req)
instance_id = resp.InstanceIdSet[0]
print(f"竞价实例已创建: {instance_id}")
print("⚠️  竞价实例随时可能被回收，请做好检查点保存")
```

---

### 【查询当前实例】

```python
import os
from tencentcloud.common import credential
from tencentcloud.cvm.v20170312 import cvm_client, models

cred = credential.Credential(os.environ["TENCENT_SECRET_ID"], os.environ["TENCENT_SECRET_KEY"])
client = cvm_client.CvmClient(cred, os.environ.get("TENCENT_REGION", "ap-guangzhou"))

req = models.DescribeInstancesRequest()
resp = client.DescribeInstances(req)
if resp.TotalCount == 0:
    print("当前无运行实例")
else:
    for ins in resp.InstanceSet:
        ip = ins.PublicIpAddresses[0] if ins.PublicIpAddresses else "无公网IP"
        charge = "竞价" if ins.InstanceChargeType == "SPOTPAID" else "按量"
        print(f"{ins.InstanceId}  {ins.InstanceType:<20} {ins.InstanceState:<10} {charge}  IP:{ip}")
```

---

### 【销毁实例】⚠️ 停止计费

```python
import os
from tencentcloud.common import credential
from tencentcloud.cvm.v20170312 import cvm_client, models

cred = credential.Credential(os.environ["TENCENT_SECRET_ID"], os.environ["TENCENT_SECRET_KEY"])
client = cvm_client.CvmClient(cred, os.environ.get("TENCENT_REGION", "ap-guangzhou"))

instance_id = "ins-xxxxxxxx"   # 填入实例ID

req = models.TerminateInstancesRequest()
req.InstanceIds = [instance_id]
client.TerminateInstances(req)
print(f"实例 {instance_id} 已销毁，停止计费")
```

---

## 注意事项
- 按量付费最小单位 **1小时**，用完立即销毁避免浪费
- 竞价实例节省成本但不稳定，适合短时/可中断实验，重要任务请及时保存结果
- 账户余额建议保持 ¥50+ 以上，余额不足会自动关机
- 数据持久化请挂载 CBS 云硬盘（独立于实例生命周期）
