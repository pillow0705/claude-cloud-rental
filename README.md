# Claude Code × 腾讯云：让 AI 自动帮你租服务器跑实验

> 本教程介绍如何为 Claude Code 配置腾讯云租赁能力，让 AI 助手代替你完成**开机 → 跑实验 → 关机**的全流程。

---

## 背景：为什么需要这个？

做科研或工程实验时常遇到三个痛点：

| 痛点 | 说明 |
|------|------|
| **本地资源不够** | 笔记本跑大模型太慢，GPU 不够用 |
| **想法验证慢** | 搭环境、配依赖耗费大量时间 |
| **污染本地环境** | 装了一堆库，项目结束难以清理 |

云服务器完美解决这三个问题：**按需开机、用完即毁、环境隔离**。结合 Claude Code，可以用自然语言直接驱动整个过程。

---

## Step 1：准备 Claude Code

前往 [claude.ai/code](https://claude.ai/code) 注册并安装 Claude Code CLI。

```bash
npm install -g @anthropic-ai/claude-code
claude
```

> 后续教程中将详细介绍 Claude Code 的安装与配置，此处先确保账号可用。

---

## Step 2：注册腾讯云并获取 API Key

### 2.1 注册与实名认证

1. 前往 **[cloud.tencent.com](https://cloud.tencent.com)** 注册账号
2. 进入「账号中心」完成**实名认证**（国内使用必须，身份证即可）
3. 充值：建议先充 **¥50** 作为初始余额（支付宝/微信均可）

### 2.2 申请 API Key

```
控制台 → 右上角头像 → 访问管理 → API 密钥管理 → 新建密钥
```

你会得到两个字符串：

```
SecretId:  AKIDxxxxxxxxxxxxxxxxxxxxxxxx
SecretKey: xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

> ⚠️ SecretKey 只显示一次，请立即保存。不要将密钥提交到 Git 仓库。

---

## Step 3：配置环境变量，激活租赁能力

### 3.1 写入永久环境变量

```bash
echo 'export TENCENT_SECRET_ID="你的SecretId"' >> ~/.bashrc
echo 'export TENCENT_SECRET_KEY="你的SecretKey"' >> ~/.bashrc
echo 'export TENCENT_REGION="ap-chengdu"' >> ~/.bashrc
source ~/.bashrc
```

### 3.2 安装腾讯云 SDK

```bash
pip install tencentcloud-sdk-python
```

### 3.3 安装 Claude Code Skill

将 `skills/tencent-gpu.md` 复制到 Claude Code 的命令目录：

```bash
cp skills/tencent-gpu.md ~/.claude/commands/tencent-gpu.md
```

### 3.4 使用方式

在 Claude Code 中输入 `/tencent-gpu`，然后用自然语言描述需求：

```
/tencent-gpu 帮我创建一台成都区的 T4 GPU 实例，跑完实验后自动销毁
```

也可以直接运行 `scripts/` 下的脚本：

```bash
# 查询实时价格
python scripts/query_price.py

# 创建实例（按量付费）
python scripts/create_instance.py --type GN7.2XLARGE32 --region ap-chengdu

# 查询当前实例
python scripts/list_instances.py

# 销毁实例（停止计费）
python scripts/terminate_instance.py --id ins-xxxxxxxx
```

---

## 附录：腾讯云实例价格（2025）

> 成都地域普遍比上海便宜约 10%，推荐优先选择。最小计费单位：**1小时**。

### GPU 实例

| 机型 | GPU | 显存 | CPU | 内存 | 成都(元/时) |
|------|-----|------|-----|------|------------|
| GN7.2XLARGE32 | T4 ×1 | 16G | 8C | 32G | ¥7.94 |
| GN10Xp.2XLARGE40 | V100 ×1 | 16G | 10C | 40G | ¥12.11 |
| GN10X.2XLARGE40 | V100 ×1 | 16G | 8C | 40G | ¥16.34 |
| GN10Xp.5XLARGE80 | V100 ×2 | 32G | 20C | 80G | ¥24.09 |
| GN10Xp.10XLARGE160 | V100 ×4 | 64G | 40C | 160G | ¥48.05 |
| GN10Xp.20XLARGE320 | V100 ×8 | 128G | 80C | 320G | ¥95.97 |

### CPU 实例

| 机型 | CPU | 内存 | 成都(元/时) |
|------|-----|------|------------|
| SA2.MEDIUM2 | 2C | 2G | ¥0.18 |
| SA2.LARGE8 | 4C | 8G | ¥0.58 |
| SA2.2XLARGE16 | 8C | 16G | ¥1.03 |
| SA2.4XLARGE32 | 16C | 32G | ¥1.92 |
| S5.4XLARGE64 | 16C | 64G | ¥3.73 |

> 💡 **竞价实例**（Spot）价格约为以上的 1–3 折，但随时可能被回收，适合可中断的实验任务。

---

## 其他平台对比

| 平台 | 优势 | 劣势 |
|------|------|------|
| **腾讯云** | 支持增值税发票，可报销；中文支持好 | 按小时计费，最贵的场景浪费多 |
| **阿里云** | 同上，生态更完整 | 价格略高于腾讯云 |
| **Vast.ai** | 价格极低（RTX 4090 约 $0.3/h）；按秒计费 | 无中文发票，**不能报销**；需要国际信用卡 |
| **RunPod** | GPU 品类丰富；有 API | 无中文发票，**不能报销** |
| **Lambda Labs** | H100 资源稳定 | 价格较贵；无中文发票，**不能报销** |
| **Modal** | 代码最简洁，装饰器直接跑云端 | 无中文发票，**不能报销**；在国内访问不稳定 |

**结论**：需要报销 → 腾讯云/阿里云。个人实验省钱 → Vast.ai 或 RunPod。
