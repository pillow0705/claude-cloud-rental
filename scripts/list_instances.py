"""
查询当前所有运行中的实例
用法: python list_instances.py [--region ap-chengdu]
"""
import os
import argparse
from tencentcloud.common import credential
from tencentcloud.cvm.v20170312 import cvm_client, models

def list_instances(region):
    cred = credential.Credential(
        os.environ["TENCENT_SECRET_ID"],
        os.environ["TENCENT_SECRET_KEY"]
    )
    client = cvm_client.CvmClient(cred, region)
    resp = client.DescribeInstances(models.DescribeInstancesRequest())

    if resp.TotalCount == 0:
        print("当前无实例")
        return

    print("{:<15} {:<22} {:<10} {:<8} {}".format(
        "实例ID", "规格", "状态", "计费", "公网IP"))
    print("-" * 70)
    for ins in resp.InstanceSet:
        ip = ins.PublicIpAddresses[0] if ins.PublicIpAddresses else "-"
        charge = "竞价" if ins.InstanceChargeType == "SPOTPAID" else "按量"
        print("{:<15} {:<22} {:<10} {:<8} {}".format(
            ins.InstanceId, ins.InstanceType,
            ins.InstanceState, charge, ip))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--region", default="ap-chengdu")
    args = parser.parse_args()
    list_instances(args.region)
