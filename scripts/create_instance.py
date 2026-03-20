"""
创建腾讯云实例
用法:
  按量付费: python create_instance.py --type GN7.2XLARGE32 --region ap-chengdu
  竞价实例: python create_instance.py --type GN7.2XLARGE32 --spot --max-price 10.0
"""
import os
import time
import argparse
from tencentcloud.common import credential
from tencentcloud.cvm.v20170312 import cvm_client, models

ZONE_MAP = {
    "ap-guangzhou": "ap-guangzhou-4",
    "ap-shanghai":  "ap-shanghai-5",
    "ap-beijing":   "ap-beijing-5",
    "ap-chengdu":   "ap-chengdu-1",
}

def create_instance(instance_type, region, password, spot=False, max_price=None):
    cred = credential.Credential(
        os.environ["TENCENT_SECRET_ID"],
        os.environ["TENCENT_SECRET_KEY"]
    )
    client = cvm_client.CvmClient(cred, region)

    req = models.RunInstancesRequest()
    req.InstanceChargeType = "SPOTPAID" if spot else "POSTPAID_BY_HOUR"
    req.Placement = {"Zone": ZONE_MAP.get(region, region + "-1")}
    req.InstanceType = instance_type
    req.ImageId = "img-eb30mz89"   # Ubuntu 20.04 深度学习镜像
    req.SystemDisk = {"DiskType": "CLOUD_SSD", "DiskSize": 100}
    req.InternetAccessible = {
        "InternetChargeType": "TRAFFIC_POSTPAID_BY_HOUR",
        "InternetMaxBandwidthOut": 10,
        "PublicIpAssigned": True,
    }
    req.InstanceCount = 1
    req.InstanceName = "claude-experiment"
    req.LoginSettings = {"Password": password}

    if spot:
        req.InstanceMarketOptions = {
            "MarketType": "spot",
            "SpotOptions": {
                "MaxPrice": str(max_price or 999),
                "SpotInstanceType": "one-time",
            }
        }

    resp = client.RunInstances(req)
    instance_id = resp.InstanceIdSet[0]
    mode = "竞价" if spot else "按量付费"
    print(f"[{mode}] 实例创建中: {instance_id}")

    # 等待实例就绪
    while True:
        s = models.DescribeInstancesRequest()
        s.InstanceIds = [instance_id]
        ins = client.DescribeInstances(s).InstanceSet[0]
        if ins.InstanceState == "RUNNING":
            ip = ins.PublicIpAddresses[0] if ins.PublicIpAddresses else "无公网IP"
            print(f"实例就绪  ID: {instance_id}  IP: {ip}")
            print(f"SSH:  ssh ubuntu@{ip}")
            return instance_id, ip
        print(f"  状态: {ins.InstanceState}，等待中...")
        time.sleep(5)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--type",      default="SA2.MEDIUM2",  help="实例规格")
    parser.add_argument("--region",    default="ap-chengdu",   help="地域")
    parser.add_argument("--password",  default="Claude@2024!",  help="登录密码")
    parser.add_argument("--spot",      action="store_true",    help="使用竞价实例")
    parser.add_argument("--max-price", type=float, default=None, help="竞价最高出价(元/时)")
    args = parser.parse_args()

    create_instance(args.type, args.region, args.password,
                    spot=args.spot, max_price=args.max_price)
